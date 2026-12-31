using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Players;
using NaturalHistory.Progression;
using NaturalHistory.World;
using UnityEngine;

namespace NaturalHistory.Territory
{
    // Each player's habitat center and the territory around it.
    //
    //   - A center is founded on every player's start hex and is named after a park or landmark of
    //     the player's faction that matches its surroundings (HabitatNames).
    //   - Its 7 hexes (the center and its neighbours) belong to the player (19 with the
    //     vast_heartland realm ability), except a layer of a hex that a wild group lives in (neutral)
    //     or another player's group (theirs).
    //   - Each layer of the map (sky, surface, and the underground or seabed) has a territory of its
    //     own: holding the ground doesn't hold the sky above it or the burrows below.
    //   - Every colony of the player's claims the hex it stands on (only that one) in the layer it
    //     lives in (ColonyGroup.HoldLayer), except where another player holds that layer of the hex.
    //     Territory follows the colonies: hexes no colony (or center or biowork) holds any more fall
    //     back to unclaimed, so a colony moving away carries it along.
    //   - Wild animals never go onto a player's territory in their layer (SpeciesColonies.WildBarred);
    //     a rival player's animals do, though never onto a layer of a tile another side's group holds.
    //   - Every player starts with one colony of a species that fits their center, placed on the core.
    //   - An animal can settle down to found another center where it stands (Found), in the layer
    //     it lives in, more than MinCenterGap tiles from every other one in that layer, anyone's (the
    //     layers don't mind each other: a burrow's center can lie right under a surface one); it is
    //     gone into the new center. Where it stands matters: each center brings EP every turn
    //     (ProgressionManager.Income) for the landforms in its range, and the player's resting
    //     animals in its range heal more for the plant species there (HabitatCenter, ColonyGroup.BeginTurn).
    //   - A center's range is its core and, for each of its owner's bioworks built in the range, the
    //     work's tile and the six around it, so the works widen it and bring it more landforms and
    //     plants (RangeOf). Bioworks can only be built in one's own centers' ranges (Bioworks.Blocker).
    //     A rival player's animal in a center's
    //     layer of its tile takes it over: it is the rival's center now, unless they raze it instead (Raze),
    //     which they can until that turn ends. The same goes for bioworks (Bioworks).
    //   - A center's core is held in its own layer only: a center founded on the surface holds
    //     nothing of the sky above it or the burrows below (but for the tiles other sides' groups
    //     live in, as above).
    //   - A player's bioworks (Bioworks) hold their tile and its 6 neighbours, in the layer their
    //     builder lives in (a reef the seabed, a nest the surface), and those tiles join the range of
    //     the center they were built in.
    //
    //   - Each player's first center, on their start tile, is their cradle (CradleOf). A rival who
    //     takes it has conquered them (IsConquered: Victory's conquest); it can't be razed. Centers
    //     taken from the player who founded them carry a mark under their name (IsTaken).
    // Other players' cores are never taken, but for the layers of their tiles a group of yours lives in.
    // Where two players' colonies claim the same layer of a
    // hex, whoever held it keeps it; otherwise the player listed first gets it.
    public class TerritoryManager : MonoBehaviour
    {
        public static TerritoryManager Instance { get; private set; }

        public event Action TerritoryChanged;

        public IReadOnlyList<HabitatCenter> Centers => centers;
        // Who holds `layer` of `cell` (a hold layer: ColonyGroup.HoldLayer, Niches.HoldLayer), or null
        public Player OwnerOf(HexCell cell, MapLayer layer) => cell != null && owners[(int)layer].TryGetValue(cell, out var p) ? p : null;
        // ... the layer `group` lives in, on `cell` (its own tile if not given)
        public Player OwnerOf(ColonyGroup group, HexCell cell = null) =>
            group == null ? null : OwnerOf(cell ?? group.Cell, Niches.HoldLayer(group.Layer, cell ?? group.Cell));
        // How many tiles `player` holds, each layer of a tile counted (the Test of Time victory)
        public int AreaOf(Player player) =>
            player == null ? 0 : owners.Sum(layer => layer.Values.Count(o => o != null && o.Index == player.Index));
        // Whether `player` holds any layer of `cell`
        public bool HoldsAny(HexCell cell, Player player) =>
            player != null && Layers.Any(l => OwnerOf(cell, l)?.Index == player.Index);
        public static readonly MapLayer[] Layers = { MapLayer.Surface, MapLayer.Under, MapLayer.Sky };
        public HabitatCenter CenterOf(Player player) => centers.FirstOrDefault(c => c.Owner == player);

        private HexGrid grid;
        private SpeciesColonies colonies;
        private PlayerManager playerManager;

        private readonly List<HabitatCenter> centers = new();
        private Dictionary<HexCell, Player>[] owners = NoOwners(); // by layer, (int)MapLayer
        private static Dictionary<HexCell, Player>[] NoOwners() => new[] { new Dictionary<HexCell, Player>(), new(), new() };
        private readonly List<GameObject> labels = new();

        // Per player index: their colony, and where/what it was, so it comes back in the same place
        // when SpeciesColonies re-places every group (another period is shown).
        private readonly Dictionary<int, ColonyGroup> playerColonies = new();
        private readonly Dictionary<int, HexCell> lastColonyCell = new();
        private readonly Dictionary<int, string> lastColonySpecies = new();
        private readonly Dictionary<CenterSite, string> centerNames = new(); // kept, so a center keeps its name as others come and go
        private readonly Dictionary<CenterSite, (int player, int turn)> capturedAt = new(); // centers taken over: by whom, in which turn (Raze)
        private int lastWorldSeed;

        private bool rebuildPending;

        // Every player colony whose moves re-claim territory (founders, reproduced and evolved copies alike),
        // and the wild ones, whose moves do when they stand in or at the edge of a player's territory
        private readonly HashSet<ColonyGroup> watched = new();
        private readonly HashSet<ColonyGroup> wildAtTerritory = new();

        // Spawns the component in any scene that has a HexGrid, so Game.unity doesn't need editing.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<TerritoryManager>() != null) return;
            new GameObject("TerritoryManager").AddComponent<TerritoryManager>();
        }

        private void Awake() => Instance = this;

