#if UNITY_EDITOR || DEVELOPMENT_BUILD
using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.Core
{
    // Translation audit, in the editor and development builds only: notes every English text the
    // game shows untranslated, so tools/loc/check.py's static scan can be checked against play.
    //   misses  texts looked up with Loc.T / Loc.F that the current language's table lacks
    //   seen    (Chinese, Japanese, Korean) on-screen text that still holds English words, however
    //           it got there: also catches text that never went through Loc. Species' and
    //           plants' scientific names are left out (shown in Latin on purpose).
    // Both go to <persistentDataPath>/loc-audit-<lang>.txt, rewritten every few seconds, with
    // where each was seen (the label's place in the UI). Read it after a session of play.
    public class LocAudit : MonoBehaviour
    {
        private static readonly Dictionary<string, string> misses = new();
        private static readonly Dictionary<string, string> seen = new();
        private static HashSet<string> scientific;
        private static bool dirty;

        private static readonly Regex Tags     = new(@"<[^>]+>");
        private static readonly Regex Word     = new(@"[A-Za-z][A-Za-z'\-]{2,}");
        private static readonly HashSet<string> Allowed = new()
            { "CO2", "DLC", "Steam", "Natural", "History", "Demo", "ESC", "Tab", "Shift", "Ctrl", "Alt", "Enter", "Space" };

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            var go = new GameObject("LocAudit");
            DontDestroyOnLoad(go);
            go.AddComponent<LocAudit>();
        }

        // Called by Loc.T when the current language has no text for this English
        public static void Miss(string english, string language)
        {
            if (language == "en" || !Word.IsMatch(english) || misses.ContainsKey(english)) return;
            misses[english] = Where();
            dirty = true;
        }

        private static string Where()
        {
            // the first frame outside Loc: the code that asked
            var trace = new System.Diagnostics.StackTrace(2, true);
            for (int i = 0; i < trace.FrameCount; i++)
            {
                var m = trace.GetFrame(i).GetMethod();
                if (m?.DeclaringType == null || m.DeclaringType == typeof(Loc)) continue;
                return $"{m.DeclaringType.Name}.{m.Name}";
            }
            return "";
        }

        private float nextSweep, nextWrite;

        private void Update()
        {
            if (Time.unscaledTime >= nextSweep)
            {
                nextSweep = Time.unscaledTime + 1.5f;
                var lang = Loc.Current;
                if (lang == "zh" || lang == "ja" || lang == "ko") Sweep();
            }
            if (dirty && Time.unscaledTime >= nextWrite)
            {
                nextWrite = Time.unscaledTime + 5f;
                Write();
            }
        }

        private void OnApplicationQuit() { if (dirty) Write(); }

        private static void Sweep()
        {
            scientific ??= ScientificNames();
            foreach (var doc in FindObjectsByType<UIDocument>(FindObjectsSortMode.None))
            {
                var root = doc.rootVisualElement;
                if (root == null) continue;
                root.Query<TextElement>().ForEach(t =>
                {
                    if (t.resolvedStyle.display == DisplayStyle.None || t.resolvedStyle.visibility == Visibility.Hidden) return;
                    Check(t.text, () => Path(t));
                    if (!string.IsNullOrEmpty(t.tooltip)) Check(t.tooltip, () => Path(t) + " (tooltip)");
                });
            }
            foreach (var m in FindObjectsByType<TextMesh>(FindObjectsSortMode.None))
                Check(m.text, () => "world: " + m.gameObject.name);
        }

        private static void Check(string text, System.Func<string> where)
        {
            if (string.IsNullOrEmpty(text) || seen.ContainsKey(text)) return;
            var plain = Tags.Replace(text, "");
            foreach (var name in scientific)
                if (plain.Contains(name)) plain = plain.Replace(name, "");
            foreach (Match w in Word.Matches(plain))
            {
                if (Allowed.Contains(w.Value)) continue;
                seen[text] = where();
                dirty = true;
                return;
            }
        }

        private static string Path(VisualElement e)
        {
            var parts = new List<string>();
            for (var p = e; p != null && parts.Count < 5; p = p.parent)
            {
                var id = !string.IsNullOrEmpty(p.name) ? "#" + p.name : null;
                foreach (var c in p.GetClasses()) { id ??= "." + c; break; }
                if (id != null) parts.Insert(0, id);
            }
            return string.Join(" > ", parts);
        }

        private static HashSet<string> ScientificNames()
        {
            var set = new HashSet<string>();
            var rx = new Regex("\"scientificName\"\\s*:\\s*\"([^\"]+)\"");
            foreach (var file in new[] { "Data/species", "Data/plants", "Data/factions" })
            {
                var asset = Resources.Load<TextAsset>(file);
                if (asset == null) continue;
                foreach (Match m in rx.Matches(asset.text)) set.Add(m.Groups[1].Value);
            }
            return set;
        }

        private static void Write()
        {
            dirty = false;
            var sb = new StringBuilder();
            sb.AppendLine($"# Untranslated text seen in play ({Loc.Current}). tools/loc/check.py --audit reads this.");
            sb.AppendLine($"## misses: Loc.T / Loc.F found no translation ({misses.Count})");
            foreach (var kv in misses) sb.AppendLine($"{Escape(kv.Key)}\t{kv.Value}");
            sb.AppendLine($"## seen: on-screen text with English words ({seen.Count})");
            foreach (var kv in seen) sb.AppendLine($"{Escape(kv.Key)}\t{kv.Value}");
            try { File.WriteAllText(System.IO.Path.Combine(Application.persistentDataPath, $"loc-audit-{Loc.Current}.txt"), sb.ToString()); }
            catch (IOException e) { Debug.LogWarning($"[LocAudit] {e.Message}"); }
        }

        private static string Escape(string s) => s.Replace("\\", "\\\\").Replace("\n", "\\n").Replace("\t", "\\t");
    }
}
#endif
