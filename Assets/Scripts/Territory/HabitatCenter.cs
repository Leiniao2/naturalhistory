using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Players;
using NaturalHistory.World;
using UnityEngine;

namespace NaturalHistory.Territory
{
    // A player's home range: a named center hex and its 6 neighbours, which always belong to the
    // player. More hexes are claimed by the player's colonies, each its own (see TerritoryManager).
    //
    // What a center gives depends on where it stands, all over its range (Range: its core, and the
    // tiles its owner's bioworks built in it hold, TerritoryManager):
    //   - EP a turn: CenterBasePoints and PointsPerLandform for every landform in it (Landforms:
    //     sea, deep sea, lake, plain, hills, mountains, desert, wetland, ice, rivers, caves, reefs,
    //     volcanoes, canyons, karst...). A center where the land meets the sea and the hills earns
    //     several times what one in the middle of a plain or the open ocean does.
    //   - Healing: its owner's resting animals anywhere in its range heal HealPerPlant more of their
    //     HP a turn for every plant species growing in it, up to MaxHeal.
    public class HabitatCenter
    {
        public Player Owner { get; }
        public CenterSite Site { get; }
        public HexCell Cell => Site.Cell;
        public MapLayer Layer => Site.HoldLayer; // the layer it is in (another layer of its tile can have a center of its own)
        public IReadOnlyList<HexCell> Core { get; } // Cell and its neighbours (two rings with vast_heartland, TerritoryManager)
        public string Name { get; }
        // The core and the tiles held by the owner's bioworks built in it (TerritoryManager.RecomputeTerritory)
        public IReadOnlyCollection<HexCell> Range => range;
        public bool InRange(HexCell cell) => cell != null && range.Contains(cell);
        private HashSet<HexCell> range;

        public HabitatCenter(Player owner, CenterSite site, IReadOnlyList<HexCell> core, string name)
        {
            Owner = owner;
            Site  = site;
            Core  = core;
            Name  = name;
            range = new HashSet<HexCell>(core.Where(c => c != null));
        }

        internal void SetRange(HashSet<HexCell> cells) { range = cells; countedFrame = -1; }

        // Counted at most once a frame (income, healing and the panels all ask, for every center):
        // the ground and plants don't change within one
        public List<string> Landforms   { get { Count(); return landforms; } }
        public int PlantSpecies         { get { Count(); return plantSpecies; } }
        private List<string> landforms;
        private int plantSpecies, countedFrame = -1, countedGround = -1;
        private static int groundChanges;
        internal static void GroundChanged() => groundChanges++; // (HexGrid.TerrainChanged): count again
        private void Count()
        {
            if (countedFrame == Time.frameCount && countedGround == groundChanges && landforms != null) return;
            countedFrame  = Time.frameCount;
            countedGround = groundChanges;
            landforms    = LandformsOf(range);
            plantSpecies = PlantsOf(range);
        }
        public int Points               => PointsFor(Landforms.Count);
        public float HealShare          => HealFor(PlantSpecies);

        // ---------- Landforms and plants ----------

        public const int CenterBasePoints  = 1; // EP a turn of a center, before difficulty and period (Bioworks.IncomeFor) ...
        public const int PointsPerLandform = 2; // ... and for each landform in its range
        public const float HealPerPlant    = 0.015f; // of the max HP, a turn at rest, for each plant species in its range
        public const float MaxHeal         = 0.2f;

        public static int PointsFor(int landforms) => CenterBasePoints + PointsPerLandform * landforms;
        public static float HealFor(int plants) => Mathf.Min(MaxHeal, HealPerPlant * plants);

        // The different landforms on the tiles (English names, for Loc.T), from the ground's shape
        // and water rather than what grows on it: savanna, steppe, rainforest and the ground covers
        // of earlier periods are all plain (their plants count for the healing instead)
        public static List<string> LandformsOf(IEnumerable<HexCell> cells)
        {
            var found = new List<string>();
            void Add(string name) { if (name != null && !found.Contains(name)) found.Add(name); }
            foreach (var cell in cells)
            {
                if (cell?.Terrain == null) continue;
                Add(Ground(cell));
                Add(Feature(cell.Feature));
                if (cell.HasRiver) Add("River");
                if (cell.IsHighMountain) Add("High mountain");
                if (cell.Under == UnderKind.Cave) Add("Caves");
                Add(cell.UnderFeature switch
                {
                    UnderFeature.Volcano    => "Seamount",
                    UnderFeature.Vents      => "Hydrothermal vents",
                    UnderFeature.Geothermal => "Hydrothermal field",
                    UnderFeature.Trench     => "Ocean trench",
                    _                       => null,
                });
            }
            return found;
        }

        private static string Ground(HexCell cell) => cell.Terrain.kind switch
        {
            TerrainKind.SaltWater  => cell.Under == UnderKind.DeepSeabed ? "Deep sea" : "Shallow sea",
            TerrainKind.FreshWater => "Lake",
            TerrainKind.Hill       => "Hills",
            TerrainKind.Mountain   => "Mountains",
            TerrainKind.Desert     => "Desert",
            TerrainKind.Wetland or TerrainKind.CoalSwamp => "Wetland",
            TerrainKind.IceSheet   => "Ice sheet",
            _                      => "Plain",
        };

        private static string Feature(TerrainFeature f) => f switch
        {
            TerrainFeature.Reef         => "Reef",
            TerrainFeature.Oasis        => "Oasis",
            TerrainFeature.Volcano      => "Volcano",
            TerrainFeature.Geothermal   => "Geothermal field",
            TerrainFeature.Mesa         => "Mesa",
            TerrainFeature.WhiteCliffs  => "White cliffs",
            TerrainFeature.SaltLake or TerrainFeature.PinkSaltLake => "Salt lake",
            TerrainFeature.Danxia       => "Danxia (rainbow hills)",
            TerrainFeature.Karst        => "Karst towers",
            TerrainFeature.Yardang      => "Yardang",
            TerrainFeature.Glacial      => "Glacial cirque",
            _                           => null,
        };

        // The different plant species growing on the tiles, on land and under the water
        // (stromatolites too: the only cover of the earliest seabeds)
        public static int PlantsOf(IEnumerable<HexCell> cells)
        {
            var found = new HashSet<PlantDefinition>();
            foreach (var cell in cells)
            {
                if (cell == null) continue;
                foreach (var p in cell.Plants) if (p != null) found.Add(p);
                foreach (var p in cell.UnderPlants) if (p != null) found.Add(p);
            }
            return found.Count;
        }
    }
}
