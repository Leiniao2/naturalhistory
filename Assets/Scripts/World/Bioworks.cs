using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Climate;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Players;
using NaturalHistory.Progression;
using UnityEngine;

namespace NaturalHistory.World
{
    [Serializable]
    public class BioworkDefinition
    {
        public string id, name, description;
        public string lore;                   // the longer account the Encyclopedia shows after the description
        public List<string> groups = new();   // species.json groups that build it
        public List<string> species = new();  // and single species
        public List<string> tags = new();     // and species with one of these species.json tags or clade tags (trait_rules.json)
        public List<string> terrains = new(); // TerrainKind names it can stand on; "Land": any land but mountains and ice
        public float defense;                 // its owner's animals on the tile take this share less damage
        public int income;                    // EP a turn for its owner, before difficulty and period (as a center's)
        public float heal = 1f;               // its owner's animals on the tile heal this many times as fast
        public List<string> feeds = new();    // diets that find food on its tile and next to it, anyone's animals; "*": every diet
        // Works of the same kind and owner next to it: each adds (or, below 0, takes away) this much
        // EP and shelter. Reefs grow into barrier reefs; ant nests and termite mounds fight their neighbours.
        public int clusterIncome;
        public float clusterDefense;
        // The tile's annual mean temperature (°C, ClimateSystem) it lives in: out of it, it dies off
        public float minTemp = -999f, maxTemp = 999f;
        public bool snare;                    // other animals entering its tile stop there for the turn (a web)
        public float sting;                   // other animals on its tile and next to it lose this share of their HP each turn
        public bool wreckable;                // its builders are the work or live in it (reefs, nests, webs): their hunters wreck it
        public string ability;                // what it does of its own (Bioworks' "Abilities" below): tube_reef, ant_nest... (its id)
    }

    [Serializable] public class BioworksFile { public List<BioworkDefinition> bioworks; }

    [Serializable]
    public class BioworkSave
    {
        public string id;
        public int col = -1, row = -1;
        public int player = -1; // -1: wild
        public string builder;  // the species that built it (its looks: BioworkLook); older saves have none
    }

    // One built on the map
    public class Biowork
    {
        public BioworkDefinition Definition { get; }
        public int Col { get; }
        public int Row { get; }
        public HexCell Cell { get; set; }
        public Player Owner { get; set; } // null: wild, built by a wild group
        public GameObject View { get; set; }
        public SpeciesDefinition Builder { get; set; } // the species that built it: the model is its own (BioworkLook)
        public int TakenTurn { get; set; } = -1; // the turn its owner took it over in: until it ends they may raze it (TerritoryManager.Raze)
        public Player TakenFrom { get; set; }    // the player it was taken over from then (null: claimed from the wild)
        public Biowork(BioworkDefinition def, int col, int row) { Definition = def; Col = col; Row = row; }
        // The layer it is in, for territory and for who takes or wrecks it: its builder's on its tile (a reef the seabed, a nest the surface)
        public MapLayer Layer => Builder != null && Cell != null ? Niches.HoldLayer(Builder, Cell) : MapLayer.Surface;
    }

    // Bioworks: what animals build that changes the land and the sea, the work of what ecologists
    // call ecosystem engineers (Resources/Data/bioworks.json): reefs, banks of shells, crinoid
    // gardens, bioturbated seabeds, termite mounds, ant nests, beehives, webs, ponds, wallows,
    // roosts, warrens, nesting grounds. A species that can build one (its group, the species itself
    // or one of its tags is listed, and it lives on ground the work stands on) has a Build action:
    // the group is used up in building it (as founding a habitat center), on a tile whose ground and
    // climate suit the work, that has no work or center yet, in the range of one of its player's
    // habitat centers (TerritoryManager.RangeOf). The tiles the work holds join that center's
    // range, so it brings the center their landforms and plants too (HabitatCenter). Wild animals
    // don't build.
    //
    // Each work, for its owner: their animals on its tile take less damage (Combat.Damage) and heal
    // faster (ColonyGroup.BeginTurn), it brings EP every turn (ProgressionManager.Income,
    // AiPlayers.Income) and holds its tile and the ones around it as territory (TerritoryManager).
    // Works of the same kind and owner side by side add to (or take from) each other's EP and
    // shelter (clusterIncome, clusterDefense). For anyone's animals: the diets it feeds find food on
    // its tile and next to it (FoodWeb.HasFood). Some have more: a web stops other animals entering
    // its tile for the turn (RealmAbilities.Halts), a glowworm grotto stings the animals round it.
    //
    // A wild work (from older games, when wild groups built too) draws wild animals, born round
    // it, of the diets it feeds or of its builders. Any player's animal on a wild work claims
    // it, a rival player's animal on a player's work takes it over (either may raze it instead until
    // that turn ends, TerritoryManager.Raze), and a hunter of its builders
    // (their group, species or tag on its prey list) that isn't its owner's wrecks a reef, a nest
    // or a web (wreckable). A work is
    // lost when its tile's climate leaves its range (corals bleach in seas too hot) or its ground
    // changes with a new period so that it no longer suits it.
    public class Bioworks : MonoBehaviour
    {
        public static Bioworks Instance { get; private set; }

        // A work built, taken or lost, for the human player to hear about (the message and where)
        public static event Action<string, HexCell> Reported;
        public static event Action<Biowork> Built; // any player's (the turn log)
        public event Action Changed;

        private const float MaxShelter = 0.6f;
        private const float MaxDoubledShelter = 0.8f; // great_carbonate_bank's doubled shelter stops here
        private const float WildBirthChance = 0.25f; // a turn, for each wild work: a wild group born round it

        // ---------- Definitions ----------

        private static List<BioworkDefinition> all;
        private static readonly Dictionary<string, BioworkDefinition> bySpecies = new();

        public static IReadOnlyList<BioworkDefinition> All
        {
            get
            {
                if (all != null) return all;
                var asset = Resources.Load<TextAsset>("Data/bioworks");
                all = asset != null ? JsonUtility.FromJson<BioworksFile>(asset.text)?.bioworks ?? new() : new();
                if (asset == null) Debug.LogWarning("[Bioworks] Resources/Data/bioworks.json not found.");
                return all;
            }
        }

