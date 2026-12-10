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
                case "Lattice":      AddLattice(b, rng, root, s, c); break;
                case "CoralFungus":  AddCoralFungus(b, rng, root, s, c); break;
                case "Cup":          for (int i = rng.Next(3, 6); i > 0; i--) AddCup(b, rng, root + Jitter(rng, s * 1.2f), s * Range(rng, 0.35f, 0.6f), Shade(rng, c)); break;
                case "Morel":        AddMorels(b, rng, root, s, c); break;
                case "Mycelium":     AddMycelium(b, rng, root, s * 2.5f, c, nodes: false); break;
                case "SlimeMold":    AddMycelium(b, rng, root, s * 2f, c, nodes: true); break;
                case "Stalks":       AddStalks(b, rng, root, s, c); break;
                case "Lichen":       AddLichen(b, rng, root, s, c); break;
                case "Truffle":      AddTruffles(b, rng, root, s, c); break;
                case "Prototaxites": AddPrototaxites(b, rng, root, size * 0.2f * m, c); break; // about half a tile tall (m includes the under-layer size boost)

                // ---- Water plants and algae ----
                case "Fan":          AddFans(b, rng, root, s * 1.4f, c); break;
                case "Bubble":       AddBubbles(b, rng, root, s, c); break;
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
                case "Wineglass":    AddWineglasses(b, rng, root, s * 1.4f, c); break;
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

        // Cage fungus: a hollow lattice ball
        static void AddLattice(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float r = s * 0.45f;
            var centre = root + Vector3.up * r * 0.95f;
            for (int ring = 0; ring < 3; ring++)
            {
                var axis = Quaternion.Euler(ring * 60f, ring * 40f, 0f);
                const int n = 8;
                for (int k = 0; k < n; k++)
                {
                    float a0 = k * Mathf.PI * 2f / n, a1 = (k + 1) * Mathf.PI * 2f / n;
                    var q0 = centre + axis * new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0)) * r;
                    var q1 = centre + axis * new Vector3(Mathf.Cos(a1), 0f, Mathf.Sin(a1)) * r;
                    AddLimb(b, q0, q1, r * 0.09f, r * 0.09f, Shade(rng, c, 0.06f));
                }
            }
            AddBlob(b, rng, root + Vector3.up * r * 0.1f, r * 0.45f, 0.4f, 0, new Color(0.92f, 0.9f, 0.86f)); // the egg it hatched from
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

        static void AddLichen(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            for (int i = rng.Next(4, 8); i > 0; i--)
                AddBlob(b, rng, root + Jitter(rng, s * 1.2f) + Vector3.up * 0.004f * s, s * Range(rng, 0.25f, 0.5f), Range(rng, 0.2f, 0.55f), 0, Shade(rng, c, 0.1f));
            for (int i = rng.Next(2, 5); i > 0; i--) // little fruiting cups
                AddGem(b, root + Jitter(rng, s) + Vector3.up * 0.1f * s, new Vector3(0.07f, 0.04f, 0.07f) * s, c * 0.6f, Vector3.up);
        }

        static void AddTruffles(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            AddBlob(b, rng, root, s * 0.7f, 0.25f, 0, new Color(0.36f, 0.27f, 0.2f)); // turned-over soil
            for (int i = rng.Next(2, 5); i > 0; i--)
                AddBlob(b, rng, root + Jitter(rng, s * 0.5f) + Vector3.up * s * 0.05f, s * Range(rng, 0.15f, 0.25f), 0.85f, 0, Shade(rng, c, 0.08f));
        }

        // Prototaxites: a giant, branchless fungal trunk of the Silurian and Devonian
        static void AddPrototaxites(Builder b, System.Random rng, Vector3 root, float h, Color c)
        {
            var top = root + new Vector3(Range(rng, -0.04f, 0.04f), 1f, Range(rng, -0.04f, 0.04f)) * h;
            Banded(b, rng, root - Vector3.up * 0.005f, top, h * 0.075f, h * 0.06f, c, c * 0.82f, 7);
            AddBlob(b, rng, top, h * 0.07f, 0.8f, 0, c * 1.05f);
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

        // Bubble algae and marimo: glossy green balls
        static void AddBubbles(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            for (int i = rng.Next(4, 9); i > 0; i--)
            {
                float r = s * Range(rng, 0.15f, 0.35f);
                var at = root + Jitter(rng, s * 0.8f) + Vector3.up * r * 0.8f;
                AddBlob(b, rng, at, r, 1f, 0, Shade(rng, c, 0.06f));
                AddGem(b, at + new Vector3(-0.35f, 0.6f, 0.35f) * r, Vector3.one * r * 0.18f, Color.Lerp(c, Color.white, 0.7f), Vector3.up); // glint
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
            int chains = rng.Next(5, 8);
            float spin = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < chains; i++)
            {
                float a = spin + (i + Range(rng, -0.3f, 0.3f)) * Mathf.PI * 2f / chains;
                var outward = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
                var dir = (Vector3.up + outward * Range(rng, 0.2f, 1f)).normalized;
                var across = Quaternion.AngleAxis(Range(rng, -60f, 60f), dir) * Vector3.Cross(Vector3.up, outward);
                int budget = rng.Next(8, 13);
                AddCoinChain(b, rng, root + Vector3.up * 0.01f * s, dir, across, s * Range(rng, 0.035f, 0.05f), 0, ref budget, c);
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
        // radiating rays joined side by side, cupped a little, paler at the rim
        static void AddWineglasses(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            for (int i = rng.Next(5, 9); i > 0; i--)
            {
                var foot = root + Jitter(rng, s * 0.5f);
                var stalk = Spine(rng, foot, Vector3.up + Random3(rng) * 0.15f, s * Range(rng, 0.5f, 0.8f), 4, Random3(rng) * 0.4f, 0.2f);
                AddStem(b, stalk, s * 0.011f, s * 0.009f, c * 0.75f, c * 0.9f);
                var top = stalk[stalk.Length - 1];
                var up = (top - stalk[stalk.Length - 2]).normalized;
                var u = Vector3.Cross(up, Vector3.right).normalized;
                float R = s * Range(rng, 0.14f, 0.2f), cup = Range(rng, 0.2f, 0.45f);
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
