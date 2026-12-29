using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Progression;
using NaturalHistory.Territory;
using UnityEngine;

namespace NaturalHistory.World
{
    // Map filters, like Civilization's lenses, picked under the minimap: each colours the explored
    // tiles of the layer in view by one question, on the map (MapLensOverlay) and the minimap alike.
    //   Terrain    the ground of each tile
    //   Landform   the landforms a habitat center's range counts for its EP (HabitatCenter.LandformsOf)
    //   Center     where a habitat center can be founded, brighter for more EP, with the EP and the HP
    //              share it would heal a turn written on each tile (TerritoryManager.FoundBlocker)
    //   Survive    what the selected animal would get on each tile it can go to, as the move badge shows it:
    //              a leaf for whether it finds food there (Diets.StarvingAt), a face for its upkeep (Upkeep.At).
    //              Only while one of your animals is selected, and on by default then
    //   Tasks      where the selected animal can get on with the tasks of the items it can acquire next
    //              (Progression.TreeTasks.Spots), a colour for each item
    public enum Lens { None, Terrain, Landform, Center, Survive, Tasks }

    public static class MapLens
    {
        public static Lens Current { get; private set; }
        public static event Action Changed; // the lens, or what it shows (the selected animal, the layer, a turn)

        // A second click on the lens in use turns it off
        public static void Toggle(Lens lens) => Set(Current == lens ? Lens.None : lens);

        public static void Set(Lens lens)
        {
            if (Current == lens) return;
            Current = lens;
            Refresh();
        }

        // Whether the lens is about one animal: it shows nothing until one of yours is selected
        public static bool NeedsAnimal => Current is Lens.Survive or Lens.Tasks;

        // Whether one of your animals is selected: the Survive filter is offered only then
        public static bool HasAnimal => Selected != null;

        // One line of the legend under the minimap
        public readonly struct Key
        {
            public readonly Color color;
            public readonly string text;
            public readonly StatusIcon? icon; // shown in place of the colour swatch
            public Key(Color color, string text, StatusIcon? icon = null) { this.color = color; this.text = text; this.icon = icon; }
        }

        // Each tile's colour (none: left as it is), and the legend for them, worked out together
        public static IReadOnlyDictionary<HexCell, Color> Colors => colors;
        public static IReadOnlyList<Key> Legend => legend;
        public static IReadOnlyDictionary<HexCell, StatusIcon[]> Icons => icons; // the status icons on the tile (Survive: food, then upkeep)
        public static IReadOnlyDictionary<HexCell, CenterLabel> Labels => labels; // what a habitat center founded there would give (Center)
        public static string Note { get; private set; } // a line under the legend (e.g. "Select one of your animals"), or null
        private static readonly Dictionary<HexCell, Color> colors = new();
        private static readonly List<Key> legend = new();
        private static readonly Dictionary<HexCell, StatusIcon[]> icons = new();
        private static readonly Dictionary<HexCell, CenterLabel> labels = new();

        // The numbers written on a tile that can take a habitat center: its EP a turn, and the share of
        // their HP its resting animals heal a turn (whole percent; 0 where no plant grows in its range)
        public readonly struct CenterLabel
        {
            public readonly int ep, healPercent;
            public CenterLabel(int ep, int healPercent) { this.ep = ep; this.healPercent = healPercent; }
        }

        private static ColonyGroup shownGroup;
        private static HexCell shownCell;
        private static int shownTurn = -1;
        private static MapLayer shownLayer;
        private static bool hooked, hadAnimal;

        // Called every frame (GameMenus via MiniMap): works the colours out again when what they
        // depend on has changed
        public static void Update()
        {
            var group = Selected;
            if ((group != null) != hadAnimal)
            {
                // an animal of yours is selected or not any more: Survive comes on with the first, goes with the last
                hadAnimal = group != null;
                if (hadAnimal && Current == Lens.None) { Set(Lens.Survive); return; }
                if (!hadAnimal && Current == Lens.Survive) { Set(Lens.None); return; }
                Refresh(); // the button
            }
            if (Current == Lens.None) return;
            Hook();
            int turn = Core.TurnManager.Instance != null ? Core.TurnManager.Instance.CurrentTurn : 0;
            if (group == shownGroup && group?.Cell == shownCell && turn == shownTurn && UnderView.Layer == shownLayer) return;
            Refresh();
        }

        private static void Hook()
        {
            if (hooked) return;
            hooked = true;
            UnderView.Changed += Refresh;
            FogOfWar.Changed  += Refresh;
        }

