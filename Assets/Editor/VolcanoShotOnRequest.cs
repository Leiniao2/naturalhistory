using System.Collections.Generic;
using System.IO;
using System.Linq;
using NaturalHistory.World;
using UnityEditor;
using UnityEngine;

namespace NaturalHistory.EditorTools
{
    // Debugging aid for the volcano tiles (VolcanoMeshes): a file Temp/nh_volcano.request makes the
    // editor (playing or not) build a volcano tile among mountain tiles, as on the map (three of its
    // neighbours a range joined to it, the rest flat ground), and render it from the map camera's angle
    // and from low down, side by side, to Temp/nh_volcano/<form>_<seed>.png. The request lists forms
    // (VolcanoForm names, default all) and optionally "seeds=N" (default 1) and "snow=S" (the range's
    // snow line, default 0.35).
    [InitializeOnLoad]
    public static class VolcanoShotOnRequest
    {
        private const string Request = "Temp/nh_volcano.request", Out = "Temp/nh_volcano";
        private const int Size = 900;
        private static readonly Vector3 Origin = new(0f, -3000f, 0f);
        private const int Layer = 31;
        private const float Apothem = 0.8660254f;
        private static Camera camera;

        static VolcanoShotOnRequest() => EditorApplication.update += Tick;

        private static Vector2 Dir(int e) { float a = (60f * e + 30f) * Mathf.Deg2Rad; return new Vector2(Mathf.Sin(a), Mathf.Cos(a)); }

        private static float Relief(Vector2 p)
        {
            float v = 0f, amp = 0.5f, freq = 1.3f, max = 0f;
            for (int o = 0; o < 5; o++)
            {
                float r = 1f - Mathf.Abs(Mathf.PerlinNoise(p.x * freq + 31.7f, p.y * freq + 11.3f) * 2f - 1f);
                v += r * r * amp; max += amp; amp *= 0.5f; freq *= 2.1f;
            }
            return Mathf.Clamp01((v / max - 0.3f) / 0.65f) * 0.9f;
        }
        private static float Detail(Vector2 p) => Mathf.Clamp01(0.5f + 0.6f * (Mathf.PerlinNoise(p.x * 3f + 5f, p.y * 3f + 7f) - 0.5f) * 2f * 0.5f);

        // Steep, cliff-like ground for the "coast"/"steep foot" island scenes below (request arg
        // "island"): HexGrid.LocalGround keeps a land tile flat over its inner TileSolid (0.6) share
        // of the radius, then ramps - in a straight line, not eased - down to the edge height over the
        // outer 40%. A coastline or a much lower neighbour can put a deep drop at that edge, so this
        // outer band can get steep enough to trigger CreateMassif's Crust (ny < ~0.45) well short of
        // the tile's true boundary, which the default `GroundAt = _ => 0f` used elsewhere in this file
        // can never do (flat ground never triggers Crust at all).
        // All round (SteepCoast, isotropic in p.magnitude) for an island/volcano whose coast drops away
        // on every unjoined side; one-sided (SteepFoot, along Dir(3) only) for an ordinary mountain
        // whose single far edge (away from a joined range at edge 0) falls to a much lower neighbour.
        private const float CoastSolid = 0.6f, CoastDrop = 1.3f; // CoastSolid mirrors HexGrid.TileSolid
        private static float SteepCoast(Vector2 p) => -CoastDrop * Mathf.Clamp01(Mathf.InverseLerp(Apothem * CoastSolid, Apothem, p.magnitude));
        private static float SteepFoot(Vector2 p) => -CoastDrop * Mathf.Clamp01(Mathf.InverseLerp(Apothem * CoastSolid, Apothem, Vector2.Dot(p, Dir(3))));

