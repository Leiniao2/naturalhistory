using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Players;
using NaturalHistory.World;
using UnityEngine;

namespace NaturalHistory.UI
{
    // Steam store screenshots and key art from the real game, taken by the built game itself so the
    // shared editor stays free: started only with `-storeshots <commands file> -storeshots-out <dir>`
    // (tools/steam/store_shots.sh), it plays the file's commands, one a line, then quits:
    //   new <Age> [players]     a new game starting in that period, as the New Game button starts it
    //   spawn <n> [target]      wild groups of today's animals round the target, up to n animals
    //   shot <name> <w> <h> <target> <height> <pitch> <yaw> <ui>
    //                           the camera `height` above the target looking down at `pitch` degrees from
    //                           `yaw` (0 = north); ui 1 = the screen with the HUD (the window's size), 0 =
    //                           the map alone rendered at w×h (e.g. 3840×1240 for the library hero)
    //   lens <Terrain|Landform|Center|Survive|Tasks|None>   a map filter (MapLens)
    //   select                  your first animal selected
    //   layer <Under|Surface|Sky>   the map layer on show (UnderView)
    //   safari                  Safari Mode: every wild animal placed, no fog of war
    //   wait <frames>
    // A target is "home" (your start tile), "c,r" (column, row) or "center". Each command's result
    // goes to <dir>/log.txt, then "done".
    public class StoreShots : MonoBehaviour
    {
        private const int Settle = 90; // frames after a new game or a camera move: animals, fx and LODs settle

        private string[] commands;
        private string outDir;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            var args = System.Environment.GetCommandLineArgs();
            int i = System.Array.IndexOf(args, "-storeshots");
            if (i < 0 || i + 1 >= args.Length || !File.Exists(args[i + 1])) return;
            int o = System.Array.IndexOf(args, "-storeshots-out");
            var shots = new GameObject("StoreShots").AddComponent<StoreShots>();
            DontDestroyOnLoad(shots.gameObject);
            shots.commands = File.ReadAllLines(args[i + 1]).Where(l => l.Trim().Length > 0 && !l.TrimStart().StartsWith("#")).ToArray();
            shots.outDir = o >= 0 && o + 1 < args.Length ? args[o + 1] : Path.Combine(Path.GetDirectoryName(args[i + 1]), "shots");
            Application.runInBackground = true; // keep going when the window isn't in front
            Screen.SetResolution(1920, 1080, FullScreenMode.Windowed); // a window, never the whole screen
        }

        private void Start() => StartCoroutine(Run());

        private IEnumerator Run()
        {
            Directory.CreateDirectory(outDir);
            var log = Path.Combine(outDir, "log.txt");
            File.WriteAllText(log, "");
            GameMenus menus = null;
            while ((menus = FindAnyObjectByType<GameMenus>()) == null || Panel(menus) == null) yield return null;
            for (int k = 0; k < 30; k++) yield return null; // the title screen settles
            foreach (var line in commands)
            {
                var a = line.Split((char[])null, System.StringSplitOptions.RemoveEmptyEntries);
                string result;
                IEnumerator step = null;
                try
                {
                    switch (a[0])
                    {
                        case "new":
                            NewGame(menus, a[1], a.Length > 2 ? int.Parse(a[2]) : PlayerManager.DefaultPlayerCount);
                            step = Ready(menus);
                            result = $"new {a[1]}: turn {TurnManager.Instance?.CurrentTurn}";
                            break;
                        case "spawn":
                            result = $"spawn: {Spawn(int.Parse(a[1]), Target(a.Length > 2 ? a[2] : "home"))} groups";
                            step = Frames(Settle);
                            break;
                        case "shot":
                            Aim(a);
                            step = Shot(a);
                            result = $"shot {a[1]}";
                            break;
                        case "lens": // a map filter on (MapLens), or "none"
                            MapLens.Set((Lens)System.Enum.Parse(typeof(Lens), a[1], true));
                            step = Frames(10);
                            result = line;
                            break;
                        case "select": // your first animal selected, for the filters about one animal
                            var mine = FindObjectsByType<ColonyGroup>().FirstOrDefault(g => g.Owner != null && g.Owner.IsHuman);
                            if (mine != null) typeof(SpeciesColonies).GetMethod("Select", BindingFlags.Instance | BindingFlags.NonPublic, null, new[] { typeof(ColonyGroup) }, null)
                                                  ?.Invoke(SpeciesColonies.Instance, new object[] { mine });
                            step = Frames(10);
                            result = $"select {mine?.Definition.id}";
                            break;
                        case "layer":
                            UnderView.Set((MapLayer)System.Enum.Parse(typeof(MapLayer), a[1], true));
                            step = Frames(Settle);
                            result = line;
                            break;
                        case "safari":
                            SpeciesColonies.Instance.SetSafariMode(true);
                            step = Frames(Settle);
                            result = line;
                            break;
                        case "wait":
                            step = Frames(int.Parse(a[1]));
                            result = line;
                            break;
                        default:
                            result = $"unknown: {line}";
                            break;
                    }
                }
                catch (System.Exception e) { result = $"FAILED {line}: {e}"; step = null; }
                if (step != null) while (step.MoveNext()) yield return step.Current;
                File.AppendAllText(log, result + "\n");
            }
            File.AppendAllText(log, "done\n");
            Application.Quit();
        }

