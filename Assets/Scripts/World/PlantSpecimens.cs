using UnityEngine;

namespace NaturalHistory.World
{
    // One plant of a species alone on a patch of its ground, for the encyclopedia's pictures
    // (UI/EncyclopediaPictures), drawn by the same code as on the map: trees and ground plants by
    // their form, a climber over a boulder or up a dead tree, water plants on a patch of sea or lake bed, fungi and
    // lichens on soil (or cave floor). Built at cell size 1; the picture is framed to its bounds,
    // so a moss and a redwood both fill it.
    public static partial class MapFeatureMeshes
    {
        static readonly Color SpecimenEarth = new(0.42f, 0.35f, 0.24f);
        static readonly Color SpecimenBed   = new(0.44f, 0.47f, 0.44f);
        static readonly Color SpecimenDeep  = new(0.26f, 0.27f, 0.30f);

        public static Mesh CreateSpecimen(PlantDefinition p, System.Random rng)
        {
            if (p == null) return null;
            // AgeSize/AgeWaterSize and the rest (SetAgeBoost) are plain static fields, left at
            // whatever era the map last built tiles for - not reset for a specimen picture. Pin them
            // to the species' own first age for a deterministic picture (the same every time,
            // whatever era the player happens to be looking at the map in right now), then restore
            // the map's own era so its own tiles keep building at the right size after this.
            var savedAge = CurrentAge;
            SetAgeBoost(p.First);
            var b = new Builder { Foliage = p.layer != "under" }; // (the under layer's plants are smooth, as in CreateUnderDetail)
            var root = Vector3.zero;
            var ground = SpecimenEarth;
            switch (p.layer)
            {
                case "canopy":
                    AddCanopyPlant(b, rng, root, p.Span, p);
                    break;
                case "climber":
                    // as it grows in the wild: blanketing a boulder, or up a dead tree
                    if (p.shape is "Curtain" or "Scrambling") AddBoulder(b, rng, root, 0.16f);
                    else AddDeadSnag(b, root, 0.5f);
                    AddClimber(b, rng, root, 0, 1f, p);
                    break;
                case "under":
                {
                    bool water = p.terrains.Exists(t => t is "Seabed" or "Lakebed" or "DeepSeabed");
                    ground = !water ? (p.terrains.Contains("Rock") ? Soil : Color.Lerp(Dripstone, CaveRock, 0.6f))
                           : p.terrains.TrueForAll(t => t == "DeepSeabed") ? SpecimenDeep : SpecimenBed;
                    fineDetail = true;
                    fineBlobRadius = 0.012f;
                    // (stromatolites mostly leave themselves out, being painted on the floor: try again)
                    for (int i = 0; i < 12 && b.VertexCount == 0; i++) AddUnderPlant(b, rng, root, 1f, p, 1f);
                    fineDetail = false;
                    break;
                }
                default:
                    AddGroundPlant(b, rng, root, 1f, p, 1f);
                    ground = p.form switch { "WaterLily" or "FloatingFern" => PondWater, "Cactus" or "Succulent" => Sand, _ => SpecimenEarth };
                    break;
            }
            SetAgeBoost(savedAge); // the map's own era, for whatever it builds next
            if (b.VertexCount == 0) return null;
            float reach = 0f, top = 0f;
            for (int i = 0; i < b.VertexCount; i++)
            {
                var v = b.Vertex(i);
                reach = Mathf.Max(reach, new Vector2(v.x, v.z).magnitude);
                top = Mathf.Max(top, v.y);
            }
            float r = Mathf.Max(reach * 1.25f, top * 0.35f, 0.01f);
            AddGroundPatch(b, rng, Vector3.down * 0.01f * r, r, ground, 18, 0.12f);
            return b.ToMesh($"Specimen_{p.id}");
        }

    }
}