        public static BioworkDefinition Get(string id) => All.FirstOrDefault(d => d.id == id);

        // What the species can build: the first listed that names it and stands on ground it lives
        // on (burrowers of the sea floor dig a bioturbated seabed, those of the land a warren), or null
        public static BioworkDefinition For(SpeciesDefinition def)
        {
            if (def == null) return null;
            if (bySpecies.TryGetValue(def.id, out var known)) return known;
            var found = All.FirstOrDefault(d => Builds(d, def) && LivesOn(def, d));
            bySpecies[def.id] = found;
            return found;
        }

        // Whether the work's list names the species (its id, group, or one of its tags or clade tags)
        public static bool Builds(BioworkDefinition work, SpeciesDefinition def)
        {
            if (work == null || def == null) return false;
            if (work.species.Contains(def.id) || work.groups.Any(g => Same(g, def.group))) return true;
            if (work.tags.Count == 0) return false;
            var clades = EvolutionData.TagsOf(def);
            return work.tags.Any(t => (def.tags != null && def.tags.Any(x => Same(x, t))) || clades.Any(x => Same(x, t)));
        }

        // Whether the species lives on any of the work's ground (species without habitats: yes)
        private static bool LivesOn(SpeciesDefinition def, BioworkDefinition work)
        {
            if (def.habitats == null || def.habitats.Count == 0) return true;
            foreach (var t in work.terrains)
            {
                if (t == "Land" && def.habitats.Any(h => h != nameof(TerrainKind.SaltWater) && h != nameof(TerrainKind.FreshWater))) return true;
                if (def.habitats.Contains(t)) return true;
            }
            return false;
        }

        private static bool Same(string a, string b) => string.Equals(a, b, StringComparison.OrdinalIgnoreCase);

        // Whether the work can stand on the cell's ground
        public static bool Suits(BioworkDefinition def, HexCell cell)
        {
            if (def == null || cell?.Terrain == null) return false;
            var kind = cell.Terrain.kind;
            foreach (var t in def.terrains)
            {
                if (t == "Land" && !cell.IsWater && !cell.IsMountain && kind != TerrainKind.IceSheet) return true;
                if (t == "River" && cell.HasRiver && !cell.IsMountain) return true; // a tile a river runs through
                if (Enum.TryParse(t, out TerrainKind k) && k == kind) return true;
            }
            return false;
        }

        // Too hot (> 0) or too cold (< 0) on the cell for the work, or 0 (no climate yet: 0)
        public static int Climate(BioworkDefinition def, HexCell cell)
        {
            var climate = ClimateSystem.Instance;
            if (def == null || cell == null || climate == null || !climate.HasData) return 0;
            float t = climate.Get(cell).TemperatureC;
            return t > def.maxTemp ? 1 : t < def.minTemp ? -1 : 0;
        }

        // Its effects in words: "your animals on it take 30% less damage · +1 EP a turn · …"
        public static string Effects(BioworkDefinition def)
        {
            if (def == null) return "";
            var parts = new List<string>();
            if (AbilityText(def) is string own) parts.Add(own);
            if (def.defense > 0f) parts.Add(Loc.F("your animals on it take {0}% less damage", Pct(def.defense)));
            if (def.heal > 1f) parts.Add(Loc.F("your animals on it heal {0}× as fast", def.heal.ToString("0.#")));
            if (def.income > 0) parts.Add(Loc.F("+{0} EP a turn", IncomeFor(def.income, true)));
            if (def.feeds.Contains("*")) parts.Add(Loc.T("food for every diet on it and next to it"));
            else if (def.feeds.Count > 0) parts.Add(Loc.F("food for {0} on it and next to it", string.Join(", ", def.feeds.Select(Loc.T))));
            if (def.snare) parts.Add(Loc.T("other animals entering it are held there for the turn"));
            if (def.sting > 0f) parts.Add(Loc.F("other animals on it and next to it lose {0}% HP a turn", Pct(def.sting)));
            parts.Add(Loc.T("holds the tiles around it"));
            parts.Add(Loc.T("widens its habitat center's range"));
            var next = new List<string>();
            if (def.clusterIncome != 0) next.Add(Loc.F("{0} EP", Signed(def.clusterIncome)));
            if (def.clusterDefense != 0f) next.Add(Loc.F("{0}% damage taken", Signed(-Pct(def.clusterDefense))));
            if (next.Count > 0) parts.Add(Loc.F("for each of yours next to it: {0}", string.Join(", ", next)));
            if (def.minTemp > -100f && def.maxTemp < 100f) parts.Add(Loc.F("lives between {0} and {1} °C", def.minTemp, def.maxTemp));
            else if (def.minTemp > -100f) parts.Add(Loc.F("dies off below {0} °C", def.minTemp));
            else if (def.maxTemp < 100f) parts.Add(Loc.F("dies off above {0} °C", def.maxTemp));
            return string.Join(" · ", parts);
        }

        // Its own ability in words (BioworkDefinition.ability)
        public static string AbilityText(BioworkDefinition def) => def?.ability switch
        {
            "tube_reef"          => Loc.T("Shelter in the tubes: your animals on it can't be swallowed whole or ambushed"),
            "sponge_reef"        => Loc.T("Spicules: whoever attacks your animals on it is poisoned"),
            "coral_reef"         => Loc.T("Cradle of species: your groups on it evolve for half the EP"),
            "crinoid_garden"     => Loc.T("Crinoid forest: your animals on it are hidden from other players"),
            "foram_bank"         => Loc.T("Foram ooze: your groups on it and next to it cost no upkeep"),
            "brachiopod_bank"    => Loc.T("Hard shells: a single attack can't kill your animals on it (they keep 1 HP)"),
            "shell_bank"         => Loc.T("Breakwater: your animals on it and next to it take no harm from tsunamis or storms"),
            "bioturbated_seabed" => Loc.T("Nutrient cycle: your animals on it and next to it never go hungry"),
            "termite_mound"      => Loc.F("Climate-controlled mound: your animals under {0} cm on it take no harm from the ground or the climate, and a turn's rest heals them to full", SmallCm),
            "ant_nest"           => Loc.F("Nest below ground: your animals under {0} cm on it can go down into the ground at any time, and from one of your ant nests to another for an action", SmallCm),
            "beehive"            => Loc.F("Scout bees: everything within {0} tiles of it is in your sight", ScoutReach),
            "beaver_pond"        => Loc.T("Beaver pond: your animals on it and next to it take no harm from wildfire or floods and never go hungry"),
            "gator_hole"         => Loc.T("Ambush at the water hole: your animals strike from it by ambush"),
            "wallow"             => Loc.T("Mud bath: your animals on it are rid of poison and infection, and take none"),
            "bat_roost"          => Loc.F("Echolocation: hidden animals within {0} tiles of it are revealed", EchoReach),
            "burrow_warren"      => Loc.F("Escape burrows: your animals of {0} to {1} cm on it can go down into the ground at any time", WarrenMinCm, WarrenMaxCm),
            "nesting_ground"     => Loc.T("Colonial nesting: births on it and next to it cost no EP"),
            _ => null,
        };

