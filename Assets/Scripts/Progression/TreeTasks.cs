using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Players;
using NaturalHistory.Territory;
using NaturalHistory.World;
using UnityEngine;

namespace NaturalHistory.Progression
{
    // A Functions / Behaviors item's task (morphology.json, ethology.json: tools/trees/tasks.py)
    [Serializable]
    public class TreeTask
    {
        public string kind;  // TreeTasks.Kinds
        public int count;    // how many
        public List<string> what = new(); // item, plants, place, use: which (any one of them)
        public string or;    // item, plants, place, use: the kind it gives way to if the species can't do it
    }

    // One player's counts for one of their species (saved)
    [Serializable]
    public class TreeTaskSave
    {
        public int player;
        public string species;
        public List<string> kinds = new();
        public List<int> counts = new();
        public List<int> visited = new(); // tiles its groups have been on, col * 4096 + row
    }

    // The Functions and Behaviors items aren't bought: a species acquires one by doing what its real
    // counterpart evolved it for. Each item has a task (TreeTask): gills come from time in water,
    // armour and spines from living through attacks, jaws from attacking, a gizzard from eating,
    // eggs and care of the young from reproducing, schools and herds from time side by side, nests
    // from building... Each player's groups count for their species (wild ones count for nobody):
    //
    //  - as they go: tiles moved (on land, in water, uphill, across the shore, new ones), attacks,
    //    kills, prey eaten, attacks lived through or escaped, foes poisoned or held, fights with
    //    equals, hardships, births, bioworks built, centers settled, special actions used
    //  - each turn, for each group: alive, fed or hungry, resting, next to a friend, at home or
    //    away, and where (water, fresh water, land, cold, dry, open plains, forest); and the most
    //    groups the species has had at once
    //  - with what (TreeTask.what, any one of them): having an item of the other tree (a syrinx
    //    for learned song, horns for head-butting: the one brings the other on at once); turns with
    //    plants of some groups (grass for grazing, flowering plants for nectar) or some ground or
    //    landform (rivers for dams, caves for roosts, volcanoes for incubating) on or next to a
    //    group's tile, within its player's territory; using some special actions
    //
    // Once an item's task is done, its prerequisites are had and its period has begun, the species
    // has it, at once, and the items after it follow if theirs are done too. A task a species can't
    // do (time on land for a sea creature, prey for a grazer) gives way to an easier one (Fallback).
    // A new species, evolved or not, starts counting from nothing; the items it inherits stay.
    // The species' items that make evolving cheaper (TraitEffects.evolveDiscount) shorten tasks too.
    public class TreeTasks : MonoBehaviour
    {
        public static TreeTasks Instance { get; private set; }

        // An item the human player's species has just acquired by its task: a card tells of it (UI/DiscoveryPanel)
        public static event Action<SpeciesDefinition, TreeNodeDefinition, bool> Acquired;

        // What each kind is: a goal ("Move {0} tiles"), a label for the count ("Tiles moved"), the
        // kind it gives way to, and whether a species can do it at all
        private readonly struct Kind
        {
            public readonly string goal, label, fallback;
            public readonly Func<SpeciesDefinition, bool> possible;
            public Kind(string goal, string label, string fallback = null, Func<SpeciesDefinition, bool> possible = null)
            { this.goal = goal; this.label = label; this.fallback = fallback; this.possible = possible; }
        }

