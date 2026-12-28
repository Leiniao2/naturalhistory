using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using UnityEngine;

namespace NaturalHistory.World
{
    // The wild animals of the map. A new game starts with StartShare of the map's tiles in wild
    // groups, StartPerPeriod more for each period later it starts (StartWild): in the Ediacaran a
    // few of each founding protist far from the habitat centers (the players have a group of each,
    // TerritoryManager), then the period's animals, born as at the end of a turn. At the end of each turn, wild groups are born on BirthShare of the tiles out of the
    // human's sight and off every player's territory (so near the players too, just past what they
    // see), one on each such tile that something suits, alive in the period the map shows, able to
    // live and eat there with its niche free: often one of the players' species or a relative of one
    // on the evolution tree (a sibling: another species evolving from the same ancestor; for the
    // founders, which have none, what they evolve into), otherwise any animal of the period, the
    // ones with fewest wild groups first. In the Ediacaran and the Cambrian only on the sea floor.
    // So the players meet their nearest relatives as rivals among the rest of the period's life.
    //
    // The wild groups outlive the period: when the map is rebuilt for another period
    // (SpeciesColonies.PlaceColonies), those whose species still lives are put back where they were,
    // or on the nearest tile round it that suits them (else a far one). Saved with the game (SaveData.wild).
    public class WildBirths : MonoBehaviour
    {
        public static WildBirths Instance { get; private set; }

        private const float BirthShare = 0.025f; // of the tiles out of the human's sight, each turn
        private const int   PutBackNear    = 4;  // a wild group whose tile no longer suits it moves this far at most
        private const int   AgeStartWild   = 3;  // a new period opens with this many times the wild groups it brought over
        private const int   AgeStartPasses = 8;  // …born in up to this many passes (each AgeStartWild times a turn's)
        private const int   FarFromCenters = 6;  // tiles from every habitat center, at least
        private const int   WildFounders   = 3;  // wild groups of each founding protist at an Ediacaran start
        private const float StartShare     = 0.016f; // of the map's tiles: the wild groups a game starting in the Ediacaran opens with
        private const float StartPerPeriod = 0.006f; // …and this many more for each period later it starts
        private const int   StartPasses    = 12;     // passes of births to get there (each AgeStartWild times a turn's)
        private const float KinShare       = 0.4f; // of the births, the players' species and their kin first