        private static int Pct(float share) => Mathf.RoundToInt(share * 100f);
        private static string Signed(int n) => n > 0 ? "+" + n : n.ToString();

        // EP a turn from `points` of works, grown with the periods (EpCosts) and, for the human
        // player, by difficulty, as a habitat center's
        public static int IncomeFor(int points, bool human) =>
            Mathf.RoundToInt(points * (human ? GameOptions.IncomeShare : 1f) * EpCosts.Factor);

        // ---------- The works on the map ----------

        private readonly List<Biowork> works = new();
        private readonly Dictionary<HexCell, Biowork> byCell = new();
        public IReadOnlyList<Biowork> Works => works;

        public Biowork At(HexCell cell) => cell != null && byCell.TryGetValue(cell, out var w) ? w : null;
        public IEnumerable<Biowork> Of(Player player) => works.Where(w => SameOwner(w.Owner, player) && player != null && w.Cell != null);

        private static bool SameOwner(Player a, Player b) => a == null ? b == null : b != null && a.Index == b.Index;

        // Works of the same kind and owner next to it
        public int Neighbours(Biowork work)
        {
            var grid = HexGrid.Instance;
            if (work?.Cell == null || grid == null) return 0;
            int n = 0;
            foreach (var c in grid.GetNeighbors(work.Cell))
                if (At(c) is Biowork w && w.Definition == work.Definition && SameOwner(w.Owner, work.Owner)) n++;
            return n;
        }

        // ---------- Effects ----------

        // The share less damage `g` takes on its own work's tile, with its neighbours of the same kind
        public static float Shelter(ColonyGroup g)
        {
            var w = OwnWork(g);
            if (w == null) return 0f;
            float f = RealmAbilities.WorksFactor(g.Owner); // great_carbonate_bank: twice the bonus (and twice the cap)
            return Mathf.Clamp(f * (w.Definition.defense + w.Definition.clusterDefense * Instance.Neighbours(w)), 0f, Mathf.Min(f * MaxShelter, MaxDoubledShelter));
        }

        // How many times as fast `g` heals on its own work's tile
        public static float HealFactor(ColonyGroup g) =>
            Mathf.Max(1f, 1f + ((OwnWork(g)?.Definition.heal ?? 1f) - 1f) * RealmAbilities.WorksFactor(g?.Owner));

        private static Biowork OwnWork(ColonyGroup g)
        {
            if (Instance == null || g == null || g.Owner == null) return null;
            var w = Instance.At(g.Cell);
            return w != null && SameOwner(w.Owner, g.Owner) ? w : null;
        }

        // EP a turn a work brings, with its neighbours of the same kind (never below 0)
        public int Points(Biowork w) => Mathf.Max(0, Mathf.RoundToInt((w.Definition.income + w.Definition.clusterIncome * Neighbours(w)) * RealmAbilities.WorksFactor(w.Owner)));

        // EP a turn the player's works bring
        public static int Income(Player player) =>
            Instance == null || player == null ? 0 : IncomeFor(Instance.Of(player).Sum(Instance.Points), player.IsHuman);

        // Whether a work on the tile or next to it feeds animals of this diet
        public static bool Feeds(SpeciesDefinition def, HexCell cell)
        {
            if (Instance == null || def == null || cell == null || Instance.works.Count == 0) return false;
            if (Fed(Instance.At(cell), def)) return true;
            var grid = HexGrid.Instance;
            if (grid == null) return false;
            foreach (var n in grid.GetNeighbors(cell)) if (Fed(Instance.At(n), def)) return true;
            return false;
        }

        private static bool Fed(Biowork w, SpeciesDefinition def) =>
            w != null && w.Definition.feeds.Any(d => d == "*" || Same(d, def.diet));

        // A web on `to` holds `g` there for the turn, unless it is the web's owner's
        public static bool Snares(ColonyGroup g, HexCell to)
        {
            var w = Instance?.At(to);
            return g != null && w != null && w.Definition.snare && !SameOwner(w.Owner, g.Owner);
        }

        // The share of its HP `g` loses this turn to stinging works (a glowworm grotto) on its
        // tile or next to it that aren't its owner's, and the work that did it
        public static (float share, Biowork by) Sting(ColonyGroup g)
        {
            var grid = HexGrid.Instance;
            if (Instance == null || g?.Cell == null || grid == null || Instance.works.Count == 0) return (0f, null);
            float share = 0f;
            Biowork by = null;
            foreach (var c in grid.GetNeighbors(g.Cell).Append(g.Cell))
                if (Instance.At(c) is Biowork w && w.Definition.sting > 0f && !SameOwner(w.Owner, g.Owner))
                {
                    share += w.Definition.sting * RealmAbilities.WorksFactor(w.Owner);
                    by = w;
                }
            return (share, by);
        }

