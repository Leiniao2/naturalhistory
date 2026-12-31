using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Climate;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Progression;
using NaturalHistory.World;
using UnityEngine;

namespace NaturalHistory.Players
{
    // The 1–10 players of the current game. Picks spread-out start cells when the map is generated,
    // plants each player's habitat center (grove and emblem, PlayerMarker), and activates the
    // factions' iconic animals as periods begin.
    // Player 1 is the human; the others are AI seats (they don't act yet).
    public class PlayerManager : MonoBehaviour
    {
        public const int MinPlayers = 1;
        public const int MaxPlayers = 16; // you and up to 15 competitors, each with their own realm
        // You and the competitors a map of each size suits (GameOptions.MapPlayers: 8 on a medium map)
        public static int DefaultPlayersFor(int mapSizeTier) => GameOptions.MapPlayers[Mathf.Clamp(mapSizeTier, 0, GameOptions.MapPlayers.Length - 1)];
        public static int DefaultPlayerCount => DefaultPlayersFor(GameOptions.MapSizeTier(GameOptions.Next));

        public static PlayerManager Instance { get; private set; }

        public IReadOnlyList<Player> Players => players;
        public Player Human => players.FirstOrDefault(p => p.IsHuman);

        public event Action PlayersChanged;  // a new set of players (a new game, a new map, a load): everything that hangs on them starts again
        public event Action CentersMoved;    // the same players' habitat centers moved (GoAshore): only where they stand changed
        public event Action<Player, IconicAnimalDefinition> AnimalActivated;

