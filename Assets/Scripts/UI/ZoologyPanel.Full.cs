using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // The Evolution Tree's first tab: the whole tree at once, every species as a small chip, so the
    // player can look over all of it and pick the part they want to see. Laid out left to right,
    // one column per generation, each species level with the first species that comes from it. A chip's left edge is coloured by the period it first appears in; your species are
    // green, those you can evolve into gold, the key species (the first of each major group,
    // EvolutionData.IsKeySpecies) in bold, and those died out by now faded, unless they can be
    // brought back (Reappear, outlined). Pointing at a chip says what it is; clicking it opens
    // the branch view from it (Back returns here). Zoom with the buttons at the top right or
    // Ctrl/Cmd + wheel; "Yours" scrolls to your species.
    public partial class ZoologyPanel
    {
        private const float FullColumn = 236f, FullRow = 30f, FullWidth = 204f, FullHeight = 24f;
        private const float MinZoom = 0.1f, MaxZoom = 1.5f;

        private sealed class Chip
        {
            public string id;
            public int depth;
            public float row;
            public Vector2 position;
            public VisualElement view;
        }

        private readonly Dictionary<string, Chip> fullNodes = new();
        private readonly List<(Chip from, Chip to, EvolutionLink link)> fullEdges = new();
        private VisualElement fullLayer, zoomBar;
        private Vector2 fullSize;
        private float zoom = 1f;

        private static readonly Color[] PeriodColors = Enumerable.Range(0, 13)
            .Select(i => Color.HSVToRGB(Mathf.Repeat(0.62f - i * 0.065f, 1f), 0.55f, 0.95f)).ToArray();

        // The whole tree, from the tab
        private void ShowFull()
        {
            history.Clear();
            full = true;
            context = null;
            Build();
            Refresh();
            overlay.schedule.Execute(ScrollToYours).StartingIn(50); // once laid out
        }

        // ---------- Zoom ----------

        private void SetUpZoom()
        {
            if (scroll == null) return;
            zoomBar = new VisualElement().WithClass("zoology-zoom");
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
            Tool(Loc.T("Yours"), "Scroll to your species", ScrollToYours);
            zoomBar.Add(new Label(Loc.T("Click a species to open its branch · Ctrl + wheel to zoom")) { pickingMode = PickingMode.Ignore }.WithClass("zoology-zoom-hint"));
            scroll.parent.Add(zoomBar);
            zoomBar.AddToClassList("hidden");
            // Ctrl/Cmd + wheel zooms round the pointer (the plain wheel still scrolls)
            scroll.RegisterCallback<WheelEvent>(e =>
            {
                if (!full || !(e.ctrlKey || e.commandKey)) return;
                var pivot = e.mousePosition - scroll.contentViewport.worldBound.position;
                Zoom(zoom * (e.delta.y > 0 ? 1f / 1.15f : 1.15f), pivot);
                e.StopPropagation();
            }, TrickleDown.TrickleDown);
        }

        private Vector2 Centre => scroll.contentViewport.layout.size * 0.5f;

        private void ShowZoom(bool on) => zoomBar?.EnableInClassList("hidden", !on);

        // To `to`, keeping the point under `pivot` (in the viewport) where it is
        private void Zoom(float to, Vector2 pivot)
        {
            to = Mathf.Clamp(to, MinZoom, MaxZoom);
            if (fullLayer == null || Mathf.Approximately(to, zoom)) return;
            var point = (scroll.scrollOffset + pivot) / zoom;
            zoom = to;
            ApplyZoom();
            scroll.schedule.Execute(() => scroll.scrollOffset = point * zoom - pivot);
        }

        private void Fit()
        {
            var view = scroll.contentViewport.layout.size;
            if (fullSize.x <= 0f || float.IsNaN(view.x)) return;
            zoom = Mathf.Clamp(Mathf.Min(view.x / fullSize.x, view.y / fullSize.y), MinZoom, MaxZoom);
            ApplyZoom();
            scroll.schedule.Execute(() => scroll.scrollOffset = Vector2.zero);
        }

        private void ApplyZoom()
        {
            if (fullLayer == null) return;
            fullLayer.style.scale = new Scale(new Vector3(zoom, zoom, 1f));
            canvas.style.width  = fullSize.x * zoom;
            canvas.style.height = fullSize.y * zoom;
        }

        // Centres the view on your first species (the one whose tab was last open, if yours)
        private void ScrollToYours()
        {
            if (!full || Evolution == null) return;
            var id = Evolution.HumanSpecies.OrderBy(s => s == Evolution.FocusSpecies ? 0 : 1).FirstOrDefault(fullNodes.ContainsKey);
            if (id == null) return;
            var c = fullNodes[id];
            var target = (c.position + new Vector2(FullWidth, FullHeight) * 0.5f) * zoom - Centre;
            scroll.scrollOffset = new Vector2(Mathf.Max(0f, target.x), Mathf.Max(0f, target.y));
        }

        // ---------- Layout ----------

        private void BuildFull()
        {
            fullNodes.Clear();
            fullEdges.Clear();
            nodes.Clear(); // the branch view's cards are gone
            edges.Clear();

            var species = GameDataLoader.Species.Where(d => d != null).ToDictionary(d => d.id);
            var children = new Dictionary<string, List<EvolutionLink>>();
            var hasParent = new HashSet<string>();
            foreach (var l in EvolutionData.Links)
            {
                if (!species.ContainsKey(l.from) || !species.ContainsKey(l.to) || l.from == l.to) continue;
                if (!children.TryGetValue(l.from, out var list)) children[l.from] = list = new List<EvolutionLink>();
                list.Add(l);
                hasParent.Add(l.to);
            }
            foreach (var list in children.Values) list.Sort((a, b) => AgeIndex(a.to).CompareTo(AgeIndex(b.to)));

            // leaves take the next row, each species sits level with its first child (centring it on
            // hundreds of descendants would leave it alone in a sea of empty rows), and a lineage
            // keeps a small gap from its neighbours
            float next = 0f;
            bool lastWasLineage = false;
            void Place(string id, int depth)
            {
                if (fullNodes.ContainsKey(id)) return;
                var chip = new Chip { id = id, depth = depth };
                fullNodes[id] = chip;
                var kids = children.TryGetValue(id, out var k) ? k.Where(l => !fullNodes.ContainsKey(l.to)).ToList() : new List<EvolutionLink>();
                if (kids.Count == 0)
                {
                    if (lastWasLineage) next += LineageGap;
                    chip.row = next++;
                    lastWasLineage = false;
                    return;
                }
                if (next > 0f) next += LineageGap;
                foreach (var l in kids) Place(l.to, depth + 1);
                foreach (var l in kids) fullEdges.Add((chip, fullNodes[l.to], l));
                chip.row = fullNodes[kids[0].to].row; // level with its first child, so a lineage reads like an outline
                lastWasLineage = true;
            }
            foreach (var root in species.Keys.Where(id => !hasParent.Contains(id) && children.ContainsKey(id)).OrderBy(AgeIndex))
                Place(root, 0);

            int maxDepth = fullNodes.Values.Select(c => c.depth).DefaultIfEmpty(0).Max();
            float rows = fullNodes.Values.Select(c => c.row).DefaultIfEmpty(0f).Max();
            fullSize = new Vector2(Padding * 2 + maxDepth * FullColumn + FullWidth, Padding * 2 + rows * FullRow + FullHeight);

            fullLayer = new VisualElement().WithClass("zoology-full");
            fullLayer.style.position = Position.Absolute;
            fullLayer.style.width  = fullSize.x;
            fullLayer.style.height = fullSize.y;
            fullLayer.style.transformOrigin = new TransformOrigin(0, 0);
            canvas.Add(fullLayer);
            ApplyZoom();

            lines = new VisualElement { pickingMode = PickingMode.Ignore };
            lines.AddToClassList("tree-lines");
            lines.generateVisualContent += DrawFullLines;
            fullLayer.Add(lines);

            foreach (var chip in fullNodes.Values)
            {
                chip.position = new Vector2(Padding + chip.depth * FullColumn, Padding + chip.row * FullRow);
                var def = species[chip.id];
                var view = new VisualElement().WithClass("zoology-mini");
                view.style.left = chip.position.x;
                view.style.top  = chip.position.y;
                view.style.borderLeftColor = PeriodColors[Mathf.Clamp(AgeIndex(chip.id), 0, PeriodColors.Length - 1)];
                view.Add(new Label(Loc.T(def.commonName)) { pickingMode = PickingMode.Ignore }.WithClass("zoology-mini-name"));
                view.EnableInClassList("key", EvolutionData.IsKeySpecies(chip.id));
                var id = chip.id;
                Hint(view, () => ChipTip(id));
                view.RegisterCallback<ClickEvent>(_ => { tip.AddToClassList("hidden"); Show(new List<string> { id }, null); });
                fullLayer.Add(view);
                chip.view = view;
            }
        }

        private void DrawFullLines(MeshGenerationContext ctx)
        {
            var p = ctx.painter2D;
            p.lineWidth = 2f;
            p.lineCap   = LineCap.Round;
            foreach (var (a, b, link) in fullEdges.OrderBy(e => Evolution.HasEvolved(e.link) ? 1 : 0))
            {
                var from = a.position + new Vector2(FullWidth, FullHeight * 0.5f);
                var to   = b.position + new Vector2(0f, FullHeight * 0.5f);
                p.strokeColor = Evolution.HasEvolved(link) ? LineUsed : LineOther;
                float trunk = from.x + (to.x - from.x) * 0.5f;
                p.BeginPath();
                p.MoveTo(from);
                if (Mathf.Abs(to.y - from.y) < 1f) p.LineTo(to);
                else
                {
                    p.LineTo(new Vector2(trunk, from.y));
                    p.LineTo(new Vector2(trunk, to.y));
                    p.LineTo(to);
                }
                p.Stroke();
            }
        }

        private void RefreshFull(HashSet<string> owned)
        {
            // the species some copy of yours can evolve into now (only links out of your species can be)
            var ready = new HashSet<string>(EvolutionData.Links.Where(l => owned.Contains(l.from) && ReadyFor(l) != null).Select(l => l.to));
            foreach (var chip in fullNodes.Values)
            {
                var id = chip.id;
                bool mine = owned.Contains(id);
                chip.view.EnableInClassList("owned", mine);
                chip.view.EnableInClassList("ready", !mine && ready.Contains(id));
                bool extinct = EvolutionManager.IsExtinct(GameDataLoader.GetSpecies(id));
                bool reappear = !mine && Evolution.CanReappear(id);
                chip.view.EnableInClassList("reappear", reappear);
                chip.view.EnableInClassList("extinct", extinct && !mine && !reappear);
            }
            lines?.MarkDirtyRepaint();
        }

        // What it is, when it lived, and what you can do with it
        private string ChipTip(string id)
        {
            var def = GameDataLoader.GetSpecies(id);
            if (def == null) return "";
            var span = string.IsNullOrEmpty(def.lastAge) ? Loc.F("{0} – today", Loc.T(def.firstAge))
                     : def.firstAge == def.lastAge ? Loc.T(def.firstAge) : $"{Loc.T(def.firstAge)} – {Loc.T(def.lastAge)}";
            var lines = new List<string> { $"{Loc.T(def.commonName)}  ·  {def.scientificName}", $"{Loc.T(def.group)}  ·  {span}" };
            if (EvolutionData.IsKeySpecies(id)) lines.Add(Loc.F("A key species of the tree: the first of the {0}.", Loc.T(EvolutionData.KeyClade(id))));
            if (Evolution.HumanOwns(id)) lines.Add(Loc.T("Yours"));
            else if (Evolution.CanReappear(id)) lines.Add(Loc.F("Can reappear for {0} EP", Evolution.ReappearCost(id)));
            else if (EvolutionManager.IsExtinct(def)) lines.Add(Loc.F("Died out in the {0}", Loc.T(def.lastAge)));
            lines.Add("");
            lines.Add(Loc.T("Click to open its branch"));
            return string.Join("\n", lines);
        }
    }
}