        // One tile's meshes (a flat hex tile; and, if it's a mountain, the ground tile under it plus
        // its massif and - if it's the volcano - the cone too). Shared by the default range layout and
        // the island/seam layouts below so they build sites identically. kind selects the CreateMassif
        // branch to check for regressions: "" a normal massif, "hill" a low grassy swell, "table" a mesa.
        private static Mesh[] TileMeshes(Vector2 at, bool mountain, bool volcano, System.Random rng, float snow,
                                          System.Func<Vector2, bool> mountainAt, VolcanoForm form, float height = 1f, string kind = "",
                                          System.Func<Vector2, float> ground = null)
        {
            if (!mountain) return new[] { HexTile(new Color(0.42f, 0.52f, 0.26f)) };
            var site = new MapFeatureMeshes.MassifSite
            {
                Apothem = Apothem, BaseY = 0f, Joined = new bool[6], Rock = Color.white, EdgeRock = new Color[6],
                Snow = snow, EdgeSnow = new float[6], EdgeFoot = new Color[6], EdgeReach = new float[6],
                Period = Core.GeologicalAge.Neogene,
                GroundAt = ground ?? (_ => 0f), Saddle = volcano, Height = height,
                Hill = kind == "hill", Table = kind == "table", TableTop = kind == "table" ? 0.5f : 0f,
            };
            var origin = at;
            site.Relief = p => Relief(origin + p);
            site.Detail = p => Detail(origin + p);
            for (int e = 0; e < 6; e++)
            {
                site.Joined[e] = mountainAt(at + Dir(e) * 2f * Apothem);
                site.EdgeRock[e] = Color.white; site.EdgeSnow[e] = snow;
                site.EdgeFoot[e] = new Color(0.38f, 0.40f, 0.27f); site.EdgeReach[e] = 0.13f;
            }
            var list = new List<Mesh> { HexTile(new Color(0.42f, 0.52f, 0.26f)), MapFeatureMeshes.CreateMassif(rng, 1f, site) };
            if (volcano) list.Add(MapFeatureMeshes.CreateVolcano(rng, 1f, 1.3f + 0.35f * (float)rng.NextDouble(), _ => 0f, form));
            return list.ToArray();
        }

        // Island/seam check layouts (request arg "island"): the default layout below always joins 3 of
        // a tile's 6 edges, which never shows the almost-fully-open case a lone peak on a small island
        // actually has. _isolated has none of its 6 edges joined at all (the worst case: nearly the
        // whole visible slope is some edge's own unjoined wedge). _peninsula gives the peak exactly one
        // joined edge (a mountain at the tip of a short spur) and, since its one neighbour is a plain
        // mountain with the same one edge joined back, also shows a second, independent one-joined-edge
        // massif plus their shared seam. Each scene is its own small cluster of tiles near its own
        // origin (so cameras can still just use Render's existing distance-from-origin framing).
        private static List<(string suffix, List<(Vector2 at, bool mountain, bool volcano, System.Func<Vector2, float> ground)> tiles, float height, string kind)> IslandScenes() => new()
        {
            ("_isolated", new List<(Vector2, bool, bool, System.Func<Vector2, float>)> { (Vector2.zero, true, true, null) }, 1f, ""),
            // the complaint named plain mountains too, not only volcanoes - the same isolated-peak
            // layout but with no cone, so CreateMassif's own slope is all that's on screen
            ("_isolated_plain", new List<(Vector2, bool, bool, System.Func<Vector2, float>)> { (Vector2.zero, true, false, null) }, 1f, ""),
            ("_peninsula", new List<(Vector2, bool, bool, System.Func<Vector2, float>)>
            {
                (Vector2.zero, true, true, null),
                (Dir(0) * 2f * Apothem, true, false, null),
            }, 1f, ""),
            // taller than the others (Height 1.6) so each tile's own massif body comfortably reaches
            // the shared edge instead of petering out short of it from the relief/detail noise alone -
            // the point is to see the two surfaces actually overlap at the join and check there's no
            // step, not to read the footprint shape (that's what _peninsula is for)
            ("_seam", new List<(Vector2, bool, bool, System.Func<Vector2, float>)>
            {
                (Vector2.zero, true, false, null),
                (Dir(0) * 2f * Apothem, true, false, null),
            }, 1.6f, ""),
            // the isolated-island layout again, but through CreateMassif's Hill and Table branches:
            // Mask/CurvedEdgeDistance feed both of those too, so an isolated hill or mesa is just as
            // exposed to the corner-rounding fix as an ordinary isolated peak
            ("_isolated_hill", new List<(Vector2, bool, bool, System.Func<Vector2, float>)> { (Vector2.zero, true, false, null) }, 0.5f, "hill"),
            ("_isolated_table", new List<(Vector2, bool, bool, System.Func<Vector2, float>)> { (Vector2.zero, true, false, null) }, 1f, "table"),
            // Same isolated-peak layout, but with SteepCoast ground: every unjoined edge now falls away
            // steeply, like a small volcanic island's coastline, which is what actually triggers
            // CreateMassif's Crust (the other scenes above all use flat ground and never engage it).
            // This is the layout closest to the reported bug (a volcano's rocky base reading as a
            // sharp-walled cylinder cut off by the sea).
            ("_coast", new List<(Vector2, bool, bool, System.Func<Vector2, float>)> { (Vector2.zero, true, true, SteepCoast) }, 1f, ""),
            ("_coast_plain", new List<(Vector2, bool, bool, System.Func<Vector2, float>)> { (Vector2.zero, true, false, SteepCoast) }, 1f, ""),
            // The ordinary (non-island) case commit 27b62773 targeted: one joined edge (a range
            // continuing, as _peninsula's edge 0) with the opposite edge (3) falling steeply to a much
            // lower neighbour, rather than the sea closing in on every side. The joined neighbour tile
            // keeps flat ground: it isn't the one whose steep foot is under test.
            ("_steep_foot", new List<(Vector2, bool, bool, System.Func<Vector2, float>)>
            {
                (Vector2.zero, true, false, SteepFoot),
                (Dir(0) * 2f * Apothem, true, false, null),
            }, 1f, ""),
        };

