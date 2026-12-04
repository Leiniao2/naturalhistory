using System;
using System.Collections.Generic;
using NaturalHistory.Core;
using NaturalHistory.World;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // The selected animal's special actions (World/AnimalActions) on the unit panel: one button each,
    // in a row of their own between the two rows of usual actions, laid out like them (the
    // unit-actions class: same width, left-aligned), with gold lettering. A greyed-out button counts down
    // the turns until it is ready again; hovering one says what it does, or why it can't be used now.
    // An action aimed at a foe marks the tiles it can be aimed at; clicking one of them uses it there.
    public class ActionButtons
    {
        private static readonly Color Gold = new(0.98f, 0.82f, 0.45f);

        private readonly VisualElement root, row;
        private readonly Label tip;
        private readonly Func<ColonyGroup> group;
        private readonly Action<string> message;
        private readonly List<(Button button, ActionDefinition action)> buttons = new();
        private ColonyGroup shownFor;
        private int shownCount = -1;

        // root: the HUD; before: the row of the unit panel's buttons, which this row goes above
        public ActionButtons(VisualElement root, VisualElement before, Func<ColonyGroup> group, Action<string> message)
        {
            this.root = root;
            this.group = group;
            this.message = message;
            row = new VisualElement { name = "unit-special-actions" };
            row.AddToClassList("unit-actions");
            row.AddToClassList("unit-actions-minor"); // the row gap
            row.style.flexWrap = Wrap.Wrap;
            if (before?.parent != null) before.parent.Insert(before.parent.IndexOf(before), row);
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
            if (g != shownFor || actions.Count != shownCount) Rebuild(g, actions);
            row.style.display = buttons.Count > 0 ? DisplayStyle.Flex : DisplayStyle.None;
            foreach (var (button, a) in buttons)
            {
                int wait = AnimalActions.CooldownLeft(g, a);
                button.text = wait > 0 ? $"{Loc.T(a.name)} ({wait})" : Loc.T(a.name);
                button.style.fontSize = button.text.Length > 14 ? 12 : 15; // long names still fit the 136 px button
                button.SetEnabled(AnimalActions.Blocker(g, a) == null);
            }
            Tip(g);
        }

        private void Rebuild(ColonyGroup g, List<ActionDefinition> actions)
        {
            row.Clear();
            buttons.Clear();
            shownFor = g;
            shownCount = actions.Count;
            foreach (var a in actions)
            {
                var action = a;
                var button = new Button(() => Click(action)) { name = "unit-action-" + a.id };
                button.AddToClassList("unit-button");
                button.style.color = Gold;
                row.Add(button);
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
                    var why = AnimalActions.Blocker(g, a);
                    if (why != null) text += "\n" + Loc.F("Not now: {0}", why);
                    else text += "\n" + Loc.F(a.cooldown == 1 ? "Then ready again next turn." : "Then ready again in {0} turns.", a.cooldown);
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
