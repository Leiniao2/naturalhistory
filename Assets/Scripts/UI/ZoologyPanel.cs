using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // The evolution tree (evolution.json), seen from one species at a time, since the whole tree has
    // far too many species for one view. The view is centred on a species (the focus): the species
    // it evolved from is left of it, faded, and what it can evolve into is the column on its right;
    // nothing else is shown. Every card's parent is a species. Clicking any card focuses the view on
    // it: the ancestor, and its own ancestor and descendants come into view; a descendant, and its
    // branch opens while the others close. So the whole tree can be walked a step at a time from any
    // species. Only the focus shows the groups of the
    // classification (Evolution/Taxonomy): its descendants are grouped under the phylum, class,
    // order... they branch into, and its card names the groups it is in. Back, at the top left,
    // returns to the page shown before (a tree, the group tiles, another tab), one at a time.
    //
    // The first tab, All species, opens on a tile for each major group of animals (ZoologyPanel.Groups,
    // Evolution/TreeGroups); a tile opens the tree on that group's first species, and from there the
    // tree is walked as from anywhere. The three founding protists (TerritoryManager.Starters) stand
    // beside each other while one of them or what one became directly is in focus. A tab per
    // species of yours along the top focuses on that one.
    //
    // Each card has icon buttons in a row on its right (UiIcons), in two slots. The first holds
    // Reappear on a species you can bring back (once yours and all lost, or a key species of the
    // tree: EvolutionManager.Reappear), else Evolve on a
    // species you don't have (into it, along the step from the species before it), lit when it can
    // be done and grey when not, pointing at it listing what the step needs (ticked off for your
    // copies) and grants. The second is the Encyclopedia (its painting and description).
    // Opened from the HUD (browse) or from a selected animal's Evolve button: then that copy is the
    // one that evolves.
    public partial class ZoologyPanel
    {
        private const float ColumnWidth = 480f; // wide enough for long names and the card's buttons
        private const float RowHeight   = 128f;
        private const float Padding     = 24f;
        private const float Toolbar     = 48f;   // room at the top for the search and zoom bar
        private const float NodeWidth   = 430f;  // .zoology-node in the USS
        private const float NodeHeight  = 108f;
        private const float HeaderGap   = 0.32f; // rows above each group of descendants, for its heading
        private const float ForkRadius  = 10f;   // rounded corners of the fork lines

        private static readonly Color LineReady   = new(0.95f, 0.80f, 0.35f);
        private static readonly Color LineUsed    = new(0.45f, 0.75f, 0.45f);
        private static readonly Color LineOther   = new(0.36f, 0.40f, 0.36f);

        // One card of the current view
        private sealed class Node
        {
            public string key, species;
            public bool ancestor;    // on the chain before the focus (or a founder beside it)
            public int column;
            public float row;
            public int more;         // descendants not shown
            public VisualElement view;
            public Vector2 position;
            public EvolutionLink link;       // the step into it shown on the left (null for a root)
            public Button evolve, reappear;
        }

        private readonly VisualElement overlay, canvas;
        private readonly ScrollView scroll;
        private bool full; // the All species tab: the group tiles, then the trees opened from them
        private readonly Label subtitle, tip;
        private readonly Label speciesCap; // over the species tabs: your species and the most you may hold
        private readonly SpeciesTabs speciesTabs;
        private readonly Button backButton;
        private readonly Dictionary<string, Node> nodes = new();
        private readonly List<(string from, string to, EvolutionLink link)> edges = new();
        // every page shown before this one, for the session: tabs, tiles and trees, across closing
        // and opening the panel; Back (top left) goes back through them one at a time
        private readonly Stack<(string focus, bool full)> history = new();
        private bool shown; // a page has been shown (so there is one to go back to)
        private string focus; // the species the view is centred on (null: the group tiles of All species)
        private VisualElement layer, lines; // the cards and their lines, scaled by the zoom
        private Vector2 layerSize;
        private OwnedCopy context; // the copy that evolves (from a selected animal), or null

        public event Action<string> Message;
        public event Action<string> OpenEncyclopedia; // a species' entry

        public bool IsOpen => !overlay.ClassListContains("hidden");
        private static EvolutionManager Evolution => EvolutionManager.Instance;

        public ZoologyPanel(VisualElement root)
        {
            overlay          = root.Q("zoology-overlay");
            canvas           = root.Q("zoology-canvas");
            subtitle         = root.Q<Label>("zoology-subtitle");
            tip              = root.Q<Label>("zoology-tip");
            backButton       = root.Q<Button>("zoology-back-button");
            backButton.clicked += Back;
            root.Q<Button>("zoology-close-button").clicked += Close;
            overlay.schedule.Execute(Pulse).Every(33); // the glow round Evolve buttons that can be used
            scroll = root.Q<ScrollView>("zoology-scroll");
            SetUpZoom();
            FlowGroupsOnResize();
            speciesTabs = new SpeciesTabs(root.Q("zoology-species-tabs"), "All species");
            speciesCap = new Label { pickingMode = PickingMode.Ignore }.WithClass("species-cap");
            root.Q("zoology-species-scroll").Insert(0, speciesCap);
            speciesTabs.Picked += id =>
            {
                if (id == SpeciesTabs.Leading) { ShowFull(); return; }
                Evolution?.Focus(id); // the Functions / Behaviors trees follow
                context = null;
                StartFrom(id);
            };
        }

        // start: the species to start from (e.g. from the Encyclopedia), else the copy's or yours
        public void Open(OwnedCopy copy = null, string start = null)
        {
            if (Evolution == null) return;
            context = copy;
            overlay.RemoveFromClassList("hidden");
            var id = start ?? copy?.species ?? Evolution.FocusSpecies ?? Evolution.HumanSpecies.FirstOrDefault() ?? focus;
            if (id == null) ShowFull();
            else StartFrom(id);
        }

        // A species' own tree (its tab, a selected animal, the Encyclopedia)
        private void StartFrom(string id) => Navigate(id, false);

        // The All species tab: its group tiles
        private void ShowFull()
        {
            context = null;
            Navigate(null, true);
        }

        // To another page, the one shown now kept for Back
        private void Navigate(string id, bool inFull)
        {
            if (shown && (id != focus || inFull != full)) history.Push((focus, full));
            Go(id, inFull);
        }

        public void Close()
        {
            overlay.AddToClassList("hidden");
            tip.AddToClassList("hidden");
            context = null;
        }

        // Focus on another species (a clicked card), keeping the way back
        private void Show(string id)
        {
            if (id == null || (id == focus && query.Length == 0)) return;
            Navigate(id, full);
        }

        private void Back()
        {
            if (history.Count == 0) return;
            var (id, wasFull) = history.Pop();
            Go(id, wasFull);
        }

        private void Go(string id, bool inFull)
        {
            focus = id;
            full = inFull;
            shown = true;
            ClearSearch();
            Build();
            Refresh();
            overlay.schedule.Execute(ScrollToFocus).StartingIn(50); // once laid out
        }

        // ---------- The tree around the focus ----------

        // The species a species evolved from (one of yours first, where it has more than one)
        private static string Parent(string id) =>
            EvolutionData.To(id).Select(l => l.from).Where(p => GameDataLoader.GetSpecies(p) != null)
                        .OrderByDescending(p => Evolution != null && Evolution.HumanOwns(p)).FirstOrDefault();

        private static List<string> Children(string id) =>
            EvolutionData.From(id).Select(l => l.to).Distinct().Where(c => GameDataLoader.GetSpecies(c) != null)
                        .OrderBy(AgeIndex).ThenBy(c => Loc.T(GameDataLoader.GetSpecies(c).commonName)).ToList();

        // How many species descend from this one
        private static int CountFrom(string id)
        {
            var seen = new HashSet<string>();
            var todo = new Stack<string>(new[] { id });
            while (todo.Count > 0)
            {
                var s = todo.Pop();
                if (!seen.Add(s)) continue;
                foreach (var l in EvolutionData.From(s)) todo.Push(l.to);
            }
            return seen.Count - 1;
        }

        private static int AgeIndex(string id) =>
            Enum.TryParse(GameDataLoader.GetSpecies(id)?.firstAge, true, out GeologicalAge a) ? (int)a : 0;

        private void Build()
        {
            canvas.Clear();
            nodes.Clear();
            edges.Clear();
            backButton.SetEnabled(history.Count > 0);
            canvas.style.scale = StyleKeyword.Null;
            layer = new VisualElement { pickingMode = PickingMode.Ignore }.WithClass("zoology-full");
            layer.style.position = Position.Absolute;
            layer.style.transformOrigin = new TransformOrigin(0, 0);
            canvas.Add(layer);
            lines = new VisualElement { pickingMode = PickingMode.Ignore };
            lines.AddToClassList("tree-lines");
            lines.generateVisualContent += DrawLines;
            layer.Add(lines);
            if (ShowingGroups) { BuildGroups(); return; }
            var headings = new List<(string text, int column, float row)>();

            if (query.Length > 0) BuildSearch();
            else
            {
                // the focus's descendants in a column, grouped by the groups they branch into; before
                // it, the species it evolved from
                var chain = focus == null ? new List<string>()
                          : Parent(focus) is { } parent ? new List<string> { parent, focus } : new List<string> { focus };
                int focusColumn = Mathf.Max(0, chain.Count - 1);
                float next = 0f;
                var groups = focus != null ? GroupByTaxon(Children(focus)) : new List<(string, List<string>)>();
                foreach (var (heading, ids) in groups)
                {
                    if (heading != null) { headings.Add((heading, focusColumn + 1, next)); next += HeaderGap; }
                    foreach (var id in ids)
                    {
                        var n = Add(id, focusColumn + 1, next++);
                        n.more = CountFrom(id);
                        edges.Add((focus, id, EvolutionData.From(focus).FirstOrDefault(l => l.to == id)));
                    }
                }
                float centre = nodes.Count > 0 ? (nodes.Values.Min(n => n.row) + nodes.Values.Max(n => n.row)) * 0.5f : 0f;

                // the focus and the chain before it, level with the middle of the descendants
                for (int i = 0; i < chain.Count; i++)
                {
                    var n = Add(chain[i], i, centre);
                    n.ancestor = i < chain.Count - 1;
                    if (i > 0) edges.Add((chain[i - 1], chain[i], EvolutionData.From(chain[i - 1]).FirstOrDefault(l => l.to == chain[i])));
                }

                // All species: the founders in the first column, while it is theirs (nothing chosen
                // yet, or a founder or what one became directly in focus), the one in view in line
                var founders = Territory.TerritoryManager.Starters.Where(id => GameDataLoader.GetSpecies(id) != null).ToList();
                int at = chain.Count > 0 ? founders.IndexOf(chain[0]) : 0;
                if (full && at >= 0)
                {
                    for (int i = 0; i < founders.Count; i++)
                    {
                        if (nodes.ContainsKey(founders[i])) continue;
                        float row = centre + (i - at);
                        var n = Add(founders[i], 0, row);
                        n.more = CountFrom(founders[i]);
                        n.ancestor = focus != null;
                    }
                }
            }

            // rows start at the top, under the toolbar
            float top = nodes.Values.Select(n => n.row).Concat(headings.Select(h => h.row)).DefaultIfEmpty(0f).Min();
            foreach (var n in nodes.Values)
                n.position = new Vector2(Padding + n.column * ColumnWidth, Padding + Toolbar + (n.row - top) * RowHeight);
            int columns = nodes.Values.Select(n => n.column).DefaultIfEmpty(0).Max();
            float rows = nodes.Values.Select(n => n.row - top).DefaultIfEmpty(0f).Max();
            layerSize = new Vector2(Padding * 2 + columns * ColumnWidth + NodeWidth, Padding * 2 + Toolbar + rows * RowHeight + NodeHeight);
            layer.style.width  = layerSize.x;
            layer.style.height = layerSize.y;
            ApplyZoom();

            foreach (var (text, column, row) in headings)
            {
                var label = new Label(text) { pickingMode = PickingMode.Ignore }.WithClass("zoology-taxon-header");
                label.style.position = Position.Absolute;
                label.style.left = Padding + column * ColumnWidth;
                label.style.top  = Padding + Toolbar + (row - top) * RowHeight - 4f;
                layer.Add(label);
            }
            if (nodes.Count == 0 && query.Length > 0)
            {
                var none = new Label(Loc.F("Nothing matches \"{0}\"", query)).WithClass("zoology-outline-empty");
                none.style.position = Position.Absolute;
                none.style.left = Padding; none.style.top = Padding + Toolbar;
                layer.Add(none);
            }
            foreach (var node in nodes.Values) layer.Add(node.view = CardFor(node));
        }

        private Node Add(string id, int column, float row)
        {
            var n = new Node { key = id, species = id, column = column, row = row };
            nodes[id] = n;
            return n;
        }

        private VisualElement CardFor(Node node)
        {
            var id = node.species;
            var def = GameDataLoader.GetSpecies(id);
            var view = new VisualElement().WithClass("zoology-node");
            view.style.left = node.position.x;
            view.style.top  = node.position.y;
            view.pickingMode = PickingMode.Position;
            var pic = new VisualElement { pickingMode = PickingMode.Ignore }.WithClass("species-portrait").WithClass("zoology-node-portrait");
            view.Add(pic);
            Portrait(pic, def);
            var text = new VisualElement { pickingMode = PickingMode.Ignore }.WithClass("zoology-node-text");
            view.Add(text);
            text.Add(new Label(Loc.T(def.commonName)) { pickingMode = PickingMode.Ignore }.WithClass("node-name"));
            if (id == focus && query.Length == 0)
            {
                // the groups it is in, from the phylum down
                var groups = Taxonomy.LineageOf(def).Where(n => Taxonomy.IsMainRank(Taxonomy.RankOf(n))).Select(Loc.T).ToList();
                if (groups.Count > 0) text.Add(new Label(string.Join(" › ", groups)) { pickingMode = PickingMode.Ignore }.WithClass("zoology-taxon-via"));
                view.AddToClassList("selected");
            }
            text.Add(new Label { pickingMode = PickingMode.Ignore }.WithClass("node-cost"));
            if (node.more > 0) // its branch goes on: a click opens it
            {
                view.AddToClassList("zoology-more");
                text.Add(new Label(Loc.F("{0} more species ▸", node.more)) { pickingMode = PickingMode.Ignore }.WithClass("node-more"));
            }
            if (node.ancestor) view.AddToClassList("ancestor");
            view.style.borderLeftColor = PeriodColors[Mathf.Clamp(AgeIndex(id), 0, PeriodColors.Length - 1)];
            view.AddToClassList("zoology-species-card");
            view.EnableInClassList("key", EvolutionData.IsKeySpecies(id));
            AddActions(node, view);
            view.RegisterCallback<ClickEvent>(e =>
            {
                if (IsOnButton(e.target as VisualElement, view)) return; // the card's own buttons
                tip.AddToClassList("hidden");
                if (id == focus && query.Length == 0) { if (e.clickCount == 2) OpenEncyclopedia?.Invoke(id); }
                else Show(id); // the tree around this species
            });
            return view;
        }

        private void DrawLines(MeshGenerationContext ctx)
        {
            var p = ctx.painter2D;
            p.lineWidth = 3f;
            p.lineCap   = LineCap.Round;
            foreach (var (fromKey, toKey, link) in edges)
            {
                if (!nodes.TryGetValue(fromKey, out var a) || !nodes.TryGetValue(toKey, out var b)) continue;
                var from = a.position + new Vector2(NodeWidth, NodeHeight * 0.5f);
                var to   = b.position + new Vector2(0f, NodeHeight * 0.5f);
                p.strokeColor = link == null ? LineOther : Evolution.HasEvolved(link) ? LineUsed : ReadyFor(link) != null ? LineReady : LineOther;
                // a fork: out of the origin, along a trunk in the gap between the columns shared by
                // all its descendants, then across into each of them, with rounded corners
                float trunk = from.x + (to.x - from.x) * 0.5f;
                float dy = to.y - from.y;
                p.BeginPath();
                p.MoveTo(from);
                if (Mathf.Abs(dy) < 1f) p.LineTo(to);
                else
                {
                    float r = Mathf.Min(ForkRadius, Mathf.Abs(dy) * 0.5f, (trunk - from.x) * 0.9f);
                    float sy = Mathf.Sign(dy);
                    p.LineTo(new Vector2(trunk - r, from.y));
                    p.ArcTo(new Vector2(trunk, from.y), new Vector2(trunk, from.y + sy * r), r);
                    p.LineTo(new Vector2(trunk, to.y - sy * r));
                    p.ArcTo(new Vector2(trunk, to.y), new Vector2(trunk + r, to.y), r);
                    p.LineTo(to);
                }
                p.Stroke();
            }
        }

        // ---------- State ----------

        // The copy that would evolve along `link` now: the context copy, else any of yours that can
        private OwnedCopy ReadyFor(EvolutionLink link)
        {
            if (context != null) return context.species == link.from && Evolution.CanEvolve(link, context) ? context : null;
            var human = Players.PlayerManager.Instance?.Human;
            return Evolution.CopiesOf(human).FirstOrDefault(c => c.species == link.from && Evolution.CanEvolve(link, c));
        }

        public void Refresh()
        {
            if (!IsOpen || Evolution == null) return;
            var owned = new HashSet<string>(Evolution.HumanSpecies);
            int ready = EvolutionData.Links.Count(l => ReadyFor(l) != null);
            var status = context != null
                ? Loc.F("Evolving one {0}", Loc.T(GameDataLoader.GetSpecies(context.species)?.commonName))
                : Loc.F(ready == 1 ? "{0} of your species  ·  {1} evolution ready" : "{0} of your species  ·  {1} evolutions ready", owned.Count, ready);
            var all = Loc.F("All species: {0}", GameDataLoader.Species.Count(d => d != null));
            var group = full && focus != null ? TreeGroups.Of(focus) : null;
            if (group != null) all += "  ›  " + TreeGroups.Name(group);
            subtitle.text = full ? $"{all}  ·  {status}" : status;
            speciesTabs.Refresh(full ? SpeciesTabs.Leading : focus);
            // over your species' tabs: how many species you may hold at once (EvolutionManager.SpeciesCap:
            // one more each period, more with realm abilities and wonders); evolving into a new one needs room
            var human = Players.PlayerManager.Instance?.Human;
            speciesCap.text = human == null ? "" : Loc.F("Your species: {0} / {1} (the most you can hold at once)", owned.Count, EvolutionManager.SpeciesCap(human.Index));
            speciesCap.EnableInClassList("species-cap-full", human != null && owned.Count >= EvolutionManager.SpeciesCap(human.Index));

            foreach (var node in nodes.Values)
            {
                var id = node.species;
                bool mine = owned.Contains(id);
                bool canBecome = !mine && EvolutionData.To(id).Any(l => ReadyFor(l) != null);
                bool reappear = !mine && Evolution.CanReappear(id);
                var def = GameDataLoader.GetSpecies(id);
                node.view.EnableInClassList("owned",    mine);
                node.view.EnableInClassList("ready",    canBecome);
                node.view.EnableInClassList("reappear", reappear);
                node.view.EnableInClassList("extinct",  !mine && !reappear && EvolutionManager.IsExtinct(def));
                node.view.Q<Label>(className: "node-cost").text = Loc.T(mine ? "Yours" : canBecome ? "Can evolve" : reappear ? "Can reappear" : def.firstAge);
                RefreshActions(node, mine);
            }
            lines?.MarkDirtyRepaint();
        }

        // ---------- The card's actions ----------

        // The icon buttons in a row on the card's right: Evolve or Reappear (one slot), Encyclopedia
        private void AddActions(Node node, VisualElement view)
        {
            var icons = new VisualElement().WithClass("zoology-node-icons");
            var id = node.species;
            node.link = edges.Where(e => e.to == node.key && e.link != null).Select(e => e.link)
                             .OrderByDescending(l => ReadyFor(l) != null).ThenByDescending(l => Evolution.HumanOwns(l.from)).FirstOrDefault();
            if (node.link != null)
            {
                var link = node.link;
                node.evolve = Icon(UiIcons.Upgrade, () => { if (CopyFor(link) is { } c && Evolution.CanEvolve(link, c)) DoEvolve(link, c); });
                Hint(node.evolve, () => EvolveTip(link));
                icons.Add(node.evolve);
            }
            node.reappear = Icon(UiIcons.Revive, () => DoReappear(id));
            Hint(node.reappear, () => ReappearTip(id));
            icons.Add(node.reappear);
            var book = Icon(UiIcons.Book, () => OpenEncyclopedia?.Invoke(id));
            Hint(book, () => Loc.T("Encyclopedia"));
            icons.Add(book);
            view.Add(icons);
        }

        private static Button Icon(Texture2D image, Action onClick)
        {
            var b = new Button(onClick).WithClass("zoology-icon");
            b.style.backgroundImage = new StyleBackground(image);
            b.EnableInClassList("drawn", !UiIcons.Painted(image)); // a white stand-in shape: tinted gold
            return b;
        }

        // A glow that swells and fades round every Evolve button that can be used now, so they catch
        // the eye: the ring, a soft halo behind the icon, and a slight swell
        private static readonly Color Glow = new(1f, 0.84f, 0.38f);

        private void Pulse()
        {
            if (!IsOpen) return;
            float t = 0.5f + 0.5f * Mathf.Sin(Time.unscaledTime * 4f);
            foreach (var node in nodes.Values)
            {
                var b = node.evolve;
                if (b == null) continue;
                if (b.ClassListContains("ready") && b.resolvedStyle.display != DisplayStyle.None)
                {
                    var ring = new Color(Glow.r, Glow.g, Glow.b, Mathf.Lerp(0.35f, 1f, t));
                    b.style.borderTopColor = b.style.borderBottomColor = b.style.borderLeftColor = b.style.borderRightColor = ring;
                    float w = Mathf.Lerp(2f, 4f, t);
                    b.style.borderTopWidth = b.style.borderBottomWidth = b.style.borderLeftWidth = b.style.borderRightWidth = w;
                    b.style.backgroundColor = new Color(Glow.r, Glow.g, Glow.b, Mathf.Lerp(0.12f, 0.45f, t));
                    b.style.scale = new Scale(Vector3.one * Mathf.Lerp(1f, 1.1f, t));
                }
                else if (b.style.scale.keyword != StyleKeyword.Null)
                {
                    // back to the stylesheet's look
                    b.style.borderTopColor = b.style.borderBottomColor = b.style.borderLeftColor = b.style.borderRightColor = StyleKeyword.Null;
                    b.style.borderTopWidth = b.style.borderBottomWidth = b.style.borderLeftWidth = b.style.borderRightWidth = StyleKeyword.Null;
                    b.style.backgroundColor = StyleKeyword.Null;
                    b.style.scale = StyleKeyword.Null;
                }
            }
        }

        // The first slot: Reappear on a species that can be brought back (once yours, or a key
        // species), lit when it can be done now, else Evolve on species you don't have (lit when it can be done)
        private void RefreshActions(Node node, bool owned)
        {
            bool reappear = node.reappear != null && Evolution.CanReappear(node.species);
            if (node.reappear != null)
            {
                node.reappear.style.display = reappear ? DisplayStyle.Flex : DisplayStyle.None;
                bool can = ReappearReady(node.species);
                node.reappear.EnableInClassList("ready", can);
                node.reappear.EnableInClassList("locked", !can);
            }
            if (node.evolve != null)
            {
                node.evolve.style.display = owned || reappear ? DisplayStyle.None : DisplayStyle.Flex;
                var copy = CopyFor(node.link);
                bool can = copy != null && Evolution.CanEvolve(node.link, copy);
                node.evolve.EnableInClassList("ready", can);
                node.evolve.EnableInClassList("locked", !can);
            }
        }

        // The copy that would evolve along `link`: the one being evolved, else one of yours that is
        // ready, else any of yours of its species (to tick the requirements off for)
        private OwnedCopy CopyFor(EvolutionLink link)
        {
            if (link == null) return null;
            if (context != null) return context.species == link.from ? context : null;
            return ReadyFor(link) ?? Evolution.CopiesOf(Players.PlayerManager.Instance?.Human).FirstOrDefault(c => c.species == link.from);
        }

        private static int Points => Progression.ProgressionManager.Instance != null ? Progression.ProgressionManager.Instance.EvolutionPoints : 0;

        // What the step needs, ticked off, what it is and what it grants
        private string EvolveTip(EvolutionLink link)
        {
            var target = GameDataLoader.GetSpecies(link.to);
            var origin = GameDataLoader.GetSpecies(link.from);
            var lines = new List<string> { Loc.F("{0} → {1}", Loc.T(origin?.commonName ?? link.from), Loc.T(target?.commonName ?? link.to)) };
            if (!string.IsNullOrEmpty(link.description)) lines.Add(Loc.T(link.description));
            lines.Add("");
            foreach (var r in Evolution.Requirements(link, CopyFor(link)))
                lines.Add((r.met ? "✓  " : "✗  ") + r.text);
            var grants = link.grantFunctions.Select(id => ProgressionNodeName(true, id))
                .Concat(link.grantBehaviors.Select(id => ProgressionNodeName(false, id))).ToList();
            if (grants.Count > 0) { lines.Add(""); lines.Add(Loc.F("Gains on evolving: {0}", string.Join(", ", grants))); }
            return string.Join("\n", lines);
        }

        private bool ReappearReady(string id) =>
            Evolution.CanReappear(id) && Points >= Evolution.ReappearCost(id) && Evolution.ReappearCell(id) != null;

        private void DoReappear(string id)
        {
            if (!ReappearReady(id)) return;
            Evolution.Reappear(id, out var message);
            if (message != null) Message?.Invoke(message);
            Refresh();
        }

        // Why it can be brought back, what it costs and needs, ticked off
        private string ReappearTip(string id)
        {
            var lines = new List<string> { Loc.T("Reappear") };
            lines.Add(Evolution.EverOwned(id)
                ? Loc.T("You once had it, and all your groups of it are gone.")
                : EvolutionData.KeyClade(id) is { } clade ? Loc.F("A key species of the tree: the first of the {0}.", Loc.T(clade))
                : TreeGroups.All.FirstOrDefault(g => TreeGroups.Start(g) == id) is { } tile
                    ? Loc.F("A key species of the tree: the first of the {0}.", TreeGroups.Name(tile))
                : Loc.T("A key species of the tree: a landmark of its period."));
            lines.Add(Loc.T("It comes back on one of your habitat centers, which keeps it fed and spares it unsuited ground; swimmers still need water and walkers land."));
            lines.Add("");
            int cost = Evolution.ReappearCost(id);
            lines.Add((Points >= cost ? "✓  " : "✗  ") + Loc.F("Needs {0} EP (you have {1})", cost, Points));
            if (Evolution.ReappearCell(id) == null) lines.Add("✗  " + Loc.T("No free tile for it on or near your habitat centers"));
            return string.Join("\n", lines);
        }

        // A tip that follows the pointer over `target` (UI Toolkit's own tooltips only show in the Editor)
        private void Hint(VisualElement target, Func<string> text)
        {
            target.RegisterCallback<PointerEnterEvent>(e => { tip.text = text(); tip.RemoveFromClassList("hidden"); tip.BringToFront(); PlaceTip(e.position); });
            target.RegisterCallback<PointerMoveEvent>(e => PlaceTip(e.position));
            target.RegisterCallback<PointerLeaveEvent>(_ => tip.AddToClassList("hidden"));
        }

        private void PlaceTip(Vector2 pointer)
        {
            var area = overlay.worldBound;
            var size = tip.layout.size;
            float x = pointer.x + 18f, y = pointer.y + 18f;
            if (!float.IsNaN(size.x) && x + size.x > area.xMax - 8f) x = pointer.x - size.x - 18f;
            if (!float.IsNaN(size.y) && y + size.y > area.yMax - 8f) y = pointer.y - size.y - 18f;
            tip.style.left = x - area.xMin;
            tip.style.top  = y - area.yMin;
        }

        private static bool IsOnButton(VisualElement e, VisualElement card)
        {
            for (; e != null && e != card; e = e.parent) if (e is Button) return true;
            return false;
        }

        private static string ProgressionNodeName(bool function, string id)
        {
            var p = Progression.ProgressionManager.Instance;
            var tree = p == null ? null : function ? p.Morphology : p.Ethology;
            return Loc.T(tree?.Get(id)?.displayName ?? id);
        }

        private void DoEvolve(EvolutionLink link, OwnedCopy copy)
        {
            if (copy == null) return;
            Evolution.Evolve(link, copy, out var message);
            if (message != null) Message?.Invoke(message);
            if (context == copy) context = null; // that copy is now the new species
            Show(link.to);
            Refresh();
        }
    }
}