        private static readonly Dictionary<string, Kind> Kinds = new()
        {
            ["move"]       = new("Move {0} tiles",                                   "Tiles moved",            "defend",    Moves),
            ["move_land"]  = new("Move {0} tiles on land",                           "Tiles moved on land",    "move",      d => Moves(d) && OnLand(d)),
            ["move_water"] = new("Move {0} tiles in water",                          "Tiles moved in water",   "move",      d => Moves(d) && InWater(d)),
            ["move_rough"] = new("Climb onto a hill or mountain {0} times",          "Hill and mountain tiles", "move_land", d => Moves(d) && Lives(d, "Hill", "Mountain")),
            ["shore"]      = new("Cross between water and land {0} times",           "Shore crossings",        "move",      d => Moves(d) && OnLand(d) && InWater(d)),
            ["explore"]    = new("Go to {0} different tiles",                        "Tiles visited",          "defend",    Moves),
            ["attack"]     = new("Attack {0} times",                                 "Attacks"),
            ["kill"]       = new("Wipe out {0} groups",                              "Groups wiped out",       "attack"),
            ["eat"]        = new("Eat {0} prey",                                     "Prey eaten",             "hunger",    Hunts),
            ["defend"]     = new("Live through {0} attacks",                         "Attacks lived through"),
            ["escape"]     = new("Get away from an attacker {0} times",              "Escapes",                "defend",    Moves),
            ["subdue"]     = new("Poison, stun or hold a foe {0} times",             "Foes subdued",           "attack"),
            ["rival"]      = new("Fight an animal its own size {0} times",           "Fights with equals"),
            ["hurt"]       = new("Lose HP and live, {0} times (wounds, poison, hunger)", "Hardships lived through"),
            ["poison"]     = new("Live through {0} turns of poison or infection",    "Turns poisoned",         "hurt"),
            ["live"]       = new("Live {0} turns (each group counts)",               "Turns lived"),
            ["fed"]        = new("Find food for {0} turns (each group counts)",      "Turns fed"),
            ["hunger"]     = new("Go hungry and live, {0} turns",                    "Hungry turns",           "hurt"),
            ["rest"]       = new("Rest {0} turns",                                   "Turns rested"),
            ["together"]   = new("Spend {0} turns next to another of your groups",   "Turns side by side"),
            ["home"]       = new("Spend {0} turns in your territory",                "Turns at home"),
            ["away"]       = new("Spend {0} turns outside your territory",           "Turns away",             "defend",    Moves),
            ["water"]      = new("Spend {0} turns in water",                         "Turns in water",         "hurt",      InWater),
            ["fresh"]      = new("Spend {0} turns in fresh water, a wetland or a river", "Turns in fresh water", "water", d => Lives(d, "FreshWater", "Wetland")),
            ["land"]       = new("Spend {0} turns on land",                          "Turns on land",          "hurt",      OnLand),
            ["cold"]       = new("Spend {0} turns on tundra, ice or mountains",      "Turns in the cold",      "hurt",      d => Lives(d, "Tundra", "IceSheet", "Mountain")),
            ["dry"]        = new("Spend {0} turns in desert, barrens or steppe",     "Turns in dry country",   "hurt",      d => Lives(d, "Desert", "Barren", "Steppe")),
            ["plains"]     = new("Spend {0} turns on open plains, steppe or savanna", "Turns on open plains",  "land",      d => Lives(d, "Plain", "Steppe", "Savanna", "FernPrairie")),
            ["forest"]     = new("Spend {0} turns in forest or swamp",               "Turns in forest",        "land",      d => Lives(d, "Plain", "Hill", "Rainforest", "CoalSwamp", "Wetland")),
            ["reproduce"]  = new("Reproduce {0} times",                              "Births"),
            ["groups"]     = new("Have {0} groups of it at once",                    "Most groups at once"),
            ["build"]      = new("Build {0} bioworks",                               "Bioworks built",         "home",      d => Bioworks.For(d) != null),
            ["found"]      = new("Settle {0} habitat centers",                       "Centers settled",        "home"),
            ["action"]     = new("Use its special actions {0} times",                "Special actions used",   "attack",    HasActions),
            // with what (TreeTask.what: {1} below), each giving way to its TreeTask.or
            ["item"]       = new("Acquire {1}",                                      "{1}"),
            ["plants"]     = new("Spend {0} turns with {1} nearby, in your territory", "Turns by {1}"),
            ["place"]      = new("Spend {0} turns near {1}, in your territory",      "Turns near {1}"),
            ["use"]        = new("Use {1} {0} times",                                "Uses of {1}"),
        };

        // Whether `def` can do a task with `what` at all (else it gives way to TreeTask.or): acquire
        // the item; meet the plants, which live in its time; reach the place, on land or in water
        // as it lives; have one of the actions
        private static bool PossibleWith(string kind, SpeciesDefinition d, List<string> what) => kind switch
        {
            "item"   => what.Any(id => ItemNode(id) is var (node, isFunction) && node != null && EvolutionData.CanAcquire(d, node, isFunction)),
            "plants" => PlantCatalog.All.Any(p => what.Contains(p.group) && Overlaps(d, p)),
            "place"  => what.Any(w => WaterPlaces.Contains(w) ? InWater(d) : OnLand(d)),
            "use"    => AnimalActions.All.Any(a => what.Contains(a.id) && (a.species.Contains(d.id) || a.groups.Contains(d.group ?? "")
                                     || (!string.IsNullOrEmpty(a.ability) && Abilities.Of(d).Any(ab => ab.id == a.ability)))),
            _        => true,
        };

