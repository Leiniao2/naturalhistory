using UnityEngine;

namespace NaturalHistory.World
{
    // Each species' own look on top of its form and shape (plants.json "tall", "wide", "pose",
    // "accent", assigned by tools/flora/plants.py so no two species are drawn alike): applied to
    // the vertices of one plant just built, so it works for every form on every layer.
    //   tall / wide  stretch it up or out about its foot
    //   pose         Lean (curving over to one side), Twist (spiralling round its foot),
    //                Droop (arching out and down toward the tips), Upswept (gathered in toward the top)
    //   accent       recolours what isn't leaf (stems, bark, spore cases, caps), keeping its shading
    public static partial class MapFeatureMeshes
    {
        // The accent colour, before blossom and fruit are added (so they keep their own colours)
        static void ApplyAccent(Builder b, int from, PlantDefinition plant)
        {
            if (!TryColor(plant.accent, out var accent)) return;
            float k = Mathf.Max(accent.grayscale, 0.05f);
            for (int i = from; i < b.VertexCount; i++)
            {
                var c = b.VertexColor(i);
                if (IsGreen(c) || (hasCrown && IsLeafColor(c))) continue;
                // leave the bright and vivid parts alone: berries, petals, birch bark, banksia cones
                float hi = Mathf.Max(c.r, Mathf.Max(c.g, c.b)), lo = Mathf.Min(c.r, Mathf.Min(c.g, c.b));
                if (hi > 0.8f || (hi - lo) / Mathf.Max(hi, 1e-4f) > 0.75f) continue;
                b.SetVertexColor(i, Color.Lerp(c, accent * (c.grayscale / k), 0.7f));
            }
        }

        // Proportions and pose, after blossom and fruit (so they move with the plant). `posed` false:
        // proportions only (climbers, which are fitted to their host tree).
        static void ApplyShape(Builder b, System.Random rng, int from, Vector3 root, PlantDefinition plant, bool posed = true)
        {
            float tall = plant.tall > 0f ? plant.tall : 1f, wide = plant.wide > 0f ? plant.wide : 1f;
            string pose = posed ? plant.pose : null;
            if (Mathf.Approximately(tall, 1f) && Mathf.Approximately(wide, 1f) && string.IsNullOrEmpty(pose)) return;
            float top = 0f;
            for (int i = from; i < b.VertexCount; i++) top = Mathf.Max(top, b.Vertex(i).y - root.y);
            if (top <= 1e-5f) return;
            float a = Range(rng, 0f, Mathf.PI * 2f); // which way this one leans
            var lean = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
            for (int i = from; i < b.VertexCount; i++)
            {
                var v = b.Vertex(i) - root;
                var n = b.Normal(i);
                float t = Mathf.Clamp01(v.y / top);
                v = new Vector3(v.x * wide, v.y * tall, v.z * wide);
                n = new Vector3(n.x / wide, n.y / tall, n.z / wide);
                switch (pose)
                {
                    case "Lean":
                        v += lean * 0.35f * t * t * top * tall;
                        break;
                    case "Twist":
                    {
                        var turn = Quaternion.Euler(0f, 70f * t, 0f);
                        v = turn * v; n = turn * n;
                        break;
                    }
                    case "Droop":
                    {
                        float out1 = 1f + 0.35f * t;
                        v = new Vector3(v.x * out1, v.y - 0.18f * t * t * top * tall, v.z * out1);
                        break;
                    }
                    case "Upswept":
                    {
                        float in1 = 1f - 0.3f * t;
                        v = new Vector3(v.x * in1, v.y, v.z * in1);
                        break;
                    }
                }
                b.SetVertex(i, root + v, n.normalized);
            }
        }
    }
}
