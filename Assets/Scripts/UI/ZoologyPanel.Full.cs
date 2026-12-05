using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // The Evolution Tree's toolbar and the classification it draws on. The search box at the top
    // right finds species by common or scientific name in any language, or by a group they are in
    // (Evolution/Taxonomy: "Arthropoda", 哺乳纲...), listed in a column; clicking one focuses the tree
    // on it. Zoom with the buttons or Ctrl/Cmd + wheel; Fit puts the whole view on screen. The
    // focus's descendants are grouped under the first group of the classification they differ in
    // (GroupByTaxon), the only place the groups show.
    public partial class ZoologyPanel
    {
        private const int MaxSearchResults = 60;
        private const float MinZoom = 0.1f, MaxZoom = 1.5f;

        private VisualElement zoomBar;
        private TextField search;
        private string query = "";
        private float zoom = 1f;

        // ---------- Toolbar: search, zoom ----------

        private void SetUpZoom()
        {
            if (scroll == null) return;
            zoomBar = new VisualElement().WithClass("zoology-zoom");
            search = new TextField { maxLength = 60 }.WithClass("zoology-search");
            search.textEdition.placeholder = Loc.T("Search species or groups…");
            search.RegisterValueChangedCallback(e =>
            {
                query = (e.newValue ?? "").Trim();
                Build();
                Refresh();
                scroll.schedule.Execute(query.Length > 0 ? () => scroll.scrollOffset = Vector2.zero : ScrollToFocus).StartingIn(50);
            });
            zoomBar.Add(search);
            Button Tool(string text, string hint, System.Action click)
            {
                var b = new Button(click) { text = text }.WithClass("zoology-zoom-button");
                Hint(b, () => Loc.T(hint));
                zoomBar.Add(b);
                return b;
            }
            Tool("−", "Zoom out", () => Zoom(zoom / 1.25f, Centre));
            Tool("+", "Zoom in", () => Zoom(zoom * 1.25f, Centre));
            Tool(Loc.T("Fit"), "The whole tree on screen", Fit);
            scroll.parent.Add(zoomBar);
            // Ctrl/Cmd + wheel zooms round the pointer (the plain wheel still scrolls)
            scroll.RegisterCallback<WheelEvent>(e =>
            {
                if (!(e.ctrlKey || e.commandKey)) return;
                var pivot = e.mousePosition - scroll.contentViewport.worldBound.position;
                Zoom(zoom * (e.delta.y > 0 ? 1f / 1.15f : 1.15f), pivot);
                e.StopPropagation();
            }, TrickleDown.TrickleDown);
        }

        private void ClearSearch()
        {
            query = "";
            search?.SetValueWithoutNotify("");
        }

        private Vector2 Centre => scroll.contentViewport.layout.size * 0.5f;

        // To `to`, keeping the point under `pivot` (in the viewport) where it is
        private void Zoom(float to, Vector2 pivot)
        {
            to = Mathf.Clamp(to, MinZoom, MaxZoom);
            if (layer == null || Mathf.Approximately(to, zoom)) return;
            var point = (scroll.scrollOffset + pivot) / zoom;
            zoom = to;
            ApplyZoom();
            scroll.schedule.Execute(() => scroll.scrollOffset = point * zoom - pivot);
        }

        private void Fit()
        {
            var view = scroll.contentViewport.layout.size;
            if (layerSize.x <= 0f || float.IsNaN(view.x)) return;
            zoom = Mathf.Clamp(Mathf.Min(view.x / layerSize.x, view.y / layerSize.y), MinZoom, MaxZoom);
            ApplyZoom();
            scroll.schedule.Execute(() => scroll.scrollOffset = Vector2.zero);
        }

        private void ApplyZoom()
        {
            if (layer == null) return;
            layer.style.scale = new Scale(new Vector3(zoom, zoom, 1f));
            canvas.style.width  = layerSize.x * zoom;
            canvas.style.height = layerSize.y * zoom;
        }

        // The focus in the middle of the view (the founders, when there is none)
        private void ScrollToFocus()
        {
            if (scroll == null) return;
            var n = focus != null && nodes.TryGetValue(focus, out var f) ? f : null;
            if (n == null) { scroll.scrollOffset = Vector2.zero; return; }
            var target = (n.position + new Vector2(NodeWidth, NodeHeight) * 0.5f) * zoom - Centre;
            scroll.scrollOffset = new Vector2(Mathf.Max(0f, target.x), Mathf.Max(0f, target.y));
        }

        // ---------- Search ----------

        private static bool Matches(string text, string q) =>
            !string.IsNullOrEmpty(text) && text.IndexOf(q, System.StringComparison.OrdinalIgnoreCase) >= 0;

        private static bool SpeciesMatches(SpeciesDefinition def, string q) =>
            Matches(Loc.T(def.commonName), q) || Matches(def.commonName, q) || Matches(def.scientificName, q) || Matches(def.id, q)
            || Taxonomy.LineageOf(def).Any(n => Matches(n, q) || Matches(Loc.T(n), q));

        // What matches, oldest first, in one column
        private void BuildSearch()
        {
            var found = GameDataLoader.Species.Where(d => d != null && SpeciesMatches(d, query))
                                      .OrderBy(d => AgeIndex(d.id)).ThenBy(d => Loc.T(d.commonName)).Take(MaxSearchResults);
            float row = 0f;
            foreach (var def in found) Add(def.id, 0, row++);
        }

        // ---------- The groups of the classification ----------

        // Species side by side, grouped under the first group of the classification in which they
        // differ (their phylum, class, order...), oldest group first; a heading only where they fall
        // into more than one group
        private static List<(string heading, List<string> ids)> GroupByTaxon(List<string> ids)
        {
            var paths = ids.ToDictionary(id => id, id => Taxonomy.LineageOf(GameDataLoader.GetSpecies(id)));
            if (ids.Count < 2) return new List<(string, List<string>)> { (null, ids) };
            int depth = 0;
            while (paths.Values.All(p => p.Count > depth) && paths.Values.Select(p => p[depth]).Distinct().Count() == 1) depth++;
            string Key(string id) => paths[id].Count > depth ? paths[id][depth] : paths[id][^1];
            var groups = ids.GroupBy(Key).ToList();
            if (groups.Count < 2) return new List<(string, List<string>)> { (null, ids) };
            return groups.OrderBy(g => g.Min(AgeIndex)).ThenBy(g => Loc.T(g.Key))
                         .Select(g => (Loc.T(g.Key), g.ToList())).ToList(); // the name alone: 环节动物门 already says it is a phylum
        }

        private static void Portrait(VisualElement pic, SpeciesDefinition face)
        {
            switch (SpeciesPortraits.Get(face))
            {
                case RenderTexture rt: pic.style.backgroundImage = Background.FromRenderTexture(rt); break;
                case Texture2D tex:    pic.style.backgroundImage = new StyleBackground(tex); break;
            }
        }

        // a card's left edge: the period it first appears in
        private static readonly Color[] PeriodColors = Enumerable.Range(0, 13)
            .Select(i => Color.HSVToRGB(Mathf.Repeat(0.62f - i * 0.065f, 1f), 0.55f, 0.95f)).ToArray();
    }
}