        private static readonly HashSet<string> WaterPlaces = new() { "SaltWater", "FreshWater", "Reef", "Seabed", "DeepSeabed", "Lakebed", "Vents" };

        private static bool Overlaps(SpeciesDefinition d, PlantDefinition p)
        {
            if (!Enum.TryParse(d.firstAge, true, out GeologicalAge first)) return true;
            var last = Enum.TryParse(d.lastAge, true, out GeologicalAge l) ? l : GeologicalAge.Quaternary;
            for (var a = first; a <= last; a++) if (p.AliveIn(a)) return true;
            return false;
        }

        // An item of either tree by id, and whether it is a Function
        private static (TreeNodeDefinition node, bool isFunction) ItemNode(string id)
        {
            var progression = ProgressionManager.Instance;
            if (progression == null) return (null, false);
            var f = progression.Morphology.Get(id);
            return f != null ? (f, true) : (progression.Ethology.Get(id), false);
        }

        // Broad kinds of plants: a task that lists two or more groups of one counts the whole kind
        // and names it as one (What, Names), so the gizzard's is "early land plants or algae", not
        // fourteen groups. Groups in none (flowering plants, grass, palms, fungi) stay as listed.
        private static readonly (string name, string[] groups)[] PlantKinds =
        {
            ("algae", new[] { "Green alga", "Red alga", "Brown alga", "Alga", "Charophyte", "Calcimicrobe", "Cyanobacteria", "Cyanobacterium",
                              "Calcareous alga", "Dasyclad", "Haptophyte alga", "Prasinophyte", "Sulphur bacteria", "Receptaculitid" }),
            ("early land plants", new[] { "Early land plant", "Early vascular plant", "Rhyniophyte", "Rhyniophytoid", "Zosterophyll", "Moss",
                              "Liverwort", "Hornwort", "Trimerophyte", "Nematophyte", "Gametophyte", "Horneophyte", "Polysporangiophyte",
                              "Barinophyte", "Euphyllophyte", "Soil crust" }),
            ("ferns and spore trees", new[] { "Lycopsid", "Horsetail", "Fern", "Tree fern", "Fern-like plant", "Cladoxylopsid",
                              "Iridopteridale", "Noeggerathiale", "Progymnosperm" }),
            ("early seed plants", new[] { "Seed fern", "Cordaitale", "Gigantopterid", "Seed-plant precursor", "Seed plant", "Pentoxylale" }),
            ("conifers and cycads", new[] { "Conifer", "Cycad", "Bennettitale", "Ginkgophyte", "Gnetophyte", "Gymnosperm", "Czekanowskiale", "Cycadophyte" }),
        };

        // The groups a task counts: its own, widened to the whole of each broad kind it names two of
        private static readonly Dictionary<TreeTask, List<string>> widened = new();
        private static List<string> What(TreeTask t)
        {
            if (t?.what == null) return new List<string>();
            if (t.kind != "plants") return t.what;
            if (widened.TryGetValue(t, out var w)) return w;
            w = new List<string>(t.what);
            foreach (var (_, groups) in PlantKinds)
                if (groups.Count(t.what.Contains) >= 2) w.AddRange(groups.Where(g => !w.Contains(g)));
            return widened[t] = w;
        }

        // What a task with `what` is shown as: "grass or sedges", "a syrinx or larynx"...; a broad
        // kind of plants it counts whole by its name
        private static string Names(string kind, List<string> what)
        {
            if (kind == "plants")
            {
                var kinds = PlantKinds.Where(k => k.groups.All(what.Contains)).ToList();
                what = what.Where(g => !kinds.Any(k => k.groups.Contains(g))).Concat(kinds.Select(k => k.name)).ToList();
            }
            var names = what.Select(w => kind switch
            {
                "item"  => ItemNode(w).node is TreeNodeDefinition n ? Loc.T(n.displayName) : w,
                "use"   => AnimalActions.Get(w) is ActionDefinition a ? Loc.T(a.name) : w,
                "place" => Loc.T(PlaceNames.TryGetValue(w, out var name) ? name : w),
                _       => Loc.T(w),
            }).Distinct().ToList();
            return string.Join(Loc.T(" or "), names);
        }