        private void Start()
        {
            grid          = HexGrid.Instance;
            colonies      = SpeciesColonies.Instance;
            playerManager = PlayerManager.Instance;
            if (grid == null) { Debug.LogWarning("[TerritoryManager] No HexGrid in scene."); return; }
            if (GameDataLoader.Species == null) GameDataLoader.Initialize();

            grid.Generated += RequestRebuild;
            grid.Generated += () => focusDue = true;
            grid.TerrainChanged += HabitatCenter.GroundChanged;
            if (colonies != null) colonies.ColoniesPlaced += RequestRebuild;
            if (playerManager != null) { playerManager.PlayersChanged += RequestRebuild; playerManager.CentersMoved += RequestRebuild; }
            Loc.Changed += RequestRebuild;
            RequestRebuild();
        }

        private void OnDestroy()
        {
            if (grid != null) { grid.Generated -= RequestRebuild; grid.TerrainChanged -= HabitatCenter.GroundChanged; }
            if (colonies != null) colonies.ColoniesPlaced -= RequestRebuild;
            if (playerManager != null) { playerManager.PlayersChanged -= RequestRebuild; playerManager.CentersMoved -= RequestRebuild; }
            Loc.Changed -= RequestRebuild;
            TerritoryBorders.Clear();
            if (Instance == this) Instance = null;
        }

        // The map, the players' start hexes and the colonies are all set up by handlers of the same
        // events, in no fixed order, so the territory is rebuilt once they have all run.
        private void RequestRebuild() => rebuildPending = true;

        private void LateUpdate()
        {
            if (rebuildPending)
            {
                rebuildPending = false;
                Rebuild();
            }
            // the borders once a frame, however many times the territory changed in it (every
            // move and birth of an AI turn changes it)
            if (bordersPending)
            {
                bordersPending = false;
                if (grid != null) TerritoryBorders.Rebuild(owners, grid);
            }
        }
        private bool bordersPending;

        private void Rebuild()
        {
            centers.Clear();
            foreach (var l in labels) if (l != null) Destroy(l);
            labels.Clear();
            if (grid == null || !grid.IsGenerated || playerManager == null) { ApplyOwners(NoOwners()); return; }

            if (grid.WorldSeed != lastWorldSeed) // a new map: forget where colonies used to be
            {
                lastWorldSeed = grid.WorldSeed;
                lastColonyCell.Clear();
                lastColonySpecies.Clear();
                centerNames.Clear();
            }

            var all = playerManager.Players.SelectMany(p => p.Centers).Where(c => c.Cell != null).ToList();
            foreach (var gone in centerNames.Keys.Where(c => !all.Contains(c)).ToList()) centerNames.Remove(gone);
            var taken = new HashSet<string>(centerNames.Values);
            foreach (var player in playerManager.Players)
            {
                var start = player.StartCell;
                if (start == null) continue;
                foreach (var site in player.Centers.Where(c => c.Cell != null))
                {
                    var cell = site.Cell;
                    var core = CoreOf(cell);
                    if (!centerNames.TryGetValue(site, out var name))
                    {
                        centerNames[site] = name = HabitatNames.Pick(player.Faction?.id, core, taken, Loc.F("{0} Range", Loc.T(player.Name)));
                        taken.Add(name);
                    }
                    int stacked = centers.Count(c => c.Cell == cell); // another layer's center on the tile: its name a line lower
                    centers.Add(new HabitatCenter(player, site, Held(player, cell, site.HoldLayer), name));
                    bool cradle = CradleOf(site) != null;
                    labels.Add(CreateLabel(cell, cradle ? Loc.F("{0} · Cradle", Loc.T(name)) : Loc.T(name), player.Primary, stacked));
                    int founder = player.Founder(site);
                    if (founder != player.Index && playerManager.Players.FirstOrDefault(p => p.Index == founder) is Player from)
                        labels.Add(CreateTakenLabel(cell, Loc.F(cradle ? "Cradle taken from {0}" : "Taken from {0}", Loc.T(from.Name)), from.Primary, stacked));
                    // the start center has the player's ball or banner (PlayerManager); founded ones a banner
                    if (!site.Equals(player.StartSite) && stacked == 0) labels.Add(PlayerMarker.Create(player, cell.transform, cell.transform.InverseTransformPoint(cell.SurfacePosition)).gameObject);
                }
                // (the start's surroundings when the player has no center left)
                EnsureColony(player, CoreOf(player.Centers.FirstOrDefault(c => c.Cell != null).Cell ?? start));
            }
            RecomputeTerritory();
            if (focusDue) FocusOnYours();
        }

        // ---------- The opening view ----------

        // A new map (a new game or a loaded one): once your animals are on it, the camera goes to the
        // first of them and the view shows the layer it lives in
        private bool focusDue;

        private void FocusOnYours()
        {
            var human = playerManager.Players.FirstOrDefault(p => p.IsHuman);
            var g = colonies != null && human != null ? colonies.Groups.FirstOrDefault(x => x != null && x.Cell != null && x.Owner == human) : null;
            if (g == null) return; // not placed yet: the next rebuild tries again
            focusDue = false;
            var layer = Niches.LayerOf(g.Niche);
            if (UnderView.Layer != layer) UnderView.Set(layer);
            CameraController.Main?.CenterOn(g.Cell.transform.position);
        }

        // ---------- Colonies ----------

