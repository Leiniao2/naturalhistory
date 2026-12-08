using System.Collections.Generic;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    // Detailed models of the bioworks of insects and spiders (BioworkMeshes.CreateBiowork):
    //   termite_mound   a Macrotermes cathedral mound: a fluted, buttressed tower of red laterite with
    //                   fused side spires, rain runnels and patches of fresh dark repairs, satellite
    //                   mounds and an apron of washed-down soil round its foot
    //   ant_nest        a wood ant (Formica rufa) thatch dome of needles and twigs piled against a
    //                   rotting stump, entrance holes, ants on it and along short trails leading off
    //   beehive         an old hollow tree with a knot-hole entrance and an open-air honeybee colony:
    //                   parallel wax combs of hexagonal cells (capped honey above, brood below, new
    //                   white wax at the edge) hanging from a limb, a curtain of bees over them
    //   spider_web      a garden spider's (Araneus) orb web between bare twigs and dry stalks, radii,
    //                   capture spiral, hub and frame, dew drops, the spider head down at the hub; and
    //                   funnel-weavers' (Agelenidae) sheet webs on grass stems
    //   glowworm_grotto a limestone cave mouth (Arachnocampa, as at Waitomo): weathered rock outside, dark
    //                   inside, stalactites, glowworm lights on the ceiling and their beaded fishing lines
    // All are built on smooth grids of shared vertices (NestSheet) with noise for the irregular
    // surfaces and per-vertex colour, the fine parts (needles, cells, threads, bees) as small facets.
    // No plants of their own but what the work is built on or of (the bees' tree, the web's twigs,
    // the ants' stump and thatch): the tile's own plants are grown round them (Bioworks), on the
    // tile's own ground, which shows round the little ground they make (aprons, spoil).
    public static partial class MapFeatureMeshes
    {
        // Turns the models about y after building (0 in the game: the game camera looks north)
        const float NestPreviewYaw = 0f;

        static readonly Color NestLaterite  = new(0.70f, 0.40f, 0.23f);
        static readonly Color NestRepair    = new(0.52f, 0.26f, 0.15f);
        static readonly Color NestSavanna   = new(0.56f, 0.45f, 0.30f);
        static readonly Color NestDryGrass     = new(0.80f, 0.70f, 0.44f);
        static readonly Color NestGreenGrass = new(0.46f, 0.52f, 0.25f);
        static readonly Color NestThatch    = new(0.50f, 0.34f, 0.19f);
        static readonly Color NestLitter    = new(0.33f, 0.25f, 0.16f);
        static readonly Color NestAntRed    = new(0.46f, 0.17f, 0.08f);
        static readonly Color NestAntBlack  = new(0.07f, 0.06f, 0.05f);
        static readonly Color NestDeadWood  = new(0.66f, 0.53f, 0.36f);
        static readonly Color NestOldBark   = new(0.31f, 0.25f, 0.19f);
        static readonly Color NestWaxNew    = new(0.97f, 0.92f, 0.70f);
        static readonly Color NestHoneyCap  = new(0.93f, 0.82f, 0.50f);
        static readonly Color NestBroodCap  = new(0.72f, 0.52f, 0.27f);
        static readonly Color NestNectar    = new(0.86f, 0.55f, 0.14f);
        static readonly Color NestOldWax    = new(0.46f, 0.30f, 0.14f);
        static readonly Color NestBeeGold   = new(0.80f, 0.56f, 0.20f);
        static readonly Color NestBeeDark   = new(0.24f, 0.16f, 0.08f);
        static readonly Color NestDew       = new(1.35f, 1.35f, 1.40f);
        static readonly Color NestLimestone = new(0.56f, 0.54f, 0.50f);
        static readonly Color NestFlowstone = new(0.66f, 0.60f, 0.50f);
        static readonly Color NestCaveFloor = new(0.20f, 0.19f, 0.17f);
        static readonly Color NestGlowLine  = new(0.55f, 1.10f, 1.35f);

        // ---------- Termite mound ----------

        static void FineTermiteMound(Builder b, System.Random rng, float size)
        {
            int from = b.VertexCount;
            var off = NestOffset(rng);
            float H = 0.8f * size;
            // the apron of soil washed down from the mound
            NestPatch(b, Vector3.zero, 0.44f * size, 18, 96, off, (p, r) =>
            {
                float t = Mathf.Clamp01(r / (0.48f * size));
                float y = 0.07f * size * Mathf.Pow(1f - t, 2.2f) + 0.008f * size * NestNoise(p + off, 9f / size) * (1f - t);
                var c = Color.Lerp(NestLaterite * 0.92f, NestSavanna, Mathf.SmoothStep(0.25f, 1f, t));
                c *= 0.9f + 0.18f * Hash01(p * 7.3f);
                return (y, c);
            }, 0.3f, true);
            // the main tower and the side spires fused to it
            NestEarthSpire(b, rng, off, Vector3.zero, 0.25f * size, H, rng.Next(7, 10), 0.38f, size, 88, 64, true);
            for (int k = rng.Next(4, 7), i = 0; i < k; i++)
            {
                float a = (i + Range(rng, -0.25f, 0.25f)) * Mathf.PI * 2f / k, d = Range(rng, 0.09f, 0.16f) * size;
                var foot = new Vector3(Mathf.Cos(a) * d, Range(rng, 0.05f, 0.22f) * H, Mathf.Sin(a) * d);
                NestEarthSpire(b, rng, off, foot, Range(rng, 0.08f, 0.13f) * size, Range(rng, 0.4f, 0.72f) * H, rng.Next(4, 7), 0.4f, size, 44, 40, rng.Next(2) == 0,
                               new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * Range(rng, 0.02f, 0.06f) * size);
            }
            // satellite mounds round it
            for (int k = rng.Next(3, 6), i = 0; i < k; i++)
            {
                float a = (i + Range(rng, -0.3f, 0.3f)) * Mathf.PI * 2f / k, d = Range(rng, 0.27f, 0.38f) * size;
                var foot = new Vector3(Mathf.Cos(a) * d, -0.01f * size, Mathf.Sin(a) * d);
                NestEarthSpire(b, rng, off, foot, Range(rng, 0.05f, 0.1f) * size, Range(rng, 0.08f, 0.22f) * size, rng.Next(4, 6), 0.35f, size, 36, 22, false);
            }
            // laterite gravel washed out on the apron
            for (int i = 0; i < 18; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.26f, 0.42f) * size;
                AddBlob(b, rng, new Vector3(Mathf.Cos(a) * d, 0f, Mathf.Sin(a) * d), Range(rng, 0.008f, 0.02f) * size, 0.6f, 0, Shade(rng, NestRepair, 0.15f), true);
            }
            NestPreview(b, from);
        }

        // A fluted earth tower from `foot` up `height`: buttress ridges that fade upward, rain runnels,
        // eroded lumps, a lean, a rounded or vented tip
        static void NestEarthSpire(Builder b, System.Random rng, Vector3 off, Vector3 foot, float baseR, float height, int ridges, float ridgeAmp,
                                   float size, int nu, int nv, bool vent, Vector2 lean = default)
        {
            var ph = new float[ridges]; var amp = new float[ridges]; var w = new float[ridges];
            for (int k = 0; k < ridges; k++) { ph[k] = (k + Range(rng, -0.3f, 0.3f)) / ridges; amp[k] = Range(rng, 0.5f, 1f); w[k] = Range(rng, 0.025f, 0.055f); }
            if (lean == default) lean = new Vector2(Range(rng, -1f, 1f), Range(rng, -1f, 1f)) * 0.05f * size;
            float runPhase = Range(rng, 0f, 10f), runs = Mathf.Round(Range(rng, 28f, 40f) * baseR / (0.27f * size) + 8f);
            var p = new Vector3[nu, nv]; var c = new Color[nu, nv]; var axis = new Vector3[nv];
            for (int j = 0; j < nv; j++)
            {
                float v = j / (nv - 1f);
                float prof = Mathf.Pow(1f - v, 0.5f) * (1f + 0.45f * Mathf.Pow(1f - v, 5f)) * Mathf.Sqrt(1f - Mathf.Pow(v, 6f)) + 0.04f * (1f - v);
                axis[j] = foot + new Vector3(lean.x * v * v, v * height, lean.y * v * v);
                for (int i = 0; i < nu; i++)
                {
                    float u = i / (float)nu, th = u * Mathf.PI * 2f;
                    float ridge = 0f;
                    for (int k = 0; k < ridges; k++)
                    {
                        float du = Mathf.Abs(u - ph[k]); du = Mathf.Min(du, 1f - du);
                        ridge += amp[k] * Mathf.Exp(-(du / w[k]) * (du / w[k]));
                    }
                    float bf = 0.12f + ridgeAmp * Mathf.Pow(1f - v, 1.3f);
                    var dir = new Vector3(Mathf.Cos(th), 0f, Mathf.Sin(th));
                    var q = axis[j] + dir * baseR;
                    float n1 = NestNoise(q + off, 3.2f / size), n2 = NestNoise(q + off * 1.7f, 9f / size), n3 = NestNoise(q + off * 0.6f, 22f / size);
                    float run = 0.5f + 0.5f * Mathf.Sin(th * runs + runPhase + 3f * NestNoise(q + off, 2f / size));
                    float r = baseR * prof * (1f + ridge * bf - 0.1f) + size * (0.03f * n1 * (1f - 0.5f * v) + 0.011f * n2 + 0.004f * n3)
                              - 0.006f * size * run * run * Mathf.SmoothStep(0.05f, 0.25f, v) * prof;
                    r = Mathf.Max(r, 0.002f * size * (1f - v));
                    p[i, j] = axis[j] + dir * r + Vector3.up * 0.006f * size * n2 * (1f - v);
                    // colour: dry ridges lighter, grooves and runnels darker, damp foot, fresh dark repairs
                    var col = NestLaterite * (0.82f + 0.16f * Mathf.Clamp01(ridge) + 0.12f * n1);
                    col = Color.Lerp(col, new Color(0.78f, 0.62f, 0.48f), 0.18f * Mathf.Clamp01(ridge) * v); // sun-bleached crests
                    col *= 1f - 0.18f * run * run * Mathf.SmoothStep(0.05f, 0.25f, v);
                    if (NestNoise(q + off * 2.3f, 6f / size) > 0.32f) col = Color.Lerp(col, NestRepair, 0.75f);
                    col = Color.Lerp(col, NestRepair * 0.9f, 0.35f * (1f - Mathf.SmoothStep(0f, 0.06f * size, axis[j].y + 0.01f)));
                    col *= 0.93f + 0.14f * Hash01(q * 13.1f);
                    if (vent && v > 0.93f) col = Color.Lerp(col, Hollow, Mathf.InverseLerp(0.93f, 1f, v)); // the open vent at the top
                    c[i, j] = col;
                }
            }
            NestSheet(b, p, c, true, (i, j) => (p[i, j] - axis[j]) + Vector3.up * 0.2f * baseR);
        }

        // ---------- Ant nest ----------

        static void FineAntNest(Builder b, System.Random rng, float size)
        {
            int from = b.VertexCount;
            var off = NestOffset(rng);
            float R = 0.32f * size, H = 0.22f * size;
            var dome = new Vector3(Range(rng, -0.03f, 0.03f), 0f, Range(rng, -0.03f, 0.03f)) * size;
            float sa = Range(rng, 0f, Mathf.PI * 2f);
            var stump = dome + new Vector3(Mathf.Cos(sa), 0f, Mathf.Sin(sa)) * 0.27f * size;
            // ant trails: short meandering lines from the dome out over the ground
            var trails = new List<Vector3[]>();
            for (int k = 0, n = rng.Next(3, 5); k < n; k++)
            {
                float a = sa + Mathf.PI * (0.4f + 1.2f * (k + Range(rng, 0.1f, 0.9f)) / n);
                var pts = new Vector3[12];
                float wob = Range(rng, 0f, 6f);
                for (int i = 0; i < pts.Length; i++)
                {
                    float t = i / (pts.Length - 1f), d = Mathf.Lerp(0.9f * R, 0.5f * size, t);
                    float aa = a + 0.25f * Mathf.Sin(t * 4f + wob) * t;
                    pts[i] = dome + new Vector3(Mathf.Cos(aa) * d, 0f, Mathf.Sin(aa) * d);
                }
                trails.Add(pts);
            }
            // the spill of needles and nest material round the dome's foot
            NestPatch(b, dome, R * 1.25f, 10, 110, off, (p, r) =>
            {
                float t = Mathf.Clamp01((r - R * 0.9f) / (R * 0.35f));
                float y = 0.004f * size * (1f - t) + 0.002f * size * NestNoise(p + off, 14f / size);
                var c = Color.Lerp(NestThatch, NestLitter, t) * (0.85f + 0.25f * Hash01(p * 17.7f));
                return (y, c);
            }, 0.35f, true);
            // the stump the dome is piled against
            NestStump(b, rng, off, stump, 0.075f * size, 0.17f * size, size);
            // the thatch dome
            var holes = new List<Vector4>(); // x, z, radius, depth
            for (int k = 0; k < 10; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.25f, 0.85f) * R;
                holes.Add(new Vector4(dome.x + Mathf.Cos(a) * d, dome.z + Mathf.Sin(a) * d, Range(rng, 0.012f, 0.02f) * size, Range(rng, 0.01f, 0.016f) * size));
            }
            float DomeY(Vector3 p)
            {
                float r = new Vector2(p.x - dome.x, p.z - dome.z).magnitude;
                float t = Mathf.Clamp01(r / R);
                float y = H * Mathf.Pow(1f - t * t, 0.62f);
                float s2 = (new Vector2(p.x - stump.x, p.z - stump.z)).sqrMagnitude;
                y += 0.06f * size * Mathf.Exp(-s2 / (0.012f * size * size)) * (1f - t * 0.6f); // banked up the stump
                y += size * (0.012f * NestNoise(p + off, 6f / size) + 0.005f * NestNoise(p + off * 1.9f, 16f / size)) * (1f - t * t);
                foreach (var h in holes)
                {
                    float d2 = (new Vector2(p.x - h.x, p.z - h.y)).sqrMagnitude / (h.z * h.z);
                    if (d2 < 1f) y -= h.w * (1f - d2);
                }
                return Mathf.Max(y, 0.005f * size);
            }
            Color DomeC(Vector3 p)
            {
                float k = Hash01(p * 23.9f);
                var c = k < 0.33f ? NestThatch * 0.65f : k < 0.8f ? NestThatch : NestThatch * 1.4f;
                c *= 0.92f + 0.16f * NestNoise(p + off, 7f / size);
                foreach (var h in holes)
                {
                    float d2 = (new Vector2(p.x - h.x, p.z - h.y)).sqrMagnitude / (h.z * h.z);
                    if (d2 < 1f) c = Color.Lerp(c, Hollow, Mathf.Clamp01(1.3f * (1f - d2)));
                }
                return c;
            }
            NestPatch(b, dome, R * 1.04f, 40, 140, off, (p, r) => (DomeY(p), DomeC(p)), 0f, true);
            Vector3 OnDome(float a, float d)
            {
                var p = dome + new Vector3(Mathf.Cos(a) * d, 0f, Mathf.Sin(a) * d);
                p.y = DomeY(p);
                return p;
            }
            Vector3 DomeNormal(Vector3 p)
            {
                float e = 0.004f * size;
                float dx = DomeY(p + Vector3.right * e) - DomeY(p - Vector3.right * e);
                float dz = DomeY(p + Vector3.forward * e) - DomeY(p - Vector3.forward * e);
                return new Vector3(-dx, 2f * e, -dz).normalized;
            }
            // needles and twigs lying on it
            for (int i = 0; i < 1900; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt(Range(rng, 0f, 1f)) * R * 0.97f;
                var p = OnDome(a, d);
                var n = DomeNormal(p);
                float k = Hash01(p * 41.1f);
                var col = k < 0.45f ? new Color(0.55f, 0.36f, 0.18f) : k < 0.75f ? new Color(0.72f, 0.56f, 0.34f) : k < 0.95f ? new Color(0.30f, 0.20f, 0.12f) : new Color(0.38f, 0.44f, 0.20f);
                var t = Vector3.Cross(n, new Vector3(Mathf.Cos(a * 7f + i), 0f, Mathf.Sin(a * 7f + i))).normalized;
                float len = Range(rng, 0.014f, 0.028f) * size;
                NestFlake(b, p - t * len * 0.5f + n * 0.0015f * size, p + t * len * 0.5f + n * 0.0015f * size, n, 0.0016f * size, Shade(rng, col, 0.1f));
            }
            for (int i = 0; i < 40; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt(Range(rng, 0f, 1f)) * R * 0.9f;
                var p = OnDome(a, d);
                var n = DomeNormal(p);
                var t = Vector3.Cross(n, new Vector3(Mathf.Cos(i * 2.3f), 0f, Mathf.Sin(i * 2.3f))).normalized;
                float len = Range(rng, 0.025f, 0.06f) * size;
                AddLimb(b, p - t * len * 0.5f + n * 0.003f * size, p + t * len * 0.5f + n * 0.003f * size, 0.0035f * size, 0.0025f * size, Shade(rng, Twig * 1.15f, 0.15f));
            }
            // the ants: crowding the top of the dome, and filing along the trails
            for (int i = 0; i < 260; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Pow(Range(rng, 0f, 1f), 0.8f) * R * 0.95f;
                var p = OnDome(a, d);
                NestAnt(b, p, DomeNormal(p), Range(rng, 0f, Mathf.PI * 2f), size);
            }
            foreach (var tr in trails)
                for (int i = 0; i < 26; i++)
                {
                    float t = Range(rng, 0f, tr.Length - 1.001f);
                    int s = (int)t;
                    var p = Vector3.Lerp(tr[s], tr[s + 1], t - s) + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.005f * size;
                    p.y = 0.008f * size;
                    var dir = tr[s + 1] - tr[s];
                    NestAnt(b, p, Vector3.up, Mathf.Atan2(dir.z, dir.x) + (Hash01(p * 9f) > 0.5f ? Mathf.PI : 0f), size);
                }
            NestPreview(b, from);
        }

        static float NestTrailDistance(List<Vector3[]> trails, Vector3 p)
        {
            float best = float.MaxValue;
            var q = new Vector2(p.x, p.z);
            foreach (var tr in trails)
                for (int i = 0; i + 1 < tr.Length; i++)
                {
                    var a = new Vector2(tr[i].x, tr[i].z); var c = new Vector2(tr[i + 1].x, tr[i + 1].z);
                    var ab = c - a;
                    float t = Mathf.Clamp01(Vector2.Dot(q - a, ab) / Mathf.Max(ab.sqrMagnitude, 1e-8f));
                    best = Mathf.Min(best, (a + ab * t - q).magnitude);
                }
            return best;
        }

        // A wood ant: red head and thorax, black gaster, on a surface with normal n
        static void NestAnt(Builder b, Vector3 p, Vector3 n, float heading, float size)
        {
            var f = Vector3.ProjectOnPlane(new Vector3(Mathf.Cos(heading), 0f, Mathf.Sin(heading)), n).normalized;
            float l = 0.0045f * size;
            var lift = n * 0.002f * size;
            NestFlake(b, p + lift + f * l * 0.2f, p + lift + f * l * 1.4f, n, 0.0017f * size, NestAntRed);
            NestFlake(b, p + lift - f * l * 1.2f, p + lift + f * l * 0.1f, n, 0.0026f * size, NestAntBlack);
        }

        // A cut, rotting stump: fissured bark, roots flaring into the ground, a top of pale wood with rings
        static void NestStump(Builder b, System.Random rng, Vector3 off, Vector3 foot, float r, float h, float size)
        {
            const int nu = 40, nv = 14;
            var p = new Vector3[nu, nv]; var c = new Color[nu, nv]; var axis = new Vector3[nv];
            for (int j = 0; j < nv; j++)
            {
                float v = j / (nv - 1f);
                axis[j] = foot + Vector3.up * (v * h - 0.01f * size);
                for (int i = 0; i < nu; i++)
                {
                    float th = i * Mathf.PI * 2f / nu;
                    var dir = new Vector3(Mathf.Cos(th), 0f, Mathf.Sin(th));
                    var q = axis[j] + dir * r;
                    float fiss = 0.5f + 0.5f * Mathf.Sin(th * 16f + 3f * NestNoise(q + off, 6f / size));
                    float flare = 1f + 0.55f * Mathf.Pow(1f - v, 3f) * (0.6f + 0.4f * Mathf.Sin(th * 5f + off.x));
                    float rr = r * flare * (1f - 0.07f * fiss * fiss) + 0.006f * size * NestNoise(q + off, 11f / size);
                    p[i, j] = axis[j] + dir * rr;
                    var col = NestOldBark * (1f - 0.35f * fiss * fiss) * (0.9f + 0.2f * Hash01(q * 19f));
                    if (dir.z > 0.3f && NestNoise(q + off, 5f / size) > -0.1f) col *= 0.8f; // damp on the shady side
                    c[i, j] = col;
                }
            }
            NestSheet(b, p, c, true, (i, j) => p[i, j] - axis[j]);
            // the cut top: pale, cracked, ringed, darker where it rots at the middle
            var top = foot + Vector3.up * (h - 0.012f * size);
            NestPatch(b, top, r * 0.97f, 10, nu, off, (q, d) =>
            {
                float t = d / r;
                float y = -0.004f * size * (1f - t) + 0.002f * size * NestNoise(q + off, 30f / size);
                var col = NestDeadWood * (0.85f + 0.15f * Mathf.Sin(t * 40f)) * (0.9f + 0.2f * Hash01(q * 29f));
                col = Color.Lerp(col, new Color(0.36f, 0.25f, 0.15f), Mathf.Clamp01(1f - t * 2.2f) + (Mathf.Abs(NestNoise(q + off, 18f / size)) < 0.04f ? 0.6f : 0f));
                return (y, col);
            });
        }

        // A spruce cone lying on its side: scales in a spiral
        static void NestCone(Builder b, System.Random rng, Vector3 at, float yaw, float size)
        {
            var ax = new Vector3(Mathf.Cos(yaw), 0f, Mathf.Sin(yaw));
            float len = Range(rng, 0.035f, 0.05f) * size;
            for (int k = 0; k < 14; k++)
            {
                float t = k / 13f;
                float rad = 0.009f * size * Mathf.Sin(Mathf.PI * (0.15f + 0.8f * t));
                float a = k * 2.4f;
                var side = Vector3.Cross(ax, Vector3.up);
                var c = at + ax * (t - 0.5f) * len + (side * Mathf.Cos(a) + Vector3.up * Mathf.Sin(a)) * rad * 0.6f;
                AddBlob(b, rng, c, rad * 0.75f, 0.6f, 0, Shade(rng, new Color(0.45f, 0.29f, 0.16f), 0.12f), true);
            }
        }

        // ---------- Beehive ----------

        // (Before the bees' time no species builds it, so the period changes nothing here.)
        static void FineBeehive(Builder b, System.Random rng, float size, GeologicalAge age)
        {
            int from = b.VertexCount;
            var off = NestOffset(rng);
            var foot = new Vector3(0.26f, 0f, 0.18f) * size;
            float trunkH = 0.6f * size;
            // the old trunk: fissured bark, buttress roots, a knot hole facing south (the camera)
            var path = new Vector3[16];
            for (int j = 0; j < path.Length; j++)
            {
                float v = j / (path.Length - 1f);
                path[j] = foot + new Vector3(-0.03f * size * Mathf.Sin(v * 2.2f), v * trunkH - 0.02f * size, 0.02f * size * v * v);
            }
            float holeTh = -Mathf.PI * 0.5f + Range(rng, -0.3f, 0.1f), holeY = 0.24f * size;
            NestTube(b, path, 64, off, size, (v, th, q) =>
            {
                float fiss = 0.5f + 0.5f * Mathf.Sin(th * 15f + 3.5f * NestNoise(q + off, 5f / size));
                float r = 0.1f * size * (1f - 0.3f * v) * (1f + 0.6f * Mathf.Pow(Mathf.Max(0f, 1f - v * 5f), 2f) * (0.6f + 0.4f * Mathf.Sin(th * 5f + off.y)));
                r *= 1f - 0.08f * fiss * fiss;
                r += 0.006f * size * NestNoise(q + off, 10f / size);
                var col = NestOldBark * (1f - 0.4f * fiss * fiss) * (0.88f + 0.24f * Hash01(q * 17f));
                if (Mathf.Sin(th) > 0.4f && NestNoise(q + off, 4f / size) > 0f) col = Color.Lerp(col, new Color(0.42f, 0.46f, 0.36f), 0.5f); // lichen on the north side
                // the knot hole: an oval sunk into the trunk, a rim of callus wood round it
                float dth = Mathf.DeltaAngle(th * Mathf.Rad2Deg, holeTh * Mathf.Rad2Deg) * Mathf.Deg2Rad;
                float e = (dth / 0.42f) * (dth / 0.42f) + ((q.y - holeY) / (0.055f * size)) * ((q.y - holeY) / (0.055f * size));
                if (e < 1f) { r *= 0.45f + 0.5f * e; col = Hollow; }
                else if (e < 1.7f) { r *= 1f + 0.12f * (1.7f - e); col = Color.Lerp(col, new Color(0.45f, 0.36f, 0.25f), 0.6f); }
                return (r, col);
            });
            for (int k = 0; k < 5; k++) // buttress roots
            {
                float a = k * Mathf.PI * 2f / 5f + Range(rng, -0.3f, 0.3f);
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var rp = new[] { foot + d * 0.06f * size + Vector3.up * 0.06f * size, foot + d * 0.14f * size + Vector3.up * 0.01f * size, foot + d * 0.22f * size - Vector3.up * 0.01f * size };
                NestTube(b, rp, 12, off, size, (v, th, q) => (0.035f * size * (1f - 0.75f * v), NestOldBark * (0.85f + 0.2f * Hash01(q * 9f))));
            }
            // boughs from the top of the trunk into the crown (behind, to the north) and the long limb
            // reaching out west the colony hangs from
            Vector3[] Bough(Vector3 start, Vector3 dir, float len, float sag, int n)
            {
                var pts = new Vector3[n];
                for (int j = 0; j < n; j++)
                {
                    float v = j / (n - 1f);
                    pts[j] = start + dir.normalized * v * len + Vector3.up * (-sag * v * v) + new Vector3(0.01f * Mathf.Sin(v * 7f + off.x), 0f, 0.01f * Mathf.Cos(v * 5f + off.z)) * size;
                }
                return pts;
            }
            var tipsCrown = new List<Vector3>();
            var top = path[path.Length - 1];
            for (int k = 0; k < 4; k++)
            {
                var dir = new Vector3(Mathf.Cos(k * 1.7f + 0.4f) * 0.7f, 1f, 0.6f + 0.5f * Mathf.Sin(k * 2.1f));
                var bough = Bough(path[path.Length - 3 - k], dir, Range(rng, 0.2f, 0.3f) * size, -0.02f * size, 8);
                float r0 = 0.06f * size * (1f - 0.12f * k);
                NestTube(b, bough, 18, off, size, (v, th, q) => (r0 * (1f - 0.65f * v), NestOldBark * (0.85f + 0.25f * Hash01(q * 13f))));
                tipsCrown.Add(bough[bough.Length - 1]);
                tipsCrown.Add(bough[4]);
            }
            var limb = Bough(path[9], new Vector3(-1f, 0.42f, -0.2f), 0.6f * size, 0.2f * size, 14); // rising from the trunk, then arching over
            NestTube(b, limb, 26, off, size, (v, th, q) => (0.052f * size * (1f - 0.6f * v) + 0.003f * size * NestNoise(q + off, 12f / size),
                                                             NestOldBark * (0.82f + 0.25f * Hash01(q * 13f))));
            var limbLeaves = new List<Vector3>();
            for (int k = 0; k < 4; k++)
            {
                var twig = Bough(limb[8 + k * 2 > 13 ? 13 : 8 + k * 2], new Vector3(Range(rng, -0.6f, 0.2f), 1f, Range(rng, -0.2f, 0.8f)), Range(rng, 0.1f, 0.16f) * size, 0.02f * size, 6);
                NestTube(b, twig, 8, off, size, (v, th, q) => (0.011f * size * (1f - 0.7f * v), NestOldBark));
                limbLeaves.Add(twig[5]); limbLeaves.Add(twig[3]);
            }
            b.Foliage = true;
            foreach (var l in limbLeaves) AddBlob(b, rng, l, Range(rng, 0.035f, 0.055f) * size, 0.7f, 1, Shade(rng, Hash01(l * 3f) > 0.5f ? Leaf : LeafLight, 0.12f));
            foreach (var cc in tipsCrown)
                for (int k = 0; k < 2; k++)
                    AddBlob(b, rng, cc + new Vector3(Range(rng, -1f, 1f), Range(rng, -0.3f, 0.6f), Range(rng, -0.4f, 1f)) * 0.07f * size, Range(rng, 0.07f, 0.11f) * size, 0.7f, 1,
                            Shade(rng, k == 0 ? LeafLight : Leaf, 0.12f));
            b.Foliage = false;
            // the combs: parallel sheets hanging side by side from the limb, facing south, the front one under bees
            var along = Vector3.right;
            var across = Vector3.forward;
            var hang = Vector3.Lerp(limb[5], limb[8], 0.5f) - Vector3.up * 0.04f * size;
            float spacing = 0.03f * size;
            for (int k = 1; k >= -1; k--)
            {
                float W = (k == 0 ? 0.24f : 0.19f) * size, D = (k == 0 ? 0.24f : 0.19f) * size;
                var ctop = hang + across * k * spacing + along * k * 0.015f * size + Vector3.up * 0.004f * size * Mathf.Abs(k);
                NestComb(b, rng, ctop, along, across, W, D, size);
            }
            // bees: a curtain over the upper part of the front comb (the lower cells left bare), more at
            // the entrance, some in the air
            var face = hang - across * (spacing + 0.008f * size) + along * -0.015f * size;
            for (int i = 0; i < 420; i++)
            {
                float x = Range(rng, -1f, 1f) * 0.09f * size, d = Range(rng, 0.005f, 1f) * 0.12f * size;
                if ((x / (0.09f * size)) * (x / (0.09f * size)) + (d / (0.13f * size)) * (d / (0.13f * size)) > 1f + 0.15f * NestNoise(new Vector3(x, d, 0f) + off, 30f / size)) continue;
                float layer = Range(rng, 0f, 1f);
                var p = face + along * x - Vector3.up * d - across * layer * layer * 0.01f * size;
                NestBee(b, rng, p, -across, size);
            }
            var hn = new Vector3(Mathf.Cos(holeTh), 0f, Mathf.Sin(holeTh));
            var entrance = foot + hn * 0.1f * size + Vector3.up * holeY;
            for (int i = 0; i < 45; i++)
            {
                var p = entrance + hn * 0.008f * size + new Vector3(Range(rng, -1f, 1f) * 0.05f, Range(rng, -1f, 1f) * 0.07f, 0f) * size;
                NestBee(b, rng, p, hn, size);
            }
            for (int i = 0; i < 50; i++)
            {
                var p = Vector3.Lerp(hang, entrance, Range(rng, 0f, 1f)) + new Vector3(Range(rng, -1f, 1f), Range(rng, -0.8f, 0.6f), Range(rng, -1.2f, 0.3f)) * 0.14f * size;
                NestBee(b, rng, p, Random3(rng).normalized, size);
            }
            NestPreview(b, from);
        }

        // One wax comb hanging from `top`: a half-oval sheet (width W along `along`, depth D down) of
        // hexagonal cells on both faces
        static void NestComb(Builder b, System.Random rng, Vector3 top, Vector3 along, Vector3 across, float W, float D, float size)
        {
            float T = 0.012f * size, rc = 0.0072f * size;
            float sq3 = Mathf.Sqrt(3f);
            float wob = Range(rng, 0f, 6f);
            bool Inside(float x, float d, float margin)
            {
                float dd = D * (1f + 0.08f * Mathf.Sin(x / W * 9f + wob));
                return x * x / ((W * 0.5f - margin) * (W * 0.5f - margin)) + d * d / ((dd - margin) * (dd - margin)) <= 1f && d > margin * 0.4f;
            }
            // the cells
            for (int row = 0; ; row++)
            {
                float d = rc * (0.9f + 1.5f * row);
                if (d > D) break;
                for (int col = -40; col <= 40; col++)
                {
                    float x = rc * sq3 * (col + 0.5f * (row & 1));
                    if (!Inside(x, d, rc)) continue;
                    float depthT = d / D;
                    for (int f = -1; f <= -1; f += 2) // (the south faces: the north ones are never seen from the game's camera)
                    {
                        var centre = top + along * x - Vector3.up * d;
                        var n = across * f;
                        // what the cell holds: capped honey along the top, capped brood in the middle,
                        // open nectar and new white wax toward the lower edge
                        float edgeK = x * x / (W * W * 0.25f) + depthT * depthT;
                        float h = Hash01(centre * 97f + n);
                        Color cap; float pit;
                        if (depthT < 0.3f) { cap = h < 0.85f ? NestHoneyCap : NestNectar; pit = h < 0.85f ? -0.0005f : 0.005f; }
                        else if (edgeK < 0.6f) { cap = h < 0.8f ? NestBroodCap : NestNectar * 0.8f; pit = h < 0.8f ? -0.0012f : 0.005f; }
                        else if (edgeK < 0.85f) { cap = h < 0.5f ? NestNectar : (h < 0.65f ? new Color(0.92f, 0.66f, 0.18f) : NestOldWax * 1.6f); pit = 0.006f; }
                        else { cap = NestWaxNew; pit = 0.005f; }
                        cap *= 0.92f + 0.12f * h;
                        var rim = new Vector3[6];
                        for (int k = 0; k < 6; k++)
                        {
                            float a = (30f + 60f * k) * Mathf.Deg2Rad;
                            rim[k] = centre + (along * Mathf.Cos(a) + Vector3.up * Mathf.Sin(a)) * rc * 0.98f + n * T * 0.5f;
                        }
                        var bottom = centre + n * (T * 0.5f - pit * size);
                        var inside = centre;
                        for (int k = 0; k < 6; k++) b.AddTri(rim[k], rim[(k + 1) % 6], bottom, cap, inside);
                    }
                }
            }
            // the edge round the comb and the old dark wax where it joins the limb
            const int seg = 48;
            var e0 = new Vector3[seg + 1];
            for (int k = 0; k <= seg; k++)
            {
                float a = Mathf.PI * k / seg;
                float x = -Mathf.Cos(a) * W * 0.5f, d = Mathf.Sin(a) * D * (1f + 0.08f * Mathf.Sin(-Mathf.Cos(a) * 9f * 0.5f + wob));
                e0[k] = top + along * x - Vector3.up * d;
            }
            for (int k = 0; k < seg; k++)
            {
                var c = k < 3 || k > seg - 4 ? NestOldWax : NestWaxNew * 0.95f;
                b.AddQuad(e0[k] + across * T * 0.5f, e0[k + 1] + across * T * 0.5f, e0[k + 1] - across * T * 0.5f, e0[k] - across * T * 0.5f, c, top - Vector3.up * D * 0.4f);
                // the sheet behind the cells (no gaps between cells and the edge)
                for (int f = -1; f <= 1; f += 2)
                    b.AddTri(top + across * f * T * 0.45f, e0[k] + across * f * T * 0.45f, e0[k + 1] + across * f * T * 0.45f, NestOldWax * 1.3f, top - across * f * T);
            }
            AddLimb(b, top - along * W * 0.5f + Vector3.up * 0.004f * size, top + along * W * 0.5f + Vector3.up * 0.004f * size, T * 0.8f, T * 0.8f, NestOldWax);
        }

        // A honeybee: a short golden body banded dark, its back facing out along n
        static void NestBee(Builder b, System.Random rng, Vector3 p, Vector3 n, float size)
        {
            var up = Vector3.ProjectOnPlane(Vector3.up + Random3(rng) * 0.6f, n).normalized;
            if (up.sqrMagnitude < 0.1f) up = Vector3.Cross(n, Vector3.right).normalized;
            float l = 0.0065f * size;
            NestBead(b, p + up * l * 0.6f + n * 0.002f * size, up, n, l * 0.45f, l * 0.35f, NestBeeDark * 1.2f);           // thorax
            NestBead(b, p - up * l * 0.25f + n * 0.002f * size, up, n, l * 0.7f, l * 0.42f, Hash01(p * 61f) < 0.6f ? NestBeeGold : NestBeeDark); // abdomen
        }

        // ---------- Spider web ----------

        static void FineSpiderWeb(Builder b, System.Random rng, float size)
        {
            int from = b.VertexCount;
            var off = NestOffset(rng);
            // the bare twigs of a dead shrub on one side and dry seed stalks on the other
            var shrub = new Vector3(-0.2f, 0f, 0.06f) * size;
            var tips = new List<Vector3>();
            // (a low, many-stemmed bush: stems leaning out from the crown at the ground)
            for (int k = 0; k < 7; k++)
            {
                float a = k * Mathf.PI * 2f / 7f + Range(rng, -0.3f, 0.3f);
                var dir = new Vector3(Mathf.Cos(a) * 0.55f, 1f, Mathf.Sin(a) * 0.55f).normalized;
                NestBranch(b, rng, shrub + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * 0.015f * size, dir, Range(rng, 0.13f, 0.19f) * size, 0.007f * size, 2, tips);
            }
            var stalkFoot = new Vector3(0.2f, 0f, 0.02f) * size;
            var heads = new List<Vector3>();
            for (int k = 0; k < 5; k++)
            {
                var f = stalkFoot + new Vector3(Range(rng, -0.03f, 0.03f), 0f, Range(rng, -0.03f, 0.03f)) * size;
                var t = f + new Vector3(Range(rng, -0.04f, 0.04f), Range(rng, 0.34f, 0.44f), Range(rng, -0.04f, 0.04f)) * size;
                var m = Vector3.Lerp(f, t, 0.55f) + new Vector3(Range(rng, -0.015f, 0.015f), 0f, Range(rng, -0.015f, 0.015f)) * size;
                AddLimb(b, f, m, 0.004f * size, 0.003f * size, Shade(rng, NestDryGrass, 0.1f));
                AddLimb(b, m, t, 0.003f * size, 0.002f * size, Shade(rng, NestDryGrass, 0.1f));
                for (int s = 0; s < 6; s++) // the seed head
                    AddBlob(b, rng, t - Vector3.up * s * 0.008f * size, 0.006f * size, 1.5f, 0, Shade(rng, new Color(0.62f, 0.5f, 0.3f), 0.1f), true);
                heads.Add(Vector3.Lerp(m, t, 0.6f));
            }
            // the orb web, in the plane between the shrub's top and the stalks
            var leftAnchor = tips[0]; foreach (var t in tips) if (t.x > leftAnchor.x && t.y > 0.12f * size) leftAnchor = t;
            var rightAnchor = heads[0]; foreach (var h in heads) if (h.x < rightAnchor.x) rightAnchor = h;
            var e1 = rightAnchor - leftAnchor; e1.y = 0f; e1.Normalize();
            var e2 = new Vector3(0f, 0.9f, 0.44f).normalized; // leaning back a little, as orb webs often do
            var hub = Vector3.Lerp(leftAnchor, rightAnchor, 0.52f); hub.y = 0.23f * size;
            NestOrbWeb(b, rng, hub, e1, e2, 0.15f * size, size, new[] { leftAnchor, rightAnchor, hub + (e1 * 0.05f - e2 * 1f) * 0.25f * size, hub + (-e1 * 0.6f - e2 * 1f) * 0.25f * size });
            // funnel-weavers' sheets, each spun over the few grass stems that hold it up
            for (int k = 0; k < 2; k++)
            {
                var at = new Vector3(k == 0 ? 0.12f : -0.24f, 0f, k == 0 ? -0.2f : -0.14f) * size;
                for (int i = 0; i < 5; i++)
                    NestTuft(b, rng, at + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.06f * size, Range(rng, 0.08f, 0.12f) * size, size, 7, 0.55f);
                NestSheetWeb(b, rng, at + Vector3.up * 0.06f * size, Range(rng, 0.08f, 0.1f) * size, size);
            }
            NestPreview(b, from);
        }

        // A woody stem forking `depth` times, its tips collected for the leaves
        static void NestBranch(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, List<Vector3> tips)
        {
            var to = from + dir * len;
            AddLimb(b, from, to, r, r * 0.7f, Shade(rng, Twig, 0.1f));
            if (depth == 0) { tips.Add(to); return; }
            for (int k = 0, n = rng.Next(2, 3) + (depth > 1 ? 1 : 0); k < n; k++)
            {
                var d = (dir + new Vector3(Range(rng, -0.7f, 0.7f), Range(rng, 0f, 0.4f), Range(rng, -0.7f, 0.7f))).normalized;
                NestBranch(b, rng, to, d, len * Range(rng, 0.55f, 0.75f), r * 0.65f, depth - 1, tips);
            }
        }

        // An orb web: frame threads anchored to `anchors`, radii, the capture spiral from the free zone
        // outward, the dense hub, dew drops, the spider head down at the hub
        static void NestOrbWeb(Builder b, System.Random rng, Vector3 hub, Vector3 e1, Vector3 e2, float R, float size, Vector3[] anchors)
        {
            float w = 0.0013f * size;
            // the frame: an irregular polygon round the hub, larger below (webs hang so)
            const int nf = 6;
            var frame = new Vector3[nf];
            for (int k = 0; k < nf; k++)
            {
                float a = (k + Range(rng, -0.15f, 0.15f)) * Mathf.PI * 2f / nf + 0.3f;
                float rr = R * Range(rng, 0.92f, 1.08f) * (Mathf.Sin(a) < 0f ? 1.2f : 1f);
                frame[k] = hub + (e1 * Mathf.Cos(a) + e2 * Mathf.Sin(a)) * rr;
            }
            for (int k = 0; k < nf; k++) NestThread(b, frame[k], frame[(k + 1) % nf], w * 1.3f, Silk);
            // anchor lines from the frame to the plants and the ground
            foreach (var an in anchors)
            {
                var best = frame[0];
                foreach (var f in frame) if ((f - an).sqrMagnitude < (best - an).sqrMagnitude) best = f;
                NestThread(b, best, an, w * 1.3f, Silk);
            }
            // where a ray from the hub meets the frame
            Vector3 Edge(float a)
            {
                var dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                float bestT = R * 1.3f;
                for (int k = 0; k < nf; k++)
                {
                    var p0 = new Vector2(Vector3.Dot(frame[k] - hub, e1), Vector3.Dot(frame[k] - hub, e2));
                    var p1 = new Vector2(Vector3.Dot(frame[(k + 1) % nf] - hub, e1), Vector3.Dot(frame[(k + 1) % nf] - hub, e2));
                    var s = p1 - p0;
                    float den = dir.x * s.y - dir.y * s.x;
                    if (Mathf.Abs(den) < 1e-6f) continue;
                    float t = (p0.x * s.y - p0.y * s.x) / den, u = (p0.x * dir.y - p0.y * dir.x) / den;
                    if (t > 0f && u >= 0f && u <= 1f) bestT = Mathf.Min(bestT, t);
                }
                return hub + (e1 * dir.x + e2 * dir.y) * bestT;
            }
            const int nr = 22;
            var ang = new float[nr]; var ends = new Vector3[nr];
            for (int k = 0; k < nr; k++)
            {
                ang[k] = (k + Range(rng, -0.2f, 0.2f)) * Mathf.PI * 2f / nr;
                ends[k] = Edge(ang[k]);
                NestThread(b, hub, ends[k], w, Silk);
            }
            Vector3 On(int k, float f) => Vector3.Lerp(hub, ends[((k % nr) + nr) % nr], f);
            // the hub: a dense, irregular little spiral; then the free zone; then the capture spiral
            int turns = 19;
            var drops = new List<(Vector3, Vector3)>();
            for (int s = 0; s < turns * nr; s++)
            {
                float f0 = Mathf.Lerp(0.24f, 0.97f, Mathf.Pow(s / (float)(turns * nr), 0.9f));
                float f1 = Mathf.Lerp(0.24f, 0.97f, Mathf.Pow((s + 1) / (float)(turns * nr), 0.9f));
                var a = On(s, f0); var c = On(s + 1, f1);
                NestThread(b, a, c, w * 0.7f, Silk * 0.85f);
                if (Hash01(a * 53f) > 0.8f) drops.Add((a, c));
            }
            for (int s = 0; s < 6 * nr; s++)
            {
                float f0 = 0.02f + 0.1f * s / (6f * nr), f1 = 0.02f + 0.1f * (s + 1) / (6f * nr);
                NestThread(b, On(s, f0 * Range(rng, 0.85f, 1.15f)), On(s + 1, f1 * Range(rng, 0.85f, 1.15f)), w * 0.8f, Silk);
            }
            foreach (var (a, c) in drops)
                NestBead(b, Vector3.Lerp(a, c, Range(rng, 0.2f, 0.8f)), e1, Vector3.Cross(e1, e2), Range(rng, 0.0026f, 0.0045f) * size, Range(rng, 0.0026f, 0.0045f) * size, NestDew);
            // the spider: Araneus, head down, the cross on its back facing out
            var nrm = Vector3.Cross(e1, e2).normalized;
            var body = hub + nrm * 0.006f * size;
            AddBlob(b, rng, body + e2 * 0.012f * size, 0.017f * size, 0.75f, 1, new Color(0.56f, 0.36f, 0.18f));        // abdomen (above: head down)
            AddBlob(b, rng, body - e2 * 0.01f * size, 0.009f * size, 0.7f, 1, new Color(0.38f, 0.25f, 0.13f));          // cephalothorax
            for (int k = 0; k < 5; k++) // the white cross
            {
                var cpos = body + e2 * 0.012f * size + nrm * 0.013f * size + (k == 0 ? Vector3.zero : k == 1 ? e2 : k == 2 ? -e2 : k == 3 ? e1 : -e1) * 0.006f * size;
                NestBead(b, cpos, e1, nrm, 0.0028f * size, 0.0018f * size, new Color(1.05f, 1.02f, 0.95f));
            }
            for (int k = 0; k < 8; k++)
            {
                float side = k < 4 ? -1f : 1f; int i = k % 4;
                var hip = body - e2 * 0.01f * size + e1 * side * 0.006f * size;
                float a = Mathf.Lerp(-1.3f, 1.2f, i / 3f);
                var knee = hip + (e1 * side * Mathf.Cos(a) - e2 * Mathf.Sin(a)) * 0.02f * size + nrm * 0.008f * size;
                var tip = knee + (e1 * side * Mathf.Cos(a * 1.2f) - e2 * Mathf.Sin(a * 1.2f)) * 0.024f * size - nrm * 0.008f * size;
                AddLimb(b, hip, knee, 0.0018f * size, 0.0015f * size, new Color(0.5f, 0.34f, 0.18f));
                AddLimb(b, knee, tip, 0.0015f * size, 0.0008f * size, new Color(0.3f, 0.2f, 0.11f));
            }
        }

        // A funnel-weaver's sheet: a dished mat of crossing threads over the grass, dew on it, its
        // funnel retreat going down into the tuft
        static void NestSheetWeb(Builder b, System.Random rng, Vector3 centre, float r, float size)
        {
            float w = 0.0012f * size;
            Vector3 P(float a, float d) => centre + new Vector3(Mathf.Cos(a) * d, -0.015f * size * (1f - d / r) + 0.004f * size * Mathf.Sin(a * 3f), Mathf.Sin(a) * d * 0.8f);
            var funnel = P(0f, 0f) - Vector3.up * 0.004f * size;
            for (int k = 0; k < 18; k++) NestThread(b, funnel, P(k * Mathf.PI * 2f / 18f, r * Range(rng, 0.8f, 1.05f)), w, Silk * 0.9f);
            for (int ring = 1; ring <= 6; ring++)
                for (int k = 0; k < 18; k++)
                {
                    float d = r * ring / 6.5f;
                    NestThread(b, P(k * Mathf.PI * 2f / 18f, d), P((k + 1) * Mathf.PI * 2f / 18f, d), w, Silk * 0.9f);
                }
            for (int k = 0; k < 24; k++) // the tangle of crossing threads
                NestThread(b, P(Range(rng, 0f, 6.3f), r * Range(rng, 0.2f, 1f)), P(Range(rng, 0f, 6.3f), r * Range(rng, 0.2f, 1f)), w * 0.8f, Silk * 0.85f);
            for (int k = 0; k < 60; k++)
                NestBead(b, P(Range(rng, 0f, 6.3f), r * Mathf.Sqrt(Range(rng, 0f, 1f))) + Vector3.up * 0.002f * size, Vector3.right, Vector3.up,
                         Range(rng, 0.002f, 0.0035f) * size, Range(rng, 0.0015f, 0.0025f) * size, NestDew);
            // the funnel: a silk tube leading down into the grass
            var tube = new[] { funnel, funnel + new Vector3(-0.01f, -0.025f, 0.015f) * size, funnel + new Vector3(-0.02f, -0.055f, 0.02f) * size };
            NestTube(b, tube, 12, Vector3.zero, size, (v, th, q) => (0.016f * size * (1f - 0.6f * v), Silk * (0.75f - 0.4f * v)));
        }

        // ---------- Glowworm grotto ----------

        static void FineGlowwormGrotto(Builder b, System.Random rng, float size)
        {
            int from = b.VertexCount;
            var off = NestOffset(rng);
            // the cave: a tunnel arch going in from its mouth at z0 (facing the camera, south), the hill over it
            float z0 = -0.28f * size, depth = 0.62f * size;
            float Wi(float t) => 0.3f * size * Mathf.Sqrt(Mathf.Max(0f, 1f - t * t)) + 0.01f * size;
            float Hi(float t) => 0.27f * size * Mathf.Pow(Mathf.Max(0f, 1f - Mathf.Pow(t, 1.6f)), 0.6f) + 0.01f * size;
            // limestone: lumpy, cracked, in beds that weather into ledges
            float Rock(Vector3 q) => size * (0.03f * NestNoise(q + off, 4f / size) + 0.02f * (1f - Mathf.Abs(NestNoise(q + off * 1.4f, 7f / size)))
                                             + 0.008f * NestNoise(q + off, 18f / size) + 0.004f * NestNoise(q + off * 0.3f, 40f / size)
                                             + 0.03f * NestTerrace(q.y * 16f / size + 0.7f * NestNoise(q + off, 2.5f / size)));
            float Dark(float t) => Mathf.Lerp(0.6f, 0.1f, Mathf.SmoothStep(0f, 0.55f, t));
            const int nphi = 60, nt = 36;
            var pin = new Vector3[nphi, nt]; var cin = new Color[nphi, nt]; var axin = new Vector3[nphi, nt];
            for (int j = 0; j < nt; j++)
            {
                float t = j / (nt - 1f);
                for (int i = 0; i < nphi; i++)
                {
                    float phi = Mathf.PI * i / (nphi - 1f);
                    var ax = new Vector3(0f, 0f, z0 + depth * t);
                    var d = new Vector3(Mathf.Cos(phi) * Wi(t), Mathf.Sin(phi) * Hi(t), 0f);
                    var q = ax + d;
                    float n = Rock(q);
                    pin[i, j] = q - new Vector3(Mathf.Cos(phi), Mathf.Sin(phi), 0f) * n + Vector3.up * (i == 0 || i == nphi - 1 ? -0.01f * size : 0f);
                    axin[i, j] = ax + Vector3.up * 0.02f * size;
                    var col = NestLimestone * 0.7f * (0.85f + 0.3f * Hash01(q * 23f));
                    if (NestNoise(q + off, 9f / size) > 0.25f) col = Color.Lerp(col, NestFlowstone, 0.6f);
                    cin[i, j] = col * Dark(t);
                }
            }
            NestSheet(b, pin, cin, false, (i, j) => axin[i, j] - pin[i, j]); // faces inward
            // the hill over it, closing at the back
            const int nphiO = 72, ntO = 34;
            var po = new Vector3[nphiO, ntO]; var co = new Color[nphiO, ntO]; var axo = new Vector3[nphiO, ntO];
            for (int j = 0; j < ntO; j++)
            {
                float t = j / (ntO - 1f) * 1.3f; // past 1: the back of the hill coming down
                float back = Mathf.Clamp01((t - 0.75f) / 0.55f);
                float Wo = 0.52f * size * Mathf.Sqrt(Mathf.Max(0f, 1f - back * back)) + 0.005f * size;
                float Ho = 0.46f * size * Mathf.Sqrt(Mathf.Max(0f, 1f - back * back)) * (1f - 0.15f * t) + 0.005f * size;
                for (int i = 0; i < nphiO; i++)
                {
                    float phi = Mathf.Lerp(-0.08f, Mathf.PI + 0.08f, i / (nphiO - 1f));
                    var ax = new Vector3(0f, 0f, z0 + depth * Mathf.Min(t, 1.3f) * 0.85f);
                    var dir = new Vector3(Mathf.Cos(phi), Mathf.Sin(phi), 0f);
                    var q = ax + new Vector3(dir.x * Wo, Mathf.Max(dir.y, -0.1f) * Ho, 0f);
                    float n = Rock(q) * 1.6f;
                    po[i, j] = q + dir * n;
                    axo[i, j] = ax;
                    var col = NestLimestone * (0.8f + 0.3f * Hash01(q * 19f)) * (1f - 0.25f * Mathf.Clamp01(NestNoise(q + off, 6f / size) + 0.3f));
                    // dark streaks where water runs down, grey weathering and darker damp hollows over the top
                    col *= 1f - 0.3f * Mathf.Clamp01(Mathf.Abs(Mathf.Sin(phi * 9f + 2f * NestNoise(q + off, 3f / size))) - 0.6f) * 2.5f;
                    float damp = Mathf.Sin(phi) * 0.5f + 0.55f * NestNoise(q + off * 0.7f, 6f / size) + 0.25f * NestNoise(q + off, 15f / size);
                    if (damp > 0.45f) col = Color.Lerp(col, new Color(0.40f, 0.40f, 0.37f) * (0.85f + 0.3f * Hash01(q * 7f)), 0.6f * Mathf.Clamp01((damp - 0.45f) * 4f));
                    if (j == 0) col *= 0.9f;
                    co[i, j] = col;
                }
            }
            NestSheet(b, po, co, false, (i, j) => po[i, j] - axo[i, j] + Vector3.up * 0.1f * size);
            // the mouth: rock between the arch's edge and the hill's front
            const int nm = 6;
            var pm = new Vector3[nphi, nm]; var cm = new Color[nphi, nm];
            for (int j = 0; j < nm; j++)
            {
                float s = j / (nm - 1f);
                for (int i = 0; i < nphi; i++)
                {
                    float phi = Mathf.PI * i / (nphi - 1f);
                    int io = Mathf.RoundToInt(Mathf.InverseLerp(-0.08f, Mathf.PI + 0.08f, phi) * (nphiO - 1));
                    var q = Vector3.Lerp(pin[i, 0], po[io, 0], s) - Vector3.forward * 0.03f * size * Mathf.Sin(s * Mathf.PI);
                    q += Vector3.back * Rock(q) * Mathf.Sin(s * Mathf.PI);
                    pm[i, j] = q;
                    cm[i, j] = Color.Lerp(cin[i, 0], co[io, 0], s) * (0.85f + 0.2f * Hash01(q * 31f));
                }
            }
            NestSheet(b, pm, cm, false, (i, j) => Vector3.back + Vector3.up * 0.2f);
            // the cave floor: wet, dark, a still pool catching the lights
            NestPatch(b, new Vector3(0f, 0f, z0 + 0.2f * size), 0.3f * size, 14, 60, off, (p, r) =>
            {
                float t = Mathf.Clamp01((p.z - z0) / depth);
                float y = 0.004f * size + 0.005f * size * NestNoise(p + off, 12f / size);
                var c = NestCaveFloor * (0.8f + 0.3f * Hash01(p * 27f)) * Mathf.Lerp(1f, 0.4f, t);
                if (NestNoise(p + off * 2f, 5f / size) > 0.15f) { c = new Color(0.04f, 0.07f, 0.09f); y = 0.002f * size; }
                return (y, c);
            });
            // stalactites from the roof, a few stalagmites under them
            for (int k = 0; k < 46; k++)
            {
                float t = Range(rng, 0.04f, 0.75f), phi = Range(rng, 0.25f, 0.75f) * Mathf.PI;
                var top = new Vector3(Mathf.Cos(phi) * Wi(t) * 0.9f, Mathf.Sin(phi) * Hi(t) * 0.92f, z0 + depth * t);
                float len = Range(rng, 0.015f, 0.07f) * size * Mathf.Sin(phi);
                var tip = top - Vector3.up * len;
                NestTube(b, new[] { top + Vector3.up * 0.01f * size, Vector3.Lerp(top, tip, 0.5f), tip }, 6, off, size,
                         (v, th, q) => (Range(rng, 0.005f, 0.012f) * size * (1f - 0.92f * v), NestFlowstone * Dark(t) * 1.2f));
                if (k % 4 == 0 && t < 0.6f)
                    AddCone(b, rng, new Vector3(tip.x, 0f, tip.z), 0.012f * size, Range(rng, 0.015f, 0.035f) * size, NestFlowstone * Dark(t));
            }
            // the glowworms: lights over the roof, each with its fishing lines of beaded silk
            for (int k = 0; k < 150; k++)
            {
                float t = Mathf.Pow(Range(rng, 0f, 1f), 1.3f) * 0.85f, phi = Range(rng, 0.12f, 0.88f) * Mathf.PI;
                var at = new Vector3(Mathf.Cos(phi) * Wi(t) * 0.86f, Mathf.Sin(phi) * Hi(t) * 0.88f, z0 + depth * t);
                NestBead(b, at, Vector3.right, Vector3.up, Range(rng, 0.003f, 0.0055f) * size, Range(rng, 0.0025f, 0.004f) * size, Glow * Range(rng, 0.9f, 1.2f));
                for (int l = 0, nl = rng.Next(1, 3); l < nl; l++)
                {
                    float len = Range(rng, 0.03f, 0.12f) * size * Mathf.Sin(phi) * (1.2f - t);
                    var p0 = at + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.004f * size;
                    var p1 = p0 - Vector3.up * len;
                    NestThread(b, p0, p1, 0.0008f * size, NestGlowLine * 0.5f);
                    for (float y = 0.008f * size; y < len; y += Range(rng, 0.006f, 0.011f) * size)
                        NestTetra(b, p0 - Vector3.up * y, Range(rng, 0.0014f, 0.0024f) * size, NestGlowLine * Mathf.Lerp(1f, 0.6f, y / len));
                }
            }
            // roots hanging over the lip, boulders fallen in front of the mouth
            for (int k = 0; k < 7; k++)
            {
                float phi = Range(rng, 0.25f, 0.75f) * Mathf.PI;
                var top = new Vector3(Mathf.Cos(phi) * 0.32f * size, Mathf.Sin(phi) * 0.34f * size, z0 - 0.02f * size);
                var pts = new[] { top, top + new Vector3(Range(rng, -0.02f, 0.02f), -0.06f, -0.01f) * size, top + new Vector3(Range(rng, -0.03f, 0.03f), -Range(rng, 0.1f, 0.18f), -0.005f) * size };
                NestTube(b, pts, 6, off, size, (v, th, q) => (0.004f * size * (1f - 0.7f * v), new Color(0.36f, 0.27f, 0.18f)));
            }
            for (int k = 0; k < 9; k++)
            {
                float a = Range(rng, -0.9f, 0.9f) - Mathf.PI * 0.5f, d = Range(rng, 0.34f, 0.46f) * size;
                AddBlob(b, rng, new Vector3(Mathf.Cos(a) * d, 0f, Mathf.Sin(a) * d * 0.8f), Range(rng, 0.025f, 0.06f) * size, 0.7f, 1, Shade(rng, NestLimestone * 0.85f, 0.1f), true);
            }
            NestPreview(b, from);
        }

        // ---------- Building blocks ----------

        // Steps: s rounded to whole numbers with smooth risers, minus s (continuous, within ±0.5)
        static float NestTerrace(float s)
        {
            float f = Mathf.Floor(s);
            return f + Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.65f, 1f, s - f)) - s;
        }

        static Vector3 NestOffset(System.Random rng) => new(Range(rng, 0f, 100f), Range(rng, 0f, 100f), Range(rng, 0f, 100f));

        // Smooth 3D noise, about -1..1, at frequency f
        static float NestNoise(Vector3 p, float f)
        {
            float a = Mathf.PerlinNoise(p.x * f + 17.3f, p.z * f + 3.1f);
            float c = Mathf.PerlinNoise(p.y * f + 41.7f, p.x * f + 9.4f);
            float d = Mathf.PerlinNoise(p.z * f + 5.9f, p.y * f + 27.2f);
            return (a + c + d - 1.5f) * 1.6f;
        }

        // A smooth surface over a grid of points (nu across, nv along; `wrap`: closed across), shared
        // vertices with normals from the grid. Which side is out is decided once for the whole sheet
        // (the side `outward` points to on most of it), so folds in a rough surface don't punch holes.
        static void NestSheet(Builder b, Vector3[,] p, Color[,] c, bool wrap, System.Func<int, int, Vector3> outward)
        {
            int nu = p.GetLength(0), nv = p.GetLength(1);
            var nrm = new Vector3[nu, nv];
            float vote = 0f;
            for (int i = 0; i < nu; i++)
            for (int j = 0; j < nv; j++)
            {
                int i0 = wrap ? (i - 1 + nu) % nu : Mathf.Max(i - 1, 0), i1 = wrap ? (i + 1) % nu : Mathf.Min(i + 1, nu - 1);
                int j0 = Mathf.Max(j - 1, 0), j1 = Mathf.Min(j + 1, nv - 1);
                nrm[i, j] = Vector3.Cross(p[i1, j] - p[i0, j], p[i, j1] - p[i, j0]);
                vote += Mathf.Sign(Vector3.Dot(nrm[i, j], outward(i, j)));
            }
            float sign = vote < 0f ? -1f : 1f;
            var idx = new int[nu, nv];
            for (int i = 0; i < nu; i++)
            for (int j = 0; j < nv; j++)
            {
                var n = nrm[i, j] * sign;
                n = n.sqrMagnitude < 1e-14f ? outward(i, j).normalized : n.normalized;
                nrm[i, j] = n;
                idx[i, j] = b.AddVertex(p[i, j], n, c[i, j]);
            }
            int iu = wrap ? nu : nu - 1;
            for (int i = 0; i < iu; i++)
            for (int j = 0; j < nv - 1; j++)
            {
                int i2 = (i + 1) % nu;
                NestSheetTri(b, p[i, j], p[i2, j], p[i2, j + 1], idx[i, j], idx[i2, j], idx[i2, j + 1], sign);
                NestSheetTri(b, p[i, j], p[i2, j + 1], p[i, j + 1], idx[i, j], idx[i2, j + 1], idx[i, j + 1], sign);
            }
        }

        // One triangle of a sheet, wound the way the grid runs (sign: which way is out)
        static void NestSheetTri(Builder b, Vector3 a, Vector3 c, Vector3 d, int ia, int ic, int id, float sign)
        {
            // grid order (u, then v) gives Cross(c - a, d - a) along +normal; `inside` on the other side keeps it
            var g = Vector3.Cross(c - a, d - a) * sign;
            if (g.sqrMagnitude < 1e-16f) return;
            var m = (a + c + d) / 3f;
            if (sign > 0f) b.AddSharedTri(ia, ic, id, m - g.normalized * 1e-3f);
            else b.AddSharedTri(ia, id, ic, m - g.normalized * 1e-3f);
        }

        // A round, roughly level patch about `centre` (rings out to radius r): height and colour from f(point, distance)
        // (`ragged`: how much the edge wanders in and out, so it doesn't end in a circle)
        static void NestPatch(Builder b, Vector3 centre, float r, int rings, int segs, Vector3 off, System.Func<Vector3, float, (float, Color)> f, float ragged = 0f, bool sink = false)
        {
            var p = new Vector3[segs, rings + 1]; var c = new Color[segs, rings + 1];
            for (int j = 0; j <= rings; j++)
            for (int i = 0; i < segs; i++)
            {
                float a = i * Mathf.PI * 2f / segs;
                float edge = 1f + ragged * NestNoise(new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * 1.3f + off, 1f);
                float d = r * edge * Mathf.Pow(j / (float)rings, 0.85f);
                var q = centre + new Vector3(Mathf.Cos(a) * d, 0f, Mathf.Sin(a) * d);
                var (y, col) = f(q, d);
                if (sink && j == rings) y = -0.012f * r; // the edge goes down into the ground, so the patch has no rim
                p[i, j] = new Vector3(q.x, centre.y + y, q.z);
                c[i, j] = col;
            }
            NestSheet(b, p, c, true, (i, j) => Vector3.up);
        }

        // A tube along `path` with `sides` round it: radius and colour from f(along 0..1, angle, point)
        static void NestTube(Builder b, Vector3[] path, int sides, Vector3 off, float size, System.Func<float, float, Vector3, (float, Color)> f)
        {
            int nv = path.Length;
            var p = new Vector3[sides, nv]; var c = new Color[sides, nv];
            var t0 = (path[1] - path[0]).normalized;
            var u = Vector3.Cross(t0, Mathf.Abs(t0.y) < 0.95f ? Vector3.up : Vector3.right).normalized;
            for (int j = 0; j < nv; j++)
            {
                var t = (path[Mathf.Min(j + 1, nv - 1)] - path[Mathf.Max(j - 1, 0)]).normalized;
                u = Vector3.ProjectOnPlane(u, t).normalized; // carried along without twisting
                var v = Vector3.Cross(t, u);
                float s = j / (nv - 1f);
                for (int i = 0; i < sides; i++)
                {
                    float th = i * Mathf.PI * 2f / sides;
                    // the angle measured in the world's frame for vertical tubes (so "south" means south)
                    var dir = u * Mathf.Cos(th) + v * Mathf.Sin(th);
                    float worldTh = Mathf.Atan2(dir.z, dir.x);
                    var (r, col) = f(s, worldTh, path[j] + dir * 0.05f * size);
                    p[i, j] = path[j] + dir * r;
                    c[i, j] = col;
                }
            }
            NestSheet(b, p, c, true, (i, j) => p[i, j] - path[j]);
        }

        // A tuft of grass: curved blades, dry straw and green
        static void NestTuft(Builder b, System.Random rng, Vector3 root, float h, float size, int blades, float green = 0.35f)
        {
            for (int k = 0; k < blades; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), lean = Range(rng, 0.1f, 0.5f);
                var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                float hh = h * Range(rng, 0.6f, 1.1f);
                var r0 = root + dir * Range(rng, 0f, 0.008f) * size;
                var mid = r0 + Vector3.up * hh * 0.55f + dir * hh * lean * 0.3f;
                var tip = r0 + Vector3.up * hh * (1f - lean * 0.3f) + dir * hh * lean;
                var col = Color.Lerp(NestDryGrass, NestGreenGrass, Hash01(r0 * 11f + dir) < green ? 1f : 0.2f) * Range(rng, 0.85f, 1.1f);
                var side = Vector3.Cross(dir, Vector3.up) * 0.0028f * size;
                NestTri2(b, r0 - side, r0 + side, mid + side * 0.7f, col * 0.8f);
                NestTri2(b, r0 - side, mid + side * 0.7f, mid - side * 0.7f, col * 0.8f);
                NestTri2(b, mid - side * 0.7f, mid + side * 0.7f, tip, col);
            }
        }

        // A triangle seen from both sides, its normals bent up toward the sky (grass blades lit like
        // the ground they stand on rather than edge-on to the sun)
        static void NestTri2(Builder b, Vector3 a, Vector3 c, Vector3 d, Color col)
        {
            var n = Vector3.Cross(c - a, d - a).normalized;
            var m = (a + c + d) / 3f;
            var n0 = (n * 0.45f + Vector3.up).normalized; var n1 = (-n * 0.45f + Vector3.up).normalized;
            b.AddSmoothTri(a, c, d, n0, n0, n0, col, col, col, m - n * 0.01f);
            b.AddSmoothTri(a, c, d, n1, n1, n1, col * 0.92f, col * 0.92f, col * 0.92f, m + n * 0.01f);
        }

        // A thin flat sliver lying on a surface with normal n, from a to c (needles, ants)
        static void NestFlake(Builder b, Vector3 a, Vector3 c, Vector3 n, float w, Color col)
        {
            var side = Vector3.Cross(c - a, n).normalized * w;
            var m = (a + c) * 0.5f;
            var inside = m - n * 0.01f;
            b.AddTri(a, m + side, c, col, inside);
            b.AddTri(a, c, m - side, col * 0.9f, inside);
        }

        // A thread from a to c: a thin three-sided prism
        static void NestThread(Builder b, Vector3 a, Vector3 c, float w, Color col)
        {
            var ax = (c - a).normalized;
            var u = Vector3.Cross(ax, Mathf.Abs(ax.y) < 0.95f ? Vector3.up : Vector3.right).normalized;
            var v = Vector3.Cross(ax, u);
            var d0 = u * w; var d1 = (-u * 0.5f + v * 0.866f) * w; var d2 = (-u * 0.5f - v * 0.866f) * w;
            var m = (a + c) * 0.5f;
            b.AddQuad(a + d0, c + d0, c + d1, a + d1, col, m);
            b.AddQuad(a + d1, c + d1, c + d2, a + d2, col, m);
            b.AddQuad(a + d2, c + d2, c + d0, a + d0, col, m);
        }

        // A small faceted bead (an octahedron): half-length l along `along`, half-width w
        static void NestBead(Builder b, Vector3 p, Vector3 along, Vector3 n, float l, float w, Color col)
        {
            along = along.normalized;
            var side = Vector3.Cross(along, n).normalized;
            var up = Vector3.Cross(side, along).normalized;
            var pts = new[] { p + along * l, p - along * l, p + side * w, p - side * w, p + up * w, p - up * w };
            int[] f = { 0, 2, 4, 0, 4, 3, 0, 3, 5, 0, 5, 2, 1, 4, 2, 1, 3, 4, 1, 5, 3, 1, 2, 5 };
            for (int k = 0; k < f.Length; k += 3)
                b.AddTri(pts[f[k]], pts[f[k + 1]], pts[f[k + 2]], col * (k < 12 ? 1f : 0.85f), p);
        }

        // A tiny droplet: a tetrahedron
        static void NestTetra(Builder b, Vector3 p, float r, Color col)
        {
            var a = p + Vector3.up * r; var c = p + new Vector3(0.94f, -0.33f, 0f) * r;
            var d = p + new Vector3(-0.47f, -0.33f, 0.82f) * r; var e = p + new Vector3(-0.47f, -0.33f, -0.82f) * r;
            b.AddTri(a, c, d, col, p); b.AddTri(a, d, e, col, p); b.AddTri(a, e, c, col, p); b.AddTri(c, e, d, col * 0.8f, p);
        }

        // Turns what was built since `from` by NestPreviewYaw about y (to look at it from the game's side in a preview)
        static void NestPreview(Builder b, int from)
        {
            if (NestPreviewYaw == 0f) return;
            var q = Quaternion.Euler(0f, NestPreviewYaw, 0f);
            for (int i = from; i < b.VertexCount; i++) b.SetVertex(i, q * b.Vertex(i), q * b.Normal(i));
        }
    }
}