        // Numeric check (request arg "seamcheck"): two joined, independently-seeded massifs (as
        // ad4368f5 verified for Mask/CurvedEdgeDistance - max height difference across 49 mirrored
        // points on their shared edge = 0) must still land on the same height along that edge now
        // that Crust also runs. A flat seam ground (the "_seam" visual scene) can never exercise
        // Crust at all (it needs steep ground to engage), so this uses a world-space ground field - a
        // constant slope, so both tiles' independently-evaluated GroundAt closures see the exact same
        // gradient at every shared point regardless of which tile's `site` is asking - the strictest
        // test of whether Crust (which samples that gradient locally, per tile) still agrees between
        // two joined tiles to float precision.
        private static void SeamCheck(List<string> log)
        {
            float WorldGround(Vector2 world) => -4f * Vector2.Dot(world, Dir(0)); // constant, steep slope along the seam's own axis
            var atA = Vector2.zero; var atB = Dir(0) * 2f * Apothem;

            // All six edges joined (not just the one under test) on both tiles: Mask then reduces to a
            // constant 1 everywhere (its per-edge taper loop has nothing to multiply), so m can't itself
            // zero out the body - and cull - near the edge from ordinary foot-irregularity noise on the
            // OTHER, untested edges (which a minimal 2-tile layout, each with only one real joined edge,
            // otherwise does: m can run as low as ~0.25 even at the tested edge's own midpoint, before
            // noise, from the two adjacent unjoined edges alone). crust = w * m = w, isolating exactly
            // the question under test: does w - which samples GroundAt's local gradient through each
            // tile's own closure `p => WorldGround(at + p)` - still agree between the two tiles at
            // mirrored points on their shared edge, to float precision.
            Mesh Build(Vector2 at, int seed)
            {
                var rng = new System.Random(seed);
                var site = new MapFeatureMeshes.MassifSite
                {
                    Apothem = Apothem, BaseY = 0f, Joined = new[] { true, true, true, true, true, true },
                    Rock = Color.white, EdgeRock = new Color[6],
                    Snow = 0.35f, EdgeSnow = new float[6], EdgeFoot = new Color[6], EdgeReach = new float[6],
                    Period = Core.GeologicalAge.Neogene, Height = 1.6f, Saddle = false,
                    GroundAt = p => WorldGround(at + p),
                };
                site.Relief = p => Relief(at + p);
                site.Detail = p => Detail(at + p);
                for (int e = 0; e < 6; e++) { site.EdgeRock[e] = Color.white; site.EdgeSnow[e] = 0.35f; site.EdgeFoot[e] = new Color(0.38f, 0.40f, 0.27f); site.EdgeReach[e] = 0.13f; }
                return MapFeatureMeshes.CreateMassif(rng, 1f, site);
            }
            var meshA = Build(atA, 11);
            var meshB = Build(atB, 97); // a different seed: independently-seeded, as ad4368f5's check was

            // The shared edge, in A's local frame, is A's own edge 0 (corners[0] to corners[1] there);
            // same corner formula CreateMassif itself uses. Sample 49 points along it; for each, find
            // the matching vertex in both meshes (A's own local position, and B's - that same world
            // point shifted into B's local frame by the tile offset) within a small tolerance, and
            // compare heights. A point whose triangle was culled (sunk below ground) on either side is
            // skipped - it isn't actually drawn there, so a seam only matters where both sides show it.
            var corner0 = new Vector2(Mathf.Sin(0f), Mathf.Cos(0f)) * (Apothem / 0.8660254f);
            var corner1 = new Vector2(Mathf.Sin(60f * Mathf.Deg2Rad), Mathf.Cos(60f * Mathf.Deg2Rad)) * (Apothem / 0.8660254f);
            float? FindY(Mesh mesh, Vector2 local)
            {
                float best = float.MaxValue; float? y = null;
                foreach (var v in mesh.vertices)
                {
                    float d = (new Vector2(v.x, v.z) - local).sqrMagnitude;
                    if (d < best) { best = d; y = v.y; }
                }
                return best < 1e-6f ? y : null;
            }
            float maxDiff = 0f; int compared = 0, missing = 0;
            float ClosestDist(Mesh mesh, Vector2 local)
            {
                float best = float.MaxValue;
                foreach (var v in mesh.vertices) best = Mathf.Min(best, (new Vector2(v.x, v.z) - local).sqrMagnitude);
                return Mathf.Sqrt(best);
            }
            for (int i = 0; i <= 48; i++)
            {
                float t = i / 48f;
                var pA = Vector2.Lerp(corner0, corner1, t); // A's local coordinate on the shared edge
                var pB = pA + atA - atB;                    // the same world point, in B's local frame
                var yA = FindY(meshA, pA);
                var yB = FindY(meshB, pB);
                if (yA.HasValue && yB.HasValue) { maxDiff = Mathf.Max(maxDiff, Mathf.Abs(yA.Value - yB.Value)); compared++; }
                else
                {
                    missing++;
                    if (i == 0 || i == 24 || i == 48)
                        log.Add($"  miss i={i} t={t:0.00} pA=({pA.x:0.0000},{pA.y:0.0000}) closestA={ClosestDist(meshA, pA):0.000000} pB=({pB.x:0.0000},{pB.y:0.0000}) closestB={ClosestDist(meshB, pB):0.000000}");
                }
            }
            log.Add($"seamcheck: compared={compared} missing={missing} maxHeightDiff={maxDiff:R} vertsA={meshA.vertexCount} vertsB={meshB.vertexCount}");
            Object.DestroyImmediate(meshA); Object.DestroyImmediate(meshB);
        }