        // ---------- Abilities: each kind of work has one of its own (BioworkDefinition.ability) ----------
        // Read where the game decides the thing: Combat (spicules, hard shell, escape tunnels,
        // ambush from a gator hole), TraitBonuses.Effects (tube reef, crinoid garden, coral reef,
        // wallow), Upkeep (foram bank), Diets (bioturbated seabed), DisasterEffects (shell bank,
        // beaver pond), TerrainStress and ColonyGroup.Stats (termite mound), EvolutionManager
        // (nesting ground), FogOfWar (beehive, bat roost), UnitPanel (ant nest tunnels), and the web
        // and the grotto as before (Snares, Sting). Each is for its owner's animals (the web's and
        // grotto's for everyone else's), on its tile or, where said, next to it too.
        public const float SmallCm = 5f; // ant nests and termite mounds shelter animals smaller than this
        public const float WarrenMinCm = 5f, WarrenMaxCm = 50f; // burrow warrens: animals of this size go down them

        private static bool Is(Biowork w, string ability) => w != null && w.Definition.ability == ability;

        // Whether `g` stands on one of its owner's works with that ability (WonderRewards: a reward "where" on it)
        public static bool OnOwn(ColonyGroup g, string ability) => Own(g, ability) != null;
        // `g`'s owner's work with `ability` on g's tile (around: or next to it)
        private static Biowork Own(ColonyGroup g, string ability, bool around = false) => g?.Cell == null ? null : OwnAt(g.Owner, g.Cell, ability, around);
        private static Biowork OwnAt(Player owner, HexCell cell, string ability, bool around)
        {
            if (Instance == null || owner == null || cell == null || Instance.works.Count == 0) return null;
            if (Instance.At(cell) is Biowork w && Is(w, ability) && SameOwner(w.Owner, owner)) return w;
            if (!around || HexGrid.Instance == null) return null;
            foreach (var n in HexGrid.Instance.GetNeighbors(cell))
                if (Instance.At(n) is Biowork m && Is(m, ability) && SameOwner(m.Owner, owner)) return m;
            return null;
        }
        private static bool Small(ColonyGroup g) => g?.Definition != null && g.Definition.sizeCm < SmallCm;

        // What its work does for `g` as item effects (TraitBonuses.Effects): a tube reef can't be
        // swallowed whole nor ambushed in; a crinoid garden hides it; on a coral reef evolving costs
        // half
        public static TraitEffects EffectsFor(ColonyGroup g)
        {
            if (Instance == null || g?.Owner == null || g.Cell == null || Instance.works.Count == 0) return null;
            var w = Instance.At(g.Cell);
            if (w == null || !SameOwner(w.Owner, g.Owner)) return null;
            switch (w.Definition.ability)
            {
                case "tube_reef":      return new TraitEffects { swallowImmune = true, ambushImmune = true };
                case "crinoid_garden": return new TraitEffects { cloak = true };
                case "coral_reef":     return new TraitEffects { evolveHalf = true };
                case "ant_nest":       return Small(g) ? new TraitEffects { underAccess = true } : null;  // down into the nest
                case "burrow_warren":  return Warren(g) ? new TraitEffects { underAccess = true } : null; // down a burrow
                default:               return null;
            }
        }

        // sponge_reef: whoever attacks one of its owner's animals on it is poisoned by the spicules
        public static bool Spicules(ColonyGroup defender) => Own(defender, "sponge_reef") != null;
        // brachiopod_bank: a hit can't kill one of its owner's animals on it that had more than 1 HP: it keeps 1
        public static bool HardShell(ColonyGroup defender) => Own(defender, "brachiopod_bank") != null;
        // gator_hole: its owner's animals strike from it by ambush
        public static bool Lurks(ColonyGroup attacker) => Own(attacker, "gator_hole") != null;
        // foram_bank: its owner's groups on it or next to it cost no upkeep
        public static bool UpkeepFree(ColonyGroup g, HexCell cell = null) => (cell ?? g?.Cell) is { } c && g != null && OwnAt(g.Owner, c, "foram_bank", true) != null;
        // bioturbated_seabed and beaver_pond: its owner's animals on it or next to it never go hungry
        public static bool Nourishes(ColonyGroup g, HexCell cell) => g != null &&
            (OwnAt(g.Owner, cell, "bioturbated_seabed", true) != null || OwnAt(g.Owner, cell, "beaver_pond", true) != null);
        // termite_mound: its owner's small animals on it take no harm from ground or climate, and a turn's rest heals them to full
        public static bool Climatized(ColonyGroup g, HexCell cell = null) => Small(g) && OwnAt(g.Owner, cell ?? g.Cell, "termite_mound", false) != null;
        // wallow: its owner's animals on it are rid of poison and infection, and none takes hold
        public static bool Bathes(ColonyGroup g) => Own(g, "wallow") != null;
        // A turn's rest heals its owner's animal to full: a termite mound (small ones)
        public static bool RestsFull(ColonyGroup g) => Climatized(g);
        // nesting_ground: a birth on it or next to it costs its owner no EP
        public static bool Nesting(ColonyGroup g) => Own(g, "nesting_ground", around: true) != null;

        // shell_bank (tsunamis and storms) and beaver_pond (wildfire and floods): no harm from them
        // to its owner's animals on it or next to it
        public static bool Shields(ColonyGroup g, Phenomenon kind) =>
            (kind is Phenomenon.Tsunami or Phenomenon.Tornado && Own(g, "shell_bank", around: true) != null)
            || (kind is Phenomenon.Wildfire or Phenomenon.Flood && Own(g, "beaver_pond", around: true) != null);

        // beehive: everything within ScoutReach of the player's hives is in their sight (FogOfWar)
        public const int ScoutReach = 4, EchoReach = 3;
        public static IEnumerable<HexCell> Scouted(Player player)
        {
            var grid = HexGrid.Instance;
            if (Instance == null || grid == null || player == null) yield break;
            foreach (var w in Instance.Of(player))
                if (Is(w, "beehive")) foreach (var c in grid.GetCellsInRange(w.Cell, ScoutReach)) yield return c;
        }
        // bat_roost: hidden animals within EchoReach of the player's roosts are seen through (FogOfWar.Reveals)
        public static bool Echoes(Player player, HexCell cell)
        {
            var territory = Territory.TerritoryManager.Instance;
            if (Instance == null || player == null || cell == null || territory == null) return false;
            foreach (var w in Instance.Of(player))
                if (Is(w, "bat_roost") && territory.Distance(w.Cell, cell) <= EchoReach) return true;
            return false;
        }

