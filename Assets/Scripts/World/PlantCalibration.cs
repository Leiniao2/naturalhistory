using UnityEngine;
using System.Linq;
using NaturalHistory.Core;

namespace NaturalHistory.World
{
    // Editor-only debugging aid for the plant size rescale (PlantCalibOnRequest.cs): measures a
    // species' CANONICAL shape (its size forced to 1, no era zoom, a fixed seed) so each form's base
    // constants can be checked against a shared reference, the way every animal model already shares
    // one (SpeciesColonies.MemberSpan). Doesn't touch plants.json; the species' size is restored.
    public static partial class MapFeatureMeshes
    {
        public static (float reach, float height) MeasureCanonicalSpan(PlantDefinition plant, int seed)
        {
            // stromatolites mostly leave themselves out at random (painted on the floor instead,
            // UnderMeshes.AddUnderPlant): try a few seeds, as PlantSpecimens.cs does
            for (int tries = 0; tries < 12; tries++)
            {
                var (reach, height) = MeasureCanonicalSpanOnce(plant, seed + tries * 97);
                if (reach > 0f) return (reach, height);
            }
            return (0f, 0f);
        }

        private static (float reach, float height) MeasureCanonicalSpanOnce(PlantDefinition plant, int seed)
        {
            float oldSize = plant.size;
            plant.size = 1f;
            try
            {
                SetAgeBoost(GeologicalAge.Quaternary); // AgeZoom = 1 there: measure the bare shape
                var b = new Builder { Foliage = true };
                var rng = new System.Random(seed);
                int from = b.VertexCount;
                switch (plant.layer)
                {
                    case "canopy":
                        AddCanopyPlant(b, rng, Vector3.zero, 1f, plant);
                        break;
                    case "ground":
                        AddGroundPlant(b, rng, Vector3.zero, 1f, plant, 1f);
                        break;
                    case "under":
                        AddUnderPlant(b, rng, Vector3.zero, 1f, plant, 1f);
                        break;
                    case "climber":
                    {
                        var host = PlantCatalog.All.FirstOrDefault(p => p.layer == "canopy" && p.form == "Broadleaf");
                        if (host == null) return (-1f, -1f);
                        float hostOldSize = host.size;
                        host.size = 1f;
                        AddCanopyPlant(b, rng, Vector3.zero, 1f, host);
                        host.size = hostOldSize;
                        from = b.VertexCount;
                        AddClimber(b, rng, Vector3.zero, 0, 1f, plant);
                        break;
                    }
                    default: return (-1f, -1f);
                }
                float reach = 0f, height = 0f;
                for (int i = from; i < b.VertexCount; i++)
                {
                    var v = b.Vertex(i);
                    reach = Mathf.Max(reach, new Vector2(v.x, v.z).magnitude);
                    height = Mathf.Max(height, v.y);
                }
                return (reach, height);
            }
            finally { plant.size = oldSize; }
        }
    }
}
