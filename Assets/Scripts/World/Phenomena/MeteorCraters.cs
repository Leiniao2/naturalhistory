using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    [System.Serializable]
    public class CraterSave { public int col, row, seed, turns; }

    // The craters a meteor (NaturalEvents: Phenomenon.Meteor, MeteorFx) leaves on land: one big
    // crater where the main mass struck and a few smaller ones where its fragments fell, each a bowl
    // with a raised rim (and a central peak in the big one) lying on the ground's own slopes, in a
    // blanket of dark ejecta thrown out in rays that fades into the ground round it. They stay for
    // the rest of the period (a save keeps them); the tile's plants, flattened and burnt by the
    // blast, are gone for BurntLand.RegrowTurns turns and then grow back in and around them. The
    // layout comes from a seed, so the effect aims its fragments where the craters will be.
    public class MeteorCraters : MonoBehaviour
    {
        public struct Crater { public Vector2 at; public float radius; }

        public static MeteorCraters Instance { get; private set; }

        private sealed class Site { public int seed, turns; public GameObject view; public List<GameObject> craters = new(); public List<Mesh> meshes = new(); }
        private readonly Dictionary<HexCell, Site> sites = new();
        private HexGrid grid;
        private bool turnsHooked;
        private static Material material, sootMaterial;

        private static readonly Color Floor  = new(0.2f, 0.18f, 0.16f);   // scorched, shattered rock
        private static readonly Color Wall   = new(0.38f, 0.34f, 0.29f);
        private static readonly Color Rim    = new(0.52f, 0.46f, 0.38f);   // fresh rock turned up on the rim
        private static readonly Color Apron  = new(0.4f, 0.35f, 0.28f);
        private static readonly Color Ejecta = new(0.13f, 0.12f, 0.11f);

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

        // Where the craters of a strike lie (tile space, cell size s): the big one first
        public static List<Crater> Layout(int seed, float s)
        {
            var rng = new System.Random(seed);
            float R(float a, float b) => a + (float)rng.NextDouble() * (b - a);
            var list = new List<Crater> { new() { at = new Vector2(R(-0.15f, 0.15f), R(-0.15f, 0.15f)) * s, radius = R(0.19f, 0.24f) * s } };
            int want = 2 + rng.Next(3);
            for (int tries = 0; tries < 40 && list.Count < want + 1; tries++)
            {
                float a = R(0f, Mathf.PI * 2f), d = R(0.42f, 0.66f) * s;
                var c = new Crater { at = list[0].at * 0.3f + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * d, radius = R(0.055f, 0.11f) * s };
                if (c.at.magnitude + c.radius * 1.3f > 0.8f * s) continue; // on this tile
                if (list.Any(o => Vector2.Distance(o.at, c.at) < (o.radius + c.radius) * 1.45f)) continue;
                list.Add(c);
            }
            return list;
        }

        // A meteor has struck land: its craters, hidden until Reveal shows each as its piece lands
        public void Add(HexCell cell, int seed)
        {
            if (cell == null || cell.IsWater) return;
            Clear(cell); // a second strike on the same tile: the new craters replace the old
            var site = new Site { seed = seed, turns = BurntLand.RegrowTurns };
            sites[cell] = site;
            Show(cell, site, false);
        }

        public void Reveal(HexCell cell, int index)
        {
            if (cell == null || !sites.TryGetValue(cell, out var site) || index < 0 || index >= site.craters.Count) return;
            if (site.craters[index] != null) site.craters[index].SetActive(true);
            if (index == 0) grid?.SetCratered(cell, true); // the blast flattens the tile's plants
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
            if (site.view != null) Object.Destroy(site.view);
        }

        private void Show(HexCell cell, Site site, bool revealed)
        {
            if (grid == null) grid = HexGrid.Instance;
            if (grid == null) return;
            material     ??= Resources.Load<Material>("Materials/MapFeatures");
            sootMaterial ??= Resources.Load<Material>("Materials/FxSmoke");
            if (material == null) return;
            float s = grid.CellSize;
            site.view = new GameObject("MeteorCraters");
            site.view.transform.SetParent(cell.transform, false);
            var rng = new System.Random(site.seed ^ 0x5bd1e995);
            var layout = Layout(site.seed, s);
            for (int i = 0; i < layout.Count; i++)
            {
                var go = new GameObject($"Crater{i}");
                go.transform.SetParent(site.view.transform, false);
                var bowl = Keep(site, BuildBowl(cell, layout[i], i == 0, rng, s));
                go.AddComponent<MeshFilter>().sharedMesh = bowl;
                go.AddComponent<MeshRenderer>().sharedMaterial = material;
                if (sootMaterial != null)
                {
                    var soot = new GameObject("Ejecta");
                    soot.transform.SetParent(go.transform, false);
                    soot.AddComponent<MeshFilter>().sharedMesh = Keep(site, BuildEjecta(cell, layout[i], rng, s));
                    var mr = soot.AddComponent<MeshRenderer>();
                    mr.sharedMaterial = sootMaterial;
                    mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                }
                go.SetActive(revealed);
                site.craters.Add(go);
            }
            if (revealed && site.turns > 0) grid.SetCratered(cell, true);
        }

        private static Mesh Keep(Site site, Mesh m) { m.hideFlags = HideFlags.DontSave; site.meshes.Add(m); return m; }

        private float GroundAt(HexCell cell, Vector2 p) => grid.GroundHeight(cell, new Vector3(p.x, 0f, p.y));

        // Smooth wobble round the rim (-1..1), so no crater is a perfect circle
        private static System.Func<float, float> Wobble(System.Random rng)
        {
            float p1 = (float)rng.NextDouble() * 6.3f, p2 = (float)rng.NextDouble() * 6.3f, p3 = (float)rng.NextDouble() * 6.3f;
            return a => 0.5f * Mathf.Sin(a * 2f + p1) + 0.3f * Mathf.Sin(a * 3f + p2) + 0.2f * Mathf.Sin(a * 5f + p3);
        }

        // The bowl: floor, inner wall, raised rim and the apron sloping down to the ground, as rings
        // of a polar grid (shared vertices, so it is smoothly shaded)
        private Mesh BuildBowl(HexCell cell, Crater c, bool big, System.Random rng, float s)
        {
            float[] rings = { 0f, 0.12f, 0.25f, 0.4f, 0.55f, 0.66f, 0.76f, 0.85f, 0.92f, 0.98f, 1.04f, 1.12f, 1.22f, 1.34f, 1.48f };
            const int seg = 48;
            var wobble = Wobble(rng);
            var verts = new List<Vector3>();
            var cols = new List<Color>();
            for (int k = 0; k < rings.Length; k++)
            for (int j = 0; j < seg; j++)
            {
                float a = j / (float)seg * Mathf.PI * 2f;
                float rho = rings[k];
                float r = c.radius * rho * (1f + 0.07f * wobble(a));
                var p = c.at + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * r;
                float h = Height(rho, big) * c.radius;
                verts.Add(new Vector3(p.x, GroundAt(cell, p) + h + 0.004f * s, p.y));
                Color col = rho < 0.6f ? Floor : rho < 0.95f ? Color.Lerp(Floor, Wall, Mathf.InverseLerp(0.6f, 0.95f, rho))
                          : rho < 1.08f ? Rim : Color.Lerp(Rim, Apron, Mathf.InverseLerp(1.08f, 1.48f, rho));
                if (big && rho < 0.15f) col = Wall; // the central peak's broken rock
                cols.Add(col * (0.92f + 0.16f * (float)rng.NextDouble()));
            }
            var tris = new List<int>();
            for (int k = 0; k < rings.Length - 1; k++)
            for (int j = 0; j < seg; j++)
            {
                int a = k * seg + j, b = k * seg + (j + 1) % seg, d = (k + 1) * seg + j, e = (k + 1) * seg + (j + 1) % seg;
                tris.Add(a); tris.Add(b); tris.Add(e); // facing up
                tris.Add(a); tris.Add(e); tris.Add(d);
            }
            var mesh = new Mesh { name = "MeteorCrater" };
            mesh.SetVertices(verts);
            mesh.SetColors(cols);
            mesh.SetTriangles(tris, 0);
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            return mesh;
        }

        // Height of the bowl's surface above the ground at `rho` crater radii from its centre, in radii
        private static float Height(float rho, bool big)
        {
            float peak = big ? 0.09f * Mathf.Exp(-rho * rho / 0.012f) : 0f;
            if (rho < 0.62f) return peak;
            if (rho < 1f) return Mathf.SmoothStep(0f, 0.2f, (rho - 0.62f) / 0.38f);
            return Mathf.SmoothStep(0.2f, 0f, (rho - 1f) / 0.48f);
        }

        // The ejecta blanket: a see-through skin over the ground round the rim, darkest near it and
        // streaked into rays, fading to nothing so it has no edge
        private Mesh BuildEjecta(HexCell cell, Crater c, System.Random rng, float s)
        {
            float[] rings = { 1.25f, 1.45f, 1.7f, 2f, 2.35f, 2.75f };
            const int seg = 56;
            var wobble = Wobble(rng);
            int rays = 7 + rng.Next(5);
            float rayPhase = (float)rng.NextDouble() * 6.3f;
            var verts = new List<Vector3>();
            var cols = new List<Color>();
            for (int k = 0; k < rings.Length; k++)
            for (int j = 0; j < seg; j++)
            {
                float a = j / (float)seg * Mathf.PI * 2f;
                float rho = rings[k] * (1f + 0.1f * wobble(a));
                var p = c.at + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * c.radius * rho;
                verts.Add(new Vector3(p.x, GroundAt(cell, p) + 0.006f * s, p.y));
                float ray = 0.45f + 0.55f * Mathf.Pow(Mathf.Abs(Mathf.Sin(a * rays * 0.5f + rayPhase + 0.4f * wobble(a * 1.7f))), 3f);
                float fade = Mathf.InverseLerp(1.25f, 1.45f, rings[k]) * (1f - Mathf.InverseLerp(1.45f, 2.75f, rings[k]));
                var col = Ejecta;
                col.a = 0.7f * fade * Mathf.Lerp(1f, ray, Mathf.InverseLerp(1.45f, 2.2f, rings[k]));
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

        public List<CraterSave> Capture() =>
            sites.Select(kv => { var (col, row) = kv.Key.Coordinates.ToOffsetCoordinates(); return new CraterSave { col = col, row = row, seed = kv.Value.seed, turns = kv.Value.turns }; }).ToList();

        // After the map is made again (older saves have none)
        public void Restore(List<CraterSave> saved)
        {
            OnGenerated();
            if (grid == null) grid = HexGrid.Instance;
            foreach (var s in saved ?? new List<CraterSave>())
            {
                var cell = grid != null ? grid.GetCell(s.col, s.row) : null;
                if (cell == null || cell.IsWater) continue;
                var site = new Site { seed = s.seed, turns = Mathf.Max(0, s.turns) };
                sites[cell] = site;
                Show(cell, site, true);
            }
        }
    }
}
