using System.Collections.Generic;
using NaturalHistory.Data;
using UnityEngine;

namespace NaturalHistory.World
{
    // The optional extras a species model can have next to Models/Species/<Model>.fbx, made by
    // tools/blender/nh_quality.py (--quality):
    //   <Model>_LOD1 / <Model>_LOD2  lighter copies, swapped in as the animal gets small on screen
    //                                (ColonyGroup.Lod)
    //   <Model>_N                    baked normal map (scales, wrinkles, growth lines) for the map
    //                                model's second UV channel (MapFeature shader, _DetailNormal)
    //   <Model>_Hero                 a smoother model for close-ups (UI/SpeciesPortraits)
    // Species without them look and behave as before.
    public static class SpeciesDetail
    {
        public static readonly int DetailNormalId   = Shader.PropertyToID("_DetailNormal");
        public static readonly int DetailStrengthId = Shader.PropertyToID("_DetailStrength");

        private static readonly Dictionary<string, Texture2D> normalMaps = new();
        private static readonly Dictionary<string, Mesh[]> lods = new();

        // Protists and cephalopods get rebuilt meshes (FlagellaMeshes), and fliers swap in a
        // separate flight model with its own UVs: none of them use the extras.
        public static bool Eligible(SpeciesDefinition def) =>
            def != null && !string.IsNullOrEmpty(def.model) && def.kingdom != "Protista" &&
            !SpeciesColonies.IsCephalopod(def) && string.IsNullOrEmpty(def.flightModel);

        // `model`: another model of the species (its femaleModel) instead of its own
        public static Texture2D NormalMap(SpeciesDefinition def, string model = null)
        {
            if (!Eligible(def)) return null;
            model ??= def.model;
            if (!normalMaps.TryGetValue(model, out var map))
                normalMaps[model] = map = ContentPacks.Load<Texture2D>(model + "_N");
            return map;
        }

        // How strongly the baked detail shows: not on feathered birds, whose bake is wrinkled skin
        // (nh_quality "skin"), which on top of the feathers read as stitched seams
        public static float Strength(SpeciesDefinition def) => AnimalFur.Feathered(def) ? 0f : 1f;

        // Sets the detail normal map on a renderer's property block (strength 0 when there is none)
        public static void ApplyNormalMap(MaterialPropertyBlock block, SpeciesDefinition def, float strength = 1f, string model = null)
        {
            var map = NormalMap(def, model);
            if (map != null) block.SetTexture(DetailNormalId, map);
            block.SetFloat(DetailStrengthId, map != null ? strength : 0f);
        }

        // { LOD0, LOD1, LOD2 } (LOD2 may be missing), or null when the species has no LODs
        public static Mesh[] Lods(SpeciesDefinition def, Mesh lod0, string model = null)
        {
            if (!Eligible(def) || lod0 == null) return null;
            model ??= def.model;
            if (!lods.TryGetValue(model, out var set))
            {
                var lod1 = LoadMesh(model + "_LOD1");
                var lod2 = LoadMesh(model + "_LOD2");
                set = lod1 == null ? null : lod2 == null ? new[] { lod0, lod1 } : new[] { lod0, lod1, lod2 };
                lods[model] = set;
            }
            return set;
        }

        // The close-up model, or null to use the map model
        public static GameObject Hero(SpeciesDefinition def) =>
            Eligible(def) ? ContentPacks.Load<GameObject>(def.model + "_Hero") : null;

        private static Mesh LoadMesh(string path)
        {
            var model = ContentPacks.Load<GameObject>(path);
            var filter = model != null ? model.GetComponentInChildren<MeshFilter>() : null;
            return filter != null ? filter.sharedMesh : null;
        }
    }
}