        private static IEnumerator Frames(int n) { for (int i = 0; i < n; i++) yield return null; }

        // A game started in a later period passes into it behind the new period's loading screen
        // (HexGrid.NewPeriodScreen), which waits for Continue: pressed here once it is ready
        private static IEnumerator Ready(GameMenus menus)
        {
            var flags = BindingFlags.Instance | BindingFlags.NonPublic;
            for (int i = 0; i < Settle; i++) yield return null;
            if (!(typeof(GameMenus).GetField("loading", flags)?.GetValue(menus) is LoadingScreen loading)) yield break;
            var waiting = typeof(LoadingScreen).GetField("waiting", flags);
            for (int i = 0; i < 3600 && loading.IsOpen; i++)
            {
                if ((bool)waiting.GetValue(loading)) waiting.SetValue(loading, false);
                yield return null;
            }
            for (int i = 0; i < Settle; i++) yield return null;
        }

        private static PlayersPanel Panel(GameMenus menus) =>
            typeof(GameMenus).GetField("playersPanel", BindingFlags.Instance | BindingFlags.NonPublic)?.GetValue(menus) as PlayersPanel;

        // The New Game button's path: the setup panel, random rivals, the period set, StartGame,
        // straight through without the loading screen (it would wait for Continue)
        private static void NewGame(GameMenus menus, string age, int players)
        {
            var flags = BindingFlags.Instance | BindingFlags.NonPublic;
            if (typeof(GameMenus).GetField("intro", flags)?.GetValue(menus) is IntroVideo intro && intro.IsOpen) intro.Skip();
            var next = GameOptions.Next;
            next.startAge = age;
            GameOptions.Next = next;
            var panel = Panel(menus);
            panel.OpenSetup();
            typeof(PlayersPanel).GetField("draft", flags).SetValue(panel, PlayerManager.RandomSetup(players, new System.Random()));
            var loading = panel.Loading;
            panel.Loading = null;
            try { typeof(PlayersPanel).GetMethod("StartGame", flags).Invoke(panel, null); }
            finally { panel.Loading = loading; }
        }

        private static HexCell Target(string t)
        {
            var grid = HexGrid.Instance;
            if (t == "home")
            {
                var me = PlayerManager.Instance?.Players.FirstOrDefault(p => p.IsHuman);
                if (me?.StartCell != null) return me.StartCell;
            }
            if (t == "forest" || t == "jungle") // the land tile deepest in a forest (or jungle) of the map
            {
                bool Of(HexCell c) => c != null && (t == "jungle" ? c.Feature == TerrainFeature.Jungle : c.IsForest);
                HexCell best = null; int most = -1;
                for (int q = 0; q < grid.Width; q++)
                for (int r = 0; r < grid.Height; r++)
                {
                    var c = grid.GetCell(q, r);
                    if (!Of(c)) continue;
                    int n = grid.GetNeighbors(c).Count(Of);
                    if (n > most) { most = n; best = c; }
                }
                if (best != null) return best;
            }
            var cr = t.Split(',');
            if (cr.Length == 2) return grid.GetCell(int.Parse(cr[0]), int.Parse(cr[1]));
            return grid.GetCell(grid.Width / 2, grid.Height / 2);
        }

        // Wild groups of animals living now, one to a free tile that suits them, nearest first
        private static int Spawn(int want, HexCell at)
        {
            var grid = HexGrid.Instance;
            var colonies = SpeciesColonies.Instance;
            var pool = GameDataLoader.Species.Where(d => SpeciesColonies.HasModel(d) && colonies.IsAliveNow(d)).ToList();
            var rng = new System.Random(11);
            int animals = 0, groups = 0;
            var from = at.transform.position;
            foreach (var cell in grid.GetCellsInRange(at, 8).OrderBy(c => Vector3.Distance(c.transform.position, from)))
            {
                if (animals >= want) break;
                if (colonies.GroupAt(cell) != null) continue;
                var fits = pool.Where(d => SpeciesColonies.FitsHabitat(d, cell)).ToList();
                if (fits.Count == 0) continue;
                var g = colonies.SpawnColony(fits[rng.Next(fits.Count)], cell, null, rng.Next());
                if (g == null) continue;
                groups++;
                animals += g.GetComponentsInChildren<MeshRenderer>().Length;
            }
            return groups;
        }

