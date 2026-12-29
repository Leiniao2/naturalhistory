using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // The map's status icons (tools/ui/status_icons.swift draws them): whether a tile has food for an
    // animal (a green leaf, or a grey one crossed out) and the EP upkeep it would cost there
    // (Progression.Upkeep): a yellow smiling face for none, an orange frowning one for half, a black
    // angry one for the full upkeep. The move badge shows them for the tile pointed at (MovePathView),
    // the Food and Upkeep filters for every tile (MapLens), and the filters' legends as pictures.
    // They come from one atlas, Resources/UI/Icons/status_atlas.png: the leaves on top, the faces below.
    // Dna and Heart (EP, HP) are only in the filters' legends and on the Center filter's tiles (MapGlyphs): they are
    // not in the status atlas
    public enum StatusIcon { FoodYes, FoodNo, UpkeepFree, UpkeepHalf, UpkeepFull, Dna, Heart }

    public static class StatusIcons
    {
        private static Texture2D atlas;
        private static readonly Dictionary<StatusIcon, Texture2D> single = new();
        private static Material over, onGround;

        // The atlas, and each icon on its own (for the UI)
        public static Texture2D Atlas => atlas != null ? atlas : atlas = Resources.Load<Texture2D>("UI/Icons/status_atlas");
        public static Texture2D Of(StatusIcon icon)
        {
            if (single.TryGetValue(icon, out var t) && t != null) return t;
            return single[icon] = Resources.Load<Texture2D>("UI/Icons/" + icon switch
            {
                StatusIcon.FoodYes    => "food_yes",
                StatusIcon.FoodNo     => "food_no",
                StatusIcon.UpkeepFree => "upkeep_free",
                StatusIcon.UpkeepHalf => "upkeep_half",
                StatusIcon.Dna        => "dna",
                StatusIcon.Heart      => "hp",
                _                     => "upkeep_full",
            });
        }

        public static StatusIcon Food(bool fed) => fed ? StatusIcon.FoodYes : StatusIcon.FoodNo;
        // The face for what `g` would cost a turn on `cell`: none, less than its full upkeep (halved
        // there), or all of it
        public static StatusIcon Upkeep(ColonyGroup g, HexCell cell)
        {
            float ep = Progression.Upkeep.ExactAt(g, cell);
            if (ep <= 0f) return StatusIcon.UpkeepFree;
            return ep < Progression.Upkeep.Exact(g.Definition, g.Owner) - 0.001f ? StatusIcon.UpkeepHalf : StatusIcon.UpkeepFull;
        }

        // Drawn over everything (the move badge), or on the tiles, behind what stands on them (a filter)
        public static Material Overlay => over != null ? over : over = Make(UnityEngine.Rendering.CompareFunction.Always, 4002);
        public static Material OnGround => onGround != null ? onGround : onGround = Make(UnityEngine.Rendering.CompareFunction.LessEqual, 3001);

        private static Material Make(UnityEngine.Rendering.CompareFunction zTest, int queue)
        {
            var shader = Resources.Load<Shader>("Shaders/StatusIcon");
            var m = new Material(shader != null ? shader : Shader.Find("Sprites/Default")) { name = "StatusIcon", renderQueue = queue, mainTexture = Atlas };
            m.SetFloat("_ZTest", (float)zTest);
            return m;
        }

        // A square icon centred on `at`, spanning `right` and `up` (half-size vectors)
        public static void AddQuad(List<Vector3> v, List<Vector2> uv, List<Color> c, List<int> t,
                                   Vector3 at, Vector3 right, Vector3 up, StatusIcon icon)
        {
            int i = (int)icon;
            const float w = 1f / 3f; // three columns, two rows: the leaves on top, the faces below
            float u0 = (i < 2 ? i : i - 2) * w, v0 = i < 2 ? 0.5f : 0f;
            int s = v.Count;
            v.Add(at - right - up); uv.Add(new Vector2(u0, v0));
            v.Add(at + right - up); uv.Add(new Vector2(u0 + w, v0));
            v.Add(at + right + up); uv.Add(new Vector2(u0 + w, v0 + 0.5f));
            v.Add(at - right + up); uv.Add(new Vector2(u0, v0 + 0.5f));
            for (int k = 0; k < 4; k++) c.Add(Color.white);
            t.Add(s); t.Add(s + 2); t.Add(s + 1);
            t.Add(s); t.Add(s + 3); t.Add(s + 2);
        }
    }
}
