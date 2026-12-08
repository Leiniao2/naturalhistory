using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Data;
using UnityEngine;

namespace NaturalHistory.World
{
    // Who built a work, for its model (MapFeatureMeshes.CreateBiowork): each builder's work looks its
    // own (a Cloudina reef of stacked funnels, a Namacalathus one of goblets; a honey bee's comb in a
    // hollow tree, a stingless bee's resin spout). The model makers choose their forms from the
    // builder (Is, its id, group or size); Scale makes a big builder's work bigger and a small one's
    // smaller, against the typical builder of that work. No builder (older saves): the work's
    // generic look.
    public sealed class BioworkLook
    {
        public static readonly BioworkLook None = new(null, 1f);

        public SpeciesDefinition Builder { get; }
        public float Scale { get; } // 0.85..1.2: the builder's size against the work's typical builder

        public string Id => Builder?.id ?? "";
        public string Group => Builder?.group ?? "";
        public float SizeCm => Builder?.sizeCm ?? 0f;
        // A number of its own for the builder, for choosing among forms and colours
        public int Hash => Builder == null ? 0 : Stable(Builder.id);

        private BioworkLook(SpeciesDefinition builder, float scale) { Builder = builder; Scale = scale; }

        // Whether the builder is one of these (species ids or species.json groups)
        public bool Is(params string[] idsOrGroups) =>
            Builder != null && idsOrGroups.Any(x => x == Builder.id || string.Equals(x, Builder.group, System.StringComparison.OrdinalIgnoreCase));

        // A colour of the builder's own: `c` shifted in hue, saturation and value by up to `amount`
        public Color Tint(Color c, float amount = 0.08f)
        {
            if (Builder == null) return c;
            Color.RGBToHSV(c, out float h, out float s, out float v);
            int k = Hash;
            float U(int shift) => ((k >> shift) & 0xff) / 255f * 2f - 1f;
            h = Mathf.Repeat(h + U(0) * amount * 0.5f, 1f);
            s = Mathf.Clamp01(s * (1f + U(8) * amount * 2f));
            v = v * (1f + U(16) * amount);
            var o = Color.HSVToRGB(h, s, Mathf.Max(0f, v), true);
            o.a = c.a;
            return o;
        }

        private static readonly Dictionary<(string work, string builder), BioworkLook> cache = new();

        public static BioworkLook For(BioworkDefinition work, SpeciesDefinition builder)
        {
            if (work == null || builder == null) return None;
            if (cache.TryGetValue((work.id, builder.id), out var look)) return look;
            // the builder's size against the middle of the work's builders, gently (a log scale)
            var sizes = (GameDataLoader.Species ?? new List<SpeciesDefinition>()).Where(d => d != null && d.sizeCm > 0f && Bioworks.Builds(work, d)).Select(d => d.sizeCm).OrderBy(s => s).ToList();
            float scale = 1f;
            if (sizes.Count > 1 && builder.sizeCm > 0f)
                scale = Mathf.Clamp(1f + 0.12f * Mathf.Log(builder.sizeCm / sizes[sizes.Count / 2], 2f), 0.85f, 1.2f);
            look = new BioworkLook(builder, scale);
            cache[(work.id, builder.id)] = look;
            return look;
        }

        private static int Stable(string s)
        {
            unchecked
            {
                int h = (int)2166136261;
                foreach (char ch in s) h = (h ^ ch) * 16777619;
                return h & 0x7fffffff;
            }
        }
    }
}
