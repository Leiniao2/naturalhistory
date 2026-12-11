namespace NaturalHistory.Core
{
    public enum GeologicalAge { Ediacaran, Cambrian, Ordovician, Silurian, Devonian, Carboniferous, Permian, Triassic, Jurassic, Cretaceous, Paleogene, Neogene, Quaternary }
    public static class Loc { public static string T(string s) => s; }
}
namespace NaturalHistory.World
{
    public enum TerrainKind { SaltWater, FreshWater, Plain, Hill, Mountain, Desert, Wetland, Tundra, IceSheet, Savanna, Rainforest, Steppe, Barren, MicrobialMat, Mossland, FernPrairie, CoalSwamp }
    public enum TerrainFeature { None, BroadleafForest, ConiferForest, Jungle, Reef, Oasis, Volcano, Geothermal, Mesa, Canyon, Fjord, WhiteCliffs, SaltLake, PinkSaltLake, Danxia, Karst }
    public enum UnderKind { Rock, Cave, Seabed, DeepSeabed, Lakebed, Bedrock }
    public static class UnderView { public static bool IsFloor(PlantDefinition p) => p != null && p.form == "Stromatolite"; }
}
