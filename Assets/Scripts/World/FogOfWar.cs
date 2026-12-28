using System;
using System.Collections.Generic;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Players;
using NaturalHistory.Territory;
using UnityEngine;

namespace NaturalHistory.World
{
    // Fog of war for the human player, as in Civilization: tiles never seen lie under cloud; tiles
    // seen before but out of sight now are dimmed and show no animals (their changes go unseen);
    // tiles in sight show everything. What is in sight: every tile within each of your groups'
    // vision (Vision: the tile itself and Vision - 1 rings round it) and your territory.
    // Explored tiles are kept for the game (saved; a new map starts unexplored), until a new period
    // begins: then every tile out of your sight goes back under the cloud (ForgetUnseen), the world
    // having changed in the millions of years between (some realm abilities keep some: Keep). Off in Safari Mode,
    // and before the game has begun (no animals or territory of yours yet): everything is in sight.
    //
    // Each layer has its own sight (Sight): the surface, the layer under sea level and the sky. A
    // group sees only in its own layer's sight (fliers look down on the ground too), and territory
    // only in the layer it is held in, so your animals on land show you nothing of the burrows or the
    // seabed below, nor of the sky above (black until your fliers go up), nor those below anything
    // above. Until the Silurian the sea's surface and seabed are one (Niches.HoldLayer),
    // so on water what either sees is seen in both.
    //
    // Drawn by FogOfWarEffect (a screen pass over the camera, Shaders/FogOfWar) from a texture of
    // the tiles' states in the layer on view; animals out of sight are hidden and unclickable
    // (UnderView.Shows).
    public class FogOfWar : MonoBehaviour
    {
        public const int DefaultVision = 3; // the tile itself and two rings

        public static FogOfWar Instance { get; private set; }

        // Explored or visible tiles changed (the minimap redraws)
        public static event Action Changed;

        private const float RefreshEvery = 0.2f; // seconds

        // By sight (Sight): [0] the surface, [1] the layer under sea level, [2] the sky
        private const int Sights = 3;
        private bool[][,] explored, visible;
        private int width, height, mapSeed, shownSight = -1;
        private Texture2D texture;
        private Color32[] pixels;
        private float refreshAt;
        private bool active, textureStale;
        private bool forgetUnseen; // a new period has begun: the next refresh keeps only what is in sight
        // What each computer player has explored, by player index and sight, for Victory's Whole Earth:
        // kept as they move (Explore) and at each turn's start (ExploreRivals), never drawn
        private readonly System.Collections.Generic.Dictionary<int, bool[][,]> rivals = new();
        private bool forgetRivals;

