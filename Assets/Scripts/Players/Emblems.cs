using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.Players
{
    // Faction emblems (族徽): the picture of each faction, Resources/Emblems/<factions.json id>.png
    // (see the README there). A faction without one gets a badge drawn in the player's two colours,
    // its pattern picked from the faction id so factions without pictures still look different.
    public static class Emblems
    {
        private static readonly Dictionary<string, Texture2D> loaded = new();  // null: no picture
        private static readonly Dictionary<string, Texture2D> badges = new();

        // The faction's picture, or null if there is none
        public static Texture2D Load(string factionId)
        {
            if (string.IsNullOrEmpty(factionId)) return null;
            if (!loaded.TryGetValue(factionId, out var tex))
                loaded[factionId] = tex = Resources.Load<Texture2D>("Emblems/" + factionId);
            return tex;
        }

        // The picture, else the drawn badge
        public static Texture2D For(string factionId, Color primary, Color secondary)
        {
            var tex = Load(factionId);
            if (tex != null) return tex;
            string key = $"{factionId}|{ColorUtility.ToHtmlStringRGB(primary)}|{ColorUtility.ToHtmlStringRGB(secondary)}";
            if (!badges.TryGetValue(key, out tex) || tex == null) badges[key] = tex = Badge(factionId, primary, secondary);
            return tex;
        }

        // A round heraldic badge: the field split in the two colours (halves, quarters, a bend, a
        // chevron or a roundel) with a boss in the middle. The emblem shader cuts it round.
        private const int BadgeSize = 128;

        private static Texture2D Badge(string factionId, Color primary, Color secondary)
        {
            int pattern = (int)((uint)StableHash(factionId ?? "") % 6);
            var pixels = new Color32[BadgeSize * BadgeSize];
            Color dark = Color.Lerp(primary, Color.black, 0.45f);
            for (int y = 0; y < BadgeSize; y++)
            for (int x = 0; x < BadgeSize; x++)
            {
                float u = (x + 0.5f) / BadgeSize * 2f - 1f, v = (y + 0.5f) / BadgeSize * 2f - 1f; // -1..1, y up
                float d = Mathf.Sqrt(u * u + v * v);
                bool second = pattern switch
                {
                    0 => u > 0f,                                // per pale
                    1 => v < 0f,                                // per fess
                    2 => u + v > 0f,                            // per bend
                    3 => (u > 0f) != (v > 0f),                  // quarterly
                    4 => d < 0.62f,                             // a roundel
                    _ => v < 0.35f - Mathf.Abs(u) * 0.9f && v > -0.25f - Mathf.Abs(u) * 0.9f, // a chevron
                };
                var c = second ? secondary : primary;
                if (pattern != 4 && d < 0.26f) c = second ? primary : secondary; // the boss, counterchanged
                if (Mathf.Abs(d - (pattern == 4 ? 0.62f : 0.26f)) < 0.025f || Mathf.Abs(d - 0.93f) < 0.025f) c = dark; // fine lines
                c.a = 1f;
                pixels[y * BadgeSize + x] = c;
            }
            var tex = new Texture2D(BadgeSize, BadgeSize, TextureFormat.RGBA32, false)
            {
                name = "Badge " + factionId, wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear, hideFlags = HideFlags.DontSave,
            };
            tex.SetPixels32(pixels);
            tex.Apply(false, true);
            return tex;
        }

        // FNV-1a: the same in every run, so a faction always gets the same badge
        private static int StableHash(string s)
        {
            unchecked
            {
                uint h = 2166136261;
                foreach (char c in s) h = (h ^ c) * 16777619;
                return (int)h;
            }
        }
    }
}
