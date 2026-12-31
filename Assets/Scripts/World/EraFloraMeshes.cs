using System.Collections.Generic;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    // Period-specific plants for the map props (see EraFlora for which terrain each period has).
    // Same low-poly, vertex-coloured style as the rest of MapFeatureMeshes. From the Paleogene on,
    // forests, reefs and oases use the modern meshes.
    public static partial class MapFeatureMeshes
    {
        static readonly Color FernGreen      = new(0.25f, 0.50f, 0.20f);
        static readonly Color FernDark       = new(0.14f, 0.34f, 0.16f);
        static readonly Color FernLight      = new(0.45f, 0.62f, 0.26f);
        static readonly Color FernTrunk      = new(0.26f, 0.19f, 0.13f);
        static readonly Color CycadTrunk     = new(0.44f, 0.34f, 0.22f);
        static readonly Color CycadLeaf      = new(0.16f, 0.36f, 0.15f);
        static readonly Color CycadCone      = new(0.70f, 0.45f, 0.18f);
        static readonly Color LycopsidBark   = new(0.36f, 0.38f, 0.28f);
        static readonly Color LycopsidLeaf   = new(0.20f, 0.40f, 0.16f);
        static readonly Color CalamitesStem  = new(0.40f, 0.48f, 0.24f);
        static readonly Color Horsetail      = new(0.38f, 0.52f, 0.22f);
        static readonly Color Moss           = new(0.30f, 0.46f, 0.16f);
        static readonly Color MossLight      = new(0.46f, 0.56f, 0.20f);
        static readonly Color Rhynia         = new(0.42f, 0.54f, 0.24f);
        static readonly Color Glossopteris   = new(0.32f, 0.42f, 0.18f);
        static readonly Color GinkgoLeaf     = new(0.50f, 0.62f, 0.24f);
        static readonly Color AraucariaGreen = new(0.12f, 0.30f, 0.16f);
        static readonly Color CordaitesLeaf  = new(0.18f, 0.36f, 0.16f);
        static readonly Color Stromatolite   = new(0.55f, 0.50f, 0.42f);
        static readonly Color MatOlive       = new(0.36f, 0.36f, 0.22f);
        static readonly Color MatPurple      = new(0.36f, 0.28f, 0.26f);
        static readonly Color BarrenGrey     = new(0.48f, 0.46f, 0.44f);
        static readonly Color BarrenRed      = new(0.58f, 0.42f, 0.34f);
        static readonly Color SwampWater     = new(0.12f, 0.18f, 0.12f);
        static readonly Color Archaeocyath   = new(0.86f, 0.78f, 0.62f);
        static readonly Color[] PaleozoicReefColors =
        {
            new(0.85f, 0.70f, 0.50f), new(0.75f, 0.55f, 0.70f), new(0.90f, 0.80f, 0.60f), new(0.70f, 0.45f, 0.35f),
        };

        // (needle, tip) colours for the conifers of each period
        static readonly (Color, Color) Walchia = (new(0.16f, 0.34f, 0.20f), new(0.28f, 0.46f, 0.26f));
        static readonly (Color, Color) Voltzia = (new(0.18f, 0.36f, 0.22f), new(0.30f, 0.48f, 0.28f));
        static readonly (Color, Color) Redwood = (new(0.10f, 0.28f, 0.18f), new(0.20f, 0.40f, 0.24f));
        static readonly (Color, Color) Magnolia = (new(0.18f, 0.40f, 0.18f), new(0.32f, 0.54f, 0.22f));

        // Leaf colour multiplier of the plant being built (PlantDefinition.tint); white otherwise
        static Color leafTint = Color.white;
        static Color L(Color c) => c * leafTint;

        // ---- Forests, reefs and oases ----

        // A stand of the period's trees with undergrowth, or null before the first forests (Devonian).
        public static Mesh CreateEraForest(System.Random rng, float size, GeologicalAge age, TerrainFeature feature)
        {
            if (age < GeologicalAge.Devonian) return null;
            if (age >= GeologicalAge.Paleogene)
                return feature == TerrainFeature.Jungle ? CreateJungle(rng, size) : CreateForest(rng, size, feature == TerrainFeature.ConiferForest);

            bool conifer = feature == TerrainFeature.ConiferForest, jungle = feature == TerrainFeature.Jungle;
            var b = new Builder { Foliage = true }; // plants: rough, speckled leaf clumps
            float spread = 0.5f * size;
            var trees = Scatter(rng, jungle ? rng.Next(8, 12) : rng.Next(5, 8), spread, (jungle ? 0.15f : 0.2f) * size, new List<Vector2>());
            foreach (var p in trees)
            {
                float s = size * Range(rng, 0.85f, 1.1f) * Mathf.Lerp(1.1f, 0.8f, p.magnitude / spread);
                AddEraTree(b, rng, new Vector3(p.x, 0f, p.y), s, age, conifer, jungle);
            }
            foreach (var p in Scatter(rng, rng.Next(3, 7), 0.62f * size, 0.1f * size, trees))
                AddUndergrowth(b, rng, new Vector3(p.x, 0f, p.y), size, age);
            return b.ToMesh($"{age}{feature}");
        }

        static void AddEraTree(Builder b, System.Random rng, Vector3 root, float s, GeologicalAge age, bool conifer, bool jungle)
        {
            double r = rng.NextDouble();
            switch (age)
            {
                case GeologicalAge.Devonian:
                    if (jungle) { if (r < 0.7) AddWattieza(b, rng, root, s); else AddLepidodendron(b, rng, root, s * 0.6f); }
                    else if (r < 0.8) AddArchaeopteris(b, rng, root, s);
                    else AddWattieza(b, rng, root, s);
                    break;
                case GeologicalAge.Carboniferous:
                    if (conifer)     AddCordaites(b, rng, root, s);
                    else if (jungle) { if (r < 0.45) AddLepidodendron(b, rng, root, s); else if (r < 0.65) AddSigillaria(b, rng, root, s);
                                       else if (r < 0.85) AddCalamites(b, rng, root, s); else AddTreeFern(b, rng, root, s); }
                    else             { if (r < 0.35) AddLepidodendron(b, rng, root, s); else if (r < 0.6) AddTreeFern(b, rng, root, s);
                                       else if (r < 0.8) AddSigillaria(b, rng, root, s); else AddCordaites(b, rng, root, s); }
                    break;
                case GeologicalAge.Permian:
                    if (conifer)     AddConifer(b, rng, root, s, Walchia.Item1, Walchia.Item2);
                    else if (jungle) { if (r < 0.45) AddTreeFern(b, rng, root, s); else if (r < 0.7) AddCycad(b, rng, root, s * 1.4f); else AddCalamites(b, rng, root, s); }
                    else if (r < 0.75) AddGlossopteris(b, rng, root, s);
                    else AddConifer(b, rng, root, s, Walchia.Item1, Walchia.Item2);
                    break;
                case GeologicalAge.Triassic:
                    if (conifer)     AddConifer(b, rng, root, s, Voltzia.Item1, Voltzia.Item2);
                    else if (jungle) { if (r < 0.55) AddTreeFern(b, rng, root, s); else AddCycad(b, rng, root, s * 1.4f); }
                    else             { if (r < 0.4) AddConifer(b, rng, root, s, Voltzia.Item1, Voltzia.Item2); else if (r < 0.7) AddGinkgo(b, rng, root, s); else AddCycad(b, rng, root, s * 1.4f); }
                    break;
                case GeologicalAge.Jurassic:
                    if (conifer)     { if (r < 0.6) AddAraucaria(b, rng, root, s); else AddConifer(b, rng, root, s, Redwood.Item1, Redwood.Item2); }
                    else if (jungle) { if (r < 0.6) AddTreeFern(b, rng, root, s * 1.1f); else AddCycad(b, rng, root, s * 1.5f); }
                    else             { if (r < 0.4) AddAraucaria(b, rng, root, s); else if (r < 0.65) AddGinkgo(b, rng, root, s); else AddTreeFern(b, rng, root, s * 1.1f); }
                    break;
                default: // Cretaceous: flowering trees spread among the conifers
                    if (conifer)     AddConifer(b, rng, root, s, Redwood.Item1, Redwood.Item2);
                    else if (jungle) { if (r < 0.5) AddBroadleaf(b, rng, root, s, Magnolia.Item1, Magnolia.Item2); else if (r < 0.75) AddTreeFern(b, rng, root, s); else AddPalm(b, rng, root, s * 1.1f); }
                    else             { if (r < 0.55) AddBroadleaf(b, rng, root, s, Magnolia.Item1, Magnolia.Item2); else if (r < 0.8) AddConifer(b, rng, root, s, Redwood.Item1, Redwood.Item2); else AddGinkgo(b, rng, root, s); }
                    break;
            }
        }

        static void AddUndergrowth(Builder b, System.Random rng, Vector3 root, float size, GeologicalAge age)
        {
            switch (age)
            {
                case GeologicalAge.Devonian:
                    if (rng.NextDouble() < 0.5) AddMossCushion(b, rng, root, size * Range(rng, 0.03f, 0.05f));
                    else AddHorsetails(b, rng, root, size * 0.07f, L(Rhynia));
                    break;
                case GeologicalAge.Carboniferous:
                    if (rng.NextDouble() < 0.5) AddHorsetails(b, rng, root, size * 0.1f, L(Horsetail));
                    else AddGroundFern(b, rng, root, size * 0.09f);
                    break;
                case GeologicalAge.Jurassic:
                    AddGroundFern(b, rng, root, size * Range(rng, 0.11f, 0.15f));
                    break;
                default:
                    AddGroundFern(b, rng, root, size * Range(rng, 0.07f, 0.1f));
                    break;
            }
        }

        // Before the Middle Triassic there were no modern (scleractinian) corals: Cambrian reefs are
        // stromatolites and archaeocyathid sponges, later Paleozoic ones tabulate and rugose corals,
        // sponges and crinoid meadows.
        public static Mesh CreateEraReef(System.Random rng, float size, GeologicalAge age)
        {
            if (age >= GeologicalAge.Triassic) return CreateReef(rng, size);
            var b = new Builder();
            foreach (var p in Scatter(rng, rng.Next(7, 12), 0.6f * size, 0.12f * size, new List<Vector2>()))
            {
                var root = new Vector3(p.x, -0.02f, p.y);
                float r  = size * Range(rng, 0.05f, 0.09f);
                if (age <= GeologicalAge.Cambrian) // Ediacaran Cloudina reefs look much the same
                {
                    if (rng.NextDouble() < 0.6) AddBlob(b, rng, root + Vector3.up * r * 0.3f, r, 0.6f, 0, Shade(rng, Stromatolite));
                    else for (int k = rng.Next(2, 5); k > 0; k--) AddCup(b, rng, root, r * 1.6f, Shade(rng, Archaeocyath));
                    continue;
                }
                var color = Shade(rng, PaleozoicReefColors[rng.Next(PaleozoicReefColors.Length)]);
                switch (rng.Next(4))
                {
                    case 0: AddBlob(b, rng, root + Vector3.up * r * 0.3f, r, 0.5f, 0, color); break; // tabulate coral head
                    case 1: for (int k = rng.Next(2, 5); k > 0; k--) AddCup(b, rng, root, r * 1.4f, color); break; // rugose horn corals
                    case 2: AddCrinoid(b, rng, root, r * 2.6f, color); break;
                    default: AddCup(b, rng, root, r * 2f, color * 1.05f); break; // vase sponge
                }
            }
            return b.ToMesh($"{age}Reef");
        }

        // A spring-fed pool ringed with whatever grew by water in the period (palms from the Cretaceous).
        public static Mesh CreateEraOasis(System.Random rng, float size, GeologicalAge age)
        {
            if (age >= GeologicalAge.Cretaceous) return CreateOasis(rng, size);
            var b = new Builder { Foliage = true }; // plants: rough, speckled leaf clumps
            var center = new Vector3(Range(rng, -0.06f, 0.06f) * size, 0.004f, Range(rng, -0.06f, 0.06f) * size);
            AddOasisShore(b, rng, center, 0.24f * size, size, green: age >= GeologicalAge.Devonian);

            int plants  = rng.Next(3, 6);
            float angle = Range(rng, 0f, 360f);
            for (int i = 0; i < plants; i++, angle += 360f / plants + Range(rng, -30f, 30f))
            {
                float a = angle * Mathf.Deg2Rad, d = Range(rng, 0.32f, 0.45f) * size;
                var at  = center + new Vector3(Mathf.Sin(a) * d, -0.004f, Mathf.Cos(a) * d);
                switch (age)
                {
                    case < GeologicalAge.Devonian:
                        if (i % 2 == 0) AddMatPatch(b, rng, at, size * 0.07f); else AddStromatolites(b, rng, at, size * 0.035f);
                        break;
                    case GeologicalAge.Devonian:
                        if (i % 2 == 0) AddHorsetails(b, rng, at, size * 0.08f, L(Rhynia)); else AddMossCushion(b, rng, at, size * 0.045f);
                        break;
                    case GeologicalAge.Carboniferous:
                        if (i % 2 == 0) AddCalamites(b, rng, at, size * 0.7f); else AddTreeFern(b, rng, at, size * 0.8f);
                        break;
                    default:
                        if (i % 2 == 0) AddCycad(b, rng, at, size * 1.2f); else AddTreeFern(b, rng, at, size * 0.85f);
                        break;
                }
            }
            return b.ToMesh($"{age}Oasis");
        }

        // ---- Ground details ----

        // Small props for a terrain tile in a period, or null if it has none. Falls back to the
        // modern details (CreateDetail) where nothing differs.
        public static Mesh CreateEraDetail(System.Random rng, float size, TerrainKind kind, GeologicalAge age)
        {
            var b = new Builder { Foliage = true }; // plants: rough, speckled leaf clumps
            var taken = new List<Vector2>();
            // older periods: more and bigger of their small plants and mats, spread wider (AgeBoost);
            // the size follows the same era zoom as animals (SpeciesColonies.AgeZoom)
            float grow = SpeciesColonies.AgeZoom(age), dense = AgeBoost(age);
            List<Vector2> Spots(int min, int max, float gap)
            {
                int count = Mathf.RoundToInt(rng.Next(min, max + 1) * (kind == TerrainKind.Barren ? 1f : dense));
                var spots = Scatter(rng, count, (dense > 1.2f ? 0.8f : 0.62f) * size, gap * size, taken);
                taken.AddRange(spots);
                return spots;
            }
            Vector3 At(Vector2 p) => new(p.x, 0f, p.y);
            void Flexible(Vector3 root, float flex, System.Action add)
            {
                int from = b.VertexCount;
                add();
                MakeFlexible(b, from, root, flex, size);
            }

            switch (kind)
            {
                case TerrainKind.Barren:
                    foreach (var p in Spots(2, 5, 0.12f))
                        AddRock(b, rng, At(p), size * Range(rng, 0.03f, 0.07f), Color.Lerp(BarrenGrey, BarrenRed, Range(rng, 0f, 1f)));
                    foreach (var p in Spots(2, 5, 0.06f))
                        AddRock(b, rng, At(p), size * Range(rng, 0.012f, 0.022f), Color.Lerp(BarrenGrey, BarrenRed, Range(rng, 0f, 1f)));
                    break;
                case TerrainKind.MicrobialMat:
                    foreach (var p in Spots(2, 4, 0.15f)) AddMatPatch(b, rng, At(p), size * grow * Range(rng, 0.05f, 0.09f));
                    foreach (var p in Spots(1, 3, 0.15f)) AddStromatolites(b, rng, At(p), size * grow * Range(rng, 0.03f, 0.05f));
                    break;
                case TerrainKind.Mossland:
                    foreach (var p in Spots(4, 7, 0.1f)) AddMossCushion(b, rng, At(p), size * grow * Range(rng, 0.03f, 0.055f));
                    if (age >= GeologicalAge.Silurian)
                        foreach (var p in Spots(2, 4, 0.08f)) Flexible(At(p), 1f, () => AddCooksonia(b, rng, At(p), size * grow * 0.06f));
                    if (age == GeologicalAge.Devonian)
                        foreach (var p in Spots(1, 3, 0.1f)) Flexible(At(p), 0.8f, () => AddHorsetails(b, rng, At(p), size * grow * 0.07f, L(Rhynia)));
                    break;
                case TerrainKind.FernPrairie:
                    // Jurassic fern prairies: ferns as tall as a person, the "grassland" of the dinosaurs
                    float fern = age == GeologicalAge.Jurassic ? 0.15f : age is GeologicalAge.Triassic or GeologicalAge.Cretaceous ? 0.1f : 0.085f;
                    foreach (var p in Spots(3, 6, fern * 1.4f)) Flexible(At(p), 0.6f, () => AddGroundFern(b, rng, At(p), size * fern * Range(rng, 0.8f, 1.2f)));
                    foreach (var p in Spots(0, 2, 0.1f)) Flexible(At(p), 0.8f, () => AddHorsetails(b, rng, At(p), size * 0.08f, L(Horsetail)));
                    if (age >= GeologicalAge.Permian && rng.NextDouble() < 0.35)
                        foreach (var p in Spots(1, 1, 0.2f)) AddCycad(b, rng, At(p), size * Range(rng, 0.7f, 1f));
                    if (age is GeologicalAge.Carboniferous or GeologicalAge.Jurassic && rng.NextDouble() < 0.25)
                        foreach (var p in Spots(1, 1, 0.25f)) AddTreeFern(b, rng, At(p), size * Range(rng, 0.6f, 0.8f));
                    if (age == GeologicalAge.Cretaceous) // the first flowers
                        foreach (var p in Spots(0, 3, 0.06f))
                            SmallFlower(b, rng, At(p) + Vector3.up * 0.02f * size, 0.016f * size, Vector3.up, FlowerColors[rng.Next(FlowerColors.Length)], GoldenHeart);
                    break;
                case TerrainKind.CoalSwamp:
                    foreach (var p in Spots(1, 2, 0.18f)) AddPond(b, rng, At(p) + Vector3.up * 0.004f, size * Range(rng, 0.06f, 0.1f), SwampWater);
                    foreach (var p in Spots(2, 4, 0.12f)) AddHorsetails(b, rng, At(p), size * 0.13f, L(Horsetail));
                    if (rng.NextDouble() < 0.4)
                        foreach (var p in Spots(1, 1, 0.25f)) AddLepidodendron(b, rng, At(p), size * 0.55f);
                    break;
                // Reeds, sedges and water lilies are flowering plants
                case TerrainKind.Wetland when age < GeologicalAge.Cretaceous:
                    foreach (var p in Spots(3, 5, 0.12f)) AddHorsetails(b, rng, At(p), size * 0.1f, L(Horsetail));
                    foreach (var p in Spots(1, 3, 0.12f)) AddGroundFern(b, rng, At(p), size * 0.08f);
                    break;
                case TerrainKind.Rainforest when age < GeologicalAge.Paleogene:
                    foreach (var p in Spots(3, 5, 0.14f)) AddGroundFern(b, rng, At(p), size * 0.11f);
                    foreach (var p in Spots(0, 2, 0.2f)) AddCycad(b, rng, At(p), size * 0.8f);
                    break;
                case TerrainKind.Hill when age < GeologicalAge.Paleogene:
                    foreach (var p in Spots(2, 4, 0.15f)) AddRock(b, rng, At(p), size * Range(rng, 0.04f, 0.07f), Rock);
                    foreach (var p in Spots(2, 4, 0.12f)) AddGroundFern(b, rng, At(p), size * 0.07f);
                    break;
                // Paleogene open country: herbs and shrubs, grasses only just appearing
                case TerrainKind.Plain when age == GeologicalAge.Paleogene:
                    foreach (var p in Spots(2, 4, 0.12f))
                        AddBlob(b, rng, At(p) + Vector3.up * 0.01f * size, size * Range(rng, 0.035f, 0.05f), 0.7f, 0, Shade(rng, Shrub));
                    foreach (var p in Spots(1, 3, 0.1f)) AddTuft(b, rng, At(p), size, Grass);
                    foreach (var p in Spots(0, 3, 0.06f))
                        SmallFlower(b, rng, At(p) + Vector3.up * 0.02f * size, 0.018f * size, Vector3.up, FlowerColors[rng.Next(FlowerColors.Length)], GoldenHeart);
                    break;
                default:
                    return CreateDetail(rng, size, kind);
            }
            return b.ToMesh($"{age}{kind}Detail");
        }

        // ---- Plant species (plants.json) ----

        // Highest icosphere detail leaf clumps may use (open ground drops to the 20-face version;
        // forest stands keep 80 faces so crowns read as round, not boxy)
        static int maxBlobDetail = 1;

        // Blobs smaller than this use the 20-face version (smooth shading hides it on small clumps);
        // set in forest stands, where thousands of clumps would otherwise cost millions of triangles
        static float smallBlobRadius = 0f;

        // Fine detail for the under layer's water plants and fungi: they are grown large (more so
        // in early ages, see AgeSize) and seen close up, where the low-poly shapes read as a mosaic.
        // Balls become 80- or 320-face spheres, stems round 10-sided tubes, fronds and caps smooth
        // curves. Stones stay angular. Set by CreateUnderDetail while it builds a tile.
        static bool fineDetail;
        static float fineBlobRadius; // balls at least this big get the 320-face sphere

        // A dense stand filling the whole hex out to its edges, so neighbouring forest tiles run into
        // each other: mostly the dominant canopy species, some of the second (which neighbouring
        // regions tend to share, softening the change), with understory between the trunks. The
        // stand is hex-shaped, so HexGrid only turns it by multiples of 60°. A climber (lianas, vines,
        // stranglers; ClimberShapes.cs) grows on the big middle tree and some of the others.
        public static Mesh CreatePlantStand(System.Random rng, float size, PlantDefinition canopy, PlantDefinition canopy2, PlantDefinition under,
                                             PlantDefinition fungus = null, PlantDefinition climber = null)
        {
            var b = new Builder { Foliage = true }; // plants: rough, speckled leaf clumps
            bool dense = canopy.form is "Palm" or "TreeFern" or "Calamites" or "Bamboo" or "Cycad" or "Mangrove" or "Lycopsid" or "Sigillaria";
            float apothem = 0.8660254f * size;
            smallBlobRadius = 0.09f * size;
            // a handful of trees, so each one reads as a tree with its own crown, blossom, fruit or
            // spore cones (built in that much more detail: EarlyTrees.cs); the one nearest the middle
            // is a big old tree of the dominant species
            // (banyans and flame trees: only three or four, grown big, each with its own spreading
            // crown, aerial roots or bloom: BigTree, PlantShapesFine.cs)
            // (the modern card-crown broadleaves, oaks, maples, beeches…: as many as other forests and
            // a little smaller, close enough for their crowns to meet in one canopy; three or four
            // of them stood apart over open ground, CardStand)
            bool cards = CardCrown(canopy);
            bool big = BigTree(canopy) && !cards;
            var trees = HexScatter(rng, big ? rng.Next(3, 5) : dense ? Thin(rng.Next(9, 13)) : Thin(rng.Next(7, 10)), apothem * 0.95f, (big ? 0.5f : dense ? 0.17f : cards ? CardStandGap : 0.22f) * size, new List<Vector2>(),
                                   0.2f * size * TargetSpan(canopy), 0.35f * size * TargetSpan(canopy)); // (round a biowork: its crown clear of it, and of the view to it)
            int feature = 0;
            for (int i = 1; i < trees.Count; i++) if (trees[i].sqrMagnitude < trees[feature].sqrMagnitude) feature = i;
            for (int i = 0; i < trees.Count; i++)
            {
                var p = trees[i];
                var plant = i != feature && canopy2 != null && rng.NextDouble() < 0.3 ? canopy2 : canopy;
                float s = size * (dense ? Range(rng, 0.75f, 1f) : Range(rng, 0.85f, 1.15f)) * (i == feature ? (big || cards ? 1.15f : 1.35f) : 1f)
                        * (big && BigTree(plant) ? 1.2f : cards && CardCrown(plant) ? CardStandSize : 1f);
                int from = b.VertexCount;
                var treeRoot = new Vector3(p.x, 0f, p.y);
                AddCanopyPlant(b, rng, treeRoot, s, plant);
                b.ScaleFrom(from, treeRoot, MeasuredSpanScale(b, from, treeRoot, plant) * StandCrown);
                if (climber != null && (i == feature || rng.NextDouble() < ClimberShare))
                {
                    int climberFrom = b.VertexCount;
                    AddClimber(b, rng, treeRoot, from, s, climber);
                    b.ScaleFrom(climberFrom, treeRoot, MeasuredSpanScale(b, climberFrom, treeRoot, climber) * StandCrown);
                }
                b.SinkBase(from, 0.02f * size, 0.12f * size);
            }
            if (under != null)
                foreach (var p in HexScatter(rng, Denser(rng.Next(10, 16)), apothem * 0.97f, 0.08f * size * LandGap, trees))
                {
                    int from = b.VertexCount;
                    AddGroundPlant(b, rng, new Vector3(p.x, 0f, p.y), size, under, 0.8f);
                    b.SinkBase(from, 0.005f * size, 0.04f * size);
                }
            AddLandFungi(b, rng, size, fungus, trees); // the odd tile (LandFungi.cs)
            smallBlobRadius = 0f;
            return b.ToMesh($"Stand_{canopy.id}_{canopy2?.id}_{under?.id}_{climber?.id}");
        }

        // A forest of card-crown broadleaves (CreatePlantStand): its trees this much of their size
        // and at least this far apart (× the cell size), so seven to nine crowns close up
        const float CardStandSize = 0.8f;
        const float CardStandGap  = 0.24f;

        // Forests are thinned to this share of their trees, so the crowns don't hide the animals under them
        // (not the few big trees of a banyan or flame-tree stand)
        const float StandThin = 0.65f;
        // A canopy tree's data size is a span of about 1.2 tiles' width on average (up to 1.9), wider than the
        // tile it stands on: drawn at that size the crowns piled up into one roof. A stand draws them this much smaller.
        const float StandCrown = 0.7f;
        static int Thin(int trees) => Mathf.Max(3, Mathf.RoundToInt(trees * StandThin));

        // Share of a stand's trees (besides the big middle one) that a climber grows on
        const float ClimberShare = 0.4f;

        // Open ground covering the whole hex: many clumps of the main species, fewer of the second,
        // and the terrain's stones.
        public static Mesh CreatePlantGround(System.Random rng, float size, PlantDefinition main, PlantDefinition second, TerrainKind kind,
                                             IReadOnlyList<PlantDefinition> extras = null, bool sparse = false, PlantDefinition fungus = null)
        {
            var b = new Builder { Foliage = true }; // plants: rough, speckled leaf clumps
            var taken = new List<Vector2>();
            float apothem = 0.8660254f * size;
            bool big = main.form is "Cactus" or "Cycad" or "Bennettitalean" or "Succulent" or "Shrub";
            maxBlobDetail = 0;
            void Plant(PlantDefinition plant, int min, int max, float gap, float scale)
            {
                // a smaller species (its actual drawn span, PlantSpan) grows that much more thickly,
                // packed proportionally closer, so a tile of tiny moss looks as full as one of big
                // ferns. Not in a sparse/barren region: it's meant to look nearly empty, not refilled
                // to the usual fullness just because the species itself is small (a desert's cacti, say).
                float span = TargetSpan(plant);
                float density = sparse ? 1f : Mathf.Clamp(1f / span, 0.6f, 2.2f);
                int count = Mathf.Max(1, Mathf.RoundToInt(rng.Next(min, max + 1) * density));
                float minGap = (plant.form == "Shrub" ? Mathf.Max(gap, 0.5f * span * scale) : gap * span)
                             * size * LandGap * Mathf.Sqrt(HerbScale) * Mathf.Lerp(1f, AgeSize, 0.5f) / Mathf.Max(AgeDensity, 1f);
                var spots = HexScatter(rng, Denser(count), apothem * 0.96f, minGap, taken);
                taken.AddRange(spots);
                foreach (var p in spots)
                {
                    int from = b.VertexCount;
                    AddGroundPlant(b, rng, new Vector3(p.x, 0f, p.y), size, plant, scale * Range(rng, 0.85f, 1.1f));
                    b.SinkBase(from, 0.005f * size, 0.04f * size);
                }
            }
            if (sparse) Plant(main, big ? 1 : 2, big ? 3 : 4, 0.35f, 1f); // a thinly planted region: a few, well apart
            else if (big) Plant(main, 6, 10, 0.16f, 1f);
            else     Plant(main, 14, 22, 0.09f, 0.95f);
            if (second != null) Plant(second, 4, 8, 0.1f, 0.9f);
            if (extras != null) foreach (var extra in extras) Plant(extra, 2, 4, 0.1f, Range(rng, 0.75f, 1.05f)); // a few others mixed in

            var stone = kind switch
            {
                TerrainKind.Desert => Sandstone,
                TerrainKind.Barren => Color.Lerp(BarrenGrey, BarrenRed, Range(rng, 0f, 1f)),
                TerrainKind.Tundra => Lichen,
                _                  => Rock,
            };
            if (kind is TerrainKind.Desert or TerrainKind.Barren or TerrainKind.Hill or TerrainKind.Tundra or TerrainKind.Steppe)
                foreach (var p in HexScatter(rng, rng.Next(2, 5), apothem * 0.9f, 0.1f * size, taken))
                    AddRock(b, rng, new Vector3(p.x, 0f, p.y), size * Range(rng, 0.025f, 0.05f), stone);
            AddLandFungi(b, rng, size, fungus, taken); // the odd tile (LandFungi.cs)
            maxBlobDetail = 1;
            return b.ToMesh($"Ground_{main.id}_{second?.id}");
        }

        // Up to `count` points inside a pointy-top hexagon with the given apothem (centre to edge),
        // each at least minGap from the others and from `taken`.
        // Older periods' plants are small (mosses, Cooksonia, Rhynia, early ferns) and would be hard
        // to see at map scale, so meshes built for them grow their plants bigger (AgeSize) and more
        // of them (AgeDensity); from the Jurassic on there are half as many. Set by PlantPlanner while
        // it builds a period's meshes.
        // AgeSize follows the same era zoom as animals (SpeciesColonies.AgeZoom): the older the age,
        // the bigger the multiplier, so a tiny Ediacaran alga or Devonian Cooksonia still reads at map
        // scale without needing its own hand-tuned value.
        static float AgeSize = 1f, AgeDensity = 1f;
        static GeologicalAge CurrentAge = GeologicalAge.Quaternary; // for PlantSpan's age-narrowed [min,max]
        public static void SetAgeBoost(GeologicalAge age)
        {
            CurrentAge = age;
            AgeSize = SpeciesColonies.AgeZoom(age);
            AgeDensity = AgeBoost(age);
            AgeWaterDensity = WaterBoost(age);
            AgeWaterSize = SpeciesColonies.AgeZoom(age);
            AgeThin = age >= GeologicalAge.Cretaceous ? 0.8f : 1f;
        }

        // Cave and soil fungi in the late periods: one clump in five left out (UnderMeshes)
        static float AgeThin = 1f;

        // Seabed and lakebed beds thicken through time as marine plants diversify: thin early algal
        // turfs, Mesozoic seagrass and kelp beds, dense modern meadows and forests (UnderMeshes).
        static float AgeWaterDensity = 1f;
        // Water plants' era zoom, same curve as AgeSize and as animals (SpeciesColonies.AgeZoom): an
        // Ediacaran alga a few centimetres wide is grown enough to still read on the seabed (UnderMeshes)
        static float AgeWaterSize = 1f;
        static float WaterBoost(GeologicalAge age) => age switch
        {
            // later periods 20% sparser than they were (1.3 / 1.6 / 1.9 / 2.3): the beds stay full
            // but lighter to draw, and many of their tiles are painted meadows anyway (HexGrid.Under)
            <= GeologicalAge.Silurian   => 1f,
            <= GeologicalAge.Permian    => 1.04f,
            <= GeologicalAge.Jurassic   => 1.28f,
            GeologicalAge.Cretaceous    => 0.98f, // the last periods twice 20% sparser (were 1.52 / 1.84, then 1.22 / 1.47):
            _                           => 1.18f, // their seas are large and more of their beds are painted meadows
        };
        static float AgeBoost(GeologicalAge age) => age switch
        {
            // the first land plants a little fewer than they were (1.6 / 1.5 / 1.3), each drawn in
            // more detail with its spore sacs or cones (size itself now follows AgeZoom, SetAgeBoost)
            <= GeologicalAge.Silurian      => 1.3f,
            GeologicalAge.Devonian         => 1.2f,
            GeologicalAge.Carboniferous    => 1.15f,
            GeologicalAge.Permian          => 1.2f,
            GeologicalAge.Triassic         => 1.1f,
            _                              => 0.5f, // Jurassic on: plants are big enough to see, so half as many
        };
        // Land tiles in every period: 1.5x the ground plants and flowers, packed a little closer
        // so they all fit in the hex (trees are a fixed handful a tile: CreatePlantStand)
        const float LandDensity = 1.5f;
        static readonly float LandGap = 1f / Mathf.Sqrt(LandDensity);
        static int Denser(int count) => Mathf.RoundToInt(count * AgeDensity * LandDensity);

        // Where no plant may stand (a biowork's footprint, Bioworks): set while a tile's plants are
        // rebuilt round one, null otherwise
        static System.Func<Vector2, bool> plantKeepOut;
        public static void SetPlantKeepOut(System.Func<Vector2, bool> keepOut) => plantKeepOut = keepOut;

        static bool KeptOut(Vector2 p, float radius, float reach = 0f)
        {
            if (plantKeepOut == null) return false;
            if (plantKeepOut(p)) return true;
            if (radius <= 0f) return false;
            for (int step = 0; step <= 4; step++) // the crown, and the crown moved north along what it hides
            {
                var c = p + new Vector2(0f, reach * step / 4f);
                for (int k = 0; k < 8; k++)
                {
                    float a = k * Mathf.PI / 4f;
                    if (plantKeepOut(c + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * radius)) return true;
                }
                if (reach <= 0f) break;
            }
            return false;
        }

        // keepRadius: how far round each point must be clear of plantKeepOut too (a tree's crown);
        // keepReach: how far north of it as well (+z: what a tree of that height hides from the
        // camera, which looks north from high up)
        static List<Vector2> HexScatter(System.Random rng, int count, float apothem, float minGap, List<Vector2> taken,
                                        float keepRadius = 0f, float keepReach = 0f)
        {
            var placed = new List<Vector2>();
            float gapSq = minGap * minGap, radius = apothem / 0.8660254f;
            for (int tries = 0; tries < count * 15 && placed.Count < count; tries++)
            {
                var p = new Vector2(Range(rng, -apothem, apothem), Range(rng, -radius, radius));
                bool inside = true;
                for (int e = 0; e < 3 && inside; e++) // edge normals at 30°, 90°, 150° (and their opposites)
                {
                    float a = (60f * e + 30f) * Mathf.Deg2Rad;
                    inside = Mathf.Abs(p.x * Mathf.Sin(a) + p.y * Mathf.Cos(a)) <= apothem;
                }
                if (!inside || KeptOut(p, keepRadius, keepReach)) continue;
                if (placed.Exists(q => (q - p).sqrMagnitude < gapSq) || taken.Exists(q => (q - p).sqrMagnitude < gapSq)) continue;
                placed.Add(p);
            }
            return placed;
        }

        // One tree of a canopy species; `s` ≈ cell size × the species' size
        // Trees and other canopy plants are drawn this much taller than their width would make them
        const float WoodyStretch = 1.2f;

        static void AddCanopyPlant(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            int from = b.VertexCount;
            leafTint = plant.Tint;
            SetSpores(plant);                           // its spore sacs' and cones' colour (EarlyTrees.cs)
            hasCrown = TryColor(plant.crown, out crownColor); // all-pink, red or purple crowns (PlantShapes.cs)
            if (!AddSpeciesCanopy(b, rng, root, s, plant)) switch (plant.form) // species with their own builder first (PlantShapesSpecies.cs)
            {
                case "Lycopsid":       AddLepidodendron(b, rng, root, s); break;
                case "Sigillaria":     AddSigillaria(b, rng, root, s); break;
                case "Calamites":      AddCalamites(b, rng, root, s); break;
                case "TreeFern":       AddTreeFern(b, rng, root, s); break;
                case "Cycad":          AddShapedCycad(b, rng, root, s * 1.4f, plant.shape); break; // by shape (PlantShapesSpecies.cs)
                case "Bennettitalean": AddBennettitalean(b, rng, root, s * 1.4f); break;
                case "Araucaria":      AddAraucaria(b, rng, root, s); break;
                case "Ginkgo":         AddGinkgo(b, rng, root, s); break;
                case "Glossopteris":   AddGlossopteris(b, rng, root, s); break;
                case "Cordaites":      AddCordaites(b, rng, root, s); break;
                case "Archaeopteris":  AddArchaeopteris(b, rng, root, s); break;
                case "Wattieza":       AddWattieza(b, rng, root, s); break;
                case "Conifer":        AddShapedConifer(b, rng, root, s, plant.shape); break;
                case "Palm":           AddPalm(b, rng, root, s * 1.15f, plant.id switch
                                       {
                                           "sabal" or "mauritia" or "hyphaene" or "washingtonia" => PalmKind.Fan,
                                           "musa" => PalmKind.Banana,
                                           _ => PalmKind.Feather,
                                       }); break;
                case "Acacia":         AddAcacia(b, rng, root, s); break;
                case "Baobab":         AddBaobab(b, rng, root, s); break;
                case "Mangrove":       AddMangrove(b, rng, root, s, plant.id == "avicennia"); break; // (grey mangrove: breathing roots, not stilts)
                case "Bamboo":         AddBamboo(b, rng, root, s); break;
                default:               AddShapedBroadleaf(b, rng, root, s, plant.shape); break;
            }
            b.StretchUp(from, root, WoodyStretch);      // trees stand taller over the ground plants
            ApplyAccent(b, from, plant);                // the species' own look (PlantLooks.cs)
            PaintCrown(b, from);                        // see PlantShapes.cs
            ApplyShape(b, rng, from, root, plant);
            if (!DrawsOwnSpores(plant)) AddFruitAndBlossom(b, rng, from, s, plant); // (after the shape, so the fruit isn't stretched with it)
            hasCrown = false;
            leafTint = Color.white;
            ClearSpores();
        }

        // One clump of a ground species; `size` is the cell size, `scale` an extra factor
        // Herbs, flowers, succulents and the rest of the ground layer are drawn this much bigger, so
        // they (and their flowers and fruit) read from the map camera
        const float HerbScale = 2f;
        // ...but flowering herbs (form Flower) only this much: at 2 their stems stood as tall as a
        // rabbit and their flower heads were as wide as the smallest animals
        const float FlowerScale = 1f;
        // the most a ground plant's fruit scale may be, in multiples of the plant's height
        const float GroundFruitScale = 2.5f;

        // A species' span (plants.json "size"), applied as a single final resize of its whole built
        // shape, exactly as an animal's own span resizes its model (SpeciesColonies.MemberSpan):
        // never an input into the shape's own proportions, so no form or species keeps its own
        // hidden size multiplier out of step with the rest. The [min,max] itself narrows in the
        // earliest ages, same curve as animals (SpeciesColonies.MinSpanAt/MaxSpanAt): CurrentAge is
        // set once per period's meshes by SetAgeBoost, same as AgeSize/AgeDensity.
        //
        // What a species' span should be, before its shape is even built (for spacing and density:
        // HexScatter needs a number to pack plants by before anything exists to measure). Just the
        // clamped data size - the actual resize (MeasuredSpanScale) corrects for the shape's own
        // build scale separately, once there's something to measure.
        static float TargetSpan(PlantDefinition plant) =>
            Mathf.Clamp(plant.size, SpeciesColonies.MinSpanAt(CurrentAge), SpeciesColonies.MaxSpanAt(CurrentAge));

        // The scale to resize a just-built shape (vertices `from`..VertexCount, around `root`) by, so
        // it actually reaches TargetSpan - measured fresh off this exact instance's own geometry, the
        // same way an animal's model is resized by memberSpan/MeshSpan(the real mesh's own bounds),
        // not read from an offline-measured, species-wide average that can't track the random variety
        // the shape itself introduces (and that a handful of species, like stromatolites/thrombolites,
        // turned out to have measured wrong for to begin with - a one-off editor measurement, PlantSpanCalibration,
        // that this replaces outright).
        // However thin or sparse a shape is (a bare filament, a scatter of tiny points), its silhouette
        // is enlarged until it's at least about this wide, up to SlenderPlantBoost times - the same
        // trade-off animals make for a slender body (SpeciesColonies.VisibleBoost/MinVisibleSpan):
        // a strand drawn at its strictly correct length and thickness can still be too thin to read as
        // anything at all, so it's let to grow a bit past its real size rather than stay invisible.
        const float MinVisiblePlantWidth = 0.06f;
        const float SlenderPlantElongation = 5f; // this many times longer than its middle dimension: a thread, not a frond
        const float MaxSlenderPlantBoost = 5f;

        static float MeasuredSpanScale(Builder b, int from, Vector3 root, PlantDefinition plant)
        {
            float reach = 0f, height = 0f;
            Vector3 farthest = Vector3.zero;
            for (int i = from; i < b.VertexCount; i++)
            {
                var v = b.Vertex(i) - root;
                float r = new Vector2(v.x, v.z).magnitude;
                if (r > reach) { reach = r; farthest = v; }
                height = Mathf.Max(height, v.y);
            }
            // reach is a radius (farthest point from root); a span is diameter-like (SpeciesColonies.MeshSpan),
            // so compare it doubled against height, which is already a full extent from the root up
            float measured = Mathf.Max(Mathf.Max(2f * reach, height), 1e-4f);
            float scale = TargetSpan(plant) / measured;

            // Slender: how far any vertex strays sideways from the line out to the farthest point,
            // rotation-independent (an axis-aligned box misses a thin diagonal thread entirely - it
            // can span just as much of x and z as a wide shape would, even though it's paper-thin
            // across its own length). The same idea as an animal's elongated body
            // (SpeciesColonies.Elongated/VisibleBoost), just measured off these fresh vertices instead
            // of a pre-scanned model.
            if (reach > 1e-5f)
            {
                var axis = farthest / reach;
                float width = 0f;
                for (int i = from; i < b.VertexCount; i++)
                {
                    var v = b.Vertex(i) - root;
                    width = Mathf.Max(width, (v - axis * Vector3.Dot(v, axis)).magnitude);
                }
                float longest = Mathf.Max(2f * reach, height), middle = 2f * width;
                if (middle > 1e-5f && longest / middle >= SlenderPlantElongation)
                {
                    float visible = middle * scale; // how wide its silhouette will actually read once resized
                    if (visible < MinVisiblePlantWidth)
                        scale *= Mathf.Min(MinVisiblePlantWidth / visible, MaxSlenderPlantBoost);
                }
            }
            return scale;
        }

        static void AddGroundPlant(Builder b, System.Random rng, Vector3 root, float size, PlantDefinition plant, float scale)
        {
            float m = scale * AgeSize * (plant.form == "Flower" ? FlowerScale : HerbScale) * (plant.form == "Shrub" ? 2f : 1f) * Range(rng, 0.8f, 1.15f);
            int from = b.VertexCount;
            leafTint = plant.form == "Flower" ? Color.white : plant.Tint; // flowers: the tint is the petal colour
            SetSpores(plant);
            if (!AddGroundSpecies(b, rng, root, size, m, plant)) switch (plant.form) // species with their own shape first (PlantShapesGround.cs)
            {
                case "GroundFern":    AddShapedGroundFern(b, rng, root, size * 0.09f * m, plant.shape); break;
                case "Horsetail":      AddShapedHorsetail(b, rng, root, size * 0.09f * m, plant.shape, L(Horsetail)); break; // by shape (EarlyPlantShapes.cs)
                case "Moss":           AddShapedMoss(b, rng, root, size * 0.04f * m, plant.shape); break;
                case "Cooksonia":      AddShapedCooksonia(b, rng, root, size * 0.06f * m, plant.shape); break;
                case "Clubmoss":       AddShapedClubmoss(b, rng, root, size * 0.07f * m, plant.shape); break;
                case "Grass":          AddShapedGrass(b, rng, root, size * m, plant.shape); break;
                case "Shrub":          AddShapedShrub(b, rng, root, size * 0.045f * m, plant.shape); break;
                case "Flower":         AddHerb(b, rng, root, size * m, plant); break; // by its shape (HerbShapes.cs)
                case "Reed":           AddReeds(b, rng, root, size * m); break;
                case "WaterLily":      AddWaterLilies(b, rng, root, size * m, TryColor(plant.blossom, out var lily) ? lily : Color.white); break; // its flower colour, not the leaf tint (white: white or pink)
                case "FloatingFern":   AddAzolla(b, rng, root, size * m, plant.Tint); break;
                case "Succulent": // desert plants drawn big enough to read from above
                    if (plant.shape == "Pads") AddPricklyPear(b, rng, root, size * 0.3f * m, plant); // (flowers and fruit its own)
                    else AddSucculent(b, rng, root, size * 0.18f * m);
                    break;
                case "Cactus":
                    if (plant.shape == "Barrel") AddBarrelCactus(b, rng, root, size * 0.2f * m);
                    else AddRibbedCactus(b, rng, root, size * 0.42f * m);
                    break;
                case "Cycad":          AddShapedCycad(b, rng, root, size * 0.8f * m, plant.shape); break; // by shape (PlantShapesSpecies.cs)
                case "Bennettitalean": AddBennettitalean(b, rng, root, size * 0.8f * m); break;
                default:               AddTuft(b, rng, root, size * m, L(Grass)); break;
            }
            ApplyAccent(b, from, plant); // the species' own look (PlantLooks.cs)
            ApplyShape(b, rng, from, root, plant);
            if (plant.form != "Flower" && plant.shape is not ("Pads" or "Broom") && !DrawsOwnSpores(plant)) // (herbs, prickly pears and joint pines grow their own flowers and cones)
            {
                // after the shape, so the fruit isn't stretched with it; big enough to see on the low
                // plants, but never out of proportion to a small one
                float top = 0f;
                for (int i = from; i < b.VertexCount; i++) top = Mathf.Max(top, b.Vertex(i).y - root.y);
                AddFruitAndBlossom(b, rng, from, Mathf.Min(size * 0.8f * m, top * GroundFruitScale), plant);
            }
            b.ScaleFrom(from, root, MeasuredSpanScale(b, from, root, plant));
            MakeFlexible(b, from, root, Flexibility(plant.form), size);
            leafTint = Color.white;
            ClearSpores();
        }

        // How much a ground plant's form bends in the wind (0 = stiff)
        static float Flexibility(string form) => form switch
        {
            "Grass" => 1f, "Reed" => 1f, "Cooksonia" => 1f, "Horsetail" => 0.8f, "Flower" => 0.9f,
            "GroundFern" => 0.6f, "Clubmoss" => 0.4f, "Shrub" => 0.25f,
            "Moss" or "Succulent" or "Cactus" or "Cycad" or "Bennettitalean" or "WaterLily" or "FloatingFern" => 0f,
            _ => 1f, // tufts
        };

        // Marks the vertices added since `from` (one plant standing at root) as bending in the wind
        // (MapFeature.shader ApplyWind): nothing at the foot, most at the
        // top; taller plants bend further.
        static void MakeFlexible(Builder b, int from, Vector3 root, float flex, float cellSize)
        {
            if (flex <= 0f || b.VertexCount <= from) return;
            float top = 0f;
            for (int i = from; i < b.VertexCount; i++) top = Mathf.Max(top, b.Vertex(i).y - root.y);
            if (top <= 1e-5f) return;
            float tall = Mathf.Clamp(top / (0.12f * cellSize), 0.35f, 1f);
            for (int i = from; i < b.VertexCount; i++)
            {
                float h = Mathf.Clamp01((b.Vertex(i).y - root.y) / top);
                b.SetFlex(i, flex * tall * h * h);
            }
        }

        static readonly Color BennettitaleanCone = new(0.85f, 0.55f, 0.35f);
        static readonly Color CactusGreen        = new(0.32f, 0.50f, 0.30f);
        static readonly Color SucculentGreen     = new(0.45f, 0.58f, 0.42f);
        static readonly Color BaobabBark         = new(0.55f, 0.48f, 0.42f);
        static readonly Color BambooStem         = new(0.52f, 0.62f, 0.26f);

        // Bennettitalean (Williamsonia, Cycadeoidea): a cycad-like rosette around flower-like cones
        static void AddBennettitalean(Builder b, System.Random rng, Vector3 root, float s)
        {
            AddCycad(b, rng, root, s);
            float h = s * 0.12f;
            for (int i = rng.Next(2, 4); i > 0; i--)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var at  = root + new Vector3(Mathf.Sin(a) * 0.03f * s, h, Mathf.Cos(a) * 0.03f * s);
                AddBlob(b, rng, at, 0.022f * s, 1.2f, 0, Shade(rng, BennettitaleanCone));
            }
        }

        // Clubmoss / spikemoss: upright little stems densely clad in tiny leaves
        // (stems rising from a creeping base, each a bottle brush of tiny leaves, forking once near
        // the top; with spore cones known, a cone on the tips)
        static void AddClubmoss(Builder b, System.Random rng, Vector3 root, float h)
        {
            var leaf = L(LycopsidLeaf);
            for (int i = rng.Next(4, 7); i > 0; i--)
            {
                var foot = root + new Vector3(Range(rng, -0.45f, 0.45f), 0f, Range(rng, -0.45f, 0.45f)) * h;
                var fork = foot + new Vector3(Range(rng, -0.1f, 0.1f) * h, Range(rng, 0.4f, 0.6f) * h, Range(rng, -0.1f, 0.1f) * h);
                var col = Shade(rng, leaf);
                Stick(b, foot - Vector3.up * 0.01f * h, fork, 0.035f * h, col * 0.8f);
                LeafyShoot(b, rng, foot, (fork - foot).normalized, (fork - foot).magnitude, col, 0.9f);
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var side = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                for (int k = -1; k <= 1; k += 2)
                {
                    if (k == 1 && rng.NextDouble() < 0.35) continue; // not every stem forks
                    var d = (Vector3.up + side * k * 0.45f).normalized;
                    float len = Range(rng, 0.3f, 0.45f) * h;
                    LeafyShoot(b, rng, fork, d, len, col * 1.08f, 0.9f);
                    if (showCones) Strobilus(b, rng, fork + d * len * 0.9f, d, 0.22f * h, 0.045f * h, Shade(rng, Sporangium, 0.08f));
                }
            }
        }

        // Herbs in flower: a couple of grass-like tufts and coloured blooms (petal = tint, or random)
        // Flowering herbs: a tuft of leaves with a few flowers on stems standing above it, each an open
        // head of petals round a contrasting heart (dark for yellow and orange heads, like a sunflower;
        // golden for the rest), tipped toward the sky so they read from the map camera
        static void AddFlowers(Builder b, System.Random rng, Vector3 root, float size, Color petal)
        {
            AddTuft(b, rng, root, size * 0.8f, Grass);
            bool random = petal.r > 0.99f && petal.g > 0.99f && petal.b > 0.99f;
            for (int i = rng.Next(1, 4); i > 0; i--)
            {
                var head = root + new Vector3(Range(rng, -0.06f, 0.06f), Range(rng, 0.14f, 0.22f), Range(rng, -0.06f, 0.06f)) * size;
                var c  = Shade(rng, random ? FlowerColors[rng.Next(FlowerColors.Length)] : petal, 0.05f);
                bool warm = c.r > 0.7f && c.g > 0.45f && c.b < 0.45f;
                var heart = warm ? new Color(0.32f, 0.2f, 0.1f) : new Color(0.98f, 0.8f, 0.25f);
                AddLimb(b, root, head, 0.006f * size, 0.004f * size, Shade(rng, Grass, 0.06f));
                var facing = (Vector3.up + new Vector3(Range(rng, -0.35f, 0.35f), 0f, Range(rng, -0.35f, 0.35f))).normalized;
                AddFlowerHead(b, rng, head, Range(rng, 0.0525f, 0.0735f) * size, c, heart, facing); // big enough to read from the map camera
            }
        }

        static void AddFlowerHead(Builder b, System.Random rng, Vector3 centre, float r, Color petal, Color heart, Vector3 facing)
        {
            var u = Vector3.Cross(facing, Vector3.forward).sqrMagnitude > 1e-4f ? Vector3.Cross(facing, Vector3.forward).normalized : Vector3.right;
            var v = Vector3.Cross(facing, u);
            int n = rng.Next(9, 14);
            float turn = Range(rng, 0f, Mathf.PI * 2f), half = Mathf.PI / n * 0.8f;
            var below = centre - facing * r;
            for (int k = 0; k < n; k++)
            {
                float a = turn + k * Mathf.PI * 2f / n;
                Vector3 Dir(float t) => u * Mathf.Cos(t) + v * Mathf.Sin(t);
                var tip   = centre + Dir(a) * r + facing * 0.08f * r;
                var left  = centre + Dir(a - half) * 0.45f * r + facing * 0.04f * r;
                var right = centre + Dir(a + half) * 0.45f * r + facing * 0.04f * r;
                var col = petal * Range(rng, 0.92f, 1.06f);
                b.AddTri(centre, left, tip, col, below);
                b.AddTri(centre, tip, right, col, below);
            }
            AddBlob(b, rng, centre + facing * 0.08f * r, 0.36f * r, 0.45f, 1, heart);
        }

        // Water lily pads: round leaves lying flat on the water, each with its notch, and now and
        // then a flower open among them (PlantFlowers.WaterLilyFlower), white or pink
        static void AddWaterLilies(Builder b, System.Random rng, Vector3 root, float size, Color flower)
        {
            for (int i = rng.Next(3, 5); i > 0; i--)
            {
                var c   = root + new Vector3(Range(rng, -0.05f, 0.05f), 0.004f, Range(rng, -0.05f, 0.05f)) * size;
                float r = Range(rng, 0.022f, 0.032f) * size;
                var pad = Shade(rng, L(LilyPad));
                const int segs = 16;
                float notch = Range(rng, 0f, Mathf.PI * 2f);
                for (int k = 0; k < segs; k++)
                {
                    float a0 = notch + 0.35f + k * (Mathf.PI * 2f - 0.7f) / segs, a1 = notch + 0.35f + (k + 1) * (Mathf.PI * 2f - 0.7f) / segs;
                    var p0 = c + new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0)) * r;
                    var p1 = c + new Vector3(Mathf.Cos(a1), 0f, Mathf.Sin(a1)) * r;
                    var pc = pad * (k % 2 == 0 ? 1f : 0.97f); pc.a = 1f;
                    b.AddTri(c, p0, p1, pc, c - Vector3.up);
                }
            }
            for (int i = rng.NextDouble() < 0.75 ? rng.Next(1, 3) : 0; i > 0; i--)
            {
                var c = root + new Vector3(Range(rng, -0.04f, 0.04f), 0.006f, Range(rng, -0.04f, 0.04f)) * size;
                var petal = flower.r > 0.99f && flower.g > 0.99f && flower.b > 0.99f
                    ? (rng.NextDouble() < 0.6 ? new Color(0.99f, 0.98f, 0.96f) : new Color(0.97f, 0.66f, 0.80f)) : flower;
                WaterLilyFlower(b, rng, c, Range(rng, 0.016f, 0.022f) * size, petal);
            }
        }

        // Rosette of thick, upturned leaves (aloes, Welwitschia, prickly pear pads)
        static void AddSucculent(Builder b, System.Random rng, Vector3 root, float s)
        {
            AddFrondRosette(b, rng, root + Vector3.up * 0.003f, rng.Next(5, 9), s, s * 0.7f, s * 0.15f, s * 0.22f, Shade(rng, L(SucculentGreen)), FrondCut.Entire);
        }

        // Columnar cactus with a couple of upturned arms; `h` is its height
        static void AddCactus(Builder b, System.Random rng, Vector3 root, float h)
        {
            var green = Shade(rng, L(CactusGreen));
            float r = 0.08f * h;
            var top = root + Vector3.up * h;
            AddLimb(b, root - Vector3.up * 0.01f, top, r, r * 0.9f, green);
            AddBlob(b, rng, top, r * 0.95f, 0.8f, 0, green);
            for (int i = rng.Next(0, 3); i > 0; i--)
            {
                float a  = Range(rng, 0f, Mathf.PI * 2f);
                var side = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
                var at   = root + Vector3.up * h * Range(rng, 0.35f, 0.6f);
                var elbow = at + side * h * 0.22f;
                var tip   = elbow + Vector3.up * h * Range(rng, 0.2f, 0.35f);
                AddLimb(b, at, elbow, r * 0.7f, r * 0.65f, green);
                AddLimb(b, elbow, tip, r * 0.65f, r * 0.6f, green);
                AddBlob(b, rng, tip, r * 0.62f, 0.8f, 0, green);
            }
        }

        // Baobab: a huge, swollen trunk under a small, flat crown of stubby branches
        static void AddBaobab(Builder b, System.Random rng, Vector3 root, float s)
        {
            float h  = s * Range(rng, 0.4f, 0.5f);
            var bark = Shade(rng, BaobabBark);
            var top  = root + Vector3.up * h;
            AddLimb(b, root - Vector3.up * 0.01f, root + Vector3.up * h * 0.5f, 0.09f * s, 0.085f * s, bark);
            AddLimb(b, root + Vector3.up * h * 0.5f, top, 0.085f * s, 0.05f * s, bark);
            for (int i = rng.Next(4, 7); i > 0; i--)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var tip = top + new Vector3(Mathf.Sin(a) * 0.12f, Range(rng, 0.03f, 0.08f), Mathf.Cos(a) * 0.12f) * s;
                AddLimb(b, top, tip, 0.018f * s, 0.01f * s, bark);
                AddBlob(b, rng, tip, 0.045f * s, 0.6f, 0, Shade(rng, L(Leaf)));
            }
        }

        // Mangrove roots: pale weathered brown-grey, well lighter than the dark tidal mud, so they
        // read from the map camera
        static readonly Color PropRoot     = new(0.78f, 0.68f, 0.56f);
        static readonly Color MangroveBark = new(0.58f, 0.49f, 0.40f);
        static readonly Color PencilRoot   = new(0.80f, 0.76f, 0.66f);
        static readonly Color PencilTip    = new(0.90f, 0.88f, 0.78f);

        // Mangroves. Red mangrove (Rhizophora): a leafy crown held up off the mud on a tangle of
        // arching prop roots springing from the trunk at several heights, some forking again at the
        // knee, with a few drop roots hanging straight down from low branches. Grey mangrove
        // (Avicennia, `pencils`): a low, spreading tree standing on the mud, ringed by hundreds of
        // pencil-like breathing roots poking up along its buried cable roots.
        static void AddMangrove(Builder b, System.Random rng, Vector3 root, float s, bool pencils)
        {
            if (pencils)
            {
                AddBroadleaf(b, rng, root, s * 0.85f, new Color(0.30f, 0.42f, 0.28f), new Color(0.42f, 0.52f, 0.36f));
                int cables = rng.Next(7, 10);
                float a0 = Range(rng, 0f, Mathf.PI * 2f);
                for (int c = 0; c < cables; c++)
                {
                    float a = a0 + (c + Range(rng, -0.3f, 0.3f)) * Mathf.PI * 2f / cables, reach = Range(rng, 0.22f, 0.32f) * s;
                    for (int i = 0, n = rng.Next(5, 8); i < n; i++)
                    {
                        float t = Mathf.Lerp(0.2f, 1f, (i + Range(rng, 0f, 0.8f)) / n);
                        float wob = a + Range(rng, -0.18f, 0.18f) + 0.25f * t; // the cable roots wander a little
                        var at = root + new Vector3(Mathf.Sin(wob), 0f, Mathf.Cos(wob)) * reach * t;
                        Pencil(b, rng, at, Range(rng, 0.05f, 0.095f) * s * Mathf.Lerp(1.1f, 0.75f, t), Range(rng, 0.006f, 0.0085f) * s);
                    }
                }
                return;
            }

            float lift = Range(rng, 0.15f, 0.19f) * s;
            var hub = root + Vector3.up * lift;
            var bark = Shade(rng, MangroveBark);
            var pale = Shade(rng, PropRoot, 0.06f);
            AddLimb(b, root + Vector3.up * 0.05f * s, hub, 0.02f * s, 0.022f * s, bark); // the trunk's foot, held up in the roots
            int roots = rng.Next(12, 16);
            float turn = Range(rng, 0f, Mathf.PI * 2f);
            var pts = new Vector3[5];
            for (int i = 0; i < roots; i++)
            {
                float a = turn + (i + Range(rng, -0.35f, 0.35f)) * Mathf.PI * 2f / roots;
                var outward = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
                var aside = new Vector3(outward.z, 0f, -outward.x) * Range(rng, -0.25f, 0.25f);
                float from = Range(rng, 0.07f, 0.95f) * lift + 0.04f * s; // the higher they spring, the further they reach
                float reach = Range(rng, 0.13f, 0.19f) * s + from * 0.45f;
                var p0 = root + Vector3.up * from + outward * 0.016f * s;
                var p1 = p0 + outward * 0.06f * s + Vector3.up * 0.03f * s;          // springing out and a little up
                var p2 = root + (outward + aside) * reach * 0.8f + Vector3.up * from * 0.75f; // the knee
                var p3 = root + (outward + aside * 1.5f) * reach - Vector3.up * 0.015f * s;   // into the mud
                for (int k = 0; k < pts.Length; k++) pts[k] = Bezier(p0, p1, p2, p3, k / (pts.Length - 1f));
                var col = pale * Range(rng, 0.92f, 1.06f);
                MangroveRoot(b, pts, 0.0085f * s, 0.006f * s, col);
                if (rng.NextDouble() < 0.45) // forking at the knee into a second arch further out
                {
                    var knee = Bezier(p0, p1, p2, p3, 0.55f);
                    var o2 = (outward + new Vector3(outward.z, 0f, -outward.x) * Range(rng, -0.6f, 0.6f)).normalized;
                    var q3 = root + o2 * reach * Range(rng, 1.25f, 1.45f) - Vector3.up * 0.015f * s;
                    var q1 = knee + o2 * 0.04f * s + Vector3.up * 0.012f * s;
                    var q2 = Vector3.Lerp(knee, q3, 0.7f) + Vector3.up * knee.y * 0.35f;
                    for (int k = 0; k < pts.Length; k++) pts[k] = Bezier(knee, q1, q2, q3, k / (pts.Length - 1f));
                    MangroveRoot(b, pts, 0.006f * s, 0.0045f * s, col * 0.97f);
                }
            }
            // low branches letting down drop roots, straight into the mud
            var drop = new Vector3[3];
            for (int i = rng.Next(2, 4); i > 0; i--)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var outward = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
                var fork = hub + Vector3.up * Range(rng, 0.08f, 0.12f) * s;
                var end = fork + outward * Range(rng, 0.13f, 0.17f) * s + Vector3.up * 0.04f * s;
                AddLimb(b, fork, end, 0.011f * s, 0.007f * s, bark);
                drop[0] = end;
                drop[1] = new Vector3(end.x, root.y + (end.y - root.y) * 0.5f, end.z) + outward * 0.012f * s;
                drop[2] = new Vector3(end.x, root.y - 0.015f * s, end.z) + outward * 0.02f * s;
                MangroveRoot(b, drop, 0.0045f * s, 0.0055f * s, pale * 0.95f);
            }
            AddBroadleaf(b, rng, hub, s * 0.8f, new Color(0.18f, 0.40f, 0.20f), new Color(0.28f, 0.50f, 0.24f));
        }

        static Vector3 Bezier(Vector3 p0, Vector3 p1, Vector3 p2, Vector3 p3, float t)
        {
            float u = 1f - t;
            return p0 * (u * u * u) + p1 * (3f * u * u * t) + p2 * (3f * u * t * t) + p3 * (t * t * t);
        }

        // A smooth five-sided root along `pts`, its corners shared from ring to ring (a fraction of
        // the vertices of a chain of AddLimbs), its radius running from r0 to r1, mottled like bark
        static void MangroveRoot(Builder b, Vector3[] pts, float r0, float r1, Color color)
        {
            const int sides = 5;
            int start = b.VertexCount, n = pts.Length;
            var prevU = Vector3.zero;
            for (int i = 0; i < n; i++)
            {
                var along = (pts[Mathf.Min(i + 1, n - 1)] - pts[Mathf.Max(i - 1, 0)]).normalized;
                var u = i == 0 ? Vector3.Cross(along, Mathf.Abs(along.y) < 0.95f ? Vector3.up : Vector3.right)
                               : prevU - along * Vector3.Dot(prevU, along); // carried along, so the tube doesn't twist
                u.Normalize();
                var v = Vector3.Cross(along, u);
                prevU = u;
                float r = Mathf.Lerp(r0, r1, i / (n - 1f));
                for (int k = 0; k < sides; k++)
                {
                    float a = k * Mathf.PI * 2f / sides;
                    var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                    var c = color * (0.86f + 0.24f * Hash01(pts[i] * 7f + d)) * Mathf.Lerp(0.9f, 1.08f, 0.5f + 0.5f * d.y); // lit on top
                    c.a = 1f;
                    b.AddVertex(pts[i] + d * r, (d + Vector3.up * 0.5f).normalized, c); // (normals tipped skyward: thin roots catch the light)
                }
            }
            for (int i = 0; i < n - 1; i++)
            {
                var inside = (pts[i] + pts[i + 1]) * 0.5f;
                for (int k = 0; k < sides; k++)
                {
                    int a = start + i * sides + k, c = start + i * sides + (k + 1) % sides;
                    b.AddSharedTri(a, c, c + sides, inside);
                    b.AddSharedTri(a, c + sides, a + sides, inside);
                }
            }
        }

        // One of a grey mangrove's breathing roots: a pencil `h` tall poking up out of the mud,
        // darker where the tide wets it and pale toward its tip
        static void Pencil(Builder b, System.Random rng, Vector3 foot, float h, float r)
        {
            float a0 = Range(rng, 0f, Mathf.PI * 0.5f);
            var lean = new Vector3(Range(rng, -0.12f, 0.12f), 0f, Range(rng, -0.12f, 0.12f)) * h;
            int start = b.VertexCount;
            var col = Shade(rng, PencilRoot, 0.06f);
            for (int ring = 0; ring < 2; ring++)
            {
                float y = ring == 0 ? -0.15f * h : 0.7f * h, rr = ring == 0 ? r : r * 0.8f;
                var c = ring == 0 ? col * 0.82f : col;
                c.a = 1f;
                for (int k = 0; k < 4; k++)
                {
                    float a = a0 + k * Mathf.PI * 0.5f;
                    var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    b.AddVertex(foot + Vector3.up * y + lean * (y / h) + d * rr, (d + Vector3.up * 0.6f).normalized, c);
                }
            }
            int apex = b.AddVertex(foot + Vector3.up * h + lean, Vector3.up, PencilTip);
            var inside = foot + Vector3.up * h * 0.4f + lean * 0.4f;
            for (int k = 0; k < 4; k++)
            {
                int a = start + k, c = start + (k + 1) % 4;
                b.AddSharedTri(a, c, c + 4, inside);
                b.AddSharedTri(a, c + 4, a + 4, inside);
                b.AddSharedTri(a + 4, c + 4, apex, inside);
            }
        }

        // Bamboo: a clump of jointed stalks with leafy tops
        static void AddBamboo(Builder b, System.Random rng, Vector3 root, float s)
        {
            for (int i = rng.Next(4, 7); i > 0; i--)
            {
                var foot = root + new Vector3(Range(rng, -0.05f, 0.05f), 0f, Range(rng, -0.05f, 0.05f)) * s;
                float h  = s * Range(rng, 0.5f, 0.75f);
                var lean = new Vector3(Range(rng, -0.08f, 0.08f), 0f, Range(rng, -0.08f, 0.08f)) * h;
                int joints = rng.Next(4, 7);
                var prev = foot - Vector3.up * 0.01f;
                for (int k = 1; k <= joints; k++)
                {
                    float t = k / (float)joints;
                    var p = foot + Vector3.up * h * t + lean * t * t;
                    AddLimb(b, prev, p, 0.009f * s, 0.008f * s, Shade(rng, BambooStem * (k % 2 == 0 ? 1f : 0.9f), 0.04f));
                    prev = p;
                }
                AddLeafSpray(b, rng, prev, 0.08f * s, rng.Next(6, 9), L(Leaf));
            }
        }

        // ---- Plants ----

        // How a land frond (AddFrond) is cut: Plain, the smooth strap the water plants use; Entire, an
        // undivided leaf folded along its midrib (succulents, bird's-nest ferns, monstera); Fan,
        // the same broadening to a rounded end (Psygmophyllum, Hausmannia); Pinnate, leaflets in
        // pairs down a rachis (ferns, cycads, rattan, needle sprays)
        enum FrondCut { Plain, Entire, Fan, Pinnate }

        // Arching leaf from `root` along horizontal `dir`: rises, then droops to a pointed tip.
        // Faces point up (the camera looks down on them).
        static void AddFrond(Builder b, Vector3 root, Vector3 dir, float length, float rise, float droop, float width, Color color,
                             FrondCut cut = FrondCut.Plain, int pinnae = 0)
        {
            if (cut != FrondCut.Plain) { ShapedFrond(b, root, dir, length, rise, droop, width, color, cut, pinnae); return; }
            var side  = Vector3.Cross(Vector3.up, dir).normalized * width;
            var p1    = root + dir * length * 0.35f + Vector3.up * rise;
            var p2    = root + dir * length * 0.7f + Vector3.up * (rise * 0.7f - droop * 0.3f);
            var tip   = root + dir * length + Vector3.up * (rise * 0.2f - droop);
            var below = root + dir * length * 0.5f - Vector3.up * length;
            // a smooth curve through those points, widening and tapering gradually, shaded smooth
            // along its length (each point's normal from the curve's slope), so the blade arches
            // instead of breaking into flat facets; finer still with fineDetail
            int segs = fineDetail ? 10 : 6;
            Vector3 At(float t) => t < 0.5f
                ? Vector3.Lerp(Vector3.Lerp(root, p1, t * 2f), Vector3.Lerp(p1, p2, t * 2f), t * 2f)
                : Vector3.Lerp(Vector3.Lerp(p1, p2, t * 2f - 1f), Vector3.Lerp(p2, tip, t * 2f - 1f), t * 2f - 1f);
            float Width(float t) => t < 0.35f ? Mathf.Lerp(0.3f, 1f, Mathf.Sin(t / 0.35f * Mathf.PI * 0.5f))
                                              : Mathf.Lerp(1f, 0f, Mathf.Pow((t - 0.35f) / 0.65f, 1.6f));
            Vector3 Up(float t)
            {
                var n = Vector3.Cross(At(Mathf.Min(1f, t + 0.05f)) - At(Mathf.Max(0f, t - 0.05f)), side);
                if (n.y < 0f) n = -n;
                return (n.normalized + Vector3.up * 0.35f).normalized; // a little towards the sky: leaves catch the light
            }
            var prevAt = At(0f);
            var prevN  = Up(0f);
            float prevW = Width(0f);
            var prevC = color;
            for (int i = 1; i <= segs; i++)
            {
                float t = i / (float)segs;
                var at = At(t);
                var n  = Up(t);
                float w = Width(t);
                var col = color * Mathf.Lerp(1f, 0.9f, t);
                b.AddSmoothTri(prevAt + side * prevW, at + side * w, at - side * w, prevN, n, n, prevC, col, col, below);
                if (i < segs) b.AddSmoothTri(prevAt + side * prevW, at - side * w, prevAt - side * prevW, prevN, n, prevN, prevC, col, prevC, below);
                else          b.AddSmoothTri(prevAt + side * prevW, at, prevAt - side * prevW, prevN, n, prevN, prevC, col, prevC, below);
                prevAt = at; prevN = n; prevW = w; prevC = col;
            }
        }

        // A land frond with a proper outline (FrondCut): the same arching midrib as AddFrond, but
        // curling a little to one side and twisting toward the tip, by where it grows, so a rosette
        // of them isn't a ring of identical wedges. Entire and Fan leaves are folded up along the
        // midrib (the two halves shaded apart); Pinnate ones are a row of leaflets swept toward the
        // tip, each darker at its foot than at its point, so they read one by one (`pinnae` pairs
        // of them, 7 if 0).
        static void ShapedFrond(Builder b, Vector3 root, Vector3 dir, float length, float rise, float droop, float width, Color color, FrondCut cut,
                                int pinnae = 0)
        {
            float h1 = Hash01(root + dir * 0.41f), h2 = Hash01(root * 1.3f + dir * 2.7f);
            var side0 = Vector3.Cross(Vector3.up, dir);
            side0 = side0.sqrMagnitude < 1e-6f ? Vector3.right : side0.normalized;
            float curl = (h1 - 0.5f) * 0.3f * length, twist = (h2 - 0.5f) * 1.0f;
            var p1    = root + dir * length * 0.35f + Vector3.up * rise;
            var p2    = root + dir * length * 0.7f + Vector3.up * (rise * 0.7f - droop * 0.3f) + side0 * curl * 0.4f;
            var tip   = root + dir * length + Vector3.up * (rise * 0.2f - droop) + side0 * curl;
            var below = root + dir * length * 0.5f - Vector3.up * length;
            Vector3 At(float t) => t < 0.5f
                ? Vector3.Lerp(Vector3.Lerp(root, p1, t * 2f), Vector3.Lerp(p1, p2, t * 2f), t * 2f)
                : Vector3.Lerp(Vector3.Lerp(p1, p2, t * 2f - 1f), Vector3.Lerp(p2, tip, t * 2f - 1f), t * 2f - 1f);
            Vector3 Along(float t)
            {
                var d = At(Mathf.Min(1f, t + 0.05f)) - At(Mathf.Max(0f, t - 0.05f));
                return d.sqrMagnitude < 1e-12f ? dir : d.normalized;
            }
            Vector3 Across(float t)
            {
                var along = Along(t);
                var a = Quaternion.AngleAxis(twist * t * Mathf.Rad2Deg, along) * side0;
                return (a - along * Vector3.Dot(a, along)).normalized;
            }
            Vector3 Up(Vector3 along, Vector3 across)
            {
                var n = Vector3.Cross(along, across);
                if (n.y < 0f) n = -n;
                return (n.normalized + Vector3.up * 0.35f).normalized; // a little towards the sky, as AddFrond
            }

            if (cut == FrondCut.Pinnate)
            {
                // the leaflets: the longest a third of the way up, shortening to a small terminal one
                float Width(float t) => t < 0.35f ? Mathf.Lerp(0.45f, 1f, Mathf.Sin(t / 0.35f * Mathf.PI * 0.5f))
                                                  : Mathf.Lerp(1f, 0.15f, (t - 0.35f) / 0.65f);
                int segs = pinnae > 0 ? pinnae + 1 : fineDetail ? 12 : 8;
                for (int i = 0; i < segs - 1; i++)
                {
                    float t0 = i / (float)segs, t1 = (i + 1) / (float)segs, tm = (t0 + t1) * 0.5f;
                    var b0 = At(t0); var b1 = At(t1);
                    var along = Along(tm); var across = Across(tm);
                    var n0 = Up(Along(t0), Across(t0)); var n1 = Up(Along(t1), Across(t1));
                    var col = color * Mathf.Lerp(1f, 0.9f, tm);
                    for (int k = -1; k <= 1; k += 2)
                    {
                        float w = width * Width(tm) * (0.9f + 0.2f * Hash01(b0 * 3f + across * k));
                        // each leaflet swept toward the tip and drooping a little at its point
                        var point = At(tm) + along * length * 0.7f / segs + across * (w * k) - Vector3.up * w * 0.28f;
                        var np = (Up(along, across) + across * (0.3f * k)).normalized;
                        b.AddSmoothTri(b0, point, b1, n0, np, n1, col * 0.86f, col * 1.08f, col * 0.9f, below);
                    }
                }
                float tl = (segs - 1) / (float)segs;
                var foot = At(tl); var ac = Across(tl);
                float wl = width * Width(tl) * 0.55f;
                var nl = Up(Along(tl), ac); var nt = Up(Along(1f), Across(1f));
                b.AddSmoothTri(foot + ac * wl, At(1f), foot - ac * wl, nl, nt, nl, color * 0.86f, color * 0.98f, color * 0.86f, below); // the end leaflet
                return;
            }

            // undivided: lanceolate (Entire), or broadening to a rounded end (Fan). Shaded as one
            // smooth, gently domed blade (the margins curving down a little, rippling, and darker; a
            // paler midrib down the middle) rather than two flat halves; the corners shared, 3 a
            // station
            float Outline(float t) => cut == FrondCut.Fan
                ? (t < 0.75f ? Mathf.Lerp(0.1f, 1f, Mathf.Pow(t / 0.75f, 1.5f)) : Mathf.Sqrt(Mathf.Max(0f, 1f - Mathf.Pow((t - 0.75f) / 0.25f, 2f))))
                : (t < 0.3f ? Mathf.Lerp(0.3f, 1f, Mathf.Sin(t / 0.3f * Mathf.PI * 0.5f)) : Mathf.Pow(Mathf.Max(0f, 1f - Mathf.Pow((t - 0.3f) / 0.7f, 2f)), 0.7f)); // full-bodied, then a short point
            int n = fineDetail ? 8 : 6;
            float phase = h1 * 6.28f;
            var col0 = color; col0.a = 1f;
            int start = b.VertexCount;
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)n;
                var m = At(t); var along = Along(t); var across = Across(t);
                var up = Up(along, across);
                float w = width * Outline(t);
                var c = col0 * Mathf.Lerp(1f, 0.88f, t);
                c.a = 1f;
                b.AddVertex(m + up * w * 0.08f, up, Color.Lerp(c, Color.white, 0.12f) * 1.04f); // the midrib
                for (int k = -1; k <= 1; k += 2)
                {
                    float ripple = Mathf.Sin(t * 11f + phase + k) * 0.1f;
                    var e = m + across * (w * k) - up * w * (0.12f - ripple);
                    var ce = c * 0.88f; ce.a = 1f;
                    b.AddVertex(e, (up + across * (0.35f * k)).normalized, ce);
                }
            }
            int tipV = b.AddVertex(At(1f), Up(Along(1f), Across(1f)), col0 * 0.85f);
            for (int i = 0; i < n; i++)
            {
                int m0 = start + i * 3, l0 = m0 + 1, r0 = m0 + 2;
                if (i == n - 1)
                {
                    b.AddSharedTri(m0, l0, tipV, below);
                    b.AddSharedTri(m0, tipV, r0, below);
                    break;
                }
                int m1 = m0 + 3, l1 = m1 + 1, r1 = m1 + 2;
                b.AddSharedTri(m0, l0, l1, below); b.AddSharedTri(m0, l1, m1, below);
                b.AddSharedTri(m0, m1, r1, below); b.AddSharedTri(m0, r1, r0, below);
            }
        }

        // Fronds radiating evenly from one point, with random spacing and length.
        static void AddFrondRosette(Builder b, System.Random rng, Vector3 center, int count, float length, float rise, float droop, float width, Color color,
                                    FrondCut cut = FrondCut.Plain)
        {
            float start = Range(rng, 0f, 360f);
            for (int i = 0; i < count; i++)
            {
                float a = (start + i * 360f / count + Range(rng, -12f, 12f)) * Mathf.Deg2Rad;
                float k = Range(rng, 0.8f, 1.1f);
                float w = cut == FrondCut.Plain ? width : width * Range(rng, 0.85f, 1.15f); // (the water plants' draws unchanged)
                AddFrond(b, center, new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)), length * k, rise * k, droop * k, w, color * Range(rng, 0.9f, 1.08f), cut);
            }
        }

        // Thin leaves sprouting in all directions from one point (lycopsid and Cordaites crowns).
        static void AddLeafSpray(Builder b, System.Random rng, Vector3 center, float length, int count, Color color)
        {
            for (int i = 0; i < count; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), e = Range(rng, -0.5f, 1.2f);
                var dir = new Vector3(Mathf.Sin(a) * Mathf.Cos(e), Mathf.Sin(e), Mathf.Cos(a) * Mathf.Cos(e));
                AddLimb(b, center, center + dir * length * Range(rng, 0.7f, 1.1f), 0.08f * length, 0.01f * length, Shade(rng, color));
            }
        }

        // Tree fern (Psaronius, Dicksonia): a fibrous trunk under a crown of long arching fronds.
        static void AddTreeFern(Builder b, System.Random rng, Vector3 root, float s)
        {
            float h   = s * Range(rng, 0.32f, 0.48f);
            var lean  = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)).normalized * 0.08f * h;
            var crown = root + Vector3.up * h + lean;
            var trunk = Shade(rng, FernTrunk);
            AddLimb(b, root - Vector3.up * 0.01f, crown, 0.026f * s, 0.02f * s, trunk);
            AddBlob(b, rng, crown - Vector3.up * 0.015f * s, 0.03f * s, 0.8f, 0, trunk * 1.2f); // old frond bases
            AddFrondRosette(b, rng, crown, rng.Next(9, 13), 0.21f * s, 0.04f * s, 0.08f * s, 0.035f * s, Shade(rng, L(FernGreen)), FrondCut.Pinnate);
            AddFrondRosette(b, rng, crown, rng.Next(2, 4), 0.07f * s, 0.07f * s, 0f, 0.014f * s, L(FernLight)); // unrolling fiddleheads
        }

        // Clump of ferns growing straight from the ground; `s` is the frond length.
        static void AddGroundFern(Builder b, System.Random rng, Vector3 root, float s)
        {
            var color = Color.Lerp(L(FernDark), L(FernGreen), Range(rng, 0.4f, 1f));
            AddFrondRosette(b, rng, root + Vector3.up * 0.003f, rng.Next(6, 10), s, s * Range(rng, 0.35f, 0.55f), s * 0.25f, s * 0.16f, color, FrondCut.Pinnate);
        }

        // Cycad: a stout, scaly trunk with a stiff rosette of fronds and a cone in the middle.
        static void AddCycad(Builder b, System.Random rng, Vector3 root, float s)
        {
            float h = s * Range(rng, 0.06f, 0.16f);
            var top = root + Vector3.up * h;
            AddLimb(b, root - Vector3.up * 0.01f, top, 0.04f * s, 0.034f * s, Shade(rng, CycadTrunk));
            AddFrondRosette(b, rng, top, rng.Next(9, 14), 0.14f * s, 0.07f * s, 0.03f * s, 0.022f * s, Shade(rng, L(CycadLeaf)), FrondCut.Pinnate);
            AddCone(b, rng, top - Vector3.up * 0.005f * s, 0.02f * s, 0.045f * s, Shade(rng, CycadCone));
        }

        // Cordaites: a tall, slender trunk with a few branches ending in clusters of strap-shaped leaves.
        static void AddCordaites(Builder b, System.Random rng, Vector3 root, float s)
        {
            float h  = s * Range(rng, 0.7f, 0.9f);
            var bark = Shade(rng, Bark);
            var top  = root + Vector3.up * h;
            AddLimb(b, root - Vector3.up * 0.01f, top, 0.028f * s, 0.014f * s, bark);
            int branches = rng.Next(3, 6);
            float rot = Range(rng, 0f, Mathf.PI * 2f);
            for (int k = 0; k < branches; k++)
            {
                float a  = rot + k * Mathf.PI * 2f / branches;
                var from = top - Vector3.up * Range(rng, 0f, 0.15f) * h;
                var tip  = from + new Vector3(Mathf.Sin(a) * 0.09f, Range(rng, 0.05f, 0.1f), Mathf.Cos(a) * 0.09f) * s;
                AddLimb(b, from, tip, 0.01f * s, 0.006f * s, bark);
                AddLeafSpray(b, rng, tip, 0.06f * s, rng.Next(6, 9), L(CordaitesLeaf));
            }
        }

        // Glossopteris (Permian Gondwana): a dense, egg-shaped crown of tongue-shaped leaves.
        static void AddGlossopteris(Builder b, System.Random rng, Vector3 root, float s)
        {
            float h = s * Range(rng, 0.5f, 0.62f);
            AddLimb(b, root - Vector3.up * 0.01f, root + Vector3.up * 0.75f * h, 0.03f * s, 0.016f * s, Shade(rng, Bark));
            var leaf = Shade(rng, L(Glossopteris));
            AddBlob(b, rng, root + Vector3.up * 0.6f * h, 0.15f * s, 0.75f, 1, leaf);
            AddBlob(b, rng, root + Vector3.up * 0.85f * h, 0.12f * s, 0.8f, 1, leaf * 1.05f);
            AddBlob(b, rng, root + Vector3.up * 1.05f * h, 0.075f * s, 0.9f, 0, leaf * 1.1f);
        }

        // Ginkgo: an upright trunk with ascending branches and light, fan-leaved clumps.
        static void AddGinkgo(Builder b, System.Random rng, Vector3 root, float s)
        {
            float h  = s * Range(rng, 0.55f, 0.7f);
            var bark = Shade(rng, Bark * 1.1f);
            var top  = root + Vector3.up * h;
            AddLimb(b, root - Vector3.up * 0.01f, top, 0.03f * s, 0.014f * s, bark);
            int branches = rng.Next(3, 5);
            float angle  = Range(rng, 0f, 360f);
            for (int i = 0; i < branches; i++, angle += 360f / branches + Range(rng, -30f, 30f))
            {
                float t  = Mathf.Lerp(0.35f, 0.85f, i / (float)Mathf.Max(1, branches - 1));
                float a  = angle * Mathf.Deg2Rad;
                var fork = root + Vector3.up * t * h;
                var tip  = fork + new Vector3(Mathf.Sin(a), 1f, Mathf.Cos(a)).normalized * 0.12f * s * (1f - 0.4f * t);
                AddLimb(b, fork, tip, 0.012f * s, 0.007f * s, bark);
                AddBlob(b, rng, tip, 0.07f * s, 0.8f, 0, Shade(rng, L(GinkgoLeaf)));
            }
            AddBlob(b, rng, top, 0.07f * s, 0.9f, 0, Shade(rng, L(GinkgoLeaf) * 1.05f));
        }

        // Araucaria (monkey puzzle), the giant Jurassic conifer: a long bare trunk under a domed
        // umbrella of upturned branch whorls.
        static void AddAraucaria(Builder b, System.Random rng, Vector3 root, float s)
        {
            float h  = s * Range(rng, 0.85f, 1.05f);
            var bark = Shade(rng, Bark * 1.1f);
            var top  = root + Vector3.up * h;
            var dark = Shade(rng, L(AraucariaGreen));
            AddLimb(b, root - Vector3.up * 0.01f, top, 0.035f * s, 0.014f * s, bark);
            for (int w = 0; w < 3; w++)
            {
                float t   = w / 2f;
                var at    = root + Vector3.up * Mathf.Lerp(0.68f, 0.95f, t) * h;
                float len = Mathf.Lerp(0.17f, 0.08f, t) * s;
                float rot = Range(rng, 0f, Mathf.PI * 2f);
                for (int k = 0; k < 5; k++)
                {
                    float a = rot + k * Mathf.PI * 2f / 5f;
                    var tip = at + new Vector3(Mathf.Sin(a), 0.3f, Mathf.Cos(a)).normalized * len;
                    AddLimb(b, at, tip, 0.01f * s, 0.006f * s, bark);
                    AddBlob(b, rng, tip + Vector3.up * 0.015f * s, 0.045f * s, 0.45f, 0, dark * Range(rng, 0.9f, 1.1f));
                }
            }
            AddBlob(b, rng, top, 0.06f * s, 0.5f, 0, dark * 1.08f);
        }

        // Rhynia / early horsetails: a clump of upright green stems; `height` is the tallest stem.
        static void AddHorsetails(Builder b, System.Random rng, Vector3 root, float height, Color color)
        {
            for (int i = rng.Next(5, 9); i > 0; i--)
            {
                var foot = root + new Vector3(Range(rng, -0.4f, 0.4f), 0f, Range(rng, -0.4f, 0.4f)) * height;
                var tip  = foot + new Vector3(Range(rng, -0.1f, 0.1f) * height, Range(rng, 0.6f, 1f) * height, Range(rng, -0.1f, 0.1f) * height);
                AddLimb(b, foot - Vector3.up * 0.005f, tip, 0.06f * height, 0.03f * height, Shade(rng, color));
                Strobilus(b, rng, tip, (tip - foot).normalized, 0.11f * height, 0.04f * height, Shade(rng, Sporangium, 0.08f)); // spore cone
            }
        }

        static void AddMossCushion(Builder b, System.Random rng, Vector3 root, float radius) =>
            AddBlob(b, rng, root + Vector3.up * radius * 0.1f, radius, 0.35f, 0, Color.Lerp(L(Moss), L(MossLight), Range(rng, 0f, 1f)));

        // Cooksonia (Silurian), the first vascular plant: tiny forked stems tipped with spore capsules.
        static void AddCooksonia(Builder b, System.Random rng, Vector3 root, float h)
        {
            var green = Shade(rng, L(Rhynia));
            for (int i = rng.Next(3, 6); i > 0; i--)
            {
                var foot = root + new Vector3(Range(rng, -0.4f, 0.4f), 0f, Range(rng, -0.4f, 0.4f)) * h;
                var fork = foot + new Vector3(Range(rng, -0.1f, 0.1f) * h, Range(rng, 0.5f, 0.7f) * h, Range(rng, -0.1f, 0.1f) * h);
                AddLimb(b, foot, fork, 0.08f * h, 0.06f * h, green);
                float a   = Range(rng, 0f, Mathf.PI * 2f);
                var side  = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * 0.25f * h;
                for (int k = -1; k <= 1; k += 2)
                {
                    var tip = fork + side * k + Vector3.up * 0.4f * h;
                    AddLimb(b, fork, tip, 0.06f * h, 0.05f * h, green);
                    SporeBall(b, rng, tip, 0.1f * h, 1f);
                }
            }
        }

        // A few domed stromatolites side by side; `radius` is the largest dome.
        static void AddStromatolites(Builder b, System.Random rng, Vector3 root, float radius, Color? tint = null)
        {
            var stone = tint is Color t ? new Color(Stromatolite.r * t.r, Stromatolite.g * t.g, Stromatolite.b * t.b) : Stromatolite;
            for (int i = rng.Next(2, 5); i > 0; i--)
            {
                var at  = root + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * radius;
                float r = radius * Range(rng, 0.5f, 1f);
                AddBlob(b, rng, at, r, 0.7f, 0, Shade(rng, stone));
            }
        }

        // Flat crust of microbial mat: olive green or purplish brown.
        static void AddMatPatch(Builder b, System.Random rng, Vector3 center, float radius)
        {
            var c   = center + Vector3.up * 0.003f;
            var rim = Ring(rng, c, radius, 7, 0.3f);
            var col = Shade(rng, rng.NextDouble() < 0.5 ? MatOlive : MatPurple);
            for (int i = 0; i < rim.Length; i++) b.AddTri(c, rim[i], rim[(i + 1) % rim.Length], col, c - Vector3.up);
        }

        static void AddPond(Builder b, System.Random rng, Vector3 center, float radius, Color color)
        {
            var rim = Ring(rng, center, radius, 10, 0.2f);
            for (int i = 0; i < rim.Length; i++) b.AddTri(center, rim[i], rim[(i + 1) % rim.Length], color, center - Vector3.up);
        }

        // Cup that widens upward: archaeocyathids, horn corals and vase sponges.
        static void AddCup(Builder b, System.Random rng, Vector3 root, float height, Color color)
        {
            var foot = root + new Vector3(Range(rng, -0.5f, 0.5f), 0f, Range(rng, -0.5f, 0.5f)) * height;
            var rim  = foot + new Vector3(Range(rng, -0.25f, 0.25f) * height, height * Range(rng, 0.7f, 1f), Range(rng, -0.25f, 0.25f) * height);
            AddLimb(b, foot, rim, 0.1f * height, 0.3f * height, color);
        }

        // Crinoid (sea lily): a long stalk topped by a cup and feathery arms.
        static void AddCrinoid(Builder b, System.Random rng, Vector3 root, float height, Color color)
        {
            var top = root + new Vector3(Range(rng, -0.15f, 0.15f) * height, height, Range(rng, -0.15f, 0.15f) * height);
            AddLimb(b, root, top, 0.04f * height, 0.035f * height, color * 0.9f);
            float rot = Range(rng, 0f, Mathf.PI * 2f);
            for (int k = 0; k < 5; k++)
            {
                float a = rot + k * Mathf.PI * 2f / 5f;
                var tip = top + new Vector3(Mathf.Sin(a) * 0.25f, 0.3f, Mathf.Cos(a) * 0.25f) * height;
                AddLimb(b, top, tip, 0.03f * height, 0.01f * height, color);
            }
            AddBlob(b, rng, top, 0.07f * height, 0.8f, 0, color);
        }
    }
}
