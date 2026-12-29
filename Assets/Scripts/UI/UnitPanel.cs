using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Progression;
using NaturalHistory.Territory;
using NaturalHistory.World;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // Bottom-centre card for the selected animal group of the human player: portrait, species,
    // and its actions: open the species' Functions / Behaviors trees, reproduce, evolve (opens the
    // Evolution Tree panel on this copy), found a habitat center (the group settles down into it),
    // build its species' biowork (the group is used up in it, World/Bioworks).
    public class UnitPanel
    {
        private readonly VisualElement panel, portrait;
        private readonly Label nameLabel, detailLabel;
        private readonly Button reproduceButton, evolveButton, skipButton, restButton;
        private readonly Label restTip;
        private readonly Button cullButton;
        private readonly VisualElement cullConfirm;
        private readonly Label cullText;
        private OwnedCopy cullTarget;
        private Action onYes; // what the confirmation's yes does other than culling (founding a center)
        private readonly Button foundButton;
        private string foundBlocker; // why founding a center is greyed out (TerritoryManager.FoundBlocker), or null
        private readonly Button buildButton;
        private readonly Button tunnelButton; // through its ant nests' tunnels to another nest (Bioworks.TunnelsFrom)
        private string buildBlocker; // why building is greyed out (Bioworks.Blocker), or null
        private readonly Button razeButton; // razing a center or biowork taken over this turn (TerritoryManager.Raze)
        private readonly VisualElement root;
        private string breedBlocker;   // why reproducing is greyed out (EvolutionManager.ReproduceBlocker), or null
        private bool breedTipShown;
        private readonly Button riseButton, sinkButton;
        private readonly ActionButtons actionButtons; // the animal's special actions (World/AnimalActions)
        private readonly TypeChips typeChips;         // its defense types and abilities, with their type icons (World/DamageTypes)
        private string riseBlocker, sinkBlocker; // why rising / sinking is greyed out (SpeciesColonies.ShiftBlocker), or null

        public OwnedCopy Copy { get; private set; }

        public event Action<ProgressionTree> OpenTree;
        public event Action<OwnedCopy> OpenEvolve;
        public event Action<string> Message;

        private static EvolutionManager Evolution => EvolutionManager.Instance;

        public UnitPanel(VisualElement root)
        {
            this.root       = root;
            panel           = root.Q("unit-panel");
            portrait        = root.Q("unit-portrait");
            nameLabel       = root.Q<Label>("unit-name");
            detailLabel     = root.Q<Label>("unit-detail");
            // the details (and the type chips under them) scroll in a box of their own (.unit-scroll),
            // so the panel keeps its width and never grows taller than that
            var detailScroll = new ScrollView(ScrollViewMode.Vertical) { name = "unit-scroll", horizontalScrollerVisibility = ScrollerVisibility.Hidden };
            detailScroll.AddToClassList("unit-scroll");
            detailLabel.parent.Insert(detailLabel.parent.IndexOf(detailLabel), detailScroll);
            detailScroll.Add(detailLabel);
            reproduceButton = root.Q<Button>("unit-reproduce");
            evolveButton    = root.Q<Button>("unit-evolve");
            skipButton      = root.Q<Button>("unit-skip");

            root.Q<Button>("unit-functions").clicked += () => ShowTree(ProgressionManager.Instance?.Morphology);
            root.Q<Button>("unit-behaviors").clicked += () => ShowTree(ProgressionManager.Instance?.Ethology);
            // in the trees' colours, glowing while this animal's species has something to acquire or become
            bool Focused() => Copy != null && ProgressionManager.Instance?.Species?.id == Copy.species;
            ThemedButtons.Apply(root.Q<Button>("unit-functions"), ThemedButtons.Theme.Functions, () => Focused() && ThemedButtons.TraitsReady(ProgressionManager.Instance.Morphology));
            ThemedButtons.Apply(root.Q<Button>("unit-behaviors"), ThemedButtons.Theme.Behaviors, () => Focused() && ThemedButtons.TraitsReady(ProgressionManager.Instance.Ethology));
            ThemedButtons.Apply(root.Q<Button>("unit-evolve"), ThemedButtons.Theme.Evolution, () => Copy != null && ThemedButtons.EvolutionReady(new[] { Copy }));
            UiIcons.Decorate(root.Q<Button>("unit-reproduce"), UiIcons.Reproduce);
            foreach (var name in new[] { "unit-functions", "unit-behaviors", "unit-reproduce", "unit-evolve" })
                CentreIconAndLabel(root.Q<Button>(name));
            reproduceButton.clicked += OnReproduce;
            evolveButton.clicked    += () => { if (Copy != null) OpenEvolve?.Invoke(Copy); };
            skipButton.clicked      += () => { if (Copy?.group != null) UnitCycle.Instance?.Skip(Copy.group); };
            // Found center: the group settles down into a new habitat center on its tile (after a yes)
            foundButton = new Button(AskFound) { name = "unit-found" };
            foundButton.AddToClassList("unit-button");
            evolveButton.parent.Insert(evolveButton.parent.IndexOf(evolveButton) + 1, foundButton);
            // Station: stay put until given an order, which is the only way to heal
            // (ColonyGroup.Stationed, BeginTurn); clicked again, it is ready for orders again
            restButton = new Button(() =>
            {
                var g = Copy?.group;
                if (g == null) return;
                g.Stationed = !g.Stationed;
                if (g.Stationed) UnitCycle.Instance?.Skip(g); // on to the next animal awaiting orders
                Refresh();
            }) { name = "unit-station" };
            restButton.AddToClassList("unit-button");
            skipButton.parent.Insert(skipButton.parent.IndexOf(skipButton) + 1, restButton);
            // what staying does, under the pointer (UI Toolkit's own tooltips only show in the Editor)
            restTip = new Label { pickingMode = PickingMode.Ignore };
            restTip.AddToClassList("zoology-tip");
            restTip.AddToClassList("hidden");
            root.Add(restTip);
            restButton.RegisterCallback<PointerEnterEvent>(e =>
            {
                var g = Copy?.group;
                if (g == null) return;
                restTip.text = g.Stationed
                    ? Loc.T("Stationed. Click to give it orders again (any order also ends it).")
                    : Loc.F("Stay here until ordered: only stationed animals heal, {0}% of their HP each turn (from the turn after they last acted).", Mathf.RoundToInt(HealShare(g) * 100f));
                restTip.RemoveFromClassList("hidden");
                restTip.BringToFront();
                PlaceTip(root, e.position);
            });
            restButton.RegisterCallback<PointerMoveEvent>(e => PlaceTip(root, e.position));
            restButton.RegisterCallback<PointerLeaveEvent>(_ => restTip.AddToClassList("hidden"));
            // what a center here would bring (greyed out, BreedTip says why not, with the same)
            Hint(foundButton, () => FoundTip(Copy?.group, null));

            // Build: the group builds its species' biowork where it stands and is used up in it (after a yes)
            buildButton = new Button(AskBuild) { name = "unit-build" };
            buildButton.AddToClassList("unit-button");
            foundButton.parent.Insert(foundButton.parent.IndexOf(foundButton) + 1, buildButton);
            buildButton.RegisterCallback<PointerEnterEvent>(e =>
            {
                var def = Copy?.group != null ? Bioworks.For(Copy.group.Definition) : null;
                if (def == null || buildBlocker != null) return; // greyed out: BreedTip says why
                restTip.text = Loc.F("Build a {0} here: the group is used up in building it. {1}", Loc.T(def.name), Loc.T(def.description))
                             + "\n" + Bioworks.Effects(def);
                restTip.RemoveFromClassList("hidden");
                restTip.BringToFront();
                PlaceTip(root, e.position);
            });
            buildButton.RegisterCallback<PointerMoveEvent>(e => PlaceTip(root, e.position));
            buildButton.RegisterCallback<PointerLeaveEvent>(_ => restTip.AddToClassList("hidden"));

            // Tunnel: a small animal on one of its owner's ant nests goes to another of them, for an action
            tunnelButton = new Button(AskTunnel) { name = "unit-tunnel" };
            tunnelButton.AddToClassList("unit-button");
            buildButton.parent.Insert(buildButton.parent.IndexOf(buildButton) + 1, tunnelButton);
            Hint(tunnelButton, () => Loc.T("Through the tunnels to another of your ant nests, for an action"));

            // Raze: what the group took over this turn, a center or a biowork, is razed instead of kept (after a yes)
            razeButton = new Button(AskRaze) { name = "unit-raze" };
            razeButton.AddToClassList("unit-button");
            buildButton.parent.Insert(buildButton.parent.IndexOf(buildButton) + 1, razeButton);
            Hint(razeButton, () => TerritoryManager.Instance?.RazeTarget(Copy?.group) is string what
                ? Loc.F("Raze {0}, taken over this turn, instead of keeping it: it is gone for good, for you and for its old owner. Only until this turn ends.", Loc.T(what)) : null);

            // Rise / Sink: into the layer above or below on its tile, for those that can (fliers
            // into the sky, air-breathers of the water to the surface, burrowers into the ground);
            // a group is in one layer at a time (Niches.In, SpeciesColonies.Shift)
            riseButton = ShiftButton("unit-rise", () => Copy?.group?.LayerAbove);
            sinkButton = ShiftButton("unit-sink", () => Copy?.group?.LayerBelow);
            skipButton.parent.Insert(skipButton.parent.IndexOf(skipButton), riseButton);
            skipButton.parent.Insert(skipButton.parent.IndexOf(skipButton), sinkButton);
            actionButtons = new ActionButtons(root, riseButton, () => Copy?.group, m => Message?.Invoke(m));
            typeChips = new TypeChips(root, detailLabel);

            // Cull: the group is done away with, for the EP reproducing it would cost (after a yes)
            cullButton = new Button(AskCull) { name = "unit-cull" };
            cullButton.AddToClassList("unit-button");
            restButton.parent.Insert(restButton.parent.IndexOf(restButton) + 1, cullButton);
            Hint(cullButton, () => Copy?.group != null && Evolution != null
                ? Loc.F("Do away with this group for good, and get {0} EP back (what reproducing it costs).", Evolution.CullRefund(Copy)) : null);
            HintOthers();
            cullConfirm = new VisualElement();
            cullConfirm.AddToClassList("overlay");
            cullConfirm.AddToClassList("hidden");
            var box = new VisualElement();
            box.AddToClassList("panel");
            box.style.width = 520;
            box.style.paddingLeft = box.style.paddingRight = 24;
            box.style.paddingTop = box.style.paddingBottom = 20;
            cullText = new Label();
            cullText.style.whiteSpace = WhiteSpace.Normal;
            cullText.style.color = new Color(0.93f, 0.91f, 0.85f);
            cullText.style.fontSize = 19;
            cullText.style.marginBottom = 16;
            box.Add(cullText);
            var row = new VisualElement();
            row.style.flexDirection = FlexDirection.Row;
            row.style.justifyContent = Justify.FlexEnd;
            var no  = new Button(() => CloseCull()) { name = "unit-cull-no" };
            var yes = new Button(Confirm) { name = "unit-cull-yes" };
            no.AddToClassList("menu-button");
            yes.AddToClassList("menu-button");
            no.style.width = yes.style.width = 160;
            yes.style.marginLeft = 12;
            row.Add(no); row.Add(yes);
            box.Add(row);
            cullConfirm.Add(box);
            root.Add(cullConfirm);
        }

        private Button ShiftButton(string name, Func<MapLayer?> to)
        {
            var button = new Button(() =>
            {
                var g = Copy?.group;
                if (g == null || SpeciesColonies.Instance == null || to() is not MapLayer layer) return;
                if (SpeciesColonies.Instance.Shift(g, layer)) restTip.AddToClassList("hidden");
                Refresh();
            }) { name = name };
            button.AddToClassList("unit-button");
            button.RegisterCallback<PointerEnterEvent>(e =>
            {
                if (to() is not MapLayer layer) return;
                restTip.text = Loc.F("Go to the {0} on this tile, for an action. It stays there as it moves, until it goes back.", LayerName(layer));
                var g = Copy?.group;
                if (g != null && layer == MapLayer.Sky && !Niches.IsHighFlyer(g.Definition) && (Niches.IsGlider(g.Definition) || !Niches.IsFlyer(g.Definition) || Niches.WindBorne(g.Definition)))
                    restTip.text += " " + Loc.T("It has no wings to stay up: it must come down again before the turn ends, or it loses all its HP.");
                else if (g != null && layer == MapLayer.Under && g.Cell != null && g.Cell.IsWater && Niches.Visitor(g.Definition))
                    restTip.text += " " + Loc.T("Only for a dive: it must be back on the surface before the turn ends, or it drowns and loses all its HP.");
                restTip.RemoveFromClassList("hidden");
                restTip.BringToFront();
                PlaceTip(root, e.position);
            });
            button.RegisterCallback<PointerMoveEvent>(e => PlaceTip(root, e.position));
            button.RegisterCallback<PointerLeaveEvent>(_ => restTip.AddToClassList("hidden"));
            return button;
        }

        private static string LayerName(MapLayer layer) =>
            Loc.T(layer switch { MapLayer.Sky => "Sky", MapLayer.Under => "Underground", _ => "Surface" });

        public bool CullOpen => !cullConfirm.ClassListContains("hidden");

        // The action buttons are all one width: a button's icon and label are centred together.
        // The label is drawn centred in the content box, so padding on the left as wide as the icon
        // and its gap moves it right by half that, and the icon sits just before it.
        private const float IconSize = 26f, IconGap = 6f;
        private static void CentreIconAndLabel(Button button)
        {
            var icon = button?.Q(className: "button-icon");
            if (icon == null) return;
            icon.style.position = Position.Absolute;
            icon.style.marginRight = 0;
            button.style.paddingLeft = IconSize + IconGap;
            button.style.paddingRight = 0;
            void Place()
            {
                var r = button.contentRect;
                if (float.IsNaN(r.width) || r.width <= 0f) return;
                float textW = button.MeasureTextSize(button.text ?? "", 0, VisualElement.MeasureMode.Undefined, 0, VisualElement.MeasureMode.Undefined).x;
                float textLeft = r.x + (r.width - textW) * 0.5f;
                icon.style.left = textLeft - IconGap - IconSize;
                icon.style.top  = (button.layout.height - IconSize) * 0.5f;
            }
            button.RegisterCallback<GeometryChangedEvent>(_ => Place());
            button.schedule.Execute(Place).Every(300); // the label changes with the language
        }

        private void AskCull()
        {
            if (Copy?.group == null || Evolution == null) return;
            cullTarget = Copy;
            onYes = null;
            var def = GameDataLoader.GetSpecies(Copy.species);
            cullText.text = Loc.F("Do away with this group of {0}? It will be gone for good, and you get {1} EP back (what reproducing it costs).",
                                  Loc.T(def != null ? def.commonName : Copy.species), Evolution.CullRefund(Copy));
            cullConfirm.Q<Button>("unit-cull-no").text  = Loc.T("Cancel");
            cullConfirm.Q<Button>("unit-cull-yes").text = Loc.T("Cull");
            cullConfirm.RemoveFromClassList("hidden");
            cullConfirm.BringToFront();
        }

        // Founding a center, asked first: the group is gone into it
        private void AskFound()
        {
            var copy = Copy;
            if (copy?.group == null || TerritoryManager.Instance == null) return;
            var def = GameDataLoader.GetSpecies(copy.species);
            var name = Loc.T(def != null ? def.commonName : copy.species);
            cullText.text = (TerritoryManager.Keeps(copy.group)
                                ? Loc.F("Found a new habitat center here with this group of {0}?", name)
                                : Loc.F("Settle this group of {0} down into a new habitat center here?", name))
                          + "\n\n" + FoundTip(copy.group, null);
            restTip.AddToClassList("hidden");
            cullConfirm.Q<Button>("unit-cull-no").text  = Loc.T("Cancel");
            cullConfirm.Q<Button>("unit-cull-yes").text = Loc.T("Found");
            cullConfirm.RemoveFromClassList("hidden");
            cullConfirm.BringToFront();
            onYes = () =>
            {
                if (copy.group == null) return;
                TerritoryManager.Instance.Found(copy.group, out var message);
                if (message != null) Message?.Invoke(message);
            };
        }

        // Building a biowork, asked first: the group is used up in it
        private void AskBuild()
        {
            var copy = Copy;
            var works = Bioworks.Instance;
            var work = copy?.group != null ? Bioworks.For(copy.group.Definition) : null;
            if (work == null || works == null) return;
            var def = GameDataLoader.GetSpecies(copy.species);
            cullText.text = Loc.F("Have this group of {0} build a {1} here? The group will be used up in it.",
                                  Loc.T(def != null ? def.commonName : copy.species), Loc.T(work.name))
                          + "\n" + Bioworks.Effects(work);
            cullConfirm.Q<Button>("unit-cull-no").text  = Loc.T("Cancel");
            cullConfirm.Q<Button>("unit-cull-yes").text = Loc.T("Build");
            cullConfirm.RemoveFromClassList("hidden");
            cullConfirm.BringToFront();
            onYes = () =>
            {
                if (copy.group == null) return;
                works.Build(copy.group, out var message);
                if (message != null) Message?.Invoke(message);
            };
        }

        // Razing a center or biowork taken over this turn, asked first: it is gone for good
        private void AskRaze()
        {
            var copy = Copy;
            var territory = TerritoryManager.Instance;
            var what = territory != null ? territory.RazeTarget(copy?.group) : null;
            if (what == null) return;
            cullText.text = Loc.F("Raze {0} instead of keeping it? It will be gone for good: no EP, no territory, for you or anyone.", Loc.T(what));
            cullConfirm.Q<Button>("unit-cull-no").text  = Loc.T("Cancel");
            cullConfirm.Q<Button>("unit-cull-yes").text = Loc.T("Raze");
            cullConfirm.RemoveFromClassList("hidden");
            cullConfirm.BringToFront();
            onYes = () =>
            {
                if (copy.group == null) return;
                territory.Raze(copy.group, out var message);
                if (message != null) Message?.Invoke(message);
            };
        }

        private void Confirm()
        {
            var yes = onYes;
            if (yes == null) { DoCull(); return; }
            CloseCull();
            yes();
        }

        public void CloseCull()
        {
            onYes = null;
            cullTarget = null;
            cullConfirm.AddToClassList("hidden");
        }

        private void DoCull()
        {
            var copy = cullTarget;
            CloseCull();
            if (copy?.group == null || Evolution == null) return;
            if (Evolution.Cull(copy, out var message) && message != null) Message?.Invoke(message);
        }

        private const float RefreshEvery = 0.15f;
        private float nextRefresh;

        // Polled every frame: follows the group selected on the map
        public void Update()
        {
            var group = SpeciesColonies.Instance != null ? SpeciesColonies.Instance.Selected : null;
            var copy  = group != null && group.Owner != null && group.Owner.IsHuman && Evolution != null ? Evolution.CopyOf(group) : null;
            bool changed = copy != Copy;
            if (changed)
            {
                Copy = copy;
                panel.EnableInClassList("hidden", copy == null);
                if (copy != null) Evolution.Focus(copy.species); // the trees follow the selected animal
            }
            // a few times a second, not every frame: it works out what the animal could evolve
            // into, where it could breed, its food... (the actions refresh it straight away)
            if (Copy != null && (changed || Time.unscaledTime >= nextRefresh))
            {
                nextRefresh = Time.unscaledTime + RefreshEvery;
                Refresh();
            }
            BreedTip();
            actionButtons.Update();
            typeChips.Update();
        }

        // Why reproducing (or rising, sinking) is greyed out, under the pointer over the button.
        // Polled, because a disabled button gets no pointer events.
        private void BreedTip()
        {
            bool over = false;
            Vector2 at = default;
            string why = null;
            if (Copy != null && root.panel != null && !panel.ClassListContains("hidden"))
            {
                var mouse = Input.mousePosition;
                at = RuntimePanelUtils.ScreenToPanel(root.panel, new Vector2(mouse.x, Screen.height - mouse.y));
                foreach (var (button, blocker) in new[] { (reproduceButton, breedBlocker), (riseButton, riseBlocker), (sinkButton, sinkBlocker), (foundButton, foundBlocker), (buildButton, buildBlocker) })
                    if (!string.IsNullOrEmpty(blocker) && !button.enabledSelf && button.resolvedStyle.display == DisplayStyle.Flex && button.worldBound.Contains(at))
                        why = button == foundButton ? FoundTip(Copy.group, blocker) : blocker; // a center: what it would bring all the same
                over = why != null;
            }
            if (over)
            {
                restTip.text = why;
                restTip.RemoveFromClassList("hidden");
                restTip.BringToFront();
                PlaceTip(root, at);
            }
            else if (breedTipShown) restTip.AddToClassList("hidden");
            breedTipShown = over;
        }

        private void Refresh()
        {
            var def = GameDataLoader.GetSpecies(Copy.species);
            if (def == null) return;
            var tex = SpeciesPortraits.Get(def);
            portrait.style.backgroundImage = tex is UnityEngine.RenderTexture rt ? Background.FromRenderTexture(rt) : new StyleBackground(StyleKeyword.None);
            nameLabel.text = Loc.T(def.commonName);

            var mine  = Evolution.CopiesOf(Copy.group.Owner).Where(c => c.species == Copy.species).ToList();
            int ready = EvolutionData.From(Copy.species).Count(l => Evolution.CanEvolve(l, Copy));
            int total = EvolutionData.From(Copy.species).Count();
            breedBlocker = Evolution.ReproduceBlocker(Copy);
            var breed = Copy.JustBorn ? Loc.T("New this turn: it can act from the next turn")
                      : breedBlocker == null ? Loc.F("can reproduce for {0} EP", Evolution.ReproduceCostFor(Copy))
                      : Loc.F("can't reproduce: {0}", breedBlocker);
            var evolve = total == 0 ? Loc.T("no known descendants")
                       : ready > 0 ? Loc.F(ready == 1 ? "{0} evolution ready" : "{0} evolutions ready", ready)
                       : Loc.F(total == 1 ? "{0} possible evolution" : "{0} possible evolutions", total);
            var copies = Loc.F(mine.Count == 1 ? "{0} copy" : "{0} copies", mine.Count);
            var g = Copy.group;
            var combat = Loc.F("HP {0}/{1}  ·  Attack {2}  ·  Defense {3}  ·  Actions {4}/{5}",
                Mathf.CeilToInt(g.Hp), g.MaxHp, g.Stats.attack, g.Stats.defense, g.ActionsLeft, g.MaxActions);
            if (Diets.Starving(g)) combat += "\n" + Loc.F("No food on its tile or next to it: loses {0}% HP a turn", Mathf.RoundToInt(Diets.StarveLoss * 100f));
            float unsuited = TerrainStress.Of(g, g.Cell);
            if (unsuited > 0f) combat += "\n" + TerrainStress.Describe(unsuited);
            var status = Abilities.Status(g);
            if (status.Length > 0) combat += "\n" + status;
            var acting = AnimalActions.Status(g);
            if (acting.Length > 0) combat += "\n" + acting;
            detailLabel.text = $"{def.scientificName}  ·  {copies}\n{combat}\n{breed}  ·  {evolve}";
            typeChips.Show(g); // its defense types and abilities, as chips with their type icons

            // while its young wait for a tile, the button cancels instead
            bool placing = choosingFor == Copy && SpeciesColonies.Instance != null && SpeciesColonies.Instance.IsChoosingTile;
            if (!placing) choosingFor = null;
            reproduceButton.text = Loc.T(placing ? "Cancel" : "Reproduce");
            reproduceButton.SetEnabled(placing || breedBlocker == null);
            evolveButton.EnableInClassList("ready", ready > 0);
            evolveButton.SetEnabled(total > 0);
            skipButton.SetEnabled(UnitCycle.Instance != null && UnitCycle.Instance.Awaits(Copy.group));
            var group = Copy.group;
            // Station / its undoing, for your own groups
            restButton.style.display = group.Owner != null && group.Owner.IsHuman ? DisplayStyle.Flex : DisplayStyle.None;
            restButton.text = group.Stationed ? Loc.T("Stationed") : Loc.T("Station");
            cullButton.text = Loc.T("Cull");
            cullButton.style.display = restButton.style.display;
            restButton.EnableInClassList("selected", group.Stationed);
            foundBlocker = TerritoryManager.Instance != null ? TerritoryManager.Instance.FoundBlocker(group) : Loc.T("Nothing selected");
            foundButton.text = Loc.T("Found center");
            foundButton.style.display = restButton.style.display;
            foundButton.SetEnabled(foundBlocker == null);
            var work = Bioworks.For(def);
            bool builds = work != null && Bioworks.Instance != null && group.Owner != null && group.Owner.IsHuman;
            buildButton.style.display = builds ? DisplayStyle.Flex : DisplayStyle.None;
            buildBlocker = builds ? Bioworks.Instance.Blocker(group) : null;
            buildButton.text = builds ? Loc.F("Build {0}", Loc.T(work.name)) : "";
            buildButton.SetEnabled(builds && buildBlocker == null);
            bool tunnels = group.Owner != null && group.Owner.IsHuman && Bioworks.TunnelsFrom(group).Count > 0;
            tunnelButton.style.display = tunnels ? DisplayStyle.Flex : DisplayStyle.None;
            tunnelButton.text = Loc.T("Tunnel");
            var razable = group.Owner != null && group.Owner.IsHuman ? TerritoryManager.Instance?.RazeTarget(group) : null;
            razeButton.style.display = razable != null ? DisplayStyle.Flex : DisplayStyle.None;
            razeButton.text = razable != null ? Loc.F("Raze {0}", Loc.T(razable)) : "";
            ShowShift(riseButton, group.LayerAbove, ShiftLabel(group, group.LayerAbove), ref riseBlocker);
            ShowShift(sinkButton, group.LayerBelow, ShiftLabel(group, group.LayerBelow), ref sinkBlocker);
        }

        // What going from the group's layer to `to` is called: into the sky and down from it, up to
        // the sea's surface and down to the seabed, into the ground and back out
        private static string ShiftLabel(ColonyGroup g, MapLayer? to)
        {
            if (to == null) return "";
            var from = g.Layer;
            bool water = g.Cell != null && g.Cell.IsWater;
            if (to == MapLayer.Sky) return "Fly up";
            if (from == MapLayer.Sky) return "Come down";
            if (to == MapLayer.Under) return water ? "Dive" : "Go underground";
            return water ? "Rise to the surface" : "Back to the surface";
        }

        // Rise / Sink only for a group that can go to that layer from its tile; greyed out while
        // the niche there is taken or it has no action left
        private void ShowShift(Button button, MapLayer? to, string label, ref string blocker)
        {
            var group = Copy.group;
            bool can = to.HasValue && group.Owner != null && group.Owner.IsHuman && SpeciesColonies.Instance != null;
            button.style.display = can ? DisplayStyle.Flex : DisplayStyle.None;
            blocker = can ? SpeciesColonies.Instance.ShiftBlocker(group, to.Value) : null;
            button.text = Loc.T(label);
            button.SetEnabled(can && blocker == null);
        }

        // The tip above the pointer, kept inside the screen
        private void PlaceTip(VisualElement root, Vector2 pointer)
        {
            var area = root.worldBound;
            var size = restTip.layout.size;
            float x = pointer.x + 16f, y = pointer.y - (float.IsNaN(size.y) ? 40f : size.y) - 12f;
            if (!float.IsNaN(size.x) && x + size.x > area.xMax - 8f) x = pointer.x - size.x - 16f;
            if (y < area.yMin) y = pointer.y + 24f; // no room above (the buttons along the top): below it
            restTip.style.left = x - area.xMin;
            restTip.style.top  = Mathf.Max(0f, y - area.yMin);
        }

        // A tip that follows the pointer over `target`, if `text` has one (UI Toolkit's own tooltips
        // only show in the Editor). A greyed-out button gets no pointer events: BreedTip says why instead.
        private void Hint(VisualElement target, Func<string> text)
        {
            if (target == null) return;
            target.RegisterCallback<PointerEnterEvent>(e =>
            {
                var t = text();
                if (string.IsNullOrEmpty(t)) return;
                restTip.text = t;
                restTip.RemoveFromClassList("hidden");
                restTip.BringToFront();
                PlaceTip(root, e.position);
            });
            target.RegisterCallback<PointerMoveEvent>(e => PlaceTip(root, e.position));
            target.RegisterCallback<PointerLeaveEvent>(_ => restTip.AddToClassList("hidden"));
        }

        // What the other buttons do: the unit panel's own, and the HUD's nearby (the turn button,
        // the layers, the trees, the period and the menu)
        private void HintOthers()
        {
            string Species() => Copy != null ? Loc.T(GameDataLoader.GetSpecies(Copy.species)?.commonName ?? Copy.species) : null;
            Hint(root.Q("unit-functions"), () => Copy != null ? TreeTip(ProgressionManager.Instance?.Morphology, Species()) : null);
            Hint(root.Q("unit-behaviors"), () => Copy != null ? TreeTip(ProgressionManager.Instance?.Ethology, Species()) : null);
            Hint(reproduceButton, () =>
            {
                if (Copy?.group == null || Evolution == null) return null;
                return Loc.F("Have young: a new group of {0} on a free tile you pick ({1} free now), for {2} EP.",
                             Species(), Evolution.ReproduceCells(Copy).Count, Evolution.ReproduceCostFor(Copy));
            });
            Hint(evolveButton, () =>
            {
                if (Copy == null || Evolution == null) return null;
                var links = EvolutionData.From(Copy.species).ToList();
                return Loc.F("Open the Evolution Tree on this group, to evolve it into a descendant species ({0} of {1} ready now).",
                             links.Count(l => Evolution.CanEvolve(l, Copy)), links.Count);
            });
            Hint(skipButton, () => Loc.T("Sit this turn out: on to the next animal awaiting orders. It can still be given orders this turn."));

            Hint(root.Q("end-turn-button"), () =>
            {
                int waiting = UnitCycle.Instance != null ? UnitCycle.Instance.PendingCount : 0;
                return waiting > 0
                    ? Loc.F("On to the next animal awaiting orders ({0} waiting). Shift+click or Shift+Enter ends the turn regardless.", waiting)
                    : ProgressionManager.Instance is ProgressionManager pm
                        ? Loc.F("End the turn: the world moves on. You earn {0} EP and your animals' upkeep costs {1} EP.", pm.Income, pm.Upkeep)
                        : Loc.T("End the turn: the world moves on.");
            });
            foreach (var (name, layer) in new[] { ("sky-button", MapLayer.Sky), ("surface-button", MapLayer.Surface), ("under-button", MapLayer.Under) })
                Hint(root.Q(name), () => Loc.F("Show the {0} layer. Each layer has animals and territory of its own: holding the ground doesn't hold the sky above it or the burrows below.", LayerName(layer)));
            string Focused() => ProgressionManager.Instance?.Species is SpeciesDefinition s ? Loc.T(s.commonName) : null;
            Hint(root.Q("morphology-button"), () => TreeTip(ProgressionManager.Instance?.Morphology, Focused()));
            Hint(root.Q("ethology-button"), () => TreeTip(ProgressionManager.Instance?.Ethology, Focused()));
            Hint(root.Q("zoology-button"), () => Loc.F("Open the Evolution Tree: where your species come from and what they can evolve into ({0} of your groups can evolve now).",
                                                       ThemedButtons.HumanCopies.Count(c => ThemedButtons.EvolutionReady(new[] { c }))));
            Hint(root.Q("age-button"), () => Loc.T("Geologic time: this period, the world's climate and the periods ahead."));
            Hint(root.Q("menu-button"), () => Loc.T("The pause menu: save, load, settings and the encyclopedia (Esc)."));
            Hint(root.Q("ep-label"), EpTip);
        }

        // The EP in the top bar: how the next turn's change is worked out (ProgressionManager.Income
        // and Upkeep), term by term: each habitat center's landforms, the bioworks, both times the
        // difficulty and the period; the items and realm abilities that earn EP; the groups' upkeep
        private static string EpTip()
        {
            var pm = ProgressionManager.Instance;
            var human = Players.PlayerManager.Instance != null ? Players.PlayerManager.Instance.Human : null;
            if (pm == null || human == null) return null;
            float share = GameOptions.IncomeShare, factor = EpCosts.Factor;
            string Times(int points) => share == 1f
                ? Loc.F("{0} × {1} (period) = {2}", points, factor.ToString("0.##"), Bioworks.IncomeFor(points, true))
                : Loc.F("{0} × {1} (difficulty) × {2} (period) = {3}", points, share.ToString("0.##"), factor.ToString("0.##"), Bioworks.IncomeFor(points, true));
            var lines = new List<string> { Loc.F("EP {0}: next turn {1}", pm.EvolutionPoints, pm.NetIncome >= 0 ? "+" + pm.NetIncome : "−" + -pm.NetIncome) };

            var centers = TerritoryManager.Instance != null
                ? TerritoryManager.Instance.Centers.Where(c => c.Owner != null && c.Owner.Index == human.Index).ToList()
                : new List<HabitatCenter>();
            if (centers.Count > 0)
            {
                lines.Add("");
                lines.Add(Loc.F("Habitat centers: {0} + {1} for each landform in range", HabitatCenter.CenterBasePoints, HabitatCenter.PointsPerLandform));
                foreach (var c in centers)
                    lines.Add("   " + Loc.F("{0}: {1} + {2} × {3} landforms = {4}", Loc.T(c.Name), HabitatCenter.CenterBasePoints,
                                                HabitatCenter.PointsPerLandform, c.Landforms.Count, c.Points));
                lines.Add("   " + Times(centers.Sum(c => c.Points)));
            }
            var works = Bioworks.Instance != null ? Bioworks.Instance.Of(human).ToList() : new List<Biowork>();
            if (works.Count > 0)
            {
                int points = works.Sum(Bioworks.Instance.Points);
                lines.Add(Loc.F("Bioworks ({0}): {1}", works.Count, points > 0 ? Times(points) : "0"));
            }
            int items = EvolutionManager.Instance != null ? TraitBonuses.Income(-1, EvolutionManager.Instance.HumanSpecies) : 0;
            if (items > 0) lines.Add(Loc.F("Functions and Behaviors: +{0}", items));
            int realm = RealmAbilities.Income(human);
            if (realm > 0) lines.Add(Loc.F("Realm abilities: +{0}", realm));
            lines.Add(Loc.F("Income: +{0}", pm.Income));

            // Upkeep by species, the costliest first
            var groups = SpeciesColonies.Instance != null
                ? SpeciesColonies.Instance.Groups.Where(g => g != null && g.Definition != null && g.Owner != null && g.Owner.Index == human.Index).ToList()
                : new List<ColonyGroup>();
            if (groups.Count > 0)
            {
                lines.Add("");
                lines.Add(Loc.F("Upkeep: −{0} ({1} groups, ⅓ EP a group for each Functions and Behaviors item of its species; none in its own habitats or on a habitat center)", pm.Upkeep, groups.Count));
                var bySpecies = groups.GroupBy(g => g.Definition)
                                      .Select(s => (def: s.Key, count: s.Count(), items: Upkeep.Items(s.Key), ep: s.Sum(g => Upkeep.Exact(g))))
                                      .OrderByDescending(s => s.ep).ToList();
                const int Shown = 6;
                foreach (var s in bySpecies.Take(Shown))
                    lines.Add("   " + Loc.F("{0} ×{1}, {2} items: −{3}", Loc.T(s.def.commonName), s.count, s.items, Upkeep.Text(s.ep)));
                if (bySpecies.Count > Shown)
                    lines.Add("   " + Loc.F("{0} other species: −{1}", bySpecies.Count - Shown, Upkeep.Text(bySpecies.Skip(Shown).Sum(s => s.ep))));
            }
            return string.Join("\n", lines);
        }

        // A Functions / Behaviors tree's button: what it opens, and how far the species has come in it
        private static string TreeTip(ProgressionTree tree, string species)
        {
            var p = ProgressionManager.Instance;
            if (p == null || tree == null || species == null) return null;
            var its = tree.Nodes.Where(n => p.CanAcquire(tree, n)).ToList();
            int had = its.Count(n => tree.IsUnlocked(n.id));
            return tree == p.Morphology
                ? Loc.F("Open the Functions tree of the {0}: the body parts and functions it acquires by living through their tasks ({1} of {2} acquired).", species, had, its.Count)
                : Loc.F("Open the Behaviors tree of the {0}: the behaviors it acquires by living through their tasks ({1} of {2} acquired).", species, had, its.Count);
        }

        // What founding a center where `g` stands would bring, and cost (and why it can't, `blocker`):
        // the Found button's tip and its confirmation
        private static string FoundTip(ColonyGroup g, string blocker)
        {
            var territory = TerritoryManager.Instance;
            if (g?.Cell == null || g.Owner == null || territory == null) return blocker;
            var owner = g.Owner;
            var lines = new List<string>();
            if (blocker != null) lines.Add(Loc.F("Can't found a center here: {0}", blocker));
            lines.Add(TerritoryManager.Keeps(g)
                ? Loc.F("Cost: {0} EP, and the group stays.", EvolutionManager.Instance.FoundCost(g))
                : Loc.T("Cost: this group, which settles down into the center for good."));
            var (landforms, plants, income, heal) = territory.Preview(g.Cell, g.HoldLayer, owner);
            int extra = RealmAbilities.AssemblyExtra(owner, income); // gondwana_assembly
            var ep = landforms.Count == 0 ? Loc.F("+{0} EP each turn", income + extra)
                   : Loc.F("+{0} EP each turn, for the {1} landforms around it ({2})", income + extra, landforms.Count, string.Join(", ", landforms.Select(Loc.T)));
            if (extra > 0) ep += " " + Loc.F("(+{0} of it from {1})", extra, RealmAbilities.Name(owner, RealmAbilities.GondwanaAssembly));
            lines.Add(ep);
            lines.Add(Loc.F("Territory: {0} tiles in the {1} layer", territory.ClaimPreview(g.Cell, g.HoldLayer, owner), LayerName(g.HoldLayer)));
            if (plants > 0)
                lines.Add(Loc.F("{0} plant species: your stationed animals in its range heal {1}% more of their HP a turn", plants, Mathf.RoundToInt(heal * 100f)));
            lines.Add(Loc.T("On its tile every animal is fed and takes no harm from unsuited ground")); // Diets, TerrainStress
            lines.Add(Loc.T("Bioworks can be built in its range, and widen it"));
            // realm abilities that hang on the centers
            if (RealmAbilities.Has(owner, RealmAbilities.Holarctic))
                lines.Add(Loc.F("{0}: your young can be born on it and next to it", RealmAbilities.Name(owner, RealmAbilities.Holarctic)));
            if (RealmAbilities.Has(owner, RealmAbilities.FedAround))
                lines.Add(Loc.F("{0}: your animals next to it are fed too", RealmAbilities.Name(owner, RealmAbilities.FedAround)));
            if (RealmAbilities.Has(owner, "silk_road_corridor"))
                lines.Add(Loc.F("{0}: moving onto it and the tiles next to it takes no action", RealmAbilities.Name(owner, "silk_road_corridor")));
            if (RealmAbilities.Has(owner, RealmAbilities.CoreUpkeepFree))
                lines.Add(Loc.F("{0}: your animals on it and next to it cost no EP upkeep", RealmAbilities.Name(owner, RealmAbilities.CoreUpkeepFree))); // (RealmAbilities.UpkeepFree)
            lines.Add(Loc.F("Centers in a layer must be more than {0} tiles apart. A rival's animal walking onto it takes it over.", TerritoryManager.MinCenterGap));
            return string.Join("\n", lines);
        }

        private static float HealShare(ColonyGroup g) =>
            (ColonyGroup.HealPerTurn * (Abilities.Has(g, Abilities.Regeneration) ? 2f : 1f) + g.CenterHeal) * Bioworks.HealFactor(g);

        private void ShowTree(ProgressionTree tree)
        {
            if (Copy == null || tree == null) return;
            Evolution.Focus(Copy.species);
            OpenTree?.Invoke(tree);
        }

        // The young go where the player says: the free neighbouring tiles are marked, and clicking
        // one of them places them there (any other click, or the button again, cancels)
        private OwnedCopy choosingFor; // the copy whose young are waiting for a tile
        private void OnReproduce()
        {
            if (Copy == null || SpeciesColonies.Instance == null) return;
            if (choosingFor == Copy && SpeciesColonies.Instance.IsChoosingTile)
            {
                SpeciesColonies.Instance.CancelChoosing();
                choosingFor = null;
                return;
            }
            var copy  = Copy;
            var cells = Evolution.ReproduceCells(copy);
            if (cells.Count == 0 || Evolution.TurnsUntilReproduce(copy) > 0)
            {
                Evolution.Reproduce(copy, out var why); // says why not
                if (why != null) Message?.Invoke(why);
                return;
            }
            SpeciesColonies.Instance.ChooseTile(cells, cell =>
            {
                choosingFor = null;
                Evolution.Reproduce(copy, out var message, cell);
                if (message != null) Message?.Invoke(message);
            });
            if (SpeciesColonies.Instance.IsChoosingTile) choosingFor = copy;
            Message?.Invoke(Loc.T("Click a marked tile to place the young"));
        }

        // Through the tunnels: pick which of the player's other ant nests (Bioworks.TunnelsFrom)
        private void AskTunnel()
        {
            var g = Copy?.group;
            var cells = Bioworks.TunnelsFrom(g);
            if (g == null || cells.Count == 0 || SpeciesColonies.Instance == null) return;
            SpeciesColonies.Instance.ChooseTile(cells, cell =>
            {
                if (SpeciesColonies.Instance.Tunnel(g, cell)) Message?.Invoke(Loc.F("The {0} went through the tunnels", Loc.T(g.Definition.commonName)));
            });
            Message?.Invoke(Loc.T("Click one of your ant nests to go to"));
        }
    }
}