        private SpeciesColonies colonies;
        private HexGrid grid;
        private bool turnsHooked;
        private bool foundersDue; // a new map: the wild founders go out once the habitat centers are set
        private bool ageStartDue; // a new period's map is placed: its burst of wild births (AgeStart) is due
        private bool startDue;     // a new game: its wild groups (StartWild) are due
        private float startAt;     // (once the fog of war has caught up with the new map)
        private float ageStartAt;  // (once the fog of war has caught up with the new map)
        private GeologicalAge? lastAge; // the period the wild groups were last placed for
        // the game's own wild groups, set aside while Safari Mode fills the map with every species
        private readonly List<(string species, int col, int row)> beforeSafari = new();
        private bool safariEnding;
        // the wild groups to put back once the map's groups are rebuilt (species id, offset col, row)
        private readonly List<(string species, int col, int row)> pending = new();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<WildBirths>() != null) return;
            new GameObject("WildBirths").AddComponent<WildBirths>();
        }

        private void Awake() => Instance = this;

        private void Start()
        {
            grid     = HexGrid.Instance;
            colonies = SpeciesColonies.Instance;
            if (colonies != null)
            {
                colonies.ColoniesClearing += Remember;
                colonies.ColoniesPlaced   += PutBack;
            }
            SpeciesColonies.SafariModeChanging += OnSafari;
            if (grid != null) { grid.Generated += Forget; grid.TerrainChanged += OnTerrainChanged; }
            HookTurns();
        }

        private void OnDestroy()
        {
            if (colonies != null) { colonies.ColoniesClearing -= Remember; colonies.ColoniesPlaced -= PutBack; }
            if (grid != null) { grid.Generated -= Forget; grid.TerrainChanged -= OnTerrainChanged; }
            SpeciesColonies.SafariModeChanging -= OnSafari;
            if (turnsHooked && TurnManager.Instance != null) TurnManager.Instance.OnTurnEnd -= OnTurnEnd;
            if (Instance == this) Instance = null;
        }

        // TurnManager may start after this component
        private void HookTurns()
        {
            if (turnsHooked || TurnManager.Instance == null) return;
            TurnManager.Instance.OnTurnEnd += OnTurnEnd;
            turnsHooked = true;
        }

        private void Update() { if (!turnsHooked) HookTurns(); }

        // A new map (a new game or a loaded one): no wild groups from the old one
        private void Forget() { pending.Clear(); foundersDue = true; startDue = false; ageStartDue = false; lastAge = AgeNow; }

        private static GeologicalAge AgeNow => AgeManager.Instance != null ? AgeManager.Instance.CurrentAge : GeologicalAge.Ediacaran;

        // The map redrawn: a later period (not the climate shifting within one) gets its burst of births
        private void OnTerrainChanged()
        {
            var age = AgeNow;
            if (lastAge.HasValue && age > lastAge.Value) { ageStartDue = true; ageStartAt = Time.unscaledTime + 0.5f; }
            lastAge = age;
        }

        // The habitat centers are set up by TerritoryManager in a later frame than the map
        private void LateUpdate()
        {
            if (ageStartDue && Time.unscaledTime >= ageStartAt) { ageStartDue = false; AgeStart(); }
            if (startDue && Time.unscaledTime >= startAt) { startDue = false; StartWild(); }
            if (!foundersDue || colonies == null || grid == null || !grid.IsGenerated) return;
            var territory = Territory.TerritoryManager.Instance;
            // (and not the old map's: their tiles were destroyed with it)
            if (territory == null || territory.Centers.Count == 0 || territory.Centers.Any(c => c.Cell == null)) return;
            foundersDue = false;
            startDue = true; startAt = Time.unscaledTime + 0.5f;
        }

        // A new game's wild groups: StartShare of the tiles, StartPerPeriod more for each period after
        // the Ediacaran it starts in; the founding protists first (only in the Ediacaran: later they
        // are long gone from the wild, FromLongAgo), then births as at the end of a turn
        private void StartWild()
        {
            if (colonies == null || grid == null || !grid.IsGenerated || SpeciesColonies.SafariMode) return;
            PlaceWildFounders();
            int periods = Mathf.Max(0, (int)AgeNow - (int)GeologicalAge.Ediacaran);
            int target = Mathf.RoundToInt(grid.Width * grid.Height * (StartShare + StartPerPeriod * periods));
            int wild = colonies.Groups.Count(g => g != null && g.Owner == null), born = 0;
            var rng = new System.Random(grid.WorldSeed ^ 0x2b9c);
            for (int pass = 0; pass < StartPasses && wild + born < target; pass++)
            {
                int n = Births(rng, BirthShare * AgeStartWild, target - wild - born);
                if (n == 0) break;
                born += n;
            }
            Debug.Log($"[WildBirths] The game opens with {wild + born} wild groups (aimed at {target}).");
        }

        // A few wild groups of each founding protist, far from every habitat center
        private void PlaceWildFounders()
        {
            var rng = new System.Random(grid.WorldSeed ^ 0x51f7);
            foreach (var id in Territory.TerritoryManager.Starters)
            {
                var def = GameDataLoader.GetSpecies(id);
                if (def == null || string.IsNullOrEmpty(def.model) || !colonies.IsAliveNow(def) || FromLongAgo(def, AgeNow)) continue;
                for (int i = 0; i < WildFounders; i++)
                {
                    var cells = FarCells(def);
                    if (cells.Count == 0) break;
                    colonies.SpawnColony(def, cells[rng.Next(cells.Count)], null, rng.Next());
                }
            }
        }

        // ---------- Births ----------

        private void OnTurnEnd(int turn)
        {
            if (colonies == null || grid == null || !grid.IsGenerated || SpeciesColonies.SafariMode) return;
            int births = Births(new System.Random(grid.WorldSeed ^ (turn * 7349)), BirthShare);
            if (births > 0) Debug.Log($"[WildBirths] {births} wild groups born out of the players' sight.");
        }

        // A new period: AgeStartWild times the wild groups that came through, in a few big passes
        private void AgeStart()
        {
            if (colonies == null || grid == null || !grid.IsGenerated || SpeciesColonies.SafariMode) return;
            int wild = colonies.Groups.Count(g => g != null && g.Owner == null);
            int target = Mathf.Max(wild * AgeStartWild, wild + 1), born = 0;
            var rng = new System.Random(grid.WorldSeed ^ 0x6e7a ^ wild);
            for (int pass = 0; pass < AgeStartPasses && wild + born < target; pass++)
            {
                int n = Births(rng, BirthShare * AgeStartWild, target - wild - born);
                if (n == 0) break;
                born += n;
            }
            if (born > 0) Debug.Log($"[WildBirths] {born} wild groups born for the new period ({wild} came through).");
        }

        // One pass of births on `share` of the unseen tiles (at most `max` births); how many were born.
        // On a tile, KinShare of the time one of the players' species or their kin if any suits it,
        // else any animal of the period that does; among those, the fewer wild groups a species
        // already has on the map the likelier it is, so the wild world doesn't fill with a few.
        private int Births(System.Random rng, float share, int max = int.MaxValue)
        {
            var kin = Siblings().ToList();
            var fauna = PeriodFauna().ToList();
            if (kin.Count == 0 && fauna.Count == 0) return 0;
            var count = new Dictionary<string, int>();
            foreach (var g in colonies.Groups)
                if (g != null && g.Owner == null && g.Definition != null)
                    count[g.Definition.id] = count.GetValueOrDefault(g.Definition.id) + 1;
            var blind = BlindCells();
            int births = 0, tries = Mathf.RoundToInt(blind.Count * share);
            for (int i = 0; i < tries && blind.Count > 0 && births < max; i++)
            {
                int k = rng.Next(blind.Count);
                var cell = blind[k];
                blind[k] = blind[blind.Count - 1];
                blind.RemoveAt(blind.Count - 1);
                var fits = rng.NextDouble() < KinShare ? kin.Where(d => Unseen(d, cell) && CanBeBornAt(d, cell)).ToList() : null;
                if (fits == null || fits.Count == 0) fits = fauna.Where(d => Unseen(d, cell) && CanBeBornAt(d, cell)).ToList();
                if (fits.Count == 0) fits = kin.Where(d => Unseen(d, cell) && CanBeBornAt(d, cell)).ToList();
                if (fits.Count == 0) continue;
                var def = Rarest(fits, count, rng);
                if (colonies.SpawnColony(def, cell, null, rng.Next()) == null) continue;
                count[def.id] = count.GetValueOrDefault(def.id) + 1;
                births++;
            }
            return births;
        }

        // One of `fits` at random, weighted 1 / (1 + its wild groups on the map)
        private static SpeciesDefinition Rarest(List<SpeciesDefinition> fits, Dictionary<string, int> count, System.Random rng)
        {
            double total = 0;
            foreach (var d in fits) total += 1.0 / (1 + count.GetValueOrDefault(d.id));
            double r = rng.NextDouble() * total;
            foreach (var d in fits)
                if ((r -= 1.0 / (1 + count.GetValueOrDefault(d.id))) <= 0) return d;
            return fits[fits.Count - 1];
        }

        // Every species with a model alive in the period and first seen in it or the LongAgo before
        private IEnumerable<SpeciesDefinition> PeriodFauna() =>
            GameDataLoader.Species.Where(d => d != null && !string.IsNullOrEmpty(d.model) && colonies.IsAliveNow(d) && !FromLongAgo(d, AgeNow));

        // Tiles a wild group can be born on unseen: not players' territory in every layer (CanBeBornAt
        // checks the layer it would live in) and out of what the human sees right now in some layer
        // (Unseen checks the one it would live in; the computer players don't mind animals turning up by them)
        private List<HexCell> BlindCells()
        {
            var territory = Territory.TerritoryManager.Instance;
            var blind = new List<HexCell>();
            for (int r = 0; r < grid.Height; r++)
            for (int q = 0; q < grid.Width; q++)
            {
                var cell = grid.GetCell(q, r);
                if (cell == null || (territory != null && Territory.TerritoryManager.Layers.All(l => territory.OwnerOf(cell, l) != null))) continue;
                if (FogOfWar.Active && FogOfWar.IsVisible(cell, MapLayer.Surface) && FogOfWar.IsVisible(cell, MapLayer.Under)) continue;
                blind.Add(cell);
            }
            return blind;
        }

        // Whether `def` born on `cell` would be out of the human's sight, in the layer it would live in
        private static bool Unseen(SpeciesDefinition def, HexCell cell) =>
            !FogOfWar.Active || !FogOfWar.IsVisible(cell, Niches.HoldLayer(def, cell));

        // Ediacaran and Cambrian: only sea-floor life (no wild animals on land or at the sea surface yet)
        private static bool EarlyPeriod =>
            AgeManager.Instance != null && AgeManager.Instance.CurrentAge <= GeologicalAge.Cambrian;

        // The great apes and the human line (Hominidae: species.json groups "Great ape" and "Hominin")
        // are never wild: they come only from a player's evolving
        public static bool NeverWild(SpeciesDefinition def) => def?.group is "Hominin" or "Great ape";

        public bool CanBeBornAt(SpeciesDefinition def, HexCell cell)
        {
            if (NeverWild(def)) return false;
            if (!ColonyGroup.CanPlace(def, cell)) return false; // its habitat, where it can move
            if (SpeciesColonies.WildBarred(cell, Niches.HoldLayer(def, cell))) return false; // never in a player's territory (in the layer it would live in)
            var niche = Niches.Of(def, cell);
            if (EarlyPeriod && (!cell.IsWater || Niches.LayerOf(niche) != MapLayer.Under)) return false;
            return colonies.GroupAt(cell, niche) == null && !colonies.HeldByOther(cell, null, def) && FoodWeb.HasFood(def, cell, colonies, null);
        }

        // Tries the candidate species in random order until one has a far tile to be born on
        public ColonyGroup BirthOne(System.Random rng)
        {
            var candidates = Siblings().ToList();
            while (candidates.Count > 0)
            {
                int i = rng.Next(candidates.Count);
                var def = candidates[i];
                candidates.RemoveAt(i);
                var cells = FarCells(def);
                if (cells.Count == 0) continue;
                var cell = cells[rng.Next(cells.Count)];
                var group = colonies.SpawnColony(def, cell, null, rng.Next());
                if (group == null) continue;
                Debug.Log($"[WildBirths] A wild {def.commonName} is born far from the habitat centers.");
                return group;
            }
            return null;
        }

        // The players' species themselves, and the species evolving from the same ancestor as one of
        // them (for a species without one, the founders at the root of the tree: what it evolves
        // into), alive now. Those first seen more than LongAgo periods back (the founding protists
        // and their kin, which never die out) aren't born wild: a player still holding a protist in
        // the Permian would otherwise fill the map with Ediacaran microbes.
        private IEnumerable<SpeciesDefinition> Siblings()
        {
            var owned = new HashSet<string>(colonies.Groups.Where(g => g != null && g.Owner != null).Select(g => g.Definition.id));
            var seen  = new HashSet<string>();
            foreach (var id in owned)
            {
                var own = GameDataLoader.GetSpecies(id);
                if (seen.Add(id) && own != null && !string.IsNullOrEmpty(own.model) && colonies.IsAliveNow(own) && !FromLongAgo(own, AgeNow)) yield return own;
                var parents = EvolutionData.To(id).Select(l => l.from).Distinct().ToList();
                var relatives = parents.Count > 0 ? parents.SelectMany(p => EvolutionData.From(p)) : EvolutionData.From(id);
                foreach (var link in relatives)
                {
                    if (!seen.Add(link.to)) continue;
                    var def = GameDataLoader.GetSpecies(link.to);
                    if (def != null && !string.IsNullOrEmpty(def.model) && colonies.IsAliveNow(def) &&
                        !FromLongAgo(def, AgeNow)) yield return def;
                }
            }
        }

        private const int LongAgo = 2; // periods

        // Whether `def` was first seen more than LongAgo periods before `age`
        public static bool FromLongAgo(SpeciesDefinition def, GeologicalAge age) =>
            System.Enum.TryParse(def.firstAge, true, out GeologicalAge first) && age - first > LongAgo;

        // Tiles `def` can live and eat on, its niche free, at least FarFromCenters from every habitat center
        private List<HexCell> FarCells(SpeciesDefinition def)
        {
            var centers = Territory.TerritoryManager.Instance != null
                ? Territory.TerritoryManager.Instance.Centers.Select(c => c.Cell).Where(c => c != null).ToList()
                : new List<HexCell>();
            var result = new List<HexCell>();
            for (int r = 0; r < grid.Height; r++)
            for (int q = 0; q < grid.Width; q++)
            {
                var cell = grid.GetCell(q, r);
                if (cell == null || !CanBeBornAt(def, cell)) continue;
                if (centers.Any(c => Distance(c, cell) < FarFromCenters)) continue;
                if (!Unseen(def, cell)) continue; // never in the human's sight
                result.Add(cell);
            }
            return result;
        }

        // The closest tile within PutBackNear of `from` that `def` can be born on, or null
        private HexCell NearestCell(SpeciesDefinition def, HexCell from)
        {
            HexCell best = null;
            int bestD = int.MaxValue;
            foreach (var c in grid.GetCellsInRange(from, PutBackNear))
            {
                if (c == null || !CanBeBornAt(def, c)) continue;
                int d = Distance(from, c);
                if (d < bestD) { best = c; bestD = d; }
            }
            return best;
        }

        // Hex distance, the short way round the east–west wrap
        private int Distance(HexCell a, HexCell b)
        {
            var (ac, ar) = a.Coordinates.ToOffsetCoordinates();
            var (bc, br) = b.Coordinates.ToOffsetCoordinates();
            int best = int.MaxValue;
            for (int shift = -1; shift <= 1; shift++)
                best = Mathf.Min(best, HexCoordinates.FromOffsetCoordinates(ac, ar)
                    .DistanceTo(HexCoordinates.FromOffsetCoordinates(bc + shift * grid.Width, br)));
            return best;
        }

        // ---------- Across periods ----------

        // Before the map's groups are cleared: where the wild ones are (in Safari Mode the map places
        // every species itself; leaving it, the groups set aside on entering come back)
        private void Remember()
        {
            pending.Clear();
            if (safariEnding) { pending.AddRange(beforeSafari); beforeSafari.Clear(); safariEnding = false; return; }
            if (SpeciesColonies.SafariMode) return;
            pending.AddRange(WildNow());
        }

        private List<(string species, int col, int row)> WildNow()
        {
            var list = new List<(string, int, int)>();
            foreach (var g in colonies.Groups)
                if (g != null && g.Owner == null && g.Definition != null && g.Cell != null)
                {
                    var (col, row) = g.Cell.Coordinates.ToOffsetCoordinates();
                    list.Add((g.Definition.id, col, row));
                }
            return list;
        }

        private void OnSafari(bool on)
        {
            if (colonies == null) return;
            if (on) { beforeSafari.Clear(); beforeSafari.AddRange(WildNow()); }
            else safariEnding = true;
        }

        // After: the ones still alive back on their tile if it still suits them, else on another far one
        // (not those first seen more than LongAgo periods back, the Ediacaran microbes)
        private void PutBack()
        {
            if (pending.Count == 0 || grid == null) return;
            var rng = new System.Random(grid.WorldSeed ^ 0x3a1d ^ pending.Count);
            foreach (var (species, col, row) in pending)
            {
                var def = GameDataLoader.GetSpecies(species);
                if (def == null || string.IsNullOrEmpty(def.model) || !colonies.IsAliveNow(def) || FromLongAgo(def, grid.DisplayedAge) || NeverWild(def)) continue; // (an older save's wild hominids are gone)
                var cell = grid.GetCell(col, row);
                if (cell == null || !ColonyGroup.CanPlace(def, cell) || colonies.GroupAt(cell, Niches.Of(def, cell)) != null || colonies.HeldByOther(cell, null, def))
                {
                    var near = cell == null ? null : NearestCell(def, cell);
                    if (near != null) { colonies.SpawnColony(def, near, null, rng.Next()); continue; }
                    var cells = FarCells(def);
                    if (cells.Count == 0) continue;
                    cell = cells[rng.Next(cells.Count)];
                }
                colonies.SpawnColony(def, cell, null, rng.Next());
            }
            pending.Clear();
        }

        // ---------- Saving ----------

        public void Capture(Save.SaveData data)
        {
            data.wild.Clear();
            if (colonies == null) return;
            // in Safari Mode the game's own wild groups are the ones set aside
            foreach (var (species, col, row) in SpeciesColonies.SafariMode ? beforeSafari : WildNow())
                data.wild.Add(new WildSave { species = species, col = col, row = row });
        }

        // After the map and the players' copies are back
        public void Restore(Save.SaveData data)
        {
            if (data?.wild == null || colonies == null) return;
            foundersDue = false; startDue = false; // the saved game has its own wild groups
            ageStartDue = false; lastAge = AgeNow;
            foreach (var g in colonies.Groups.Where(g => g != null && g.Owner == null).ToList()) colonies.DespawnColony(g);
            pending.Clear();
            foreach (var w in data.wild) pending.Add((w.species, w.col, w.row));
            PutBack();
        }
    }

    [System.Serializable]
    public class WildSave
    {
        public string species;
        public int col = -1;
        public int row = -1;
    }
}
