using System.Linq;
using NaturalHistory.World;
using UnityEngine;

namespace NaturalHistory.Players
{
    // A player's habitat center on their start hex, the same for you and the AI players: a lush grove
    // of the period's plants (HabitatGrove) and, on a standard behind it, the faction's emblem (族徽,
    // see Emblems) in a ring of the player's colour with their name above it. The emblem turns to the
    // camera and grows as it zooms out, so it stays readable over the map. It is a child of the cell,
    // so it follows the east–west wrap and goes away when the map regenerates.
    public class PlayerMarker : MonoBehaviour
    {
        private const float PoleHeight = 1.05f;
        private static readonly Vector3 Stand = new(0.08f, 0f, 0.3f); // a little behind the middle, so the grove is in front of it
        private static readonly Color Wood = new(0.25f, 0.2f, 0.15f);
        private static readonly Color Parchment = new(0.95f, 0.92f, 0.84f);

        private HexCell cell;
        private HexGrid grid;
        private Transform pole, badge;
        private TextMesh nameLabel;
        private string playerName;

        private static Mesh quad, ring;
        private static Material backMaterial, faceMaterial, ringMaterial;

        public static PlayerMarker Create(Player player, HexCell cell) =>
            Create(cell, Core.Loc.T(player.Name), player.Faction?.id, player.Primary, player.Secondary, BuilderOf(player, cell));

        // The animal the camp is made by: the species that founded the center (the first starter for the start center)
        private static Data.SpeciesDefinition BuilderOf(Player player, HexCell cell)
        {
            var site = player.Centers.FirstOrDefault(c => c.Cell == cell && c.Layer == Player.StartLayer);
            return site.Cell != null ? player.BuilderOf(site) : player.BuilderOf(player.StartSite);
        }

        // (the older form, with the cell's transform; the standard now finds the floor itself)
        public static PlayerMarker Create(Player player, Transform cell, Vector3 localSurface) =>
            Create(player, cell != null ? cell.GetComponent<HexCell>() : null);

        public static PlayerMarker Create(HexCell cell, string name, string factionId, Color primary, Color secondary, Data.SpeciesDefinition builder = null)
        {
            if (cell == null) return null;
            var go = new GameObject($"Center {name}");
            go.transform.SetParent(cell.transform, false);
            var marker = go.AddComponent<PlayerMarker>();
            marker.cell = cell;
            marker.grid = HexGrid.Instance;
            HabitatGrove.Create(cell, go.transform, builder);
            marker.Build(name, factionId, primary, secondary);
            return marker;
        }

        private void OnDestroy() => Core.Loc.Changed -= Relabel;

        private void Build(string name, string factionId, Color primaryColor, Color secondary)
        {
            playerName = name;
            var part = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            part.name = "Pole";
            Destroy(part.GetComponent<Collider>()); // clicks go through to the hex
            part.transform.SetParent(transform, false);
            part.transform.localScale = new Vector3(0.03f, PoleHeight * 0.5f, 0.03f);
            part.GetComponent<MeshRenderer>().material.color = Wood;
            pole = part.transform;

            // The emblem: a pale disc behind the picture (it may be transparent), the picture cut
            // round, and a ring in the player's colour over its edge; drawn in that order
            badge = new GameObject("Emblem").transform;
            badge.SetParent(transform, false);
            EnsureShared();
            AddBadgePart("Back", quad, backMaterial, Color.Lerp(Parchment, secondary, 0.25f), null, 0.92f);
            AddBadgePart("Face", quad, faceMaterial, Color.white, Emblems.For(factionId, primaryColor, secondary), 0.88f);
            AddBadgePart("Ring", ring, ringMaterial, primaryColor, null, 1f);

            nameLabel = CreateLabel(badge, Core.Loc.T(name), primaryColor, 0.56f);
            nameLabel.characterSize = 0.05f; // the badge is scaled to the view (about 0.6 at the usual height)
            Core.Loc.Changed += Relabel;
            LateUpdate();
        }

        private void AddBadgePart(string name, Mesh mesh, Material material, Color color, Texture texture, float size)
        {
            var go = new GameObject(name);
            go.transform.SetParent(badge, false);
            go.transform.localScale = Vector3.one * size;
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = material;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
            var block = new MaterialPropertyBlock();
            block.SetColor("_Color", color);
            if (texture != null) block.SetTexture("_MainTex", texture);
            r.SetPropertyBlock(block);
        }

        // a faction's default name is translated; a typed one stays
        private void Relabel()
        {
            if (nameLabel != null) nameLabel.text = Core.Loc.T(playerName);
        }

        // The standard stands on the floor of the layer on view (the seabed in the under view);
        // the emblem on top of it faces the camera at a size that keeps it readable
        private void LateUpdate()
        {
            if (cell == null || badge == null) return;
            float floor = UnderView.On && grid != null ? grid.UnderSurface(cell) : cell.SurfaceHeight;
            pole.localPosition = Stand + Vector3.up * (floor + PoleHeight * 0.5f);
            var top = transform.TransformPoint(Stand + Vector3.up * (floor + PoleHeight));
            var cam = Camera.main;
            float size = cam != null ? Mathf.Clamp(Vector3.Distance(cam.transform.position, top) * 0.03f, 0.45f, 1.6f) : 0.6f;
            badge.localScale = Vector3.one * size;
            badge.position = top + Vector3.up * size * 0.5f;
            if (cam != null) badge.rotation = cam.transform.rotation;
        }