        // ant_nest and burrow_warren: built on the land but dug into the ground below it too, so
        // the right-sized animals of their owner on it can go down into the underground there at
        // any time (Niches.In: underAccess, EffectsFor), even where the rock is too hard elsewhere
        public static bool DugUnder(HexCell cell) =>
            Instance?.At(cell) is Biowork w && (Is(w, "ant_nest") || Is(w, "burrow_warren"));
        private static bool Warren(ColonyGroup g) => g?.Definition != null && g.Definition.sizeCm >= WarrenMinCm && g.Definition.sizeCm <= WarrenMaxCm;

        // ant_nest: a small animal of its owner on one goes through the tunnels to another of the
        // owner's nests for an action (UnitPanel); the nests it can reach
        public static List<HexCell> TunnelsFrom(ColonyGroup g)
        {
            var colonies = SpeciesColonies.Instance;
            var list = new List<HexCell>();
            if (!Small(g) || Own(g, "ant_nest") == null || colonies == null || !g.CanMove || g.IsBusy || !g.HasActions()) return list;
            foreach (var w in Instance.Of(g.Owner))
                if (Is(w, "ant_nest") && w.Cell != g.Cell && g.CanEnter(w.Cell) && colonies.OpenTo(w.Cell, g) && colonies.NicheFreeFor(w.Cell, g)) list.Add(w.Cell);
            return list;
        }

        // Whether `hunter` wrecks the work: it is one whose builders are the work or live in it
        // (wreckable: a reef, a nest, a web), and their group, a species or a tag of the work's
        // list is on its prey list (a pangolin and an ant nest, a sea star and a crinoid garden)
        public static bool Wrecks(SpeciesDefinition hunter, BioworkDefinition work)
        {
            if (hunter?.prey == null || work == null || !work.wreckable) return false;
            foreach (var p in hunter.prey)
                if (work.groups.Any(g => Same(g, p)) || work.species.Any(s => Same(s, p)) || work.tags.Any(t => Same(t, p))) return true;
            return false;
        }

        // ---------- Building ----------

        // Why `group` can't build here, or null if it can: its species must build something, it
        // must be a player's (wild animals don't build), the tile must suit it, have no work or
        // habitat center yet and lie in the range of one of the player's centers, the group needs
        // an action left, and it can't be the player's last animal
        public string Blocker(ColonyGroup group)
        {
            if (group?.Cell == null || group.Definition == null) return Loc.T("Nothing selected");
            var def = For(group.Definition);
            if (def == null) return Loc.T("This animal builds nothing");
            if (group.Owner == null) return Loc.T("Wild animals don't build");
            if (group.JustBorn) return Loc.T("New this turn: it can act from the next turn");
            if (!group.HasActions()) return Loc.T("No actions left this turn");
            var here = At(group.Cell);
            if (here != null) return Loc.F("There is already a {0} here", Loc.T(here.Definition.name));
            var territory = Territory.TerritoryManager.Instance;
            if (territory?.CenterAt(group.Cell) != null) return Loc.T("Not on a habitat center");
            if (territory != null && territory.RangeOf(group.Cell, group.Owner) == null)
                return Loc.T("Only in the range of one of your habitat centers");
            if (!Suits(def, group.Cell)) return Loc.F("A {0} can't be built on this ground", Loc.T(def.name));
            int climate = Climate(def, group.Cell);
            if (climate != 0) return Loc.F(climate > 0 ? "Too hot here for a {0}" : "Too cold here for a {0}", Loc.T(def.name));
            var evolution = EvolutionManager.Instance;
            if (evolution != null && !RealmAbilities.Has(group.Owner, RealmAbilities.KeepBuilders)
                && evolution.CopiesOf(group.Owner).Count(c => c.group != null) <= 1)
                return Loc.T("Your last animal can't build");
            return null;
        }

        // The group builds its work where it stands and is used up in it (living_atolls: it stays, its action spent)
        public bool Build(ColonyGroup group, out string message)
        {
            message = Blocker(group);
            if (message != null) return false;
            var def   = For(group.Definition);
            var owner = group.Owner;
            var cell  = group.Cell;
            var (col, row) = cell.Coordinates.ToOffsetCoordinates();
            Progression.TreeTasks.Count(group, "build"); // for its species' item tasks
            if (owner != null && RealmAbilities.Has(owner, RealmAbilities.KeepBuilders)) group.SpendActions(1); // living_atolls: the builders live on in it
            else
            {
                if (owner != null) EvolutionManager.Instance?.RemoveCopy(group);
                SpeciesColonies.Instance?.DespawnColony(group);
            }
            var work = new Biowork(def, col, row) { Cell = cell, Owner = owner, Builder = group.Definition };
            Add(work);
            Territory.TerritoryManager.Instance?.Refresh();
            Changed?.Invoke();
            Built?.Invoke(work);
            message = owner != null && owner.IsHuman ? Loc.F("{0} built: {1}", Loc.T(def.name), Effects(def)) : null;
            return true;
        }

        private void Add(Biowork work)
        {
            works.Add(work);
            if (work.Cell != null) byCell[work.Cell] = work;
            Show(work);
            ShowNeighbours(work); // their EP may change
        }

        // Razed by the player who took it over (TerritoryManager.Raze): gone for good
        public void Raze(Biowork work)
        {
            if (work == null || !works.Contains(work)) return;
            Remove(work);
            RedrawAll();
            Territory.TerritoryManager.Instance?.Refresh();
            Changed?.Invoke();
        }

        private void Remove(Biowork work, bool redraw = true)
        {
            works.Remove(work);
            if (work.Cell != null && byCell.TryGetValue(work.Cell, out var w) && w == work) byCell.Remove(work.Cell);
            if (work.View != null) Destroy(work.View);
            work.View = null;
            if (grid != null && work.Cell != null) grid.SetWorkedPlants(work.Cell, false, false); // the tile's own plants come back
            if (redraw) ShowNeighbours(work);
        }

        // Redraws the works next to it
        private void ShowNeighbours(Biowork work)
        {
            if (grid == null || work.Cell == null) return;
            foreach (var c in grid.GetNeighbors(work.Cell)) if (At(c) is Biowork w) Show(w);
        }

