using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Players;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // The New Game screen's "Starting animals" page (PlayersPanel): your three animals in slots on
    // top, the starting period's options (StarterChoices) as cards below. Clicking a slot selects it;
    // clicking a card puts that animal in the selected slot and moves on to the next one, so the
    // same animal can fill more than one. Animals of your realm are marked. Edits the human's
    // PlayerSetup.starters.
    public class StarterPicker
    {
        private readonly VisualElement slots;
        private readonly ScrollView options;
        private readonly Label note, description;
        private readonly Func<PlayerSetup> you;
        private int slot;

        public StarterPicker(VisualElement root, Func<PlayerSetup> you)
        {
            this.you    = you;
            slots       = root.Q("setup-starter-slots");
            options     = root.Q<ScrollView>("setup-starter-options");
            note        = root.Q<Label>("setup-starter-note");
            description = root.Q<Label>("setup-starter-description");
            root.Q<Button>("setup-starters-suggest").clicked += () =>
            {
                var setup = you();
                if (setup != null) setup.starters = StarterChoices.Defaults(Age, setup.faction);
                slot = 0;
                Refresh();
            };
        }

        private static GeologicalAge Age =>
            Enum.TryParse(GameOptions.Next.startAge, true, out GeologicalAge a) ? a : GeologicalAge.Ediacaran;

        // Fits your choice to the period and realm (StarterChoices.Fit) and redraws the page
        public void Refresh()
        {
            var setup = you();
            if (setup == null || slots == null) return;
            var age = Age;
            setup.starters = StarterChoices.Fit(setup.starters, age, setup.faction);
            slot = Mathf.Clamp(slot, 0, Mathf.Max(0, setup.starters.Count - 1));
            var period = Loc.T(GameDataLoader.GetAge(age.ToString())?.displayName ?? age.ToString());
            var all = StarterChoices.Options(age, setup.faction);
            bool founders = age <= GeologicalAge.Ediacaran;
            note.text = founders
                ? Loc.F("In the {0} everyone begins with the three founding protists, one from each deep branch of the eukaryotes.", period)
                : Loc.F("{0} animals that first appear in the {1}, at the base of their branches of the tree, those that can live off their habitat alone first. Similar animals are shown once, as the one from your realm if there is one. The same animal can fill more than one slot.", all.Count, period);

            slots.Clear();
            for (int i = 0; i < setup.starters.Count; i++)
            {
                int index = i;
                var def = GameDataLoader.GetSpecies(setup.starters[i]);
                var card = Card(def, setup.faction, () => { slot = index; Refresh(); }).WithClass("setup-starter-slot");
                card.EnableInClassList("selected", i == slot && !founders);
                card.SetEnabled(!founders);
                card.Insert(0, new Label((i + 1).ToString()) { pickingMode = PickingMode.Ignore }.WithClass("setup-starter-number"));
                slots.Add(card);
            }

            var offset = options.scrollOffset;
            options.Clear();
            options.EnableInClassList("hidden", founders);
            var cards = new VisualElement().WithClass("setup-starter-cards");
            foreach (var def in all)
            {
                var captured = def;
                var card = Card(def, setup.faction, () => Pick(captured)).WithClass("setup-starter");
                card.EnableInClassList("chosen", setup.starters.Contains(def.id));
                card.RegisterCallback<PointerEnterEvent>(_ => Describe(captured));
                cards.Add(card);
            }
            options.Add(cards);
            options.schedule.Execute(() => options.scrollOffset = offset); // once laid out again
            Describe(GameDataLoader.GetSpecies(setup.starters.ElementAtOrDefault(slot)));
        }

        private void Pick(SpeciesDefinition def)
        {
            var setup = you();
            if (setup?.starters == null || setup.starters.Count == 0) return;
            setup.starters[slot] = def.id;
            slot = (slot + 1) % setup.starters.Count;
            Refresh();
        }

        private void Describe(SpeciesDefinition def)
        {
            if (description == null) return;
            var scroll = description.GetFirstAncestorOfType<ScrollView>(); // a new animal's text from its start
            if (scroll != null) scroll.scrollOffset = Vector2.zero;
            description.text = def == null ? "" : $"{Loc.T(def.commonName)}  ·  {def.scientificName}  ·  {Loc.T(def.group)}\n{Loc.T(def.description)}";
        }

        // Portrait, name, group, and a mark for animals of your realm
        private static Button Card(SpeciesDefinition def, string faction, Action clicked)
        {
            var card = new Button(clicked);
            if (def == null) return card;
            var pic = new VisualElement { pickingMode = PickingMode.Ignore }.WithClass("setup-starter-portrait");
            var painting = SpeciesPortraits.Painting(def);
            if (painting != null) pic.style.backgroundImage = Background.FromTexture2D(painting);
            else if (SpeciesPortraits.Get(def) is RenderTexture rt) pic.style.backgroundImage = Background.FromRenderTexture(rt);
            card.Add(pic);
            var text = new VisualElement { pickingMode = PickingMode.Ignore }.WithClass("setup-starter-text");
            text.Add(new Label(Loc.T(def.commonName)) { pickingMode = PickingMode.Ignore }.WithClass("setup-starter-name"));
            text.Add(new Label(Loc.T(def.group)) { pickingMode = PickingMode.Ignore }.WithClass("setup-starter-group"));
            if (StarterChoices.FromRealm(def, faction))
                text.Add(new Label(Loc.T("From your realm")) { pickingMode = PickingMode.Ignore }.WithClass("setup-starter-realm"));
            card.Add(text);
            card.tooltip = def.scientificName;
            return card;
        }
    }
}
