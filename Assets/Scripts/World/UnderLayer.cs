using System;
using System.Collections.Generic;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Players;

namespace NaturalHistory.World
{
    // What lies below a tile, in the layer under sea level (see HexGrid.Under). Mostly it follows the
    // surface: rock and caves under land, seabed under the sea, lakebed under lakes. Here and there it
    // doesn't (a drowned valley under the coast, a sea cave under shallow water).
    public enum UnderKind
    {
        Rock,       // soil, bedrock and burrows
        Cave,       // caves and karst
        Seabed,     // sunlit shallow seabed
        DeepSeabed, // dark abyssal plain
        Lakebed,    // lake and river bed
        Bedrock,    // solid rock with no way through: the walls of the underground maze
    }

    public enum UnderFeature
    {
        None,
        Volcano,    // underwater volcano (seamount)
        Vents,      // hydrothermal vents ("black smokers")
        Geothermal, // shallow hydrothermal field: white smokers, gas seeps, sulphur and bacterial mats
        Trench,     // a hadal trench: a dark rift running through several deep-sea tiles like a river (HexCell.TrenchEdges)
    }

    // Which layer the map shows: the sky, the surface, or the layer under sea level
    public static class UnderView
    {
        public static MapLayer Layer { get; private set; } = MapLayer.Surface;
        public static bool On  => Layer == MapLayer.Under;
        public static bool Sky => Layer == MapLayer.Sky;
        public static event Action Changed;

        // Life goes ashore in the Silurian (the first land arthropods): before it there is nothing on
        // land or in the air, and only the layer under sea level can be shown (it shows the sea
        // surface's floaters too, see InLayer)
        public static bool SurfaceOpen => Age >= GeologicalAge.Silurian;

        // The sky layer opens in the Triassic, with the first pterosaurs: before it nothing reaches
        // the open sky (the Air niche). Insects can be carried up but are only blown about there
        // (Niches.WindBorne)
        public static bool SkyOpen => Age >= GeologicalAge.Triassic;

        // ... for `player`'s animals: a period sooner with borrowdale_tracks (land) or kupferschiefer
        // (sky, RealmAbilities.EarlyLand, EarlySky)
        public static bool LandOpenFor(Player player) =>
            LandOpen || (Age >= GeologicalAge.Ordovician && RealmAbilities.Has(player, RealmAbilities.EarlyLand));
        public static bool SkyOpenFor(Player player) =>
            SkyOpen || (Age >= GeologicalAge.Permian && RealmAbilities.Has(player, RealmAbilities.EarlySky));
        // ... and for the view, which is the human player's
        private static Player Viewer => PlayerManager.Instance != null ? PlayerManager.Instance.Human : null;
        public static bool SurfaceViewOpen => LandOpenFor(Viewer);
        public static bool SkyViewOpen => SkyOpenFor(Viewer);

        private static GeologicalAge Age
        {
            get
            {
                var grid = HexGrid.Instance;
                return grid != null && grid.IsGenerated ? grid.DisplayedAge
                     : AgeManager.Instance != null ? AgeManager.Instance.CurrentAge : GeologicalAge.Quaternary;
            }
        }
        private static bool wasOpen = true, wasSkyOpen = true;

        // Whether anything can live on land tiles yet: from when the surface opens
        public static bool LandOpen => SurfaceOpen;

        // Re-applies the lock (before the Silurian) after the map shows another period
        public static void Refresh()
        {
            bool open = SurfaceViewOpen, sky = SkyViewOpen;
            if (open != wasOpen || sky != wasSkyOpen) { wasOpen = open; wasSkyOpen = sky; Changed?.Invoke(); }
            Set(Layer);
        }

        public static void Set(MapLayer layer)
        {
            if (!SurfaceViewOpen) layer = MapLayer.Under;
            else if (layer == MapLayer.Sky && !SkyViewOpen) layer = MapLayer.Surface; // before the Triassic (the Permian with kupferschiefer)
            if (layer == Layer) return;
            Layer = layer;
            Focus.Reset();
            Changed?.Invoke();
        }

        public static void Set(bool under) => Set(under ? MapLayer.Under : MapLayer.Surface);
        public static void Toggle()    => Set(On  ? MapLayer.Surface : MapLayer.Under);
        public static void ToggleSky() => Set(Sky ? MapLayer.Surface : MapLayer.Sky);

        // Whether a group belongs to a layer: its niche's (a group is in one layer at a time, see
        // Niches.In), and before the Silurian the sea surface's floaters show in the layer under
        // sea level too, since the surface can't be shown yet
        public static bool InLayer(ColonyGroup g, MapLayer layer)
        {
            if (g == null || g.Definition == null || g.Cell == null) return false;
            return g.Layer == layer || (layer == MapLayer.Under && g.Cell.IsWater && !SurfaceOpen);
        }

        // Whether a group is drawn (and clickable) now: every group of the layer in sight
        // (FogOfWar), except on the selected tile, which shows one at a time (see Focus)
        public static bool Shows(ColonyGroup g)
        {
            if (!InLayer(g, Layer) || !FogOfWar.Reveals(g)) return false;
            return g.Cell != CellSelector.Selected || Focus.Current(g.Cell) == g;
        }