        private void EnsureColony(Player player, List<HexCell> core)
        {
            // (a group the map has just cleared away is only destroyed at the end of the frame, so it
            // also has to still be one of the map's groups)
            if (playerColonies.TryGetValue(player.Index, out var existing) && existing != null
                && colonies != null && colonies.Groups.Contains(existing))
            {
                existing.Owner = player; // the Player object is replaced when a game is set up again
                return;
            }
            if (colonies == null || GameDataLoader.Species == null) return;

            // Once founded, a player's copies (more after reproducing, other species after evolving)
            // are kept by EvolutionManager, which puts them back after the map's groups are rebuilt
            var evolution = EvolutionManager.Instance;
            if (evolution != null && evolution.HasCopies(player))
            {
                foreach (var g in evolution.Respawn(player, core)) Watch(g);
                var any = colonies.Groups.FirstOrDefault(g => g != null && g.Owner?.Index == player.Index);
                if (any != null) { playerColonies[player.Index] = any; return; }
                // none of the player's species lives in this period: found one that does (below)
            }

            // Back where it was if that tile is still there, otherwise on the core around the center
            // (the center itself holds the player's banner or ball).
            var cells = new List<HexCell>();
            if (lastColonyCell.TryGetValue(player.Index, out var last) && last != null) cells.Add(last);
            cells.AddRange(core.Skip(1));
            cells.Add(core[0]);

            var otherSpecies = new HashSet<string>(playerColonies
                .Where(kv => kv.Key != player.Index && kv.Value != null)
                .Select(kv => kv.Value.Definition.id));
            lastColonySpecies.TryGetValue(player.Index, out var previous);
            var alive = GameDataLoader.Species.Where(d => SpeciesColonies.CanTravel(d) && colonies.IsAliveNow(d)).ToList();
            var rng = new System.Random(grid.WorldSeed ^ ((player.Index + 1) * 7919) ^ ((int)grid.DisplayedAge * 31));
            if (FoundStarters(player, cells, rng)) return;

            foreach (var cell in cells)
            {
                if (cell == null) continue;
                // a species fits if it can live here and its niche on the tile is free
                var fits = alive.Where(d => ColonyGroup.CanPlace(d, cell) && colonies.GroupAt(cell, Niches.Of(d, cell)) == null &&
                                            !colonies.HeldByOther(cell, player, d) && // one side a layer of a tile
                                            FoodWeb.HasFood(d, cell, colonies, null)).ToList();
                if (fits.Count == 0) continue;

                // Keep the same species if it still fits; else prefer playable species no other
                // player has and that can evolve further, picking at random among the best.
                var def = fits.FirstOrDefault(d => d.id == previous);
                if (def == null)
                {
                    // in a seabed start, a seafloor species, so it is there in the under view the game opens on
                    bool seabed = Core.GameOptions.StartsUnderSea(grid.DisplayedAge);
                    int Rank(SpeciesDefinition d) => (otherSpecies.Contains(d.id) ? 8 : 0) + (d.playable ? 0 : 4) +
                                                     (WildBirths.FromLongAgo(d, grid.DisplayedAge) ? 6 : 0) + // the period's own animals over microbes of the Ediacaran
                                                     (EvolutionData.From(d.id).Any() ? 0 : 2) +
                                                     (seabed && Niches.LayerOf(Niches.Of(d, cell)) != MapLayer.Under ? 3 : 0); // over evolving further, so the first pick keeps the seabed view
                    int best = fits.Min(Rank);
                    var top = fits.Where(d => Rank(d) == best).ToList();
                    def = top[rng.Next(top.Count)];
                }

                var group = colonies.SpawnColony(def, cell, player, rng.Next());
                if (group == null) continue;
                playerColonies[player.Index]    = group;
                lastColonyCell[player.Index]    = cell;
                lastColonySpecies[player.Index] = def.id;
                Watch(group);
                evolution?.RegisterFounder(player, group, announce: false);
                return;
            }
            Debug.Log($"[TerritoryManager] No species fits the habitat center of {player.Name}; it starts without a colony.");
        }

        // The three founding protists, one from each deep branch of the eukaryotes: what every
        // player begins with in the Ediacaran, a group of each on the core around its habitat
        // center (one group per niche of a tile, so on different tiles where they share a niche).
        public static readonly string[] Starters = { "thecamonas_trahens", "telonema_subtile", "malawimonas_jakobiformis" };

        // At the very start of a game each player gets the three animals chosen on the New Game
        // screen (StarterChoices; repeats are separate groups on separate tiles), or for a player
        // who chose none, three of the period's options that fit their core (KeyStarters; in the
        // Ediacaran always the founding protists). Only at the very start: a player whose species
        // have no living kin in a later period gets one species as before (EnsureColony), not three.
        // A chosen animal that can't live on the core goes on the nearest tile around it that it can.
        // A hunter needs its prey on its tile or next to it (FoodWeb), and at the start there often
        // is none near the core (a tyrannosaur's dinosaurs, a shrew's insects), which used to drop
        // the player's pick without a word: a chosen animal with no food anywhere near is placed
        // where it can live all the same, with a wild group of something it eats beside it
        // (FeedStarter), so it doesn't starve in its first turns. False if none could be placed.
        private bool FoundStarters(Player player, List<HexCell> cells, System.Random rng)
        {
            var evolution = EvolutionManager.Instance;
            bool start = AtGameStart(player);
            var chosen = start ? StarterChoices.Valid(player.Starters, grid.DisplayedAge) : null;
            // (the founding protists only in the Ediacaran: they never die out, so a player re-founded
            // in a later period would otherwise be given them again, and the wild births with them)
            var ids = chosen ?? (grid.DisplayedAge > GeologicalAge.Ediacaran ? (start ? KeyStarters(player, cells, rng) : null) : Starters.ToList());
            if (ids == null) return false;
            ColonyGroup first = null;
            foreach (var id in ids)
            {
                var def = GameDataLoader.GetSpecies(id);
                if (def == null || !colonies.IsAliveNow(def)) continue;
                bool Free(HexCell c) => c != null && ColonyGroup.CanPlace(def, c) && !colonies.HeldByOther(c, player, def) &&
                                        colonies.GroupAt(c, Niches.Of(def, c)) == null && FoodWeb.HasFood(def, c, colonies, null);
                var cell = cells.FirstOrDefault(Free) ?? (chosen != null ? Nearby(cells, player, Free) : null);
                bool hungry = false;
                if (cell == null && chosen != null)
                {
                    bool Room(HexCell c) => c != null && ColonyGroup.CanPlace(def, c) && !colonies.HeldByOther(c, player, def) &&
                                            colonies.GroupAt(c, Niches.Of(def, c)) == null;
                    cell = cells.FirstOrDefault(Room) ?? Nearby(cells, player, Room);
                    hungry = cell != null;
                }
                if (cell == null)
                {
                    Debug.LogWarning($"[Territory] Starter {def.commonName} found no tile near {player.Name}'s core");
                    continue;
                }
                var group = colonies.SpawnColony(def, cell, player, rng.Next());
                if (group == null) continue;
                if (hungry) FeedStarter(def, cell, player, rng);
                Watch(group);
                evolution?.RegisterFounder(player, group, announce: false);
                if (first != null) continue;
                first = group;
                playerColonies[player.Index]    = group;
                lastColonyCell[player.Index]    = cell;
                lastColonySpecies[player.Index] = def.id;
            }
            return first != null;
        }