        private static void Aim(string[] a)
        {
            var cam = Camera.main;
            var at = Target(a[4]).transform.position;
            float height = float.Parse(a[5]), pitch = float.Parse(a[6]), yaw = float.Parse(a[7]);
            if (CameraController.Main != null) CameraController.Main.enabled = false; // it would pull the view back in bounds
            var rot = Quaternion.Euler(pitch, yaw, 0f);
            cam.transform.rotation = rot;
            var fwd = rot * Vector3.forward;
            cam.transform.position = at - fwd * (height / -fwd.y);
        }

        private IEnumerator Shot(string[] a)
        {
            for (int i = 0; i < Settle; i++) yield return null;
            string path = Path.Combine(outDir, a[1] + ".png");
            if (a[8] == "1")
            {
                yield return new WaitForEndOfFrame(); // the finished frame, HUD and all, is still on screen
                var shot = new Texture2D(Screen.width, Screen.height, TextureFormat.RGB24, false);
                shot.ReadPixels(new Rect(0, 0, Screen.width, Screen.height), 0, 0);
                File.WriteAllBytes(path, Png(shot));
                Destroy(shot);
                yield break;
            }
            int w = int.Parse(a[2]), h = int.Parse(a[3]);
            var cam = Camera.main;
            var rt = new RenderTexture(w, h, 24) { antiAliasing = 4 }; // the pipeline's MSAA: other counts render magenta
            var old = cam.targetTexture;
            cam.targetTexture = rt;
            cam.Render();
            RenderTexture.active = rt;
            var tex = new Texture2D(w, h, TextureFormat.RGB24, false);
            tex.ReadPixels(new Rect(0, 0, w, h), 0, 0);
            RenderTexture.active = null;
            cam.targetTexture = old;
            File.WriteAllBytes(path, Png(tex));
            Destroy(tex);
            rt.Release();
            Destroy(rt);
        }
            // A plain RGB PNG (the game leaves out Unity's image-encoding module): rows bottom-up in the
        // texture, top-down in the file, each with filter byte 0, deflated in a zlib stream
        private static byte[] Png(Texture2D tex)
        {
            int w = tex.width, h = tex.height;
            var px = tex.GetPixels32();
            var raw = new byte[(w * 3 + 1) * h];
            for (int y = 0, o = 0; y < h; y++)
            {
                raw[o++] = 0;
                for (int x = 0, row = (h - 1 - y) * w; x < w; x++)
                {
                    var c = px[row + x];
                    raw[o++] = c.r; raw[o++] = c.g; raw[o++] = c.b;
                }
            }
            var z = new MemoryStream();
            z.WriteByte(0x78); z.WriteByte(0x9C);
            using (var d = new System.IO.Compression.DeflateStream(z, System.IO.Compression.CompressionLevel.Optimal, true)) d.Write(raw, 0, raw.Length);
            uint s1 = 1, s2 = 0;
            foreach (var b in raw) { s1 = (s1 + b) % 65521; s2 = (s2 + s1) % 65521; }
            uint adler = (s2 << 16) | s1;
            z.WriteByte((byte)(adler >> 24)); z.WriteByte((byte)(adler >> 16)); z.WriteByte((byte)(adler >> 8)); z.WriteByte((byte)adler);

            var png = new MemoryStream();
            png.Write(new byte[] { 137, 80, 78, 71, 13, 10, 26, 10 }, 0, 8);
            var head = new byte[13];
            Be(head, 0, (uint)w); Be(head, 4, (uint)h);
            head[8] = 8; head[9] = 2; // 8 bits, RGB
            Chunk(png, "IHDR", head);
            Chunk(png, "IDAT", z.ToArray());
            Chunk(png, "IEND", new byte[0]);
            return png.ToArray();
        }

        private static void Be(byte[] b, int at, uint v) { b[at] = (byte)(v >> 24); b[at + 1] = (byte)(v >> 16); b[at + 2] = (byte)(v >> 8); b[at + 3] = (byte)v; }

        private static void Chunk(Stream s, string type, byte[] data)
        {
            var b = new byte[4];
            Be(b, 0, (uint)data.Length); s.Write(b, 0, 4);
            var t = System.Text.Encoding.ASCII.GetBytes(type);
            s.Write(t, 0, 4); s.Write(data, 0, data.Length);
            uint crc = 0xFFFFFFFF;
            foreach (var x in t.Concat(data)) { crc ^= x; for (int k = 0; k < 8; k++) crc = (crc >> 1) ^ (0xEDB88320u & (uint)-(int)(crc & 1)); }
            Be(b, 0, ~crc); s.Write(b, 0, 4);
        }
    }
}
