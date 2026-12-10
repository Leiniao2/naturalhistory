using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    [System.Serializable]
    public class CraterSave { public int col, row, seed, turns; }

    // The craters a meteor (NaturalEvents: Phenomenon.Meteor, MeteorFx) leaves on land: from one to
    // five, of different sizes, where the main mass and its fragments struck. They may lie apart,
    // in a chain or overlapping in a cluster, a later one cutting into the rim of an earlier one.
    // The craters of a tile are one surface lying on the ground's own slopes: each a bowl with a
    // raised, jagged rim and an apron of thrown-out rock, a hummocky, cracked floor, terraces on
    // the inner wall and a cluster of central peaks in the big ones, boulders on and round the rim,
    // small secondary pits round the big ones, and a blanket of dark ejecta thrown out in rays that
    // fades into the ground. The surface is built again as each piece lands (Reveal), so a crater
    // appears the moment its piece strikes. They stay for the rest of the period (a save keeps
    // them); the tile's plants, flattened and burnt by the blast, are gone for
    // BurntLand.RegrowTurns turns and then grow back in and around them. The layout comes from a
    // seed, so the effect aims its fragments where the craters will be.
    public class MeteorCraters : MonoBehaviour
    {
        public struct Crater { public Vector2 at; public float radius; }

        public static MeteorCraters Instance { get; private set; }

        private sealed class Site
        {
            public int seed, turns;
            public readonly List<int> revealed = new(); // the craters shown, in the order their pieces landed
            public GameObject view;
            public readonly List<Mesh> meshes = new();
        }

        private readonly Dictionary<HexCell, Site> sites = new();
        private HexGrid grid;
        private bool turnsHooked;
        private static Material material, sootMaterial;

        private static readonly Color Floor   = new(0.2f, 0.18f, 0.16f);   // scorched, shattered rock
        private static readonly Color Melt    = new(0.12f, 0.11f, 0.1f);   // dark impact melt in the floor's cracks
        private static readonly Color Wall    = new(0.38f, 0.34f, 0.29f);
        private static readonly Color Terrace = new(0.46f, 0.41f, 0.34f);  // the lips of the slumped terraces
        private static readonly Color Rim     = new(0.52f, 0.46f, 0.38f);  // fresh rock turned up on the rim
        private static readonly Color Apron   = new(0.4f, 0.35f, 0.28f);
        private static readonly Color Ejecta  = new(0.13f, 0.12f, 0.11f);
        private static readonly Color Boulder = new(0.47f, 0.42f, 0.36f);

        private const float ApronEnd = 1.5f;   // crater radii: where the apron meets the ground
        private const float BigRadius = 0.13f; // of the tile's size: a crater this big has terraces, peaks and secondary pits

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<MeteorCraters>() != null) return;
            new GameObject("MeteorCraters").AddComponent<MeteorCraters>();
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStatics() { material = null; sootMaterial = null; }

        private void Awake() => Instance = this;

        private void Update()
        {
            if (grid == null && HexGrid.Instance != null) { grid = HexGrid.Instance; grid.Generated += OnGenerated; }
            if (!turnsHooked && TurnManager.Instance != null) { TurnManager.Instance.OnTurnEnd += OnTurnEnd; turnsHooked = true; }
        }

        private void OnDestroy()
        {
            if (grid != null) grid.Generated -= OnGenerated;
            if (turnsHooked && TurnManager.Instance != null) TurnManager.Instance.OnTurnEnd -= OnTurnEnd;
            OnGenerated();
            if (Instance == this) Instance = null;
        }

        // ---------- Layout ----------

        // Where the craters of a strike lie (tile space, cell size s): the main mass's first, then
        // its fragments'. One to five of them, lying apart, in a chain or in an overlapping cluster.
        public static List<Crater> Layout(int seed, float s)
        {
            var rng = new System.Random(seed);
            float R(float a, float b) => a + (float)rng.NextDouble() * (b - a);
            int count = 1 + rng.Next(5);
            int pattern = rng.Next(3); // 0 apart, 1 a chain, 2 a cluster
            var first = new Crater
            {
                at = new Vector2(R(-0.15f, 0.15f), R(-0.15f, 0.15f)) * s,
                radius = (count == 1 ? R(0.2f, 0.27f) : R(0.15f, 0.24f)) * s,
            };
            var list = new List<Crater> { first };
            float heading = R(0f, Mathf.PI * 2f);
            for (int tries = 0; tries < 80 && list.Count < count; tries++)
            {
                float r = Mathf.Min(R(0.06f, 0.17f) * s, first.radius * 0.9f);
                Vector2 at;
                switch (pattern)
                {
                    case 1: // the next link of the chain, touching or cutting into the last
                    {
                        var last = list[list.Count - 1];
                        float a = heading + R(-0.35f, 0.35f) + (tries % 2 == 1 ? Mathf.PI : 0f);
                        at = last.at + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * (last.radius + r) * R(0.55f, 1.05f);
                        break;
                    }
                    case 2: // round the main crater, overlapping it or one another
                    {
                        var by = list[rng.Next(list.Count)];
                        float a = R(0f, Mathf.PI * 2f);
                        at = by.at + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * (by.radius + r) * R(0.5f, 1.15f);
                        break;
                    }
                    default: // scattered over the tile
                    {
                        float a = R(0f, Mathf.PI * 2f);
                        at = first.at * 0.3f + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * R(0.4f, 0.66f) * s;
                        break;
                    }
                }
                var c = new Crater { at = at, radius = r };
                if (c.at.magnitude + c.radius * 1.3f > 0.8f * s) continue; // on this tile
                // never one inside another; apart they keep clear of each other's rims
                float clear = pattern == 0 ? 1.4f : 0f;
                if (list.Any(o =>
                {
                    float d = Vector2.Distance(o.at, c.at);
                    return d < Mathf.Max(o.radius, c.radius) * 0.8f || d < (o.radius + c.radius) * clear;
                })) continue;
                list.Add(c);
            }
            return list;
        }

        // ---------- The craters on the map ----------

        // A meteor has struck land: its craters, hidden until Reveal shows each as its piece lands
        public void Add(HexCell cell, int seed)
        {
            if (cell == null || cell.IsWater) return;
            Clear(cell); // a second strike on the same tile: the new craters replace the old
            sites[cell] = new Site { seed = seed, turns = BurntLand.RegrowTurns };
        }

        public void Reveal(HexCell cell, int index)
        {
            if (cell == null || !sites.TryGetValue(cell, out var site) || index < 0 || site.revealed.Contains(index)) return;
            if (grid == null) grid = HexGrid.Instance;
            if (grid == null || index >= Layout(site.seed, grid.CellSize).Count) return;
            site.revealed.Add(index);
            Build(cell, site);
            if (site.revealed.Count == 1 && site.turns > 0) grid.SetCratered(cell, true); // the blast flattens the tile's plants
        }

        public bool HasCraters(HexCell cell) => cell != null && sites.ContainsKey(cell);

        // The plants grow back (the craters stay)
        private void OnTurnEnd(int turn)
        {
            foreach (var (cell, site) in sites.ToList())
                if (site.turns > 0 && --site.turns == 0) grid?.SetCratered(cell, false);
        }

        private void OnGenerated()
        {
            foreach (var site in sites.Values) Free(site);
            sites.Clear();
        }

        private void Clear(HexCell cell)
        {
            if (!sites.TryGetValue(cell, out var site)) return;
            Free(site);
            sites.Remove(cell);
            grid?.SetCratered(cell, false);
        }

        private static void Free(Site site)
        {
            foreach (var m in site.meshes) if (m != null) Object.Destroy(m);
            site.meshes.Clear();
            if (site.view != null) Object.Destroy(site.view);
            site.view = null;
        }

        // ---------- Building ----------

        // One crater as the surface is stamped: a crater of the layout or a small secondary pit
        private sealed class Stamp
        {
            public Vector2 at;
            public float radius;
            public bool big, pit;
            public float[] phase;          // of the rim's wobble and jags
            public Vector2[] peaks;        // the central peaks (big ones), in radii from the centre
            public int terraces;
            public int index = -1;         // the layout's crater it is (-1: a secondary pit)
        }

        // The craters shown on the tile, and their secondary pits, oldest first
        private static List<Stamp> Stamps(Site site, float s)
        {
            var layout = Layout(site.seed, s);
            var list = new List<Stamp>();
            foreach (int i in site.revealed)
            {
                var c = layout[i];
                var rng = new System.Random(site.seed * 31 + i * 7919 + 17);
                float R(float a, float b) => a + (float)rng.NextDouble() * (b - a);
                bool big = c.radius >= BigRadius * s;
                var st = new Stamp { at = c.at, radius = c.radius, big = big, index = i, phase = Phases(rng), terraces = big ? 2 + rng.Next(2) : 0 };
                if (big)
                {
                    int n = 1 + rng.Next(3);
                    st.peaks = new Vector2[n];
                    for (int k = 0; k < n; k++)
                    {
                        float a = R(0f, Mathf.PI * 2f), d = k == 0 ? R(0f, 0.04f) : R(0.06f, 0.13f);
                        st.peaks[k] = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * d;
                    }
                }
                list.Add(st);
                if (!big) continue;
                // secondary pits, where blocks thrown out of the big crater fell again
                int pits = 2 + rng.Next(4);
                for (int k = 0, tries = 0; k < pits && tries < 30; tries++)
                {
                    float a = R(0f, Mathf.PI * 2f);
                    var at = c.at + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * c.radius * R(1.6f, 2.6f);
                    float r = R(0.012f, 0.028f) * s;
                    if (at.magnitude + r * ApronEnd > 0.85f * s) continue;
                    list.Add(new Stamp { at = at, radius = r, pit = true, phase = Phases(rng) });
                    k++;
                }
            }
            return list;
        }

        private static float[] Phases(System.Random rng)
        {
            var p = new float[6];
            for (int i = 0; i < p.Length; i++) p[i] = (float)rng.NextDouble() * 6.283f;
            return p;
        }

        // How far `p` lies from the crater's centre, in its radii (its outline wobbling, so no
        // crater is a perfect circle), and the angle round it
        private static float Rho(Stamp st, Vector2 p, out float angle)
        {
            var d = p - st.at;
            angle = Mathf.Atan2(d.y, d.x);
            var ph = st.phase;
            float wobble = 0.5f * Mathf.Sin(angle * 2f + ph[0]) + 0.3f * Mathf.Sin(angle * 3f + ph[1]) + 0.2f * Mathf.Sin(angle * 5f + ph[2]);
            return d.magnitude / (st.radius * (1f + 0.07f * wobble));
        }

        // The crater's surface above the ground at `rho` radii, in radii: the floor (with its central
        // peaks), the inner wall (in terraces in a big one), the jagged rim and the apron
        private static float Profile(Stamp st, float rho, float angle, Vector2 local)
        {
            var ph = st.phase;
            float jag = 0.45f * Mathf.Sin(angle * 7f + ph[3]) + 0.35f * Mathf.Sin(angle * 11f + ph[4]) + 0.2f * Mathf.Sin(angle * 17f + ph[5]);
            float rim = (st.pit ? 0.14f : 0.22f) * (1f + 0.22f * jag);
            const float wallFoot = 0.62f;
            if (rho < wallFoot)
            {
                float h = 0f;
                if (st.peaks != null)
                    foreach (var pk in st.peaks)
                    {
                        float d2 = (local - pk).sqrMagnitude;
                        h = Mathf.Max(h, (pk == st.peaks[0] ? 0.12f : 0.07f) * Mathf.Exp(-d2 / 0.006f));
                    }
                return h;
            }
            if (rho < 1f)
            {
                float t = (rho - wallFoot) / (1f - wallFoot);
                if (st.terraces > 0)
                {
                    // slumped terraces: flat benches and steep steps
                    float x = t * st.terraces, f = x - Mathf.Floor(x);
                    t = (Mathf.Floor(x) + Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((f - 0.45f) / 0.4f))) / st.terraces;
                    t = Mathf.Lerp(t, (rho - wallFoot) / (1f - wallFoot), 0.25f);
                }
                return Mathf.SmoothStep(0f, rim, t);
            }
            return Mathf.SmoothStep(rim, 0f, (rho - 1f) / (ApronEnd - 1f));
        }

        // How much of what was there before a crater digs away at `rho`: all of it inside the rim,
        // none outside (there its rim and apron lie on top)
        private static float Dig(float rho) => 1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.8f, 1f, rho));

        private static Color ColourOf(Stamp st, float rho, float angle, float noise)
        {
            Color col;
            if (rho < 0.62f)
            {
                col = Color.Lerp(Floor, Melt, Mathf.Clamp01((noise - 0.6f) * 4f)); // cracks of dark melt
                if (st.peaks != null && rho < 0.2f) col = Color.Lerp(Wall, Rim, 0.3f); // the peaks' broken rock
            }
            else if (rho < 0.95f)
            {
                col = Color.Lerp(Floor, Wall, Mathf.InverseLerp(0.62f, 0.95f, rho));
                if (st.terraces > 0)
                {
                    float x = (rho - 0.62f) / 0.38f * st.terraces;
                    if (x - Mathf.Floor(x) > 0.8f) col = Terrace; // the lip of a bench
                }
            }
            else if (rho < 1.08f) col = Rim;
            else col = Color.Lerp(Rim, Apron, Mathf.InverseLerp(1.08f, ApronEnd, rho));
            return col;
        }

        // Cheap smooth noise (0..1) for the floor's hummocks and cracks
        private static float Noise(Vector2 p, int seed)
        {
            float x = p.x, y = p.y;
            int xi = Mathf.FloorToInt(x), yi = Mathf.FloorToInt(y);
            float fx = x - xi, fy = y - yi;
            float H(int i, int j)
            {
                uint h = (uint)(i * 374761393 + j * 668265263 + seed * 982451653);
                h = (h ^ (h >> 13)) * 1274126177u;
                return ((h ^ (h >> 16)) & 0xffff) / 65535f;
            }
            float u = fx * fx * (3f - 2f * fx), v = fy * fy * (3f - 2f * fy);
            return Mathf.Lerp(Mathf.Lerp(H(xi, yi), H(xi + 1, yi), u), Mathf.Lerp(H(xi, yi + 1), H(xi + 1, yi + 1), u), v);
        }

        // The surface at `p` above the ground, and its colour: the stamps pressed one after another,
        // each digging away what lay inside its rim and draping its rim and apron over the rest.
        // `inside`: whether any crater reaches here.
        private static float Surface(List<Stamp> stamps, Vector2 p, float s, int seed, out Color colour, out bool inside)
        {
            float h = 0f;
            colour = Apron;
            inside = false;
            float n1 = Noise(p / s * 22f, seed), n2 = Noise(p / s * 60f, seed + 1);
            foreach (var st in stamps)
            {
                float rho = Rho(st, p, out float angle);
                if (rho >= ApronEnd) continue;
                inside = true;
                var local = (p - st.at) / st.radius;
                float own = Profile(st, rho, angle, local) * st.radius;
                if (rho < 0.62f) own += (0.012f * n1 + 0.006f * n2) * st.radius * (st.pit ? 0.3f : 1f); // hummocks of fallen rock
                float dig = Dig(rho);
                h = own + h * (1f - dig);
                var c = ColourOf(st, rho, angle, n2);
                colour = Color.Lerp(colour, c, rho < 1f ? 1f : 1f - (rho - 1f) / (ApronEnd - 1f));
            }
            colour *= 0.9f + 0.2f * n1;
            colour.a = 1f;
            return h;
        }

        private void Build(HexCell cell, Site site)
        {
            Free(site);
            if (grid == null) grid = HexGrid.Instance;
            if (grid == null || site.revealed.Count == 0) return;
            material     ??= Resources.Load<Material>("Materials/MapFeatures");
            sootMaterial ??= Resources.Load<Material>("Materials/FxSmoke");
            if (material == null) return;
            float s = grid.CellSize;
            var stamps = Stamps(site, s);
            site.view = new GameObject("MeteorCraters");
            site.view.transform.SetParent(cell.transform, false);

            var ground = new GameObject("Craters");
            ground.transform.SetParent(site.view.transform, false);
            ground.AddComponent<MeshFilter>().sharedMesh = Keep(site, BuildSurface(cell, site, stamps, s));
            ground.AddComponent<MeshRenderer>().sharedMaterial = material;

            if (sootMaterial != null)
                for (int i = 0; i < stamps.Count; i++)
                {
                    if (stamps[i].pit) continue;
                    var soot = new GameObject("Ejecta");
                    soot.transform.SetParent(site.view.transform, false);
                    soot.AddComponent<MeshFilter>().sharedMesh = Keep(site, BuildEjecta(cell, stamps, i, site.seed, s));
                    var mr = soot.AddComponent<MeshRenderer>();
                    mr.sharedMaterial = sootMaterial;
                    mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                }
        }

        private static Mesh Keep(Site site, Mesh m) { m.hideFlags = HideFlags.DontSave; site.meshes.Add(m); return m; }

        private float GroundAt(HexCell cell, Vector2 p) => grid.GroundHeight(cell, new Vector3(p.x, 0f, p.y));

        // The craters' surface: a grid over them (only where a crater reaches, so its edges lie on the
        // ground), smoothly shaded, then the boulders, each a few flat-shaded faces
        private Mesh BuildSurface(HexCell cell, Site site, List<Stamp> stamps, float s)
        {
            Vector2 min = new(float.MaxValue, float.MaxValue), max = new(float.MinValue, float.MinValue);
            foreach (var st in stamps)
            {
                var e = Vector2.one * st.radius * ApronEnd * 1.12f;
                min = Vector2.Min(min, st.at - e);
                max = Vector2.Max(max, st.at + e);
            }
            float step = s / 52f;
            int nx = Mathf.CeilToInt((max.x - min.x) / step) + 1, nz = Mathf.CeilToInt((max.y - min.y) / step) + 1;
            var verts = new List<Vector3>(nx * nz);
            var cols = new List<Color>(nx * nz);
            var inside = new bool[nx * nz];
            float lift = 0.004f * s;
            for (int z = 0; z < nz; z++)
            for (int x = 0; x < nx; x++)
            {
                var p = new Vector2(min.x + x * step, min.y + z * step);
                float h = Surface(stamps, p, s, site.seed, out var col, out bool on);
                inside[z * nx + x] = on;
                verts.Add(new Vector3(p.x, GroundAt(cell, p) + h + lift, p.y));
                cols.Add(col);
            }
            var tris = new List<int>();
            for (int z = 0; z < nz - 1; z++)
            for (int x = 0; x < nx - 1; x++)
            {
                int a = z * nx + x, b = a + 1, d = a + nx, e = d + 1;
                if (!inside[a] || !inside[b] || !inside[d] || !inside[e]) continue;
                tris.Add(a); tris.Add(d); tris.Add(e); // facing up
                tris.Add(a); tris.Add(e); tris.Add(b);
            }
            var mesh = new Mesh { name = "MeteorCraters", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 };
            mesh.SetVertices(verts);
            mesh.SetColors(cols);
            mesh.SetTriangles(tris, 0);
            mesh.RecalculateNormals();

            // boulders thrown onto the rims and aprons (none in a floor a later crater dug)
            var bv = new List<Vector3>();
            var bc = new List<Color>();
            var bt = new List<int>();
            var rng = new System.Random(site.seed ^ 0x2c1b3c6d ^ site.revealed.Count);
            foreach (var st in stamps)
            {
                if (st.pit) continue;
                int n = 4 + Mathf.RoundToInt(st.radius / s * 90f);
                for (int k = 0; k < n; k++)
                {
                    float a = (float)rng.NextDouble() * 6.283f;
                    float rho = 0.92f + Mathf.Pow((float)rng.NextDouble(), 1.8f) * 0.95f;
                    var p = st.at + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * st.radius * rho;
                    float h = Surface(stamps, p, s, site.seed, out _, out _);
                    if (stamps.Any(o => o != st && stamps.IndexOf(o) > stamps.IndexOf(st) && Rho(o, p, out _) < 0.9f)) continue;
                    float size = ((float)rng.NextDouble() * 0.012f + 0.005f) * s * (st.big ? 1.3f : 1f);
                    AddBoulder(bv, bc, bt, new Vector3(p.x, GroundAt(cell, p) + h + lift, p.y), size, rng);
                }
            }
            if (bv.Count > 0)
            {
                // the boulders as a second piece of the same mesh, flat-shaded
                var all = new List<Vector3>(verts); all.AddRange(bv);
                var allCols = new List<Color>(cols); allCols.AddRange(bc);
                var normals = new List<Vector3>(mesh.normals);
                for (int i = 0; i < bt.Count; i += 3)
                {
                    var n = Vector3.Cross(bv[bt[i + 1]] - bv[bt[i]], bv[bt[i + 2]] - bv[bt[i]]).normalized;
                    normals.Add(n); normals.Add(n); normals.Add(n);
                }
                int off = verts.Count;
                for (int i = 0; i < bt.Count; i++) tris.Add(off + bt[i]);
                mesh.SetVertices(all);
                mesh.SetColors(allCols);
                mesh.SetNormals(normals);
                mesh.SetTriangles(tris, 0);
            }
            mesh.RecalculateBounds();
            return mesh;
        }

        // A rough block of rock: a squashed, jittered octahedron, its faces apart for flat shading
        private static void AddBoulder(List<Vector3> v, List<Color> c, List<int> t, Vector3 at, float size, System.Random rng)
        {
            float J() => 0.7f + 0.6f * (float)rng.NextDouble();
            var pts = new[]
            {
                new Vector3(J(), 0f, 0f), new Vector3(-J(), 0f, 0f), new Vector3(0f, 0.75f * J(), 0f),
                new Vector3(0f, -0.3f, 0f), new Vector3(0f, 0f, J()), new Vector3(0f, 0f, -J()),
            };
            float turn = (float)rng.NextDouble() * 360f;
            var q = Quaternion.Euler(0f, turn, 0f);
            for (int i = 0; i < pts.Length; i++) pts[i] = at + q * (pts[i] * size);
            int[] faces = { 2, 4, 0, 2, 1, 4, 2, 5, 1, 2, 0, 5, 3, 0, 4, 3, 4, 1, 3, 1, 5, 3, 5, 0 };
            var col = Boulder * (0.8f + 0.35f * (float)rng.NextDouble());
            col.a = 1f;
            for (int i = 0; i < faces.Length; i++)
            {
                t.Add(v.Count);
                v.Add(pts[faces[i]]);
                c.Add(i < 12 ? col : col * 0.7f);
            }
        }

        // The ejecta blanket of crater `index` of `stamps`: a see-through skin over the craters' surface
        // round its rim, darkest near it and streaked into rays, fading to nothing so it has no edge;
        // gone where a later crater dug it away
        private Mesh BuildEjecta(HexCell cell, List<Stamp> stamps, int index, int seed, float s)
        {
            var st = stamps[index];
            float[] rings = { 1.25f, 1.45f, 1.7f, 2f, 2.35f, 2.75f, 3.1f };
            const int seg = 64;
            var rng = new System.Random(seed * 13 + index);
            int rays = 7 + rng.Next(6);
            float rayPhase = (float)rng.NextDouble() * 6.3f, rayPhase2 = (float)rng.NextDouble() * 6.3f;
            var verts = new List<Vector3>();
            var cols = new List<Color>();
            for (int k = 0; k < rings.Length; k++)
            for (int j = 0; j < seg; j++)
            {
                float a = j / (float)seg * Mathf.PI * 2f;
                float rho = rings[k] * (1f + 0.1f * Mathf.Sin(a * 3f + st.phase[1]));
                var p = st.at + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * st.radius * rho;
                float h = Surface(stamps, p, s, seed, out _, out _);
                verts.Add(new Vector3(p.x, GroundAt(cell, p) + h + 0.007f * s, p.y));
                float ray = 0.35f + 0.65f * Mathf.Pow(Mathf.Abs(Mathf.Sin(a * rays * 0.5f + rayPhase)), 3f)
                          * (0.6f + 0.4f * Mathf.Abs(Mathf.Sin(a * (rays + 3) * 0.5f + rayPhase2)));
                float fade = Mathf.InverseLerp(1.25f, 1.45f, rings[k]) * (1f - Mathf.InverseLerp(1.45f, 3.1f, rings[k]));
                float dug = 1f;
                for (int o = index + 1; o < stamps.Count; o++) dug *= 1f - Dig(Rho(stamps[o], p, out _));
                var col = Ejecta;
                col.a = 0.72f * fade * dug * Mathf.Lerp(1f, ray, Mathf.InverseLerp(1.45f, 2.2f, rings[k]));
                cols.Add(col);
            }
            var tris = new List<int>();
            for (int k = 0; k < rings.Length - 1; k++)
            for (int j = 0; j < seg; j++)
            {
                int a = k * seg + j, b = k * seg + (j + 1) % seg, d = (k + 1) * seg + j, e = (k + 1) * seg + (j + 1) % seg;
                tris.Add(a); tris.Add(b); tris.Add(e); // facing up
                tris.Add(a); tris.Add(e); tris.Add(d);
            }
            var mesh = new Mesh { name = "MeteorEjecta" };
            mesh.SetVertices(verts);
            mesh.SetColors(cols);
            mesh.SetTriangles(tris, 0);
            var normals = new Vector3[verts.Count];
            for (int i = 0; i < normals.Length; i++) normals[i] = Vector3.up;
            mesh.normals = normals;
            mesh.RecalculateBounds();
            return mesh;
        }

        // ---------- Saving ----------

        public List<CraterSave> Capture() =>
            sites.Select(kv => { var (col, row) = kv.Key.Coordinates.ToOffsetCoordinates(); return new CraterSave { col = col, row = row, seed = kv.Value.seed, turns = kv.Value.turns }; }).ToList();

        // After the map is made again (older saves have none); every crater of a strike shows
        public void Restore(List<CraterSave> saved)
        {
            OnGenerated();
            if (grid == null) grid = HexGrid.Instance;
            if (grid == null) return;
            foreach (var s in saved ?? new List<CraterSave>())
            {
                var cell = grid.GetCell(s.col, s.row);
                if (cell == null || cell.IsWater) continue;
                var site = new Site { seed = s.seed, turns = Mathf.Max(0, s.turns) };
                site.revealed.AddRange(Enumerable.Range(0, Layout(s.seed, grid.CellSize).Count));
                sites[cell] = site;
                Build(cell, site);
                if (site.turns > 0) grid.SetCratered(cell, true);
            }
        }
    }
}