        // ---------- Claimed, taken over, wrecked ----------

        // Checked a few times a second: groups arrive at any time. A hunter of the builders that
        // isn't the owner's wrecks the work; else any player's animal claims a wild work, and a
        // rival player's animal takes over a player's.
        private float nextCheck;

        private void LateUpdate()
        {
            if (!turnsHooked) HookTurns();
            if (!climateHooked) HookClimate();
            if (works.Count == 0 || Time.unscaledTime < nextCheck) return;
            nextCheck = Time.unscaledTime + 0.25f;
            var colonies = SpeciesColonies.Instance;
            if (colonies == null) return;
            bool any = false;
            foreach (var work in works.ToList())
            {
                if (work.Cell == null) continue;
                var here = colonies.GroupsAt(work.Cell).Where(g => g != null && g.Definition != null && g.HoldLayer == work.Layer && !SameOwner(g.Owner, work.Owner)).ToList(); // in its layer
                if (here.Count == 0) continue;
                var name = Loc.T(work.Definition.name);
                var wrecker = here.FirstOrDefault(g => Wrecks(g.Definition, work.Definition));
                if (wrecker != null)
                {
                    Remove(work);
                    any = true;
                    var by = Loc.T(wrecker.Definition.commonName);
                    if (work.Owner != null && wrecker.Owner != null) RealmAbilities.Destroyed(wrecker.Owner, work.Cell); // messinian_crisis
                    if (work.Owner != null && work.Owner.IsHuman) Reported?.Invoke(Loc.F("Your {0} was wrecked by a {1}", name, by), work.Cell);
                    else if (wrecker.Owner != null && wrecker.Owner.IsHuman) Reported?.Invoke(Loc.F("Your {0} wrecked a {1}", by, name), work.Cell);
                    continue;
                }
                var taker = here.FirstOrDefault(g => g.Owner != null);
                if (taker == null) continue; // wild animals don't take works
                var was = work.Owner;
                work.Owner = taker.Owner;
                work.TakenTurn = Core.TurnManager.Instance != null ? Core.TurnManager.Instance.CurrentTurn : 0;
                work.TakenFrom = was;
                Show(work);
                any = true;
                var razable = Loc.T("Until this turn ends you can raze it instead (Raze).");
                if (was == null) { if (taker.Owner.IsHuman) Reported?.Invoke(Loc.F("You claimed a wild {0}", name) + ". " + razable, work.Cell); }
                else if (was.IsHuman) Reported?.Invoke(Loc.F("Your {0} has been taken over by {1}", name, Loc.T(taker.Owner.Name)), work.Cell);
                else if (taker.Owner.IsHuman) Reported?.Invoke(Loc.F("You took over the {0} of {1}", name, Loc.T(was.Name)) + ". " + razable, work.Cell);
            }
            if (!any) return;
            RedrawAll();
            Territory.TerritoryManager.Instance?.Refresh();
            Changed?.Invoke();
        }

        // ---------- Climate ----------

        private bool climateHooked;

        private void HookClimate()
        {
            if (ClimateSystem.Instance == null) return;
            ClimateSystem.Instance.Updated += OnClimate;
            climateHooked = true;
        }

        // A work whose tile has grown too hot or too cold for it dies off (corals bleach)
        private void OnClimate()
        {
            bool any = false;
            foreach (var work in works.ToList())
            {
                int climate = Climate(work.Definition, work.Cell);
                if (climate == 0) continue;
                Remove(work);
                any = true;
                if (work.Owner != null && work.Owner.IsHuman)
                    Reported?.Invoke(Loc.F(climate > 0 ? "Your {0} died off: the climate grew too hot for it" : "Your {0} died off: the climate grew too cold for it",
                                           Loc.T(work.Definition.name)), work.Cell);
            }
            if (!any) return;
            RedrawAll();
            Territory.TerritoryManager.Instance?.Refresh();
            Changed?.Invoke();
        }

        // ---------- Wild works ----------

        private bool turnsHooked;

        private void HookTurns()
        {
            if (TurnManager.Instance == null) return;
            TurnManager.Instance.OnTurnEnd += OnTurnEnd;
            turnsHooked = true;
        }

        private void OnTurnEnd(int turn)
        {
            var colonies = SpeciesColonies.Instance;
            if (colonies == null || grid == null || !grid.IsGenerated || SpeciesColonies.SafariMode) return;
            var rng = new System.Random(grid.WorldSeed ^ (turn * 4513) ^ 0x2b0c);
            DrawWildLife(colonies, rng);
        }

        // A wild work draws wild animals: a group of the diets it feeds, or of its builders, alive
        // now, born on it or next to it where it can live and eat
        private void DrawWildLife(SpeciesColonies colonies, System.Random rng)
        {
            var births = NaturalHistory.World.WildBirths.Instance;
            if (births == null) return;
            List<SpeciesDefinition> alive = null;
            foreach (var work in works.Where(w => w.Owner == null && w.Cell != null).ToList())
            {
                if (rng.NextDouble() > WildBirthChance) continue;
                alive ??= GameDataLoader.Species.Where(d => d != null && !string.IsNullOrEmpty(d.model) && colonies.IsAliveNow(d)).ToList();
                var drawn = alive.Where(d => Builds(work.Definition, d) || work.Definition.feeds.Any(f => f == "*" || Same(f, d.diet))).ToList();
                var cells = grid.GetNeighbors(work.Cell).Append(work.Cell).Where(c => c != null).ToList();
                for (int tries = 0; tries < 6 && drawn.Count > 0; tries++)
                {
                    var def = drawn[rng.Next(drawn.Count)];
                    var cell = cells[rng.Next(cells.Count)];
                    if (!births.CanBeBornAt(def, cell)) continue;
                    colonies.SpawnColony(def, cell, null, rng.Next());
                    break;
                }
            }
        }

        // ---------- The map ----------

        private HexGrid grid;
        private int lastSeed;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<Bioworks>() != null) return;
            new GameObject("Bioworks").AddComponent<Bioworks>();
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStatics() { all = null; bySpecies.Clear(); Reported = null; Built = null; }

        private void Awake() => Instance = this;