        private static readonly Dictionary<string, string> PlaceNames = new()
        {
            ["River"] = "rivers", ["Coast"] = "the coast", ["Cave"] = "caves", ["Karst"] = "karst", ["Mountain"] = "mountains",
            ["Hill"] = "hills", ["IceSheet"] = "ice sheets", ["Desert"] = "deserts", ["SaltLake"] = "salt lakes",
            ["Mesa"] = "cliffs and canyons", ["Canyon"] = "cliffs and canyons", ["Danxia"] = "cliffs and canyons", ["WhiteCliffs"] = "cliffs and canyons",
            ["Volcano"] = "volcanoes", ["Geothermal"] = "hot springs", ["Vents"] = "hydrothermal vents",
            ["DeepSeabed"] = "the deep seabed", ["Reef"] = "reefs", ["Wetland"] = "wetlands", ["CoalSwamp"] = "coal swamps",
            ["FreshWater"] = "lakes", ["Oasis"] = "oases", ["BroadleafForest"] = "forests", ["ConiferForest"] = "forests", ["Jungle"] = "forests",
        };

        // Whether `name` is on `cell`: its ground (the period's or its climate biome), feature or landform,
        // what lies beneath, a river, the coast
        private static bool PlaceIs(HexCell cell, string name)
        {
            if (cell?.Terrain == null) return false;
            switch (name)
            {
                case "River": return cell.HasRiver || cell.Floodplain;
                case "Coast":
                    var grid = HexGrid.Instance;
                    return grid != null && grid.GetNeighbors(cell).Any(n => n?.Terrain != null && n.Terrain.kind == TerrainKind.SaltWater) != (cell.Terrain.kind == TerrainKind.SaltWater);
            }
            return cell.Terrain.kind.ToString() == name || cell.Biome.ToString() == name || cell.Feature.ToString() == name
                || cell.Under.ToString() == name || cell.UnderFeature.ToString() == name || (name == "Mountain" && cell.IsMountain);
        }

        // The tasks with what to look for each turn (plants, place), from both trees
        private static List<TreeTask> watched;
        private static IEnumerable<TreeTask> Watched()
        {
            var progression = ProgressionManager.Instance;
            if (watched == null && progression != null)
                watched = progression.Morphology.Nodes.Concat(progression.Ethology.Nodes).Select(n => n.task)
                    .Where(t => t != null && t.kind is "plants" or "place" && t.what.Count > 0)
                    .GroupBy(Key).Select(g => g.First()).ToList();
            return watched ?? Enumerable.Empty<TreeTask>();
        }

        // What a task's count is kept under: "plants:Grass|Sedge"; a use, under each action's own
        private static string Key(TreeTask t) => t.kind + ":" + string.Join("|", t.what);

        private static bool Moves(SpeciesDefinition d) => SpeciesColonies.CanTravel(d);
        private static bool Lives(SpeciesDefinition d, params string[] kinds) => d.habitats != null && kinds.Any(d.habitats.Contains);
        private static bool InWater(SpeciesDefinition d) => Lives(d, "SaltWater", "FreshWater");
        private static bool OnLand(SpeciesDefinition d) => d.habitats != null && d.habitats.Any(h => h != "SaltWater" && h != "FreshWater");
        private static bool Hunts(SpeciesDefinition d) => FoodWeb.SourceOf(d) is FoodWeb.FoodSource.Prey or FoodWeb.FoodSource.ForageOrPrey;
        private static bool HasActions(SpeciesDefinition d) =>
            AnimalActions.All.Any(a => a.species.Contains(d.id) || a.groups.Contains(d.group ?? "")
                                    || (!string.IsNullOrEmpty(a.ability) && Abilities.Of(d).Any(ab => ab.id == a.ability)));