        private static void Tick()
        {
            if (!File.Exists(Request) || EditorApplication.isCompiling || EditorApplication.isUpdating) return;
            var args = File.ReadAllText(Request).Split((char[])null, System.StringSplitOptions.RemoveEmptyEntries).ToList();
            File.Delete(Request);
            Directory.CreateDirectory(Out);
            var log = new List<string>();
            try
            {
                if (args.Remove("seamcheck")) { SeamCheck(log); File.WriteAllLines($"{Out}/log.txt", log); return; }
                int seeds = 1; float snow = 0.35f;
                bool island = args.Remove("island");
                foreach (var s in args.Where(x => x.StartsWith("seeds=")).ToList()) { seeds = int.Parse(s.Substring(6)); args.Remove(s); }
                foreach (var s in args.Where(x => x.StartsWith("snow=")).ToList()) { snow = float.Parse(s.Substring(5), System.Globalization.CultureInfo.InvariantCulture); args.Remove(s); }
                var all = System.Enum.GetValues(typeof(VolcanoForm)).Cast<VolcanoForm>().ToList();
                var forms = args.Count == 0 || args.Contains("all") ? all : all.Where(f => args.Contains(f.ToString())).ToList();

                if (island)
                {
                    foreach (var form in forms)
                    for (int seed = 1; seed <= seeds; seed++)
                    foreach (var (suffix, sceneTiles, height, kind) in IslandScenes())
                    {
                        bool IslandMountainAt(Vector2 p) => sceneTiles.Any(t => t.mountain && (t.at - p).sqrMagnitude < 0.01f);
                        var rng = new System.Random(seed * 7919 + (int)form);
                        var meshes = new List<(Mesh mesh, Vector2 at)>();
                        foreach (var (at, mountain, volcano, ground) in sceneTiles)
                            foreach (var m in TileMeshes(at, mountain, volcano, rng, snow, IslandMountainAt, form, height, kind, ground))
                                meshes.Add((m, at));
                        var a = Render(meshes, new Vector3(0f, 0.89f, -0.45f));
                        var b = Render(meshes, new Vector3(0.3f, 0.3f, -1f));
                        // a near-top-down pass, mainly to catch a step along a shared edge between two
                        // joined tiles (_peninsula, _seam): a crack reads as a broken/jagged line from
                        // above even when it is too subtle to see from a low angle
                        var c = Render(meshes, new Vector3(0.12f, 4f, 0.6f));
                        var views = new List<Texture2D> { a, b, c };
                        if (suffix == "_seam")
                        {
                            // a tight, grazing view looking straight down the shared edge's own line (so
                            // a step reads as a broken silhouette, not something to spot in a wide shot)
                            var mid = (sceneTiles[0].at + sceneTiles[1].at) * 0.5f;
                            var along = (sceneTiles[1].at - sceneTiles[0].at).normalized;
                            var across = new Vector2(along.y, -along.x);
                            views.Add(Render(meshes, new Vector3(across.x * 0.5f, 0.12f, across.y * 0.5f), mid, 0.55f));
                        }
                        var sheet = new Texture2D(Size * views.Count, Size, TextureFormat.RGBA32, false);
                        for (int i = 0; i < views.Count; i++) sheet.SetPixels(Size * i, 0, Size, Size, views[i].GetPixels());
                        sheet.Apply();
                        File.WriteAllBytes($"{Out}/{form}_{seed}{suffix}.png", sheet.EncodeToPNG());
                        log.Add($"{form} {seed}{suffix}: ok");
                        Object.DestroyImmediate(sheet);
                        foreach (var v in views) Object.DestroyImmediate(v);
                        foreach (var (m, _) in meshes) Object.DestroyImmediate(m);
                    }
                    File.WriteAllLines($"{Out}/log.txt", log);
                    return;
                }

                // the tiles: the volcano in the middle, a range on its north-east side (edges 0..2)
                var tiles = new List<(Vector2 at, bool mountain)> { (Vector2.zero, true) };
                for (int e = 0; e < 6; e++) tiles.Add((Dir(e) * 2f * Apothem, e <= 2));
                tiles.Add((Dir(0) * 4f * Apothem, true));
                tiles.Add(((Dir(0) + Dir(1)) * 2f * Apothem, true));
                tiles.Add((Dir(1) * 4f * Apothem, true));
                bool MountainAt(Vector2 p) => tiles.Any(t => t.mountain && (t.at - p).sqrMagnitude < 0.01f);

                foreach (var form in forms)
                for (int seed = 1; seed <= seeds; seed++)
                {
                    var meshes = new List<(Mesh mesh, Vector2 at)>();
                    var rng = new System.Random(seed * 7919 + (int)form);
                    foreach (var (at, mountain) in tiles)
                    {
                        bool volcano = mountain && at == Vector2.zero;
                        foreach (var m in TileMeshes(at, mountain, volcano, rng, snow, MountainAt, form))
                            meshes.Add((m, at));
                    }
                    var a = Render(meshes, new Vector3(0f, 0.89f, -0.45f));
                    var b = Render(meshes, new Vector3(0.3f, 0.3f, -1f));
                    var sheet = new Texture2D(Size * 2, Size, TextureFormat.RGBA32, false);
                    sheet.SetPixels(0, 0, Size, Size, a.GetPixels());
                    sheet.SetPixels(Size, 0, Size, Size, b.GetPixels());
                    sheet.Apply();
                    File.WriteAllBytes($"{Out}/{form}_{seed}.png", sheet.EncodeToPNG());
                    log.Add($"{form} {seed}: ok");
                    Object.DestroyImmediate(sheet); Object.DestroyImmediate(a); Object.DestroyImmediate(b);
                    foreach (var (m, _) in meshes) Object.DestroyImmediate(m);
                }
            }
            catch (System.Exception e) { log.Add(e.ToString()); }
            File.WriteAllLines($"{Out}/log.txt", log);
        }

