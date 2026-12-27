using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // Keeps every text on screen inside its box, whatever the language or the length: a few times a
    // second it looks over the shown text (labels, buttons …) and
    //   - a one-line text longer than its box (and not meant to end in "…") wraps instead;
    //   - a text with more lines than its box has room for makes the box grow, and if that box is
    //     held in by the one round it, that one grows too, and so on up (never smaller than it was,
    //     never past a scroll view, which scrolls instead, or a box placed on its own);
    //   - a text wider than the box round it may shrink and wrap.
    // Each text is measured again only when its words or its size change.
    public class TextFit : MonoBehaviour
    {
        private const float Interval = 0.2f, Slack = 1.5f;

        private struct Seen { public string text; public float w, h; }

        private VisualElement root;
        private float next;
        private readonly Dictionary<TextElement, Seen> seen = new();
        private readonly HashSet<VisualElement> grown = new();
        private readonly List<TextElement> shown = new();
        private int sweeps;

        public void Init(VisualElement menusRoot) => root = menusRoot;

        private void LateUpdate()
        {
            if (root?.panel == null || Time.unscaledTime < next) return;
            next = Time.unscaledTime + Interval;

            shown.Clear();
            Collect(root.panel.visualTree);
            foreach (var t in shown) Check(t);

            if (++sweeps % 50 == 0) // forget the ones gone from the screen for good
            {
                var gone = new List<TextElement>();
                foreach (var t in seen.Keys) if (t.panel == null) gone.Add(t);
                foreach (var t in gone) seen.Remove(t);
                grown.RemoveWhere(v => v.panel == null);
            }
        }

        // The text elements shown: not under anything hidden, not a text box's own (that scrolls)
        private void Collect(VisualElement v)
        {
            var s = v.resolvedStyle;
            if (s.display == DisplayStyle.None || s.visibility == Visibility.Hidden) return;
            if (v.ClassListContains(TextField.ussClassName) || v is TextInputBaseField<string>) return;
            if (v is TextElement t && !string.IsNullOrEmpty(t.text)) shown.Add(t);
            for (int i = 0; i < v.hierarchy.childCount; i++) Collect(v.hierarchy[i]);
        }

        private void Check(TextElement t)
        {
            var box = t.contentRect;
            if (float.IsNaN(box.width) || box.width <= 0f) return;
            var s = t.resolvedStyle;
            bool ellipsis = s.textOverflow == TextOverflow.Ellipsis; // cut short with "…" on purpose

            if (!seen.TryGetValue(t, out var was) || was.text != t.text || !Mathf.Approximately(was.w, box.width) || !Mathf.Approximately(was.h, box.height))
            {
                seen[t] = new Seen { text = t.text, w = box.width, h = box.height };
                if (!ellipsis)
                {
                    if (s.whiteSpace == WhiteSpace.NoWrap)
                    {
                        var line = t.MeasureTextSize(t.text, 0, VisualElement.MeasureMode.Undefined, 0, VisualElement.MeasureMode.Undefined);
                        if (line.x > box.width + Slack) { t.style.whiteSpace = WhiteSpace.Normal; Note(t, "wraps"); return; } // measured again once laid out
                    }
                    else
                    {
                        var need = t.MeasureTextSize(t.text, box.width, VisualElement.MeasureMode.Exactly, 0, VisualElement.MeasureMode.Undefined);
                        if (need.y > box.height + Slack) { Grow(t); return; }
                    }
                }
            }
            if (!ellipsis) Contain(t);
        }

        // The text held inside the boxes round it, up to a scroll view or a box placed on its own
        private void Contain(TextElement t)
        {
            VisualElement child = t;
            var r = t.layout; // in its parent's space, walked up by the layouts (not the transforms: a sliding panel isn't overflowing)
            for (var p = t.hierarchy.parent; p != null && p != root && p.hierarchy.parent != null; p = p.hierarchy.parent)
            {
                if (child.resolvedStyle.position == Position.Absolute) return; // placed on its own
                if (p.ClassListContains(ScrollView.contentUssClassName) || p.ClassListContains(ScrollView.viewportUssClassName)) return;
                var inner = p.layout;
                if (float.IsNaN(inner.height) || float.IsNaN(r.yMax)) return;
                if (r.yMax > inner.height + Slack && r.height > 0f)
                {
                    Grow(p);
                    return;
                }
                if (child == t && r.xMax > inner.width + Slack && !grown.Contains(t))
                {
                    grown.Add(t);
                    t.style.whiteSpace = WhiteSpace.Normal;
                    t.style.flexShrink = 1;
                    t.style.minWidth = 0;
                    t.style.maxWidth = Length.Percent(100);
                    Note(t, "shrinks");
                    return;
                }
                r.position += inner.position;
                child = p;
            }
        }

        // Taller as the text needs: its own height (and the cap on it) let go, kept at least as tall as it was
        private void Grow(VisualElement v)
        {
            if (!grown.Add(v) && v.style.height.keyword == StyleKeyword.Auto) return;
            float h = v.layout.height;
            v.style.height = StyleKeyword.Auto;
            v.style.maxHeight = StyleKeyword.None;
            v.style.flexShrink = 0;
            if (!float.IsNaN(h) && h > 0f) v.style.minHeight = Mathf.Max(h, v.resolvedStyle.minHeight.value);
            if (v is TextElement t) t.style.whiteSpace = WhiteSpace.Normal;
            Note(v, "grows");
        }

        [System.Diagnostics.Conditional("UNITY_EDITOR"), System.Diagnostics.Conditional("DEVELOPMENT_BUILD")]
        private static void Note(VisualElement v, string what)
        {
            var path = "";
            int n = 0;
            for (var p = v; p != null && n < 4; p = p.hierarchy.parent, n++)
                path = (string.IsNullOrEmpty(p.name) ? FirstClass(p) : "#" + p.name) + (path.Length > 0 ? " > " + path : "");
            Debug.Log($"[TextFit] {what}: {path}" + (v is TextElement t ? $" \"{(t.text.Length > 40 ? t.text[..40] + "…" : t.text)}\"" : ""));
        }

        private static string FirstClass(VisualElement v)
        {
            foreach (var c in v.GetClasses()) return "." + c;
            return v.GetType().Name;
        }
    }
}
