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
        public string kind;  // the moment: TreeTasks.Kinds
        public int count;    // how many
        public string at;    // where or how it has to happen (TreeTasks.Contexts); none: anywhere
        public List<string> what = new(); // at plants or place, item, use: which (any one of them)
        public string or;    // item, use: the moment it gives way to if the species can't have it
    }

    // One player's counts for one of their species (saved)
    [Serializable]
    public class TreeTaskSave
    {
        public int player;
        public string species;
        public List<string> kinds = new();
        public List<int> counts = new();
        public List<string> grounds = new(); // the kinds of ground its groups have been on ("range")
    }

    // The Functions and Behaviors items aren't bought: a species acquires one by living through the
    // moments its real counterpart evolved it for. Each item has a task (TreeTask): a moment, how
    // many times, and often where or how it has to happen. Gills come from getting away in water,
    // lungs from finding food again in stagnant fresh water, live birth from giving birth in the
    // cold, siblicide from breeding while starving, armour from living through a bigger animal's
    // attack, the rumen from finding food again among grasses, pack hunting from howling...
    //
    //  - the moments (Kinds), counted as they happen, by each player's groups for their species
    //    (wild ones count for nobody): attacks, kills, prey eaten, foes poisoned or held; attacks
    //    lived through, getaways, fights with equals, close calls; poison thrown off, food found
    //    again after hunger, bad wounds rested off; births, bioworks built, centers settled;
    //    crossings between water and land, climbs, new kinds of ground; special actions used;
    //    the most groups at once; another item (the one brings the other on at once); and, looked
    //    at each turn and as groups move, a group under the ground or seabed or on high ground, a
    //    group next to another of its species, a Behaviors item had
    //  - where or how (Contexts), looked at only when the moment happens: in water, in the cold,
    //    at home, next to a friend, while starving, against a bigger animal, near some plants or
    //    some place on or next to its tile...
    //
    // Little is looked at turn by turn (the most groups, where they are), and nothing remembers
    // tiles: a species keeps a count for each moment and moment-with-place its items ask for, and
    // the kinds of ground it has been on.
    // Once an item's task is done, its prerequisites are had and its period has begun, the species
    // has it, at once, and the items after it follow if theirs are done too. A moment a species
    // can't have (prey for a grazer, land for a sea creature) gives way to another (Kind.fallback);
    // a place or plants it never meets are dropped, for more of the moment anywhere.
    // A new species, evolved or not, starts counting from nothing; the items it inherits stay.
    // Every task is done once: the moment happening one time (where it says) acquires the item, however
    // many times the data asks for (TreeTask.count is left for the tools).
    public class TreeTasks : MonoBehaviour
    {
        public static TreeTasks Instance { get; private set; }

        // An item the human player's species has just acquired by its task: a card tells of it (UI/DiscoveryPanel)
        public static event Action<SpeciesDefinition, TreeNodeDefinition, bool> Acquired;

        // What each moment is: a goal ("Attack {0} times"), a label for the count ("Attacks"), the
        // moment it gives way to, and whether a species can have it at all
        private readonly struct Kind
        {
            public readonly string goal, label, fallback;
            public readonly Func<SpeciesDefinition, bool> possible;
            public Kind(string goal, string label, string fallback = null, Func<SpeciesDefinition, bool> possible = null)
            { this.goal = goal; this.label = label; this.fallback = fallback; this.possible = possible; }
        }

        private static readonly Dictionary<string, Kind> Kinds = new()
        {
            ["attack"]     = new("Attack {0} times",                                 "Attacks"),
            ["kill"]       = new("Wipe out {0} groups",                              "Groups wiped out",       "attack"),
            ["eat"]        = new("Eat {0} prey",                                     "Prey eaten",             "famine",    Hunts),
            ["subdue"]     = new("Poison, stun or hold a foe {0} times",             "Foes subdued",           "attack"),
            ["defend"]     = new("Come through {0} fights, attacking or attacked",   "Fights come through"),
            ["escape"]     = new("Get away from a foe {0} times (move off from beside it, or slip an attack)", "Escapes", "defend", Moves),
            ["rival"]      = new("Fight an animal its own size {0} times",           "Fights with equals"),
            ["close_call"] = new("Come out of {0} fights badly hurt, attacking or attacked", "Close calls", "defend"),
            ["cure"]       = new("Throw off poison or infection {0} times",          "Poisonings thrown off"),
            ["famine"]     = new("Find food again after going hungry, {0} times",    "Hungry spells ended"),
            ["heal"]       = new("Rest off a bad wound {0} times",   "Wounds rested off"),
            ["reproduce"]  = new("Reproduce {0} times",                              "Births"),
            ["groups"]     = new("Have {0} groups of it at once",                    "Most groups at once"),
            ["build"]      = new("Build {0} bioworks",                               "Bioworks built",         "reproduce", d => Bioworks.For(d) != null),
            ["found"]      = new("Settle {0} habitat centers",                       "Centers settled",        "reproduce"),
            ["action"]     = new("Use its special actions {0} times",                "Special actions used",   "attack",    HasActions),
            ["cross"]      = new("Cross between water and land {0} times",           "Shore crossings",        "range",     d => Moves(d) && OnLand(d) && InWater(d)),
            ["climb"]      = new("Climb onto a hill or mountain {0} times",          "Climbs",                 "range",     d => Moves(d) && Lives(d, "Hill", "Mountain")),
            ["range"]      = new("Reach {0} kinds of ground it has never been on",   "New kinds of ground",    "defend",    Moves),
            // where its groups are, or what it has, looked at each turn and as groups move (Stand)
            ["burrow"]     = new("Have a group underground, on the seabed, or on a hill or mountain", "Groups underground or on high ground", "escape", CanBurrow),
            ["kin"]        = new("Have a group next to another group of its species", "Groups next to their own kind"),
            // dim: underground, on the seabed or lakebed, in forest, on or next to mountains; bright: the
            // sky, open land and water, the glow of undersea volcanoes and vents (Dim); the count is the two
            ["light"]      = new("Live both in dim light (underground, on the seabed, in forest, on or by mountains) and in bright light (the sky, open land and water, undersea volcanoes and vents)",
                                 "Dim and bright light"),
            ["behavior"]   = new("Acquire a Behaviors item",                         "Behaviors acquired"),
            // chosen moves rather than fights: groups in two opposite places at once or by turns
            // (TreeTask.what: two of SpanSides), standing a turn beside a hunter and not attacked, a
            // turn beside another kind of animal with no fight, groups side by side, coming home
            // from a long way out, and eating something poisonous (a plant it eats, or prey)
            ["span"]       = new("Live both {1}",                                    "Both {1}",               "range"),
            ["unharmed"]   = new("Stand a turn beside a hunter without being attacked, {0} times", "Hunters faced unharmed"),
            ["peace"]      = new("Spend a turn beside another kind of animal without a fight, {0} times", "Peaceful neighbours"),
            ["flock"]      = new("Have {0} groups side by side",                     "Groups side by side"),
            ["homing"]     = new("Come back to your territory after travelling 4 tiles outside it, {0} times", "Homecomings",       "range",     Moves),
            ["toxic"]      = new("Eat something poisonous {0} times: a poisonous plant on or next to its tile, or poisonous or venomous prey", "Poisonous meals",
                                 "famine", d => ToxicPlantsFor(d) || Hunts(d)),
            ["toxic_plant"] = new("Feed by a poisonous plant it eats, on or next to its tile, {0} times", "Poisonous plants eaten",
                                 "famine", ToxicPlantsFor), // (none before the Carboniferous: PlantToxins)
            ["toxic_prey"] = new("Attack or eat poisonous or venomous prey {0} times", "Poisonous prey taken",   "toxic_plant", Hunts),
            // defended food: a plant it eats on or next to its tile with that defense (PlantDefenses), or,
            // always the other way to do it, an animal with that defense attacked or eaten (DamageTypes)
            ["spiny"]      = new("Feed by a spiny plant it eats, on or next to its tile, or attack or eat a spiny animal, {0} times", "Spiny plants and animals taken", "attack"),
            ["silica"]     = new("Feed by a silica-rich plant it eats, on or next to its tile, or attack or eat a silica-armoured animal, {0} times", "Silica-hard food taken", "attack"),
            ["calcium"]    = new("Feed by a lime-hard plant it eats, on or next to its tile, or attack or eat a calcium-armoured animal, {0} times", "Lime-hard food taken", "attack"),
            // with what (TreeTask.what: {1} below), each giving way to its TreeTask.or
            ["item"]       = new("Acquire {1}",                                      "{1}"),
            ["use"]        = new("Use {1} {0} times",                                "Uses of {1}"),
        };

        // The goals as they read for a task done once (every task is, Resolve)
        private static readonly Dictionary<string, string> Once = new()
        {
            ["attack"]     = "Attack once",
            ["kill"]       = "Wipe out a group",
            ["eat"]        = "Eat prey once",
            ["subdue"]     = "Poison, stun or hold a foe once",
            ["defend"]     = "Come through a fight, attacking or attacked",
            ["escape"]     = "Get away from a foe once (move off from beside it, or slip an attack)",
            ["rival"]      = "Fight an animal its own size once",
            ["close_call"] = "Come out of a fight badly hurt, attacking or attacked",
            ["cure"]       = "Throw off poison or infection once",
            ["famine"]     = "Find food again after going hungry",
            ["heal"]       = "Rest off a bad wound once",
            ["reproduce"]  = "Reproduce once",
            ["groups"]     = "Have a group of it",
            ["build"]      = "Build a biowork",
            ["found"]      = "Settle a habitat center",
            ["action"]     = "Use one of its special actions once",
            ["cross"]      = "Cross between water and land once",
            ["climb"]      = "Climb onto a hill or mountain once",
            ["range"]      = "Reach a kind of ground it has never been on",
            ["use"]        = "Use {1} once",
            ["unharmed"]   = "Stand a turn beside a hunter without being attacked",
            ["peace"]      = "Spend a turn beside another kind of animal without a fight",
            ["homing"]     = "Come back to your territory after travelling 4 tiles outside it",
            ["toxic"]      = "Eat something poisonous: a poisonous plant on or next to its tile, or poisonous or venomous prey",
            ["toxic_plant"] = "Feed by a poisonous plant it eats, on or next to its tile",
            ["toxic_prey"] = "Attack or eat poisonous or venomous prey",
            ["spiny"]      = "Feed by a spiny plant it eats, on or next to its tile, or attack or eat a spiny animal",
            ["silica"]     = "Feed by a silica-rich plant it eats, on or next to its tile, or attack or eat a silica-armoured animal",
            ["calcium"]    = "Feed by a lime-hard plant it eats, on or next to its tile, or attack or eat a calcium-armoured animal",
        };

        public const int FlockSize = 3;    // groups side by side for "flock"
        public const int HomingSteps = 4;  // tiles walked outside its territory before a homecoming counts

        // The two places a "span" task asks its groups to have lived in (TreeTask.what: two of these):
        // what the goal says, whether a species ever gets there, and whether a cell is one
        private static readonly Dictionary<string, (string phrase, Func<SpeciesDefinition, bool> possible, Func<HexCell, bool> holds)> SpanSides = new()
        {
            ["cold"]    = ("in the cold",                (d) => Contexts["cold"].possible(d, null),  c => Contexts["cold"].holds(null, c, null, null)),
            ["warm"]    = ("in the tropics",             (d) => true,                                c => c.HasInputs && c.Inputs.lat < 0.3f),
            ["fresh"]   = ("in fresh water",             (d) => Lives(d, "FreshWater", "Wetland"),   c => KindOf(c) is TerrainKind.FreshWater or TerrainKind.Wetland || (c.IsWater && c.HasRiver)),
            ["salt"]    = ("in the sea",                 (d) => Lives(d, "SaltWater"),               c => KindOf(c) == TerrainKind.SaltWater),
            ["shallow"] = ("in shallow water",           (d) => InWater(d),                          c => c.IsWater && c.Under is UnderKind.Seabed or UnderKind.Lakebed),
            ["deep"]    = ("over the deep seabed",       (d) => Lives(d, "SaltWater"),               c => c.IsWater && c.Under == UnderKind.DeepSeabed),
            ["high"]    = ("on hills or mountains",      (d) => Lives(d, "Hill", "Mountain"),        c => Rough(c)),
            ["low"]     = ("in the lowlands",            (d) => OnLand(d),                           c => !c.IsWater && !Rough(c)),
        };

        // Where or how a moment has to happen: what the goal adds ({1}: the plants or places), whether
        // a species ever gets there, and whether it holds for group g on `cell` (foe: the other side
        // of a fight)
        private readonly struct Context
        {
            public readonly string phrase;
            public readonly Func<SpeciesDefinition, TreeTask, bool> possible;
            public readonly Func<ColonyGroup, HexCell, ColonyGroup, TreeTask, bool> holds;
            public Context(string phrase, Func<SpeciesDefinition, TreeTask, bool> possible, Func<ColonyGroup, HexCell, ColonyGroup, TreeTask, bool> holds)
            { this.phrase = phrase; this.possible = possible; this.holds = holds; }
        }

        private static readonly Dictionary<string, Context> Contexts = new()
        {
            ["water"]   = new("in water",                                   (d, _) => InWater(d),       (g, c, _, _) => c.IsWater),
            ["fresh"]   = new("in lakes or wetlands",                        (d, _) => Lives(d, "FreshWater", "Wetland"),
                              (g, c, _, _) => KindOf(c) is TerrainKind.FreshWater or TerrainKind.Wetland || c.HasRiver || c.Floodplain),
            ["land"]    = new("on land",                                    (d, _) => OnLand(d),        (g, c, _, _) => !c.IsWater),
            ["cold"]    = new("in the cold", (d, _) => InWater(d) || Lives(d, "Tundra", "IceSheet", "Mountain"),
                              (g, c, _, _) => KindOf(c) is TerrainKind.Tundra or TerrainKind.IceSheet or TerrainKind.Mountain || c.IsMountain
                                             || (c.IsWater && c.HasInputs && c.Inputs.lat > 0.6f)),
            ["dry"]     = new("in desert, barrens or steppe",               (d, _) => Lives(d, "Desert", "Barren", "Steppe"),
                              (g, c, _, _) => KindOf(c) is TerrainKind.Desert or TerrainKind.Barren or TerrainKind.Steppe),
            ["plains"]  = new("on open plains, steppe or savanna",          (d, _) => Lives(d, "Plain", "Steppe", "Savanna", "FernPrairie"),
                              (g, c, _, _) => KindOf(c) is TerrainKind.Plain or TerrainKind.Steppe or TerrainKind.Savanna or TerrainKind.FernPrairie && !c.IsForest),
            ["forest"]  = new("in forest or swamp",                         (d, _) => Lives(d, "Plain", "Hill", "Rainforest", "CoalSwamp", "Wetland"),
                              (g, c, _, _) => c.IsForest || KindOf(c) is TerrainKind.Rainforest or TerrainKind.CoalSwamp),
            ["rough"]   = new("on hills or mountains",                      (d, _) => Lives(d, "Hill", "Mountain"),
                              (g, c, _, _) => KindOf(c) is TerrainKind.Hill or TerrainKind.Mountain || c.IsMountain),
            ["home"]    = new("in your territory",                          (d, _) => true,             (g, c, _, _) => Home(g, c)),
            ["away"]    = new("outside your territory",                     (d, _) => Moves(d),         (g, c, _, _) => !Home(g, c)),
            ["crowd"]   = new("next to another of your groups",             (d, _) => true,             (g, c, _, _) => Combat.FriendNear(g, c, null)),
            ["hungry"]  = new("while starving",                             (d, _) => true,             (g, c, _, _) => Diets.Starving(g)),
            ["wounded"] = new("while under half its HP",                    (d, _) => true,             (g, c, _, _) => g.Hp < 0.5f * g.MaxHp),
            ["bigger"]  = new("against a bigger animal",                    (d, _) => true,             (g, c, foe, _) => foe != null && Combat.SizeRatio(g, foe) < 0.8f),
            ["plants"]  = new("near {1}",                                   (d, t) => PlantCatalog.All.Any(p => What(t).Contains(p.group) && Overlaps(d, p)),
                              (g, c, _, t) => Near(c).Any(n => n.Plants.Concat(n.UnderPlants).Any(p => p != null && What(t).Contains(p.group)))),
            ["place"]   = new("near {1}",                                   (d, t) => t.what.Any(w => WaterPlaces.Contains(w) ? InWater(d) : OnLand(d)),
                              (g, c, _, t) => Near(c).Any(n => t.what.Any(w => PlaceIs(n, w)))),
        };

        private static TerrainKind KindOf(HexCell c) => c.Terrain != null ? c.Terrain.kind : TerrainKind.Plain;
        private static bool Home(ColonyGroup g, HexCell c) => TerritoryManager.Instance != null && TerritoryManager.Instance.OwnerOf(g, c) == g.Owner;

        private static IEnumerable<HexCell> Near(HexCell c)
        {
            yield return c;
            if (HexGrid.Instance == null) yield break;
            foreach (var n in HexGrid.Instance.GetNeighbors(c)) if (n != null) yield return n;
        }

        // Whether `def` can have an item or use moment at all (else it gives way to TreeTask.or)
        private static bool PossibleWith(string kind, SpeciesDefinition d, List<string> what) => kind switch
        {
            "item"   => what.Any(id => ItemNode(id) is var (node, isFunction) && node != null && EvolutionData.CanAcquire(d, node, isFunction)),
            "use"    => AnimalActions.All.Any(a => what.Contains(a.id) && (a.species.Contains(d.id) || a.groups.Contains(d.group ?? "")
                                     || (!string.IsNullOrEmpty(a.ability) && Abilities.Of(d).Any(ab => ab.id == a.ability)))),
            "span"   => what.Count == 2 && what.All(s => SpanSides.TryGetValue(s, out var side) && side.possible(d)),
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

        // An item of either tree by id, and whether it is a Function (without a game, as in the
        // editor's tools, from the trees loaded on their own)
        private static ProgressionTree looseMorphology, looseEthology;
        private static (TreeNodeDefinition node, bool isFunction) ItemNode(string id)
        {
            var progression = ProgressionManager.Instance;
            var morphology = progression != null ? progression.Morphology : looseMorphology ??= ProgressionTree.Load("Functions", "Data/morphology");
            var ethology   = progression != null ? progression.Ethology   : looseEthology   ??= ProgressionTree.Load("Behaviors", "Data/ethology");
            var f = morphology.Get(id);
            return f != null ? (f, true) : (ethology.Get(id), false);
        }
        // Broad kinds of plants: a task that lists two or more groups of one counts the whole kind
        // and names it as one (What, Names), so the gizzard's is "early land plants or algae", not
        // fourteen groups. Groups in none (flowering plants, grass, palms, fungi, nematophytes) stay as listed.
        private static readonly (string name, string[] groups)[] PlantKinds =
        {
            ("algae", new[] { "Green alga", "Red alga", "Brown alga", "Alga", "Charophyte", "Calcimicrobe", "Cyanobacteria", "Cyanobacterium",
                              "Calcareous alga", "Dasyclad", "Haptophyte alga", "Prasinophyte", "Sulphur bacteria", "Receptaculitid",
                              "Conjugating green alga", "Microbial mat", "Microbialite", "Problematicum" }),
            ("early land plants", new[] { "Early land plant", "Early vascular plant", "Rhyniophyte", "Rhyniophytoid", "Zosterophyll", "Moss",
                              "Liverwort", "Hornwort", "Trimerophyte", "Gametophyte", "Horneophyte", "Polysporangiophyte",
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
            if (t.at != "plants") return t.what;
            if (widened.TryGetValue(t, out var w)) return w;
            w = new List<string>(t.what);
            foreach (var (_, groups) in PlantKinds)
                if (groups.Count(t.what.Contains) >= 2) w.AddRange(groups.Where(g => !w.Contains(g)));
            return widened[t] = w;
        }

        private const int MaxNames = 2; // a task names no more than this many plants, places or items

        // What a task with `what` is shown as: "grass or sedges", "a syrinx or larynx"...; a broad
        // kind of plants it counts whole by its name
        private static string Names(string kind, List<string> what)
        {
            if (what == null || what.Count == 0) return "";
            if (kind == "plants")
            {
                var kinds = PlantKinds.Where(k => k.groups.All(what.Contains)).ToList();
                what = what.Where(g => !kinds.Any(k => k.groups.Contains(g))).Concat(kinds.Select(k => k.name)).ToList();
            }
            if (kind == "span")
                return string.Join(Loc.T(" and "), what.Select(w => Loc.T(SpanSides.TryGetValue(w, out var side) ? side.phrase : w)));
            var names = what.Select(w => kind switch
            {
                "item"  => ItemNode(w).node is TreeNodeDefinition n ? Loc.T(n.displayName) : w,
                "use"   => AnimalActions.Get(w) is ActionDefinition a ? Loc.T(a.name) : w,
                "place" => Loc.T(PlaceNames.TryGetValue(w, out var name) ? name : w),
                _       => Loc.T(w),
            }).Distinct().ToList();
            if (names.Count > MaxNames) return string.Join(Loc.T(" or "), names.Take(MaxNames)) + "…"; // the rest: in the item's own text
            return string.Join(Loc.T(" or "), names);
        }

        private static readonly Dictionary<string, string> PlaceNames = new()
        {
            ["River"] = "rivers", ["Coast"] = "the coast", ["Cave"] = "caves", ["Karst"] = "karst", ["Mountain"] = "mountains",
            ["Hill"] = "hills", ["IceSheet"] = "ice sheets", ["Desert"] = "deserts", ["SaltLake"] = "salt lakes",
            ["Mesa"] = "cliffs and canyons", ["Danxia"] = "cliffs and canyons", ["WhiteCliffs"] = "cliffs and canyons",
            ["Volcano"] = "volcanoes", ["Geothermal"] = "hot springs", ["Vents"] = "hydrothermal vents",
            ["DeepSeabed"] = "the deep seabed", ["Seabed"] = "the seabed", ["Lakebed"] = "lakebeds", ["SaltWater"] = "the open sea", ["Reef"] = "reefs", ["Wetland"] = "wetlands", ["CoalSwamp"] = "coal swamps",
            ["FreshWater"] = "lakes", ["Oasis"] = "oases", ["BroadleafForest"] = "forests", ["ConiferForest"] = "forests", ["Jungle"] = "forests",
            ["Plain"] = "plains", ["Steppe"] = "steppe", ["Savanna"] = "savanna", ["Tundra"] = "tundra", ["Rainforest"] = "rainforest",
        };

        // Whether `name` is on `cell`: its ground (the period's or its climate biome), feature or landform,
        // what lies beneath, a river, the coast
        public static string PlaceName(string name) => Loc.T(PlaceNames.TryGetValue(name, out var n) ? n : name);

        public static bool PlaceIs(HexCell cell, string name)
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

        // The tasks of both trees that ask for a moment somewhere or some way, by moment: what to look at
        // when that moment happens
        private static Dictionary<string, List<TreeTask>> placed;
        private static List<TreeTask> Placed(string kind)
        {
            var progression = ProgressionManager.Instance;
            if (placed == null && progression != null)
                placed = progression.Morphology.Nodes.Concat(progression.Ethology.Nodes).Select(n => n.task)
                    .Where(t => t != null && !string.IsNullOrEmpty(t.at) && Contexts.ContainsKey(t.at))
                    .GroupBy(Key).Select(g => g.First())
                    .GroupBy(t => t.kind).ToDictionary(g => g.Key, g => g.ToList());
            return placed != null && placed.TryGetValue(kind, out var list) ? list : null;
        }

        // What a task's count is kept under: "escape", "escape@water", "famine@plants:Grass|Sedge"
        private static string Key(TreeTask t) => Key(t.kind, t.at, t.what);
        private static string Key(string kind, string at, List<string> what) =>
            string.IsNullOrEmpty(at) ? kind : kind + "@" + at + (what != null && what.Count > 0 && at is "plants" or "place" ? ":" + string.Join("|", what) : "");

        private static bool Moves(SpeciesDefinition d) => SpeciesColonies.CanTravel(d);
        private static bool Lives(SpeciesDefinition d, params string[] kinds) => d.habitats != null && kinds.Any(d.habitats.Contains);
        private static bool InWater(SpeciesDefinition d) => Lives(d, "SaltWater", "FreshWater");
        private static bool OnLand(SpeciesDefinition d) => d.habitats != null && d.habitats.Any(h => h != "SaltWater" && h != "FreshWater");
        // can get onto the seabed or into the soil (Bottom), or onto high ground
        private static bool CanBurrow(SpeciesDefinition d) =>
            Niches.OnSeabed(d) || Niches.InSoil(d) || Niches.IsBurrower(d) || Lives(d, "Hill", "Mountain")
            || (InWater(d) && d.sizeCm >= 1f && Niches.MainDiet(d) is Niche.Herbivore or Niche.Scavenger); // bottom grazers and scavengers
        private static bool Hunts(SpeciesDefinition d) => FoodWeb.SourceOf(d) is FoodWeb.FoodSource.Prey or FoodWeb.FoodSource.ForageOrPrey;
        private static bool HasActions(SpeciesDefinition d) =>
            AnimalActions.All.Any(a => a.species.Contains(d.id) || a.groups.Contains(d.group ?? "")
                                    || (!string.IsNullOrEmpty(a.ability) && Abilities.Of(d).Any(ab => ab.id == a.ability)));

        private readonly Dictionary<(int player, string species), Dictionary<string, int>> counts = new();
        private readonly Dictionary<(int player, string species), HashSet<string>> grounds = new();
        private readonly HashSet<(int player, string species)> dirty = new();
        private readonly Dictionary<ColonyGroup, int> escapedFrom = new(); // the attack (its turn) a group last got away from
        private readonly Dictionary<ColonyGroup, int> slippedAway = new(); // the turn a group last slipped away from a foe beside it
        private readonly Dictionary<ColonyGroup, int> attackedOn = new();  // the turn a group last attacked ("peace")
        private readonly Dictionary<ColonyGroup, int> awaySteps = new();   // tiles a group has walked outside its territory since it was last home ("homing")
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
            grounds.Clear();
            dirty.Clear();
            escapedFrom.Clear();
            slippedAway.Clear();
            attackedOn.Clear();
            awaySteps.Clear();
            countedTurn = -1;
        }

        private void LateUpdate()
        {
            if (dirty.Count == 0) return;
            if (TurnManager.Restoring) { dirty.Clear(); return; } // a save being put back: nothing is acquired by it
            Flush();
        }

        // ---------- Counting ----------

        private static int Turn => TurnManager.Instance != null ? TurnManager.Instance.CurrentTurn : 0;

        // A moment for g's player's species (nothing for wild groups): `kind` happened to g, on `at`
        // (its own tile if none), against `foe` if it was a fight; counted anywhere, and under each
        // place or way an item asks it for that holds right now
        public static void Count(ColonyGroup g, string kind, ColonyGroup foe = null, HexCell at = null)
        {
            if (Instance == null || g == null || g.Owner == null || g.Definition == null) return;
            if (TurnManager.Restoring) return; // a save being put back (a group's turn begun again as it returns, ColonyGroup.RestoreCombat): its counts are the save's
            var key = (g.Owner.Index, g.Definition.id);
            Instance.Add(key, kind, 1);
            if (kind == "attack") Instance.attackedOn[g] = Turn;
            // attacking or eating a poisonous or venomous animal: a poisonous meal
            if (kind is "attack" or "eat" && foe != null && Poisonous(foe)) { Count(g, "toxic_prey", foe, at); Count(g, "toxic", foe, at); }
            // attacking or eating an animal with a defense a plant can have too: defended food
            if (kind is "attack" or "eat" && foe != null)
                foreach (var (moment, _, defense) in Defended)
                    if (HasDefense(foe, defense)) Count(g, moment, foe, at);
            var cell = at ?? g.Cell;
            if (cell == null || Placed(kind) is not List<TreeTask> tasks) return;
            foreach (var t in tasks)
                if (Contexts[t.at].holds(g, cell, foe, t)) Instance.Add(key, Key(t), 1);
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

        private static bool Rough(HexCell c) => c != null && !c.IsWater && (c.IsMountain || KindOf(c) is TerrainKind.Hill or TerrainKind.Mountain);

        // A group walked `path` from `from` (ColonyGroup.MoveAlong): crossings between water and land,
        // climbs from low ground onto a hill or mountain, kinds of ground its species never was on
        public static void Moved(ColonyGroup g, HexCell from, IReadOnlyList<HexCell> path)
        {
            if (Instance == null || g == null || g.Owner == null || g.Definition == null || path == null) return;
            if (TurnManager.Restoring) return;
            var key = (g.Owner.Index, g.Definition.id);
            if (!Instance.grounds.TryGetValue(key, out var seen)) Instance.grounds[key] = seen = new HashSet<string>();
            if (from != null) NewGround(seen, from);
            var prev = from;
            foreach (var next in path)
            {
                if (next == null || next.Terrain == null) continue;
                if (prev != null && prev.IsWater != next.IsWater) Count(g, "cross", null, next);
                if (prev != null && !Rough(prev) && Rough(next)) Count(g, "climb", null, next);
                if (NewGround(seen, next)) Count(g, "range", null, next);
                // out of its territory and back: a homecoming once it walked far enough outside
                int away = Instance.awaySteps.TryGetValue(g, out int s) ? s : 0;
                if (!Home(g, next)) Instance.awaySteps[g] = away + 1;
                else
                {
                    if (away >= HomingSteps) Count(g, "homing", null, next);
                    Instance.awaySteps.Remove(g);
                }
                prev = next;
            }
            Instance.Stand(key);
            // moving off after being attacked this turn or the last: it got away
            if (g.LastAttackedTurn >= Turn - 1 && (!Instance.escapedFrom.TryGetValue(g, out int t) || t != g.LastAttackedTurn))
            {
                Instance.escapedFrom[g] = g.LastAttackedTurn;
                Count(g, "escape", g.LastAttacker);
            }
            // or of its own accord: from beside a foe that could fight it to where none is, once a turn
            else if (path.Count > 0 && FoeBeside(g, from) is ColonyGroup foe && FoeBeside(g, path[path.Count - 1]) == null
                     && (!Instance.slippedAway.TryGetValue(g, out int last) || last != Turn))
            {
                Instance.slippedAway[g] = Turn;
                Count(g, "escape", foe);
            }
        }

        // a group of another side on or next to `cell` that could attack g
        private static ColonyGroup FoeBeside(ColonyGroup g, HexCell cell)
        {
            var colonies = SpeciesColonies.Instance;
            if (cell == null || colonies == null || HexGrid.Instance == null) return null;
            foreach (var c in HexGrid.Instance.GetNeighbors(cell).Prepend(cell))
            {
                if (c == null) continue;
                foreach (var o in colonies.GroupsAt(c))
                    if (o != g && !SpeciesColonies.SameSide(o.Owner, g.Owner) && Combat.CanFight(o, g)) return o;
            }
            return null;
        }

        // A kind of ground or landform: the cell's terrain, and its forest, oasis, volcano or landform if
        // it has one; in water also the bottom under it (sunlit seabed, dark deep seabed, lakebed, sea cave),
        // its undersea volcano, vents or geothermal field, and a stromatolite floor, so a sea creature
        // finds new kinds as a land one does
        private static bool NewGround(HashSet<string> seen, HexCell c)
        {
            if (c?.Terrain == null) return false;
            bool added = seen.Add(c.Terrain.kind.ToString());
            // (a reef is a bioworks players build, not a kind of ground: it doesn't count)
            if (c.Feature is not (TerrainFeature.None or TerrainFeature.Reef)) added |= seen.Add(c.Feature.ToString());
            if (c.IsWater)
            {
                added |= seen.Add("under:" + c.Under);
                if (c.UnderFeature != UnderFeature.None) added |= seen.Add("under:" + c.UnderFeature);
                if (HexGrid.Instance != null && HexGrid.Instance.ShowsStromatoliteFloor(c)) added |= seen.Add("floor:stromatolites");
            }
            return added;
        }

        // Each turn: the most groups each species has had at once (the one count kept by turn)
        private void OnTurnBegin(int turn)
        {
            if (turn <= countedTurn || TurnManager.Restoring) return; // (loading: Restore sets the turn and its counts)
            countedTurn = turn;
            var colonies = SpeciesColonies.Instance;
            if (colonies == null) return;
            var groups = new Dictionary<(int, string), int>();
            var placedGroups = new Dictionary<((int, string), string), int>(); // and those somewhere or some way ("groups@water")
            var tasks = Placed("groups");
            foreach (var g in colonies.Groups)
            {
                if (g == null || g.Owner == null || g.Definition == null) continue;
                var key = (g.Owner.Index, g.Definition.id);
                groups[key] = (groups.TryGetValue(key, out int n) ? n : 0) + 1;
                if (g.Cell != null) TurnMoments(g, turn);
                if (tasks == null || g.Cell == null) continue;
                foreach (var t in tasks)
                    if (Contexts[t.at].holds(g, g.Cell, null, t))
                        placedGroups[(key, Key(t))] = (placedGroups.TryGetValue((key, Key(t)), out int m) ? m : 0) + 1;
            }
            foreach (var (key, n) in groups) { Peak(key, "groups", n); Stand(key); }
            foreach (var ((key, kind), n) in placedGroups) Peak(key, kind, n);
            Flush();
        }

        // How g spent the turn just ended (its owner's groups, at the start of each turn): beside a
        // hunter that could take it and was not attacked ("unharmed"); beside another kind of
        // animal with no fight either way ("peace": the neighbour is the foe the places are looked at
        // against, so "bigger" means a bigger neighbour); by a poisonous plant it eats ("toxic")
        private void TurnMoments(ColonyGroup g, int turn)
        {
            var colonies = SpeciesColonies.Instance;
            if (colonies == null || HexGrid.Instance == null) return;
            bool attacked = g.LastAttackedTurn >= turn - 1;
            bool attacking = attackedOn.TryGetValue(g, out int a) && a >= turn - 1;
            ColonyGroup hunter = null, neighbour = null;
            foreach (var c in Near(g.Cell))
                foreach (var o in colonies.GroupsAt(c))
                {
                    if (o == null || o == g || o.Definition == null || o.Definition.id == g.Definition.id) continue;
                    if (neighbour == null || Combat.SizeRatio(o, neighbour) > 1f) neighbour = o; // the biggest ("peace" beside a bigger animal)
                    if (hunter == null && !SpeciesColonies.SameSide(o.Owner, g.Owner) && Hunts(o.Definition) && Combat.CanFight(o, g)
                        && Combat.SizeRatio(o, g) >= 0.8f) hunter = o;
                }
            if (hunter != null && !attacked) Count(g, "unharmed", hunter);
            if (neighbour != null && !attacked && !attacking) Count(g, "peace", neighbour);
            if (ToxicPlantNear(g.Definition, g.Cell))
            {
                Count(g, "toxic_plant");
                Count(g, "toxic");
            }
            foreach (var (moment, tag, _) in Defended)
                if (DefendedPlantNear(g.Definition, g.Cell, tag)) Count(g, moment);
        }

        // Its poison or venom (Abilities): what makes it a poisonous meal
        private static bool Poisonous(ColonyGroup g) =>
            Abilities.Has(g, Abilities.Poisonous) || Abilities.Has(g, Abilities.Venom)
            || Abilities.Has(g, Abilities.ChemicalSpray) || Abilities.Has(g, Abilities.StingingCells);

        // Where a species' groups are and what it has, kept as the most at once (or once seen): whether
        // they have lived in dim light and in bright light ("light", Dim), its groups under
        // the ground or on the seabed or lakebed (not swimming in the water) or on a hill or mountain ("burrow"), its groups
        // on or next to the tile of another group of its species, anyone's or wild ("kin"), and the
        // Behaviors items it has beyond the free roots, innate ones too ("behavior")
        private void Stand((int player, string species) key)
        {
            var colonies = SpeciesColonies.Instance;
            if (colonies == null) return;
            int burrowed = 0, kin = 0;
            bool dim = false, bright = false;
            var spanned = new HashSet<string>();
            var mine = new List<ColonyGroup>();
            bool kinDone = Have(key.player, key.species, "kin") > 0;
            foreach (var g in colonies.Groups)
            {
                if (g == null || g.Owner == null || g.Definition == null || g.Cell == null) continue;
                if (g.Owner.Index != key.player || g.Definition.id != key.species) continue;
                if (Bottom(g) || Rough(g.Cell)) burrowed++;
                if (!kinDone && KinNear(g)) kin++;
                if (Dim(g)) dim = true; else bright = true;
                foreach (var (side, s) in SpanSides) if (s.holds(g.Cell)) spanned.Add(side);
                mine.Add(g);
            }
            foreach (var side in spanned) Peak(key, "span@" + side, 1);
            Peak(key, "flock", LargestFlock(mine));
            if (Placed("flock") is List<TreeTask> flocks) // side by side somewhere or some way ("flock@water"): those groups only
                foreach (var t in flocks) Peak(key, Key(t), LargestFlock(mine.Where(g => Contexts[t.at].holds(g, g.Cell, null, t)).ToList()));
            Peak(key, "burrow", burrowed);
            if (!kinDone) Peak(key, "kin", kin);
            if (dim) Peak(key, "light@dim", 1);
            if (bright) Peak(key, "light@bright", 1);
            Peak(key, "light", Have(key.player, key.species, "light@dim") + Have(key.player, key.species, "light@bright"));
            Peak(key, "behavior", Behaviors(key.player, key.species));
        }

        // The most of these groups side by side: on one tile or neighbouring ones, linked up
        private static int LargestFlock(List<ColonyGroup> groups)
        {
            int best = 0;
            var left = new HashSet<ColonyGroup>(groups);
            while (left.Count > 0)
            {
                var first = left.First();
                left.Remove(first);
                var queue = new Queue<ColonyGroup>();
                queue.Enqueue(first);
                int size = 0;
                while (queue.Count > 0)
                {
                    var g = queue.Dequeue();
                    size++;
                    var near = Near(g.Cell).ToList();
                    foreach (var o in left.Where(o => near.Contains(o.Cell)).ToList()) { left.Remove(o); queue.Enqueue(o); }
                }
                best = Mathf.Max(best, size);
            }
            return best;
        }

        // On the seabed or lakebed or in the soil: not the open water of the under layer (plankton, swimmers)
        private static bool Bottom(ColonyGroup g) =>
            g.Niche is Niche.Underground or Niche.Benthic or Niche.Grazer || (g.Niche == Niche.FilterFeeder && Niches.OnSeabed(g.Definition));

        // Whether g lives in dim light ("light"): under the ground or on the seabed or lakebed, but for
        // the glow of an undersea volcano or vents; on land in forest or swamp forest, or on or next to
        // mountains. Anywhere else is bright: the sky, open land, the water's surface
        private static bool Dim(ColonyGroup g)
        {
            var c = g.Cell;
            switch (g.Layer)
            {
                case MapLayer.Sky:   return false;
                case MapLayer.Under: return c.UnderFeature is UnderFeature.None or UnderFeature.Trench; // a trench has no glow of its own
                default:             return !c.IsWater && (c.IsForest || KindOf(c) is TerrainKind.Rainforest or TerrainKind.CoalSwamp
                                                           || Near(c).Any(n => n.IsMountain || KindOf(n) == TerrainKind.Mountain));
            }
        }

        private static bool KinNear(ColonyGroup g) =>
            Near(g.Cell).Any(c => SpeciesColonies.Instance.GroupsAt(c).Any(o => o != null && o != g && o.Definition != null && o.Definition.id == g.Definition.id));

        // The Behaviors items a species has that aren't free roots (those have no task)
        private static int Behaviors(int player, string species)
        {
            var traits = EvolutionManager.Instance != null ? EvolutionManager.Instance.TraitsOf(player, species) : null;
            var ethology = ProgressionManager.Instance != null ? ProgressionManager.Instance.Ethology : null;
            return traits == null || ethology == null ? 0 : traits.behaviors.Count(id => Known(ethology.Get(id)?.task?.kind));
        }

        // ---------- Tasks ----------

        public static bool Known(string kind) => kind != null && Kinds.ContainsKey(kind);

        // The task `def` has for `node`: its moment and where, or what it gives way to if the species
        // can't have it (a place it never reaches is dropped, for more of the moment anywhere);
        // null for the free root items
        public static (string kind, int need) TaskOf(TreeNodeDefinition node, SpeciesDefinition def, int player)
        {
            var (kind, _, need) = Resolve(node, def, player);
            return (kind, need);
        }

        private static (string kind, string at, int need) Resolve(TreeNodeDefinition node, SpeciesDefinition def, int player)
        {
            var task = node?.task;
            if (task == null || !Known(task.kind)) return (null, null, 0);
            var kind = task.kind;
            string at = Contexts.ContainsKey(task.at ?? "") ? task.at : null;
            int count = task.count;
            if (kind is "item" or "use" or "span")
            {
                if (def == null || PossibleWith(kind, def, task.what))
                    return (kind, kind == "span" ? at : null, kind == "span" ? 2 : 1);
                kind = Known(task.or) && task.or is not ("item" or "use" or "span") ? task.or : kind == "span" ? "range" : "defend";
            }
            // something poisonous: plants for a plant eater, prey for a hunter, either for an omnivore
            if (kind == "toxic" && def != null && FoodWeb.SourceOf(def) != FoodWeb.FoodSource.ForageOrPrey)
                kind = Hunts(def) ? "toxic_prey" : "toxic_plant";
            for (int i = 0; i < 6 && def != null; i++)
            {
                var k = Kinds[kind];
                if (k.possible == null || k.possible(def) || k.fallback == null) break;
                kind = k.fallback;
                at = null;
            }
            if (at != null && def != null && !Contexts[at].possible(def, task)) at = null; // anywhere
            // once, whatever the count; light alone counts its two kinds (dim and bright), each once,
            // and a flock its groups side by side
            return (kind, at, kind == "light" ? 2 : kind == "flock" ? FlockSize : 1);
        }

        // How far `def` has come with `node`'s task, as Resolve gives it
        private static int Progress(TreeNodeDefinition node, SpeciesDefinition def, int player, string kind, string at)
        {
            var what = node.task.what;
            switch (kind)
            {
                case "item":
                    var traits = EvolutionManager.Instance != null && def != null ? EvolutionManager.Instance.TraitsOf(player, def.id) : null;
                    return traits != null && what.Any(id => traits.functions.Contains(id) || traits.behaviors.Contains(id)) ? 1 : 0;
                case "use":
                    return what.Sum(id => Have(player, def?.id, "use:" + id));
                case "span": // each of its two places once
                    return what.Count(s => Have(player, def?.id, "span@" + s) > 0);
                case "behavior": // as it is now, so items acquired together follow at once
                    return def == null ? 0 : Behaviors(player, def.id);
                default: // (a poisonous meal counts under "toxic" too, so its place is kept there: Count)
                    return Have(player, def?.id, Key(node.task.kind == "toxic" ? "toxic" : kind, at, what));
            }
        }

        public static int Have(int player, string species, string kind) =>
            Instance != null && species != null && kind != null && Instance.counts.TryGetValue((player, species), out var c) && c.TryGetValue(kind, out int n) ? n : 0;

        // The task `def` has for `node` before any item makes it cheaper, for tools (Editor/TreeTheoryExport)
        public static (string kind, string at, int need) TaskFor(TreeNodeDefinition node, SpeciesDefinition def) => Resolve(node, def, -1);

        public static bool Done(TreeNodeDefinition node, SpeciesDefinition def, int player)
        {
            var (kind, at, need) = Resolve(node, def, player);
            return kind == null || Progress(node, def, player, kind, at) >= need;
        }

        // Where or how, as the goal says it: "in water", "near grass or sedges"
        private static string Where(TreeNodeDefinition node, string at) =>
            at == null ? null : Loc.F(Contexts[at].phrase, 0, Names(at, What(node.task)));

        // "Get away from an attacker 3 times, in water (1/3)"
        public static string Goal(TreeNodeDefinition node, SpeciesDefinition def, int player)
        {
            var (kind, at, need) = Resolve(node, def, player);
            if (kind == null) return "";
            var goal = Loc.F(need == 1 && Once.TryGetValue(kind, out var once) ? once : Kinds[kind].goal, need, Names(kind, What(node.task)));
            if (at != null) goal = Loc.F("{0}, {1}", goal, Where(node, at));
            return goal + $" ({Mathf.Min(need, Progress(node, def, player, kind, at))}/{need})";
        }

        // "Escapes · in water 1/3"
        public static string Short(TreeNodeDefinition node, SpeciesDefinition def, int player)
        {
            var (kind, at, need) = Resolve(node, def, player);
            if (kind == null) return "";
            var label = Loc.F(Kinds[kind].label, need, Names(kind, What(node.task)));
            if (at != null) label += " · " + Where(node, at);
            return $"{label} {Mathf.Min(need, Progress(node, def, player, kind, at))}/{need}";
        }

        // ---------- Where on the map (the Tasks lens, World/MapLens) ----------

        // The items g's species can acquire next (not had, not switched off, their prerequisites
        // had) whose task is not done yet and can be got on along on some tiles rather than others,
        // each with those tiles: where it holds (the place or way its task asks, for one that asks
        // where), the places of a "span" not yet lived in, a poisonous plant it eats, poisonous prey,
        // a hunter, another kind of animal. Tasks that count anywhere aren't here.
        public static List<(TreeNodeDefinition node, Func<HexCell, bool> where)> Spots(ColonyGroup g)
        {
            var list = new List<(TreeNodeDefinition, Func<HexCell, bool>)>();
            var evolution = EvolutionManager.Instance;
            var progression = ProgressionManager.Instance;
            if (g?.Owner == null || g.Definition == null || evolution == null || progression == null) return list;
            var def = g.Definition;
            int player = g.Owner.Index;
            var traits = evolution.TraitsOf(player, def.id);
            if (traits == null) return list;
            foreach (var (tree, isFunction, owned, off) in new[]
                     {
                         (progression.Morphology, true, traits.functions, traits.offFunctions),
                         (progression.Ethology, false, traits.behaviors, traits.offBehaviors),
                     })
                foreach (var node in tree.Nodes)
                {
                    if (!Known(node.task?.kind) || owned.Contains(node.id) || off.Contains(node.id)) continue;
                    if (!EvolutionData.CanAcquire(def, node, isFunction)) continue;
                    if (node.prerequisites.Any(id => !owned.Contains(id) && EvolutionData.Blocks(def, tree.Get(id), isFunction))) continue;
                    if (Done(node, def, player)) continue;
                    var where = WhereFor(node, def, player, g);
                    if (where != null) list.Add((node, where));
                }
            return list;
        }

        private static Func<HexCell, bool> WhereFor(TreeNodeDefinition node, SpeciesDefinition def, int player, ColonyGroup g)
        {
            var (kind, at, _) = Resolve(node, def, player);
            if (kind == null) return null;
            Func<HexCell, bool> how = kind switch
            {
                "span"        => c => node.task.what.Any(s => Have(player, def.id, "span@" + s) == 0 && SpanSides.TryGetValue(s, out var side) && side.holds(c)),
                "toxic_plant" => c => ToxicPlantNear(def, c),
                "toxic_prey"  => c => Near(c).Any(n => Others(g, n).Any(Poisonous)),
                "toxic"       => c => ToxicPlantNear(def, c) || Near(c).Any(n => Others(g, n).Any(Poisonous)),
                "spiny" or "silica" or "calcium" => DefendedWhere(kind, def, g),
                "unharmed"    => c => Near(c).Any(n => Others(g, n).Any(o => !SpeciesColonies.SameSide(o.Owner, g.Owner) && Hunts(o.Definition))),
                "peace"       => c => Near(c).Any(n => Others(g, n).Any()),
                "climb"       => Rough,
                _             => null,
            };
            // the place or way its task asks, where that is a matter of the tile (not of how the group fares)
            Func<HexCell, bool> place = at is null or "hungry" or "wounded" or "bigger" ? null : c => Contexts[at].holds(g, c, null, node.task);
            if (how == null) return place;
            return place == null ? how : c => how(c) && place(c);
        }

        private static IEnumerable<ColonyGroup> Others(ColonyGroup g, HexCell c) =>
            SpeciesColonies.Instance == null ? Enumerable.Empty<ColonyGroup>()
            : SpeciesColonies.Instance.GroupsAt(c).Where(o => o != null && o.Definition != null && o.Definition.id != g.Definition.id);

        // Whether a poisonous plant it eats grows in its time at all
        private static readonly Dictionary<string, bool> toxicPlantsFor = new();
        private static bool ToxicPlantsFor(SpeciesDefinition d)
        {
            if (toxicPlantsFor.TryGetValue(d.id, out bool known)) return known;
            return toxicPlantsFor[d.id] = FoodWeb.SourceOf(d) is FoodWeb.FoodSource.Forage or FoodWeb.FoodSource.ForageOrPrey or FoodWeb.FoodSource.Anywhere
                && PlantCatalog.All.Any(p => PlantToxins.IsToxic(p) && PlantFood.Eats(d, p) && Overlaps(d, p));
        }

        // The defended-food moments: the moment, the plant tag (plant_defenses.json) and the defense
        // type of an animal (damage_types.json) it is the other way to do
        private static readonly (string moment, string tag, string defense)[] Defended =
        {
            ("spiny", "spines", "spines"), ("silica", "silica", "silica"), ("calcium", "calcium", "calcium"),
        };

        private static bool HasDefense(ColonyGroup g, string defense) => DamageTypes.DefensesOf(g).Any(d => d.id == defense);

        private static bool DefendedPlantNear(SpeciesDefinition def, HexCell c, string tag) =>
            FoodWeb.SourceOf(def) is FoodWeb.FoodSource.Forage or FoodWeb.FoodSource.ForageOrPrey or FoodWeb.FoodSource.Anywhere
            && Near(c).Any(n => n.Plants.Concat(n.UnderPlants).Any(p => PlantDefenses.Has(p, tag) && PlantFood.Eats(def, p)));

        private static Func<HexCell, bool> DefendedWhere(string moment, SpeciesDefinition def, ColonyGroup g)
        {
            var (_, tag, defense) = Defended.First(d => d.moment == moment);
            return c => DefendedPlantNear(def, c, tag) || Near(c).Any(n => Others(g, n).Any(o => HasDefense(o, defense)));
        }

        private static bool ToxicPlantNear(SpeciesDefinition def, HexCell c) =>
            FoodWeb.SourceOf(def) is FoodWeb.FoodSource.Forage or FoodWeb.FoodSource.ForageOrPrey or FoodWeb.FoodSource.Anywhere
            && Near(c).Any(n => n.Plants.Concat(n.UnderPlants).Any(p => PlantToxins.IsToxic(p) && PlantFood.Eats(def, p)));

        // ---------- Acquiring ----------

        // Looks again at what the species can acquire (an item switched back on whose task is done)
        public static void Recheck(int player, string species)
        {
            if (Instance != null && species != null) Instance.dirty.Add((player, species));
        }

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
                more |= AcquireIn(progression.Morphology, true, traits.functions, traits.offFunctions, def, player, got);
                more |= AcquireIn(progression.Ethology, false, traits.behaviors, traits.offBehaviors, def, player, got);
            }
            if (got.Count == 0) return;
            progression.ItemsAcquired();
            if (player == ProgressionManager.HumanIndex)
                foreach (var (node, isFunction) in got) Acquired?.Invoke(def, node, isFunction);
        }

        // (off: those the player has switched off, never acquired until switched back on: EvolutionManager.SetOff)
        private static bool AcquireIn(ProgressionTree tree, bool isFunction, HashSet<string> owned, HashSet<string> off, SpeciesDefinition def, int player, List<(TreeNodeDefinition, bool)> got)
        {
            bool any = false;
            // island_radiation, ring_of_fire, fragment_of_gondwana: ignore how it lives (Unmet), not its clade
            bool ignoreLifestyle = RealmAbilities.IslandUnlocked(player, def) || RealmAbilities.RingFireUnlocked(player, def)
                                   || RealmAbilities.FragmentUnlocked(player, def);
            foreach (var node in tree.Nodes)
            {
                if (!Known(node.task?.kind) || owned.Contains(node.id) || off.Contains(node.id)) continue; // the free roots have none
                if (!EvolutionData.CanAcquire(def, node, isFunction, ignoreLifestyle)) continue;
                if (node.prerequisites.Any(id => !owned.Contains(id) && EvolutionData.Blocks(def, tree.Get(id), isFunction))) continue;
                if (!Done(node, def, player)) continue;
                owned.Add(node.id);
                got.Add((node, isFunction));
                any = true;
            }
            return any;
        }

        // ---------- Saving ----------

        public List<TreeTaskSave> Capture() => counts.Keys.Union(grounds.Keys).Select(key =>
        {
            var save = new TreeTaskSave { player = key.player, species = key.species };
            if (counts.TryGetValue(key, out var c))
                foreach (var (kind, n) in c) { save.kinds.Add(kind); save.counts.Add(n); }
            if (grounds.TryGetValue(key, out var v)) save.grounds.AddRange(v);
            return save;
        }).ToList();

        // saved: null in older saves (nothing counted yet); the old turn-by-turn counts ("water",
        // "plants:Grass|Sedge"...) are left behind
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
                for (int i = 0; i < s.kinds.Count && i < s.counts.Count; i++)
                    if (Known(s.kinds[i]?.Split('@', ':')[0])) c[s.kinds[i]] = s.counts[i];
                if (s.grounds != null && s.grounds.Count > 0) grounds[key] = new HashSet<string>(s.grounds);
            }
        }
    }
}
