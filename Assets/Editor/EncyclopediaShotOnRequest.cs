using System.Collections.Generic;
using System.IO;
using System.Linq;
using NaturalHistory.Progression;
using NaturalHistory.UI;
using NaturalHistory.World;
using UnityEditor;
using UnityEngine;

namespace NaturalHistory.EditorTools
{
    // Debugging aid for the encyclopedia's pictures (EncyclopediaPictures): a file
    // Temp/nh_encyclopedia.request makes the editor (playing or not) render them and lay them out on
    // contact sheets, Temp/nh_encyclopedia/<group>.png, over grey (so the transparent background
    // shows), with what each one is in Temp/nh_encyclopedia/<group>.txt. The request lists groups:
    // plants (one of each plant form and layer), bioworks, ground, disasters; or plant ids, shot
    // on a sheet of their own (picked.png). Empty: every group.
    [InitializeOnLoad]
    public static class EncyclopediaShotOnRequest
    {
        private const string Request = "Temp/nh_encyclopedia.request";
        private static string Out = "Temp/nh_encyclopedia"; // (-shotsOut <folder> from the command line: Temp goes when Unity quits)
        private const int Cols = 6, Thumb = 200;

        static EncyclopediaShotOnRequest() => EditorApplication.update += Tick;

        // From the command line: Unity -batchmode -projectPath . -executeMethod
        // NaturalHistory.EditorTools.EncyclopediaShotOnRequest.RunBatch -quit -shots "<what the request would list>"
        public static void RunBatch()
        {
            var args = System.Environment.GetCommandLineArgs();
            int i = System.Array.IndexOf(args, "-shots"), o = System.Array.IndexOf(args, "-shotsOut");
            if (o >= 0 && o + 1 < args.Length) Out = args[o + 1];
            Directory.CreateDirectory("Temp");
            File.WriteAllText(Request, i >= 0 && i + 1 < args.Length ? args[i + 1] : "");
            Tick();
        }

        private static void Tick()
        {
            if (!File.Exists(Request) || EditorApplication.isCompiling || EditorApplication.isUpdating) return;
            var args = File.ReadAllText(Request).Split((char[])null, System.StringSplitOptions.RemoveEmptyEntries).ToList();
            File.Delete(Request);
            Directory.CreateDirectory(Out);
            try
            {
                bool all = args.Count == 0;
                if (all || args.Remove("plants"))
                    Sheet("plants", PlantCatalog.All.GroupBy(p => p.layer + "/" + p.form).Select(g => g.First())
                                                .Select(p => ($"{p.layer} {p.form} {p.id}", EncyclopediaPictures.Plant(p))));
                if (all || args.Remove("bioworks"))
                    Sheet("bioworks", Bioworks.All.Select(w => (w.id, EncyclopediaPictures.Biowork(w))));
                if (all || args.Remove("ground"))
                    Sheet("ground", System.Enum.GetValues(typeof(TerrainKind)).Cast<TerrainKind>().Select(k => (k.ToString(), EncyclopediaPictures.Ground(k)))
                        .Concat(Grounds.Features.Keys.Select(f => (f.ToString(), EncyclopediaPictures.Feature(f))))
                        .Concat(Grounds.UnderFeatures.Keys.Select(f => ("under " + f, EncyclopediaPictures.Under(f)))));
                if (all || args.Remove("disasters"))
                    Sheet("disasters", System.Enum.GetValues(typeof(Phenomenon)).Cast<Phenomenon>().Select(k => (k.ToString(), EncyclopediaPictures.Disaster(k))));
                if (args.Count > 0) // "<id>" one plant, "stand:<id>" a forest tile of it
                    Sheet("picked", args.Select(a => (stand: a.StartsWith("stand:"), plant: PlantCatalog.All.FirstOrDefault(p => p.id == (a.StartsWith("stand:") ? a.Substring(6) : a))))
                                        .Where(x => x.plant != null)
                                        .Select(x => ($"{(x.stand ? "stand" : x.plant.layer)} {x.plant.form} {x.plant.id}",
                                                      x.stand ? EncyclopediaPictures.Stand(x.plant) : EncyclopediaPictures.Plant(x.plant))), full: true);
            }
            catch (System.Exception e) { File.WriteAllText($"{Out}/error.txt", e.ToString()); }
        }

        // full: each picture also saved whole, <name>_<n>.png
        private static void Sheet(string name, IEnumerable<(string what, EncyclopediaPictures.Picture picture)> shots, bool full = false)
        {
            var list = shots.ToList();
            int rows = Mathf.Max(1, (list.Count + Cols - 1) / Cols);
            var sheet = new Texture2D(Cols * Thumb, rows * Thumb, TextureFormat.RGBA32, false);
            var fill = new Color32[sheet.width * sheet.height];
            for (int i = 0; i < fill.Length; i++) fill[i] = new Color32(96, 96, 96, 255);
            sheet.SetPixels32(fill);
            var log = new List<string>();
            for (int i = 0; i < list.Count; i++)
            {
                var (what, picture) = list[i];
                var time = System.Diagnostics.Stopwatch.StartNew();
                var tex = picture.Now();
                log.Add($"{i}: {what}: {(tex == null ? "none" : $"{tex.width}x{tex.height}{(picture.Painted ? " painting" : "")}")} {time.ElapsedMilliseconds} ms");
                if (tex == null) continue;
                var read = Readable(tex);
                if (full) File.WriteAllBytes($"{Out}/{name}_{i}.png", read.EncodeToPNG());
                int col = i % Cols, row = rows - 1 - i / Cols;
                for (int y = 0; y < Thumb; y++)
                for (int x = 0; x < Thumb; x++)
                {
                    var c = read.GetPixelBilinear((x + 0.5f) / Thumb, (y + 0.5f) / Thumb);
                    var under = sheet.GetPixel(col * Thumb + x, row * Thumb + y);
                    sheet.SetPixel(col * Thumb + x, row * Thumb + y, Color.Lerp(under, new Color(c.r, c.g, c.b, 1f), c.a));
                }
                Object.DestroyImmediate(read);
            }
            sheet.Apply();
            File.WriteAllBytes($"{Out}/{name}.png", sheet.EncodeToPNG());
            File.WriteAllLines($"{Out}/{name}.txt", log);
            Object.DestroyImmediate(sheet);
        }

        private static Texture2D Readable(Texture tex)
        {
            var rt = RenderTexture.GetTemporary(tex.width, tex.height, 0, RenderTextureFormat.ARGB32);
            Graphics.Blit(tex, rt);
            var prev = RenderTexture.active;
            RenderTexture.active = rt;
            var read = new Texture2D(tex.width, tex.height, TextureFormat.RGBA32, false);
            read.ReadPixels(new Rect(0, 0, tex.width, tex.height), 0, 0);
            read.Apply();
            RenderTexture.active = prev;
            RenderTexture.ReleaseTemporary(rt);
            return read;
        }
    }
}