        // A wild group of something `hunter` eats, on its tile or next to it, for a chosen starter
        // that found no food near its core. The prey is one of the period's animals that finds its
        // own food there (foragers first, so it lives on without hunting); the heaviest-branching
        // such is not preferred, any fitting one will do. Nothing placed if none fits.
        private void FeedStarter(SpeciesDefinition hunter, HexCell cell, Player player, System.Random rng)
        {
            var spots = new List<HexCell> { cell };
            spots.AddRange(grid.GetNeighbors(cell).Where(n => n != null));
            var prey = GameDataLoader.Species
                .Where(d => d != null && d.id != hunter.id && colonies.IsAliveNow(d) && SpeciesColonies.CanTravel(d) && !WildBirths.NeverWild(d) &&
                            (FoodWeb.IsPrey(hunter, d) || hunter.diet == "Scavenger" && d.kingdom == "Animalia"))
                .OrderBy(FoodWeb.Stage).ThenBy(_ => rng.Next())
                .ToList();
            foreach (var d in prey)
            {
                var spot = spots.FirstOrDefault(c => ColonyGroup.CanPlace(d, c) && !colonies.HeldByOther(c, player, d) &&
                                                     colonies.GroupAt(c, Niches.Of(d, c)) == null && FoodWeb.HasFood(d, c, colonies, null));
                if (spot == null) continue;
                if (colonies.SpawnColony(d, spot, null, rng.Next()) == null) continue;
                Debug.Log($"[Territory] {hunter.commonName} starts with no prey nearby: a wild {d.commonName} placed beside it");
                return;
            }
            Debug.LogWarning($"[Territory] {hunter.commonName} starts with no prey nearby and none could be placed: it must hunt");
        }

        // The nearest tile around a core that passes `fits`, ring by ring out to NearbyRings, not
        // on another player's core
        private const int NearbyRings = 6;
        private HexCell Nearby(List<HexCell> core, Player player, Func<HexCell, bool> fits)
        {
            var others = new HashSet<HexCell>(playerManager.Players
                .Where(p => p.Index != player.Index)
                .SelectMany(p => p.Centers.Where(c => c.Cell != null).SelectMany(c => CoreOf(c.Cell))));
            var seen = new HashSet<HexCell>(core.Where(c => c != null));
            var ring = seen.ToList();
            for (int r = 1; r <= NearbyRings && ring.Count > 0; r++)
            {
                ring = ring.SelectMany(c => grid.GetNeighbors(c)).Where(n => n != null && seen.Add(n)).ToList();
                var cell = ring.FirstOrDefault(c => !others.Contains(c) && fits(c));
                if (cell != null) return cell;
            }
            return null;
        }

        // The first turn of a new game (not a later period, nor a game loaded later on), and the
        // player has nothing yet
        private bool AtGameStart(Player player)
        {
            var turns = TurnManager.Instance;
            var ages = AgeManager.Instance;
            if (turns == null || ages == null || grid.DisplayedAge != GameOptions.StartAge) return false;
            if (EvolutionManager.Instance != null && EvolutionManager.Instance.HasCopies(player)) return false;
            return turns.CurrentTurn <= ages.FirstTurnOf(GameOptions.StartAge);
        }

        // Three of the period's starting options for the player's realm (StarterChoices) that stand
        // for the evolution tree's trunk and its important branching points, picked at random
        // weighted by how much of the tree lies ahead of them, from different groups and not
        // ancestor and descendant of one another. Each must be able to live on the habitat center's
        // core. In a seabed start (before the Devonian) seafloor and sea species come first, so they
        // show in the under view the game opens on. Too few options fit: animals of the period
        // (first seen in it or the two before; not microbes, which every period still has) that
        // branch on into others make up the rest.
        private List<string> KeyStarters(Player player, List<HexCell> cells, System.Random rng)
        {
            bool seabed = GameOptions.StartsUnderSea(grid.DisplayedAge);
            bool Fits(SpeciesDefinition d) => cells.Any(c => c != null && ColonyGroup.CanPlace(d, c) &&
                                                         colonies.GroupAt(c, Niches.Of(d, c)) == null && FoodWeb.HasFood(d, c, colonies, null));
            int age = (int)grid.DisplayedAge;
            bool Recent(SpeciesDefinition d) => Enum.TryParse(d.firstAge, true, out GeologicalAge first) && (int)first >= age - 2;
            var pool = StarterChoices.Options(grid.DisplayedAge, player.Faction?.id).Where(d => colonies.IsAliveNow(d) && Fits(d)).ToList();
            if (pool.Count < StarterChoices.Count)
                pool = pool.Concat(GameDataLoader.Species
                    .Where(d => d.playable && d.sizeCm >= 0.1f && Recent(d) && SpeciesColonies.HasModel(d) && colonies.IsAliveNow(d) &&
                                EvolutionData.From(d.id).Any())
                    .OrderByDescending(StarterChoices.Weight)
                    .Where(Fits)
                    .Take(14))
                    .Distinct().ToList();
            if (seabed)
            {
                var under = pool.Where(d => cells.Any(c => c != null && Niches.LayerOf(Niches.Of(d, c)) == MapLayer.Under)).ToList();
                if (under.Count >= StarterChoices.Count) pool = under;
            }
            float Chance(SpeciesDefinition d) => Mathf.Sqrt(StarterChoices.Weight(d) + 1);
            var picked = new List<SpeciesDefinition>();
            while (picked.Count < StarterChoices.Count && pool.Count > 0)
            {
                float roll = (float)rng.NextDouble() * pool.Sum(Chance);
                var pick = pool[pool.Count - 1];
                foreach (var d in pool) { roll -= Chance(d); if (roll <= 0f) { pick = d; break; } }
                picked.Add(pick);
                // the next ones from other groups and other lines of descent
                pool = pool.Where(d => d != pick && d.group != pick.group &&
                                       !StarterChoices.DescendantsOf(pick.id).Contains(d.id) &&
                                       !StarterChoices.DescendantsOf(d.id).Contains(pick.id)).ToList();
            }
            return picked.Select(d => d.id).ToList();
        }

        // ---------- Founding and losing centers ----------