        private void Start()
        {
            grid = HexGrid.Instance;
            if (grid == null) return;
            lastSeed = grid.WorldSeed;
            grid.Generated += OnGenerated;
            grid.TerrainChanged += OnTerrainChanged;
            UnderView.Changed += ShowLayers;
            Loc.Changed += RedrawAll;
        }

        private void OnDestroy()
        {
            if (grid != null) { grid.Generated -= OnGenerated; grid.TerrainChanged -= OnTerrainChanged; }
            if (turnsHooked && TurnManager.Instance != null) TurnManager.Instance.OnTurnEnd -= OnTurnEnd;
            if (climateHooked && ClimateSystem.Instance != null) ClimateSystem.Instance.Updated -= OnClimate;
            UnderView.Changed -= ShowLayers;
            Loc.Changed -= RedrawAll;
            if (Instance == this) Instance = null;
        }

        // A new map: another game forgets its works; the same world made again (a save loaded,
        // Restore follows) finds them on the new tiles
        private void OnGenerated()
        {
            if (grid.WorldSeed != lastSeed)
            {
                lastSeed = grid.WorldSeed;
                foreach (var w in works.ToList()) Remove(w, false);
                return;
            }
            Rebind();
        }

        // Another period: the sea may have come in or gone out; a work whose tile no longer suits it is lost
        private void OnTerrainChanged()
        {
            foreach (var work in works.ToList())
            {
                if (work.Cell != null && Suits(work.Definition, work.Cell)) continue;
                var cell = work.Cell;
                Remove(work);
                if (work.Owner != null && work.Owner.IsHuman)
                    Reported?.Invoke(Loc.F("Your {0} was lost as the land changed: only its fossils remain", Loc.T(work.Definition.name)), cell);
            }
            RedrawAll();
            Territory.TerritoryManager.Instance?.Refresh();
            Changed?.Invoke();
        }

        private void Rebind()
        {
            byCell.Clear();
            var players = PlayerManager.Instance != null ? PlayerManager.Instance.Players : null;
            foreach (var work in works)
            {
                work.Cell = grid.GetCell(work.Col, work.Row);
                if (work.Owner != null && players != null) work.Owner = players.FirstOrDefault(p => p.Index == work.Owner.Index) ?? work.Owner;
                if (work.Cell != null) byCell[work.Cell] = work;
            }
            RedrawAll();
        }

        private void RedrawAll() { foreach (var w in works) Show(w); }

        // The work's model on its tile (BioworkMeshes); in the sea a reef shows from above and on the
        // seabed, but a worked sea or lake floor only down there, in the under view
        private static Material material;
        private static readonly HashSet<string> FloorOnly = new() { "bioturbated_seabed" };

        private void Show(Biowork work)
        {
            if (work.View != null) Destroy(work.View);
            work.View = null;
            var cell = work.Cell;
            if (cell == null || grid == null) return;
            if (material == null) material = Resources.Load<Material>("Materials/MapFeatures");
            if (material == null) return;
            var root = new GameObject("Biowork");
            root.transform.SetParent(cell.transform, false);
            work.View = root;
            var age = grid.DisplayedAge;
            int seed = grid.WorldSeed ^ (work.Col * 7919 + work.Row * 104729) ^ work.Definition.id.GetHashCode();
            bool sea = cell.IsWater;
            var look = BioworkLook.For(work.Definition, work.Builder);
            // at sea it is only in the layer it was built in (ShownLayer): one built on the seabed has
            // nothing of it on the water's surface, one built at the surface nothing on the seabed
            bool floorOnly = sea && (ShownLayer(work) == MapLayer.Under || FloorOnly.Contains(work.Definition.id));
            var surfaceMesh = floorOnly ? null : MapFeatureMeshes.CreateBiowork(work.Definition.id, new System.Random(seed), grid.CellSize, age, sea,
                                                             sea ? null : p => grid.GroundAt(cell, p), look);
            var surface = Part(root.transform, "Surface", cell.SurfaceHeight, surfaceMesh);
            GameObject under = null;
            Mesh underMesh = null;
            if (floorOnly)
            {
                underMesh = MapFeatureMeshes.CreateBiowork(work.Definition.id, new System.Random(seed + 1), grid.CellSize, age, sea, null, look);
                under = Part(root.transform, "Under", grid.UnderSurface(cell), underMesh);
            }
            GrowPlantsRound(work, surface, under, sea ? null : surfaceMesh, underMesh, new System.Random(seed + 2));
            if (surfaceMesh != null) Destroy(surfaceMesh); // shown by its near and far versions (Part)
            if (underMesh != null) Destroy(underMesh);
            if (under != null) foreach (var rend in under.GetComponentsInChildren<MeshRenderer>()) grid.FitPropsToSeabed(cell, rend);
            // no name on the map: what it is and does shows in the tile details (ClimateHud)
            ShowLayer(work);
        }

        // The tile's own plants grown again round the work (in place of its plant props, which are
        // hidden): on land its trees and ground plants (HexGrid's choice for the tile), on the seabed
        // its bed of water plants, none of them where the work stands (BioworkFootprint). Not on a
        // habitat center, whose grove stands in for the tile's plants.
        private const float PlantMargin = 0.04f; // of the tile's size: room left round the work
        private static Material swayMaterial;