        // Your animal that is selected, or null
        private static ColonyGroup Selected
        {
            get
            {
                var g = SpeciesColonies.Instance != null ? SpeciesColonies.Instance.Selected : null;
                return g != null && g.Owner != null && g.Owner.IsHuman && g.Cell != null ? g : null;
            }
        }

        public static void Refresh()
        {
            colors.Clear();
            legend.Clear();
            icons.Clear();
            labels.Clear();
            Note = null;
            shownGroup = Selected;
            shownCell  = shownGroup?.Cell;
            shownTurn  = Core.TurnManager.Instance != null ? Core.TurnManager.Instance.CurrentTurn : 0;
            shownLayer = UnderView.Layer;
            var grid = HexGrid.Instance;
            if (Current != Lens.None && grid != null && grid.IsGenerated)
            {
                switch (Current)
                {
                    case Lens.Terrain:  Terrain(grid); break;
                    case Lens.Landform: Landforms(grid); break;
                    case Lens.Center:   Centers(grid); break;
                    case Lens.Survive:  Survive(grid); break;
                    case Lens.Tasks:    Tasks(grid); break;
                }
            }
            Changed?.Invoke();
        }

        private static IEnumerable<HexCell> Explored(HexGrid grid)
        {
            for (int r = 0; r < grid.Height; r++)
                for (int c = 0; c < grid.Width; c++)
                {
                    var cell = grid.GetCell(c, r);
                    if (cell?.Terrain != null && FogOfWar.IsExplored(cell)) yield return cell;
                }
        }

        // ---------- Terrain ----------

        private static void Terrain(HexGrid grid)
        {
            var seen = new Dictionary<string, Color>();
            foreach (var cell in Explored(grid))
            {
                var (color, name) = GroundOf(cell);
                colors[cell] = color;
                seen.TryAdd(name, color);
            }
            foreach (var (name, color) in seen.OrderBy(k => k.Key)) legend.Add(new Key(color, name));
        }

        // The ground's colour and name: the layer below in the underground view
        private static (Color, string) GroundOf(HexCell cell)
        {
            if (UnderView.On)
                return cell.Under switch
                {
                    UnderKind.Rock       => (new Color(0.45f, 0.36f, 0.27f), Loc.T("Rock")),
                    UnderKind.Cave       => (new Color(0.30f, 0.26f, 0.24f), Loc.T("Caves")),
                    UnderKind.Seabed     => (new Color(0.30f, 0.62f, 0.78f), Loc.T("Seabed")),
                    UnderKind.DeepSeabed => (new Color(0.12f, 0.26f, 0.50f), Loc.T("Deep sea")),
                    UnderKind.Lakebed    => (new Color(0.38f, 0.64f, 0.70f), Loc.T("Lakebed")),
                    _                    => (new Color(0.16f, 0.15f, 0.15f), Loc.T("Bedrock")),
                };
            var color = cell.Terrain.color;
            color.a = 1f;
            return (color, EraFlora.DisplayName(cell.Terrain.kind));
        }

        // ---------- Landforms ----------

        // Each landform a range can count, beyond the ground itself (the Terrain lens shows that)
        private static readonly (string name, Color color)[] Landform =
        {
            ("Volcano",            new Color(0.86f, 0.25f, 0.16f)),
            ("Geothermal field",   new Color(0.95f, 0.55f, 0.20f)),
            ("High mountain",      new Color(0.92f, 0.94f, 0.98f)),
            ("River",              new Color(0.25f, 0.55f, 0.95f)),
            ("Reef",               new Color(0.98f, 0.50f, 0.62f)),
            ("Oasis",              new Color(0.35f, 0.82f, 0.55f)),
            ("Mesa",               new Color(0.80f, 0.45f, 0.25f)),
            ("Canyon",             new Color(0.65f, 0.32f, 0.20f)),
            ("White cliffs",       new Color(0.97f, 0.96f, 0.88f)),
            ("Salt lake",          new Color(0.85f, 0.90f, 0.95f)),
            ("Danxia (rainbow hills)", new Color(0.92f, 0.35f, 0.45f)),
            ("Karst towers",       new Color(0.55f, 0.75f, 0.55f)),
            ("Caves",              new Color(0.55f, 0.45f, 0.38f)),
            ("Seamount",           new Color(0.70f, 0.35f, 0.70f)),
            ("Hydrothermal vents", new Color(0.98f, 0.80f, 0.20f)),
            ("Hydrothermal field", new Color(0.95f, 0.70f, 0.35f)),
        };