        public const int MinCenterGap = 3; // a new center must be more than this many tiles from every other in its layer

        // A center founded or destroyed, for the human player to hear about (the message and where)
        public static event Action<string, HexCell> Reported;
        public static event Action<HabitatCenter, SpeciesDefinition> Founded; // any player's, and the species that settled (the turn log)
        public static event Action<Player, Player, bool> Conquered; // a center taken: from whom, by whom, and whether it was their cradle (Victory)

        private List<HexCell> CoreOf(HexCell cell)
        {
            var core = new List<HexCell> { cell };
            core.AddRange(grid.GetNeighbors(cell));
            return core;
        }

        // The tiles a center in `layer` of `cell` always holds (HabitatCenter.Core): its core, or with
        // the vast_heartland realm ability (RealmAbilities) the two rings around it, 19 tiles, or with
        // taconic_arc, founded on a small island, every one of the island's tiles - all on its own side
        // of the shore underground (Reaches). Only the territory grows: a player's animals are still
        // placed around a center on the 7.
        private List<HexCell> Held(Player player, HexCell cell, MapLayer layer)
        {
            var held = CoreOf(cell).Where(c => c != null && Reaches(cell, c, layer)).ToList();
            if (RealmAbilities.Has(player, RealmAbilities.TaconicArc) && RealmAbilities.OnSmallIsland(cell))
                foreach (var c in RealmAbilities.LandMassTiles(cell))
                    if (!held.Contains(c) && Reaches(cell, c, layer)) held.Add(c);
            if (RealmAbilities.Share(player, RealmAbilities.VastHeartland) <= 0f) return held;
            foreach (var c in held.Skip(1).ToList())
                foreach (var n in grid.GetNeighbors(c))
                    if (n != null && !held.Contains(n) && Reaches(cell, n, layer)) held.Add(n);
            return held;
        }

        // Whether a center or biowork on `from`, holding it in `layer`, claims `to`: underground the
        // seabed and the soil under the land are apart, so no claim crosses the shore there
        public static bool Reaches(HexCell from, HexCell to, MapLayer layer) =>
            layer != MapLayer.Under || from == null || to == null || from.IsWater == to.IsWater;

        // `player`'s center whose range (HabitatCenter.Range) `cell` is in, the one that heals most
        // where two ranges meet (centers of different layers on the same ground), or null
        public HabitatCenter RangeOf(HexCell cell, Player player) =>
            cell == null || player == null ? null
                : centers.Where(c => c.Owner.Index == player.Index && c.InRange(cell)).OrderByDescending(c => c.HealShare).FirstOrDefault();

        // How much more of its HP a resting animal of `player`'s on `cell` heals a turn, for the
        // plants of the center whose range it is in
        public float HealShareAt(HexCell cell, Player player) => RangeOf(cell, player)?.HealShare ?? 0f;

        // The center on `cell` (in any layer), or the one in `layer` of it
        public HabitatCenter CenterAt(HexCell cell) => cell == null ? null : centers.FirstOrDefault(c => c.Cell == cell);
        public HabitatCenter CenterAt(HexCell cell, MapLayer layer) => cell == null ? null : centers.FirstOrDefault(c => c.Cell == cell && c.Layer == layer);

        // The player whose cradle (first center, on their start tile) the site is, or null
        public Player CradleOf(CenterSite site) =>
            playerManager == null || site.Cell == null ? null : playerManager.Players.FirstOrDefault(p => p.StartCell != null && p.StartSite.Equals(site));
        public Player CradleOf(HabitatCenter center) => center == null ? null : CradleOf(center.Site);

        // Whether a center is held by someone other than the player who founded it
        public static bool IsTaken(HabitatCenter center) => center != null && center.Owner.Founder(center.Site) != center.Owner.Index;

        // The player who founded a center (its owner unless it was taken)
        public Player FounderOf(HabitatCenter center) =>
            center == null || playerManager == null ? null : playerManager.Players.FirstOrDefault(p => p.Index == center.Owner.Founder(center.Site)) ?? center.Owner;

        // Whether `player` has been conquered: a rival holds their cradle
        public bool IsConquered(Player player) =>
            player?.StartCell != null && centers.Any(c => c.Site.Equals(player.StartSite) && c.Owner.Index != player.Index);

        // Whether `cell` is the tile of one of `player`'s centers
        public bool IsOwnCenter(HexCell cell, Player player) =>
            cell != null && player != null && centers.Any(c => c.Cell == cell && c.Owner.Index == player.Index);

        // The nearest center in `layer` at most `within` tiles from `cell`, anyone's (not `except`),
        // or null: the other layers' centers don't count
        public HabitatCenter CenterWithin(HexCell cell, int within, MapLayer layer, CenterSite? except = null) =>
            cell == null ? null : centers.Where(c => c.Cell != null && c.Layer == Niches.HoldLayer(layer, cell) && !(except?.Equals(c.Site) ?? false)
                                                     && Distance(c.Cell, cell) <= within)
                                         .OrderBy(c => Distance(c.Cell, cell)).FirstOrDefault();

        // Hex distance on the east–west cylinder
        public int Distance(HexCell a, HexCell b)
        {
            var (col, row) = b.Coordinates.ToOffsetCoordinates();
            int best = int.MaxValue;
            for (int shift = -1; shift <= 1; shift++)
                best = Mathf.Min(best, a.Coordinates.DistanceTo(HexCoordinates.FromOffsetCoordinates(col + shift * grid.Width, row)));
            return best;
        }

        // Why `group` can't found a habitat center where it stands, or null if it can: it needs an
        // action left, the tile must be more than MinCenterGap from every center in the layer it lives in, it can't be
        // the player's last animal, and only the himalaya realm settles on a mountain (no cradle is ever on one:
        // PlayerManager.OpenStart)
        public string FoundBlocker(ColonyGroup group)
        {
            if (group?.Owner == null || group.Cell == null || grid == null) return Loc.T("Nothing selected");
            if (group.JustBorn) return Loc.T("New this turn: it can act from the next turn");
            if (!group.HasActions()) return Loc.T("No actions left this turn");
            if (Bioworks.Instance?.At(group.Cell) is Biowork work) return Loc.F("Not on a {0}", Loc.T(work.Definition.name));
            if (group.Cell.IsMountain && !RealmAbilities.Has(group.Owner, RealmAbilities.MountainCenters))
                return Loc.T("No habitat center on a mountain (only the Himalaya ability allows it)");
            var near = CenterWithin(group.Cell, MinCenterGap, group.HoldLayer);
            if (near != null) return Loc.F("Too close to {0}: habitat centers must be more than {1} tiles apart", Loc.T(near.Name), MinCenterGap);
            var evolution = EvolutionManager.Instance;
            if (Keeps(group))
            {
                int cost = evolution.FoundCost(group);
                return evolution.CanPay(group, cost) ? null : Loc.F("Needs {0} EP (you have {1})", cost, evolution.PointsOf(group));
            }
            if (evolution != null && evolution.CopiesOf(group.Owner).Count(c => c.group != null) <= 1) return Loc.T("Your last animal can't settle down");
            return null;
        }