        private readonly List<Player> players = new();
        private List<PlayerSetup> setups = new();
        private HexGrid grid;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<PlayerManager>() != null) return;
            new GameObject("PlayerManager").AddComponent<PlayerManager>();
        }

        private void Awake()
        {
            if (Instance != null && Instance != this) { Destroy(gameObject); return; }
            Instance = this;
            if (GameDataLoader.Factions == null) GameDataLoader.Initialize();
            SetSetups(RandomSetup(DefaultPlayerCount, new System.Random()));
            // The game opened straight into play: before the Devonian it begins on the seabed, so
            // the map is built in the under view rather than showing the surface first
            UnderView.Set(GameOptions.StartsUnderSea(GameOptions.StartAge));
        }

        private void Start()
        {
            grid = HexGrid.Instance;
            if (grid != null)
            {
                grid.Generated += OnMapGenerated;
                grid.TerrainChanged += UnderView.Refresh; // the surface opens in the Silurian
                if (grid.IsGenerated) OnMapGenerated();
            }
            if (TurnManager.Instance != null) TurnManager.Instance.OnTurnBegin += OnTurnBegin;
            if (AgeManager.Instance != null) AgeManager.Instance.OnAgeTransition += OnAgeTransition;
        }

        private void OnDestroy()
        {
            if (grid != null) grid.Generated -= OnMapGenerated;
            if (grid != null) grid.TerrainChanged -= UnderView.Refresh;
            if (TurnManager.Instance != null) TurnManager.Instance.OnTurnBegin -= OnTurnBegin;
            if (AgeManager.Instance != null) AgeManager.Instance.OnAgeTransition -= OnAgeTransition;
            if (Instance == this) Instance = null;
        }

        // ---------- Setup ----------

        // count players on distinct random factions; the first one is human
        public static List<PlayerSetup> RandomSetup(int count, System.Random rng)
        {
            var factions = GameDataLoader.Factions.OrderBy(_ => rng.Next()).ToList();
            count = Mathf.Clamp(count, MinPlayers, Mathf.Min(MaxPlayers, factions.Count));
            return factions.Take(count).Select((f, i) => PlayerSetup.For(f, human: i == 0)).ToList();
        }

        public List<PlayerSetup> CurrentSetups() => players.Select(p => p.ToSetup()).ToList();

        // New game: these players on a fresh map, back to turn 1 and the starting Evolution Points.
        // The new game's settings (GameOptions.Next: land area, game length, starting period) take
        // effect first; the clock is set to the starting period before the map is generated, so the
        // map is made for that period's climate and sea level. Games before the Devonian begin on the
        // seabed (start hexes in shallow sea, the under view on), later ones on the surface.
        public void StartNewGame(List<PlayerSetup> newSetups)
        {
            var steps = StartNewGameSteps(newSetups, float.PositiveInfinity);
            while (steps.MoveNext()) { }
        }

        // The same, giving the frame back now and then while the map is made (the loading screen
        // runs it as a coroutine)
        public System.Collections.IEnumerator StartNewGameSteps(List<PlayerSetup> newSetups, float budget = 0.04f)
        {
            GameOptions.Current = GameOptions.Next;
            var ages = AgeManager.Instance;
            ages?.ReloadAges();
            int startTurn = ages != null ? ages.FirstTurnOf(GameOptions.StartAge) : 1;
            SetSetups(newSetups.Select(s => s.ForNewMap()));
            ProgressionManager.Instance?.Restore(Mathf.RoundToInt(ProgressionManager.Instance.StartingPoints * GameOptions.StartPointShare), // by difficulty
                                                 Array.Empty<string>(), Array.Empty<string>());
            TurnManager.Instance?.Restore(startTurn); // the first turn activates the starting period's iconic animals
            var size = GameOptions.MapSize(GameOptions.Current);
            if (grid != null) // places everyone
            {
                var generate = grid.GenerateSteps(size.x, size.y, UnityEngine.Random.Range(1, int.MaxValue), budget);
                while (generate.MoveNext()) yield return generate.Current;
            }
            // the human's own cradle decides the view the map opens on now that it need not follow
            // the period alone (SeaStart: a seabed start for an all-water first starting animal)
            UnderView.Set(Human?.StartCell != null ? Human.StartSite.Layer == MapLayer.Under : GameOptions.StartsUnderSea(GameOptions.StartAge));
            UnderView.Refresh(); // the layer buttons follow the lock before the Silurian
        }

        private static int GameStartTurn => AgeManager.Instance != null ? AgeManager.Instance.FirstTurnOf(GameOptions.StartAge) : 1;

        // Loading a save: call before the map is regenerated so the saved start cells are used.
        // Old saves without players keep the current players on new start cells.
        public void Restore(List<PlayerSetup> saved)
        {
            if (saved != null && saved.Count > 0) SetSetups(saved);
            else SetSetups(setups.Select(s => s.ForNewMap()));
        }

        private void SetSetups(IEnumerable<PlayerSetup> newSetups)
        {
            setups = newSetups.Take(MaxPlayers).Select(s => s.Clone()).ToList();
            if (setups.Count > 0 && !setups.Any(s => s.human)) setups[0].human = true;
            players.Clear();
            for (int i = 0; i < setups.Count; i++) players.Add(new Player(i, setups[i]));
            PlayersChanged?.Invoke();
        }

        // ---------- Map ----------

        private void OnMapGenerated()
        {
            var starts = ChooseStartCells();
            for (int i = 0; i < players.Count; i++)
            {
                var player = players[i];
                player.StartCell = starts[i];
                player.Centers.Clear();
                player.FoundedBy.Clear();
                player.Builders.Clear();
                if (player.StartCell == null) continue;
                // the saved centers (none left: none), else the start cell
                if (setups[i].hasCenters)
                    for (int k = 0; k + 1 < (setups[i].centers?.Count ?? 0); k += 2)
                    {
                        var c = grid.GetCell(setups[i].centers[k], setups[i].centers[k + 1]);
                        var layers = setups[i].centerLayers;
                        var site = new CenterSite(c, layers != null && k / 2 < layers.Count ? (MapLayer)layers[k / 2] : Player.StartLayer);
                        if (c != null && c == player.StartCell && site.Layer == Player.StartLayer) site = player.StartSite; // older saves: a sea start on the surface
                        if (c != null && !player.Centers.Contains(site)) player.Centers.Add(site);
                        var founders = setups[i].centerFounders;
                        if (c != null && founders != null && k / 2 < founders.Count && founders[k / 2] != i) player.FoundedBy[site] = founders[k / 2];
                        var builders = setups[i].centerBuilders;
                        if (c != null && builders != null && k / 2 < builders.Count && !string.IsNullOrEmpty(builders[k / 2])) player.Builders[site] = builders[k / 2];
                    }
                else player.Centers.Add(player.StartSite);
                bool home = player.Centers.Contains(player.StartSite); // its ball or banner stands only while that center does

                if (player.IsHuman)
                {
                    var ball = FindAnyObjectByType<PlayerBall>();
                    if (ball != null)
                    {
                        ball.SetColors(player.Primary, player.Secondary, Loc.T(player.Name));
                        ball.PlaceAt(player.StartCell);
                        ball.SetVisible(home);
                    }
                }
                if (home) PlayerMarker.Create(player, player.StartCell); // grove and emblem, the same for you and the AI
            }
            PlayersChanged?.Invoke();
        }

        // Saved start cells where available; the rest spread out as far from each other as possible
        // (farthest-point sampling over land, seeded by the world seed so it repeats for a map).
        // Each player's own cradle, sea or land (SeaStart): before the Devonian everyone's is still
        // forced to the sea (land isn't open to settle on yet, whatever they picked); from the
        // Devonian on, a player whose first chosen starting animal only lives in the water gets a
        // seabed cradle while the rest get land, so a game can mix the two.
        private HexCell[] ChooseStartCells()
        {
            var result = new HexCell[players.Count];
            if (grid == null || !grid.IsGenerated) return result;

            for (int i = 0; i < setups.Count; i++)
            {
                var cell = setups[i].startCol >= 0 ? grid.GetCell(setups[i].startCol, setups[i].startRow) : null;
                if (cell != null && !cell.IsMountain) result[i] = cell;
            }

            var wantsSea = setups.Select(SeaStart).ToArray();
            var pools = new Dictionary<bool, (List<HexCell> candidates, Dictionary<HexCell, float> open)>();
            foreach (bool sea in wantsSea.Distinct()) pools[sea] = StartPool(sea);
            // if a player's own kind of start has no room at all on this map, the other kind does for sure
            // (StartPool already falls back as far as any non-mountain cell)
            (List<HexCell> candidates, Dictionary<HexCell, float> open) PoolFor(bool sea) =>
                pools.TryGetValue(sea, out var pool) && pool.candidates.Count > 0 ? pool
                    : pools.TryGetValue(!sea, out var other) ? other : (new List<HexCell>(), new Dictionary<HexCell, float>());

            var rng = new System.Random(grid.WorldSeed);
            Dictionary<HexCell, int> islandSize = null;
            Dictionary<HexCell, int> IslandSizes() => islandSize ??=
                Regions(c => !c.IsWater).SelectMany(region => region.Select(c => (c, size: region.Count))).ToDictionary(t => t.c, t => t.size);

            var chosen = result.Where(c => c != null).ToList();
            for (int i = 0; i < result.Length; i++)
            {
                if (result[i] != null) continue;
                var (candidates, open) = PoolFor(wantsSea[i]);
                if (candidates.Count == 0) continue;
                var faction = setups[i].faction;
                bool rolled = rng.NextDouble() < RealmPreferenceChance; // RealmPreferenceChance of the time: a start matching the realm's preferred environment, if any is open to them
                var pool = candidates;
                if (rolled && faction != ZealandiaFaction)
                {
                    var preferred = candidates.Where(c => !chosen.Contains(c) && RealmPreferred(faction, c, IslandSizes())).ToList();
                    if (preferred.Count > 0) pool = preferred;
                }
                float isolation = rolled && faction == ZealandiaFaction ? IsolationWeight : 1f; // Zealandia's own "preference" is distance, not terrain (Long Isolation)
                float Open(HexCell c) => open.TryGetValue(c, out float o) ? o : 0f;
                HexCell best = null;
                float bestScore = float.MinValue;
                foreach (var cell in pool)
                {
                    if (chosen.Contains(cell)) continue;
                    float score = (chosen.Count == 0 ? (float)rng.NextDouble() : chosen.Min(c => WrappedDistance(c, cell)) * isolation + (float)rng.NextDouble() * 0.5f)
                                + OpenWeight * Open(cell);
                    if (score > bestScore) { bestScore = score; best = cell; }
                }
                result[i] = best;
                if (best != null) chosen.Add(best);
            }
            return result;
        }

        // ---------- Realm start preferences ----------

        // Each realm favours a start environment that echoes one of its abilities: RealmPreferenceChance
        // of the time, its start is picked only among the open candidates that match (see RealmPreferred)
        // - unless none of the open candidates do (e.g. a sea start, before the Devonian, for a realm
        // whose preference is on land), in which case the pick falls back to being unbiased, as it
        // always was. The rest of the time it is unbiased too, so the preference never becomes a rule.
        private const float RealmPreferenceChance = 0.75f;
        private const string ZealandiaFaction = "zealandia";
        private const float IsolationWeight = 3f; // Zealandia (Long Isolation): spread it out well beyond the others, rather than tie it to a terrain

        private bool RealmPreferred(string faction, HexCell cell, Dictionary<HexCell, int> islandSize)
        {
            if (cell?.Terrain == null) return false;
            bool water = cell.IsWater;
            var kind = cell.Terrain.kind;
            var neighbors = grid.GetNeighbors(cell);
            bool neighborIsMountain = neighbors.Any(n => n.IsMountain);
            bool neighborIsWater = neighbors.Any(n => n.IsWater);
            bool neighborIsLand = neighbors.Any(n => !n.IsWater);
            bool forest = cell.Feature is TerrainFeature.BroadleafForest or TerrainFeature.ConiferForest or TerrainFeature.Jungle;
            bool smallIsland = !water && islandSize.TryGetValue(cell, out int size) && size <= 12;
            bool nearSmallIsland = smallIsland || (water && neighbors.Any(n => !n.IsWater && islandSize.TryGetValue(n, out int s) && s <= 12));
            bool volcanic = cell.Feature == TerrainFeature.Volcano || cell.Feature == TerrainFeature.Geothermal || cell.UnderFeature != UnderFeature.None;
            bool nearVolcanic = volcanic || neighbors.Any(n => n.Feature == TerrainFeature.Volcano || n.Feature == TerrainFeature.Geothermal || n.UnderFeature != UnderFeature.None);
            bool midOcean = water && !neighborIsLand && !grid.GetCellsInRange(cell, OpenReach).Any(n => !n.IsWater);
            float temperature = ClimateSystem.Instance != null ? ClimateSystem.Instance.Get(cell).TemperatureC : 14f;

            return faction switch
            {
                "palearctic"    => kind == TerrainKind.Tundra,
                "nearctic"      => kind == TerrainKind.Tundra || kind == TerrainKind.IceSheet,
                "oriental"      => !water && neighborIsMountain, // Himalaya: mountains themselves are never a start cell
                "afrotropic"    => kind == TerrainKind.Savanna,
                "neotropic"     => !water && cell.HasRiver,
                "australasia"   => water && neighborIsLand,
                "oceanian"      => nearSmallIsland,
                "antarctic"     => kind == TerrainKind.IceSheet || (water && neighbors.Any(n => !n.IsWater && n.Terrain.kind == TerrainKind.IceSheet)),
                "laurentia"     => water && cell.Under == UnderKind.Seabed,
                "baltica"       => cell.Feature == TerrainFeature.ConiferForest,
                "avalonia"      => water && cell.Under == UnderKind.DeepSeabed,
                "siberia"       => !water && nearVolcanic,
                "cathaysia"     => cell.Feature == TerrainFeature.Karst,
                "gondwana"      => water ? neighborIsLand : neighborIsWater,
                "euramerica"    => kind == TerrainKind.FreshWater,
                "pangaea"       => kind == TerrainKind.Plain && !neighborIsWater,
                "laurasia"      => forest,
                "tethys"        => water && temperature > 20f,
                "panthalassa"   => water && nearVolcanic,
                "iapetus"       => water ? nearSmallIsland : smallIsland,
                "rheic"         => midOcean,
                "ural"          => kind == TerrainKind.Desert,
                "mozambique"    => midOcean,
                "mongolokhotsk" => forest || (!water && neighborIsWater),
                _ => false, // zealandia: handled above as an isolation weight, not a terrain match
            };
        }

        // Whether `setup`'s player starts at the seabed: always before the Devonian (life is all in
        // the sea; whatever they picked, land isn't open yet), else only if their first chosen
        // starting animal (StarterChoices) lives only in the water (ColonyGroup.LivesOnLand) - an
        // empty list (none chosen yet; one is picked for them later) keeps today's land default.
        private static bool SeaStart(PlayerSetup setup)
        {
            var age = AgeManager.Instance != null ? AgeManager.Instance.CurrentAge : GameOptions.StartAge;
            if (GameOptions.StartsUnderSea(age)) return true;
            var first = setup.starters is { Count: > 0 } ? GameDataLoader.GetSpecies(setup.starters[0]) : null;
            return first != null && !ColonyGroup.LivesOnLand(first);
        }

        // The whole core (the start and its 6 neighbours) has to be open: all seabed, or all land,
        // nothing in the way (mountains, solid rock under water, ice). Failing that, the start alone.
        private (List<HexCell> candidates, Dictionary<HexCell, float> open) StartPool(bool sea)
        {
            // In a sea start, seabed of the open ocean (the largest body of water, not a lake or a
            // small enclosed sea) with room around: at least MinSeabed shallow seabed tiles joined to
            // it. Failing that, the open ocean anywhere; failing that, any seabed.
            var ocean = sea ? LargestWater() : null;
            var roomy = sea ? RoomySeabed(ocean) : null;
            List<HexCell> candidates = null;
            foreach (var allowed in sea ? new Func<HexCell, bool>[] { roomy.Contains, ocean.Contains, _ => true } : new Func<HexCell, bool>[] { _ => true })
            {
                candidates = StartCandidates(sea, allowed);
                if (candidates.Count > 0) break;
            }
            if (candidates.Count == 0) // an all-land or all-water map: any non-mountain cell of the right kind
                for (int r = 0; r < grid.Height; r++)
                for (int q = 0; q < grid.Width; q++)
                    if (grid.GetCell(q, r) is { IsMountain: false } c && c.IsWater == sea) candidates.Add(c);

            // A sea start out in the open ocean, not in a corner (a bay, a strait, a nook of the
            // coast): only the most open stretches if there are enough of them, and openness weighs
            // in the choice with the spread
            var open = new Dictionary<HexCell, float>();
            if (sea)
            {
                foreach (var cell in candidates) open[cell] = Openness(cell, ocean);
                var wide = candidates.Where(c => open[c] >= OpenOcean).ToList();
                if (wide.Count >= MinStartCandidates * Mathf.Max(1, players.Count)) candidates = wide;
            }
            return (candidates, open);
        }

        // Start tiles: open (OpenStart) and allowed, best with the whole core open too (when there are
        // enough of those to spread the players out)
        private List<HexCell> StartCandidates(bool sea, Func<HexCell, bool> allowed)
        {
            var candidates = new List<HexCell>();
            var loose = new List<HexCell>();
            int margin = Mathf.RoundToInt(grid.Height * 0.12f); // keep away from the polar edges
            for (int r = margin; r < grid.Height - margin; r++)
            for (int q = 0; q < grid.Width; q++)
            {
                var cell = grid.GetCell(q, r);
                if (!OpenStart(cell, sea, true) || !allowed(cell)) continue;
                loose.Add(cell);
                var around = grid.GetNeighbors(cell);
                if (around.Count == 6 && around.All(n => OpenStart(n, sea, false))) candidates.Add(cell);
            }
            // too few with the whole core open (they would crowd together, and starts whose cores
            // overlap destroy each other's centers on the first turn): the start alone has to be
            return candidates.Count >= MinStartCandidates * Mathf.Max(1, players.Count) ? candidates : loose;
        }

        private const int MinStartCandidates = 4; // per player: fewer open-core tiles than that, and any open start will do

        private const int MinSeabed = 24; // shallow seabed tiles a sea start should have joined to it
        private const int OpenReach = 3;         // tiles around a sea start looked at for its openness
        private const float OpenOcean = 0.8f;    // open ocean: at least this share of them in the world ocean
        private const float OpenWeight = 8f;     // openness against spread (hex steps between players)

        // Share of the tiles within OpenReach of `cell` that are the world ocean (1: open sea all round)
        private float Openness(HexCell cell, HashSet<HexCell> ocean)
        {
            var around = grid.GetCellsInRange(cell, OpenReach);
            return around.Count == 0 ? 0f : around.Count(ocean.Contains) / (float)around.Count;
        }

        // Each connected stretch of tiles passing `inside`
        private List<HashSet<HexCell>> Regions(Func<HexCell, bool> inside)
        {
            var regions = new List<HashSet<HexCell>>();
            var seen = new HashSet<HexCell>();
            for (int r = 0; r < grid.Height; r++)
            for (int q = 0; q < grid.Width; q++)
            {
                var first = grid.GetCell(q, r);
                if (first == null || seen.Contains(first) || !inside(first)) continue;
                var region = new HashSet<HexCell>();
                var stack = new Stack<HexCell>();
                stack.Push(first);
                seen.Add(first);
                while (stack.Count > 0)
                {
                    var c = stack.Pop();
                    region.Add(c);
                    foreach (var n in grid.GetNeighbors(c))
                        if (n != null && !seen.Contains(n) && inside(n)) { seen.Add(n); stack.Push(n); }
                }
                regions.Add(region);
            }
            return regions;
        }

        // The world ocean: the largest stretch of connected water
        private HashSet<HexCell> LargestWater() =>
            Regions(c => c.IsWater).OrderByDescending(r => r.Count).FirstOrDefault() ?? new HashSet<HexCell>();

        // Shallow seabed of the ocean in stretches of at least MinSeabed tiles
        private HashSet<HexCell> RoomySeabed(HashSet<HexCell> ocean)
        {
            var result = new HashSet<HexCell>();
            foreach (var region in Regions(c => ocean.Contains(c) && c.Under == UnderKind.Seabed))
                if (region.Count >= MinSeabed) result.UnionWith(region);
            return result;
        }

        // A tile a player's core can include: in a sea start shallow (or, around the start, deep) open
        // seabed; on land, open ground that isn't ice
        private static bool OpenStart(HexCell cell, bool sea, bool center)
        {
            if (cell?.Terrain == null || cell.IsMountain) return false;
            if (center && cell.Elevation >= WorldGenerator.MountainElevation) return false; // a cradle is never on a mountain, even one an ice age covers later
            if (sea) return cell.IsWater && !UnderView.Blocks(cell.Under) && (cell.Under == UnderKind.Seabed || (!center && cell.Under == UnderKind.DeepSeabed));
            return !cell.IsWater && cell.Terrain.kind != TerrainKind.IceSheet; // (the rock below the land doesn't matter to animals on it)
        }

        // Hex distance on the east–west cylinder
        private int WrappedDistance(HexCell a, HexCell b)
        {
            var (col, row) = b.Coordinates.ToOffsetCoordinates();
            int best = int.MaxValue;
            for (int shift = -1; shift <= 1; shift++)
                best = Mathf.Min(best, a.Coordinates.DistanceTo(HexCoordinates.FromOffsetCoordinates(col + shift * grid.Width, row)));
            return best;
        }

        // ---------- Iconic animals ----------

        private void OnTurnBegin(int turn)
        {
            // Animals of the opening period wake up with the first turn of a game (not when loading)
            if (turn == GameStartTurn && AgeManager.Instance != null && !TurnManager.Restoring) ActivateAnimals(AgeManager.Instance.CurrentAge);
        }

        private void OnAgeTransition(GeologicalAge from, GeologicalAge to)
        {
            ActivateAnimals(to);
            if (from < GeologicalAge.Devonian && to >= GeologicalAge.Devonian) GoAshore();
        }

        // ---------- Going ashore ----------

        // The first turn of the Devonian shows the surface, and every habitat center still in the
        // sea moves onto a land hex its player already holds: one of their groups stands on it if
        // possible, else just inside their territory, nearest the old center, its core clear of
        // the other players' cores. A player holding no land keeps their center.
        private void GoAshore()
        {
            var territory = Territory.TerritoryManager.Instance;
            if (grid == null || territory == null) { UnderView.Set(MapLayer.Surface); return; }
            var colonies = SpeciesColonies.Instance;
            var cores = new Dictionary<Player, HashSet<HexCell>>();
            foreach (var c in territory.Centers)
            {
                if (!cores.TryGetValue(c.Owner, out var set)) cores[c.Owner] = set = new HashSet<HexCell>();
                set.UnionWith(c.Core.Where(x => x != null));
            }

            bool moved = false;
            foreach (var player in players)
            {
                var old = player.StartCell;
                if (old == null || !old.IsWater || !player.Centers.Contains(player.StartSite)) continue; // (not once it was destroyed)
                var occupied = new HashSet<HexCell>(colonies != null
                    ? colonies.Groups.Where(g => g != null && g.Owner?.Index == player.Index && g.Cell != null).Select(g => g.Cell)
                    : Enumerable.Empty<HexCell>());
                var others = new HashSet<HexCell>(cores.Where(kv => kv.Key != player).SelectMany(kv => kv.Value));

                HexCell best = null;
                float bestScore = float.MaxValue;
                for (int r = 0; r < grid.Height; r++)
                for (int q = 0; q < grid.Width; q++)
                {
                    var cell = grid.GetCell(q, r);
                    if (!territory.HoldsAny(cell, player) || !OpenStart(cell, false, true) || others.Contains(cell)) continue;
                    if (grid.GetNeighbors(cell).Any(others.Contains)) continue;
                    if (territory.CenterWithin(cell, Territory.TerritoryManager.MinCenterGap, Player.StartLayer, except: player.StartSite) != null) continue; // as far from the other surface centers as a founded one
                    float score = WrappedDistance(old, cell) + (occupied.Contains(cell) ? 0f : 100f);
                    if (score < bestScore) { bestScore = score; best = cell; }
                }
                if (best == null) continue;

                player.Centers[player.Centers.IndexOf(player.StartSite)] = new CenterSite(best, Player.StartLayer);
                player.StartCell = best;
                cores[player].ExceptWith(grid.GetNeighbors(old).Append(old));
                cores[player].UnionWith(grid.GetNeighbors(best).Append(best));
                moved = true;
                if (player.IsHuman) FindAnyObjectByType<PlayerBall>()?.PlaceAt(best);
                foreach (var marker in old.GetComponentsInChildren<PlayerMarker>()) Destroy(marker.gameObject); // the grove goes with it
                PlayerMarker.Create(player, best);
            }
            UnderView.Set(MapLayer.Surface);
            if (moved) CentersMoved?.Invoke(); // TerritoryManager rebuilds the centers and their names (not PlayersChanged: that would start the AI's EP, the species and the fog over)
        }

        private void ActivateAnimals(GeologicalAge age)
        {
            foreach (var player in players)
            {
                if (player.Faction == null) continue;
                foreach (var animal in player.Faction.iconicAnimals)
                {
                    if (!Enum.TryParse<GeologicalAge>(animal.age, out var animalAge) || animalAge != age) continue;
                    if (player.IsHuman) ProgressionManager.Instance?.AddPoints(animal.bonusEvolutionPoints);
                    Debug.Log($"[Players] {player.Name}: iconic animal {animal.name} ({animal.scientificName}) is now active");
                    AnimalActivated?.Invoke(player, animal);
                }
            }
        }
    }
}
