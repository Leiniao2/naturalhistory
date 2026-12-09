using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // The All species tab's first view: a tile for each group of the classification (Evolution/TreeGroups:
    // whole monophyletic groups, Porifera, Trilobita, Hexapoda, Dinosauria, Mammalia..., the
    // larger covering the smaller, each naming the tile it is in), in the order life gained them,
    // each showing its best-known species. A click opens the evolution tree on the group's first
    // species; from there it is the same tree as anywhere, going back before the group and on
    // after it, and Back (or the tab again) returns to the tiles. As many tiles a row as the window
    // is wide enough for, laid out again when it is resized.
    public partial class ZoologyPanel
    {
        private const int   DefaultGroupColumns = 5; // before the panel has a size
        private const float TileWidth    = 300f; // .zoology-group-tile in the USS
        private const float TileHeight   = 290f;
        private const float TileGap      = 22f;

        private bool ShowingGroups => full && focus == null && query.Length == 0;

        private int groupColumns; // as the tiles were last laid out

        private int GroupColumnsFit()
        {
            float w = scroll != null ? scroll.contentViewport.layout.width : float.NaN;
            if (float.IsNaN(w) || w <= 0f) return DefaultGroupColumns;
            return Mathf.Max(1, Mathf.FloorToInt((w / zoom - Padding * 2 + TileGap) / (TileWidth + TileGap)));
        }

        // Called once the scroll view exists: a new width re-flows the tiles
        private void FlowGroupsOnResize() =>
            scroll?.contentViewport.RegisterCallback<GeometryChangedEvent>(_ =>
            {
                if (layer != null && ShowingGroups && GroupColumnsFit() != groupColumns) { Build(); Refresh(); }
            });

        private void BuildGroups()
        {
            var groups = TreeGroups.All.Where(g => TreeGroups.Members(g).Count > 0).ToList();
            var owned = new HashSet<string>(Evolution != null ? Evolution.HumanSpecies : Enumerable.Empty<string>());
            int perRow = groupColumns = GroupColumnsFit();
            for (int i = 0; i < groups.Count; i++)
            {
                var tile = GroupTile(groups[i], owned);
                tile.style.left = Padding + i % perRow * (TileWidth + TileGap);
                tile.style.top  = Padding + Toolbar + i / perRow * (TileHeight + TileGap);
                layer.Add(tile);
            }
            int rows = (groups.Count + perRow - 1) / perRow;
            int columns = Mathf.Min(groups.Count, perRow);
            layerSize = new Vector2(Padding * 2 + columns * TileWidth + Mathf.Max(0, columns - 1) * TileGap,
                                    Padding * 2 + Toolbar + rows * TileHeight + Mathf.Max(0, rows - 1) * TileGap);
            layer.style.width  = layerSize.x;
            layer.style.height = layerSize.y;
            ApplyZoom();
        }

        private VisualElement GroupTile(TreeGroup group, HashSet<string> owned)
        {
            var members = TreeGroups.Members(group);
            var start = TreeGroups.Start(group);
            var face = (group.face != null ? GameDataLoader.GetSpecies(group.face) : null) ?? (start != null ? GameDataLoader.GetSpecies(start) : null);
            int yours = members.Count(owned.Contains);

            var tile = new Button(() => { tip.AddToClassList("hidden"); Show(start); }).WithClass("zoology-group-tile");
            tile.style.position = Position.Absolute;
            tile.EnableInClassList("owned", yours > 0);
            tile.style.borderLeftColor = PeriodColors[Mathf.Clamp(AgeIndex(start), 0, PeriodColors.Length - 1)];

            var pic = new VisualElement { pickingMode = PickingMode.Ignore }.WithClass("zoology-group-picture");
            if (SpeciesPortraits.Painting(face) is { } painting) pic.style.backgroundImage = new StyleBackground(painting);
            else Portrait(pic, face);
            tile.Add(pic);

            // the tile covering it, so the nesting shows (Synapsida ›, over Mammalia)
            var parent = TreeGroups.Parent(group);
            tile.Add(new Label(parent != null ? TreeGroups.Name(parent) + "  ›" : " ") { pickingMode = PickingMode.Ignore }.WithClass("zoology-group-parent"));
            tile.Add(new Label(TreeGroups.Name(group)) { pickingMode = PickingMode.Ignore }.WithClass("zoology-group-name"));
            var count = Loc.F("{0} species", members.Count);
            if (yours > 0) count += "  ·  " + Loc.F("{0} of yours", yours);
            tile.Add(new Label(count) { pickingMode = PickingMode.Ignore }.WithClass("zoology-group-count"));
            Hint(tile, () => Loc.F("{0}: starts with {1}", TreeGroups.Name(group), Loc.T(GameDataLoader.GetSpecies(start)?.commonName)));
            return tile;
        }
    }
}