        // foundKeeps (an item's signature effect, TraitEffects): the center costs EP and the group stays
        public static bool Keeps(ColonyGroup group) => group != null && EvolutionManager.Instance != null && TraitBonuses.Effects(group).foundKeeps;

        // The group settles down: a new habitat center on its tile, and the group is gone into it
        public bool Found(ColonyGroup group, out string message)
        {
            message = FoundBlocker(group);
            if (message != null) return false;
            var owner = group.Owner;
            var cell  = group.Cell;
            var layer = group.HoldLayer;
            var founder = group.Definition;
            Progression.TreeTasks.Count(group, "found"); // for its species' item tasks
            bool keeps = Keeps(group);
            int cost = keeps ? EvolutionManager.Instance.FoundCost(group) : 0;
            owner.Centers.Add(new CenterSite(cell, layer));
            owner.FoundedBy.Remove(new CenterSite(cell, layer)); // founded by its owner (Player.Founder)
            owner.Builders[new CenterSite(cell, layer)] = founder.id; // its camp is the founder's kind (HabitatGrove)
            if (keeps)
            {
                EvolutionManager.Instance.Pay(group, cost);
                group.SpendActions(1);
            }
            else
            {
                EvolutionManager.Instance?.RemoveCopy(group);
                colonies.DespawnColony(group);
            }
            Rebuild(); // names it and claims its core now, for the income shown
            var center = CenterAt(cell, layer);
            var name = Loc.T(center?.Name ?? "");
            int income = center != null ? IncomeOf(center) : 0;
            if (center != null) Founded?.Invoke(center, founder);
            message = !owner.IsHuman ? null
                    : keeps ? Loc.F("{0} founded (−{1} EP), and the group stays: +{2} EP a turn", name, cost, income)
                    : Loc.F("{0} founded: +{1} EP a turn", name, income);
            return true;
        }

        // EP a center brings each turn for the landforms in its range (HabitatCenter.Points), by
        // difficulty for the human player, grown with the periods (as a biowork's)
        public static int IncomeOf(HabitatCenter center) =>
            center == null ? 0 : Bioworks.IncomeFor(center.Points, center.Owner != null && center.Owner.IsHuman);

        // EP a turn all of `player`'s centers bring
        public int Income(Player player) =>
            player == null ? 0 : Bioworks.IncomeFor(centers.Where(c => c.Owner.Index == player.Index).Sum(c => c.Points), player.IsHuman);

        // What a center `player` founded in `layer` of `cell` would start with: its core's landforms
        // and plant species, its EP a turn and its healing (for the Found button's tip)
        public (List<string> landforms, int plants, int income, float heal) Preview(HexCell cell, MapLayer layer, Player player)
        {
            if (cell == null || grid == null) return (new List<string>(), 0, 0, 0f);
            var core = Held(player, cell, layer);
            var landforms = HabitatCenter.LandformsOf(core);
            int plants = HabitatCenter.PlantsOf(core);
            return (landforms, plants, Bioworks.IncomeFor(HabitatCenter.PointsFor(landforms.Count), player != null && player.IsHuman), HabitatCenter.HealFor(plants));
        }

        // The territory a center `player` founded in `layer` of `cell` would hold, as RecomputeTerritory
        // claims cores: its core's tiles in its own layer, but for those another side's group lives in
        // and those of another player's core in that layer. For the Found button's tip.
        public int ClaimPreview(HexCell cell, MapLayer layer, Player player)
        {
            if (cell == null || grid == null || player == null) return 0;
            int own = 0;
            foreach (var c in Held(player, cell, layer))
            {
                if (c == null) continue;
                if (colonies != null && colonies.HeldByOther(c, player, layer)) continue;
                if (centers.Any(k => k.Owner.Index != player.Index && k.Layer == layer && k.Core.Contains(c))) continue; // a rival's core goes first
                own++;
            }
            return own;
        }

        private static int Turn => TurnManager.Instance != null ? TurnManager.Instance.CurrentTurn : 0;

        // A rival player's animal in a center's layer of its tile takes it over (wild animals don't)
        private void CheckInvaded()
        {
            if (colonies == null) return;
            foreach (var center in centers.ToList())
            {
                var invader = colonies.GroupsAt(center.Cell).FirstOrDefault(g => g != null && g.Owner != null && g.Owner.Index != center.Owner.Index
                                                                                 && g.HoldLayer == center.Layer);
                if (invader != null) CaptureCenter(center, invader.Owner);
            }
        }

        // The center is `by`'s now, with its name; they may raze it instead until the turn ends
        private void CaptureCenter(HabitatCenter center, Player by)
        {
            var owner = center.Owner;
            var site  = center.Site;
            var cell  = site.Cell;
            int founder = owner.Founder(site);
            owner.Centers.Remove(site);
            owner.FoundedBy.Remove(site);
            if (owner.Builders.Remove(site, out var builtBy)) by.Builders[site] = builtBy; else by.Builders.Remove(site);
            if (!by.Centers.Contains(site)) by.Centers.Add(site);
            if (founder != by.Index) by.FoundedBy[site] = founder; else by.FoundedBy.Remove(site); // taken back: unmarked
            capturedAt[site] = (by.Index, Turn);
            ClearMarks(owner, site);
            centers[centers.IndexOf(center)] = new HabitatCenter(by, site, Held(by, cell, site.HoldLayer), center.Name); // for the territory claimed right away
            if (site.Equals(by.StartSite)) // back in its first owner's hands: their ball or banner again
            {
                if (by.IsHuman) FindAnyObjectByType<PlayerBall>()?.SetVisible(true);
                else PlayerMarker.Create(by, cell);
            }
            RequestRebuild();
            var name = Loc.T(center.Name);
            bool cradle = site.Equals(owner.StartSite);
            if (owner.IsHuman) Reported?.Invoke(cradle ? Loc.F("{0} has taken your cradle, {1}: you are conquered until you take it back", Loc.T(by.Name), name)
                                                       : Loc.F("{0} has been taken over by {1}", name, Loc.T(by.Name)), cell);
            else if (by.IsHuman) Reported?.Invoke(cradle ? Loc.F("You took {0}, the cradle of {1}: they are conquered", name, Loc.T(owner.Name))
                                                         : Loc.F("You took over {0} of {1}: it is your center now. Until this turn ends you can raze it instead (Raze).", name, Loc.T(owner.Name)), cell);
            Conquered?.Invoke(owner, by, cradle);
        }