        private static void Landforms(HexGrid grid)
        {
            var seen = new HashSet<string>();
            foreach (var cell in Explored(grid))
            {
                var here = HabitatCenter.LandformsOf(new[] { cell });
                foreach (var (name, color) in Landform)
                {
                    if (!here.Contains(name)) continue;
                    colors[cell] = color; // the first, most striking one, where a tile has several
                    seen.Add(name);
                    break;
                }
            }
            foreach (var (name, color) in Landform)
                if (seen.Contains(name)) legend.Add(new Key(color, Loc.T(name)));
            Note = Loc.T("A habitat center earns more EP for each kind of landform in its range");
        }

        // ---------- Habitat centers ----------

        private static readonly Color CanFound = new(0.30f, 0.85f, 0.35f);
        private static readonly Color TooClose = new(0.85f, 0.25f, 0.20f);
        private static readonly Color Blocked  = new(0.45f, 0.45f, 0.45f);

        private static void Centers(HexGrid grid)
        {
            var territory = TerritoryManager.Instance;
            var group = Selected;
            var player = group?.Owner ?? Players.PlayerManager.Instance?.Players.FirstOrDefault(p => p.IsHuman);
            if (territory == null || player == null) return;
            bool mountains = RealmAbilities.Has(player, RealmAbilities.MountainCenters);
            int best = 1;
            var points = new Dictionary<HexCell, int>();
            bool anyClose = false, anyBlocked = false;
            foreach (var cell in Explored(grid))
            {
                if (group != null && cell != group.Cell && !group.CanEnter(cell)) continue; // where it can't go
                var layer = group != null ? Niches.HoldLayer(UnderView.Layer, cell) : UnderView.Layer;
                if (Bioworks.Instance?.At(cell) != null || (cell.IsMountain && !mountains)) { colors[cell] = Blocked; anyBlocked = true; continue; }
                if (territory.CenterWithin(cell, TerritoryManager.MinCenterGap, layer) != null) { colors[cell] = TooClose; anyClose = true; continue; }
                var core = new List<HexCell> { cell };
                core.AddRange(grid.GetNeighbors(cell));
                int ep = HabitatCenter.PointsFor(HabitatCenter.LandformsOf(core).Count);
                labels[cell] = new CenterLabel(ep, Mathf.RoundToInt(HabitatCenter.HealFor(HabitatCenter.PlantsOf(core)) * 100f));
                points[cell] = ep;
                best = Mathf.Max(best, ep);
            }
            foreach (var (cell, ep) in points)
                colors[cell] = Color.Lerp(CanFound * 0.45f, CanFound, (ep - 1f) / Mathf.Max(1, best - 1));
            legend.Add(new Key(CanFound, Loc.F("Can found a habitat center (brighter: more EP, up to {0} a turn)", best)));
            legend.Add(new Key(Color.white, Loc.T("EP a turn, by the landforms in its range"), StatusIcon.Dna));
            legend.Add(new Key(Color.white, Loc.T("HP its resting animals heal a turn, by the plant species in its range"), StatusIcon.Heart));
            if (anyClose) legend.Add(new Key(TooClose, Loc.F("Within {0} tiles of a habitat center", TerritoryManager.MinCenterGap)));
            if (anyBlocked) legend.Add(new Key(Blocked, Loc.T(mountains ? "Not on a biowork" : "Not on a mountain or a biowork")));
            if (group == null) Note = Loc.T("Select one of your animals to see only the tiles it can reach");
        }

        // ---------- Survive ----------

        // the faces' colours (StatusIcons): none, half, the full upkeep
        private static readonly Color Free = new(1f, 0.84f, 0.22f);
        private static readonly Color Half = new(0.98f, 0.52f, 0.18f);
        private static readonly Color Full = new(0.2f, 0.2f, 0.2f);
        private static readonly Color Fed     = new(0.30f, 0.85f, 0.35f);
        private static readonly Color Starves = new(0.55f, 0.55f, 0.55f);

