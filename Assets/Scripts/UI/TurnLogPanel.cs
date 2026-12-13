using System;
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
    // What you were told, turn by turn: a button under the faction list on the left that opens the
    // list, one line per hint with a picture, the newest turn on top. The lines are the toasts'
    // hints (GameMenus.Notify: Add) and the cards of discoveries, new items and a new period; only
    // what you were shown, never other players' moves out of your knowledge. The picture is noted
    // just before its hint (Note): the evolved or fought animal, the biowork, the disaster, the
    // land's change. Clicking a line that happened somewhere moves the camera there.
    public class TurnLogPanel
    {
        private const int KeptTurns = 8, MaxEntries = 300;
        private const float MapClearance = 280f; // left free above the bottom of the screen (minimap and layer buttons)

        private class Entry
        {
            public int turn;
            public Func<string> text; // in the language shown (built again when it changes)
            public Func<Texture> picture;
            public HexCell cell;
        }

        private readonly VisualElement root, panel, bar;
        private readonly Button head;
        private readonly ScrollView list;
        private readonly List<Entry> entries = new();
        private readonly Func<bool> live; // a game is on (not the one behind the title screen)
        private readonly Action<HexCell> show;
        private bool folded = true; // only the button, until it is clicked
        private Func<Texture> notedPicture; // for the next hint, if it comes in the same frame
        private HexCell notedCell;
        private int notedFrame = -1;
        private Phenomenon lastDisaster = (Phenomenon)(-1); // for the picture of what it did to your animals
        private NaturalEvents disasters;
        private Discoveries discoveries;
        private HexGrid grid;

        public TurnLogPanel(VisualElement root, Func<bool> live, Action<HexCell> show)
        {
            this.root = root;
            this.live = live;
            this.show = show;
            panel = new VisualElement { name = "turn-log", pickingMode = PickingMode.Ignore }.WithClass("turn-log");
            head = new Button(() => { folded = !folded; Refresh(); }).WithClass("turn-log-head");
            list = new ScrollView(ScrollViewMode.Vertical).WithClass("turn-log-list");
            list.horizontalScrollerVisibility = ScrollerVisibility.Hidden;
            panel.Add(head);
            panel.Add(list);
            // its own element just under the faction chips (PlayersPanel.RefreshBar empties their bar)
            bar = root.Q("players-bar");
            if (bar != null) root.Insert(root.IndexOf(bar) + 1, panel); else root.Add(panel);
            root.RegisterCallback<GeometryChangedEvent>(_ => Fit());
            bar?.RegisterCallback<GeometryChangedEvent>(_ => Fit());
            list.RegisterCallback<GeometryChangedEvent>(_ => Fit());

            // (subscribed before GameMenus' own hooks to the same events, so the picture is noted before the toast)
            Combat.Logged              += OnFight;
            EvolutionManager.Evolved   += OnEvolved;
            TerritoryManager.Founded   += OnFounded;
            TerritoryManager.Reported  += OnTerritory;
            Bioworks.Built             += OnBuilt;
            Bioworks.Reported          += OnWork;
            NaturalEvents.Announced    += OnDisasterNews;
            TreeTasks.Acquired         += OnAcquired;
            if (AgeManager.Instance != null) AgeManager.Instance.OnAgeTransition += OnNewAge;
            if (TurnManager.Instance != null) TurnManager.Instance.OnTurnBegin += OnTurnBegin;
            Hook();
            Refresh();
        }

        public void Dispose()
        {
            Combat.Logged              -= OnFight;
            EvolutionManager.Evolved   -= OnEvolved;
            TerritoryManager.Founded   -= OnFounded;
            TerritoryManager.Reported  -= OnTerritory;
            Bioworks.Built             -= OnBuilt;
            Bioworks.Reported          -= OnWork;
            NaturalEvents.Announced    -= OnDisasterNews;
            TreeTasks.Acquired         -= OnAcquired;
            if (AgeManager.Instance != null) AgeManager.Instance.OnAgeTransition -= OnNewAge;
            if (TurnManager.Instance != null) TurnManager.Instance.OnTurnBegin -= OnTurnBegin;
            if (disasters != null) disasters.Occurred -= OnDisaster;
            if (discoveries != null) discoveries.Found -= OnDiscovery;
            if (grid != null) grid.Generated -= Clear;
        }

        // The scene objects whose events are their own (they may come after this panel)
        public void Hook()
        {
            if (NaturalEvents.Instance != null && NaturalEvents.Instance != disasters)
            {
                if (disasters != null) disasters.Occurred -= OnDisaster;
                disasters = NaturalEvents.Instance;
                disasters.Occurred += OnDisaster;
            }
            if (Discoveries.Instance != null && Discoveries.Instance != discoveries)
            {
                if (discoveries != null) discoveries.Found -= OnDiscovery;
                discoveries = Discoveries.Instance;
                discoveries.Found += OnDiscovery;
            }
            if (HexGrid.Instance != null && HexGrid.Instance != grid)
            {
                if (grid != null) grid.Generated -= Clear;
                grid = HexGrid.Instance;
                grid.Generated += Clear; // a new game or a loaded one starts a new log
            }
        }

        // ---------- Adding ----------

        // A hint as shown, with the picture noted for it this frame
        public void Add(string text)
        {
            if (string.IsNullOrEmpty(text)) return;
            bool noted = notedFrame == Time.frameCount;
            Add(() => text, noted ? notedPicture : null, noted ? notedCell : null);
            notedFrame = -1;
        }

        // The picture (and place) of the hint about to come
        public void Note(Func<Texture> picture, HexCell cell = null)
        {
            notedPicture = picture;
            notedCell = cell;
            notedFrame = Time.frameCount;
        }

        public void Note(Texture picture, HexCell cell = null) => Note(picture == null ? null : () => picture, cell);

        public void Note(SpeciesDefinition species, HexCell cell = null) => Note(() => Portrait(species), cell);

        private void Add(Func<string> text, Func<Texture> picture, HexCell cell)
        {
            if (!live() || TurnManager.Restoring || TurnManager.Instance == null) return;
            int turn = TurnManager.Instance.CurrentTurn;
            entries.Add(new Entry { turn = turn, text = text, picture = picture, cell = cell });
            entries.RemoveAll(e => e.turn <= turn - KeptTurns);
            if (entries.Count > MaxEntries) entries.RemoveRange(0, entries.Count - MaxEntries);
            Refresh();
        }

        private void OnTurnBegin(int turn) => Refresh(); // the button counts this turn's hints

        private void Clear()
        {
            entries.Clear();
            Refresh();
        }

        // ---------- Pictures for the hints, and the cards ----------

        private void OnFight(string message, HexCell cell, SpeciesDefinition other) => Note(other != null ? () => Portrait(other) : null, cell);

        private void OnEvolved(Player owner, SpeciesDefinition from, SpeciesDefinition into, HexCell cell)
        {
            if (into != null && owner != null && owner.IsHuman) Note(into, cell); // its hint comes from the zoology panel
        }

        private void OnFounded(HabitatCenter center, SpeciesDefinition founder)
        {
            if (center?.Owner == null || !center.Owner.IsHuman) return;
            Note(() => founder != null ? Portrait(founder) : Emblem(center.Owner), center.Cell);
        }

        private void OnBuilt(Biowork work)
        {
            if (work?.Definition == null || work.Owner == null || !work.Owner.IsHuman) return;
            var def = work.Definition;
            Note(() => EncyclopediaPictures.Biowork(def).Now(), work.Cell);
        }

        private void OnWork(string message, HexCell cell)
        {
            var def = Bioworks.Instance != null ? Bioworks.Instance.At(cell)?.Definition : null;
            Note(def != null ? () => EncyclopediaPictures.Biowork(def).Now() : null, cell);
        }

        private void OnTerritory(string message, HexCell cell) => Note((Func<Texture>)null, cell);

        private void OnDisaster(Phenomenon kind, HexCell cell) => lastDisaster = kind;

        private void OnDisasterNews(string message, HexCell cell)
        {
            var kind = lastDisaster;
            Note((int)kind >= 0 ? () => DisasterPicture(kind) : null, cell);
        }

        // Your faction's iconic animal comes with its period (GameMenus.OnAnimalActivated)
        public void NoteIconic(Player player, IconicAnimalDefinition animal)
        {
            if (player == null || animal == null) return;
            var species = GameDataLoader.Species?.FirstOrDefault(s => s.scientificName == animal.scientificName);
            Note(() => species != null ? Portrait(species) : Emblem(player));
        }

        private void OnAcquired(SpeciesDefinition species, TreeNodeDefinition node, bool function)
        {
            if (species == null || node == null) return;
            Add(() => Loc.F("Your {0} acquired {1}", Loc.T(species.commonName), Loc.T(node.displayName)),
                () => (Texture)TraitIcons.Get(function, node.id) ?? Portrait(species), null);
        }

        private void OnDiscovery(Discoveries.Discovery d)
        {
            if (d == null || string.IsNullOrEmpty(d.title)) return;
            var picture = d.picture;
            var species = string.IsNullOrEmpty(d.species) ? null : GameDataLoader.GetSpecies(d.species);
            Add(() => Loc.F("Discovered: {0}", d.title), () => picture != null ? picture : Portrait(species), d.cell);
        }

        private void OnNewAge(GeologicalAge from, GeologicalAge to) =>
            Add(() => Loc.F("The {0} begins", Loc.T(to.ToString())), () => PeriodIcons.Get(to.ToString()), null);

        private static Texture Portrait(SpeciesDefinition def)
        {
            if (def == null) return null;
            var painting = SpeciesPortraits.Painting(def);
            return painting != null ? painting : SpeciesPortraits.Get(def);
        }

        private static Texture DisasterPicture(Phenomenon kind) => EncyclopediaPictures.Disaster(kind).Now();

        private static Texture Emblem(Player p) => p == null ? null : Emblems.For(p.Faction?.id, p.Primary, p.Secondary);

        private static Texture PeriodPicture() =>
            AgeManager.Instance != null ? PeriodIcons.Get(AgeManager.Instance.CurrentAge.ToString()) : null;

        // ---------- Showing ----------

        public void Refresh()
        {
            int now = TurnManager.Instance != null ? TurnManager.Instance.CurrentTurn : 0;
            int fresh = entries.Count(e => e.turn == now);
            head.text = Loc.T("Turn log") + (folded && fresh > 0 ? $" ({fresh})" : "") + (folded ? "  ▸" : "  ▾");
            panel.EnableInClassList("folded", folded);
            list.EnableInClassList("hidden", folded);
            list.Clear();
            if (folded) return;
            if (entries.Count == 0)
            {
                list.Add(new Label(Loc.T("Nothing has happened yet")).WithClass("turn-log-empty"));
                return;
            }
            foreach (var group in entries.GroupBy(e => e.turn).OrderByDescending(g => g.Key))
            {
                list.Add(new Label(Loc.F("Turn {0}", group.Key)).WithClass("turn-log-turn"));
                foreach (var e in group.Reverse()) list.Add(Row(e)); // the latest first
            }
        }

        private VisualElement Row(Entry e)
        {
            var row = new VisualElement().WithClass("turn-log-row");
            var pic = new VisualElement { pickingMode = PickingMode.Ignore }.WithClass("turn-log-pic");
            Texture tex = null;
            try { tex = e.picture?.Invoke(); } catch (Exception ex) { Debug.LogException(ex); }
            if (tex == null) tex = PeriodPicture();
            if (tex is Texture2D t2) pic.style.backgroundImage = Background.FromTexture2D(t2);
            else if (tex is RenderTexture rt) pic.style.backgroundImage = Background.FromRenderTexture(rt);
            row.Add(pic);
            row.Add(new Label(e.text()) { pickingMode = PickingMode.Ignore }.WithClass("turn-log-text"));
            if (e.cell != null)
            {
                row.AddToClassList("turn-log-row-place");
                row.RegisterCallback<ClickEvent>(_ => show?.Invoke(e.cell));
            }
            return row;
        }

        // Under the faction list, as tall as the screen allows above the minimap
        private void Fit()
        {
            if (bar != null && !float.IsNaN(bar.layout.yMax))
            {
                float top = bar.layout.yMax + 6f;
                if (Mathf.Abs(panel.resolvedStyle.top - top) > 0.5f) panel.style.top = top;
            }
            float room = root.layout.height - list.worldBound.yMin - MapClearance;
            if (float.IsNaN(room)) return;
            float max = Mathf.Max(80f, room);
            if (Mathf.Abs(list.resolvedStyle.maxHeight.value - max) > 1f) list.style.maxHeight = max;
        }
    }
}
