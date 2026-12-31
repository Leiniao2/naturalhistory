using System.Globalization;
using System.IO;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.World;
using UnityEditor;
using UnityEngine;

namespace NaturalHistory.EditorTools
{
    // Debugging aid for map sizes: a file Temp/nh_lineup.request makes the editor (playing or not)
    // stand species side by side on a row of map tiles, one member each at the size the map draws
    // it in a given period (SpeciesColonies.MemberSpan), and render the row to Temp/nh_lineup_<n>.png
    // (a three-quarter view as the map camera looks down, and a low side view), with each species'
    // size and member count in Temp/nh_lineup.txt. One row per line: "<period> <species id> ...",
    // e.g. "Cambrian trilobite anomalocaris pikaia"; "close <period> <id> ..." stands them closer, each
    // in a square as wide as the biggest of them, to see small ones. The objects it adds are removed again.
    // Prefix an id with "rest:" to show that species' restModel (species.json) instead of its
    // walking model, e.g. "close Quaternary rest:ursus_maritimus ursus_maritimus".
    [InitializeOnLoad]
    public static class LineupShotOnRequest
    {
        private const string Request = "Temp/nh_lineup.request";
        private const int Width = 3200, Height = 1600;
        private const float TileRadius = 0.985f; // HexGrid's, with cellSize 1 (centre to corner)

        static LineupShotOnRequest() => EditorApplication.update += Tick;

        private static void Tick()
        {
            if (!File.Exists(Request)) return;
            var lines = File.ReadAllLines(Request).Where(l => l.Trim().Length > 0).ToArray();
            File.Delete(Request);
            try
            {
                using var log = new StringWriter();
                for (int i = 0; i < lines.Length; i++) Shoot(lines[i].Split(' ', System.StringSplitOptions.RemoveEmptyEntries), i, log);
                File.WriteAllText("Temp/nh_lineup.txt", log.ToString());
            }
            catch (System.Exception e) { File.WriteAllText("Temp/nh_lineup.txt", e.ToString()); }
        }

        private static Mesh RestMesh(SpeciesDefinition def)
        {
            var path = string.IsNullOrEmpty(def.restModel) ? def.femaleRestModel : def.restModel;
            if (string.IsNullOrEmpty(path)) return null;
            var model = ContentPacks.Load<GameObject>(path);
            var filter = model != null ? model.GetComponentInChildren<MeshFilter>() : null;
            return filter != null ? filter.sharedMesh : null;
        }

