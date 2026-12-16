using System;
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
    // having changed in the millions of years between. Off in Safari Mode,
    // and before the game has begun (no animals or territory of yours yet): everything is in sight.
    //
    // Each sight is kept apart: the surface and the sky share one (fliers look down on the ground,
    // and the ground sees what flies over it), the layer under sea level has its own (Sight). A
    // group sees only in its own layer's sight, and territory only in the layer it is held in, so
    // your animals on land show you nothing of the burrows or the seabed below, nor those below
    // anything above. Until the Silurian the sea's surface and seabed are one (Niches.HoldLayer),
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

        // By sight (Sight): [0] the surface and the sky, [1] the layer under sea level
        private const int Sights = 2;
        private bool[][,] explored, visible;
        private int width, height, mapSeed, shownSight = -1;
        private Texture2D texture;
        private Color32[] pixels;
        private float refreshAt;
        private bool active, textureStale;
        private bool forgetUnseen; // a new period has begun: the next refresh keeps only what is in sight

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

        // The share of all tiles explored, over both sights (the surface and sky, and the layer under
        // sea level): Victory's Whole Earth. 0 with the fog off (nothing is being explored).
        public static float ExploredShare()
        {
            var f = Instance;
            if (f == null || f.explored == null || !f.active) return 0f;
            int seen = 0, all = 0;
            for (int s = 0; s < Sights; s++)
                for (int r = 0; r < f.height; r++)
                for (int q = 0; q < f.width; q++) { all++; if (f.explored[s][q, r]) seen++; }
            return all > 0 ? (float)seen / all : 0f;
        }

        // Which sight a layer sees in: the surface and the sky share one, the layer under sea level has its own
        private static int Sight(MapLayer layer) => layer == MapLayer.Under ? 1 : 0;

        // Whether two layers see each other (the surface and the sky do; the layer under sea level only itself)
        public static bool SameSight(MapLayer a, MapLayer b) => Sight(a) == Sight(b);

        // Whether a group is in the human player's sight, in its own layer (whatever its colouring)
        public static bool InSight(ColonyGroup g) => g != null && IsVisible(g.Cell, g.Layer);

        // Whether a group is shown to the human player: their own always, others only in sight in
        // their own layer (another player's group in protective colouring only with an echolocating
        // or electroreceptive group of yours near it that sees that layer: Combat.Cloaked; the
        // territory still shows)
        public static bool Reveals(ColonyGroup g) =>
            g == null || (g.Owner != null && g.Owner.IsHuman) || (InSight(g) && (!Combat.Cloaked(g) || Combat.HumanSensesNear(g.Cell, layer: g.Layer)));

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
                    foreach (var c in grid.GetCellsInRange(g.Cell, Vision(g) - 1)) Mark(map, c);
                }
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
                for (int s = 0; s < Sights; s++) explored[s] = new bool[width, height];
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
                    bool v = (next[s][q, r] || merged) && !hidden;
                    if (v != visible[s][q, r]) { visible[s][q, r] = v; changed = true; }
                    if (v && !explored[s][q, r]) { explored[s][q, r] = true; changed = true; }
                }
            }
            if (changed || textureStale || shownSight != Sight(UnderView.Layer)) Upload(grid);
            if (changed) Changed?.Invoke();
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

        // The surface's and the sky's explored tiles ...
        public string CaptureExplored() => Capture(0);
        // ... and those of the layer under sea level
        public string CaptureExploredUnder() => Capture(1);

        private string Capture(int sight)
        {
            if (explored == null) return null;
            var map = explored[sight];
            var bytes = new byte[(width * height + 7) / 8];
            for (int r = 0; r < height; r++)
            for (int q = 0; q < width; q++)
                if (map[q, r]) { int i = r * width + q; bytes[i >> 3] |= (byte)(1 << (i & 7)); }
            return Convert.ToBase64String(bytes);
        }

        // Called after the map has been regenerated from the save. Saves from before the layers had
        // their own sight have only `data`, explored by all layers at once: it is kept for both.
        public void RestoreExplored(string data, string underData = null)
        {
            var grid = HexGrid.Instance;
            if (grid == null || !grid.IsGenerated) return;
            ResetMap(grid);
            if (string.IsNullOrEmpty(data)) return; // older save: explored afresh from the animals' sight
            Restore(0, data);
            Restore(1, string.IsNullOrEmpty(underData) ? data : underData);
            refreshAt = 0f;
        }

        private void Restore(int sight, string data)
        {
            byte[] bytes;
            try { bytes = Convert.FromBase64String(data); } catch (FormatException) { return; }
            var map = explored[sight];
            for (int r = 0; r < height; r++)
            for (int q = 0; q < width; q++)
            {
                int i = r * width + q;
                if ((i >> 3) < bytes.Length && (bytes[i >> 3] & (1 << (i & 7))) != 0) map[q, r] = true;
            }
        }
    }
}
