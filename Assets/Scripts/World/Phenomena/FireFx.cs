using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace NaturalHistory.World
{
    // ---- Wildfire: the fire catches on the first tile and runs on through the others in the order
    // it reaches them (NaturalEvents.FireArea), a front of flames licking across the ground: every
    // tongue catches when the front reaches its spot (the time from the nearest tile already
    // burning, so the front runs on unbroken from tile to tile), blazes and dies down behind it.
    // Tall crown fire in forests, a low, quick line of flames in grass; sparks rise and swirl
    // downwind; black smoke billows up in columns leaning downwind, paler off the smouldering char
    // after; an orange light flickers over the burning part. As the flames pass a tile it turns to
    // char (BurntLand.Scorch). The flames, sparks and smoke are quads animated on the GPU
    // (Resources/Shaders/FxFire): two draws for the whole fire.

    public class FireFx : PhenomenonFx
    {
        public List<HexCell> area = new();
        public Vector3 wind = Vector3.right;

        private const float SpreadPerTile = 0.2f;  // of the effect: the front's time from one tile's centre to the next
        private const float MaxSpread = 0.45f;     // the front reaches the farthest tile by then
        private const float ScorchAfter = 0.1f;    // a tile turns to char this long after the front reaches its centre

        private static Material fireMaterial, smokeMaterial;
        private static readonly int FireId = Shader.PropertyToID("_Fire"), WindId = Shader.PropertyToID("_Wind");
        private MaterialPropertyBlock fxBlock;
        private Part flames, smoke;
        private Vector3[] centres;
        private float[] lit;       // when the front reaches each tile's centre (0..1 of the effect)
        private bool[] scorched;
        private float spread;      // the front's time per centre-to-centre distance
        private float distance;    // centre to centre
        private Light glow;
        public readonly List<HexCell> Scorched = new(); // the tiles the flames have passed so far

        protected override void Build()
        {
            if (area == null || area.Count == 0) area = new List<HexCell> { cell };
            int n = area.Count;
            centres = new Vector3[n];
            for (int i = 0; i < n; i++) centres[i] = Toward(area[i]);
            distance = Mathf.Sqrt(3f) * s;

            // the front's time to each tile: hops from the first, through the burning tiles
            var hops = new int[n];
            for (int i = 1; i < n; i++) hops[i] = int.MaxValue;
            var queue = new Queue<int>();
            queue.Enqueue(0);
            while (queue.Count > 0)
            {
                int a = queue.Dequeue();
                for (int b = 0; b < n; b++)
                    if (hops[b] == int.MaxValue && (centres[a] - centres[b]).magnitude < distance * 1.2f) { hops[b] = hops[a] + 1; queue.Enqueue(b); }
            }
            int far = 0;
            for (int i = 0; i < n; i++) { if (hops[i] == int.MaxValue) hops[i] = i; far = Mathf.Max(far, hops[i]); } // (unconnected: in order)
            spread = far > 0 ? Mathf.Min(SpreadPerTile, MaxSpread / far) : 0.3f; // one tile: from its centre out over a third
            lit = new float[n];
            scorched = new bool[n];
            for (int i = 0; i < n; i++) lit[i] = hops[i] * spread;

            BuildMeshes();
            glow = AddLight(new Color(1f, 0.5f, 0.18f), 3f + 0.4f * n);
        }

        // When the front reaches a point: from the nearest tile burning first, a little ragged
        private float Ignite(Vector3 p)
        {
            float best = float.MaxValue;
            for (int j = 0; j < centres.Length; j++)
                best = Mathf.Min(best, lit[j] + (p - centres[j]).magnitude / distance * spread);
            return best;
        }

        private static bool Forested(HexCell c) => c.Feature is TerrainFeature.BroadleafForest or TerrainFeature.ConiferForest or TerrainFeature.Jungle;

        private void BuildMeshes()
        {
            if (fireMaterial == null || smokeMaterial == null)
            {
                var shader = Resources.Load<Shader>("Shaders/FxFire") ?? Shader.Find("NaturalHistory/FxFire");
                if (shader == null) return;
                fireMaterial = new Material(shader) { name = "FireFlames", hideFlags = HideFlags.DontSave, renderQueue = 3010 };
                fireMaterial.SetFloat("_SrcBlend", (float)BlendMode.One);
                fireMaterial.SetFloat("_DstBlend", (float)BlendMode.One);
                smokeMaterial = new Material(shader) { name = "FireSmoke", hideFlags = HideFlags.DontSave, renderQueue = 3000 };
                smokeMaterial.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
                smokeMaterial.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
            }
            var fire = new Quads();
            var puffs = new Quads();
            for (int i = 0; i < area.Count; i++)
            {
                bool forest = Forested(area[i]);
                int tongues = forest ? 40 : 46;
                for (int k = 0; k < tongues; k++)
                {
                    var p = OnGround(centres[i] + InHex());
                    float catches = Ignite(p) + R(-0.02f, 0.03f);
                    // crown fire: tall tongues among the trees, a few towering; grass: low and quick
                    float size = forest ? (k % 7 == 0 ? R(0.9f, 1.3f) : R(0.45f, 0.8f)) : R(0.18f, 0.34f);
                    float life = forest ? R(0.28f, 0.45f) : R(0.16f, 0.26f);
                    fire.Add(p, 0f, catches, size, life, true, rng);
                }
                for (int k = 0; k < 26; k++) // sparks
                {
                    var p = OnGround(centres[i] + InHex(), 0.03f * s);
                    fire.Add(p, 1f, Ignite(p), R(0.008f, 0.016f), forest ? 0.4f : 0.26f, false, rng);
                }
                for (int k = 0; k < (forest ? 32 : 22); k++) // smoke
                {
                    var p = OnGround(centres[i] + InHex() * 0.8f);
                    puffs.Add(p, 2f, Ignite(p), forest ? R(0.3f, 0.5f) : R(0.22f, 0.36f), forest ? 0.42f : 0.3f, false, rng);
                }
            }
            flames = AddPart(fire.ToMesh("FireFlames", s), fireMaterial, "Flames");
            smoke  = AddPart(puffs.ToMesh("FireSmoke", s), smokeMaterial, "Smoke");
            fxBlock = new MaterialPropertyBlock();
        }

        // A random spot on a tile, out to its rim (so the flames of burning neighbours meet)
        private Vector3 InHex()
        {
            for (int tries = 0; ; tries++)
            {
                var p = new Vector3(R(-1f, 1f), 0f, R(-1f, 1f)) * s;
                if (tries > 20 || Inside(p, s * 0.98f)) return p;
            }
        }

        // Within a pointy-top hexagon of this radius round the centre
        private static bool Inside(Vector3 p, float radius)
        {
            for (int e = 0; e < 3; e++)
                if (Mathf.Abs(Vector3.Dot(p, PhenomenaUtil.EdgeDirection(e))) > radius * 0.8660254f) return false;
            return true;
        }

        protected override void End()
        {
            foreach (var part in new[] { flames, smoke })
                if (part.transform != null && part.transform.TryGetComponent<MeshFilter>(out var f)) Destroy(f.sharedMesh);
        }

        private sealed class Quads
        {
            private readonly List<Vector3> pos = new();
            private readonly List<Vector4> uv0 = new(), uv1 = new();
            private readonly List<int> tris = new();

            public void Add(Vector3 at, float kind, float ignite, float size, float life, bool upright, System.Random rng)
            {
                float seed = (float)rng.NextDouble();
                int b = pos.Count;
                float y0 = upright ? 0f : -1f;
                foreach (var c in new[] { new Vector2(-1f, y0), new Vector2(1f, y0), new Vector2(1f, 1f), new Vector2(-1f, 1f) })
                {
                    pos.Add(at);
                    uv0.Add(new Vector4(c.x, c.y, kind, seed));
                    uv1.Add(new Vector4(ignite, size, life, 0f));
                }
                tris.AddRange(new[] { b, b + 2, b + 1, b, b + 3, b + 2 });
            }

            public Mesh ToMesh(string name, float s)
            {
                var m = new Mesh { name = name, hideFlags = HideFlags.DontSave, indexFormat = IndexFormat.UInt32 };
                m.SetVertices(pos);
                m.SetUVs(0, uv0);
                m.SetUVs(1, uv1);
                m.SetTriangles(tris, 0);
                m.RecalculateBounds();
                var bounds = m.bounds;
                bounds.Expand(new Vector3(3f, 4f, 3f) * s); // the shader moves the quads up and downwind
                m.bounds = bounds;
                return m;
            }
        }

        // How strongly tile i burns at u (as the shader's flames on it do, more or less)
        private float Burning(int i, float u)
        {
            float k = (u - lit[i]) / 0.42f;
            return k < 0f || k > 1f ? 0f : Mathf.SmoothStep(0f, 1f, k / 0.12f) * (1f - Mathf.SmoothStep(0f, 1f, (k - 0.45f) / 0.55f));
        }

        protected override void Animate(float u, float t)
        {
            if (flames.renderer == null) return;
            var downwind = transform.TransformDirection(new Vector3(wind.x, 0f, wind.z).normalized);
            fxBlock.SetVector(FireId, new Vector4(u, t, s, duration));
            fxBlock.SetVector(WindId, downwind);
            foreach (var part in new[] { flames, smoke })
            {
                part.renderer.enabled = true; // (the base hides them again in the under view)
                part.renderer.SetPropertyBlock(fxBlock);
            }

            float total = 0f;
            var centre = Vector3.zero;
            for (int i = 0; i < area.Count; i++)
            {
                float b = Burning(i, u);
                total += b;
                centre += centres[i] * b;
                if (!scorched[i] && u >= lit[i] + ScorchAfter)
                {
                    scorched[i] = true;
                    Scorched.Add(area[i]);
                    if (BurntLand.Instance != null) BurntLand.Instance.Scorch(area[i]);
                }
            }
            if (total > 0.01f)
            {
                float flicker = 0.8f + 0.12f * Mathf.Sin(t * 11f) + 0.08f * Mathf.Sin(t * 27f + 1.3f);
                SetLight(glow, centre / total + Vector3.up * (cell.SurfaceHeight + 0.2f * s), 3f * Mathf.Min(1.2f, total) * flicker);
            }
            else SetLight(glow, Vector3.zero, 0f);
        }

        // Editor renders (SpeciesShotOnRequest "wildfire"): the fire as it is at u
        public void PoseAt(float u) => Animate(u, u * duration);
    }
}
