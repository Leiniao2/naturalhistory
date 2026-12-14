using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // Under-layer species (plants.json layer "under": seabed, lakebed and cave algae, water plants,
    // microbial builds and fungi) drawn after their own dossiers (tools/dossiers/plants/<id>.md), by
    // plant id, instead of their form's shared shape. AddUnderPlant (UnderMeshes.cs) asks
    // AddUnderSpeciesShape first; an id not listed here falls through to the form's shape, so the
    // other species of the form are unchanged.
    //   `size` is the cell size and `m` AddUnderPlant's per-plant multiplier (plant.size, scale,
    //   UnderPlantScale, the water-bed and age boosts, FungusScale for fungi and the random spread);
    //   `s` = size * 0.05 * m is the shared shapes' "typical clump size" (UnderFlora.cs). As there,
    //   the species' tint is its actual colour.
    public static partial class MapFeatureMeshes
    {
        static bool AddUnderSpeciesShape(Builder b, System.Random rng, Vector3 root, float size, PlantDefinition plant, float m)
        {
            var c = plant.Tint;
            float s = size * 0.05f * m;
            return UnderWaterSpecies(b, rng, root, size, s, plant, c) || UnderFungusSpecies(b, rng, root, size, s, plant, c);
        }

        // ---- Algae, water plants, cyanobacteria and other microbial builds ----
        static bool UnderWaterSpecies(Builder b, System.Random rng, Vector3 root, float size, float s, PlantDefinition plant, Color c)
        {
            switch (plant.id)
            {
                default:
                    return false;
            }
            // return true;
        }

        // ---- Fungi, lichens, slime moulds and nematophytes ----
        static bool UnderFungusSpecies(Builder b, System.Random rng, Vector3 root, float size, float s, PlantDefinition plant, Color c)
        {
            switch (plant.id)
            {
                default:
                    return false;
            }
            // return true;
        }
    }
}