        private static void Shoot(string[] args, int row, StringWriter log)
        {
            if (GameDataLoader.Species == null) GameDataLoader.Initialize();
            bool close = args[0] == "close";
            if (close) args = args.Skip(1).ToArray();
            var age = System.Enum.Parse<GeologicalAge>(args[0], true);
            var material = Resources.Load<Material>("Materials/MapFeatures");
            var origin = new Vector3(0f, 0f, -800f - 20f * row);
            var root = new GameObject("LineupShot") { hideFlags = HideFlags.DontSave };
            root.transform.position = origin;
            float step = Mathf.Sqrt(3f); // tile centre to tile centre
            if (close)
            {
                step = 0f;
                foreach (var idArg in args.Skip(1))
                {
                    var id = idArg.StartsWith("rest:") ? idArg.Substring(5) : idArg;
                    var d = GameDataLoader.GetSpecies(id);
                    var m = d != null ? (idArg.StartsWith("rest:") ? RestMesh(d) : SpeciesColonies.LoadMesh(d)) : null;
                    if (m == null || !System.Enum.TryParse(d.mapStyle, true, out ColonyStyle s)) continue;
                    int c = 3;
                    step = Mathf.Max(step, SpeciesColonies.MemberSpan(d, m, s, age, ref c) * 1.3f);
                }
                step = Mathf.Max(step, 0.1f);
            }
            float tallest = 0f;
            var tile = HexMeshGenerator.Create(TileRadius, 0.04f, 0.06f);
            tile.colors = Enumerable.Repeat(new Color(0.55f, 0.6f, 0.4f), tile.vertexCount).ToArray();
            log.WriteLine($"row {row}: {age}");
            int n = args.Length - 1;
            for (int i = 0; i < n; i++)
            {
                var at = new Vector3((i - (n - 1) * 0.5f) * step, 0f, 0f);
                var t = new GameObject("Tile") { hideFlags = HideFlags.DontSave };
                if (close) t.transform.localScale = Vector3.one * (step / 1.9f);
                t.transform.SetParent(root.transform, false);
                t.transform.localPosition = at - Vector3.up * 0.04f;
                t.AddComponent<MeshFilter>().sharedMesh = tile;
                t.AddComponent<MeshRenderer>().sharedMaterial = material;

                bool rest = args[i + 1].StartsWith("rest:");
                var id = rest ? args[i + 1].Substring(5) : args[i + 1];
                var def = GameDataLoader.GetSpecies(id);
                var mesh = def != null ? (rest ? RestMesh(def) : SpeciesColonies.LoadMesh(def)) : null;
                if (mesh == null) { log.WriteLine($"  {args[i + 1]}: no species, mesh, or restModel"); continue; }
                if (!System.Enum.TryParse(def.mapStyle, true, out ColonyStyle style)) style = ColonyStyle.Drift;
                int count = 3;
                float span = SpeciesColonies.MemberSpan(def, mesh, style, age, ref count);
                var size = mesh.bounds.size;
                float meshSpan = SpeciesColonies.MeshSpan(def, mesh);
                float scale = span / Mathf.Max(meshSpan, 1e-5f);
                var go = new GameObject(def.id) { hideFlags = HideFlags.DontSave };
                go.transform.SetParent(root.transform, false);
                go.transform.localPosition = at + Vector3.up * (-mesh.bounds.min.y * scale);
                go.transform.localRotation = Quaternion.Euler(0f, 90f, 0f); // side on to the camera
                go.transform.localScale = Vector3.one * scale;
                go.AddComponent<MeshFilter>().sharedMesh = mesh;
                var mr = go.AddComponent<MeshRenderer>();
                mr.sharedMaterial = material;
                var block = new MaterialPropertyBlock();
                block.SetVector("_Creature", SpeciesColonies.CreatureFlags(mesh));
                SpeciesDetail.ApplyNormalMap(block, def, SpeciesDetail.Strength(def));
                if (SpeciesColonies.Coils(def, style)) // a snake in its resting coil, as on the map
                {
                    block.SetVector("_Coil", SpeciesColonies.SnakeCoil);
                    block.SetVector("_UndulateBody", new Vector4(mesh.bounds.min.z, mesh.bounds.max.z, 1.5f, 0.2f));
                }
                mr.SetPropertyBlock(block);
                tallest = Mathf.Max(tallest, size.y * scale);
                log.WriteLine(string.Format(CultureInfo.InvariantCulture, "  {0} ({1}, {2} cm, {3}): {4:F2} cells, {5} in a group",
                                            def.id, def.commonName, def.sizeCm, style, span, count));
            }

            var camGo = new GameObject("LineupCam") { hideFlags = HideFlags.DontSave };
            var cam = camGo.AddComponent<Camera>();
            cam.fieldOfView = 30f;
            cam.nearClipPlane = 0.05f;
            cam.farClipPlane = 200f;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.14f, 0.3f, 0.36f);
            var rt = new RenderTexture(Width, Height, 24) { antiAliasing = 4 };
            cam.targetTexture = rt;
            var tex = new Texture2D(Width, Height, TextureFormat.RGBA32, false);
            try
            {
                float half = n * step * 0.5f + step * 0.3f;
                float dist = half / Mathf.Tan(Mathf.Deg2Rad * cam.fieldOfView * 0.5f * Width / Height) * 1.05f;
                var look = origin + Vector3.up * Mathf.Min(tallest * 0.4f, 1f);
                foreach (var (name, pitch) in new[] { ("map", 50f), ("side", 8f) })
                {
                    var rot = Quaternion.Euler(pitch, 0f, 0f);
                    cam.transform.SetPositionAndRotation(look - rot * Vector3.forward * dist, rot);
                    cam.Render();
                    RenderTexture.active = rt;
                    tex.ReadPixels(new Rect(0, 0, Width, Height), 0, 0);
                    RenderTexture.active = null;
                    tex.Apply();
                    File.WriteAllBytes($"Temp/nh_lineup_{row}_{name}.png", tex.EncodeToPNG());
                }
            }
            finally
            {
                cam.targetTexture = null;
                Object.DestroyImmediate(rt);
                Object.DestroyImmediate(camGo);
                Object.DestroyImmediate(root);
                Object.DestroyImmediate(tex);
                Object.DestroyImmediate(tile);
            }
        }
    }
}
