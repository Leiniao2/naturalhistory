using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // Ground-layer species drawn after their own dossiers (tools/dossiers/plants/<id>.md), by
    // plant id, instead of their form's generic shape. AddGroundPlant (EraFloraMeshes.cs) asks
    // AddGroundSpecies first; an id not listed here falls through to the form's shape, so the
    // other species of the form are unchanged.
    //   `size` is AddGroundPlant's cell size and `m` its per-plant multiplier (plant.size, scale,
    //   age, HerbScale and the random spread): the form defaults draw at size * m * a per-form
    //   factor (GroundFern 0.09, Moss 0.04, Shrub 0.045, Grass 1, Flower 1, …).
    // Species whose shape draws its own spores, cones, flowers or fruit are listed in
    // GroundDrawsOwn, so AddGroundPlant doesn't add the generic ones on top (EarlyTrees.cs
    // DrawsOwnSpores).
    public static partial class MapFeatureMeshes
    {
        static readonly HashSet<string> GroundDrawsOwn = new()
        {
        };

        static bool AddGroundSpecies(Builder b, System.Random rng, Vector3 root, float size, float m, PlantDefinition plant)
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
