using System;
using System.Collections.Generic;
using NaturalHistory.Core;
using NaturalHistory.World;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // The selected animal's special actions (World/AnimalActions) on the unit panel: one button each,
    // in the row of the less used actions, ahead of them and like them (same width), with gold
    // lettering. Each can be used once a turn (AnimalActions.UsedThisTurn); hovering one says what
    // it does, or why it can't be used now.
    // An action aimed at a foe marks the tiles it can be aimed at; clicking one of them uses it there.
    public class ActionButtons
    {
        private static readonly Color Gold = new(0.98f, 0.82f, 0.45f);

        private readonly VisualElement root, row, before;
        private readonly Label tip;
        private readonly Func<ColonyGroup> group;
        private readonly Action<string> message;
        private readonly List<(Button button, ActionDefinition action)> buttons = new();
        private ColonyGroup shownFor;
        private int shownCount = -1;

        // root: the HUD; before: the unit panel's button the actions go ahead of, in its row
        public ActionButtons(VisualElement root, VisualElement before, Func<ColonyGroup> group, Action<string> message)
        {
            this.root = root;
            this.group = group;
            this.message = message;
            this.before = before;
            row = before?.parent;
            tip = new Label { pickingMode = PickingMode.Ignore };
            tip.AddToClassList("zoology-tip");
            tip.AddToClassList("hidden");
            root.Add(tip);
        }

        // Polled every frame with the unit panel
        public void Update()
        {
            var g = group();
            var actions = g != null && g.Owner != null && g.Owner.IsHuman ? AnimalActions.Of(g) : new List<ActionDefinition>();
            bool rebuilt = g != shownFor || actions.Count != shownCount;
            if (rebuilt) Rebuild(g, actions);
            Tip(g);
            if (!rebuilt && Time.unscaledTime < nextCheck) return; // what blocks each action: a few times a second
            nextCheck = Time.unscaledTime + 0.15f;
            foreach (var (button, a) in buttons)
            {
                button.text = Loc.T(a.name);
                button.style.fontSize = button.text.Length > 14 ? 12 : 15; // long names still fit the 136 px button
                button.SetEnabled(AnimalActions.Blocker(g, a) == null);
            }
        }
        private float nextCheck;

        private void Rebuild(ColonyGroup g, List<ActionDefinition> actions)
        {
            foreach (var (old, _) in buttons) old.RemoveFromHierarchy();
            buttons.Clear();
            shownFor = g;
            shownCount = actions.Count;
            foreach (var a in actions)
            {
                var action = a;
                var button = new Button(() => Click(action)) { name = "unit-action-" + a.id };
                button.AddToClassList("unit-button");
                button.AddToClassList("typed-action");
                button.style.color = Gold;
                button.Add(TypeChips.Icon(TypeChips.ActionIcon(a), 18f)); // its attack type (DamageTypes), or the badge of an action without one
                row?.Insert(row.IndexOf(before), button);
                buttons.Add((button, a));
            }
        }

        private void Click(ActionDefinition a)
        {
            var g = group();
            var colonies = SpeciesColonies.Instance;
            if (g == null || colonies == null) return;
            if (!a.Targeted)
            {
                if (!AnimalActions.Use(g, a, null, out var why) && why != null) message?.Invoke(why); // done: reported by Combat
                return;
            }
            var tiles = AnimalActions.Targets(g, a);
            if (tiles.Count == 0) { message?.Invoke(Loc.T("No foe next to it")); return; }
            colonies.ChooseTile(tiles, cell =>
            {
                if (!AnimalActions.Use(g, a, cell, out var why) && why != null) message?.Invoke(why);
            });
            message?.Invoke(Loc.F("Click a marked tile to use {0}", Loc.T(a.name)));
        }

        // What the action under the pointer does, and why it is greyed out. Polled, because a
        // disabled button gets no pointer events.
        private void Tip(ColonyGroup g)
        {
            string text = null;
            Vector2 at = default;
            if (g != null && root.panel != null && buttons.Count > 0)
            {
                var mouse = Input.mousePosition;
                at = RuntimePanelUtils.ScreenToPanel(root.panel, new Vector2(mouse.x, Screen.height - mouse.y));
                foreach (var (button, a) in buttons)
                {
                    if (button.resolvedStyle.display != DisplayStyle.Flex || !button.worldBound.Contains(at)) continue;
                    text = Loc.T(a.description);
                    if (!string.IsNullOrEmpty(a.type)) text += "\n\n" + TypeChips.About(a.type);
                    var why = AnimalActions.Blocker(g, a);
                    if (why != null) text += "\n" + Loc.F("Not now: {0}", why);
                }
            }
            if (text == null) { tip.AddToClassList("hidden"); return; }
            tip.text = text;
            tip.RemoveFromClassList("hidden");
            tip.BringToFront();
            var area = root.worldBound;
            var size = tip.layout.size;
            float x = at.x + 16f, y = at.y - (float.IsNaN(size.y) ? 40f : size.y) - 12f;
            if (!float.IsNaN(size.x) && x + size.x > area.xMax - 8f) x = at.x - size.x - 16f;
            tip.style.left = x - area.xMin;
            tip.style.top = Mathf.Max(0f, y - area.yMin);
        }
    }
}
