using System.Collections.Generic;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using UnityEngine;

namespace NaturalHistory.World
{
    // How furry a species' model is drawn (the MapFeature shader's _Fur): fine strands combed down
    // and back, tufted clumps, a soft sheen at the silhouette and light that wraps round the body
    // instead of the smooth plastic shading. Mammals and the hairy cynodonts get it; the naked or
    // armoured mammals (whales, sirenians, elephants, most rhinos, glyptodonts) little or none.
    // Birds get feathers instead (_Fur z, w): rows of overlapping feathers on the plain-coloured
    // ones; the brightly coloured (parrots, kingfishers, hummingbirds, mandarin ducks) are left as
    // they are, their colours being the point.
    public static class AnimalFur
    {
        public static readonly int FurId = Shader.PropertyToID("_Fur");

        // Strands along the body's length; the shader fades them out where they'd be finer than a pixel
        private const float StrandsPerLength = 70f;
        // Rows of feathers along the body's length
        private const float FeatherRowsPerLength = 34f;

        private static readonly HashSet<string> vividGroups  = new() { "Parrot", "Kingfisher", "Hummingbird" };
        private static readonly HashSet<string> vividSpecies = new() { "mandarin_duck" };
        // Birds whose loose feathers lie like hair (moa): drawn with a coat of strands, not feather rows
        private static readonly HashSet<string> hairFeatheredGroups = new() { "Moa" };
        private const float HairFeatherFur = 1.0f;

        // Groups with no or little hair (0 = none)
        private static readonly Dictionary<string, float> groupFur = new()
        {
            { "Archaeocete whale", 0f }, { "Baleen whale", 0f }, { "Toothed whale", 0f }, { "Oceanic dolphin", 0f },
            { "Sirenian", 0f }, { "Glyptodont", 0f }, { "Desmostylian", 0.3f },
            { "Proboscidean", 0.25f }, { "Rhinocerotoid", 0.25f }, { "Embrithopod", 0.2f }, { "Dinocerate", 0.3f },
            { "Brontothere", 0.35f }, { "Notoungulate", 0.4f }, { "Pantodont", 0.4f }, { "Entelodont", 0.6f },
            { "Cynodont therapsid", 0.7f },
        };

        // Species that differ from their group: the Ice Age's woolly giants, the land-walking first whale
        private static readonly Dictionary<string, float> speciesFur = new()
        {
            { "woolly_mammoth", 1.25f }, { "coelodonta_antiquitatis", 1.25f }, { "elasmotherium_sibiricum", 0.9f },
            { "pakicetus_attocki", 0.8f }, { "ambulocetus_natans", 0.4f },
        };

        // (amount 0..1.25, strands per model unit); amount 0 = no fur
        public static Vector4 Of(SpeciesDefinition def, Mesh mesh)
        {
            if (mesh == null) return Vector4.zero;
            float length = Mathf.Max(mesh.bounds.size.x, mesh.bounds.size.y, mesh.bounds.size.z, 1e-4f);
            if (Feathered(def)) return new Vector4(0f, 0f, 1f, FeatherRowsPerLength / length);
            float amount = Amount(def);
            if (amount <= 0f) return Vector4.zero;
            return new Vector4(amount, StrandsPerLength / length, 0f, 0f);
        }

        // Plain-coloured birds: drawn with feathers
        public static bool Feathered(SpeciesDefinition def) =>
            def != null && !vividSpecies.Contains(def.id) && (def.group == null || (!vividGroups.Contains(def.group) && !hairFeatheredGroups.Contains(def.group))) &&
            System.Linq.Enumerable.Contains(EvolutionData.TagsOf(def), "Bird");

        public static float Amount(SpeciesDefinition def)
        {
            if (def == null) return 0f;
            if (speciesFur.TryGetValue(def.id, out float f)) return f;
            if (def.group != null && hairFeatheredGroups.Contains(def.group)) return HairFeatherFur;
            if (def.group != null && groupFur.TryGetValue(def.group, out f)) return f;
            return System.Linq.Enumerable.Contains(EvolutionData.TagsOf(def), "Mammal") ? 1f : 0f;
        }
    }
}