        // Each tile the animal can go to gets what the move badge would show for it (MovePathView): a
        // leaf for the food and a face for the upkeep. The wash is the food's: green, or grey where it starves
        private static void Survive(HexGrid grid)
        {
            var group = Selected;
            if (group == null) { Note = Loc.T("Select one of your animals"); return; }
            var shown = new HashSet<StatusIcon>();
            float full = Upkeep.Exact(group.Definition, group.Owner), half = 0f;
            foreach (var cell in Explored(grid))
            {
                if (cell != group.Cell && !group.CanEnter(cell)) continue;
                bool starves = Diets.StarvingAt(group, cell);
                var leaf = StatusIcons.Food(!starves);
                var face = StatusIcons.Upkeep(group, cell);
                if (face == StatusIcon.UpkeepHalf) half = Upkeep.ExactAt(group, cell);
                icons[cell] = new[] { leaf, face };
                colors[cell] = starves ? Starves : Fed;
                shown.Add(leaf);
                shown.Add(face);
            }
            if (shown.Contains(StatusIcon.FoodYes)) legend.Add(new Key(Fed, Loc.T("Food here"), StatusIcon.FoodYes));
            if (shown.Contains(StatusIcon.FoodNo)) legend.Add(new Key(Starves, Loc.F("No food: it starves (−{0}% HP a turn)", Mathf.RoundToInt(Diets.StarveLoss * 100f)), StatusIcon.FoodNo));
            if (shown.Contains(StatusIcon.UpkeepFree)) legend.Add(new Key(Free, Loc.T("No upkeep here"), StatusIcon.UpkeepFree));
            if (shown.Contains(StatusIcon.UpkeepHalf)) legend.Add(new Key(Half, Loc.F("Half upkeep: {0} EP a turn", Upkeep.Text(half)), StatusIcon.UpkeepHalf));
            if (shown.Contains(StatusIcon.UpkeepFull)) legend.Add(new Key(Full, Loc.F("Full upkeep: {0} EP a turn", Upkeep.Text(full)), StatusIcon.UpkeepFull));
            Note = Loc.F("{0}: where it can go", Loc.T(group.Definition.commonName ?? group.Definition.id));
        }

        // ---------- Tasks ----------

        // a colour for each item, as many items as there are colours
        private static readonly Color[] TaskColors =
        {
            new(0.95f, 0.75f, 0.20f), new(0.35f, 0.75f, 0.95f), new(0.90f, 0.40f, 0.70f), new(0.45f, 0.85f, 0.45f),
            new(0.95f, 0.50f, 0.25f), new(0.65f, 0.55f, 0.95f), new(0.30f, 0.85f, 0.80f), new(0.85f, 0.85f, 0.85f),
        };

        private static void Tasks(HexGrid grid)
        {
            var group = Selected;
            if (group == null) { Note = Loc.T("Select one of your animals"); return; }
            var spots = Progression.TreeTasks.Spots(group);
            var cells = Explored(grid).Where(c => c == group.Cell || group.CanEnter(c)).ToList();
            int shown = 0;
            foreach (var (node, where) in spots)
            {
                if (shown >= TaskColors.Length) break;
                var color = TaskColors[shown];
                bool any = false;
                foreach (var cell in cells)
                {
                    if (colors.ContainsKey(cell) || !where(cell)) continue;
                    colors[cell] = color;
                    any = true;
                }
                if (!any) continue;
                legend.Add(new Key(color, Loc.T(node.displayName) + ": " + Progression.TreeTasks.Goal(node, group.Definition, group.Owner.Index)));
                shown++;
            }
            Note = shown == 0 ? Loc.T("No item it can acquire next asks for a particular place")
                              : Loc.F("{0}: where it can get on with its next items", Loc.T(group.Definition.commonName ?? group.Definition.id));
        }

        // ---------- Tasks ----------

        // a colour for each item, as many items as there are colours
        private static readonly Color[] TaskColors =
        {
            new(0.95f, 0.75f, 0.20f), new(0.35f, 0.75f, 0.95f), new(0.90f, 0.40f, 0.70f), new(0.45f, 0.85f, 0.45f),
            new(0.95f, 0.50f, 0.25f), new(0.65f, 0.55f, 0.95f), new(0.30f, 0.85f, 0.80f), new(0.85f, 0.85f, 0.85f),
        };

        private static void Tasks(HexGrid grid)
        {
            var group = Selected;
            if (group == null) { Note = Loc.T("Select one of your animals"); return; }
            var spots = Progression.TreeTasks.Spots(group);
            var cells = Explored(grid).Where(c => c == group.Cell || group.CanEnter(c)).ToList();
            int shown = 0;
            foreach (var (node, where) in spots)
            {
                if (shown >= TaskColors.Length) break;
                var color = TaskColors[shown];
                bool any = false;
                foreach (var cell in cells)
                {
                    if (colors.ContainsKey(cell) || !where(cell)) continue;
                    colors[cell] = color;
                    any = true;
                }
                if (!any) continue;
                legend.Add(new Key(color, Loc.T(node.displayName) + ": " + Progression.TreeTasks.Goal(node, group.Definition, group.Owner.Index)));
                shown++;
            }
            Note = shown == 0 ? Loc.T("No item it can acquire next asks for a particular place")
                              : Loc.F("{0}: where it can get on with its next items", Loc.T(group.Definition.commonName ?? group.Definition.id));
        }
    }
}
