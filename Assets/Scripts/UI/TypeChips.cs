using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.World;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // The selected animal's abilities and defense types on the unit panel, under its details: a row
    // of chips, each with its type's icon (DamageTypes: a round badge for an attack type, a shield
    // for a defense type) and name; an ability without a type has a badge by what it is about
    // (AbilityIcon: moving, sensing, breeding or else), amber if it is an action, slate if always on. Hovering one says what it does and how its type stands against
    // the others. Polled like the action buttons, as runtime panels show no tooltips.
    public class TypeChips
    {
        private readonly VisualElement root, row;
        private readonly Label tip;
        private readonly List<(VisualElement chip, string text)> chips = new();
        private string shownKey;

        // after: the element the row goes under
        public TypeChips(VisualElement root, VisualElement after)
        {
            this.root = root;
            row = new VisualElement { name = "unit-types", pickingMode = PickingMode.Ignore };
            row.AddToClassList("unit-types");
            var parent = after?.parent;
            if (parent != null) parent.Insert(parent.IndexOf(after) + 1, row);
            tip = new Label { pickingMode = PickingMode.Ignore };
            tip.AddToClassList("zoology-tip");
            tip.AddToClassList("hidden");
            root.Add(tip);
        }

        // An icon of the type, for other elements (the action buttons)
        public static VisualElement Icon(string type, float size)
        {
            var icon = new VisualElement { pickingMode = PickingMode.Ignore };
            icon.AddToClassList("type-icon");
            icon.style.width = size;
            icon.style.height = size;
            icon.style.flexShrink = 0;
            var tex = DamageTypes.Icon(type);
            if (tex != null) icon.style.backgroundImage = new StyleBackground(tex);
            return icon;
        }

        // The abilities without a type that are about moving, sensing (seeing, being seen) or breeding:
        // each kind has a badge outline of its own (tools/type_icons/make_ability_icons.py)
        private static readonly Dictionary<string, string> AbilityKinds = new()
        {
            [Abilities.Sprint] = "move", ["flagellum"] = "move",
            [Abilities.KeenEyes] = "sense", [Abilities.Vigilance] = "sense", [Abilities.Camouflage] = "sense",
            [Abilities.Prolific] = "breed",
        };

        // An ability's icon: its type's, or else the badge of its kind, active (an action of its own,
        // AnimalActions) or passive
        public static string AbilityIcon(AbilityDefinition a)
        {
            if (a == null) return null;
            if (!string.IsNullOrEmpty(a.type)) return a.type;
            bool active = AnimalActions.All.Any(x => x.ability == a.id);
            return "ability_" + (AbilityKinds.TryGetValue(a.id, out var kind) ? kind : "default") + (active ? "_active" : "_passive");
        }

        // An action's icon: its attack type's, or else the active badge of the ability it comes with
        public static string ActionIcon(ActionDefinition a)
        {
            if (a == null) return null;
            if (!string.IsNullOrEmpty(a.type)) return a.type;
            var ability = string.IsNullOrEmpty(a.ability) ? null : Abilities.Get(a.ability);
            return ability != null && string.IsNullOrEmpty(ability.type) ? AbilityIcon(ability) : "ability_default_active";
        }

        // What a type is and how it stands against the others, for a tip
        public static string About(string type)
        {
            var t = DamageTypes.Get(type);
            if (t == null) return "";
            string kind = DamageTypes.IsAttack(type) ? Loc.F("Attack type: {0}", Loc.T(t.name)) : Loc.F("Defense type: {0}", Loc.T(t.name));
            return kind + "\n" + DamageTypes.Describe(t);
        }

        // Shows the group's abilities and defenses (rebuilt only when they change)
        public void Show(ColonyGroup g)
        {
            var def = g?.Definition;
            var abilities = g != null ? Abilities.Of(g).ToList() : new List<AbilityDefinition>(); // (and those its player's items give it)
            var defenses = g != null ? DamageTypes.DefensesOf(g) : new List<DamageTypeDefinition>();
            string key = def == null ? "" : def.id + "|" + string.Join(",", abilities.Select(a => a.id + (Abilities.Has(g, a.id) ? "" : "-")))
                                                   + "|" + string.Join(",", defenses.Select(d => d.id)) + "|" + Loc.Current;
            if (key == shownKey) return;
            shownKey = key;
            row.Clear();
            chips.Clear();
            if (def == null) return;
            foreach (var d in defenses)
                Add(d.id, Loc.T(d.name), About(d.id), true);
            foreach (var a in abilities)
            {
                bool locked = !Abilities.Has(g, a.id);
                string text = Loc.T(a.name) + (locked ? " " + Loc.T("(locked)") : "");
                string about = Loc.T(a.description) + (string.IsNullOrEmpty(a.type) ? "" : "\n\n" + About(a.type));
                Add(AbilityIcon(a), text, about, false, locked);
            }
        }

        private void Add(string type, string text, string about, bool defense, bool locked = false)
        {
            var chip = new VisualElement();
            chip.AddToClassList("unit-type-chip");
            if (defense) chip.AddToClassList("defense");
            if (locked) chip.AddToClassList("locked");
            if (!string.IsNullOrEmpty(type)) chip.Add(Icon(type, 20f));
            var label = new Label(text) { pickingMode = PickingMode.Ignore };
            chip.Add(label);
            row.Add(chip);
            chips.Add((chip, about));
        }

        // Polled every frame with the unit panel: the tip of the chip under the pointer
        public void Update()
        {
            string text = null;
            Vector2 at = default;
            if (root.panel != null && chips.Count > 0 && row.resolvedStyle.display == DisplayStyle.Flex)
            {
                var mouse = Input.mousePosition;
                at = RuntimePanelUtils.ScreenToPanel(root.panel, new Vector2(mouse.x, Screen.height - mouse.y));
                foreach (var (chip, about) in chips)
                    if (chip.worldBound.Contains(at)) { text = about; break; }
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
