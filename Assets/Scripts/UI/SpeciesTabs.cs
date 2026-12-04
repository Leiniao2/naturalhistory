using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // A row of tabs along the top of the Functions, Behaviors and Evolution Tree panels, one per
    // species of yours (painting and name): shows whose trees are open, and a click switches to
    // another of your species. It can start with a tab of its own (`leading`, e.g. the Evolution
    // Tree's whole tree), picked as Leading.
    public class SpeciesTabs
    {
        public const string Leading = "*"; // what Picked and Refresh call the leading tab

        private readonly VisualElement row;
        private readonly string leading;
        private readonly List<string> shown = new();

        public event Action<string> Picked;

        public SpeciesTabs(VisualElement row, string leading = null)
        {
            this.row = row;
            this.leading = leading;
            Loc.Changed += () => shown.Clear(); // names in the new language on the next Refresh
        }

        // current: the species to light up (null for none, e.g. browsing a species that isn't yours)
        public void Refresh(string current)
        {
            var species = EvolutionManager.Instance?.HumanSpecies.ToList() ?? new List<string>();
            if (!species.SequenceEqual(shown) || row.childCount != species.Count + (leading != null ? 1 : 0)) Rebuild(species);
            foreach (var tab in row.Children())
                tab.EnableInClassList("selected", (string)tab.userData == current);
        }

        private void Rebuild(List<string> species)
        {
            shown.Clear();
            shown.AddRange(species);
            row.Clear();
            if (leading != null)
            {
                var tab = new Button(() => Picked?.Invoke(Leading)) { userData = Leading }.WithClass("species-tab").WithClass("species-tab-leading");
                var pic = new VisualElement { pickingMode = PickingMode.Ignore }.WithClass("species-tab-portrait");
                pic.style.backgroundImage = new StyleBackground(UiIcons.Upgrade);
                tab.Add(pic);
                tab.Add(new Label(Loc.T(leading)) { pickingMode = PickingMode.Ignore }.WithClass("species-tab-name"));
                row.Add(tab);
            }
            foreach (var id in species)
            {
                var def = GameDataLoader.GetSpecies(id);
                if (def == null) continue;
                var captured = id;
                var tab = new Button(() => Picked?.Invoke(captured)) { userData = id }.WithClass("species-tab");
                var pic = new VisualElement { pickingMode = PickingMode.Ignore }.WithClass("species-tab-portrait");
                var painting = SpeciesPortraits.Painting(def);
                if (painting != null) pic.style.backgroundImage = Background.FromTexture2D(painting);
                else if (SpeciesPortraits.Get(def) is UnityEngine.RenderTexture rt) pic.style.backgroundImage = Background.FromRenderTexture(rt);
                tab.Add(pic);
                tab.Add(new Label(Loc.T(def.commonName)) { pickingMode = PickingMode.Ignore }.WithClass("species-tab-name"));
                row.Add(tab);
            }
        }
    }
}