        // The name and the ball or banner on a center's tile, for a center that changes hands or is
        // gone (those of another layer's center there come back with the rebuild that follows)
        private void ClearMarks(Player owner, CenterSite site)
        {
            foreach (Transform child in site.Cell.transform)
                if (child.name == "HabitatName" || child.GetComponent<PlayerMarker>() != null) Destroy(child.gameObject);
            if (owner.IsHuman && site.Equals(owner.StartSite)) FindAnyObjectByType<PlayerBall>()?.SetVisible(false);
        }

        // ---------- Razing what was taken ----------

        // What `group` can raze where it stands, or null: a center or a biowork its owner took
        // over this turn (CaptureCenter, Bioworks), to be rid of it rather than keep it
        public string RazeTarget(ColonyGroup group)
        {
            if (group?.Owner == null || group.Cell == null) return null;
            var center = CenterAt(group.Cell, group.HoldLayer);
            if (center != null && center.Owner.Index == group.Owner.Index && CradleOf(center) == null && capturedAt.TryGetValue(center.Site, out var c)
                && c.player == group.Owner.Index && c.turn == Turn) return center.Name;
            var work = Bioworks.Instance?.At(group.Cell);
            return work != null && work.Owner != null && work.Owner.Index == group.Owner.Index && work.TakenTurn == Turn
                ? work.Definition.name : null;
        }

        // Razes what RazeTarget names: it is gone for good, for its new owner and its old one
        public bool Raze(ColonyGroup group, out string message)
        {
            message = null;
            var what = RazeTarget(group);
            if (what == null) return false;
            var cell = group.Cell;
            var center = CenterAt(cell, group.HoldLayer);
            if (center != null && capturedAt.ContainsKey(center.Site))
            {
                center.Owner.Centers.Remove(center.Site);
                center.Owner.FoundedBy.Remove(center.Site);
                centers.Remove(center);
                centerNames.Remove(center.Site);
                capturedAt.Remove(center.Site);
                ClearMarks(center.Owner, center.Site);
                RequestRebuild();
                RealmAbilities.Destroyed(group.Owner, cell); // messinian_crisis: taken from another player (CaptureCenter)
            }
            else
            {
                var work = Bioworks.Instance.At(cell);
                if (work?.TakenFrom != null) RealmAbilities.Destroyed(group.Owner, cell); // messinian_crisis: taken from another player
                Bioworks.Instance.Raze(work);
            }
            message = group.Owner.IsHuman ? Loc.F("{0} razed", Loc.T(what)) : null;
            return true;
        }

        private void Watch(ColonyGroup group)
        {
            if (group != null && watched.Add(group)) group.Arrived += OnColonyArrived;
        }

        private void OnColonyArrived(ColonyGroup group)
        {
            if (group == null) return;
            if (group.Owner == null) // a wild group: only when it comes into territory or leaves the hole it left there
            {
                if (wildAtTerritory.Contains(group) || AtTerritory(group)) RecomputeTerritory();
                return;
            }
            FogOfWar.Explore(group); // a computer player's group explores as it goes (Victory: Whole Earth)
            lastColonyCell[group.Owner.Index] = group.Cell;
            RecomputeTerritory();
        }

        // ---------- Territory ----------

        // Re-claims territory after colonies appeared or changed outside a move (reproducing, evolving)
        public void Refresh() => RecomputeTerritory();