        // Shared meshes and materials of every emblem: a unit quad and a ring (light inside, a darker
        // outline outside, both times the player's colour)
        private static void EnsureShared()
        {
            if (quad == null)
            {
                quad = new Mesh { name = "EmblemQuad", hideFlags = HideFlags.DontSave };
                quad.vertices  = new[] { new Vector3(-0.5f, -0.5f), new Vector3(0.5f, -0.5f), new Vector3(0.5f, 0.5f), new Vector3(-0.5f, 0.5f) };
                quad.uv        = new[] { new Vector2(0f, 0f), new Vector2(1f, 0f), new Vector2(1f, 1f), new Vector2(0f, 1f) };
                quad.colors    = new[] { Color.white, Color.white, Color.white, Color.white };
                quad.triangles = new[] { 0, 2, 1, 0, 3, 2 };
                quad.RecalculateBounds();
            }
            if (ring == null) ring = CreateRing(0.43f, 0.47f, 0.5f, 48);
            if (backMaterial != null) return;
            var shader = Resources.Load<Shader>("Shaders/Emblem");
            Material Make(string name, int queue, bool round)
            {
                var m = new Material(shader != null ? shader : Shader.Find("Sprites/Default")) { name = name, hideFlags = HideFlags.DontSave, renderQueue = queue };
                m.SetFloat("_Round", round ? 1f : 0f);
                return m;
            }
            // after the water and other see-through props, so the sea surface doesn't veil it
            backMaterial = Make("EmblemBack", 3100, true);
            faceMaterial = Make("EmblemFace", 3101, true);
            ringMaterial = Make("EmblemRing", 3102, false);
        }

        private static Mesh CreateRing(float inner, float mid, float outer, int segments)
        {
            var verts  = new Vector3[segments * 3];
            var colors = new Color[segments * 3];
            var uvs    = new Vector2[segments * 3];
            var tris   = new int[segments * 12];
            var outline = new Color(0.45f, 0.45f, 0.45f);
            for (int i = 0; i < segments; i++)
            {
                float a = i * Mathf.PI * 2f / segments;
                var dir = new Vector3(Mathf.Cos(a), Mathf.Sin(a));
                verts[i * 3] = dir * inner; verts[i * 3 + 1] = dir * mid; verts[i * 3 + 2] = dir * outer;
                colors[i * 3] = Color.white; colors[i * 3 + 1] = Color.Lerp(Color.white, outline, 0.5f); colors[i * 3 + 2] = outline;
                uvs[i * 3] = uvs[i * 3 + 1] = uvs[i * 3 + 2] = new Vector2(0.5f, 0.5f); // the white texture's middle
                int j = (i + 1) % segments, t = i * 12;
                for (int k = 0; k < 2; k++, t += 6)
                {
                    int a0 = i * 3 + k, a1 = i * 3 + k + 1, b0 = j * 3 + k, b1 = j * 3 + k + 1;
                    tris[t] = a0; tris[t + 1] = b1; tris[t + 2] = a1;
                    tris[t + 3] = a0; tris[t + 4] = b0; tris[t + 5] = b1;
                }
            }
            var mesh = new Mesh { name = "EmblemRing", hideFlags = HideFlags.DontSave, vertices = verts, colors = colors, uv = uvs, triangles = tris };
            mesh.RecalculateBounds();
            return mesh;
        }

        // World-space name tag, also used for the habitat centers' names
        public static TextMesh CreateLabel(Transform parent, string text, Color color, float height)
        {
            var go = new GameObject("Name");
            go.transform.SetParent(parent, false);
            go.transform.localPosition = Vector3.up * height;
            var mesh = go.AddComponent<TextMesh>();
            mesh.font          = UI.LocalizedUI.WorldFont; // any language
            mesh.text          = text;
            mesh.fontSize      = 48;
            mesh.characterSize = 0.03f;
            mesh.anchor        = TextAnchor.LowerCenter;
            mesh.alignment     = TextAlignment.Center;
            mesh.color         = Color.Lerp(color, Color.white, 0.55f);
            go.GetComponent<MeshRenderer>().sharedMaterial = mesh.font.material;
            go.AddComponent<FaceCamera>();
            return mesh;
        }

        // A dark outline round a label (eight copies of it a little out of place, drawn behind it),
        // so light text reads on light ground; call after its text, size and style are set
        public static void Outline(TextMesh label, Color color, float width = 0.06f)
        {
            var main = label.GetComponent<MeshRenderer>();
            main.sortingOrder = 1;
            float d = width * label.characterSize * label.fontSize * 0.1f;
            for (int i = 0; i < 8; i++)
            {
                float a = i * Mathf.PI / 4f;
                var go = new GameObject("Outline");
                go.transform.SetParent(label.transform, false);
                go.transform.localPosition = new Vector3(Mathf.Cos(a) * d, Mathf.Sin(a) * d, 0.001f);
                var copy = go.AddComponent<TextMesh>();
                copy.font = label.font; copy.text = label.text; copy.fontSize = label.fontSize;
                copy.characterSize = label.characterSize; copy.fontStyle = label.fontStyle;
                copy.anchor = label.anchor; copy.alignment = label.alignment; copy.color = color;
                var r = go.GetComponent<MeshRenderer>();
                r.sharedMaterial = main.sharedMaterial;
                r.sortingOrder = 0;
            }
        }
    }

    // Keeps a label turned toward the camera
    public class FaceCamera : MonoBehaviour
    {
        private void LateUpdate()
        {
            var cam = Camera.main;
            if (cam != null) transform.rotation = cam.transform.rotation;
        }
    }
}
