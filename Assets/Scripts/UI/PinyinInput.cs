using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // The game's own pinyin input for its text boxes (searches, save and player names). The Mac player
    // gets no keys at all from the system's Chinese input methods (they fail to talk to it), so while a
    // text box has the keyboard the system input method is switched off and, if it was a Chinese one,
    // letters are spelt here instead: a box under the text box offers the matching words and characters,
    // the game's own names first (Data/pinyin.txt, tools/loc/make_pinyin.py). Full pinyin, initials or a
    // mix all match ("sanyechong", "syc", "sanyc" → 三叶虫). Space or 1–9 picks, - and = (or the arrows)
    // turn the page, Backspace unspells, Enter puts the letters in as they are, Esc drops them. Shift on
    // its own switches between Chinese and English, as in the system's input method.
    public class PinyinInput : MonoBehaviour
    {
        private const int PerPage = 9, MaxCandidates = 90;

        private struct Entry { public string[] syl; public string text; public int weight; }
        private struct Candidate { public string text; public int letters; }

        private static List<Entry> entries;
        private static Dictionary<string, List<Entry>> chars; // one-syllable entries by their syllable

        // Esc went to the spelling, not to the panel under it (GameMenus.HandleEscape)
        public static bool TookEscape => composing || escapeFrame == Time.frameCount;
        private static bool composing;
        private static int escapeFrame = -1;

        private VisualElement root, box, list;
        private Label spelling, mode;
        private IPanel hooked;
        private TextField field;
        private string buffer = "";
        private readonly List<Candidate> candidates = new();
        private int page;
        private bool chinese, shiftAlone;

        public void Init(VisualElement menusRoot) => root = menusRoot;

        private void Update()
        {
            if (root?.panel == null) return;
            if (root.panel != hooked) Hook(root.panel);

            var focused = hooked.focusController?.focusedElement as VisualElement;
            var now = focused as TextField ?? focused?.GetFirstAncestorOfType<TextField>();
            if (now != field)
            {
                Clear();
                field = now;
                // the system's own: off while typing here (it would swallow the keys), back after
                Input.imeCompositionMode = field != null ? IMECompositionMode.Off : IMECompositionMode.Auto;
                chinese = field != null && Input.imeIsSelected;
                ShowMode();
            }
            if (field == null) return;

            if (Input.GetKeyDown(KeyCode.LeftShift) || Input.GetKeyDown(KeyCode.RightShift)) shiftAlone = true;
            else if (Input.GetMouseButtonDown(0) || Input.GetMouseButtonDown(1)) shiftAlone = false;
            if ((Input.GetKeyUp(KeyCode.LeftShift) || Input.GetKeyUp(KeyCode.RightShift)) && shiftAlone)
            {
                shiftAlone = false;
                if (buffer.Length > 0) Put(buffer);
                chinese = !chinese;
                ShowMode();
            }
            if (box.style.display == DisplayStyle.Flex) Place();
        }

        private void Hook(IPanel panel)
        {
            hooked = panel;
            box = new VisualElement { pickingMode = PickingMode.Ignore }.WithClass("pinyin-box");
            spelling = new Label { pickingMode = PickingMode.Ignore }.WithClass("pinyin-spelling");
            list = new VisualElement { pickingMode = PickingMode.Ignore }.WithClass("pinyin-list");
            box.Add(spelling);
            box.Add(list);
            box.style.display = DisplayStyle.None;
            root.Add(box);
            mode = new Label { pickingMode = PickingMode.Ignore }.WithClass("pinyin-mode");
            mode.style.display = DisplayStyle.None;
            root.Add(mode);
            panel.visualTree.RegisterCallback<KeyDownEvent>(OnKey, TrickleDown.TrickleDown); // before the text box sees it
        }

        private void OnKey(KeyDownEvent e)
        {
            if (field == null || !IsIn(e.target as VisualElement, field)) return;
            if (e.keyCode is not (KeyCode.LeftShift or KeyCode.RightShift)) shiftAlone = false;
            bool mod = e.ctrlKey || e.commandKey || e.altKey;
            char ch = e.character;
            if (buffer.Length == 0)
            {
                if (!chinese || mod || ch < 'a' || ch > 'z') return; // lower-case letters start a spelling
                buffer += ch;
                Refresh();
                e.StopImmediatePropagation();
                return;
            }

            // spelling: every key is ours (each key comes twice: once with its key code, once with its character)
            e.StopImmediatePropagation();
            if (ch >= 'a' && ch <= 'z' && !mod) { buffer += ch; Refresh(); }
            else if (ch >= '1' && ch <= '9') Pick(page * PerPage + ch - '1');
            else if (ch == ' ') Pick(page * PerPage);
            else if (ch is '=' or '.' || e.keyCode is KeyCode.PageDown or KeyCode.DownArrow or KeyCode.RightArrow) Turn(1);
            else if (ch is '-' or ',' || e.keyCode is KeyCode.PageUp or KeyCode.UpArrow or KeyCode.LeftArrow) Turn(-1);
            else if (e.keyCode == KeyCode.Backspace) { buffer = buffer[..^1]; Refresh(); }
            else if (e.keyCode == KeyCode.Escape) { escapeFrame = Time.frameCount; Clear(); }
            else if (e.keyCode is KeyCode.Return or KeyCode.KeypadEnter) Put(buffer);
        }

        private static bool IsIn(VisualElement v, VisualElement of)
        {
            for (; v != null; v = v.parent) if (v == of) return true;
            return false;
        }

        // ---------- The spelling and its candidates ----------

        private void Refresh()
        {
            composing = buffer.Length > 0;
            if (!composing) { box.style.display = DisplayStyle.None; return; }
            Load();
            candidates.Clear();
            page = 0;

            // words and characters the whole spelling matches: whole ones (every syllable spelt) first
            var whole = new List<(Entry e, bool all)>();
            foreach (var e in entries)
                if (Matches(e.syl, 0, 0, out int touched)) whole.Add((e, touched == e.syl.Length));
            foreach (var (e, _) in whole.OrderBy(w => w.all ? 0 : 1).ThenByDescending(w => w.e.weight).ThenBy(w => w.e.text.Length).Take(MaxCandidates))
                candidates.Add(new Candidate { text = e.text, letters = buffer.Length });

            // then the characters of the first syllable, the longest first, to spell a word not listed
            for (int n = Mathf.Min(6, buffer.Length - 1); n >= 1; n--)
                if (chars.TryGetValue(buffer[..n], out var some))
                    foreach (var e in some.Take(MaxCandidates / 3))
                        if (!candidates.Any(c => c.text == e.text && c.letters == buffer.Length)) candidates.Add(new Candidate { text = e.text, letters = n });
            Show();
        }

        // The spelling from letter `at` on is spelt by syllables from `si` on, each by a beginning of
        // it (full pinyin, initials or a mix); `touched`: how many syllables it reached
        private bool Matches(string[] syl, int si, int at, out int touched)
        {
            touched = si;
            if (at == buffer.Length) return true;
            if (si == syl.Length) return false;
            var s = syl[si];
            for (int k = Mathf.Min(s.Length, buffer.Length - at); k >= 1; k--)
                if (string.CompareOrdinal(buffer, at, s, 0, k) == 0 && Matches(syl, si + 1, at + k, out touched)) return true;
            return false;
        }

        private void Show()
        {
            list.Clear();
            int pages = Mathf.Max(1, (candidates.Count + PerPage - 1) / PerPage);
            spelling.text = candidates.Count == 0 ? buffer : pages > 1 ? $"{buffer}   {page + 1}/{pages}" : buffer;
            for (int i = 0; i < PerPage && page * PerPage + i < candidates.Count; i++)
            {
                var c = candidates[page * PerPage + i];
                var item = new Label($"{i + 1} {c.text}") { pickingMode = PickingMode.Ignore }.WithClass("pinyin-item");
                if (i == 0) item.AddToClassList("pinyin-item-first");
                list.Add(item);
            }
            box.style.display = DisplayStyle.Flex;
            box.BringToFront();
            Place();
        }

        private void Turn(int by)
        {
            int pages = (candidates.Count + PerPage - 1) / PerPage;
            if (pages <= 1) return;
            page = Mathf.Clamp(page + by, 0, pages - 1);
            Show();
        }

        private void Pick(int i)
        {
            if (i < 0 || i >= candidates.Count) return;
            var c = candidates[i];
            buffer = buffer[c.letters..];
            Insert(c.text);
            Refresh();
        }

        private void Put(string text)
        {
            buffer = "";
            Insert(text);
            Refresh();
        }

        private void Clear()
        {
            buffer = "";
            candidates.Clear();
            composing = false;
            if (box != null) box.style.display = DisplayStyle.None;
        }

        // Into the text box at its cursor, over what is selected
        private void Insert(string text)
        {
            if (field == null || string.IsNullOrEmpty(text)) return;
            var value = field.value ?? "";
            int a = Mathf.Clamp(Mathf.Min(field.textSelection.cursorIndex, field.textSelection.selectIndex), 0, value.Length);
            int b = Mathf.Clamp(Mathf.Max(field.textSelection.cursorIndex, field.textSelection.selectIndex), 0, value.Length);
            value = value[..a] + text + value[b..];
            if (field.maxLength > 0 && value.Length > field.maxLength) return;
            field.value = value;
            field.SelectRange(a + text.Length, a + text.Length);
        }

        // Under the text box (above it near the bottom), inside the screen
        private void Place()
        {
            if (field == null) return;
            var r = field.worldBound;
            var screen = root.worldBound;
            float w = box.resolvedStyle.width, h = box.resolvedStyle.height;
            float x = Mathf.Clamp(r.xMin, 0, Mathf.Max(0, screen.width - (float.IsNaN(w) ? 0 : w)));
            float y = r.yMax + 4;
            if (!float.IsNaN(h) && y + h > screen.height) y = r.yMin - h - 4;
            box.style.left = x;
            box.style.top = y;
        }

        // 中 or 英 at the text box's right end while a Chinese input method is on
        private void ShowMode()
        {
            if (mode == null) return;
            bool show = field != null && Input.imeIsSelected;
            mode.style.display = show ? DisplayStyle.Flex : DisplayStyle.None;
            if (!show) return;
            mode.text = chinese ? "中" : "英";
            mode.BringToFront();
            var r = field.worldBound;
            mode.style.left = r.xMax - 26;
            mode.style.top = r.yMin + (r.height - 22) / 2;
        }

        private static void Load()
        {
            if (entries != null) return;
            entries = new List<Entry>();
            chars = new Dictionary<string, List<Entry>>();
            var asset = Resources.Load<TextAsset>("Data/pinyin");
            if (asset == null) { Debug.LogError("[PinyinInput] Missing Resources/Data/pinyin.txt"); return; }
            foreach (var line in asset.text.Split('\n'))
            {
                var parts = line.Split('\t');
                if (parts.Length < 3 || !int.TryParse(parts[2], out int weight)) continue;
                var e = new Entry { syl = parts[0].Split(' '), text = parts[1], weight = weight };
                entries.Add(e);
                if (e.syl.Length == 1)
                {
                    if (!chars.TryGetValue(e.syl[0], out var l)) chars[e.syl[0]] = l = new List<Entry>();
                    l.Add(e);
                }
            }
            foreach (var l in chars.Values) l.Sort((p, q) => q.weight.CompareTo(p.weight));
        }
    }
}