        private void RecomputeTerritory()
        {
            CheckInvaded();
            var all = colonies != null ? colonies.Groups.Where(g => g != null).ToList() : new List<ColonyGroup>();
            // re-claim whenever any of the players' colonies finishes a move
            watched.RemoveWhere(g => g == null);
            foreach (var g in all) Watch(g);

            // Layers of hexes wild colonies live in: theirs, never claimed by a player
            var wild = new HashSet<(HexCell, MapLayer)>(all.Where(g => g.Owner == null && g.Cell != null).Select(g => (g.Cell, g.HoldLayer)));

            // What each player would hold on their own: every colony's own hex in its layer, and
            // every tile of a biowork and the ones around it in its builder's layer (not wild ones)
            var wanted = new Dictionary<Player, HashSet<(HexCell, MapLayer)>>(); // (in the order players are first met)
            var byIndex = new Dictionary<int, HashSet<(HexCell, MapLayer)>>();
            var withCenters = new HashSet<int>(centers.Select(c => c.Owner.Index));
            HashSet<(HexCell, MapLayer)> Wanted(Player p)
            {
                if (byIndex.TryGetValue(p.Index, out var set)) return set;
                if (!withCenters.Contains(p.Index)) return null;
                return byIndex[p.Index] = wanted[p] = new HashSet<(HexCell, MapLayer)>();
            }
            foreach (var center in centers) Wanted(center.Owner); // (in the centers' order, for 3. below)
            foreach (var g in all)
                if (g.Owner != null && g.Cell != null && !wild.Contains((g.Cell, g.HoldLayer))) Wanted(g.Owner)?.Add((g.Cell, g.HoldLayer));
            if (Bioworks.Instance != null)
                foreach (var work in Bioworks.Instance.Works)
                {
                    if (work.Cell == null || work.Owner == null) continue;
                    var set = Wanted(work.Owner);
                    if (set == null) continue;
                    var layer = work.Layer;
                    foreach (var c in grid.GetNeighbors(work.Cell).Prepend(work.Cell))
                        if (c != null && Reaches(work.Cell, c, layer) && !wild.Contains((c, layer))) set.Add((c, layer));
                }

            WidenRanges();
            var result = NoOwners();
            // a layer of a core tile that a wild group or another player's group lives in isn't the
            // center's: it stays neutral (wild) or goes to that player (2.-4. below)
            bool Free(HexCell c, Player owner, MapLayer layer) => colonies == null || !colonies.HeldByOther(c, owner, layer);
            foreach (var center in centers)                       // 1. cores, in their own layer only
                foreach (var c in center.Core)
                    if (c != null && Free(c, center.Owner, center.Layer)) result[(int)center.Layer].TryAdd(c, center.Owner);
            foreach (var (player, set) in wanted)                 // 2. layers of hexes the player already held
                foreach (var (c, layer) in set)
                    if (!result[(int)layer].ContainsKey(c) && owners[(int)layer].TryGetValue(c, out var prev) && prev?.Index == player.Index)
                        result[(int)layer][c] = player;
            foreach (var (player, set) in wanted)                 // 3. the rest, in player order
                foreach (var (c, layer) in set)
                    result[(int)layer].TryAdd(c, player);
            var cores = new HashSet<HexCell>(centers.SelectMany(center => center.Core).Where(c => c != null));
            foreach (var g in all)                                // 4. a player's group inside someone else's core shows its
                if (g.Owner != null && g.Cell != null && cores.Contains(g.Cell)) //    colours there, centers of its own or not
                    result[(int)g.HoldLayer].TryAdd(g.Cell, g.Owner);
            // 5. wherever it is, the tile a group stands on is its own side's: an intruding player's
            //    colours there, none under a wild group, unless one of the holder's own groups is there too
            var sides = new Dictionary<(HexCell, MapLayer), List<Player>>();
            foreach (var g in all)
            {
                if (g.Cell == null) continue;
                if (!sides.TryGetValue((g.Cell, g.HoldLayer), out var list)) sides[(g.Cell, g.HoldLayer)] = list = new List<Player>();
                list.Add(g.Owner);
            }
            foreach (var ((c, layer), here) in sides)
            {
                var map = result[(int)layer];
                if (!map.TryGetValue(c, out var holder) || holder == null || here.Any(o => SpeciesColonies.SameSide(o, holder))) continue;
                var intruder = here.FirstOrDefault(o => o != null);
                if (intruder != null) map[c] = intruder;
                else map.Remove(c);
            }

            ApplyOwners(result);
            wildAtTerritory.Clear();
            foreach (var g in all)
                if (g.Owner == null && AtTerritory(g)) wildAtTerritory.Add(g);
        }

        // Each center's range: its core, and the tile and neighbours of every biowork of its owner's
        // standing in the range, a work's tiles joining the range in turn (works built on them widen
        // it further). A work in two of its owner's ranges (centers of different layers over the same
        // ground) widens the one in its own layer, else the first.
        private void WidenRanges()
        {
            var ranges = centers.ToDictionary(c => c, c => new HashSet<HexCell>(c.Core.Where(x => x != null)));
            var works = Bioworks.Instance != null
                ? Bioworks.Instance.Works.Where(w => w.Cell != null && w.Owner != null).ToList()
                : new List<Biowork>();
            bool grew = works.Count > 0;
            while (grew)
            {
                grew = false;
                foreach (var work in works.ToList())
                {
                    var into = centers.Where(c => c.Owner.Index == work.Owner.Index && ranges[c].Contains(work.Cell))
                                      .OrderBy(c => c.Layer == work.Layer ? 0 : 1).FirstOrDefault();
                    if (into == null) continue;
                    works.Remove(work);
                    foreach (var n in grid.GetNeighbors(work.Cell).Prepend(work.Cell))
                        if (n != null && Reaches(work.Cell, n, work.Layer)) ranges[into].Add(n);
                    grew = true;
                }
            }
            foreach (var (center, range) in ranges) center.SetRange(range);
        }

        // a wild group in a player's territory, or next to it in its layer (in the hole it makes there)
        private bool AtTerritory(ColonyGroup g)
        {
            if (g.Cell == null || grid == null) return false;
            var map = owners[(int)g.HoldLayer];
            return map.ContainsKey(g.Cell) || grid.GetNeighbors(g.Cell).Any(n => n != null && map.ContainsKey(n));
        }

        private void ApplyOwners(Dictionary<HexCell, Player>[] result)
        {
            owners = result;
            bordersPending = true; // drawn in LateUpdate
            TerritoryChanged?.Invoke();
        }

        // Center name, lying on the near (south) side of the center hex so it doesn't cover the
        // banner or the player's unit. A child of the cell, so it follows the east–west wrap.
        // The center's name under its tile: white, larger than before and bold, with a dark outline
        // (PlayerMarker.Outline) so it reads over any ground, animal or plant
        private static GameObject CreateLabel(HexCell cell, string text, Color color, int line = 0)
        {
            var label = PlayerMarker.CreateLabel(cell.transform, text, color, cell.SurfaceHeight + 0.08f);
            label.gameObject.name = "HabitatName";
            label.transform.localPosition += new Vector3(0f, 0f, -0.42f - 0.22f * line);
            label.characterSize = 0.03f;
            label.fontStyle     = FontStyle.Bold;
            label.color         = Color.white;
            PlayerMarker.Outline(label, new Color(0.05f, 0.07f, 0.08f, 0.9f));
            return label.gameObject;
        }

        // The mark of a center taken from the player who founded it: a smaller line under its name,
        // in that player's colour
        private static GameObject CreateTakenLabel(HexCell cell, string text, Color founderColor, int line = 0)
        {
            var label = PlayerMarker.CreateLabel(cell.transform, text, founderColor, cell.SurfaceHeight + 0.08f);
            label.gameObject.name = "HabitatName";
            label.transform.localPosition += new Vector3(0f, 0f, -0.62f - 0.22f * line);
            label.characterSize = 0.022f;
            label.fontStyle     = FontStyle.Bold;
            label.color         = Color.Lerp(founderColor, new Color(1f, 0.45f, 0.35f), 0.5f);
            PlayerMarker.Outline(label, new Color(0.05f, 0.07f, 0.08f, 0.9f));
            return label.gameObject;
        }
    }
}
