using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // The characters written on the map's tiles by the Center filter (MapLens.Labels): "+10" and a DNA
    // helix for the EP a habitat center would earn there, "+5%" and a heart for the HP its resting animals
    // would heal. One atlas, Resources/UI/Icons/glyph_atlas.png (tools/ui/status_icons.swift draws it),
    // 4 columns × 5 rows of cells, from the top left: 0–9, +, %, the DNA helix, the heart, E, P, H.
    public static class MapGlyphs
    {
        public const int Plus = 10, Percent = 11, Dna = 12, Heart = 13, E = 14, P = 15, H = 16;
        private const int Columns = 4, Rows = 5;
        private static Texture2D atlas;
        private static Material onGround;

        public static Texture2D Atlas => atlas != null ? atlas : atlas = Resources.Load<Texture2D>("UI/Icons/glyph_atlas");

        // Drawn on the tiles, behind what stands on them, like the status icons
        public static Material OnGround
        {
            get
            {
                if (onGround != null) return onGround;
                var shader = Resources.Load<Shader>("Shaders/StatusIcon");
                onGround = new Material(shader != null ? shader : Shader.Find("Sprites/Default")) { name = "MapGlyphs", renderQueue = 3001, mainTexture = Atlas };
                onGround.SetFloat("_ZTest", (float)UnityEngine.Rendering.CompareFunction.LessEqual);
                return onGround;
            }
        }

        // The glyphs of one line: "+" and the digits, then the unit (Percent), the letters ("EP", "HP") and the icon
        public static List<int> Line(int amount, bool percent, int[] letters, int icon)
        {
            var line = new List<int> { Plus };
            foreach (char d in amount.ToString()) line.Add(d - '0');
            if (percent) line.Add(Percent);
            line.AddRange(letters);
            line.Add(icon);
            return line;
        }

        // Width of a glyph, of the line's height (and of the cell's width it is drawn in): the icons are square, the characters narrower
        public static float WidthOf(int glyph) => glyph == Dna || glyph == Heart ? 1f : glyph >= E ? 0.6f : glyph == Percent ? 0.8f : glyph == Plus ? 0.6f : 0.55f;

        // One line of glyphs, centred on `at`, left to right along `right`; `right` and `up` are one line height long
        public static void AddLine(List<Vector3> v, List<Vector2> uv, List<Color> c, List<int> t,
                                   Vector3 at, Vector3 right, Vector3 up, List<int> glyphs)
        {
            float total = 0f;
            foreach (int g in glyphs) total += WidthOf(g);
            float x = -total * 0.5f;
            foreach (int g in glyphs)
            {
                float w = WidthOf(g);
                AddQuad(v, uv, c, t, at + right * (x + w * 0.5f), right * (w * 0.5f), up * 0.5f, g);
                x += w;
            }
        }

        private static void AddQuad(List<Vector3> v, List<Vector2> uv, List<Color> c, List<int> t,
                                    Vector3 at, Vector3 right, Vector3 up, int glyph)
        {
            float cw = 1f / Columns, ch = 1f / Rows;
            float u0 = (glyph % Columns) * cw, v0 = 1f - (glyph / Columns + 1) * ch;
            // a character fills the middle of its cell (WidthOf of its width), so the quad is narrower than the cell
            float inset = cw * 0.5f * (1f - WidthOf(glyph));
            int s = v.Count;
            v.Add(at - right - up); uv.Add(new Vector2(u0 + inset, v0));
            v.Add(at + right - up); uv.Add(new Vector2(u0 + cw - inset, v0));
            v.Add(at + right + up); uv.Add(new Vector2(u0 + cw - inset, v0 + ch));
            v.Add(at - right + up); uv.Add(new Vector2(u0 + inset, v0 + ch));
            for (int k = 0; k < 4; k++) c.Add(Color.white);
            t.Add(s); t.Add(s + 2); t.Add(s + 1);
            t.Add(s); t.Add(s + 3); t.Add(s + 2);
        }
    }
}