        private static Mesh HexTile(Color colour)
        {
            var verts = new List<Vector3> { Vector3.zero };
            for (int k = 0; k < 6; k++) { float a = 60f * k * Mathf.Deg2Rad; verts.Add(new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a))); }
            var tris = new List<int>();
            for (int k = 0; k < 6; k++) { tris.Add(0); tris.Add(1 + k); tris.Add(1 + (k + 1) % 6); }
            var mesh = new Mesh { name = "VolcanoShotTile" };
            mesh.SetVertices(verts); mesh.SetColors(Enumerable.Repeat(colour, verts.Count).ToList()); mesh.SetTriangles(tris, 0);
            mesh.RecalculateNormals();
            return mesh;
        }

        private static Camera Camera()
        {
            if (camera != null) return camera;
            var go = new GameObject("VolcanoShotCamera") { hideFlags = HideFlags.HideAndDontSave };
            camera = go.AddComponent<Camera>();
            camera.enabled = false;
            camera.cullingMask = 1 << Layer;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(0.62f, 0.72f, 0.82f, 1f);
            camera.fieldOfView = 30f;
            return camera;
        }

        // focusOverride/zoom: for a tight close-up on one spot (e.g. a shared edge) instead of framing
        // every rendered tile - look at focusOverride (a local XZ point) and shrink the auto-fitted
        // distance by `zoom` (<1 zooms in), rather than centring and fitting the whole scene.
        private static Texture2D Render(List<(Mesh mesh, Vector2 at)> meshes, Vector3 view, Vector2? focusOverride = null, float zoom = 1f)
        {
            var material = Resources.Load<Material>("Materials/MapFeatures");
            var holder = new GameObject("VolcanoShot") { hideFlags = HideFlags.HideAndDontSave };
            holder.transform.position = Origin;
            var points = new List<Vector3>();
            foreach (var (mesh, at) in meshes)
            {
                var go = new GameObject(mesh.name) { hideFlags = HideFlags.HideAndDontSave, layer = Layer };
                go.transform.SetParent(holder.transform, false);
                go.transform.localPosition = new Vector3(at.x, 0f, at.y);
                go.AddComponent<MeshFilter>().sharedMesh = mesh;
                go.AddComponent<MeshRenderer>().sharedMaterial = material;
                if (at.magnitude < 2.1f) foreach (var v in mesh.vertices) points.Add(v + new Vector3(at.x, 0f, at.y));
            }
            var cam = Camera();
            var rot = Quaternion.LookRotation(-view.normalized);
            Vector3 right = rot * Vector3.right, up = rot * Vector3.up, fwd = rot * Vector3.forward;
            Vector3 centre;
            if (focusOverride.HasValue) centre = new Vector3(focusOverride.Value.x, 0f, focusOverride.Value.y);
            else
            {
                centre = Vector3.zero;
                foreach (var p in points) centre += p;
                centre /= Mathf.Max(1, points.Count);
                centre.y *= 0.5f;
            }
            float tan = Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad), distance = 0.001f;
            foreach (var p in points)
            {
                var v = p - centre;
                distance = Mathf.Max(distance, Mathf.Max(Mathf.Abs(Vector3.Dot(v, right)), Mathf.Abs(Vector3.Dot(v, up))) / tan - Vector3.Dot(v, fwd));
            }
            distance *= 1.04f * zoom;
            cam.transform.SetPositionAndRotation(Origin + centre - fwd * distance, rot);
            cam.nearClipPlane = distance * 0.05f;
            cam.farClipPlane = distance * 10f;
            var rt = RenderTexture.GetTemporary(Size, Size, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Default, 4);
            cam.targetTexture = rt;
            cam.Render();
            cam.targetTexture = null;
            var prev = RenderTexture.active;
            RenderTexture.active = rt;
            var tex = new Texture2D(Size, Size, TextureFormat.RGBA32, false);
            tex.ReadPixels(new Rect(0, 0, Size, Size), 0, 0);
            tex.Apply();
            RenderTexture.active = prev;
            RenderTexture.ReleaseTemporary(rt);
            Object.DestroyImmediate(holder);
            return tex;
        }
    }
}