        private void GrowPlantsRound(Biowork work, GameObject surface, GameObject under, Mesh surfaceMesh, Mesh underMesh, System.Random rng)
        {
            var cell = work.Cell;
            if (grid.HasGrove(cell)) return;
            float size = grid.CellSize;
            var plants = new PlantPlanner(grid.DisplayedAge, grid.WorldSeed, size, grid.WrapWidth, m => { if (m != null) m.hideFlags = HideFlags.DontSave; return m; });
            bool land = surfaceMesh != null, bed = underMesh != null && cell.Under is UnderKind.Seabed or UnderKind.Lakebed;
            if (land)
            {
                plants.KeepOut = MapFeatureMeshes.BioworkFootprint(surfaceMesh, size, PlantMargin * size);
                string forest = cell.Feature switch
                {
                    TerrainFeature.ConiferForest => "Conifer", TerrainFeature.BroadleafForest => "Broadleaf", TerrainFeature.Jungle => "Jungle", _ => null,
                };
                var (main, second) = plants.Choose(cell, null);
                Mesh mesh = null;
                if (forest != null)
                {
                    var (tree, tree2) = plants.Choose(cell, forest);
                    if (tree != null) mesh = plants.Stand(rng, tree, tree2, main, null, plants.Climber(cell, forest));
                }
                else if (main != null && cell.Plants.Count > 0) // (a bare tile has none)
                    mesh = plants.Ground(rng, main, cell.Plants.Count > 1 ? second : null, cell.Terrain.kind, cell.Plants.Count == 1);
                if (mesh != null) PlantPart(surface.transform, mesh, material, cell, false);
            }
            if (bed)
            {
                plants.KeepOut = MapFeatureMeshes.BioworkFootprint(underMesh, size, PlantMargin * size);
                var own = cell.UnderPlants;
                var (main, second) = own.Count > 0 ? (own[0], own.Count > 1 ? own[1] : null) : plants.ChooseUnder(cell);
                if (swayMaterial == null)
                {
                    swayMaterial = new Material(material) { name = "BioworkSway", hideFlags = HideFlags.DontSave };
                    swayMaterial.SetVector("_Sway", new Vector4(0.18f, 0.25f * size, 0.9f, 2.5f * size)); // as HexGrid's seabed plants
                }
                var mesh = plants.Under(rng, cell.Under, main, second);
                if (mesh != null) PlantPart(under.transform, mesh, swayMaterial, cell, true);
            }
            grid.SetWorkedPlants(cell, land, bed);
        }

        private void PlantPart(Transform parent, Mesh mesh, Material mat, HexCell cell, bool under)
        {
            var go = new GameObject(mesh.name);
            go.transform.SetParent(parent, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            go.AddComponent<MeshRenderer>().sharedMaterial = mat;
            go.AddComponent<MeshCleanup>().mesh = mesh;
        }

        private GameObject Part(Transform parent, string name, float height, Mesh mesh)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.transform.localPosition = Vector3.up * height;
            if (mesh == null) return go;
            // shown as two light copies of the model (MeshCluster): near, corners within NearCell of the
            // tile's size merged, which can't be told from the whole even zoomed right in; and from
            // farther off, FarCell (LODGroup, by how much of the screen's height the work takes)
            float size = grid.CellSize;
            var near = MeshCluster.Simplify(mesh, NearCell * size, mesh.name);
            var far = MeshCluster.Simplify(mesh, FarCell * size, mesh.name + "_Far");
            var renderers = new Renderer[2];
            int k = 0;
            foreach (var m in new[] { near, far })
            {
                m.hideFlags = HideFlags.DontSave;
                var part = new GameObject(m.name);
                part.transform.SetParent(go.transform, false);
                part.AddComponent<MeshFilter>().sharedMesh = m;
                renderers[k] = part.AddComponent<MeshRenderer>();
                renderers[k++].sharedMaterial = material;
                part.AddComponent<MeshCleanup>().mesh = m;
            }
            var lods = go.AddComponent<LODGroup>();
            lods.SetLODs(new[] { new LOD(NearScreen, new[] { renderers[0] }), new LOD(0f, new[] { renderers[1] }) });
            lods.RecalculateBounds();
            return go;
        }

        private const float NearCell = 0.02f, FarCell = 0.05f; // of the tile's size (centre to corner)
        private const float NearScreen = 0.12f; // the near version while the work takes more of the screen's height
                                                // than this (about 0.3 at the closest zoom)

        private void ShowLayers() { foreach (var w in works) ShowLayer(w); }

        // The layer a work is drawn in: its own (Biowork.Layer, its builder's there); at sea with no
        // builder known (an older save), the seabed, where nearly all of them are built
        private static MapLayer ShownLayer(Biowork work) =>
            work.Builder == null && work.Cell != null && work.Cell.IsWater ? MapLayer.Under : work.Layer;

        // A work at sea shows only in the view of the layer it was built in: one on the seabed never
        // on the sea's surface (nor in the sky view), one at the surface never on the seabed. On land,
        // like the tile's props: the surface part in the surface and sky views, an under part below
        private static void ShowLayer(Biowork work)
        {
            if (work.View == null) return;
            if (work.Cell != null && work.Cell.IsWater)
            {
                work.View.SetActive(UnderView.Layer == ShownLayer(work));
                return;
            }
            var surface = work.View.transform.Find("Surface");
            var under = work.View.transform.Find("Under");
            if (under == null) { if (surface != null) surface.gameObject.SetActive(true); return; }
            if (surface != null) surface.gameObject.SetActive(!UnderView.On);
            under.gameObject.SetActive(UnderView.On);
        }

        // Frees a work's mesh with its object
        private class MeshCleanup : MonoBehaviour
        {
            public Mesh mesh;
            private void OnDestroy() { if (mesh != null) Destroy(mesh); }
        }

        // ---------- Saving ----------

        public List<BioworkSave> Capture() =>
            works.Where(w => w.Cell != null).Select(w => new BioworkSave { id = w.Definition.id, col = w.Col, row = w.Row, player = w.Owner?.Index ?? -1, builder = w.Builder?.id }).ToList();

        // After the map is made again (older saves have none)
        public void Restore(List<BioworkSave> saved)
        {
            foreach (var w in works.ToList()) Remove(w, false);
            if (grid != null) lastSeed = grid.WorldSeed;
            var players = PlayerManager.Instance != null ? PlayerManager.Instance.Players : null;
            foreach (var s in saved ?? new List<BioworkSave>())
            {
                var def = Get(s.id);
                var cell = grid != null ? grid.GetCell(s.col, s.row) : null;
                if (def == null || cell == null) continue;
                var work = new Biowork(def, s.col, s.row) { Cell = cell, Owner = players?.FirstOrDefault(p => p.Index == s.player),
                                                            Builder = string.IsNullOrEmpty(s.builder) ? null : GameDataLoader.GetSpecies(s.builder) };
                works.Add(work);
                byCell[cell] = work;
            }
            RedrawAll();
            Territory.TerritoryManager.Instance?.Refresh();
            Changed?.Invoke();
        }
    }
}