        private readonly Dictionary<(int player, string species), Dictionary<string, int>> counts = new();
        private readonly Dictionary<(int player, string species), HashSet<int>> visited = new();
        private readonly HashSet<(int player, string species)> dirty = new();
        private readonly Dictionary<ColonyGroup, int> escapedFrom = new(); // the attack (its turn) a group last got away from
        private int countedTurn = -1, mapSeed;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<TreeTasks>() != null) return;
            new GameObject("TreeTasks").AddComponent<TreeTasks>();
        }

        private void Awake()
        {
            if (Instance != null && Instance != this) { Destroy(gameObject); return; }
            Instance = this;
        }

        private void Start()
        {
            if (TurnManager.Instance != null) TurnManager.Instance.OnTurnBegin += OnTurnBegin;
            if (HexGrid.Instance != null) HexGrid.Instance.Generated += OnMapGenerated;
            if (PlayerManager.Instance != null) PlayerManager.Instance.PlayersChanged += Clear;
        }

        private void OnDestroy()
        {
            if (TurnManager.Instance != null) TurnManager.Instance.OnTurnBegin -= OnTurnBegin;
            if (HexGrid.Instance != null) HexGrid.Instance.Generated -= OnMapGenerated;
            if (PlayerManager.Instance != null) PlayerManager.Instance.PlayersChanged -= Clear;
            if (Instance == this) Instance = null;
        }

        // A different map is a different game (loading a save restores the counts right after)
        private void OnMapGenerated()
        {
            if (HexGrid.Instance.WorldSeed == mapSeed) return;
            mapSeed = HexGrid.Instance.WorldSeed;
            Clear();
        }

        private void Clear()
        {
            counts.Clear();
            visited.Clear();
            dirty.Clear();
            escapedFrom.Clear();
            countedTurn = -1;
        }

        private void LateUpdate()
        {
            if (dirty.Count > 0) Flush();
        }

        // ---------- Counting ----------

        private static int Turn => TurnManager.Instance != null ? TurnManager.Instance.CurrentTurn : 0;

        // `n` more of `kind` for g's player's species (nothing for wild groups)
        public static void Count(ColonyGroup g, string kind, int n = 1)
        {
            if (Instance == null || g == null || g.Owner == null || g.Definition == null || n <= 0) return;
            Instance.Add((g.Owner.Index, g.Definition.id), kind, n);
        }

        private void Add((int, string) key, string kind, int n)
        {
            if (!counts.TryGetValue(key, out var c)) counts[key] = c = new Dictionary<string, int>();
            c[kind] = (c.TryGetValue(kind, out int had) ? had : 0) + n;
            dirty.Add(key);
        }

        private void Peak((int, string) key, string kind, int value)
        {
            if (!counts.TryGetValue(key, out var c)) counts[key] = c = new Dictionary<string, int>();
            if (c.TryGetValue(kind, out int had) && had >= value) return;
            c[kind] = value;
            dirty.Add(key);
        }

        // A group walked `path` from `from` (ColonyGroup.MoveAlong)
        public static void Moved(ColonyGroup g, HexCell from, IReadOnlyList<HexCell> path)
        {
            if (Instance == null || g == null || g.Owner == null || g.Definition == null || path == null) return;
            var key = (g.Owner.Index, g.Definition.id);
            if (!Instance.visited.TryGetValue(key, out var seen)) Instance.visited[key] = seen = new HashSet<int>();
            if (from != null) seen.Add(Tile(from));
            var prev = from;
            foreach (var next in path)
            {
                if (next == null) continue;
                Instance.Add(key, "move", 1);
                Instance.Add(key, next.IsWater ? "move_water" : "move_land", 1);
                if (!next.IsWater && (next.IsMountain || next.Terrain.kind is TerrainKind.Hill or TerrainKind.Mountain)) Instance.Add(key, "move_rough", 1);
                if (prev != null && prev.IsWater != next.IsWater) Instance.Add(key, "shore", 1);
                if (seen.Add(Tile(next))) Instance.Add(key, "explore", 1);
                prev = next;
            }
            // moving off after being attacked this turn or the last: it got away
            if (g.LastAttackedTurn >= Turn - 1 && (!Instance.escapedFrom.TryGetValue(g, out int t) || t != g.LastAttackedTurn))
            {
                Instance.escapedFrom[g] = g.LastAttackedTurn;
                Instance.Add(key, "escape", 1);
            }
        }

        private static int Tile(HexCell c)
        {
            var (col, row) = c.Coordinates.ToOffsetCoordinates();
            return col * 4096 + row;
        }

        // Each turn, for each of the players' groups: where it is and how it is doing
        private void OnTurnBegin(int turn)
        {
            if (turn <= countedTurn) return;
            countedTurn = turn;
            var colonies = SpeciesColonies.Instance;
            if (colonies == null) return;
            var territory = TerritoryManager.Instance;
            var groups = new Dictionary<(int, string), int>();
            foreach (var g in colonies.Groups)
            {
                if (g == null || g.Owner == null || g.Definition == null || g.Cell == null) continue;
                var key = (g.Owner.Index, g.Definition.id);
                var cell = g.Cell;
                var kind = cell.Terrain != null ? cell.Terrain.kind : TerrainKind.Plain;
                groups[key] = (groups.TryGetValue(key, out int n) ? n : 0) + 1;
                Add(key, "live", 1);
                if (Diets.Starving(g)) Add(key, "hunger", 1); else Add(key, "fed", 1);
                if (cell.IsWater) Add(key, "water", 1); else Add(key, "land", 1);
                if (kind is TerrainKind.FreshWater or TerrainKind.Wetland || cell.HasRiver || cell.Floodplain) Add(key, "fresh", 1);
                if (kind is TerrainKind.Tundra or TerrainKind.IceSheet or TerrainKind.Mountain || cell.IsMountain) Add(key, "cold", 1);
                if (kind is TerrainKind.Desert or TerrainKind.Barren or TerrainKind.Steppe) Add(key, "dry", 1);
                if (kind is TerrainKind.Plain or TerrainKind.Steppe or TerrainKind.Savanna or TerrainKind.FernPrairie && !cell.IsForest) Add(key, "plains", 1);
                if (cell.IsForest || kind is TerrainKind.Rainforest or TerrainKind.CoalSwamp) Add(key, "forest", 1);
                bool home = territory != null && territory.OwnerOf(cell) == g.Owner;
                Add(key, home ? "home" : "away", 1);
                if (Combat.FriendNear(g, cell, null)) Add(key, "together", 1);
                // plants or places on or next to its tile, within its player's territory
                var near = new List<HexCell> { cell };
                if (HexGrid.Instance != null) near.AddRange(HexGrid.Instance.GetNeighbors(cell).Where(c => c != null));
                if (territory != null) near = near.Where(c => territory.OwnerOf(c) == g.Owner).ToList();
                foreach (var t in Watched())
                {
                    bool found = t.kind == "plants"
                        ? near.Any(c => c.Plants.Concat(c.UnderPlants).Any(p => p != null && What(t).Contains(p.group)))
                        : near.Any(c => t.what.Any(w => PlaceIs(c, w)));
                    if (found) Add(key, Key(t), 1);
                }
            }
            foreach (var (key, n) in groups) Peak(key, "groups", n);
            Flush();
        }

        // ---------- Tasks ----------

        public static bool Known(string kind) => kind != null && Kinds.ContainsKey(kind);

        // The task `def` has for `node`: its own, or what it gives way to if the species can't do it;
        // null for the free root items
        public static (string kind, int need) TaskOf(TreeNodeDefinition node, SpeciesDefinition def, int player)
        {
            if (node?.task == null || !Known(node.task.kind)) return (null, 0);
            var kind = node.task.kind;
            if (node.task.what != null && node.task.what.Count > 0)
            {
                if (def == null || PossibleWith(kind, def, What(node.task)))
                    return (kind, kind == "item" ? 1 : Discounted(node.task.count, def, player));
                kind = Known(node.task.or) ? node.task.or : "defend";
            }
            for (int i = 0; i < 6 && def != null; i++)
            {
                var k = Kinds[kind];
                if (k.possible == null || k.possible(def) || k.fallback == null) break;
                kind = k.fallback;
            }
            return (kind, Discounted(node.task.count, def, player));
        }

        private static int Discounted(int count, SpeciesDefinition def, int player)
        {
            float discount = def != null ? TraitBonuses.Effects(def, player).evolveDiscount : 0f;
            return Mathf.Max(1, Mathf.CeilToInt(count * (1f - discount)));
        }

        // How far `def` has come with `node`'s task, as TaskOf gives it
        private static int Progress(TreeNodeDefinition node, SpeciesDefinition def, int player, string kind)
        {
            var what = node.task.what;
            if (what == null || what.Count == 0 || kind != node.task.kind) return Have(player, def?.id, kind);
            switch (kind)
            {
                case "item":
                    var traits = EvolutionManager.Instance != null && def != null ? EvolutionManager.Instance.TraitsOf(player, def.id) : null;
                    return traits != null && what.Any(id => traits.functions.Contains(id) || traits.behaviors.Contains(id)) ? 1 : 0;
                case "use":
                    return what.Sum(id => Have(player, def?.id, "use:" + id));
                default:
                    return Have(player, def?.id, Key(node.task));
            }
        }

        public static int Have(int player, string species, string kind) =>
            Instance != null && species != null && kind != null && Instance.counts.TryGetValue((player, species), out var c) && c.TryGetValue(kind, out int n) ? n : 0;

        public static bool Done(TreeNodeDefinition node, SpeciesDefinition def, int player)
        {
            var (kind, need) = TaskOf(node, def, player);
            return kind == null || Progress(node, def, player, kind) >= need;
        }

        // "Move 12 tiles (5/12)"
        public static string Goal(TreeNodeDefinition node, SpeciesDefinition def, int player)
        {
            var (kind, need) = TaskOf(node, def, player);
            if (kind == null) return "";
            return Loc.F(Kinds[kind].goal, need, Names(kind, What(node.task))) + $" ({Mathf.Min(need, Progress(node, def, player, kind))}/{need})";
        }

        // "Tiles moved 5/12"
        public static string Short(TreeNodeDefinition node, SpeciesDefinition def, int player)
        {
            var (kind, need) = TaskOf(node, def, player);
            if (kind == null) return "";
            return $"{Loc.F(Kinds[kind].label, need, Names(kind, What(node.task)))} {Mathf.Min(need, Progress(node, def, player, kind))}/{need}";
        }

        // ---------- Acquiring ----------

        private void Flush()
        {
            var keys = dirty.ToList();
            dirty.Clear();
            foreach (var key in keys) Acquire(key.player, key.species);
        }

        // Gives the species every item whose task is done, whose prerequisites it has and whose period
        // has begun, and then the ones that opens up
        private static void Acquire(int player, string species)
        {
            var evolution = EvolutionManager.Instance;
            var progression = ProgressionManager.Instance;
            var def = GameDataLoader.GetSpecies(species);
            if (evolution == null || progression == null || def == null) return;
            var traits = evolution.TraitsOf(player, species);
            if (traits == null) return;
            var got = new List<(TreeNodeDefinition node, bool isFunction)>();
            bool more = true;
            for (int pass = 0; more && pass < 20; pass++)
            {
                more = false;
                more |= AcquireIn(progression.Morphology, true, traits.functions, def, player, got);
                more |= AcquireIn(progression.Ethology, false, traits.behaviors, def, player, got);
            }
            if (got.Count == 0) return;
            progression.ItemsAcquired();
            if (player == ProgressionManager.HumanIndex)
                foreach (var (node, isFunction) in got) Acquired?.Invoke(def, node, isFunction);
        }

        private static bool AcquireIn(ProgressionTree tree, bool isFunction, HashSet<string> owned, SpeciesDefinition def, int player, List<(TreeNodeDefinition, bool)> got)
        {
            bool any = false;
            foreach (var node in tree.Nodes)
            {
                if (!Known(node.task?.kind) || owned.Contains(node.id)) continue; // the free roots have none
                if (!EvolutionData.CanAcquire(def, node, isFunction) || !ProgressionManager.AgeAllows(node)) continue;
                if (node.prerequisites.Any(id => !owned.Contains(id) && EvolutionData.Blocks(def, tree.Get(id), isFunction))) continue;
                if (!Done(node, def, player)) continue;
                owned.Add(node.id);
                got.Add((node, isFunction));
                any = true;
            }
            return any;
        }

        // ---------- Saving ----------

        public List<TreeTaskSave> Capture() => counts.Keys.Union(visited.Keys).Select(key =>
        {
            var save = new TreeTaskSave { player = key.player, species = key.species };
            if (counts.TryGetValue(key, out var c))
                foreach (var (kind, n) in c) { save.kinds.Add(kind); save.counts.Add(n); }
            if (visited.TryGetValue(key, out var v)) save.visited.AddRange(v);
            return save;
        }).ToList();

        // saved: null in older saves (nothing counted yet)
        public void Restore(List<TreeTaskSave> saved, int turn)
        {
            Clear();
            countedTurn = turn;
            if (saved == null) return;
            foreach (var s in saved)
            {
                if (string.IsNullOrEmpty(s.species)) continue;
                var key = (s.player, s.species);
                var c = counts[key] = new Dictionary<string, int>();
                for (int i = 0; i < s.kinds.Count && i < s.counts.Count; i++) c[s.kinds[i]] = s.counts[i];
                if (s.visited.Count > 0) visited[key] = new HashSet<int>(s.visited);
            }
        }
    }
}
