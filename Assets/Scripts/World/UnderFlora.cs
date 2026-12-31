using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // Fungi (caves and soil) and the extra water-plant forms of the layer under sea level
    // (plants.json layer "under"). For these forms the species' tint is its actual colour, not a
    // multiplier on a built-in one, so a fly agaric can be scarlet and a glowing bonnet green.
    public static partial class MapFeatureMeshes
    {
        static readonly Color FungusStem = new(0.90f, 0.86f, 0.78f);
        static readonly Color Gill       = new(0.82f, 0.76f, 0.66f);
        static readonly Color LogBark    = new(0.30f, 0.22f, 0.15f);

        // Adds one clump of a fungus or water plant; false if the form isn't one of these.
        // `size` is the cell size, `m` the species' size × random factor.
        static bool AddUnderFlora(Builder b, System.Random rng, Vector3 root, float size, PlantDefinition plant, float m)
        {
            var c = plant.Tint;
            float s = size * 0.05f * m; // a typical clump size
            switch (plant.form)
            {
                // ---- Fungi, lichens and slime moulds ----
                case "Mushroom":     AddMushrooms(b, rng, root, s, c, rng.Next(2, 5), spots: false, glow: false); break;
                case "Toadstool":    AddMushrooms(b, rng, root, s * 1.1f, c, rng.Next(1, 4), spots: true, glow: false); break;
                case "GlowCap":      AddMushrooms(b, rng, root, s * 0.7f, c, rng.Next(5, 9), spots: false, glow: true); break;
                case "Inkcap":       AddInkcaps(b, rng, root, s, c); break;
                case "Funnel":       AddFunnels(b, rng, root, s, c); break;
                case "Bracket":      AddBrackets(b, rng, root, s, c); break;
                case "Puffball":     AddPuffballs(b, rng, root, s, c); break;
                case "Earthstar":    AddEarthstars(b, rng, root, s, c); break;
                case "Lattice":      if (plant.id == "phallus_indusiatus") AddVeiledLadies(b, rng, root, s, c); else AddLattice(b, rng, root, s, c); break;
                case "CoralFungus":  AddCoralFungus(b, rng, root, s, c); break;
                case "Cup":          for (int i = rng.Next(3, 6); i > 0; i--) AddCup(b, rng, root + Jitter(rng, s * 1.2f), s * Range(rng, 0.35f, 0.6f), Shade(rng, c)); break;
                case "Morel":        AddMorels(b, rng, root, s, c); break;
                case "Mycelium":     AddMycelium(b, rng, root, s * 2.5f, c, nodes: false); break;
                case "SlimeMold":    AddMycelium(b, rng, root, s * 2f, c, nodes: true); break;
                case "Stalks":       AddStalks(b, rng, root, s, c); break;
                case "Lichen":       AddLichen(b, rng, root, s, c, plant.id); break;
                case "Truffle":      AddTruffles(b, rng, root, s, c, plant.id); break;
                case "Prototaxites": AddPrototaxites(b, rng, root, size * 0.2f * m, c); break; // about half a tile tall (m includes the under-layer size boost)

                // ---- Water plants and algae ----
                case "Fan":          if (plant.id == "padina") AddPadina(b, rng, root, s * 1.4f, c); else AddFans(b, rng, root, s * 1.4f, c); break;
                case "Bubble":       AddBubbles(b, rng, root, s, c, plant.id == "thalassocystis"); break;
                case "SeaLettuce":   AddSeaSheets(b, rng, root, s * 1.4f, c, plant.id); break; // UnderFloraForms.cs
                case "Feather":      AddFeathers(b, rng, root, s * 2f, c, plant.group == "Flowering plant"); break;
                case "Grape":        AddGrapes(b, rng, root, s * 1.6f, c, plant.id); break;
                case "Tuft":         AddWeedTuft(b, rng, root, s * 1.8f, c, plant.id); break;
                case "Ribbon":       AddRibbons(b, rng, root, size * 0.2f * m, c); break;
                case "Whorl":        AddWhorls(b, rng, root, s * 2.6f, c); break;
                case "Rosette":      AddWaterRosette(b, rng, root, s, c, plant.id); break;
                case "Lotus":        AddLotus(b, rng, root, s * 3f, c); break;
                case "Cushion":      for (int i = rng.Next(4, 8); i > 0; i--) AddBlob(b, rng, root + Jitter(rng, s), s * Range(rng, 0.35f, 0.6f), 0.55f, 0, Shade(rng, c)); break;
                case "Mat":          AddMats(b, rng, root, s * 2f, c); break;
                case "Calcareous":   AddCoinChains(b, rng, root, s * 1.6f, c); break;
                case "Fingers":      AddFingers(b, rng, root, s * 1.8f, c); break;
                case "Tubes":        AddCalcTubes(b, rng, root, s * 1.8f, c); break;
                case "Wineglass":    AddWineglasses(b, rng, root, s * 1.4f, c, plant.id != "fisherites"); break;
                default: return AddMoreUnderFlora(b, rng, root, s, plant, c); // UnderFloraForms.cs
            }
            return true;
        }

        static Vector3 Jitter(System.Random rng, float r) => new(Range(rng, -r, r), 0f, Range(rng, -r, r));

        // Mushroom cap: a dome over a ring of gills; `droop` < 0 turns it into a funnel
        static void AddCap(Builder b, System.Random rng, Vector3 top, float r, float h, Color cap, Color under, float droop = 0.25f)
        {
            int n = fineDetail ? 20 : 10;
            var rim  = new Vector3[n];
            var apex = top + Vector3.up * h;
            var hub  = top - Vector3.up * h * 0.15f;
            float rot = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                float a = rot + i * Mathf.PI * 2f / n;
                rim[i] = top + new Vector3(Mathf.Cos(a) * r * Range(rng, 0.92f, 1.08f), -h * droop, Mathf.Sin(a) * r * Range(rng, 0.92f, 1.08f));
            }
            for (int i = 0; i < n; i++)
            {
                var p0 = rim[i]; var p1 = rim[(i + 1) % n];
                var mid = Vector3.Lerp((p0 + p1) * 0.5f, apex, 0.45f) + Vector3.up * h * 0.1f; // rounded shoulder
                b.AddTri(p0, p1, mid, cap * Range(rng, 0.94f, 1.06f), hub);
                b.AddTri(p0, mid, apex, cap * 1.04f, hub);
                b.AddTri(p1, apex, mid, cap * 1.04f, hub);
                b.AddTri(p0, p1, hub, under, apex);
            }
        }

        static void AddMushrooms(Builder b, System.Random rng, Vector3 root, float s, Color cap, int count, bool spots, bool glow)
        {
            var color = glow ? cap * 2.2f : cap;           // glowing caps stay bright in the dark
            var stem  = glow ? Color.Lerp(FungusStem, cap, 0.4f) * 1.4f : FungusStem;
            for (int i = 0; i < count; i++)
            {
                var foot = root + (i == 0 ? Vector3.zero : Jitter(rng, s * 0.9f));
                float h  = s * Range(rng, 0.6f, 1.1f) * (i == 0 ? 1.15f : 1f);
                float r  = s * Range(rng, 0.35f, 0.5f) * (i == 0 ? 1.15f : 1f);
                var top  = foot + Vector3.up * h + new Vector3(Range(rng, -0.1f, 0.1f), 0f, Range(rng, -0.1f, 0.1f)) * s;
                AddLimb(b, foot - Vector3.up * 0.003f, top, r * 0.22f, r * 0.17f, Shade(rng, stem, 0.05f));
                AddCap(b, rng, top, r, r * 0.55f, Shade(rng, color, 0.06f), glow ? color * 0.8f : Color.Lerp(cap, Gill, 0.65f));
                if (!spots) continue;
                for (int k = 0; k < 6; k++) // the white warts of a fly agaric
                {
                    float a = Range(rng, 0f, 6.3f), d = Range(rng, 0.15f, 0.75f);
                    var p = top + new Vector3(Mathf.Cos(a) * d * r, r * 0.55f * (1f - d * d) * 0.9f + 0.002f * s, Mathf.Sin(a) * d * r);
                    AddGem(b, p, new Vector3(0.12f, 0.06f, 0.12f) * r, new Color(0.97f, 0.95f, 0.9f), Vector3.up);
                }
            }
        }

        static void AddInkcaps(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            for (int i = rng.Next(2, 5); i > 0; i--)
            {
                var foot = root + Jitter(rng, s * 0.7f);
                float h = s * Range(rng, 0.9f, 1.4f);
                AddLimb(b, foot - Vector3.up * 0.003f, foot + Vector3.up * h, s * 0.06f, s * 0.05f, FungusStem);
                AddBlob(b, rng, foot + Vector3.up * (h + s * 0.15f), s * 0.18f, 1.9f, 0, Shade(rng, c, 0.05f)); // tall shaggy bell
                AddGem(b, foot + Vector3.up * (h - s * 0.12f), new Vector3(0.2f, 0.05f, 0.2f) * s, new Color(0.1f, 0.09f, 0.1f), Vector3.up); // inky rim
            }
        }

        static void AddFunnels(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            for (int i = rng.Next(2, 5); i > 0; i--)
            {
                var foot = root + Jitter(rng, s * 0.8f);
                float h = s * Range(rng, 0.45f, 0.75f), r = s * Range(rng, 0.28f, 0.4f);
                AddLimb(b, foot - Vector3.up * 0.003f, foot + Vector3.up * h, r * 0.3f, r * 0.5f, Shade(rng, c, 0.05f));
                AddCap(b, rng, foot + Vector3.up * h, r, r * 0.25f, Shade(rng, c, 0.05f), c * 0.85f, droop: -0.9f); // rim curls up
            }
        }

        // Shelf fungi stacked on a fallen, mossy log
        static void AddBrackets(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float a = Range(rng, 0f, Mathf.PI);
            var along = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
            float len = s * Range(rng, 1.6f, 2.4f), r = s * 0.22f;
            var p0 = root - along * len * 0.5f + Vector3.up * r * 0.8f;
            var p1 = root + along * len * 0.5f + Vector3.up * r * 0.7f;
            AddLimb(b, p0, p1, r, r * 0.85f, LogBark);
            var side = Vector3.Cross(Vector3.up, along);
            for (int i = rng.Next(4, 8); i > 0; i--)
            {
                float t = Range(rng, 0.1f, 0.9f), sgn = rng.NextDouble() < 0.5 ? -1f : 1f;
                var at = Vector3.Lerp(p0, p1, t) + side * sgn * r * 0.85f + Vector3.up * Range(rng, -0.3f, 0.5f) * r;
                float w = s * Range(rng, 0.25f, 0.42f);
                AddBlob(b, rng, at + side * sgn * w * 0.35f, w, 0.28f, 0, Shade(rng, c, 0.08f));
                AddBlob(b, rng, at + side * sgn * w * 0.5f - Vector3.up * w * 0.05f, w * 0.7f, 0.2f, 0, Color.Lerp(c, Color.white, 0.35f)); // paler growing edge
            }
        }

        static void AddPuffballs(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            for (int i = rng.Next(1, 4); i > 0; i--)
            {
                float r = s * Range(rng, 0.25f, 0.5f);
                var at = root + Jitter(rng, s * 0.8f) + Vector3.up * r * 0.7f;
                AddBlob(b, rng, at, r, 0.85f, 1, Shade(rng, c, 0.05f));
                AddGem(b, at + Vector3.up * r * 0.82f, new Vector3(0.15f, 0.05f, 0.15f) * r, c * 0.45f, Vector3.up); // the spore pore
            }
        }

        static void AddEarthstars(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            for (int i = rng.Next(1, 3); i > 0; i--)
            {
                var at = root + Jitter(rng, s * 0.7f);
                float r = s * Range(rng, 0.3f, 0.45f);
                int rays = rng.Next(6, 9);
                for (int k = 0; k < rays; k++)
                {
                    float a = k * Mathf.PI * 2f / rays;
                    var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    AddGem(b, at + dir * r * 0.75f + Vector3.up * 0.004f * s, new Vector3(r * 0.22f, r * 0.05f, r * 0.75f), Shade(rng, c), Vector3.up);
                }
                AddBlob(b, rng, at + Vector3.up * r * 0.35f, r * 0.4f, 0.85f, 0, Color.Lerp(c, new Color(0.75f, 0.68f, 0.58f), 0.5f));
            }
        }

        // Cage fungus (Clathrus): a hollow, egg-shaped cage of thick spongy red arms round a dozen
        // five-sided holes (the arms meet at an icosahedron's face centres), standing in the torn
        // white egg it hatched from
        static void AddLattice(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float r = s * 0.45f;
            var centre = root + Vector3.up * r * 0.95f;
            var turn = Quaternion.Euler(Range(rng, -10f, 10f), Range(rng, 0f, 360f), Range(rng, -10f, 10f));
            var (dirs, faces) = Icosphere(0);
            int nf = faces.Length / 3;
            var node = new Vector3[nf];
            for (int f = 0; f < nf; f++)
            {
                var d = (dirs[faces[3 * f]] + dirs[faces[3 * f + 1]] + dirs[faces[3 * f + 2]]).normalized;
                node[f] = centre + turn * (new Vector3(d.x, d.y * 1.12f, d.z) * r * Range(rng, 0.9f, 1.08f)); // a little uneven, not a crystal
            }
            float arm = r * 0.15f;
            for (int f = 0; f < nf; f++)
            for (int g = f + 1; g < nf; g++)
            {
                int shared = 0;
                for (int x = 0; x < 3; x++)
                for (int y = 0; y < 3; y++)
                    if (faces[3 * f + x] == faces[3 * g + y]) shared++;
                if (shared == 2) AddLimb(b, node[f], node[g], arm * Range(rng, 0.85f, 1.1f), arm * Range(rng, 0.85f, 1.1f), Shade(rng, c, 0.06f));
            }
            for (int f = 0; f < nf; f++) AddBlob(b, rng, node[f], arm * 1.1f, 1f, 0, Shade(rng, c, 0.06f), angular: true); // the arms' joints
            AddBlob(b, rng, root + Vector3.up * r * 0.12f, r * 0.55f, 0.45f, 0, new Color(0.92f, 0.9f, 0.86f)); // the egg (volva)
        }

        static readonly Color VeilGleba = new(0.31f, 0.26f, 0.15f);

        // Veiled lady (Phallus indusiatus): a tall white stalk from a pinkish egg cup, a conical cap
        // of olive-brown, honeycombed spore slime with a white rim round the hole at its tip, and
        // a white lace skirt hanging from under the cap and flaring like a crinoline almost to the
        // ground, its meshes fine at the top and opening out lower down
        static void AddVeiledLadies(Builder b, System.Random rng, Vector3 root, float s, Color white)
        {
            float a = Range(rng, 0f, Mathf.PI * 2f);
            var apart = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * s * 0.45f; // a second one a skirt's width away
            bool two = rng.NextDouble() < 0.5;
            AddVeiledLady(b, rng, root + (two ? apart : Vector3.zero), s * Range(rng, 0.9f, 1.1f), white);
            if (two) AddVeiledLady(b, rng, root - apart, s * Range(rng, 0.65f, 0.85f), white);
        }

        static void AddVeiledLady(Builder b, System.Random rng, Vector3 foot, float s, Color white)
        {
            var up = Vector3.up;
            float h = 1.15f * s; // the stalk's top, where the cap sits
            var lean = new Vector3(Range(rng, -0.06f, 0.06f), 0f, Range(rng, -0.06f, 0.06f)) * s;
            Vector3 Axis(float y) => foot + up * y + lean * (y / h);
            AddBlob(b, rng, foot + up * 0.04f * s, 0.13f * s, 0.55f, 0, Color.Lerp(white, new Color(0.86f, 0.70f, 0.70f), 0.4f)); // the egg cup (volva)
            AddLimb(b, foot, Axis(h), 0.1f * s, 0.09f * s, Color.Lerp(white, Color.white, 0.7f) * 1.1f); // thick, spongy and bright

            // the cap: a lathed bell, its slime a net of lighter ridges round dark pits
            float capR = 0.17f * s, capH = 0.27f * s, capY = h - 0.03f * s;
            int sides = fineDetail ? 16 : 8, rows = fineDetail ? 10 : 5;
            var pr = new float[rows];
            var py = new float[rows];
            for (int j = 0; j < rows; j++) // a bell: a slight lip at the rim, rounding in to the blunt tip
            {
                float t = (float)j / (rows - 1);
                py[j] = t;
                pr[j] = j == 0 ? 0.94f : 1.03f - 0.1f * t - 0.55f * t * t * t * t;
            }
            var idx = new int[rows, sides];
            float rot = Range(rng, 0f, Mathf.PI * 2f);
            for (int j = 0; j < rows; j++)
            {
                int j0 = Mathf.Max(0, j - 1), j1 = Mathf.Min(rows - 1, j + 1);
                float dr = (pr[j1] - pr[j0]) * capR, dy = (py[j1] - py[j0]) * capH;
                for (int i = 0; i < sides; i++)
                {
                    float a = rot + i * Mathf.PI * 2f / sides;
                    var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    var n = (d * dy - up * dr).normalized;
                    bool ridge = (i & 1) == 0 || (j & 1) == 0; // dark pits ringed by lighter ridges
                    var col = ridge ? VeilGleba * 1.6f : VeilGleba * Range(rng, 0.55f, 0.7f);
                    idx[j, i] = b.AddVertex(Axis(capY + py[j] * capH) + d * pr[j] * capR, n, col);
                }
            }
            for (int j = 0; j + 1 < rows; j++)
            {
                var mid = Axis(capY + (py[j] + py[j + 1]) * 0.5f * capH);
                for (int i = 0; i < sides; i++)
                {
                    int i1 = (i + 1) % sides;
                    b.AddSharedTri(idx[j, i], idx[j, i1], idx[j + 1, i1], mid);
                    b.AddSharedTri(idx[j, i], idx[j + 1, i1], idx[j + 1, i], mid);
                }
            }
            var apex = Axis(capY + capH);
            AddLimb(b, apex - up * 0.015f * s, apex + up * 0.012f * s, 0.038f * s, 0.032f * s, white); // the white rim round the hole at the tip

            // the skirt: a honeycomb net (rings of knots, every other knot tied to the one below it,
            // the rows' ties staggered, as bricks), its knots jittered so the meshes come out
            // uneven five- to seven-sided cells, now and then two merged or one split; the rows
            // close together under the cap and further apart lower down, where the net hangs
            // looser, in a few soft folds, ending above the ground
            int net = fineDetail ? 30 : 12, bands = fineDetail ? 12 : 5;
            float top = capY + 0.03f * s, hem = 0.3f * s, hemR = 0.47f * s, topR = capR * 0.9f;
            var knot = new Vector3[bands + 1, net];
            float turn = Range(rng, 0f, Mathf.PI * 2f), foldAt = Range(rng, 0f, Mathf.PI * 2f);
            int folds = rng.Next(4, 6);
            for (int k = 0; k <= bands; k++)
            {
                float t = Mathf.Pow((float)k / bands, 1.3f), gap = (hem - top) / bands;
                for (int i = 0; i < net; i++)
                {
                    float a = turn + (i + (k > 0 ? Range(rng, -0.3f, 0.3f) : 0f)) * Mathf.PI * 2f / net;
                    float rr = (topR + (hemR - topR) * (0.3f * t + 0.7f * t * t)) * (k > 0 ? Range(rng, 0.95f, 1.05f) : 1f)
                               * (1f + 0.14f * t * Mathf.Sin(a * folds + foldAt)); // hanging in a few soft folds
                    float y = top + (hem - top) * t + (k > 0 && k < bands ? Range(rng, -0.3f, 0.3f) * gap * t : 0f);
                    if (k == bands) y += Range(rng, -0.4f, 0.4f) * gap; // a ragged hem
                    knot[k, i] = Axis(y) + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * rr;
                }
            }
            var lace = Color.Lerp(white, Color.white, 0.7f);
            for (int k = 0; k <= bands; k++)
            {
                float th = s * (0.018f + 0.012f * k / bands); // the lace is of flattened tubes: ribbons, white on both faces
                for (int i = 0; i < net; i++)
                {
                    int i1 = (i + 1) % net;
                    bool inner = k > 0 && k < bands;
                    // along the ring (sometimes left out: two cells merged; the hem's ragged)
                    if (k == 0 || (inner && rng.NextDouble() > 0.07) || (k == bands && rng.NextDouble() < 0.75))
                        AddLace(b, Axis, knot[k, i], knot[k, i1], th, lace);
                    if (k == bands) continue;
                    if (((i + k) & 1) == 0) AddLace(b, Axis, knot[k, i], knot[k + 1, i], th, lace); // the ties down, staggered
                    else if (rng.NextDouble() < 0.07) AddLace(b, Axis, knot[k, i], knot[k + 1, i1], th, lace); // a cell split in two
                }
            }
        }

        // One thread of a lace net round an upright axis: a flat ribbon `w` wide facing out from the
        // axis (and in, on its back), so the net shows as bright strands rather than dark sticks
        static void AddLace(Builder b, System.Func<float, Vector3> axis, Vector3 from, Vector3 to, float w, Color color)
        {
            var mid = (from + to) * 0.5f;
            var o = mid - axis(mid.y);
            o.y = 0f;
            // lit as if facing up (both faces): a lace this fine glows white all round rather than
            // showing a shaded side
            var n = (o.normalized * 0.45f + Vector3.up).normalized;
            var side = Vector3.Cross(to - from, n).normalized * w * 0.5f;
            Vector3 a = from - side, b1 = from + side, c = to + side, d = to - side;
            foreach (var f in new[] { 1f, -1f })
            {
                var inside = mid - o.normalized * f * w;
                var col = f > 0 ? color : color * 0.95f;
                b.AddSmoothTri(a, b1, c, n, n, n, col, col, col, inside);
                b.AddSmoothTri(a, c, d, n, n, n, col, col, col, inside);
            }
        }

        static void AddCoralFungus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            for (int i = rng.Next(4, 7); i > 0; i--)
            {
                var foot = root + Jitter(rng, s * 0.3f);
                var mid  = foot + new Vector3(Range(rng, -0.25f, 0.25f), Range(rng, 0.4f, 0.6f), Range(rng, -0.25f, 0.25f)) * s;
                AddLimb(b, foot - Vector3.up * 0.003f, mid, s * 0.07f, s * 0.05f, Shade(rng, c, 0.05f));
                for (int k = rng.Next(2, 4); k > 0; k--)
                {
                    var tip = mid + new Vector3(Range(rng, -0.25f, 0.25f), Range(rng, 0.3f, 0.5f), Range(rng, -0.25f, 0.25f)) * s;
                    AddLimb(b, mid, tip, s * 0.045f, s * 0.02f, Shade(rng, c * 1.06f, 0.05f));
                }
            }
        }

        static void AddMorels(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            for (int i = rng.Next(2, 4); i > 0; i--)
            {
                var foot = root + Jitter(rng, s * 0.7f);
                float h = s * Range(rng, 0.35f, 0.5f);
                AddLimb(b, foot - Vector3.up * 0.003f, foot + Vector3.up * h, s * 0.08f, s * 0.08f, FungusStem);
                AddBlob(b, rng, foot + Vector3.up * (h + s * 0.25f), s * 0.18f, 1.7f, 0, Shade(rng, c, 0.05f));
                for (int k = 0; k < 7; k++) // honeycomb pits
                {
                    float a = Range(rng, 0f, 6.3f), y = Range(rng, 0.05f, 0.45f);
                    AddGem(b, foot + Vector3.up * (h + y * s) + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * s * 0.17f * (1f - y),
                           Vector3.one * s * 0.05f, c * 0.55f, new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)));
                }
            }
        }

        // Fine threads spreading over the ground (moulds, mycorrhizae); with `nodes`, a slime mould's
        // vein network with plump feeding fronts
        static void AddMycelium(Builder b, System.Random rng, Vector3 root, float r, Color c, bool nodes)
        {
            float lift = 0.004f * r;
            for (int i = rng.Next(6, 10); i > 0; i--)
            {
                float a = Range(rng, 0f, 6.3f);
                var prev = root + Vector3.up * lift;
                for (int k = 1; k <= 3; k++)
                {
                    a += Range(rng, -0.6f, 0.6f);
                    var p = prev + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * r * Range(rng, 0.2f, 0.35f);
                    AddLimb(b, prev, p, r * (nodes ? 0.04f : 0.012f), r * (nodes ? 0.03f : 0.008f), Shade(rng, c, 0.06f));
                    if (rng.NextDouble() < 0.4)
                    {
                        float a2 = a + Range(rng, 0.6f, 1.2f) * (rng.NextDouble() < 0.5 ? -1f : 1f);
                        AddLimb(b, p, p + new Vector3(Mathf.Cos(a2), 0f, Mathf.Sin(a2)) * r * 0.2f, r * 0.01f, r * 0.005f, c);
                    }
                    prev = p;
                }
                if (nodes) AddBlob(b, rng, prev, r * 0.09f, 0.5f, 0, c * 1.05f);
                else if (rng.NextDouble() < 0.5) AddGem(b, prev, Vector3.one * r * 0.03f, c * 1.1f, Vector3.up);
            }
        }

        // Thin upright stalks with swollen heads (cordyceps, chocolate-tube slime)
        static void AddStalks(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            for (int i = rng.Next(5, 9); i > 0; i--)
            {
                var foot = root + Jitter(rng, s * 0.5f);
                var tip  = foot + new Vector3(Range(rng, -0.15f, 0.15f), Range(rng, 0.6f, 1.1f), Range(rng, -0.15f, 0.15f)) * s;
                AddLimb(b, foot, tip, s * 0.03f, s * 0.025f, Shade(rng, c * 0.9f, 0.05f));
                AddGem(b, tip, new Vector3(0.05f, 0.14f, 0.05f) * s, Shade(rng, c, 0.06f), (tip - foot).normalized);
            }
        }

        // Lichens grow in three quite different ways, so one species' blobby pile never stands in
        // for another's: a crust hugging the rock (most fossil thalli, and rhizocarpon), a leafy
        // rosette of overlapping lobes (xanthoria, parmelia), or a shrubby or pendant tuft of
        // branching strands (cladonia upright, usnea hanging).
        static void AddLichen(Builder b, System.Random rng, Vector3 root, float s, Color c, string id)
        {
            switch (id)
            {
                case "usnea":    AddFruticoseLichen(b, rng, root, s, c, hanging: true);  break;
                case "cladonia": AddFruticoseLichen(b, rng, root, s, c, hanging: false); break;
                case "xanthoria":
                case "parmelia": AddFolioseLichen(b, rng, root, s, c); break;
                default:         AddCrustoseLichen(b, rng, root, s, c); break;
            }
        }

        // A crust: thin, irregular, overlapping patches flush with the ground, flecked with tiny
        // dark fruiting bodies (apothecia) rather than any body standing up off the rock.
        static void AddCrustoseLichen(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            Color pale = Tone(c, 1.15f), dark = Tone(c, 0.65f);
            for (int i = rng.Next(3, 6); i > 0; i--)
            {
                var p = root + Jitter(rng, s * 0.9f) + Vector3.up * 0.002f * s;
                float r = s * Range(rng, 0.3f, 0.6f);
                AddGroundPatch(b, rng, p, r, Shade(rng, Color.Lerp(dark, pale, Range(rng, 0.2f, 0.8f)), 0.08f), rng.Next(7, 11), 0.35f);
            }
            for (int i = rng.Next(4, 9); i > 0; i--)
            {
                var p = root + Jitter(rng, s * 0.8f) + Vector3.up * 0.004f * s;
                AddBlob(b, rng, p, s * Range(rng, 0.04f, 0.08f), 0.35f, 0, Tone(dark, Range(rng, 0.7f, 0.95f)));
            }
        }

        // A leafy rosette: overlapping lobed patches ringed round a slightly raised centre, paler
        // and brighter toward the rim (xanthoria's margins) than the middle.
        static void AddFolioseLichen(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            Color centre = Tone(c, 0.85f), rim = Tone(c, 1.2f);
            int lobes = rng.Next(6, 10);
            float a0 = Turn(rng);
            for (int i = 0; i < lobes; i++)
            {
                float a = a0 + i * Mathf.PI * 2f / lobes + Range(rng, -0.25f, 0.25f);
                float dist = s * Range(rng, 0.35f, 0.75f);
                var p = root + Around(a) * dist + Vector3.up * (0.002f + 0.0015f * i) * s;
                float r = s * Range(rng, 0.3f, 0.5f);
                AddGroundPatch(b, rng, p, r, Shade(rng, Color.Lerp(centre, rim, Mathf.Clamp01(dist / (s * 0.9f))), 0.06f), rng.Next(6, 9), 0.3f);
            }
            AddGroundPatch(b, rng, root + Vector3.up * 0.003f * s, s * 0.3f, Shade(rng, centre, 0.05f), 8, 0.25f);
        }

        // A shrubby or pendant tuft: short forking stalks reaching up (cladonia's antler-like
        // podetia), or longer strands arching out and drooping down (usnea's hanging hair).
        static void AddFruticoseLichen(Builder b, System.Random rng, Vector3 root, float s, Color c, bool hanging)
        {
            for (int i = rng.Next(5, 9); i > 0; i--)
            {
                var foot = root + Jitter(rng, s * 0.5f);
                var dir = Turn(rng);
                var tip = foot;
                int segs = rng.Next(2, 4);
                for (int k = 0; k < segs; k++)
                {
                    float len = s * Range(rng, 0.2f, 0.35f) * (hanging ? 1.3f : 1f);
                    Vector3 d = hanging
                        ? (Around(dir) * 0.35f + Vector3.down * (0.5f + 0.15f * k)).normalized
                        : (Vector3.up * (0.85f - 0.15f * k) + Around(dir + Range(rng, -0.6f, 0.6f)) * 0.4f).normalized;
                    var next = tip + d * len;
                    AddLimb(b, tip, next, s * Range(rng, 0.018f, 0.03f) * (1f - 0.2f * k), s * Range(rng, 0.01f, 0.02f) * (1f - 0.2f * k), Shade(rng, c, 0.1f));
                    tip = next;
                    if (!hanging && k == segs - 2 && rng.NextDouble() < 0.6) // a fork, for the antler look
                    {
                        var d2 = (Vector3.up * 0.7f + Around(dir + Range(rng, 0.6f, 1.2f)) * 0.5f).normalized;
                        AddLimb(b, tip, tip + d2 * len * 0.8f, s * 0.014f, s * 0.006f, Shade(rng, c, 0.1f));
                    }
                }
            }
        }

        // Truffles dug up from a patch of turned soil: knobbly, roughly round tubers half sunk in it,
        // the black truffle's skin covered in small polygonal pyramid warts (the white truffle's
        // nearly smooth), and often one cut open on top, showing its marbled flesh: dark (or ochre)
        // threaded with white veins. Mycocarpon's little spore balls: plain lumps, none cut.
        static void AddTruffles(Builder b, System.Random rng, Vector3 root, float s, Color c, string id)
        {
            var soil = new Color(0.36f, 0.27f, 0.2f);
            AddBlob(b, rng, root, s * 0.6f, 0.15f, 0, soil); // turned-over soil
            for (int i = rng.Next(3, 6); i > 0; i--) // crumbs thrown up round it
                AddBlob(b, rng, root + Jitter(rng, s * 0.85f) + Vector3.up * s * 0.02f, s * Range(rng, 0.05f, 0.1f), 0.7f, 0, soil * Range(rng, 0.85f, 1.1f), angular: true);
            var (warts, flesh, cuts) = id switch
            {
                "tuber_melanosporum" => (0.16f, new Color(0.20f, 0.13f, 0.14f), true),
                "tuber_magnatum"     => (0.03f, new Color(0.74f, 0.60f, 0.46f), true),
                _                    => (0.05f, c, false),
            };
            int n = rng.Next(2, 4);
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < n; i++)
            {
                float r = s * (i == 0 ? Range(rng, 0.26f, 0.32f) : Range(rng, 0.16f, 0.24f));
                bool cut = cuts && i == n - 1 && rng.NextDouble() < 0.8;
                float a = a0 + i * 2.3f + Range(rng, -0.3f, 0.3f);
                var at = root + (i == 0 ? Jitter(rng, s * 0.08f) : new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * s * Range(rng, 0.42f, 0.52f));
                // whole ones half sunk in the soil; the cut half lies on it, cut face up and turned to the light
                var off = at - root;
                at.y += 0.1f * s * Mathf.Sqrt(Mathf.Max(0f, 1f - off.sqrMagnitude / (0.36f * s * s))) + (cut ? r * 0.3f : r * Range(rng, 0.3f, 0.5f));
                var cutFace = (Vector3.up + Jitter(rng, 0.5f)).normalized;
                bool black = id == "tuber_melanosporum"; // small, fine warts all over a lumpy, irregular body
                int detail = (i == 0 || black) && fineDetail ? 2 : 1;
                WartyTuber(b, rng, at, r, Shade(rng, c, 0.06f), warts * (detail == 2 ? (black ? 0.5f : 0.6f) : 1f), detail, cut ? cutFace : Vector3.zero, flesh, black);
            }
        }

        // For each corner of an icosphere, the faces round it in order (the Goldberg-style warts of a
        // truffle are built on these: one pyramid per corner, its base through the faces' middles)
        static readonly Color TruffleSoil = new(0.40f, 0.28f, 0.19f);
        static readonly int[][][] wartRings = new int[3][][];
        static int[][] WartRings(int detail)
        {
            if (wartRings[detail] != null) return wartRings[detail];
            var (dirs, faces) = Icosphere(detail);
            var around = new List<int>[dirs.Length];
            for (int i = 0; i < dirs.Length; i++) around[i] = new List<int>();
            for (int f = 0; f < faces.Length; f += 3)
                for (int k = 0; k < 3; k++) around[faces[f + k]].Add(f / 3);
            var rings = new int[dirs.Length][];
            for (int v = 0; v < dirs.Length; v++)
            {
                // sort the faces by angle round the corner's direction
                var d = dirs[v];
                var u = Vector3.Cross(d, Mathf.Abs(d.y) < 0.9f ? Vector3.up : Vector3.right).normalized;
                var w = Vector3.Cross(d, u);
                var list = around[v];
                list.Sort((p, q) =>
                {
                    Vector3 Mid(int f) => dirs[faces[f * 3]] + dirs[faces[f * 3 + 1]] + dirs[faces[f * 3 + 2]];
                    var mp = Mid(p); var mq = Mid(q);
                    return Mathf.Atan2(Vector3.Dot(mp, w), Vector3.Dot(mp, u)).CompareTo(Mathf.Atan2(Vector3.Dot(mq, w), Vector3.Dot(mq, u)));
                });
                rings[v] = list.ToArray();
            }
            return wartRings[detail] = rings;
        }

        // A knobbly tuber of radius r: a lumpy ball tiled with flat-faced polygonal pyramids, `warts`
        // high (× r). With `cut` (the cut face's normal), sliced through its middle: everything beyond
        // the cut is pressed flat onto it and painted as flesh marbled with white veins.
        static void WartyTuber(Builder b, System.Random rng, Vector3 center, float r, Color skin, float warts, int detail, Vector3 cut, Color flesh, bool lumpy = false)
        {
            var (dirs, faces) = Icosphere(detail);
            var rings = WartRings(detail);
            // the lumps: a few broad swellings and a dent
            // (lumpy, the black truffle: far from round - five or six broad knobs, two or three dents
            // and a cleft, and stretched one way, like a potato)
            int nl = lumpy ? rng.Next(8, 10) : 4;
            var lobe = new Vector3[nl]; var amp = new float[nl]; var pw = new float[nl];
            for (int k = 0; k < nl; k++)
            {
                lobe[k] = Random3(rng).normalized;
                if (!lumpy) { amp[k] = k == 3 ? -Range(rng, 0.08f, 0.15f) : Range(rng, 0.1f, 0.25f); pw[k] = 3f; continue; }
                bool dent = k >= nl - 3;
                amp[k] = dent ? -Range(rng, 0.2f, 0.38f) : Range(rng, 0.24f, 0.48f);
                pw[k] = dent ? Range(rng, 6f, 12f) : Range(rng, 3f, 7f); // dents narrow, knobs rounded
            }
            float squash = Range(rng, 0.8f, 0.95f);
            var stretch = Vector3.right; float elong = 1f;
            if (lumpy)
            {
                float sa = Range(rng, 0f, Mathf.PI * 2f);
                stretch = new Vector3(Mathf.Cos(sa), 0f, Mathf.Sin(sa));
                elong = Range(rng, 1.04f, 1.25f);
                squash = Range(rng, 0.72f, 0.9f);
            }
            Vector3 Surface(Vector3 d, float lift)
            {
                float k = 1f + lift;
                for (int l = 0; l < nl; l++) { float t = Mathf.Max(0f, Vector3.Dot(d, lobe[l])); k += amp[l] * (pw[l] == 3f ? t * t * t : Mathf.Pow(t, pw[l])); }
                var p = d * r * k;
                if (lumpy) p += stretch * Vector3.Dot(p, stretch) * (elong - 1f);
                p.y *= squash;
                return p;
            }
            bool sliced = cut.sqrMagnitude > 0.5f;
            Vector3 Clip(Vector3 p) => sliced && Vector3.Dot(p, cut) > 0f ? p - cut * Vector3.Dot(p, cut) : p;
            bool OnCut(Vector3 p) => sliced && Mathf.Abs(Vector3.Dot(p, cut)) < r * 1e-3f;
            // the cut face, in its own two directions: the flesh mottled, a thin rind round the edge
            var cu = sliced ? Vector3.Cross(cut, Mathf.Abs(cut.y) < 0.9f ? Vector3.up : Vector3.right).normalized : Vector3.right;
            var cw = Vector3.Cross(cut, cu);
            float seed = Range(rng, 0f, 50f);
            Color Marble(Vector3 p)
            {
                float x = Vector3.Dot(p, cu) / r, y = Vector3.Dot(p, cw) / r;
                if (x * x + y * y > 0.8f) return skin * 1.1f;
                return flesh * (0.85f + 0.3f * Mathf.PerlinNoise(seed + x * 2.5f, seed + y * 2.5f));
            }
            var mids = new Vector3[faces.Length / 3];
            for (int f = 0; f < mids.Length; f++)
                mids[f] = Surface((dirs[faces[f * 3]] + dirs[faces[f * 3 + 1]] + dirs[faces[f * 3 + 2]]).normalized, -warts * 0.25f);
            for (int v = 0; v < dirs.Length; v++)
            {
                var ring = rings[v];
                float hgt = warts * Range(rng, 0.6f, 1.2f);
                var apex = Clip(Surface(dirs[v], hgt * 0.75f));
                var tip = skin * Range(rng, 1.05f, 1.35f); // the warts' points catch the light
                var foot = skin * 0.8f;
                if (lumpy) foot = Color.Lerp(foot, TruffleSoil, Range(rng, 0.15f, 0.45f)); // earth caught between the warts
                for (int k = 0; k < ring.Length; k++)
                {
                    var p0 = Clip(mids[ring[k]]); var p1 = Clip(mids[ring[(k + 1) % ring.Length]]);
                    var nrm = Vector3.Cross(p1 - p0, apex - p0);
                    if (nrm.sqrMagnitude < 1e-16f) continue;
                    nrm.Normalize();
                    if (OnCut(p0) && OnCut(p1) && OnCut(apex))
                    {
                        b.AddSmoothTri(center + p0, center + p1, center + apex, cut, cut, cut, Marble(p0), Marble(p1), Marble(apex), center - cut * r);
                        continue;
                    }
                    if (Vector3.Dot(nrm, apex) < 0f) nrm = -nrm;
                    float shade = 1f - 0.3f * (0.5f - 0.5f * nrm.y); // darker underneath
                    b.AddSmoothTri(center + p0, center + p1, center + apex, nrm, nrm, nrm, foot * shade, foot * shade, tip * shade, center);
                }
            }
            if (!sliced) return;
            // the cut face: a disc just over the flattened half
            const int segs = 16, rows = 4;
            var grid = new int[rows + 1, segs];
            int mid = b.AddVertex(center + cut * r * 0.004f, cut, Marble(Vector3.zero));
            for (int q = 1; q <= rows; q++)
                for (int j = 0; j < segs; j++)
                {
                    float a = j * Mathf.PI * 2f / segs;
                    var edge = Clip(Surface((cu * Mathf.Cos(a) + cw * Mathf.Sin(a)).normalized, -warts * 0.3f));
                    var p = edge * (q / (float)rows) * 0.97f + cut * r * 0.004f;
                    grid[q, j] = b.AddVertex(center + p, cut, Marble(p));
                }
            var below = center - cut * r;
            for (int j = 0; j < segs; j++)
            {
                int j1 = (j + 1) % segs;
                b.AddSharedTri(mid, grid[1, j], grid[1, j1], below);
                for (int q = 1; q < rows; q++)
                {
                    b.AddSharedTri(grid[q, j], grid[q + 1, j], grid[q + 1, j1], below);
                    b.AddSharedTri(grid[q, j], grid[q + 1, j1], grid[q, j1], below);
                }
            }
            // the marbling: white veins winding in from the rind, branching now and then
            var vein = new Color(0.92f, 0.89f, 0.82f);
            float vw = r * 0.065f;
            for (int k = 0, nv = rng.Next(6, 9); k < nv; k++)
            {
                float a = k * Mathf.PI * 2f / nv + Range(rng, -0.3f, 0.3f);
                var p = Clip(Surface((cu * Mathf.Cos(a) + cw * Mathf.Sin(a)).normalized, -warts * 0.3f)) * 0.9f;
                float head = a + Mathf.PI + Range(rng, -0.7f, 0.7f);
                for (int step = 0, steps = rng.Next(4, 7); step < steps; step++)
                {
                    head += Range(rng, -0.8f, 0.8f);
                    var q = p + (cu * Mathf.Cos(head) + cw * Mathf.Sin(head)) * r * Range(rng, 0.14f, 0.22f);
                    if (Vector3.Dot(q, q) > r * r * 0.85f) { head += Mathf.PI * 0.6f; continue; } // turned back by the rind
                    VeinStrip(b, center + cut * r * 0.008f, p, q, cut, vw * (1f - step * 0.1f), vein, below);
                    if (rng.NextDouble() < 0.3) // a short side vein
                    {
                        float side = head + Range(rng, 0.7f, 1.3f) * (rng.NextDouble() < 0.5 ? -1f : 1f);
                        VeinStrip(b, center + cut * r * 0.008f, q, q + (cu * Mathf.Cos(side) + cw * Mathf.Sin(side)) * r * 0.13f, cut, vw * 0.6f, vein, below);
                    }
                    p = q;
                }
            }
        }

        // A flat strip from p to q (offsets from `at`) lying on a plane of normal n
        static void VeinStrip(Builder b, Vector3 at, Vector3 p, Vector3 q, Vector3 n, float w, Color c, Vector3 below)
        {
            var across = Vector3.Cross(n, q - p).normalized * w * 0.5f;
            int i0 = b.AddVertex(at + p - across, n, c), i1 = b.AddVertex(at + p + across, n, c);
            int i2 = b.AddVertex(at + q + across * 0.8f, n, c), i3 = b.AddVertex(at + q - across * 0.8f, n, c);
            b.AddSharedTri(i0, i1, i2, below);
            b.AddSharedTri(i0, i2, i3, below);
        }

        // Prototaxites: a giant fungal trunk of the Silurian and Devonian, up to 8.8 m tall and a metre
        // thick (diameter about an eighth of the height), towering over knee-high plants. A columnar,
        // unbranched trunk, spreading a little at the foot into short root-like lobes, tapering
        // slowly to a blunt, rounded top that now and then splits into two or three short knobby
        // lobes (the "branching apex" of the Schunnemunk tree). Its skin is not bark but packed
        // tubes: coarse lengthwise fibres and ridges, broken into irregular knobbly plates and
        // fissures, pale grey-tan, mottled, with faint bands where its growth layers show. No two
        // alike: lean, girth, taper, ridges, cracks and the apex all vary.
        static void AddPrototaxites(Builder b, System.Random rng, Vector3 root, float h, Color c)
        {
            float r = h * Range(rng, 0.06f, 0.075f), a = Range(rng, 0f, Mathf.PI * 2f);
            var lean = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * Range(rng, 0.02f, 0.09f);
            var foot = root - Vector3.up * 0.01f * h;
            var top = FungalTrunk(b, rng, foot, h, r, lean, c, true);
            // the foot: short root-like lobes spreading into the ground
            AddRootFlare(b, rng, root - Vector3.up * r * 0.12f, r * 0.9f, rng.Next(3, 5), c * 0.6f);
            // the apex: sometimes split into two or three short, knobby lobes
            if (rng.NextDouble() < 0.45)
            {
                float a2 = Range(rng, 0f, Mathf.PI * 2f);
                for (int i = 0, n = rng.Next(2, 4); i < n; i++)
                {
                    float ai = a2 + i * Mathf.PI * 2f / n + Range(rng, -0.3f, 0.3f);
                    var o = new Vector3(Mathf.Cos(ai), 0f, Mathf.Sin(ai));
                    var from = top.at - Vector3.up * top.r * 1.1f + o * top.r * 0.42f;
                    FungalTrunk(b, rng, from, h * Range(rng, 0.035f, 0.06f), top.r * Range(rng, 0.62f, 0.8f), o * Range(rng, 0.4f, 0.9f), c, false);
                }
            }
        }

        // One Prototaxites trunk (or apex lobe) from `foot`, `h` tall, `r` its radius above the foot,
        // bending by `lean` (× h at the top): rings of shared vertices with their normals from the
        // surface itself, so its fibres, knobs and fissures shade as relief; closed by a dome.
        // Returns the top's centre and radius.
        static (Vector3 at, float r) FungalTrunk(Builder b, System.Random rng, Vector3 foot, float h, float r, Vector3 lean, Color c, bool main)
        {
            int sides = main ? 20 : 10, body = main ? 34 : 5, dome = main ? 4 : 3;
            int rings = body + dome;
            float ph = Range(rng, 0f, 6.3f), taper = Range(rng, 0.62f, 0.8f), twist = Range(rng, -0.2f, 0.2f);
            // the long fissures: where round the trunk, from and to what height, how deep
            int nf = main ? rng.Next(3, 6) : 0;
            var fa = new float[nf]; var f0 = new float[nf]; var f1 = new float[nf]; var fd = new float[nf];
            for (int k = 0; k < nf; k++)
            {
                fa[k] = Range(rng, 0f, Mathf.PI * 2f); f0[k] = Range(rng, 0f, 0.5f);
                f1[k] = Mathf.Min(0.97f, f0[k] + Range(rng, 0.2f, 0.55f)); fd[k] = Range(rng, 0.18f, 0.3f);
            }
            // lengthwise fibres: each side's ridge or furrow, and its shade (streaks down the trunk)
            var ridge = new float[sides]; var streak = new float[sides];
            for (int j = 0; j < sides; j++) { ridge[j] = Range(rng, -1f, 1f); streak[j] = Range(rng, 0.8f, 1.14f); }
            // knobbly plates: a few soft bulges scattered over the surface
            int nk = main ? rng.Next(7, 12) : 2;
            var ka = new float[nk]; var kt = new float[nk]; var ks = new float[nk];
            for (int k = 0; k < nk; k++) { ka[k] = Range(rng, 0f, Mathf.PI * 2f); kt[k] = Range(rng, 0.05f, 0.95f); ks[k] = Range(rng, 0.1f, 0.2f); }
            // faint bands where the growth layers show: a tone per ring, uneven
            var tone = new float[rings];
            for (int k = 0; k < rings; k++)
                tone[k] = 0.5f + 0.22f * Mathf.Sin(k * 1.9f + ph) + Range(rng, -0.18f, 0.18f);
            var pale = Color.Lerp(c, Color.white, 0.22f);
            var dark = c * 0.66f;
            float topR = r * (main ? taper : 0.7f);
            Vector3 Axis(float t) => foot + Vector3.up * h * t + lean * h * t * t
                                   + new Vector3(Mathf.Sin(ph + t * 5f), 0f, Mathf.Cos(ph * 1.3f + t * 4f)) * r * 0.14f * t;
            var P = new Vector3[rings, sides];
            var C = new Color[rings, sides];
            var centre = new Vector3[rings];
            for (int k = 0; k < rings; k++)
            {
                float t, rad;
                Vector3 ax;
                if (k < body)
                {
                    t = k / (body - 1f);
                    // spreading a little at the foot, then a slow taper
                    rad = r * Mathf.Lerp(1f, main ? taper : 0.75f, t) * (main ? 1f + 0.38f * Mathf.Exp(-t * 14f) : 1f);
                    ax = Axis(t);
                }
                else // the blunt, rounded top
                {
                    float q = (k - body + 1f) / (dome + 0.6f) * Mathf.PI * 0.5f;
                    t = 1f;
                    rad = topR * Mathf.Cos(q);
                    ax = Axis(1f) + Vector3.up * topR * 0.7f * Mathf.Sin(q);
                }
                centre[k] = ax;
                var band = Color.Lerp(dark, pale, Mathf.Clamp01(tone[k]));
                if (main && k < 3) band = Color.Lerp(band, dark * 0.7f, 0.6f - 0.2f * k); // soil-stained foot
                for (int j = 0; j < sides; j++)
                {
                    float a = j * Mathf.PI * 2f / sides + twist * t;
                    float dip = 0f;
                    for (int f = 0; f < nf; f++)
                    {
                        if (k >= body || t < f0[f] || t > f1[f]) continue;
                        float d = Mathf.Abs(Mathf.DeltaAngle(a * Mathf.Rad2Deg, fa[f] * Mathf.Rad2Deg)) * Mathf.Deg2Rad;
                        float along = Mathf.Sin((t - f0[f]) / (f1[f] - f0[f]) * Mathf.PI); // closing at both ends
                        dip = Mathf.Max(dip, fd[f] * along * Mathf.Clamp01(1f - d / 0.4f));
                    }
                    float bulge = 0f;
                    for (int q = 0; q < nk; q++)
                    {
                        float d = Mathf.Abs(Mathf.DeltaAngle(a * Mathf.Rad2Deg, ka[q] * Mathf.Rad2Deg)) * Mathf.Deg2Rad;
                        float dt = (t - kt[q]) * h / r; // in trunk radii
                        bulge += ks[q] * Mathf.Exp(-(d * d) / 0.18f - dt * dt / 1.6f);
                    }
                    // fibres: ridges and furrows running lengthwise, wavering a little up the trunk
                    float fibre = k < body ? 0.07f * ridge[j] + 0.035f * Mathf.Sin(t * 31f + j * 2.1f + ph) : 0f;
                    float rr = rad * (1f - dip + fibre + bulge) * (k < rings - 1 ? Range(rng, 0.98f, 1.02f) : 1f);
                    P[k, j] = ax + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * rr;
                    C[k, j] = Color.Lerp(band * streak[j] * (1f + 2.2f * fibre + 1.1f * bulge), dark * 0.35f, Mathf.Clamp01(dip * 5f)) * Range(rng, 0.96f, 1.04f);
                }
            }
            var idx = new int[rings, sides];
            for (int k = 0; k < rings; k++)
                for (int j = 0; j < sides; j++)
                {
                    var around = P[k, (j + 1) % sides] - P[k, (j + sides - 1) % sides];
                    var upward = P[Mathf.Min(k + 1, rings - 1), j] - P[Mathf.Max(k - 1, 0), j];
                    var n = Vector3.Cross(upward, around).normalized;
                    if (Vector3.Dot(n, P[k, j] - centre[k]) < 0f) n = -n;
                    idx[k, j] = b.AddVertex(P[k, j], n, C[k, j]);
                }
            for (int k = 0; k < rings - 1; k++)
                for (int j = 0; j < sides; j++)
                {
                    int j1 = (j + 1) % sides;
                    var inside = (centre[k] + centre[k + 1]) * 0.5f;
                    b.AddSharedTri(idx[k, j], idx[k, j1], idx[k + 1, j1], inside);
                    b.AddSharedTri(idx[k, j], idx[k + 1, j1], idx[k + 1, j], inside);
                }
            var apex = b.AddVertex(centre[rings - 1] + Vector3.up * topR * 0.04f, Vector3.up, Color.Lerp(pale, c, 0.4f));
            for (int j = 0; j < sides; j++)
                b.AddSharedTri(idx[rings - 1, j], idx[rings - 1, (j + 1) % sides], apex, centre[rings - 1] - Vector3.up * topR);
            return (Axis(1f), topR);
        }

        // ---- Water plants ----

        // Padina, Udotea and the phylloid fans: rounded, gently cupped fans on short stalks, wavy at
        // the edge and faintly banded in rings (AddBlade, UnderFloraForms.cs)
        static void AddFans(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            for (int i = rng.Next(3, 6); i > 0; i--)
            {
                var foot = root + Jitter(rng, s * 0.5f);
                float face = Range(rng, 0f, 6.3f);
                var fwd = new Vector3(Mathf.Cos(face), 0f, Mathf.Sin(face));
                var hub = foot + (Vector3.up + fwd * Range(rng, -0.3f, 0.3f)) * s * Range(rng, 0.08f, 0.15f);
                AddLimb(b, foot, hub, s * 0.025f, s * 0.02f, c * 0.75f);
                float r = s * Range(rng, 0.4f, 0.65f), spread = Mathf.Tan(Range(rng, 0.8f, 1.2f)), ph = Range(rng, 0f, 6.3f);
                var dir = (Vector3.up + fwd * Range(rng, -0.35f, 0.35f) + Random3(rng) * 0.12f).normalized;
                var spine = Spine(rng, hub, dir, r, 7, fwd * Range(rng, -0.5f, 0.5f), 0.1f);
                var half = Halves(spine, Vector3.Cross(Vector3.up, fwd), Range(rng, -0.3f, 0.3f), t =>
                    r * Mathf.Max(0.03f, Mathf.Min(t * spread, Mathf.Sqrt(Mathf.Max(0f, 1f - t * t)))) * (1f + 0.08f * Mathf.Sin(ph + t * 9f)));
                var col = Shade(rng, c, 0.08f);
                AddBlade(b, spine, half, col * 0.8f, col * 1.08f, BladeUnder, 7, 0.18f, 2.5f, -0.45f, ph, bands: true);
            }
        }

        // Padina, peacock's tail: a tuft of thin, cupped fans splaying out from a small holdfast, each
        // a funnel opened out into a fan and split from the rim into two to four lobes, olive to
        // yellow-brown with concentric bands of white lime and fine hairs, its outer edge rolled in
        static void AddPadina(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var up = Vector3.up;
            var pale = Color.Lerp(c, Lime, 0.65f);  // the chalky bands
            var hair = Color.Lerp(c, c * 0.55f, 0.6f); // the darker rows of hairs between them
            var rim = Color.Lerp(c, Color.white, 0.35f);
            AddBlob(b, rng, root + up * 0.015f * s, s * 0.07f, 0.6f, 0, c * 0.55f); // holdfast
            float[] rowT = { 0.08f, 0.25f, 0.42f, 0.58f, 0.74f, 0.89f, 1f };
            int rows = rowT.Length;
            float spin = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0, n = rng.Next(3, 6); i < n; i++)
            {
                float face = spin + i * Mathf.PI * 2f / n + Range(rng, -0.4f, 0.4f);
                var outward = new Vector3(Mathf.Cos(face), 0f, Mathf.Sin(face));
                var hub = root + outward * s * (i == 0 ? 0f : Range(rng, 0.04f, 0.09f)) + up * s * Range(rng, 0.05f, 0.12f);
                AddLimb(b, root, hub, s * 0.018f, s * 0.014f, c * 0.65f);
                // the fan's plane: up its middle (leaning out from the tuft) and across; its hollow faces `cupTo`
                float lean = i == 0 ? Range(rng, 0f, 0.2f) : Range(rng, 0.6f, 1.05f); // one standing up in the middle, the rest opening out like petals
                var axis = (up * Mathf.Cos(lean) + outward * Mathf.Sin(lean)).normalized;
                var side = Vector3.Cross(up, outward).normalized;
                var cupTo = Vector3.Cross(axis, side).normalized; // (up and in: the hollow faces the light)
                                float R = s * Range(rng, 0.38f, 0.6f) * (i == 0 ? 1.15f : 1f), span = Range(rng, 1.4f, 2.1f), cup = Range(rng, 0.12f, 0.3f);
                int lobes = rng.Next(2, 5), cols = lobes >= 3 ? 3 : 4;
                var cuts = new float[lobes + 1];
                for (int l = 0; l <= lobes; l++)
                    cuts[l] = -span * 0.5f + span * l / lobes + (l > 0 && l < lobes ? Range(rng, -0.12f, 0.12f) : 0f);
                var shade = Shade(rng, Color.white, 0.08f);
                for (int l = 0; l < lobes; l++)
                {
                    float lr = R * Range(rng, 0.82f, 1.05f), wob = Range(rng, 0f, 6.3f);
                    var P = new Vector3[rows, cols];
                    var C = new Color[rows];
                    for (int k = 0; k < rows; k++)
                    {
                        float t = rowT[k];
                        float gap = 0.045f * Mathf.Clamp01((t - 0.45f) / 0.55f); // the splits open toward the rim
                        float fa = cuts[l] + (l > 0 ? gap : 0f), fb = cuts[l + 1] - (l < lobes - 1 ? gap : 0f);
                        bool edge = k == rows - 1;
                        C[k] = (edge ? rim : k % 2 == 1 ? pale : k > 1 && k % 4 == 2 ? hair : c) * shade;
                        for (int j = 0; j < cols; j++)
                        {
                            float u = j / (cols - 1f), f = Mathf.Lerp(fa, fb, u);
                            var radial = axis * Mathf.Cos(f) + side * Mathf.Sin(f);
                            // each lobe's end rounded, its margin a little wavy
                            float rr = lr * Mathf.Min(t, 0.93f) * (1f - 0.12f * (2f * u - 1f) * (2f * u - 1f) * t) * (1f + 0.05f * Mathf.Sin(wob + f * 7f));
                            float across = f / (span * 0.5f);
                            var p = hub + radial * rr + cupTo * cup * rr * across * across; // curling forward at the sides: a funnel opened out
                            if (edge) p += cupTo * R * 0.07f - radial * R * 0.02f; // the rolled-in rim
                            P[k, j] = p;
                        }
                    }
                    var front = new int[rows, cols];
                    var back = new int[rows, cols];
                    for (int k = 0; k < rows; k++)
                        for (int j = 0; j < cols; j++)
                        {
                            var nn = Vector3.Cross(P[Mathf.Min(k + 1, rows - 1), j] - P[Mathf.Max(k - 1, 0), j],
                                                   P[k, Mathf.Min(j + 1, cols - 1)] - P[k, Mathf.Max(j - 1, 0)]);
                            nn = nn.sqrMagnitude > 1e-18f ? nn.normalized : cupTo;
                            if (Vector3.Dot(nn, cupTo) < 0f) nn = -nn;
                            front[k, j] = b.AddVertex(P[k, j], nn, C[k]);
                            back[k, j] = b.AddVertex(P[k, j], -nn, C[k] * 0.9f);
                        }
                    for (int k = 0; k < rows - 1; k++)
                        for (int j = 0; j < cols - 1; j++)
                        {
                            var mid = (P[k, j] + P[k + 1, j + 1]) * 0.5f;
                            b.AddSharedTri(front[k, j], front[k, j + 1], front[k + 1, j + 1], mid - cupTo);
                            b.AddSharedTri(front[k, j], front[k + 1, j + 1], front[k + 1, j], mid - cupTo);
                            b.AddSharedTri(back[k, j], back[k, j + 1], back[k + 1, j + 1], mid + cupTo);
                            b.AddSharedTri(back[k, j], back[k + 1, j + 1], back[k + 1, j], mid + cupTo);
                        }
                }
            }
        }

        // Bubble algae and marimo: glossy round balls. `elongate` builds upright, ridged, sac-like
        // fronds instead (AddAlgalSacs) - a real bladder-like frond with lengthwise striations
        // doesn't read as a wet, round bubble, however much a plain blob is stretched.
        static void AddBubbles(Builder b, System.Random rng, Vector3 root, float s, Color c, bool elongate = false)
        {
            if (elongate) { AddAlgalSacs(b, rng, root, s, c); return; }
            for (int i = rng.Next(4, 9); i > 0; i--)
            {
                float r = s * Range(rng, 0.15f, 0.35f);
                var at = root + Jitter(rng, s * 0.8f) + Vector3.up * r * 0.8f;
                AddBlob(b, rng, at, r, 1f, 0, Shade(rng, c, 0.06f));
                AddGem(b, at + new Vector3(-0.35f, 0.6f, 0.35f) * r, Vector3.one * r * 0.18f, Color.Lerp(c, Color.white, 0.7f), Vector3.up); // glint
            }
        }

        // Thalassocystis: a cluster of upright, bladder-like fronds, narrow at the foot, bulging
        // through the middle and tapering to a rounded tip, each ridge (DenLathe's per-segment
        // jitter, held nearly constant up the whole height) running the frond's full length - the
        // "fine lengthwise striations" the fossil is described by, not a smooth round ball.
        static void AddAlgalSacs(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var dark = Shade(rng, c * 0.75f, 0.05f);
            var light = Shade(rng, Color.Lerp(c, Color.white, 0.25f), 0.05f);
            for (int i = rng.Next(3, 6); i > 0; i--)
            {
                var foot = root + Jitter(rng, s * 0.7f);
                float h = s * Range(rng, 1.4f, 2.1f), r = s * Range(rng, 0.22f, 0.32f);
                var profile = new (float r, float y, Color c)[]
                {
                    (0f,        0f,        dark),
                    (r * 0.5f,  h * 0.08f, dark),
                    (r * 0.88f, h * 0.32f, c),
                    (r,         h * 0.58f, c),
                    (r * 0.82f, h * 0.8f,  light),
                    (r * 0.4f,  h * 0.94f, light),
                    (0f,        h,         light),
                };
                DenLathe(b, rng, foot, profile, rng.Next(9, 12), Range(rng, 0.16f, 0.24f));
            }
        }

        // Feather algae (Caulerpa, Bryopsis) and the feathery water plants. The algae: soft, curving
        // plumes rising from a creeping runner, each a midrib set with two rows of fine, flat pinnules,
        // longest low down and shortest at the tip. The flowering ones (Cabomba, bladderwort, water
        // crowfoot): sinuous stems with pairs of finely divided, fan-like leaves at each node.
        static void AddFeathers(Builder b, System.Random rng, Vector3 root, float s, Color c, bool flowering)
        {
            if (flowering) { AddFeatheryStems(b, rng, root, s, c); return; }
            float a = Range(rng, 0f, Mathf.PI * 2f);
            var run = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
            var runner = Spine(rng, root - run * s * 0.35f, run, s * 0.75f, 6, Vector3.Cross(Vector3.up, run) * Range(rng, -0.8f, 0.8f), 0.2f);
            for (int k = 0; k < runner.Length; k++) runner[k].y = root.y + 0.008f * s; // creeping along the bed
            AddBlade(b, runner, Halves(runner, Vector3.Cross(Vector3.up, run), 0f, t => 0.012f * s), c * 0.7f, c * 0.8f, BladeUnder, 2);
            for (int i = 0, n = rng.Next(4, 7); i < n; i++)
            {
                var foot = runner[Mathf.Clamp(Mathf.RoundToInt((i + Range(rng, 0.2f, 0.8f)) / n * (runner.Length - 1)), 0, runner.Length - 1)];
                var dir = (Vector3.up + Random3(rng) * 0.35f).normalized;
                float len = s * Range(rng, 0.5f, 0.85f);
                var spine = Spine(rng, foot, dir, len, 6, new Vector3(Range(rng, -0.6f, 0.6f), 0f, Range(rng, -0.6f, 0.6f)), 0.3f);
                var face = Quaternion.AngleAxis(Range(rng, 0f, 360f), Vector3.up) * Vector3.right;
                var half = Halves(spine, face, Range(rng, -0.6f, 0.6f), t => 0.012f * s * (1f - 0.5f * t));
                var col = Shade(rng, c, 0.06f);
                AddBlade(b, spine, half, col * 0.75f, col, BladeUnder, 3);
                const int m = 12; // pinnules a side
                for (int k = 1; k <= m; k++)
                {
                    float t = k / (m + 1f), fk = t * (spine.Length - 1);
                    int k0 = Mathf.Min((int)fk, spine.Length - 2);
                    var at  = Vector3.Lerp(spine[k0], spine[k0 + 1], fk - k0);
                    var tan = (spine[k0 + 1] - spine[k0]).normalized;
                    var ac  = half[k0].normalized;
                    var nrm = Vector3.Cross(tan, ac);
                    float plen = len * 0.28f * (1f - 0.7f * t) * Range(rng, 0.85f, 1.1f), w = 0.018f * s * (1f - 0.4f * t);
                    for (int sgn = -1; sgn <= 1; sgn += 2)
                    {
                        var d = (ac * sgn + tan * 0.7f).normalized;
                        var ps = Spine(rng, at, d, plen, 2, tan * 0.6f, 0.2f);
                        AddBlade(b, ps, Halves(ps, Vector3.Cross(nrm, d), 0f, u => w * (1f - 0.85f * u)), col * Mathf.Lerp(0.85f, 1.05f, t), col * 1.12f, BladeUnder, 2);
                    }
                }
            }
        }

        static void AddFeatheryStems(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            for (int i = rng.Next(2, 5); i > 0; i--)
            {
                var foot = root + Jitter(rng, s * 0.25f);
                var spine = Spine(rng, foot, Vector3.up + Random3(rng) * 0.25f, s * Range(rng, 0.7f, 1f), 7, Random3(rng) * 0.8f, 0.4f);
                var pts = new List<Vector3>(spine);
                var radii = new List<float>();
                foreach (var _ in spine) radii.Add(0.008f * s);
                var col = Shade(rng, c, 0.06f);
                SmoothTube(b, pts, radii, Gradient(col * 0.7f, col * 0.9f, pts.Count), false, 5);
                for (int k = 1; k < spine.Length; k++) // a pair of leaves at each node, each pair turned a quarter from the last
                {
                    var tan = (spine[k] - spine[k - 1]).normalized;
                    var u = Vector3.Cross(tan, Vector3.right).normalized;
                    u = Quaternion.AngleAxis(k * 90f + Range(rng, -15f, 15f), tan) * u;
                    float size = s * Range(rng, 0.13f, 0.17f) * (1f - 0.4f * k / spine.Length);
                    for (int sgn = -1; sgn <= 1; sgn += 2)
                    {
                        var d = (u * sgn + tan * 0.35f).normalized;
                        var nrm = Vector3.Cross(d, Vector3.Cross(tan, d)).normalized;
                        for (int f = 0; f < 4; f++) // the leaf's fine divisions, fanning out
                        {
                            var fd = Quaternion.AngleAxis(Mathf.Lerp(-45f, 45f, f / 3f) + Range(rng, -8f, 8f), nrm) * d;
                            var ps = Spine(rng, spine[k], fd, size * Range(rng, 0.8f, 1.1f), 2, tan * 0.8f, 0.4f);
                            AddBlade(b, ps, Halves(ps, Vector3.Cross(nrm, fd), 0f, t => 0.011f * s * (1f - 0.7f * t)), col * 0.95f, col * 1.12f, BladeUnder, 2);
                        }
                    }
                }
            }
        }

        // Sea grapes, Neptune's necklace and the bead-chain dasyclads. Sea grapes: curving upright
        // branches from a creeping runner, hung all round with glossy beads on tiny stalks, crowded at
        // the top. Neptune's necklace: drooping, forking chains of swollen, olive beads pinched at the
        // joints. The rest (Mizzia, Cymopolia...): forking chains of limy beads, rising.
        static void AddGrapes(Builder b, System.Random rng, Vector3 root, float s, Color c, string id)
        {
            if (id == "caulerpa_racemosa")
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var run = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var runner = Spine(rng, root - run * s * 0.35f, run, s * 0.7f, 5, Vector3.Cross(Vector3.up, run) * Range(rng, -0.8f, 0.8f), 0.2f);
                for (int k = 0; k < runner.Length; k++) runner[k].y = root.y + 0.01f * s;
                AddStem(b, runner, 0.012f * s, 0.012f * s, c * 0.7f, c * 0.75f);
                for (int i = 1; i < runner.Length; i++)
                {
                    var stem = Spine(rng, runner[i], Vector3.up + Random3(rng) * 0.3f, s * Range(rng, 0.35f, 0.6f), 4, Random3(rng) * 0.5f, 0.3f);
                    AddStem(b, stem, 0.01f * s, 0.008f * s, c * 0.75f, c * 0.85f);
                    for (int k = 0, n = rng.Next(8, 12); k < n; k++) // the grapes, spiralling up the branch
                    {
                        float t = Mathf.Lerp(0.25f, 1f, k / (n - 1f)), fk = t * (stem.Length - 1);
                        int k0 = Mathf.Min((int)fk, stem.Length - 2);
                        var at = Vector3.Lerp(stem[k0], stem[k0 + 1], fk - k0);
                        var tan = (stem[k0 + 1] - stem[k0]).normalized;
                        var d = Quaternion.AngleAxis(k * 137.5f, tan) * Vector3.Cross(tan, Vector3.right).normalized;
                        float r = s * Range(rng, 0.035f, 0.05f);
                        Bead(b, at + (d * 1.4f + tan * 0.5f).normalized * r * 1.5f, Vector3.one * r, Shade(rng, c * 1.1f, 0.06f), d, 1);
                    }
                }
                return;
            }
            bool necklace = id == "hormosira";
            for (int i = rng.Next(3, 6); i > 0; i--)
            {
                var dir = (Vector3.up + Random3(rng) * (necklace ? 0.6f : 0.4f)).normalized;
                int budget = rng.Next(9, 14);
                AddBeadChain(b, rng, root + Jitter(rng, s * 0.2f), dir, s * Range(rng, 0.04f, 0.055f), 0, ref budget, necklace, c);
            }
        }

        static void AddBeadChain(Builder b, System.Random rng, Vector3 at, Vector3 dir, float r, int k, ref int budget, bool necklace, Color c)
        {
            for (; budget > 0 && k < 10; k++)
            {
                budget--;
                float len = r * (necklace ? 1.5f : 1.15f);
                var col = necklace ? Shade(rng, c, 0.06f) : Color.Lerp(Color.Lerp(c, Lime, 0.4f), c * 1.05f, Mathf.Clamp01(k / 3f)) * Range(rng, 0.94f, 1.06f);
                Bead(b, at + dir * len, new Vector3(r, len, r), col, dir, 1);
                at += dir * len * 1.9f;
                if (k > 0 && rng.NextDouble() < 0.3) // forks
                {
                    var axis = Vector3.Cross(dir, Random3(rng)).normalized;
                    float sp = Range(rng, 20f, 35f);
                    AddBeadChain(b, rng, at, Quaternion.AngleAxis(sp, axis) * dir, r * 0.95f, k + 1, ref budget, necklace, c);
                    dir = Quaternion.AngleAxis(-sp, axis) * dir;
                }
                // stiff enough to stand (Neptune's necklace droops by its pose, PlantLooks.cs)
                dir = (dir + Random3(rng) * 0.2f + (necklace ? Vector3.up * 0.1f : Vector3.up * 0.08f)).normalized;
                r *= Range(rng, 0.92f, 1.02f);
            }
        }

        // Strap kelps, wakame and the ribbon-like fossils: long blades from a holdfast, each a short
        // stipe widening into a strap with a midrib and frilly, wavy margins, twisting as it rises and
        // tapering to a ragged tip (AddBlade, UnderFloraForms.cs)
        static void AddRibbons(Builder b, System.Random rng, Vector3 root, float h, Color c)
        {
            Bead(b, root + Vector3.up * 0.01f * h, new Vector3(0.07f, 0.035f, 0.07f) * h, c * 0.55f, Vector3.up, 1); // holdfast
            for (int i = rng.Next(3, 6); i > 0; i--)
            {
                float a = Range(rng, 0f, 6.3f);
                var outward = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var dir = (Vector3.up + outward * Range(rng, 0.1f, 0.45f)).normalized;
                float len = h * Range(rng, 0.75f, 1.1f), wid = h * Range(rng, 0.045f, 0.07f), ph = Range(rng, 0f, 6.3f);
                var spine = Spine(rng, root, dir, len, 12, outward * Range(rng, 0.3f, 0.9f) + Random3(rng) * 0.4f, 0.6f);
                var half = Halves(spine, Vector3.Cross(Vector3.up, outward), Range(rng, -2.5f, 2.5f), t =>
                    wid * Mathf.Lerp(0.2f, 1f, Mathf.SmoothStep(0f, 1f, (t - 0.06f) / 0.16f))
                        * Mathf.Pow(Mathf.Min(1f, (1f - t) / 0.35f), 0.7f) * (1f + 0.12f * Mathf.Sin(ph + t * 13f)));
                var col = Shade(rng, c, 0.08f);
                AddBlade(b, spine, half, col * 0.7f, col * 1.05f, BladeUnder, 5, 0.5f, 6f, 0.3f, ph);
            }
        }

        // Hornwort, milfoil, waterweed and dasyclads: gently curving upright stems ringed with whorls of
        // narrow leaves angled upward, the whorls shorter and crowded toward the tip
        static void AddWhorls(Builder b, System.Random rng, Vector3 root, float h, Color c)
        {
            for (int i = rng.Next(3, 6); i > 0; i--)
            {
                var foot = root + Jitter(rng, h * 0.25f);
                var spine = Spine(rng, foot, Vector3.up + Random3(rng) * 0.15f, h * Range(rng, 0.8f, 1.05f), 8, Random3(rng) * 0.5f, 0.3f);
                var col = Shade(rng, c, 0.06f);
                var radii = new List<float>();
                foreach (var _ in spine) radii.Add(h * 0.009f);
                SmoothTube(b, new List<Vector3>(spine), radii, Gradient(col * 0.75f, col * 0.9f, spine.Length), false, 5);
                for (int k = 1; k < spine.Length; k++)
                {
                    var tan = (spine[k] - spine[k - 1]).normalized;
                    var u = Vector3.Cross(tan, Vector3.right).normalized;
                    float t = k / (spine.Length - 1f), len = h * Range(rng, 0.13f, 0.17f) * (1f - 0.5f * t);
                    for (int w = 0; w < 5; w++)
                    {
                        var radial = Quaternion.AngleAxis(w * 72f + k * 36f + Range(rng, -12f, 12f), tan) * u;
                        var d = (radial + tan * Range(rng, 0.35f, 0.7f)).normalized;
                        var ps = Spine(rng, spine[k], d, len, 2, tan * 0.9f, 0.3f);
                        AddBlade(b, ps, Halves(ps, Vector3.Cross(tan, radial), 0f, x => h * 0.02f * Mathf.Sin(Mathf.PI * (0.2f + 0.8f * x))),
                                 col * 0.9f, col * 1.12f, BladeUnder, 3);
                    }
                }
            }
        }

        // Lotus: long stalks reaching up to round leaves, and taller ones holding flowers and buds
        // above them (PlantFlowers.LotusFlower, LotusBud)
        static void AddLotus(Builder b, System.Random rng, Vector3 root, float h, Color c)
        {
            float tallest = 0f;
            for (int i = rng.Next(3, 5); i > 0; i--)
            {
                var foot = root + Jitter(rng, h * 0.15f);
                var top  = foot + new Vector3(Range(rng, -0.15f, 0.15f), Range(rng, 0.6f, 1f), Range(rng, -0.15f, 0.15f)) * h;
                AddLimb(b, foot, top, h * 0.012f, h * 0.01f, c * 0.75f);
                float r = h * Range(rng, 0.14f, 0.22f);
                AddBlob(b, rng, top, r, 0.1f, 0, Shade(rng, c, 0.06f));
                tallest = Mathf.Max(tallest, top.y - root.y);
            }
            for (int i = rng.NextDouble() < 0.8 ? rng.Next(1, 3) : 0; i > 0; i--)
            {
                var foot = root + Jitter(rng, h * 0.12f);
                var top  = foot + new Vector3(Range(rng, -0.08f, 0.08f) * h, tallest + Range(rng, 0.12f, 0.25f) * h, Range(rng, -0.08f, 0.08f) * h);
                AddLimb(b, foot, top, h * 0.01f, h * 0.008f, c * 0.75f);
                if (rng.NextDouble() < 0.7) LotusFlower(b, rng, top, h * Range(rng, 0.12f, 0.16f));
                else LotusBud(b, rng, top, h * Range(rng, 0.09f, 0.12f));
            }
        }

        // Microbial mats: flat, layered, bubbly patches
        static void AddMats(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            for (int i = rng.Next(3, 6); i > 0; i--)
                AddBlob(b, rng, root + Jitter(rng, s * 0.8f) + Vector3.up * 0.003f * s, s * Range(rng, 0.35f, 0.6f), 0.12f, 0, Shade(rng, c, 0.1f));
            for (int i = rng.Next(3, 7); i > 0; i--) // oxygen bubbles
                AddGem(b, root + Jitter(rng, s) + Vector3.up * s * 0.06f, Vector3.one * s * 0.03f, Color.Lerp(c, Color.white, 0.6f), Vector3.up);
        }

        // The calcified, jointed algae (Corallina, Amphiroa, Gymnocodium...): from one holdfast, many
        // branching chains of small stony segments, chalky white low down (AddCoinChain, UnderFloraForms.cs)
        static void AddCoinChains(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            Bead(b, root + Vector3.up * 0.008f * s, new Vector3(0.05f, 0.025f, 0.05f) * s, Color.Lerp(c, Lime, 0.5f) * 0.65f, Vector3.up, 1); // holdfast
            int chains = fineDetail ? rng.Next(7, 11) : rng.Next(5, 8);
            float spin = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < chains; i++)
            {
                float a = spin + (i + Range(rng, -0.3f, 0.3f)) * Mathf.PI * 2f / chains;
                var outward = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
                var dir = (Vector3.up + outward * Range(rng, 0.2f, 1f)).normalized;
                var across = Quaternion.AngleAxis(Range(rng, -60f, 60f), dir) * Vector3.Cross(Vector3.up, outward);
                int budget = fineDetail ? rng.Next(11, 16) : rng.Next(8, 13);
                float r0 = fineDetail ? Range(rng, 0.022f, 0.035f) : Range(rng, 0.035f, 0.05f);
                AddCoinChain(b, rng, root + Vector3.up * 0.01f * s, dir, across, s * r0, 0, ref budget, c);
            }
        }

        // Codium ("dead man's fingers") and the tubular calcareous algae (Issinella...): a tuft of
        // round, spongy fingers fanning out from one holdfast, bending upward as they grow and
        // forking once or twice, with blunt, slightly swollen tips. Each finger is a chain of short
        // tubes, so it curves instead of kinking.
        static void AddFingers(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            int n = rng.Next(4, 7);
            float spin = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < n; i++)
            {
                float a = spin + i * Mathf.PI * 2f / n + Range(rng, -0.35f, 0.35f);
                var outward = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
                var dir = (outward * Range(rng, 0.45f, 0.9f) + Vector3.up).normalized;
                AddFinger(b, rng, root + outward * s * 0.03f, dir, s * Range(rng, 0.3f, 0.45f), s * Range(rng, 0.04f, 0.055f), 0, Shade(rng, c, 0.05f));
            }
        }

        static void AddFinger(Builder b, System.Random rng, Vector3 from, Vector3 dir, float length, float r, int depth, Color c)
        {
            // the finger's axis: eight short steps curling upward, a little to one side, as one
            // smooth tube (shared rings, so the bends have no seams)
            const int segs = 8;
            var side = Vector3.Cross(dir, Vector3.up);
            side = side.sqrMagnitude > 1e-6f ? side.normalized : Vector3.right;
            float bend = Range(rng, -0.2f, 0.2f);
            bool fork = depth == 0 ? rng.NextDouble() < 0.8 : depth == 1 && rng.NextDouble() < 0.35;
            var pts = new List<Vector3> { from };
            var radii = new List<float> { r };
            var p = from;
            for (int k = 1; k <= segs; k++)
            {
                dir = (dir + (Vector3.up * 0.22f + side * bend) * (3f / segs)).normalized;
                p += dir * length / segs;
                float t = k / (float)segs;
                float rk = r * (1f - 0.09f * t);
                if (!fork) rk *= 1f + 0.22f * Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.6f, 1f, t)); // the blunt, swollen tip
                pts.Add(p);
                radii.Add(rk);
            }
            var foot = c * (depth == 0 ? 0.85f : 1f); // darker by the holdfast
            SmoothTube(b, pts, radii, Gradient(foot, c * (fork ? 1f : 1.05f), pts.Count), !fork);
            if (!fork) return;
            r *= 0.91f;
            // forks in two, the branches spreading in a random plane round the finger
            var across = Quaternion.AngleAxis(Range(rng, 0f, 360f), dir) * side;
            float spread = Range(rng, 22f, 34f);
            for (int k = -1; k <= 1; k += 2)
            {
                var d = Quaternion.AngleAxis(k * spread, across) * dir;
                AddFinger(b, rng, p, d, length * Range(rng, 0.6f, 0.8f), r, depth + 1, Shade(rng, c, 0.03f));
            }
            SmoothBall(b, p, r * 1.08f, c); // fills the crotch
        }

        // Issinella and the like: a bundle of many slender, thin-walled lime tubes (the fossils are
        // tubes a few tenths of a millimetre wide, seen in thin sections), rising together from one
        // spot and fanning out a little, most straight or gently curved, some forking once in two.
        // Incomplete cross-walls split each tube into short cells: faint bands and slight swellings
        // along it. The tips are blunt, a little clubbed.
        static void AddCalcTubes(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            int n = rng.Next(12, 19);
            for (int i = 0; i < n; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                float lean = Mathf.Sqrt((float)rng.NextDouble()) * 0.6f; // most near the middle stand upright
                var outward = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
                var dir = (Vector3.up + outward * lean).normalized;
                var from = root + outward * s * Range(rng, 0f, 0.06f);
                AddCalcTube(b, rng, from, dir, s * Range(rng, 0.3f, 0.55f), s * Range(rng, 0.016f, 0.022f), true, Shade(rng, c, 0.06f));
            }
        }

        static void AddCalcTube(Builder b, System.Random rng, Vector3 from, Vector3 dir, float length, float r, bool mayFork, Color c)
        {
            const int rows = 12;
            var side = Vector3.Cross(dir, Vector3.up);
            side = side.sqrMagnitude > 1e-6f ? side.normalized : Vector3.right;
            float bend = Range(rng, -0.12f, 0.12f);
            bool fork = mayFork && rng.NextDouble() < 0.35;
            int end = fork ? Mathf.RoundToInt(rows * Range(rng, 0.45f, 0.7f)) : rows;
            var pts = new List<Vector3>();
            var radii = new List<float>();
            var cols = new List<Color>();
            var p = from;
            for (int k = 0; k <= end; k++)
            {
                if (k > 0)
                {
                    dir = (dir + side * bend / rows).normalized;
                    p += dir * length / rows;
                }
                float t = k / (float)rows;
                bool septum = k % 2 == 0 && k > 0 && k < rows;
                float rk = r * (septum ? 1.07f : 1f) * (1f + 0.25f * Mathf.InverseLerp(0.8f, 1f, t)); // septa; the clubbed tip
                pts.Add(p);
                radii.Add(rk);
                cols.Add(c * (septum ? 0.86f : 1f) * Mathf.Lerp(0.85f, 1.05f, t)); // darker by the base
            }
            SmoothTube(b, pts, radii, cols.ToArray(), !fork, 8);
            if (!fork) return;
            var across = Quaternion.AngleAxis(Range(rng, 0f, 360f), dir) * side;
            float spread = Range(rng, 14f, 24f);
            float rest = length * (1f - end / (float)rows) * Range(rng, 0.9f, 1.15f);
            for (int k = -1; k <= 1; k += 2)
                AddCalcTube(b, rng, p, Quaternion.AngleAxis(k * spread, across) * dir, rest, r * 0.92f, false, c);
            SmoothBall(b, p, r * 1.15f, c, 1); // the fork
        }

        static Color[] Gradient(Color c0, Color c1, int n)
        {
            var cols = new Color[n];
            for (int k = 0; k < n; k++) cols[k] = Color.Lerp(c0, c1, k / Mathf.Max(1f, n - 1f));
            return cols;
        }

        // A round tube along `pts` (radius `radii` at each), its rings sharing vertices and turned
        // along the curve without twisting, so it bends smoothly; coloured `cols` ring by ring,
        // with a rounded end at the last point if `cap`; `ribs` > 0 fluting it into `ribCount` ribs
        // standing out by that share of the radius (cacti)
        static void SmoothTube(Builder b, List<Vector3> pts, List<float> radii, Color[] cols, bool cap, int sides = 12, float ribs = 0f, int ribCount = 0)
        {
            float Rib(float a) => 1f + ribs * Mathf.Cos(ribCount * a);
            Vector3 RibNormal(Vector3 d, Vector3 around, float a) => ribs <= 0f ? d : (d + around * (ribs * ribCount * Mathf.Sin(ribCount * a) / Rib(a))).normalized;
            const int capRings = 3;
            int n = pts.Count;
            if (n < 2) return;
            int rows = n + (cap ? capRings : 0);
            var ring = new int[rows + 1, sides];
            var center = new Vector3[rows + 1];
            Vector3 u = Vector3.zero, tangent = Vector3.up;
            for (int k = 0; k < n; k++)
            {
                tangent = (pts[Mathf.Min(k + 1, n - 1)] - pts[Mathf.Max(k - 1, 0)]).normalized;
                u = k == 0 ? Vector3.Cross(tangent, Mathf.Abs(tangent.y) < 0.99f ? Vector3.up : Vector3.right).normalized
                           : (u - tangent * Vector3.Dot(u, tangent)).normalized; // carried along, so the rings don't twist
                var v = Vector3.Cross(tangent, u);
                var col = cols[k];
                for (int i = 0; i < sides; i++)
                {
                    float a = Mathf.PI * 2f * i / sides;
                    var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                    var around = v * Mathf.Cos(a) - u * Mathf.Sin(a);
                    ring[k, i] = b.AddVertex(pts[k] + d * radii[k] * Rib(a), RibNormal(d, around, a), col);
                }
                center[k] = pts[k];
            }
            if (cap)
            {
                // a dome: rings closing in over the last point, then its tip
                var end = pts[n - 1];
                float rEnd = radii[n - 1];
                var v = Vector3.Cross(tangent, u);
                for (int j = 1; j <= capRings; j++)
                {
                    float phi = j / (capRings + 1f) * Mathf.PI * 0.5f;
                    var at = end + tangent * rEnd * Mathf.Sin(phi);
                    for (int i = 0; i < sides; i++)
                    {
                        float a = Mathf.PI * 2f * i / sides;
                        var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                        float rib = 1f + (Rib(a) - 1f) * Mathf.Cos(phi);
                        ring[n - 1 + j, i] = b.AddVertex(at + d * rEnd * rib * Mathf.Cos(phi), (d * Mathf.Cos(phi) + tangent * Mathf.Sin(phi)).normalized, cols[n - 1]);
                    }
                    center[n - 1 + j] = end;
                }
                int tip = b.AddVertex(end + tangent * rEnd, tangent, cols[n - 1]);
                int last = n - 1 + capRings;
                for (int i = 0; i < sides; i++) b.AddSharedTri(ring[last, i], ring[last, (i + 1) % sides], tip, end);
            }
            int top = cap ? n - 1 + capRings : n - 1;
            for (int k = 0; k < top; k++)
            {
                var inside = (center[k] + center[k + 1]) * 0.5f;
                for (int i = 0; i < sides; i++)
                {
                    int j = (i + 1) % sides;
                    b.AddSharedTri(ring[k, i], ring[k, j], ring[k + 1, j], inside);
                    b.AddSharedTri(ring[k, i], ring[k + 1, j], ring[k + 1, i], inside);
                }
            }
        }

        // A smooth, even ball (no lumps): where tubes meet
        static void SmoothBall(Builder b, Vector3 center, float radius, Color c, int detail = 2)
        {
            var (dirs, faces) = Icosphere(detail);
            var idx = new int[dirs.Length];
            for (int i = 0; i < dirs.Length; i++) idx[i] = b.AddVertex(center + dirs[i] * radius, dirs[i], c);
            for (int f = 0; f < faces.Length; f += 3) b.AddSharedTri(idx[faces[f]], idx[faces[f + 1]], idx[faces[f + 2]], center);
        }

        // Mermaid's wineglass: slender, gently curving stalks, each topped with a ribbed umbrella of
        // radiating rays joined side by side, cupped a little, paler at the rim. Not every
        // receptaculitid stood up on a stalk this way: `stalked = false` instead lies the same
        // ribbed plate flat on the seabed, a few to a tile and each noticeably broader (fisherites:
        // "a broad, shallow bowl or disc... larger than a dinner plate", unlike its stalked cousin
        // ischadites' small pear-shaped body).
        static void AddWineglasses(Builder b, System.Random rng, Vector3 root, float s, Color c, bool stalked = true)
        {
            for (int i = (stalked ? rng.Next(5, 9) : rng.Next(2, 4)); i > 0; i--)
            {
                var foot = root + Jitter(rng, s * 0.5f);
                Vector3 top, up;
                if (stalked)
                {
                    var stalk = Spine(rng, foot, Vector3.up + Random3(rng) * 0.15f, s * Range(rng, 0.5f, 0.8f), 4, Random3(rng) * 0.4f, 0.2f);
                    AddStem(b, stalk, s * 0.011f, s * 0.009f, c * 0.75f, c * 0.9f);
                    top = stalk[stalk.Length - 1];
                    up = (top - stalk[stalk.Length - 2]).normalized;
                }
                else
                {
                    top = foot + Vector3.up * s * 0.03f;
                    up = Vector3.up;
                }
                var u = Vector3.Cross(up, Vector3.right).normalized;
                float R = s * (stalked ? Range(rng, 0.14f, 0.2f) : Range(rng, 0.3f, 0.42f)), cup = stalked ? Range(rng, 0.2f, 0.45f) : Range(rng, 0.02f, 0.08f);
                var col = Shade(rng, c, 0.05f);
                const int rays = 14;
                for (int k = 0; k < rays; k++)
                {
                    var radial = Quaternion.AngleAxis(k * 360f / rays, up) * u;
                    var d = (radial + up * cup).normalized;
                    var ray = Spine(rng, top, d, R, 2, up * 0.3f, 0f);
                    float w = R * Mathf.PI / rays;
                    AddBlade(b, ray, Halves(ray, Vector3.Cross(up, radial), 0f, t => w * Mathf.Lerp(0.15f, 1.05f, t)), col * 0.85f, Color.Lerp(col, Color.white, 0.2f),
                             BladeUnder, 3, 0f, 1f, 0.25f);
                }
            }
        }
    }
}