        // The selected tile shows its groups of the current layer one at a time, biggest first,
        // microbes and plankton last; Tab (or clicking the tile again) moves to the next.
        public static class Focus
        {
            private static HexCell cell;
            private static int index;
            public static int Version { get; private set; }

            public static List<ColonyGroup> Ordered(HexCell at)
            {
                var list = new List<ColonyGroup>();
                var colonies = SpeciesColonies.Instance;
                if (at == null || colonies == null) return list;
                foreach (var g in colonies.GroupsAt(at)) if (InLayer(g, Layer) && FogOfWar.Reveals(g)) list.Add(g);
                // the human player's own groups first, so a click on the tile picks yours
                static bool Mine(ColonyGroup g) => g.Owner != null && g.Owner.IsHuman;
                list.Sort((a, b) => Mine(a) != Mine(b) ? Mine(b).CompareTo(Mine(a))
                                  : Niches.IsTiny(a.Niche) != Niches.IsTiny(b.Niche) ? Niches.IsTiny(a.Niche).CompareTo(Niches.IsTiny(b.Niche))
                                  : b.Definition.sizeCm.CompareTo(a.Definition.sizeCm));
                return list;
            }

            public static ColonyGroup Current(HexCell at)
            {
                if (at != cell) { cell = at; index = 0; }
                var list = Ordered(at);
                return list.Count == 0 ? null : list[index % list.Count];
            }

            public static void Next(HexCell at)
            {
                if (at != cell) { cell = at; index = 0; }
                else index++;
                Version++;
            }

            public static void Show(ColonyGroup g)
            {
                if (g == null) return;
                var list = Ordered(g.Cell);
                int i = list.IndexOf(g);
                if (i < 0) return;
                cell = g.Cell; index = i; Version++;
            }

            public static void Reset() { cell = null; index = 0; Version++; }
        }

        // Underground animals can't enter, settle in or pass through solid bedrock
        public static bool Blocks(UnderKind kind) => kind == UnderKind.Bedrock;

        // Underground, the ground under the land and the beds under the water (sea and lakes) are
        // walled apart: no way through between them, nor sight across (ColonyGroup.CanEnter,
        // FogOfWar.SightOf; drawn by UnderShores). Not before the land opens, when all life is in the water.
        public static bool Walled(HexCell from, HexCell to) =>
            from != null && to != null && from.Terrain != null && to.Terrain != null && from.IsWater != to.IsWater && SurfaceOpen;

        // Whether the layer below a tile is a bed of water (seabed, deep seabed, lakebed) rather than rock or caves
        public static bool IsWaterBed(UnderKind kind) => kind is UnderKind.Seabed or UnderKind.DeepSeabed or UnderKind.Lakebed;

        // Whether a soil or seabed species can live below this tile: not in solid bedrock, and
        // seabed dwellers only under water: on a seabed or lakebed, or in a sea cave (not in the
        // rock below the land, or a buried headland's rock under the sea); nor do the animals of the
        // water below the surface live over a buried headland: that layer of the tile is solid rock
        public static bool FitsBelow(SpeciesDefinition def, HexCell cell) =>
            ((!Niches.InSoil(def) && !Niches.OnSeabed(def)) ||
             (!Blocks(cell.Under) && (!Niches.OnSeabed(def) || IsWaterBed(cell.Under) || (cell.IsWater && cell.Under == UnderKind.Cave))))
            && !(cell.IsWater && cell.Under == UnderKind.Rock && !Niches.InSoil(def) && Niches.LayerOf(Niches.Of(def, cell)) == MapLayer.Under);

        public static string Name(UnderKind kind) => Loc.T(kind switch
        {
            UnderKind.Rock       => "Underground",
            UnderKind.Cave       => "Caves",
            UnderKind.Seabed     => "Seabed",
            UnderKind.DeepSeabed => "Deep seabed",
            UnderKind.Lakebed    => "Lakebed",
            UnderKind.Bedrock    => "Solid bedrock (impassable)",
            _                    => kind.ToString(),
        });

        // A seabed or lakebed built of stromatolites is its own kind of floor (painted as one, see
        // MapFeatureMeshes.CoverOf), not a plant on it
        public static bool IsFloor(PlantDefinition plant) => plant != null && plant.form == "Stromatolite";

        public static string FloorName(HexCell cell)
        {
            if (HexGrid.Instance != null && HexGrid.Instance.ShowsStromatoliteFloor(cell))
                return Loc.T(cell.Under == UnderKind.Seabed ? "Stromatolite seabed" : "Stromatolite lakebed");
            return Name(cell.Under);
        }

        public static string Name(UnderFeature feature) => Loc.T(feature switch
        {
            UnderFeature.Volcano => "underwater volcano",
            UnderFeature.Vents   => "hydrothermal vents",
            UnderFeature.Geothermal => "shallow hydrothermal field",
            UnderFeature.Trench  => "ocean trench",
            _                    => null,
        });
    }
}
