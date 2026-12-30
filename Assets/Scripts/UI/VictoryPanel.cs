using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Players;
using NaturalHistory.Progression;
using NaturalHistory.Territory;
using NaturalHistory.World;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // The ways to win (Progression/Victory), from the Victory button at the top left of the map:
    // a tab for each of the four, saying how it is won and how far you have come, and where the
    // rivals stand. Refreshed while open as the turns go by. Pictures where there are some: the
    // wonders as cards with their paintings, the way to Homo sapiens as a chain of species cards, the
    // rivals' cradles with their emblems; in colour what is yours already, grey what isn't yet.
    public class VictoryPanel
    {
        private static readonly VictoryKind[] Kinds = { VictoryKind.Wisdom, VictoryKind.Dominion, VictoryKind.Wonders, VictoryKind.Panorama };

        private readonly VisualElement overlay, tabs;
        private readonly Label title, winner, how;
        private readonly ScrollView body;
        private readonly Button button;
        private readonly Dictionary<VictoryKind, Button> tabButtons = new();
        private VictoryKind shown = VictoryKind.Wisdom;

        public bool IsOpen => !overlay.ClassListContains("hidden");

        public VictoryPanel(VisualElement root)
        {
            // the button, above the players' chips (its own element: PlayersPanel.RefreshBar empties their bar)
            button = new Button { name = "victory-button" }.WithClass("hud-button").WithClass("victory-button");
            var bar = root.Q("players-bar");
            if (bar?.parent != null) bar.parent.Insert(bar.parent.IndexOf(bar), button); else root.Add(button); // (the bar is in the menus' own root, not the document's)

            overlay = new VisualElement { name = "victory-overlay" }.WithClass("overlay").WithClass("hidden");
            var panel = new VisualElement().WithClass("panel").WithClass("faction-panel").WithClass("victory-panel");
            overlay.Add(panel);
            var header = new VisualElement().WithClass("tree-header");
            title = new Label().WithClass("panel-title").WithClass("tree-title");
            header.Add(title);
            header.Add(new Button(Close) { text = "✕" }.WithClass("close-button"));
            panel.Add(header);
            winner = new Label().WithClass("victory-winner");
            panel.Add(winner);
            tabs = new VisualElement().WithClass("encyclopedia-tabs");
            foreach (var kind in Kinds)
            {
                var k = kind;
                var tab = new Button(() => Show(k)).WithClass("encyclopedia-tab");
                tabButtons[kind] = tab;
                tabs.Add(tab);
            }
            panel.Add(tabs);
            how = new Label().WithClass("age-description").WithClass("victory-how");
            panel.Add(how);
            body = new ScrollView(ScrollViewMode.Vertical).WithClass("faction-animals");
            body.horizontalScrollerVisibility = ScrollerVisibility.Hidden;
            panel.Add(body);
            root.Add(overlay);

            Loc.Changed += OnLanguageChanged;
            if (TurnManager.Instance != null) TurnManager.Instance.OnTurnBegin += OnTurnBegin;
            Victory.WonderReached += OnWonder;
            OnLanguageChanged();
        }

        public void Dispose()
        {
            Loc.Changed -= OnLanguageChanged;
            if (TurnManager.Instance != null) TurnManager.Instance.OnTurnBegin -= OnTurnBegin;
            Victory.WonderReached -= OnWonder;
        }

        public void Toggle() { if (IsOpen) Close(); else Open(); }

        public void Open()
        {
            overlay.RemoveFromClassList("hidden");
            overlay.BringToFront();
            Refresh();
        }

        public void Close() => overlay.AddToClassList("hidden");

        private void Show(VictoryKind kind)
        {
            shown = kind;
            Refresh();
        }

        private void OnLanguageChanged()
        {
            button.text = Loc.T("Victory");
            title.text = Loc.T("Ways to win");
            foreach (var (kind, tab) in tabButtons) tab.text = Victory.Name(kind);
            if (IsOpen) Refresh();
        }

        private void OnTurnBegin(int turn) { if (IsOpen) Refresh(); }
        private void OnWonder(Player p, WonderDefinition w) { if (IsOpen) Refresh(); }

        // ---------- Contents ----------

        private static Player Human => PlayerManager.Instance?.Human;

        public void Refresh()
        {
            foreach (var (kind, tab) in tabButtons) tab.EnableInClassList("selected", kind == shown);
            var victory = Victory.Instance;
            winner.text = victory?.Winner != null
                ? Loc.F("{0} has won: {1}. The game can be played on.", ShownName(victory.Winner), Victory.Name(victory.WonBy))
                : "";
            winner.EnableInClassList("hidden", victory?.Winner == null);
            body.Clear();
            var human = Human;
            if (victory == null || human == null) { how.text = ""; return; }
            switch (shown)
            {
                case VictoryKind.Wisdom:   Wisdom(human); break;
                case VictoryKind.Dominion: Dominion(human); break;
                case VictoryKind.Wonders:  Wonders(victory, human); break;
                default:                   Panorama(human); break;
            }
        }

        // Supreme Wisdom: Homo sapiens evolved from one of your own species
        private void Wisdom(Player human)
        {
            how.text = Loc.T("Evolve Homo sapiens from one of your own species. A Homo sapiens group captured, won over or chosen at the start doesn't count.");
            int steps = Victory.WisdomStepsReached(human), all = Victory.WisdomSteps.Length;
            bool done = Victory.HasWisdom(human);
            Bar(done ? Loc.T("Done: you have evolved Homo sapiens") : Loc.F("{0} of {1} steps from a protist to Homo sapiens", steps, all), (float)steps / all);
            // the twelve steps, protist to human: those your animals have reached or descend from in colour, the rest grey
            body.Add(new Label(Loc.T("The way there")).WithClass("victory-section"));
            var chain = new VisualElement().WithClass("victory-cards");
            for (int i = 0; i < all; i++)
            {
                var id = Victory.WisdomSteps[i];
                var def = GameDataLoader.GetSpecies(id);
                var card = Card(def != null ? SpeciesPortraits.Painting(def) : null, SpeciesName(id), def != null ? Loc.T(def.firstAge) : "", i < steps, null);
                card.EnableInClassList("victory-key", EvolutionData.IsKeySpecies(id));
                // the arrow stays with the card before it, so a wrapped row never starts with one
                var step = new VisualElement().WithClass("victory-step");
                step.Add(card);
                step.Add(new Label(i < all - 1 ? "→" : "").WithClass("victory-arrow"));
                chain.Add(step);
            }
            body.Add(chain);
            Rivals(p => Victory.HasWisdom(p) ? Loc.T("done") : Loc.F("{0}/{1} steps", Victory.WisdomStepsReached(p), all));
        }

        // Total Dominion: every rival's cradle in your hands
        private void Dominion(Player human)
        {
            how.text = Loc.T("Take the cradle, the first habitat center, of every other player and hold them all at once. A player whose cradle is taken is conquered until they take it back.");
            var rivals = Victory.Rivals(human);
            int held = rivals.Count(o => Victory.CradleHolder(o) == human);
            Bar(Loc.F("{0} of {1} rival cradles held", held, rivals.Count), rivals.Count > 0 ? (float)held / rivals.Count : 0f);
            var mine = Victory.CradleHolder(human);
            if (mine != null && mine != human)
                Row(Loc.T("Your cradle"), Loc.F("Held by {0}", ShownName(mine)), Loc.T("Take it back, or you stay conquered."));
            // each rival's cradle, with its realm's emblem: in colour once you hold it
            var cradles = new VisualElement().WithClass("victory-cards");
            foreach (var rival in rivals)
            {
                var holder = Victory.CradleHolder(rival);
                var center = TerritoryManager.Instance?.Centers.FirstOrDefault(c => rival.StartCell != null && c.Site.Equals(rival.StartSite));
                string status = holder == human ? Loc.T("Held by you") : holder == null || holder == rival ? Loc.T("Held by its realm") : Loc.F("Held by {0}", ShownName(holder));
                var card = Card(Emblems.Load(rival.Faction?.id), ShownName(rival), status, holder == human, null);
                if (center != null) card.Q<Label>(className: "victory-card-sub").text = status + "\n" + Loc.F("Cradle: {0}", Loc.T(center.Name));
                cradles.Add(card);
            }
            body.Add(cradles);
        }

        // Living Wonders: WondersToWin of the biological wonders, each one player's alone
        private void Wonders(Victory victory, Player human)
        {
            how.text = Loc.F("Bring about {0} biological wonders. Each can be had by one player only: the first to meet its goal keeps it, whatever becomes of what made it, and gets its reward.", Victory.WondersToWin);
            int count = victory.WonderCount(human);
            Bar(Loc.F("{0} of {1} wonders", count, Victory.WondersToWin), Mathf.Clamp01((float)count / Victory.WondersToWin));
            Rivals(p => Loc.F("{0} wonders", victory.WonderCount(p)));
            // yours, then the open ones by how close you are, then those rivals have taken
            var rows = Victory.AllWonders.Select(w =>
            {
                var holder = victory.Holder(w.id);
                int need = Victory.Need(w, human), got = Mathf.Min(Victory.Progress(human, w), need);
                int group = holder == human ? 0 : holder == null ? 1 : 2;
                return (w, holder, need, got, group);
            }).OrderBy(x => x.group).ThenByDescending(x => (float)x.got / x.need).ToList();
            // as cards with their paintings, in colour once yours; a click shows its goal and reward above them
            var detail = new VisualElement().WithClass("animal-row").WithClass("active").WithClass("victory-detail");
            var detailName = new Label().WithClass("animal-name");
            var detailText = new Label().WithClass("animal-description");
            detail.Add(detailName);
            detail.Add(detailText);
            body.Add(detail);
            var grid = new VisualElement().WithClass("victory-cards");
            VisualElement picked = null;
            void Pick(VisualElement card, WonderDefinition w, string status)
            {
                picked?.RemoveFromClassList("selected");
                picked = card;
                card.AddToClassList("selected");
                detailName.text = Loc.T(w.name) + "  ·  " + status;
                var text = Victory.Goal(w, human);
                var gives = World.WonderRewards.Text(w, human);
                if (!string.IsNullOrEmpty(gives)) text += "\n" + Loc.F("Effect: {0}", gives);
                detailText.text = text;
            }
            foreach (var (w, holder, need, got, group) in rows)
            {
                string status = group == 0 ? Loc.T("Yours") : group == 2 ? Loc.F("Brought about by {0}", ShownName(holder)) : $"{got}/{need}";
                var card = Card(Resources.Load<Texture2D>("UI/Wonders/" + w.id), Loc.T(w.name), status, group == 0, group == 1 ? (float)got / need : null);
                if (group == 2) card.AddToClassList("victory-taken");
                var wd = w; var st = status;
                card.RegisterCallback<ClickEvent>(_ => Pick(card, wd, st));
                grid.Add(card);
                if (picked == null) Pick(card, w, status);
            }
            body.Add(grid);
        }

        // Whole Earth: every tile explored in every layer
        private void Panorama(Player human)
        {
            how.text = Loc.T("Explore every tile in every layer: the surface and the sky, and the world under sea level. What your animals and your territory see is explored, and stays explored from one period to the next.");
            float share = Victory.ExploredShare(human);
            Bar(Loc.F("{0}% of the world explored", Mathf.FloorToInt(share * 100f)), share);
            // a card for each layer: its share explored large, a meter under it; in colour once all of it is
            body.Add(new Label(Loc.T("Layer by layer")).WithClass("victory-section"));
            var layers = new VisualElement().WithClass("victory-cards");
            foreach (var (layer, name) in new[] { (MapLayer.Surface, Loc.T("Surface")), (MapLayer.Under, Loc.T("Underground") + " / " + Loc.T("Seabed")), (MapLayer.Sky, Loc.T("Sky")) })
            {
                float f = FogOfWar.ExploredShare(human, layer);
                var card = Card(null, name, Loc.F("{0} of its tiles seen", Mathf.FloorToInt(f * 100f) + "%"), f >= 0.999f, f);
                var big = new Label(Mathf.FloorToInt(f * 100f) + "%") { pickingMode = PickingMode.Ignore };
                big.style.fontSize = 40; big.style.unityFontStyleAndWeight = FontStyle.Bold;
                big.style.unityTextAlign = TextAnchor.MiddleCenter; big.style.flexGrow = 1;
                card.Q(className: "victory-card-pic")?.Add(big);
                layers.Add(card);
            }
            body.Add(layers);
            Rivals(p => Loc.F("{0}%", Mathf.FloorToInt(Victory.ExploredShare(p) * 100f)) + " · " +
                        Mathf.FloorToInt(FogOfWar.ExploredShare(p, MapLayer.Surface) * 100f) + "% / " +
                        Mathf.FloorToInt(FogOfWar.ExploredShare(p, MapLayer.Under) * 100f) + "% / " +
                        Mathf.FloorToInt(FogOfWar.ExploredShare(p, MapLayer.Sky) * 100f) + "%");
        }

        // ---------- Pieces ----------

        private void Bar(string text, float fraction)
        {
            var box = new VisualElement().WithClass("victory-progress");
            box.Add(new Label(text).WithClass("victory-progress-label"));
            box.Add(Meter(fraction));
            body.Add(box);
        }

        private static VisualElement Meter(float fraction)
        {
            var track = new VisualElement().WithClass("victory-meter");
            var fill = new VisualElement().WithClass("victory-meter-fill");
            fill.style.width = new Length(Mathf.Clamp01(fraction) * 100f, LengthUnit.Percent);
            track.Add(fill);
            return track;
        }

        private VisualElement Row(string name, string status, string text, bool highlight = false)
        {
            var row = new VisualElement().WithClass("animal-row").WithClass("active");
            if (highlight) row.AddToClassList("victory-done");
            var header = new VisualElement().WithClass("animal-header");
            header.Add(new Label(name).WithClass("animal-name"));
            if (!string.IsNullOrEmpty(status)) header.Add(new Label(status).WithClass("animal-status"));
            row.Add(header);
            if (!string.IsNullOrEmpty(text)) row.Add(new Label(text).WithClass("animal-description"));
            body.Add(row);
            return row;
        }

        // A card: a picture, a name, a line under it, and a meter (progress, if any). got: in colour,
        // else greyed out
        private static VisualElement Card(Texture2D picture, string name, string sub, bool got, float? progress)
        {
            var card = new VisualElement().WithClass("victory-card").WithClass(got ? "victory-got" : "victory-missing");
            var pic = new VisualElement { pickingMode = PickingMode.Ignore }.WithClass("victory-card-pic");
            if (picture != null) pic.style.backgroundImage = new StyleBackground(picture);
            card.Add(pic);
            card.Add(new Label(name) { pickingMode = PickingMode.Ignore }.WithClass("victory-card-name"));
            card.Add(new Label(sub) { pickingMode = PickingMode.Ignore }.WithClass("victory-card-sub"));
            if (progress is float f) card.Add(Meter(f));
            return card;
        }

        // A line for each rival: where they stand
        private void Rivals(System.Func<Player, string> standing)
        {
            var rivals = Victory.Rivals(Human);
            if (rivals.Count == 0) return;
            Row(Loc.T("Rivals"), "", string.Join("\n", rivals.Select(p => $"{ShownName(p)}: {standing(p)}")));
        }

        // The fewest evolutions from one of the player's species to Homo sapiens (the species on the
        // way, the player's first), or null if none of them leads there
        private static List<string> PathToWisdom(Player p)
        {
            var evolution = EvolutionManager.Instance;
            if (evolution == null || p == null) return null;
            var from = new Dictionary<string, string>();
            var open = new Queue<string>();
            foreach (var id in evolution.CopiesOf(p).Select(c => c.species).Distinct())
                if (id != Victory.IntelligenceSpecies && from.TryAdd(id, null)) open.Enqueue(id); // (one not evolved doesn't count)
            while (open.Count > 0)
            {
                var id = open.Dequeue();
                if (id == Victory.IntelligenceSpecies)
                {
                    var path = new List<string>();
                    for (var at = id; at != null; at = from[at]) path.Add(at);
                    path.Reverse();
                    return path;
                }
                if (Next.TryGetValue(id, out var next))
                    foreach (var to in next)
                        if (from.TryAdd(to, id)) open.Enqueue(to);
            }
            return null;
        }

        // what each species can evolve into (EvolutionData.Links, by origin)
        private static Dictionary<string, List<string>> Next => next ??= EvolutionData.Links
            .Where(l => l.from != null && l.to != null).GroupBy(l => l.from).ToDictionary(g => g.Key, g => g.Select(l => l.to).ToList());
        private static Dictionary<string, List<string>> next;

        private static string SpeciesName(string id) => Loc.T(GameDataLoader.GetSpecies(id)?.commonName ?? id);

        // A player still called after their faction is shown with the faction's translated name (as PlayersPanel)
        private static string ShownName(Player player)
            => player.Faction != null && player.Name == player.Faction.displayName ? Loc.T(player.Name) : player.Name;
    }
}