        private static readonly int FogTexId    = Shader.PropertyToID("_NHFogTex");
        private static readonly int FogParamsId = Shader.PropertyToID("_NHFogParams");
        private static readonly int FogOriginId = Shader.PropertyToID("_NHFogOrigin");

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<FogOfWar>() != null) return;
            new GameObject("FogOfWar").AddComponent<FogOfWar>();
        }

        private void Awake()
        {
            if (Instance != null && Instance != this) { Destroy(gameObject); return; }
            Instance = this;
        }

        private void Start()
        {
            // a new game starts unexplored even on the same map (a loaded save restores its own right after)
            if (PlayerManager.Instance != null) PlayerManager.Instance.PlayersChanged += OnPlayersChanged;
            UnderView.Changed += OnViewChanged;
            if (Core.AgeManager.Instance != null) Core.AgeManager.Instance.OnAgeTransition += OnAgeTransition;
        }

        // A new period: what lies out of sight is unknown again, once the groups stand in it (next Refresh)
        private void OnAgeTransition(GeologicalAge from, GeologicalAge to) => ForgetUnseen();

        public void ForgetUnseen()
        {
            forgetUnseen = true;
            forgetRivals = true;
            refreshAt = 0f;
        }

        // Another layer on view: draw its sight
        private void OnViewChanged()
        {
            refreshAt = 0f;
            textureStale = true;
        }

        private void OnPlayersChanged()
        {
            var grid = HexGrid.Instance;
            if (grid != null && grid.IsGenerated) ResetMap(grid);
        }

        private void OnDestroy()
        {
            if (PlayerManager.Instance != null) PlayerManager.Instance.PlayersChanged -= OnPlayersChanged;
            UnderView.Changed -= OnViewChanged;
            if (Core.AgeManager.Instance != null) Core.AgeManager.Instance.OnAgeTransition -= OnAgeTransition;
            if (Instance == this) Instance = null;
            if (texture != null) Destroy(texture);
            Shader.SetGlobalVector(FogParamsId, Vector4.zero);
        }

        // ---------- Queries ----------

        // Whether the fog is on at all (off: everything counts as visible)
        public static bool Active => Instance != null && Instance.active;

        // Whether a tile is in sight / explored in the layer on view (UnderView.Layer) ...
        public static bool IsVisible(HexCell cell) => IsVisible(cell, UnderView.Layer);
        public static bool IsExplored(HexCell cell) => IsExplored(cell, UnderView.Layer);
        // ... or in `layer`
        public static bool IsVisible(HexCell cell, MapLayer layer) => !Active || Instance.Get(Instance.visible, cell, layer);
        public static bool IsExplored(HexCell cell, MapLayer layer) => !Active || Instance.Get(Instance.explored, cell, layer);

        // The share of all tiles explored, over the surface's and the under layer's sights (not the
        // sky's): Victory's Whole Earth. 0 with the fog off (nothing is being explored).
        public static float ExploredShare() => ExploredShare(PlayerManager.Instance?.Human);

        // ... for any player: the human's from the fog, a computer player's from what it has explored
        public static float ExploredShare(Player player)
        {
            var f = Instance;
            if (f == null || player == null) return 0f;
            bool[][,] maps = player.IsHuman ? (f.active ? f.explored : null) : f.rivals.TryGetValue(player.Index, out var m) ? m : null;
            if (maps == null) return 0f;
            int seen = 0, all = 0;
            for (int s = 0; s < 2; s++)
                for (int r = 0; r < f.height; r++)
                for (int q = 0; q < f.width; q++) { all++; if (maps[s][q, r]) seen++; }
            return all > 0 ? (float)seen / all : 0f;
        }

        // ---------- What the computer players explore ----------

        private bool[][,] RivalMaps(int player)
        {
            if (!rivals.TryGetValue(player, out var maps) || maps[0].GetLength(0) != width || maps[0].GetLength(1) != height)
            {
                maps = new bool[Sights][,];
                for (int s = 0; s < Sights; s++) maps[s] = new bool[width, height];
                rivals[player] = maps;
            }
            return maps;
        }

        // A computer player's group explores what it sees from where it stands (TerritoryManager, as it arrives)
        public static void Explore(ColonyGroup g)
        {
            var f = Instance;
            var grid = HexGrid.Instance;
            if (f == null || f.explored == null || grid == null || g?.Cell == null || g.Owner == null || g.Owner.IsHuman) return;
            f.MarkSight(f.RivalMaps(g.Owner.Index), grid, g, Sight(g.Layer));
        }

        // At the start of each turn (Victory): every computer player's groups and territory explore
        // what they see; after a new period began, all else is forgotten first
        public void ExploreRivals()
        {
            var grid = HexGrid.Instance;
            var players = PlayerManager.Instance?.Players;
            if (grid == null || explored == null || players == null) return;
            if (forgetRivals)
            {
                var before = new System.Collections.Generic.Dictionary<int, bool[][,]>(rivals);
                rivals.Clear();
                forgetRivals = false;
                foreach (var p in players)
                    if (!p.IsHuman && before.TryGetValue(p.Index, out var was) && was[0].GetLength(0) == width && was[0].GetLength(1) == height)
                        Keep(p, was, RivalMaps(p.Index), grid);
            }
            var territory = TerritoryManager.Instance;
            var colonies = SpeciesColonies.Instance;
            foreach (var p in players)
            {
                if (p.IsHuman) continue;
                var maps = RivalMaps(p.Index);
                if (colonies != null)
                    foreach (var g in colonies.Groups)
                        if (g != null && g.Cell != null && g.Owner == p) MarkSight(maps, grid, g, Sight(g.Layer));
                if (territory == null) continue;
                for (int r = 0; r < height; r++)
                for (int q = 0; q < width; q++)
                {
                    var cell = grid.GetCell(q, r);
                    if (cell == null) continue;
                    foreach (var l in TerritoryManager.Layers)
                        if (territory.OwnerOf(cell, l)?.Index == p.Index) maps[Sight(l)][q, r] = true;
                }
            }
        }

        private void MarkSight(bool[][,] maps, HexGrid grid, ColonyGroup g, int sight)
        {
            bool oneSea = !UnderView.SurfaceOpen; // before the Silurian the sea's surface and seabed are one
            foreach (var c in SightOf(g, grid))
            {
                Mark(maps[sight], c);
                if (sight == SkySight) Mark(maps[0], c); // fliers look down on the ground
                else if (oneSea && c.IsWater) Mark(maps[1 - sight], c);
            }
        }

        // Which sight a layer sees in: each its own
        private const int SkySight = 2;
        private static int Sight(MapLayer layer) => layer switch { MapLayer.Under => 1, MapLayer.Sky => SkySight, _ => 0 };

        // Whether two layers see each other close up (Combat: through any colouring): the surface and the
        // sky do; the layer under sea level only itself
        public static bool SameSight(MapLayer a, MapLayer b) => (a == MapLayer.Under) == (b == MapLayer.Under);

        // Whether a group is in the human player's sight, in its own layer (whatever its colouring)
        public static bool InSight(ColonyGroup g) => g != null && IsVisible(g.Cell, g.Layer);

        // Whether a group is shown to the human player: their own always, others only in sight in
        // their own layer (another player's group in protective colouring only with an echolocating
        // or electroreceptive group of yours near it that sees that layer: Combat.Cloaked; the
        // territory still shows)
        public static bool Reveals(ColonyGroup g) =>
            g == null || (g.Owner != null && g.Owner.IsHuman) || (InSight(g) && (!Combat.Cloaked(g) || Combat.HumanSensesNear(g.Cell, layer: g.Layer)
                || Bioworks.Echoes(PlayerManager.Instance?.Human, g.Cell) // (or near a bat roost of the human's)
                || Combat.HumanTouches(g))); // (or touching one of the human's animals)

        private bool Get(bool[][,] maps, HexCell cell, MapLayer layer)
        {
            var map = maps?[Sight(layer)];
            if (cell == null || map == null) return false;
            var (col, row) = cell.Coordinates.ToOffsetCoordinates();
            col = ((col % width) + width) % width;
            return row >= 0 && row < height && map[col, row];
        }

        // How far a species sees, counting its own tile: 3 by default (microbes too, so the opening
        // isn't a pinhole); colonies fixed in place 2; big animals 4; long necks (sauropods,
        // giraffes) and fliers 5 or 4. One more from a mountain top.
        public static int Vision(SpeciesDefinition def, HexCell at = null, bool fixedInPlace = false)
        {
            if (def == null) return DefaultVision;
            int v = DefaultVision;
            string group = def.group ?? "";
            if (group == "Sauropod dinosaur" || group == "Giraffid") v = 5;
            else if (Niches.IsFlyer(def)) v = def.sizeCm >= 300f ? 5 : 4;
            else if (def.sizeCm >= 400f) v = 4;
            if (fixedInPlace) v = Mathf.Min(v, 2);
            if (at != null && at.IsMountain) v++;
            return v;
        }

        // The tiles a group sees: within its vision, and a ring further each way its last move went
        // with world_ocean (RealmAbilities.SeenAhead)
        public static IEnumerable<HexCell> SightOf(ColonyGroup g, HexGrid grid)
        {
            int v = Vision(g);
            foreach (var c in grid.GetCellsInRange(g.Cell, v - 1)) yield return c;
            foreach (var c in RealmAbilities.SeenAhead(g, v)) yield return c;
        }

        public static int Vision(ColonyGroup g) => g == null ? DefaultVision : Vision(g.Definition, g.Cell, !g.CanMove) + Abilities.VisionBonus(g) + TraitBonuses.Effects(g).vision;

        // ---------- Update ----------

        private void LateUpdate()
        {
            var grid = HexGrid.Instance;
            if (grid == null || !grid.IsGenerated) return;
            if (explored == null || width != grid.Width || height != grid.Height || mapSeed != grid.WorldSeed) ResetMap(grid);
            if (Time.unscaledTime < refreshAt) return;
            refreshAt = Time.unscaledTime + RefreshEvery;
            Refresh(grid);
        }

        private void ResetMap(HexGrid grid)
        {
            width = grid.Width;
            height = grid.Height;
            mapSeed = grid.WorldSeed;
            explored = new bool[Sights][,];
            visible = new bool[Sights][,];
            for (int s = 0; s < Sights; s++) { explored[s] = new bool[width, height]; visible[s] = new bool[width, height]; }
            rivals.Clear();
            if (texture != null) Destroy(texture);
            texture = new Texture2D(width, height, TextureFormat.RGBA32, false, true)
            {
                filterMode = FilterMode.Point,
                wrapModeU = TextureWrapMode.Repeat, // the map wraps east–west
                wrapModeV = TextureWrapMode.Clamp,
                name = "NH Fog of war",
            };
            pixels = new Color32[width * height];
            refreshAt = 0f;
            textureStale = true;
        }

        // Recomputes what is in sight, explores it, and uploads the texture if anything changed
        public void Refresh(HexGrid grid = null)
        {
            grid ??= HexGrid.Instance;
            if (grid == null || explored == null) return;
            var human = PlayerManager.Instance != null ? PlayerManager.Instance.Human : null;
            var colonies = SpeciesColonies.Instance;
            var territory = TerritoryManager.Instance;

            var next = new bool[Sights][,];
            for (int s = 0; s < Sights; s++) next[s] = new bool[width, height];
            bool anySource = false;
            if (human != null && colonies != null)
                foreach (var g in colonies.Groups)
                {
                    if (g == null || g.Cell == null || g.Owner != human) continue;
                    anySource = true;
                    var map = next[Sight(g.Layer)]; // each group sees in its own layer's sight only
                    bool flier = g.Layer == MapLayer.Sky; // ... fliers on the ground below too
                    foreach (var c in SightOf(g, grid)) { Mark(map, c); if (flier) Mark(next[0], c); }
                }
            if (human != null) foreach (var c in Bioworks.Scouted(human)) { Mark(next[Sight(MapLayer.Surface)], c); anySource = true; } // beehives' scouts
            if (human != null && territory != null)
                for (int r = 0; r < height; r++)
                for (int q = 0; q < width; q++)
                {
                    var cell = grid.GetCell(q, r);
                    if (cell == null) continue;
                    foreach (var l in TerritoryManager.Layers) // each layer held shows that layer's sight
                        if (territory.OwnerOf(cell, l)?.Index == human.Index) { next[Sight(l)][q, r] = true; anySource = true; }
                }

            bool oneSea = !UnderView.SurfaceOpen; // before the Silurian the sea's surface and seabed are one
            bool on = anySource && !SpeciesColonies.SafariMode;
            bool changed = on != active;
            active = on;
            if (forgetUnseen && anySource) // your animals are in the new period: all else is cloud again
            {
                forgetUnseen = false;
                var was = explored;
                explored = new bool[Sights][,];
                for (int s = 0; s < Sights; s++) explored[s] = new bool[width, height];
                Keep(human, was, explored, grid);
                changed = true;
            }
            for (int r = 0; r < height; r++)
            for (int q = 0; q < width; q++)
            {
                var cell = grid.GetCell(q, r);
                bool hidden = Ink.Hides(cell); // ink blacks a tile out
                bool merged = oneSea && cell != null && cell.IsWater && (next[0][q, r] || next[1][q, r]);
                for (int s = 0; s < Sights; s++)
                {
                    bool v = (next[s][q, r] || (merged && s != SkySight)) && !hidden;
                    if (v != visible[s][q, r]) { visible[s][q, r] = v; changed = true; }
                    if (v && !explored[s][q, r]) { explored[s][q, r] = true; changed = true; }
                }
            }
            if (changed || textureStale || shownSight != Sight(UnderView.Layer)) Upload(grid);
            if (changed) Changed?.Invoke();
        }

        // Whether `player` has explored `cell` in the sight of `layer` (the AI looks for the unknown, Players/AiPlayers)
        public static bool Explored(Player player, HexCell cell, MapLayer layer)
        {
            var f = Instance;
            if (f == null || player == null || cell == null || f.explored == null) return true;
            bool[][,] maps = player.IsHuman ? f.explored : f.rivals.TryGetValue(player.Index, out var m) ? m : null;
            if (maps == null) return false;
            var (col, row) = cell.Coordinates.ToOffsetCoordinates();
            col = ((col % f.width) + f.width) % f.width;
            return row < 0 || row >= f.height || maps[Sight(layer)][col, row];
        }

        // What a player still knows when a new period begins (RealmAbilities): with wegeners_map half
        // the tiles it had explored, at random; with iapetus_suture the lands round the cradles of the
        // rivals it has met. `was`: its explored tiles before, by sight; `now`: the new ones
        private void Keep(Player player, bool[][,] was, bool[][,] now, HexGrid grid)
        {
            if (player == null || was == null) return;
            if (RealmAbilities.KeepsHalfMap(player))
            {
                int age = AgeManager.Instance != null ? (int)AgeManager.Instance.CurrentAge : 0;
                var rng = new System.Random(grid.WorldSeed ^ (player.Index * 7919) ^ (age * 104729));
                for (int s = 0; s < Sights; s++)
                for (int r = 0; r < height; r++)
                for (int q = 0; q < width; q++)
                    if (was[s][q, r] && rng.NextDouble() < RealmAbilities.KeptMap) now[s][q, r] = true;
            }
            foreach (var c in RealmAbilities.MetCradles(player, c => Marked(was[0], c) || Marked(was[1], c)))
                for (int s = 0; s < Sights; s++) Mark(now[s], c);
        }

        private bool Marked(bool[,] map, HexCell cell)
        {
            var (col, row) = cell.Coordinates.ToOffsetCoordinates();
            col = ((col % width) + width) % width;
            return row >= 0 && row < height && map[col, row];
        }

        private void Mark(bool[,] map, HexCell cell)
        {
            var (col, row) = cell.Coordinates.ToOffsetCoordinates();
            col = ((col % width) + width) % width;
            if (row >= 0 && row < height) map[col, row] = true;
        }

        // The texture shows the sight of the layer on view
        private void Upload(HexGrid grid)
        {
            shownSight = Sight(UnderView.Layer);
            var seen = visible[shownSight];
            var known = explored[shownSight];
            for (int r = 0; r < height; r++)
            for (int q = 0; q < width; q++)
                pixels[r * width + q] = new Color32(seen[q, r] ? (byte)255 : (byte)0, known[q, r] ? (byte)255 : (byte)0, 0, 255);
            textureStale = false;
            texture.SetPixels32(pixels);
            texture.Apply(false);
            Shader.SetGlobalTexture(FogTexId, texture);
            Shader.SetGlobalVector(FogParamsId, new Vector4(active ? 1f : 0f, grid.CellSize, width, height));
            var origin = grid.transform.position;
            Shader.SetGlobalVector(FogOriginId, new Vector4(origin.x, origin.z, 0f, 0f));
            FogOfWarEffect.Ensure(active);
        }

        // ---------- Save / load: explored tiles as a bit string (base64), a string per sight ----------

        // The surface's explored tiles ...
        public string CaptureExplored() => Capture(0);

        // The computer players' explored tiles: "player:surface:under:sky" each
        public System.Collections.Generic.List<string> CaptureRivals()
        {
            var list = new System.Collections.Generic.List<string>();
            foreach (var (player, maps) in rivals) list.Add($"{player}:{Encode(maps[0])}:{Encode(maps[1])}:{Encode(maps[2])}");
            return list;
        }

        public void RestoreRivals(System.Collections.Generic.List<string> saved)
        {
            rivals.Clear();
            forgetRivals = false;
            if (saved == null || explored == null) return;
            foreach (var s in saved)
            {
                var parts = s.Split(':');
                if (parts.Length is not (3 or 4) || !int.TryParse(parts[0], out int p)) continue;
                var maps = RivalMaps(p);
                Decode(maps[0], parts[1]);
                Decode(maps[1], parts[2]);
                Decode(maps[2], parts.Length == 4 ? parts[3] : parts[1]); // older saves: the sky saw with the surface
            }
        }
        // ... those of the layer under sea level ...
        public string CaptureExploredUnder() => Capture(1);

        // ... and the sky's
        public string CaptureExploredSky() => Capture(SkySight);

        private string Capture(int sight) => explored == null ? null : Encode(explored[sight]);

        private string Encode(bool[,] map)
        {
            var bytes = new byte[(width * height + 7) / 8];
            for (int r = 0; r < height; r++)
            for (int q = 0; q < width; q++)
                if (map[q, r]) { int i = r * width + q; bytes[i >> 3] |= (byte)(1 << (i & 7)); }
            return Convert.ToBase64String(bytes);
        }

        // Called after the map has been regenerated from the save. Saves from before the layers had
        // their own sight have only `data`, explored by all layers at once: it is kept for each; saves
        // from before the sky had its own, its tiles as the surface's.
        public void RestoreExplored(string data, string underData = null, string skyData = null)
        {
            var grid = HexGrid.Instance;
            if (grid == null || !grid.IsGenerated) return;
            ResetMap(grid);
            if (string.IsNullOrEmpty(data)) return; // older save: explored afresh from the animals' sight
            Restore(0, data);
            Restore(1, string.IsNullOrEmpty(underData) ? data : underData);
            Restore(SkySight, string.IsNullOrEmpty(skyData) ? data : skyData);
            refreshAt = 0f;
        }

        private void Restore(int sight, string data) => Decode(explored[sight], data);

        private void Decode(bool[,] map, string data)
        {
            byte[] bytes;
            try { bytes = Convert.FromBase64String(data); } catch (FormatException) { return; }
            for (int r = 0; r < height; r++)
            for (int q = 0; q < width; q++)
            {
                int i = r * width + q;
                if ((i >> 3) < bytes.Length && (bytes[i >> 3] & (1 << (i & 7))) != 0) map[q, r] = true;
            }
        }
    }
}
