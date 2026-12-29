using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Progression;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // Draws a ProgressionTree (Functions or Behaviors) of the focused species in a near full-screen
    // panel: a tab per species of yours along the top (SpeciesTabs) to switch whose trees these are,
    // then one tab per
    // branch (Nervous System, Hunting, …), the branch's nodes in columns joined by prerequisite
    // curves, and a details strip with an Evolve button underneath. Prerequisites in another branch
    // are listed on the node instead of drawn.
    // Each item is a card like the Evolution Tree's (ZoologyPanel): its painting (TraitIcons) on the
    // left, its name, state and the bonus it gives the species' groups (TraitBonuses) in the middle,
    // and an Acquire icon button on the right, lit when it can be acquired now, whose tip says what
    // it costs and needs.
    // A search box in the header finds items by name (shown or English; failing that, by their
    // description) across the tree's branches: what it found ringed in gold, the rest faded, the
    // first branch with a match opened, each tab counting what it found; Enter selects the first.
    // Each major group of animals has its own trees: only the items the species' group can have are
    // drawn (EvolutionData.InClade: Malpighian tubules for arthropods, mammary glands for mammals),
    // the columns and rows left empty closed up, and branches with none of them have no tab.
    // The details strip's button switches the selected item off or back on (EvolutionManager.SetOff):
    // off, it is drawn black, gives nothing, costs no upkeep (Progression.Upkeep: every item a species
    // has costs each of its groups a third of an EP a turn) and its task never acquires it. The
    // species' essential items (body plan, senses, movement, reproduction, life history:
    // EvolutionManager.IsEssential) show as any other but can't be switched off.
    public class TreePanel
    {
        private const float ColumnWidth = 400f;
        private const float RowHeight   = 144f;
        private const float Padding     = 24f;
        private const float NodeWidth   = 350f; // .trait-node in the USS
        private const float NodeHeight  = 124f;

        private const float ForkRadius  = 10f;   // rounded corners of the lines, as in the Evolution Tree

        private static readonly Color LineUnlocked = new(0.45f, 0.75f, 0.45f);
        private static readonly Color LineReady    = new(0.95f, 0.80f, 0.35f);
        private static readonly Color LineLocked   = new(0.36f, 0.40f, 0.36f);

        private readonly VisualElement overlay;
        private readonly Label title, epLabel, detailsName, detailsDescription, detailsMeta;
        private readonly SpeciesTabs speciesTabs;
        private SpeciesDefinition builtFor; // the species the nodes were laid out for
        private readonly VisualElement canvas, branchTabs;
        private readonly Label progressLabel;
        private readonly Dictionary<string, Button> tabViews = new();
        private readonly Dictionary<ProgressionTree, string> branchByTree = new(); // last tab per tree
        private string branch;
        private readonly Button evolveButton;
        private readonly Dictionary<string, VisualElement> nodeViews = new();
        private readonly Dictionary<string, Vector2> positions = new(); // the branch's items, closed up (Build)
        private VisualElement lines;
        private readonly Label tip; // follows the pointer over an Acquire button (as in the Evolution Tree)
        private readonly TextField search;
        private readonly ScrollView scroll;
        private HashSet<string> found; // the ids the search found; null while there's no search

        private ProgressionTree tree;
        private TreeNodeDefinition selected;

        private static ProgressionManager Progression => ProgressionManager.Instance;

        public bool IsOpen => !overlay.ClassListContains("hidden");
        public ProgressionTree CurrentTree => tree;

        public TreePanel(VisualElement root)
        {
            overlay            = root.Q("tree-overlay");
            title              = root.Q<Label>("tree-title");
            epLabel            = root.Q<Label>("tree-ep-label");
            canvas             = root.Q("tree-canvas");
            branchTabs         = root.Q("tree-branches");
            progressLabel      = root.Q<Label>("tree-progress");
            detailsName        = root.Q<Label>("details-name");
            detailsDescription = root.Q<Label>("details-description");
            detailsMeta        = root.Q<Label>("details-meta");
            evolveButton       = root.Q<Button>("evolve-button");
            speciesTabs        = new SpeciesTabs(root.Q("tree-species-tabs"));
            speciesTabs.Picked += id => EvolutionManager.Instance?.Focus(id); // its trees rebind and Refresh follows

            tip = new Label { pickingMode = PickingMode.Ignore }.WithClass("zoology-tip");
            tip.AddToClassList("hidden");
            overlay.Add(tip);

            root.Q<Button>("tree-close-button").clicked += Close;
            evolveButton.clicked += OnEvolveClicked; // items come by their tasks (TreeTasks), not bought: it switches them off and on

            scroll = root.Q<ScrollView>("tree-scroll");
            search = root.Q<TextField>("tree-search");
            search.maxLength = 60;
            search.RegisterValueChangedCallback(_ => Search());
            // Enter selects the first item found (the panel is modal, so the game's hotkeys are off while it's open)
            search.RegisterCallback<KeyDownEvent>(e =>
            {
                if (e.keyCode is not (KeyCode.Return or KeyCode.KeypadEnter) || found == null) return;
                var first = Ordered(found).FirstOrDefault(n => n.branch == branch);
                if (first == null) return;
                selected = first;
                Refresh();
                ScrollTo(first);
            }, TrickleDown.TrickleDown);
        }

        // ---------- Search ----------

        private string Query => search.value?.Trim() ?? "";

        private static bool Has(string text, string q) =>
            !string.IsNullOrEmpty(text) && text.IndexOf(q, System.StringComparison.CurrentCultureIgnoreCase) >= 0;

        // The items whose names have the query in them; if none, those whose descriptions do
        private HashSet<string> Find(string q)
        {
            var names = ShownNodes.Where(n => Has(Loc.T(n.displayName), q) || Has(n.displayName, q)).Select(n => n.id).ToHashSet();
            if (names.Count > 0) return names;
            return ShownNodes.Where(n => Has(Loc.T(n.description), q) || Has(n.description, q)).Select(n => n.id).ToHashSet();
        }

        // In the tree's order: by branch tab, then column, then row
        private IEnumerable<TreeNodeDefinition> Ordered(HashSet<string> ids)
        {
            var order = tree.Branches.Select(b => b.id).ToList();
            return tree.Nodes.Where(n => ids.Contains(n.id))
                       .OrderBy(n => order.IndexOf(n.branch)).ThenBy(n => n.tier).ThenBy(n => n.row);
        }

        private void Search()
        {
            if (tree == null) return;
            var q = Query;
            found = q.Length > 0 ? Find(q) : null;
            // the branch shown has nothing found: the first that has
            if (found != null && !BranchNodes.Any(n => found.Contains(n.id)) && Ordered(found).FirstOrDefault() is { } first)
            {
                branch = first.branch;
                branchByTree[tree] = branch;
                if (selected != null && selected.branch != branch) selected = null;
                Build();
            }
            Refresh();
            var top = found != null ? Ordered(found).FirstOrDefault(n => n.branch == branch) : null;
            if (top != null) ScrollTo(top);
        }

        private void ClearSearch()
        {
            found = null;
            search.SetValueWithoutNotify("");
        }

        // Once laid out, the item in view
        private void ScrollTo(TreeNodeDefinition node)
        {
            if (scroll == null || !nodeViews.TryGetValue(node.id, out var view)) return;
            scroll.schedule.Execute(() => { if (view.panel != null) scroll.ScrollTo(view); }).StartingIn(30);
        }

        public void Open(ProgressionTree newTree)
        {
            if (newTree == null) return;
            search.textEdition.placeholder = Loc.T("Search");
            if (tree != newTree)
            {
                tree = newTree;
                selected = null;
                ClearSearch(); // a search of the other tree
                BuildTabs();
                builtFor = Progression?.Species;
                branch = branchByTree.TryGetValue(tree, out var last) ? last : tree.Branches.FirstOrDefault()?.id;
                if (!BranchNodes.Any()) branch = tree.Branches.FirstOrDefault(b => ShownNodes.Any(n => n.branch == b.id))?.id ?? branch; // none of its group's there
                Build();
            }
            // each tree its own colours, so the two read as different things: Functions blue,
            // Behaviors purple (the Evolution tree is green, ZoologyPanel)
            overlay.EnableInClassList("theme-functions", tree == Progression?.Morphology);
            overlay.EnableInClassList("theme-behaviors", tree == Progression?.Ethology);
            overlay.RemoveFromClassList("hidden");
            Refresh();
        }

        public void Close()
        {
            overlay.AddToClassList("hidden");
            tip.AddToClassList("hidden");
        }

        // Re-applies node states, labels and details (after unlocks / point changes / loading).
        public void Refresh()
        {
            if (tree == null || Progression == null) return;
            title.text   = Loc.T(tree.DisplayName);
            epLabel.text = "";
            var species = Progression.Species;
            speciesTabs.Refresh(species?.id);
            if (species != builtFor)
            {
                // another species: its own items are available, the rest greyed out
                builtFor = species;
                if (selected != null && !Progression.CanAcquire(tree, selected)) selected = null;
                if (!BranchNodes.Any() && tree.Branches.FirstOrDefault(b => ShownNodes.Any(n => n.branch == b.id)) is { } first)
                {
                    branch = first.id; // its group has nothing in this branch
                    branchByTree[tree] = branch;
                }
                if (found != null) found = Find(Query);
                Build();
            }
            int acquirable = ShownNodes.Count(n => Progression.CanAcquire(tree, n));
            progressLabel.text = found is { Count: 0 } ? Loc.F("Nothing matches \"{0}\"", Query)
                               : Loc.F("{0} / {1} acquired", ShownNodes.Count(n => tree.IsUnlocked(n.id)), acquirable);
            RefreshTabs();

            foreach (var node in tree.Nodes)
            {
                if (!nodeViews.TryGetValue(node.id, out var view)) continue; // other branch
                var state = Progression.GetState(tree, node);
                view.EnableInClassList("unlocked",  state == NodeState.Unlocked);
                view.EnableInClassList("available", state == NodeState.Available);
                view.EnableInClassList("locked",    state == NodeState.Locked);
                view.EnableInClassList("unavailable", state == NodeState.Unavailable);
                view.EnableInClassList("switched-off", state == NodeState.Off);
                view.EnableInClassList("selected",  node == selected);
                view.EnableInClassList("search-match", found != null && found.Contains(node.id));
                view.EnableInClassList("search-dim",   found != null && !found.Contains(node.id));
                view.Q<Label>(className: "node-cost").text = state switch
                {
                    NodeState.Unlocked    => "✓  " + Loc.T(Progression.IsEssential(tree, node) ? "Acquired · essential" : "Acquired"),
                    NodeState.Unavailable => NotForText(node),
                    NodeState.Off         => OffText,
                    _                     => HowToGet(node),
                };
                view.Q<Label>(className: "trait-node-bonus").text = state is NodeState.Unavailable or NodeState.Off ? "" : BonusText(node, brief: true); // not its item, or off: nothing to tell
            }
            lines.MarkDirtyRepaint();
            RefreshDetails();
        }

        // ---------- Branch tabs ----------

        private void BuildTabs()
        {
            branchTabs.Clear();
            tabViews.Clear();
            foreach (var b in tree.Branches)
            {
                var id = b.id;
                var tab = new Button(() => SelectBranch(id)).WithClass("branch-tab");
                tab.Add(new Label(Loc.T(b.displayName)) { pickingMode = PickingMode.Ignore }.WithClass("branch-tab-name"));
                tab.Add(new Label { pickingMode = PickingMode.Ignore }.WithClass("branch-tab-count"));
                tab.tooltip = Loc.T(b.description);
                branchTabs.Add(tab);
                tabViews[id] = tab;
            }
        }

        private void SelectBranch(string id)
        {
            if (id == branch) return;
            branch = id;
            branchByTree[tree] = id;
            if (selected != null && selected.branch != id) selected = null;
            Build();
            Refresh();
        }

        // "evolved / total" per tab; highlighted when something there can be evolved right now
        private void RefreshTabs()
        {
            foreach (var b in tree.Branches)
            {
                if (!tabViews.TryGetValue(b.id, out var tab)) continue;
                var members = tree.Nodes.Where(n => n.branch == b.id && Progression.CanAcquire(tree, n)).ToList();
                int hits = found == null ? 0 : tree.Nodes.Count(n => n.branch == b.id && found.Contains(n.id));
                tab.Q<Label>(className: "branch-tab-count").text = found != null ? Loc.F("{0} found", hits)
                                                                 : $"{members.Count(n => tree.IsUnlocked(n.id))}/{members.Count}";
                tab.EnableInClassList("search-hit", found != null && hits > 0);
                tab.EnableInClassList("search-dim", found != null && hits == 0);
                tab.EnableInClassList("selected", b.id == branch);
                tab.style.display = ShownNodes.Any(n => n.branch == b.id) ? DisplayStyle.Flex : DisplayStyle.None; // none of its group's
                tab.EnableInClassList("has-available", members.Any(n => Progression.UnlockBlocker(tree, n) == null));
            }
        }

        // The items of the species' major group (all of them while no species is bound)
        private IEnumerable<TreeNodeDefinition> ShownNodes => tree.Nodes.Where(n => Progression.InTree(tree, n));
        private IEnumerable<TreeNodeDefinition> BranchNodes => ShownNodes.Where(n => n.branch == branch);

        // ---------- Nodes ----------

        private void Build()
        {
            canvas.Clear();
            nodeViews.Clear();

            // the branch's columns and rows as laid out for every species, those this species' group
            // has nothing in closed up
            var nodes   = BranchNodes.ToList();
            var columns = nodes.Select(n => n.tier).Distinct().OrderBy(t => t).ToList();
            var rows    = nodes.Select(n => n.row).Distinct().OrderBy(r => r).ToList();
            positions.Clear();
            foreach (var n in nodes)
                positions[n.id] = new Vector2(Padding + columns.IndexOf(n.tier) * ColumnWidth, Padding + rows.IndexOf(n.row) * RowHeight);
            canvas.style.width  = Padding * 2 + Mathf.Max(0, columns.Count - 1) * ColumnWidth + NodeWidth;
            canvas.style.height = Padding * 2 + Mathf.Max(0, rows.Count - 1)    * RowHeight   + NodeHeight;

            lines = new VisualElement { pickingMode = PickingMode.Ignore };
            lines.AddToClassList("tree-lines");
            lines.generateVisualContent += DrawLines;
            canvas.Add(lines);

            foreach (var node in nodes)
            {
                var view = new VisualElement().WithClass("tree-node").WithClass("trait-node");
                view.style.left = NodePosition(node).x;
                view.style.top  = NodePosition(node).y;
                var pic = new VisualElement { pickingMode = PickingMode.Ignore }.WithClass("trait-node-image");
                if (TraitIcons.Get(tree == Progression.Morphology, node.id) is { } image) pic.style.backgroundImage = new StyleBackground(image);
                else pic.Add(new Label(Loc.T(node.displayName).Substring(0, 1)) { pickingMode = PickingMode.Ignore }.WithClass("trait-node-initial"));
                view.Add(pic);
                var text = new VisualElement { pickingMode = PickingMode.Ignore }.WithClass("trait-node-text");
                text.Add(new Label(Loc.T(node.displayName)) { pickingMode = PickingMode.Ignore }.WithClass("node-name"));
                text.Add(new Label { pickingMode = PickingMode.Ignore }.WithClass("node-cost"));
                text.Add(new Label { pickingMode = PickingMode.Ignore }.WithClass("trait-node-bonus"));
                view.Add(text);

                var captured = node;
                Hint(view, () => AcquireTip(captured));
                view.RegisterCallback<ClickEvent>(_ =>
                {
                    selected = captured;
                    Refresh();
                });

                canvas.Add(view);
                nodeViews[node.id] = view;
            }
        }

        private Vector2 NodePosition(TreeNodeDefinition node) => positions.TryGetValue(node.id, out var at) ? at : Vector2.zero;

        private void DrawLines(MeshGenerationContext ctx)
        {
            if (tree == null) return;
            var p = ctx.painter2D;
            p.lineWidth = 3f;
            p.lineCap   = LineCap.Round;

            // grey first, green last, so where lines share a trunk the progress shows on top
            var links = BranchNodes
                .SelectMany(n => n.prerequisites.Select(id => (pre: tree.Get(id), node: n)))
                .Where(l => l.pre != null && l.pre.branch == l.node.branch && positions.ContainsKey(l.pre.id))
                .OrderBy(l => !tree.IsUnlocked(l.pre.id) ? 0 : tree.IsUnlocked(l.node.id) ? 2 : 1);
            foreach (var (pre, node) in links)
            {
                var preId = pre.id;
                var from = NodePosition(pre)  + new Vector2(NodeWidth, NodeHeight * 0.5f);
                var to   = NodePosition(node) + new Vector2(0f,        NodeHeight * 0.5f);

                p.strokeColor = !tree.IsUnlocked(preId) ? LineLocked
                              : tree.IsUnlocked(node.id) ? LineUnlocked
                              : Progression.GetState(tree, node) == NodeState.Available ? LineReady : LineLocked;
                // Like the Evolution Tree: out of the prerequisite, along a trunk in the gap just
                // before the item's column (shared by everything leading into it, and by the forks
                // of a prerequisite in the column before), then across into it, with rounded corners
                float trunk = to.x - (ColumnWidth - NodeWidth) * 0.5f;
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

        // Red cards: not for this species (and how it would need to live, if that's the reason)
        private string NotForText(TreeNodeDefinition node)
        {
            var why = EvolutionData.WhyNot(Progression.Species, node, tree == Progression.Morphology);
            return "✗  " + (why == "" ? Loc.T("Not applicable to this species") : Loc.F("Not applicable to this species: {0}", why));
        }

        // Blue cards: what is still needed to get it, in order: the items before it, its task
        private string HowToGet(TreeNodeDefinition node)
        {
            var steps = new List<string>();
            var missing = Progression.MissingPrerequisites(tree, node).ToList();
            if (missing.Count > 0) steps.Add(Loc.F("first {0}", string.Join(", ", missing)));
            var task = TreeTasks.Short(node, Progression.Species, ProgressionManager.HumanIndex);
            if (task != "") steps.Add(task);
            return steps.Count == 0 ? Loc.T("Ready to acquire") : Loc.F("To get it: {0}", string.Join("; ", steps));
        }

        // What the item does for the species whose trees these are: its effects ("Heals 5% more of
        // its HP when resting", World.TraitBonuses.EffectLines), then any flat stats ("Attack +1",
        // era factor included)
        private string BonusText(TreeNodeDefinition node, string separator = "  ·  ", bool brief = false)
        {
            var parts = World.TraitBonuses.EffectLines(node, brief);
            var b = World.TraitBonuses.Scaled(node, Progression.Species);
            if (b != null)
            {
                if (b.attack  != 0) parts.Add(Loc.F("Attack +{0}", b.attack));
                if (b.defense != 0) parts.Add(Loc.F("Defense +{0}", b.defense));
                if (b.hp      != 0) parts.Add(Loc.F("HP +{0}", b.hp));
                if (b.moves   != 0) parts.Add(Loc.F("Actions +{0}", b.moves));
            }
            return string.Join(separator, parts);
        }

        // What the item is, gives, and still needs (its task), ticked off
        private string AcquireTip(TreeNodeDefinition node)
        {
            var lines = new List<string> { Loc.T(node.displayName), Loc.T(node.description) };
            if (!Progression.CanAcquire(tree, node)) { lines.Add(""); lines.Add(NotForText(node)); return string.Join("\n", lines); } // no task or effect for it
            if (Progression.IsOff(tree, node)) { lines.Add(""); lines.Add(OffText); return string.Join("\n", lines); }
            var bonus = BonusText(node, "\n   ");
            if (bonus != "") lines.Add(Loc.F("Your groups of it: {0}", "\n   " + bonus));
            lines.Add("");
            if (tree.IsUnlocked(node.id)) { lines.Add("✓  " + Loc.T("Acquired")); return string.Join("\n", lines); }
            var task = TreeTasks.Goal(node, Progression.Species, ProgressionManager.HumanIndex);
            if (task != "") lines.Add((TreeTasks.Done(node, Progression.Species, ProgressionManager.HumanIndex) ? "✓  " : "✗  ") + Loc.F("Task: {0}", task));
            var blocker = Progression.UnlockBlocker(tree, node);
            if (blocker != null && blocker != Loc.F("Task: {0}", task)) lines.Add("✗  " + blocker);
            return string.Join("\n", lines);
        }

        // A tip that follows the pointer over `target` (UI Toolkit's own tooltips only show in the Editor)
        private void Hint(VisualElement target, System.Func<string> text)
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

        private void RefreshDetails()
        {
            if (selected == null)
            {
                detailsName.text        = Loc.T("Select an item");
                detailsDescription.text = Loc.T("Click an item to see details. A species acquires an item by itself once it has carried out the item's task (move so far, live through so many attacks, raise so many young...) and has the items before it. Tabs above switch between branches. Each group of animals has its own trees; red items need another way of life. Every item a species has costs each of its groups ⅓ EP a turn: switch an item off to save it.");
                detailsMeta.text        = "";
                evolveButton.style.display = DisplayStyle.None;
                return;
            }

            detailsName.text        = Loc.T(selected.displayName);
            detailsDescription.text = Loc.T(selected.description);

            var genes = selected.unlocksGenes
                .Select(id => Loc.T(GameDataLoader.GetGene(id)?.displayName ?? id))
                .ToList();
            var blocker = Progression.UnlockBlocker(tree, selected);
            var meta = Loc.T(tree.BranchName(selected.branch));
            if (!Progression.CanAcquire(tree, selected)) // not its item: no task or effect for it
            {
                detailsMeta.text = meta + "\n" + NotForText(selected);
                evolveButton.style.display = DisplayStyle.None;
                return;
            }
            bool off = Progression.IsOff(tree, selected);
            bool essential = !off && Progression.IsEssential(tree, selected); // can't be switched off (EvolutionManager.IsEssential)
            evolveButton.style.display = DisplayStyle.Flex;
            evolveButton.text = Loc.T(off ? "Switch on" : essential ? "Essential" : "Switch off");
            evolveButton.SetEnabled(Progression.Species != null && !essential);
            if (off)
            {
                detailsMeta.text = meta + "\n" + OffText;
                return;
            }
            var task = TreeTasks.Goal(selected, Progression.Species, ProgressionManager.HumanIndex);
            if (task != "" && !tree.IsUnlocked(selected.id)) meta += "  ·  " + Loc.F("Task: {0}", task);
            var bonusText = BonusText(selected);
            if (bonusText != "") meta += "  ·  " + bonusText;
            if (genes.Count > 0) meta += "  ·  " + Loc.F("Unlocks genes: {0}", string.Join(", ", genes));
            // abilities this item switches on: the bound species' own, or ones it gives it besides (World.Abilities.Gained)
            bool function = tree == Progression.Morphology;
            var abilities = World.Abilities.All
                .Where(ab => (function ? ab.unlockFunctions : ab.unlockBehaviors).Contains(selected.id))
                .Select(ab => Loc.T(ab.name)).ToList();
            if (abilities.Count > 0) meta += "  ·  " + Loc.F("Unlocks ability: {0}", string.Join(", ", abilities));
            if (blocker != null && blocker != Loc.F("Task: {0}", task)) meta += $"\n{blocker}"; // (the task is already there)
            // what it costs: ⅓ EP a turn for each of the player's groups of the species (Progression.Upkeep)
            int groups = HumanGroups(Progression.Species);
            meta += "\n" + (essential
                ? Loc.F("Essential to this species (its body plan, senses, movement, reproduction or life history): it can't be switched off. Upkeep: ⅓ EP a turn for each of your {0} groups of it ({1} EP a turn).", groups, Upkeep.Text(groups * Upkeep.PerItem))
                : tree.IsUnlocked(selected.id)
                ? Loc.F("Upkeep: ⅓ EP a turn for each of your {0} groups of it ({1} EP a turn). Switch it off to save that.", groups, Upkeep.Text(groups * Upkeep.PerItem))
                : Loc.F("Once acquired it costs ⅓ EP a turn for each of your {0} groups of it. Switch it off and its task never acquires it.", groups));
            detailsMeta.text = meta;
        }

        // The player's groups of `def` on the map
        private static int HumanGroups(SpeciesDefinition def)
        {
            var human = Players.PlayerManager.Instance != null ? Players.PlayerManager.Instance.Human : null;
            var colonies = World.SpeciesColonies.Instance;
            if (def == null || human == null || colonies == null) return 0;
            return colonies.Groups.Count(g => g != null && g.Owner == human && g.Definition != null && g.Definition.id == def.id);
        }

        private static string OffText => "⏻  " + Loc.T("Switched off: it gives nothing and costs no upkeep, and its task never acquires it until you switch it back on");

        // Switches the selected item off or back on (EvolutionManager.SetOff)
        private void OnEvolveClicked()
        {
            var species = Progression.Species;
            if (selected == null || species == null || !Progression.CanAcquire(tree, selected)) return;
            if (!Progression.IsOff(tree, selected) && Progression.IsEssential(tree, selected)) return; // stays on
            EvolutionManager.Instance?.SetOff(species.id, selected.id, tree == Progression.Morphology, !Progression.IsOff(tree, selected));
            Refresh();
        }
    }

    internal static class VisualElementExtensions
    {
        public static T WithClass<T>(this T element, string className) where T : VisualElement
        {
            element.AddToClassList(className);
            return element;
        }
    }
}
