using System.Collections.Generic;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    // Detailed models of the bioworks of insects and spiders (BioworkMeshes.CreateBiowork), each in
    // the form its builder (BioworkLook) really builds; without one, the generic form:
    //   termite_mound   a Macrotermes cathedral mound: a fluted, buttressed tower of red laterite with
    //                   fused side spires, rain runnels and patches of fresh dark repairs, satellite
    //                   mounds and an apron of washed-down soil round its foot. Nasutitermes: a taller,
    //                   slimmer ochre pillar crowned with pinnacles, in spinifex; Mastotermes: a low,
    //                   broad heap of earth and carton over the log it eats
    //   ant_nest        a wood ant (Formica rufa) thatch dome of needles and twigs piled against a
    //                   rotting stump, entrance holes, ants on it and along short trails leading off.
    //                   Atta: a huge low cratered mound, leaf-carrying trails; Solenopsis: a domed mound
    //                   of loose soil; army ants: a living bivouac with a raid or an emigration column;
    //                   Titanomyrma: a big earth nest with giant workers; Linepithema: nests under stones
    //                   joined by trails; Monomorium: under the bark of a rotting log; Tapinoma: hollow stems in
    //                   litter; Haidomyrmex: a resin-weeping conifer snag; Colobopsis: a canopy trunk
    //   beehive         an old hollow tree with a knot-hole entrance and an open-air honeybee colony:
    //                   parallel wax combs of hexagonal cells (capped honey above, brood below, new
    //                   white wax at the edge) hanging from a limb, a curtain of bees over them. Apis:
    //                   the combs inside a split hollow trunk; Proplebeia: a resin spout, brood tiers
    //                   and cerumen pots in an amber tree; Melittosphex: burrows in sand among flowers
    //   spider_web      a garden spider's (Araneus) orb web between bare twigs and dry stalks, radii,
    //                   capture spiral, hub and frame, dew drops, the spider head down at the hub; and
    //                   funnel-weavers' (Agelenidae) sheet webs on grass stems. Nephila, Trichonephila:
    //                   huge golden orbs (between shrubs; among horsetails); Attercopus: silk-lined burrows
    //   glowworm_grotto a limestone cave mouth (Arachnocampa, as at Waitomo): weathered rock outside, dark
    //                   inside, stalactites, glowworm lights on the ceiling and their beaded fishing
    //                   lines; Arachnocampa's own adds its stream, tree ferns and ferns
    // All are built on smooth grids of shared vertices (NestSheet) with noise for the irregular
    // surfaces and per-vertex colour, the fine parts (needles, cells, threads, bees) as small facets.
    // No plants of their own but what the work is built on or of (the bees' tree, the web's twigs,
    // the ants' stump and thatch): the tile's own plants are grown round them (Bioworks), on the
    // tile's own ground, which shows round the little ground they make (aprons, spoil).
    public static partial class MapFeatureMeshes
    {
        // Turns the models about y after building (0 in the game: the game camera looks north)
        static readonly float NestPreviewYaw = 0f; // (not const: the turn below would be unreachable code, CS0162)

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

        // The builder's own mound: the cathedral termite's (Nasutitermes triodiae) tall fluted spire in
        // spinifex, the giant termite's (Mastotermes) low, broad nest of earth round the log it eats;
        // others (and none) the generic Macrotermes mound
        static void FineTermiteMound(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int from = b.VertexCount;
            var off = NestOffset(rng);
            if (look.Is("cathedral_termite")) TermiteCathedral(b, rng, size, off, look);
            else if (look.Is("mastotermes_electrodominicus")) TermiteLogNest(b, rng, size, off, look);
            else TermiteMacrotermes(b, rng, size, off);
            NestPreview(b, from);
        }

        // Nasutitermes triodiae: one great pillar, deeply fluted, slimmer and much taller than wide,
        // crowned by a cluster of pinnacles fused to it, paler ochre than laterite; Triodia (spinifex)
        // hummocks round it on the bare red sand, no satellite mounds
        static void TermiteCathedral(Builder b, System.Random rng, float size, Vector3 off, BioworkLook look)
        {
            float H = 1.0f * size;
            var earth = look.Tint(new Color(0.80f, 0.53f, 0.30f), 0.05f);
            NestPatch(b, Vector3.zero, 0.36f * size, 14, 80, off, (p, r) =>
            {
                float t = Mathf.Clamp01(r / (0.4f * size));
                float y = 0.05f * size * Mathf.Pow(1f - t, 2.6f) + 0.006f * size * NestNoise(p + off, 9f / size) * (1f - t);
                var c = Color.Lerp(earth * 0.9f, new Color(0.74f, 0.48f, 0.30f), Mathf.SmoothStep(0.2f, 1f, t)) * (0.9f + 0.18f * Hash01(p * 7.3f));
                return (y, c);
            }, 0.3f, true);
            NestEarthSpire(b, rng, off, Vector3.zero, 0.17f * size, H, rng.Next(10, 13), 0.55f, size, 88, 72, false, default, earth);
            // the pinnacles: tall side spires fused high up the pillar, so its top is a ragged crown
            for (int k = rng.Next(3, 5), i = 0; i < k; i++)
            {
                float a = (i + Range(rng, -0.25f, 0.25f)) * Mathf.PI * 2f / k, d = Range(rng, 0.06f, 0.1f) * size;
                var foot = new Vector3(Mathf.Cos(a) * d, Range(rng, 0.1f, 0.3f) * H, Mathf.Sin(a) * d);
                NestEarthSpire(b, rng, off, foot, Range(rng, 0.07f, 0.1f) * size, Range(rng, 0.5f, 0.68f) * H, rng.Next(5, 8), 0.45f, size, 40, 40, false,
                               new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * Range(rng, 0.03f, 0.06f) * size, earth);
            }
            // buttresses: low fluted shoulders at the foot
            for (int k = rng.Next(3, 5), i = 0; i < k; i++)
            {
                float a = (i + 0.5f + Range(rng, -0.2f, 0.2f)) * Mathf.PI * 2f / k, d = Range(rng, 0.12f, 0.16f) * size;
                NestEarthSpire(b, rng, off, new Vector3(Mathf.Cos(a) * d, -0.01f * size, Mathf.Sin(a) * d), Range(rng, 0.07f, 0.09f) * size, Range(rng, 0.16f, 0.3f) * H,
                               rng.Next(4, 6), 0.4f, size, 32, 22, false, -new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * 0.03f * size, earth);
            }
            // spinifex hummocks
            for (int k = rng.Next(6, 9), i = 0; i < k; i++)
            {
                float a = (i + Range(rng, -0.3f, 0.3f)) * Mathf.PI * 2f / k, d = Range(rng, 0.3f, 0.42f) * size;
                NestHummock(b, rng, new Vector3(Mathf.Cos(a) * d, 0f, Mathf.Sin(a) * d), Range(rng, 0.05f, 0.08f) * size, size);
            }
        }

        // A spinifex (Triodia) hummock: a low dome of grey-green, needle-leaved grass, spikes all over it
        static void NestHummock(Builder b, System.Random rng, Vector3 at, float r, float size)
        {
            var green = Shade(rng, new Color(0.66f, 0.64f, 0.40f), 0.08f);
            AddBlob(b, rng, at + Vector3.up * r * 0.15f, r * 0.9f, 0.5f, 1, green * 0.8f);
            for (int k = 0; k < 46; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), e = Range(rng, 0.15f, 1.3f);
                var dir = new Vector3(Mathf.Cos(a) * Mathf.Cos(e), Mathf.Sin(e), Mathf.Sin(a) * Mathf.Cos(e));
                var root = at + Vector3.up * r * 0.1f + Vector3.Scale(dir, new Vector3(1f, 0.45f, 1f)) * r * 0.6f;
                var side = Vector3.Cross(dir, Vector3.up).normalized * 0.005f * size;
                if (side.sqrMagnitude < 1e-10f) side = Vector3.right * 0.005f * size;
                NestTri2(b, root - side, root + side, root + dir * r * Range(rng, 0.7f, 1.1f), Color.Lerp(green, NestDryGrass, Range(rng, 0f, 0.6f)));
            }
        }

        // Mastotermes: a colony in a fallen log, which it eats from inside, and a low, broad, lumpy nest
        // of dark earth and chewed wood heaped over one end of it, mud galleries running up the log,
        // forest litter round it (the Miocene amber forest of Hispaniola)
        static void TermiteLogNest(Builder b, System.Random rng, float size, Vector3 off, BioworkLook look)
        {
            float R = 0.34f * size, H = 0.16f * size;
            var earth = look.Tint(new Color(0.40f, 0.30f, 0.21f), 0.05f);
            var carton = new Color(0.30f, 0.21f, 0.14f);
            float la = Range(rng, -0.4f, 0.4f);
            var ax = new Vector3(Mathf.Cos(la), 0f, Mathf.Sin(la));
            var centre = -ax * 0.1f * size;
            // the litter round it
            NestPatch(b, centre, 0.46f * size, 8, 80, off, (p, r) =>
            {
                float t = Mathf.Clamp01(r / (0.46f * size));
                var c = Color.Lerp(NestLitter, new Color(0.40f, 0.31f, 0.20f), Hash01(p * 19f)) * (0.85f + 0.2f * NestNoise(p + off, 8f / size));
                return (0.004f * size * (1f - t), c);
            }, 0.3f, true);
            // the log, running out of the nest to the east
            var path = new Vector3[10];
            for (int j = 0; j < path.Length; j++)
            {
                float v = j / (path.Length - 1f);
                path[j] = centre + ax * Mathf.Lerp(-0.08f, 0.5f, v) * size + Vector3.up * (0.045f * size + 0.01f * size * Mathf.Sin(v * 3f));
            }
            NestTube(b, path, 26, off, size, (v, th, q) =>
            {
                float fiss = 0.5f + 0.5f * Mathf.Sin(th * 11f + 3f * NestNoise(q + off, 6f / size));
                float r = 0.05f * size * (1f - 0.15f * v) * (1f - 0.08f * fiss * fiss) + 0.005f * size * NestNoise(q + off, 9f / size);
                var col = NestOldBark * 1.15f * (1f - 0.35f * fiss * fiss) * (0.88f + 0.24f * Hash01(q * 17f));
                if (NestNoise(q + off * 1.3f, 7f / size) > 0.2f) col = Color.Lerp(col, NestDeadWood * 0.8f, 0.6f); // the bark fallen off, the wood eaten to a shell
                return (r, col);
            });
            AddBlob(b, rng, path[path.Length - 1], 0.04f * size, 1f, 1, NestDeadWood * 0.75f, true); // its broken end
            // the nest: a low, wide heap over the log's west end, of many fused lumps, holes between them
            var lumps = new List<Vector4>();
            for (int k = 0; k < 26; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt(Range(rng, 0f, 1f)) * 0.85f * R;
                lumps.Add(new Vector4(centre.x + Mathf.Cos(a) * d, centre.z + Mathf.Sin(a) * d, Range(rng, 0.03f, 0.07f) * size, Range(rng, 0.015f, 0.035f) * size));
            }
            var holes = new List<Vector3>();
            for (int k = 0; k < 8; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.2f, 0.8f) * R;
                holes.Add(new Vector3(centre.x + Mathf.Cos(a) * d, 0f, centre.z + Mathf.Sin(a) * d));
            }
            NestPatch(b, centre, R * 1.1f, 40, 140, off, (p, r) =>
            {
                float t = Mathf.Clamp01(r / R);
                float y = H * Mathf.Pow(1f - t * t, 1.4f) * 0.7f;
                foreach (var l in lumps)
                {
                    float d2 = (new Vector2(p.x - l.x, p.z - l.y)).sqrMagnitude / (l.z * l.z);
                    y += l.w * Mathf.Exp(-d2 * 1.5f) * (1f - t * t);
                }
                y += size * (0.01f * NestNoise(p + off, 8f / size) + 0.005f * NestNoise(p + off * 1.7f, 24f / size)) * (1f - t * t);
                var c = earth * (0.8f + 0.3f * Hash01(p * 13f));
                if (NestNoise(p + off * 2.1f, 9f / size) > 0.15f) c = Color.Lerp(c, carton, 0.75f);                          // chewed-wood carton
                if (NestNoise(p + off * 0.7f, 6f / size) > 0.35f) c = Color.Lerp(c, new Color(0.58f, 0.43f, 0.28f), 0.7f);   // fresh earth
                foreach (var h in holes)
                {
                    float d2 = (new Vector2(p.x - h.x, p.z - h.z)).sqrMagnitude / (0.016f * 0.016f * size * size);
                    if (d2 < 1f) { y -= 0.012f * size * (1f - d2); c = Color.Lerp(c, Hollow, 1.2f * (1f - d2)); }
                }
                return (Mathf.Max(y, 0.003f * size), c);
            }, 0.25f, true);
            // mud galleries: earthen runways winding along the log out of the nest
            var side = Vector3.Cross(ax, Vector3.up);
            Vector3 OnLog(float v, float th)
            {
                float f = Mathf.Clamp01(v) * (path.Length - 1); int j = Mathf.Min((int)f, path.Length - 2);
                return Vector3.Lerp(path[j], path[j + 1], f - j) + (Vector3.up * Mathf.Sin(th) + side * Mathf.Cos(th)) * 0.042f * size;
            }
            for (int k = 0; k < 6; k++)
            {
                float v0 = Range(rng, 0.5f, 0.6f), th = Range(rng, 0.4f, 2.7f), wob = Range(rng, 0f, 6f);
                for (int s = 0; s < 6; s++)
                    AddLimb(b, OnLog(v0 + s * 0.06f, th + 0.4f * Mathf.Sin(s * 0.9f + wob)), OnLog(v0 + (s + 1) * 0.06f, th + 0.4f * Mathf.Sin((s + 1) * 0.9f + wob)),
                            0.008f * size, 0.008f * size, Shade(rng, earth * 1.15f, 0.1f));
            }
        }

        // Macrotermes (the generic mound): a fluted, buttressed tower of red laterite with fused side
        // spires, satellite mounds and an apron of washed-down soil
        static void TermiteMacrotermes(Builder b, System.Random rng, float size, Vector3 off)
        {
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
        }

        // A fluted earth tower from `foot` up `height`: buttress ridges that fade upward, rain runnels,
        // eroded lumps, a lean, a rounded or vented tip
        static void NestEarthSpire(Builder b, System.Random rng, Vector3 off, Vector3 foot, float baseR, float height, int ridges, float ridgeAmp,
                                   float size, int nu, int nv, bool vent, Vector2 lean = default, Color earth = default)
        {
            var ph = new float[ridges]; var amp = new float[ridges]; var w = new float[ridges];
            for (int k = 0; k < ridges; k++) { ph[k] = (k + Range(rng, -0.3f, 0.3f)) / ridges; amp[k] = Range(rng, 0.5f, 1f); w[k] = Range(rng, 0.025f, 0.055f); }
            if (lean == default) lean = new Vector2(Range(rng, -1f, 1f), Range(rng, -1f, 1f)) * 0.05f * size;
            if (earth == default) earth = NestLaterite;
            var repair = earth == NestLaterite ? NestRepair : earth * 0.72f; // fresh, still damp earth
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
                    var col = earth * (0.82f + 0.16f * Mathf.Clamp01(ridge) + 0.12f * n1);
                    col = Color.Lerp(col, new Color(0.78f, 0.62f, 0.48f), 0.18f * Mathf.Clamp01(ridge) * v); // sun-bleached crests
                    col *= 1f - 0.18f * run * run * Mathf.SmoothStep(0.05f, 0.25f, v);
                    if (NestNoise(q + off * 2.3f, 6f / size) > 0.32f) col = Color.Lerp(col, repair, 0.75f);
                    col = Color.Lerp(col, repair * 0.9f, 0.35f * (1f - Mathf.SmoothStep(0f, 0.06f * size, axis[j].y + 0.01f)));
                    col *= 0.93f + 0.14f * Hash01(q * 13.1f);
                    if (vent && v > 0.93f) col = Color.Lerp(col, Hollow, Mathf.InverseLerp(0.93f, 1f, v)); // the open vent at the top
                    c[i, j] = col;
                }
            }
            NestSheet(b, p, c, true, (i, j) => (p[i, j] - axis[j]) + Vector3.up * 0.2f * baseR);
        }

        // ---------- Ant nest ----------

        // The builder's own nest: the leafcutter's huge low mound of cratered subsoil with cleared,
        // leaf-carrying trails; the fire ant's domed mound of loose soil in the grass; the army ants'
        // living bivouac (no nest) and their raid or column; Titanomyrma's big nest of earth and litter
        // with its giant workers; the Argentine ant's supercolony under stones linked by trails; the
        // Pharaoh ant's colony under the loose bark of a rotting log; the ghost ant's hollow twigs and dead leaves; the
        // hell ant's nest at the foot of a resin-weeping conifer snag; the exploding ant's nest up a
        // trunk in the canopy; others (and none) the generic wood ant thatch dome
        static void FineAntNest(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int from = b.VertexCount;
            var off = NestOffset(rng);
            if (look.Is("atta_cephalotes")) AntLeafcutterMound(b, rng, size, off, look);
            else if (look.Is("solenopsis_invicta")) AntFireMound(b, rng, size, off, look);
            else if (look.Is("eciton_burchellii")) AntBivouac(b, rng, size, off, look, true);
            else if (look.Is("neivamyrmex_ectopus")) AntBivouac(b, rng, size, off, look, false);
            else if (look.Is("titanomyrma_gigantea")) AntGiantNest(b, rng, size, off, look);
            else if (look.Is("linepithema_humile")) AntSupercolony(b, rng, size, off, look);
            else if (look.Is("monomorium_pharaonis")) AntBarkNest(b, rng, size, off, look);
            else if (look.Is("tapinoma_melanocephalum")) AntTwigNest(b, rng, size, off, look);
            else if (look.Is("haidomyrmex_cerberus")) AntResinSnag(b, rng, size, off, look);
            else if (look.Is("colobopsis_explodens")) AntCanopyTrunk(b, rng, size, off, look);
            else AntThatchDome(b, rng, size, off);
            NestPreview(b, from);
        }

        // Formica (the generic nest): a thatch dome of needles and twigs against a stump, ants on it
        // and along short trails
        static void AntThatchDome(Builder b, System.Random rng, float size, Vector3 off)
        {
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
        }

        // Atta: a huge, low mound of bare subsoil the colony has carried up, many crater entrances, a
        // dump of spent fungus garden at one side, and cleared trails running off it on which the
        // workers carry their bits of leaf home
        static void AntLeafcutterMound(Builder b, System.Random rng, float size, Vector3 off, BioworkLook look)
        {
            float R = 0.4f * size, H = 0.08f * size;
            var soil = look.Tint(new Color(0.74f, 0.42f, 0.24f), 0.05f);
            var craters = new List<Vector4>(); // x, z, rim radius, rim height
            for (int k = 0; k < 18; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt(Range(rng, 0.02f, 1f)) * 0.85f * R;
                craters.Add(new Vector4(Mathf.Cos(a) * d, Mathf.Sin(a) * d, Range(rng, 0.022f, 0.04f) * size, Range(rng, 0.01f, 0.02f) * size));
            }
            NestPatch(b, Vector3.zero, R * 1.08f, 40, 160, off, (p, r) =>
            {
                float t = Mathf.Clamp01(r / R);
                float y = H * Mathf.Pow(Mathf.Max(0f, 1f - t * t), 0.8f) + size * (0.008f * NestNoise(p + off, 6f / size) + 0.003f * NestNoise(p + off, 20f / size)) * (1f - t);
                var c = soil * (0.86f + 0.2f * Hash01(p * 11f));
                if (NestNoise(p + off * 1.6f, 5f / size) > 0.25f) c = Color.Lerp(c, soil * 0.72f, 0.6f); // older, weathered soil
                foreach (var cr in craters)
                {
                    float d = new Vector2(p.x - cr.x, p.z - cr.y).magnitude / cr.z;
                    if (d > 2f) continue;
                    y += cr.w * Mathf.Exp(-(d - 1f) * (d - 1f) * 6f);         // the rim of fresh spoil
                    c = Color.Lerp(c, soil * 1.12f, Mathf.Exp(-(d - 1f) * (d - 1f) * 4f));
                    if (d < 0.55f) { y -= 0.02f * size * (1f - d / 0.55f); c = Color.Lerp(c, Hollow, Mathf.Clamp01(2f * (1f - d / 0.55f))); }
                }
                return (y, c);
            }, 0.2f, true);
            // the refuse dump: spent garden, grey-brown, at the edge
            float da = Range(rng, 0f, Mathf.PI * 2f);
            var dump = new Vector3(Mathf.Cos(da), 0f, Mathf.Sin(da)) * 0.46f * size;
            NestPatch(b, dump, 0.09f * size, 10, 40, off, (p, r) =>
            {
                float t = Mathf.Clamp01(r / (0.09f * size));
                return (0.035f * size * (1f - t * t) + 0.004f * size * NestNoise(p + off, 30f / size), new Color(0.42f, 0.39f, 0.33f) * (0.8f + 0.35f * Hash01(p * 31f)));
            }, 0.3f, true);
            // the trails: cleared ribbons from the mound's edge out over the ground, each a file of leaf carriers
            for (int k = 0, n = 4; k < n; k++)
            {
                float a = da + Mathf.PI * (0.3f + 1.4f * (k + Range(rng, 0.2f, 0.8f)) / n);
                var pts = NestWander(rng, new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * 0.9f * R, new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * 0.74f * size, 0.06f * size, 12);
                NestRibbon(b, pts, 0.032f * size, new Color(0.64f, 0.46f, 0.32f), 0.003f * size);
                for (int i = 0; i < 80; i++)
                {
                    var (p, dir) = NestAlong(rng, pts, 0.01f * size);
                    p.y = 0.005f * size;
                    bool home = Hash01(p * 9f) > 0.35f; // most carry a leaf toward the nest
                    NestAnt(b, p, Vector3.up, home ? -dir : dir, size, NestAntRed * 1.15f, NestAntRed * 0.9f, 1.3f);
                    if (home)
                    {
                        float h = Hash01(p * 5f);
                        var leaf = h < 0.75f ? Color.Lerp(LeafBit, new Color(0.30f, 0.50f, 0.16f), Hash01(p * 3f)) : h < 0.9f ? new Color(0.78f, 0.74f, 0.30f) : new Color(0.90f, 0.55f, 0.62f);
                        var side = Vector3.Cross(dir, Vector3.up).normalized;
                        var c0 = p + Vector3.up * 0.004f * size;
                        NestTri2(b, c0 - dir * 0.007f * size, c0 + dir * 0.007f * size + side * 0.002f * size, c0 + Vector3.up * 0.014f * size + side * 0.004f * size, leaf);
                    }
                }
            }
            for (int i = 0; i < 160; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt(Range(rng, 0f, 1f)) * 0.9f * R;
                var p = new Vector3(Mathf.Cos(a) * d, H * Mathf.Pow(Mathf.Max(0f, 1f - d * d / (R * R)), 0.8f), Mathf.Sin(a) * d);
                NestAnt(b, p, Vector3.up, new Vector3(Mathf.Cos(i * 2.1f), 0f, Mathf.Sin(i * 2.1f)), size, NestAntRed * 1.15f, NestAntRed * 0.9f, 1.3f);
            }
        }

        // Solenopsis: a tall dome of loose, crumbly worked soil with no open entrance (the ants come
        // and go through tunnels under it), grass growing through it, a couple of young satellite domes,
        // red ants swarming out over it
        static void AntFireMound(Builder b, System.Random rng, float size, Vector3 off, BioworkLook look)
        {
            var soil = look.Tint(new Color(0.56f, 0.45f, 0.33f), 0.05f);
            var domes = new List<Vector4> { new(0f, 0f, 0.2f * size, 0.2f * size) }; // x, z, radius, height
            for (int k = 0, n = rng.Next(2, 4); k < n; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.3f, 0.4f) * size;
                domes.Add(new Vector4(Mathf.Cos(a) * d, Mathf.Sin(a) * d, Range(rng, 0.07f, 0.1f) * size, Range(rng, 0.05f, 0.08f) * size));
            }
            float DomeY(Vector3 p, Vector4 d)
            {
                float t = Mathf.Clamp01(new Vector2(p.x - d.x, p.z - d.y).magnitude / d.z);
                return d.w * Mathf.Pow(Mathf.Max(0f, 1f - t * t), 0.55f) * (1f + 0.15f * NestNoise(p + off, 5f / size))
                       + size * 0.005f * NestNoise(p + off * 1.3f, 30f / size) * (1f - t);
            }
            Color Crumb(Vector3 p)
            {
                float h = Hash01(p * 37f);
                return soil * (h < 0.3f ? 0.72f : h < 0.85f ? 0.95f : 1.2f) * (0.92f + 0.12f * NestNoise(p + off, 9f / size));
            }
            foreach (var d in domes)
            {
                bool main = d.z > 0.15f * size;
                NestPatch(b, new Vector3(d.x, 0f, d.y), d.z * 1.25f, main ? 32 : 12, main ? 120 : 48, off, (p, r) =>
                {
                    float y = DomeY(p, d);
                    var c = Crumb(p);
                    if (r > d.z) c = Color.Lerp(c, soil * 0.85f, 0.5f); // spilled crumbs round it
                    return (Mathf.Max(y, 0.004f * size * (1f - Mathf.Clamp01((r - d.z) / (0.25f * d.z)))), c);
                }, 0.15f, true);
                // grass growing through the soil
                for (int k = 0, n = main ? 12 : 3; k < n; k++)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), r = Mathf.Sqrt(Range(rng, 0.1f, 1f)) * d.z * 0.9f;
                    var q = new Vector3(d.x + Mathf.Cos(a) * r, 0f, d.y + Mathf.Sin(a) * r);
                    q.y = DomeY(q, d) - 0.004f * size;
                    NestTuft(b, rng, q, Range(rng, 0.05f, 0.09f) * size, size, 5, 0.6f);
                }
                // the ants, boiling out over it
                for (int i = 0, n = main ? 320 : 50; i < n; i++)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), r = Mathf.Pow(Range(rng, 0f, 1f), 0.7f) * d.z;
                    var q = new Vector3(d.x + Mathf.Cos(a) * r, 0f, d.y + Mathf.Sin(a) * r);
                    q.y = DomeY(q, d);
                    NestAnt(b, q, Vector3.up, new Vector3(Mathf.Cos(i * 2.7f), 0f, Mathf.Sin(i * 2.7f)), size, new Color(0.58f, 0.24f, 0.10f), new Color(0.36f, 0.14f, 0.07f), 1.1f);
                }
            }
        }

        // Army ants: no nest at all. Eciton: by day a raid fanning out over the litter from its column,
        // and the bivouac of the workers' own linked bodies hanging under a raised fallen log round the
        // queen. Neivamyrmex: a smaller bivouac tucked in the litter by a log, and a long emigration
        // column carrying the brood to the next camp.
        static void AntBivouac(Builder b, System.Random rng, float size, Vector3 off, BioworkLook look, bool raid)
        {
            var fore = look.Tint(raid ? new Color(0.60f, 0.34f, 0.15f) : new Color(0.38f, 0.17f, 0.09f), 0.04f);
            var gaster = fore * 0.7f;
            NestLitterFloor(b, rng, Vector3.zero, 0.48f * size, off, size, 260);
            // the fallen log, raised at its east end on a boulder (Eciton) or lying flat (Neivamyrmex)
            float la = Range(rng, -0.25f, 0.25f);
            var ax = new Vector3(Mathf.Cos(la), 0f, Mathf.Sin(la));
            var c0 = new Vector3(-0.05f, 0f, 0.1f) * size;
            float lift = raid ? 0.16f : 0.02f;
            var path = new Vector3[9];
            for (int j = 0; j < path.Length; j++)
            {
                float v = j / (path.Length - 1f);
                path[j] = c0 + ax * Mathf.Lerp(-0.32f, 0.3f, v) * size + Vector3.up * (0.045f + lift * Mathf.SmoothStep(0.2f, 0.85f, v)) * size;
            }
            if (raid) AddBlob(b, rng, path[7] - Vector3.up * 0.1f * size, 0.08f * size, 0.9f, 1, Shade(rng, NestLimestone * 0.8f, 0.08f), true);
            NestTube(b, path, 28, off, size, (v, th, q) =>
            {
                float fiss = 0.5f + 0.5f * Mathf.Sin(th * 13f + 3f * NestNoise(q + off, 6f / size));
                var col = NestOldBark * (1f - 0.35f * fiss * fiss) * (0.85f + 0.25f * Hash01(q * 17f));
                if (NestNoise(q + off, 4f / size) > 0.2f) col = Color.Lerp(col, new Color(0.30f, 0.40f, 0.22f), 0.55f); // moss
                return (0.055f * size * (1f - 0.12f * v) * (1f - 0.08f * fiss * fiss), col);
            });
            AddBlob(b, rng, path[0], 0.05f * size, 1f, 1, NestDeadWood * 0.7f, true);
            AddBlob(b, rng, path[path.Length - 1], 0.048f * size, 1f, 1, NestDeadWood * 0.7f, true);
            // the bivouac: a lumpy, seething mass of ants
            var under = Vector3.Lerp(path[5], path[6], 0.5f);
            var south = Vector3.Cross(Vector3.up, ax); if (south.z > 0f) south = -south;
            var centre = raid ? new Vector3(under.x, 0f, under.z) + south * 0.05f * size : c0 + ax * 0.05f * size + south * 0.075f * size;
            float rx = (raid ? 0.14f : 0.08f) * size, ry = raid ? under.y + 0.03f * size : 0.065f * size;
            const int nu = 36, nv = 18;
            var pb = new Vector3[nu, nv]; var cb = new Color[nu, nv];
            for (int j = 0; j < nv; j++)
            {
                float v = j / (nv - 1f), el = Mathf.Lerp(-0.05f, Mathf.PI * 0.5f, v);
                for (int i = 0; i < nu; i++)
                {
                    float th = i * Mathf.PI * 2f / nu;
                    var dir = new Vector3(Mathf.Cos(th) * Mathf.Cos(el), Mathf.Sin(el), Mathf.Sin(th) * Mathf.Cos(el));
                    var q = centre + Vector3.Scale(dir, new Vector3(rx, ry, rx * 0.85f));
                    float bulge = 1f + 0.22f * NestNoise(q + off, 14f / size) + 0.08f * NestNoise(q + off, 40f / size);
                    // hanging: a curtain bulging at the bottom, narrower where it clings to the log
                    if (raid) bulge *= 1f - 0.3f * Mathf.SmoothStep(0.5f, 1f, v);
                    pb[i, j] = centre + Vector3.Scale(dir, new Vector3(rx * bulge, ry, rx * 0.85f * bulge));
                    float h = Hash01(q * 71f);
                    cb[i, j] = (h < 0.5f ? fore : h < 0.92f ? gaster * 0.8f : new Color(0.86f, 0.76f, 0.56f)) * (0.85f + 0.2f * NestNoise(q + off, 30f / size));
                }
            }
            NestSheet(b, pb, cb, true, (i, j) => pb[i, j] - centre);
            for (int i = 0; i < 260; i++) // the ants on its surface
            {
                var q = pb[rng.Next(nu), rng.Next(nv)];
                var n = (q - centre).normalized;
                NestAnt(b, q, n, Random3(rng), size, fore, gaster, 1.2f);
            }
            if (raid)
            {
                // chains of linked workers hanging from the log beside the mass
                for (int k = 0; k < 6; k++)
                {
                    var top = Vector3.Lerp(path[4], path[7], Range(rng, 0f, 1f)) - Vector3.up * 0.045f * size;
                    AddLimb(b, top, new Vector3(top.x, Range(rng, 0.02f, 0.08f) * size, top.z) + Random3(rng) * 0.01f * size, 0.005f * size, 0.003f * size, gaster);
                }
                // the raid: a column out to a broad swarm front sweeping the litter
                float a = Mathf.Atan2(-0.8f, Range(rng, -0.6f, 0.6f)) ;
                var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var front = dir * 0.48f * size;
                var col = NestWander(rng, centre + dir * 0.1f * size, front - dir * 0.12f * size, 0.04f * size, 10);
                for (int i = 0; i < 160; i++)
                {
                    var (p, d) = NestAlong(rng, col, 0.006f * size);
                    p.y = 0.006f * size;
                    NestAnt(b, p, Vector3.up, Hash01(p * 9f) > 0.5f ? d : -d, size, fore, gaster, 1.2f);
                }
                var side = Vector3.Cross(Vector3.up, dir);
                for (int i = 0; i < 900; i++)
                {
                    float f = Mathf.Pow(Range(rng, 0f, 1f), 0.5f), w = Range(rng, -1f, 1f) * f;
                    var p = col[col.Length - 1] + dir * f * 0.2f * size + side * w * 0.26f * size;
                    p.y = 0.006f * size;
                    NestAnt(b, p, Vector3.up, dir + side * w + Random3(rng) * 0.8f, size, fore, gaster, 1.2f);
                }
            }
            else
            {
                // the emigration column: a long file, many carrying a white larva or pupa
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var end = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * 0.7f * size;
                var col = NestWander(rng, centre, end - (end - centre).normalized * 0.05f * size, 0.12f * size, 16);
                for (int i = 0; i < 420; i++)
                {
                    var (p, d) = NestAlong(rng, col, 0.008f * size);
                    p.y = 0.006f * size;
                    NestAnt(b, p, Vector3.up, d, size, fore, gaster, 1.2f);
                    if (Hash01(p * 13f) < 0.45f)
                        NestBead(b, p + d * 0.008f * size + Vector3.up * 0.004f * size, d, Vector3.up, 0.004f * size, 0.0025f * size, new Color(1.05f, 1.0f, 0.9f));
                }
            }
        }

        // Titanomyrma: a big nest heaped of dark forest earth and leaf litter in the Eocene forest,
        // wide entrances with their fans of spoil, and the hummingbird-sized workers on it
        static void AntGiantNest(Builder b, System.Random rng, float size, Vector3 off, BioworkLook look)
        {
            float R = 0.34f * size, H = 0.27f * size;
            var earth = look.Tint(new Color(0.34f, 0.26f, 0.18f), 0.05f);
            NestLitterFloor(b, rng, Vector3.zero, 0.5f * size, off, size, 180);
            var holes = new List<Vector4>(); // x, z, angle, radius
            for (int k = 0; k < 6; k++)
            {
                float a = (k + Range(rng, -0.3f, 0.3f)) * Mathf.PI * 2f / 6f, d = Range(rng, 0.35f, 0.7f) * R;
                holes.Add(new Vector4(Mathf.Cos(a) * d, Mathf.Sin(a) * d, a, Range(rng, 0.024f, 0.034f) * size));
            }
            float DomeY(Vector3 p)
            {
                float t = Mathf.Clamp01(new Vector2(p.x, p.z).magnitude / R);
                float y = H * Mathf.Pow(Mathf.Max(0f, 1f - t * t), 0.75f) + size * (0.016f * NestNoise(p + off, 5f / size) + 0.006f * NestNoise(p + off, 16f / size)) * (1f - t * t);
                foreach (var h in holes)
                {
                    float d2 = (new Vector2(p.x - h.x, p.z - h.y)).sqrMagnitude / (h.w * h.w);
                    if (d2 < 1f) y -= 0.03f * size * (1f - d2);
                }
                return Mathf.Max(y, 0.004f * size);
            }
            NestPatch(b, Vector3.zero, R * 1.06f, 36, 130, off, (p, r) =>
            {
                float h = Hash01(p * 23f);
                var c = earth * (0.82f + 0.3f * h);
                if (NestNoise(p + off * 1.4f, 11f / size) > 0.15f) c = Color.Lerp(c, h < 0.5f ? new Color(0.46f, 0.34f, 0.20f) : new Color(0.36f, 0.38f, 0.20f), 0.55f); // pressed leaves
                foreach (var ho in holes)
                {
                    var d = new Vector2(p.x - ho.x, p.z - ho.y);
                    float d2 = d.sqrMagnitude / (ho.w * ho.w);
                    if (d2 < 1f) c = Color.Lerp(c, Hollow, Mathf.Clamp01(1.4f * (1f - d2)));
                    // the fan of fresh spoil below each entrance, down the slope
                    var down = new Vector2(Mathf.Cos(ho.z), Mathf.Sin(ho.z));
                    float along = Vector2.Dot(d, down), across = Mathf.Abs(d.x * down.y - d.y * down.x);
                    if (along > ho.w && along < ho.w * 4f && across < ho.w * (0.6f + 0.3f * along / ho.w)) c = Color.Lerp(c, new Color(0.58f, 0.44f, 0.30f), 0.6f);
                }
                return (DomeY(p), c);
            }, 0.2f, true);
            // the giant workers on the nest and at its entrances
            for (int k = 0; k < 5; k++)
            {
                var h = holes[k];
                float d = new Vector2(h.x, h.y).magnitude + h.w * Range(rng, 1.5f, 3f);
                var p = new Vector3(Mathf.Cos(h.z) * d, 0f, Mathf.Sin(h.z) * d);
                p.y = DomeY(p) - 0.002f * size;
                float yaw = Range(rng, 0f, Mathf.PI * 2f);
                if (!AddBuilderModel(b, look, p, 0.085f * size, yaw, 0f, 0.95f, true))
                    NestAnt(b, p, Vector3.up, new Vector3(Mathf.Cos(yaw), 0f, Mathf.Sin(yaw)), size, new Color(0.20f, 0.14f, 0.10f), new Color(0.12f, 0.09f, 0.07f), 6f);
            }
        }

        // Linepithema: a supercolony, no mound: shallow nests under flat stones all over the ground,
        // little spills of soil at their edges, all joined by busy trails, nest to nest
        static void AntSupercolony(Builder b, System.Random rng, float size, Vector3 off, BioworkLook look)
        {
            var ant = look.Tint(new Color(0.42f, 0.29f, 0.17f), 0.04f);
            var nests = new List<Vector3>();
            for (int k = 0, n = 8; k < n; k++)
            {
                float a = (k + Range(rng, -0.3f, 0.3f)) * Mathf.PI * 2f / (n - 1), d = k == 0 ? 0f : Range(rng, 0.3f, 0.56f) * size;
                nests.Add(new Vector3(Mathf.Cos(a) * d, 0f, Mathf.Sin(a) * d) + (k == 0 ? new Vector3(0.03f, 0f, 0.02f) * size : Vector3.zero));
            }
            var trails = new List<Vector3[]>();
            for (int k = 1; k < nests.Count; k++)
            {
                trails.Add(NestWander(rng, nests[k], nests[0], 0.04f * size, 10));                         // to the middle
                trails.Add(NestWander(rng, nests[k], nests[k % (nests.Count - 1) + 1], 0.04f * size, 10)); // and round to the next
            }
            foreach (var tr in trails)
            {
                NestRibbon(b, tr, 0.012f * size, new Color(0.44f, 0.37f, 0.27f), 0.0015f * size);
                for (int i = 0; i < 70; i++)
                {
                    var (p, d) = NestAlong(rng, tr, 0.004f * size);
                    p.y = 0.004f * size;
                    NestAnt(b, p, Vector3.up, Hash01(p * 9f) > 0.5f ? d : -d, size, ant, ant * 0.8f, 1f);
                }
            }
            foreach (var at in nests)
            {
                float r = Range(rng, 0.045f, 0.075f) * size;
                // the spill of soil and the entrance under the stone's edge, then the stone
                float sa = Range(rng, 0f, Mathf.PI * 2f);
                var lip = at + new Vector3(Mathf.Cos(sa), 0f, Mathf.Sin(sa)) * r * 0.95f;
                NestPatch(b, lip, r * 0.6f, 5, 24, off, (p, d) => (0.008f * size * (1f - d / (r * 0.6f)), new Color(0.62f, 0.52f, 0.38f) * (0.85f + 0.3f * Hash01(p * 41f))), 0.3f, true);
                AddBlob(b, rng, lip + Vector3.up * 0.004f * size, 0.012f * size, 0.5f, 0, Hollow, true);
                AddBlob(b, rng, at + Vector3.up * 0.006f * size, r, 0.32f, 1, Shade(rng, Hash01(at) > 0.5f ? new Color(0.62f, 0.60f, 0.55f) : new Color(0.66f, 0.56f, 0.44f), 0.08f), true);
                for (int i = 0; i < 30; i++)
                {
                    var p = lip + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * r * 0.5f;
                    p.y = 0.008f * size;
                    NestAnt(b, p, Vector3.up, Random3(rng), size, ant, ant * 0.8f, 1f);
                }
            }
        }

        // Monomorium: in the wild (its native tropics) no nest of its own making, a colony in any
        // crack: under the loose bark of a rotting log on the forest floor, yellow workers filing along
        // its splits and in and out under the lifting slabs, and a budded daughter nest under a stone
        // by it, a file carrying the brood across the litter between them
        static void AntBarkNest(Builder b, System.Random rng, float size, Vector3 off, BioworkLook look)
        {
            var ant = look.Tint(new Color(0.88f, 0.64f, 0.28f), 0.04f);
            NestLitterFloor(b, rng, Vector3.zero, 0.46f * size, off, size, 220);
            // the log, lying on the litter, half rotted: split along its top, bark gone in patches
            float la = Range(rng, -0.3f, 0.3f);
            var ax = new Vector3(Mathf.Cos(la), 0f, Mathf.Sin(la));
            var c0 = new Vector3(-0.04f, 0f, 0.06f) * size;
            float R = 0.06f * size;
            var path = new Vector3[9];
            for (int j = 0; j < path.Length; j++)
                path[j] = c0 + ax * Mathf.Lerp(-0.34f, 0.3f, j / (path.Length - 1f)) * size + Vector3.up * R * 0.8f;
            NestTube(b, path, 28, off, size, (v, th, q) =>
            {
                float fiss = 0.5f + 0.5f * Mathf.Sin(th * 11f + 3f * NestNoise(q + off, 6f / size));
                bool bare = NestNoise(q + off, 5f / size) > 0.15f; // the bark gone: pale, crumbling wood
                var col = bare ? NestDeadWood * (0.75f + 0.25f * Hash01(q * 23f)) : NestOldBark * (1f - 0.35f * fiss * fiss) * (0.85f + 0.25f * Hash01(q * 17f));
                if (NestNoise(q + off, 3f / size) > 0.35f) col = Color.Lerp(col, new Color(0.30f, 0.40f, 0.22f), 0.5f); // moss
                float split = Mathf.Abs(Mathf.Sin(th * 0.5f)) < 0.12f ? 0.8f : 1f; // the split along the top
                return (R * (1f - 0.1f * v) * (1f - 0.06f * fiss * fiss) * split, col);
            });
            AddBlob(b, rng, path[0], R * 0.95f, 1f, 1, NestDeadWood * 0.7f, true);
            AddBlob(b, rng, path[path.Length - 1], R * 0.85f, 1f, 1, NestDeadWood * 0.7f, true);
            var south = Vector3.Cross(Vector3.up, ax); if (south.z > 0f) south = -south; // toward the camera
            // the nest in gaps along its flank where the bark has come away, slivers of it lifting over some
            var gaps = new List<Vector3>();
            for (int k = 0; k < 8; k++)
            {
                var on = Vector3.Lerp(path[1], path[7], (k + Range(rng, 0.1f, 0.9f)) / 8f);
                float up = Range(rng, 0.05f, 1.2f);
                var n = (south * Mathf.Cos(up) + Vector3.up * Mathf.Sin(up)).normalized;
                var along = Quaternion.AngleAxis(Range(rng, -25f, 25f), n) * ax; // torn askew
                var at = on + n * R * 1.02f;
                var slabUp = Vector3.Cross(along, n).normalized;
                gaps.Add(at - slabUp * 0.012f * size);
                AddBlob(b, rng, gaps[gaps.Count - 1], 0.011f * size, 0.6f, 0, Hollow, true);
                if (k % 2 == 1) continue; // a gap with its bark gone; the others under a lifting sliver
                var bark = Color.Lerp(NestOldBark, new Color(0.30f, 0.40f, 0.22f), Range(rng, 0.2f, 0.5f)) * Range(rng, 0.9f, 1.1f); // as the log's mossy bark
                NestBox(b, at + n * 0.004f * size, along, slabUp, Range(rng, 0.014f, 0.022f) * size, 0.0018f * size, Range(rng, 0.008f, 0.012f) * size, bark);
            }
            // a piece of bark fallen on the ground, and the daughter nest under a stone beyond it
            var fallen = c0 + south * 0.16f * size + ax * 0.08f * size;
            NestBox(b, fallen + Vector3.up * 0.003f * size, Quaternion.AngleAxis(Range(rng, 20f, 50f), Vector3.up) * ax, south, 0.024f * size, 0.002f * size, 0.014f * size, Color.Lerp(NestOldBark, new Color(0.30f, 0.40f, 0.22f), 0.3f));
            var stone = c0 + south * 0.3f * size - ax * 0.12f * size;
            var lip = stone - south * 0.05f * size;
            NestPatch(b, lip, 0.035f * size, 5, 24, off, (p, d) => (0.006f * size * (1f - d / (0.035f * size)), new Color(0.58f, 0.48f, 0.34f) * (0.85f + 0.3f * Hash01(p * 41f))), 0.3f, true);
            AddBlob(b, rng, lip + Vector3.up * 0.004f * size, 0.01f * size, 0.5f, 0, Hollow, true);
            AddBlob(b, rng, stone + Vector3.up * 0.006f * size, 0.055f * size, 0.3f, 1, Shade(rng, new Color(0.48f, 0.46f, 0.40f), 0.08f), true);
            // the yellow ants: files along the log's split and flank, swarms at the gaps
            for (int i = 0; i < 160; i++)
            {
                var on = Vector3.Lerp(path[1], path[7], Range(rng, 0f, 1f));
                float up = Hash01(on * 5f) < 0.5f ? Mathf.PI * 0.5f : Range(rng, 0.2f, 1f);
                var n = (south * Mathf.Cos(up) + Vector3.up * Mathf.Sin(up)).normalized;
                NestAnt(b, on + n * R * 1.01f, n, ax * (Hash01(on * 9f) > 0.5f ? 1f : -1f), size, ant, ant * 0.92f, 1f);
            }
            foreach (var g in gaps)
                for (int i = 0; i < 12; i++)
                    NestAnt(b, g + Random3(rng) * 0.02f * size, (g - Vector3.Lerp(path[0], path[8], 0.5f)).normalized, Random3(rng), size, ant, ant * 0.92f, 1f);
            // the file with brood to the daughter nest
            var walk = NestWander(rng, gaps[1], lip, 0.03f * size, 8);
            for (int i = 0; i < 90; i++)
            {
                var (p, d) = NestAlong(rng, walk, 0.004f * size);
                p.y = 0.005f * size;
                NestAnt(b, p, Vector3.up, d, size, ant, ant * 0.92f, 1f);
                if (Hash01(p * 13f) < 0.3f) NestBead(b, p + d * 0.006f * size + Vector3.up * 0.003f * size, d, Vector3.up, 0.003f * size, 0.002f * size, new Color(1.05f, 1.0f, 0.92f));
            }
        }

        // Tapinoma: no lasting nest, a few hundred workers in whatever hollow will do: dead hollow stems
        // and curled leaves in the litter, a file carrying the brood from one to the next as they move
        static void AntTwigNest(Builder b, System.Random rng, float size, Vector3 off, BioworkLook look)
        {
            var head = look.Tint(new Color(0.16f, 0.12f, 0.09f), 0.04f);
            var pale = new Color(0.92f, 0.88f, 0.78f);
            NestLitterFloor(b, rng, Vector3.zero, 0.42f * size, off, size, 160);
            // the hollow stems: pale, jointed, open ended
            var ends = new List<(Vector3 p, Vector3 dir)>();
            for (int k = 0; k < 6; k++)
            {
                float a = Range(rng, 0f, Mathf.PI), d = Range(rng, 0.04f, 0.3f) * size, ka = Range(rng, 0f, Mathf.PI * 2f);
                var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var mid = new Vector3(Mathf.Cos(ka) * d, 0f, Mathf.Sin(ka) * d);
                float l = Range(rng, 0.14f, 0.24f) * size, r = Range(rng, 0.014f, 0.022f) * size;
                var path = new[] { mid - dir * l * 0.5f + Vector3.up * r, mid + Vector3.up * (r + 0.004f * size), mid + dir * l * 0.5f + Vector3.up * r };
                var straw = Color.Lerp(new Color(0.80f, 0.72f, 0.48f), new Color(0.62f, 0.56f, 0.36f), Hash01(mid * 3f));
                NestTube(b, path, 12, off, size, (v, th, q) =>
                {
                    float node = Mathf.Repeat(v * l / (0.06f * size) + Hash01(mid), 1f);
                    bool ring = node < 0.08f;
                    return (r * (ring ? 1.12f : 1f), straw * (ring ? 0.7f : 0.9f + 0.15f * Hash01(q * 19f)));
                });
                ends.Add((path[0], -dir)); ends.Add((path[2], dir));
                AddBlob(b, rng, path[0], r * 0.8f, 1f, 0, Hollow, true);
                AddBlob(b, rng, path[2], r * 0.8f, 1f, 0, Hollow, true);
            }
            // curled dead leaves
            for (int k = 0; k < 8; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.05f, 0.36f) * size;
                NestCurledLeaf(b, rng, new Vector3(Mathf.Cos(a) * d, 0f, Mathf.Sin(a) * d), Range(rng, 0.06f, 0.1f) * size, Range(rng, 0f, Mathf.PI * 2f), size);
            }
            // the ants: in and out of the stems' ends, and the moving file with its brood
            foreach (var (p, dir) in ends)
                for (int i = 0; i < 14; i++)
                {
                    var q = p + dir * Range(rng, 0.005f, 0.04f) * size + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.012f * size;
                    q.y = 0.004f * size;
                    NestAnt(b, q, Vector3.up, Random3(rng), size, head, pale, 1f);
                }
            var file = NestWander(rng, ends[0].p, ends[ends.Count - 1].p, 0.06f * size, 12);
            for (int i = 0; i < 160; i++)
            {
                var (p, d) = NestAlong(rng, file, 0.004f * size);
                p.y = 0.004f * size;
                NestAnt(b, p, Vector3.up, d, size, head, pale, 1f);
                if (Hash01(p * 13f) < 0.4f) NestBead(b, p + d * 0.006f * size + Vector3.up * 0.003f * size, d, Vector3.up, 0.003f * size, 0.002f * size, new Color(1.05f, 1.02f, 0.95f));
            }
        }

        // A dead leaf lying curled: a strip bent up at both edges, brown, a midrib
        static void NestCurledLeaf(Builder b, System.Random rng, Vector3 at, float len, float yaw, float size)
        {
            var ax = new Vector3(Mathf.Cos(yaw), 0f, Mathf.Sin(yaw)); var side = Vector3.Cross(ax, Vector3.up);
            var col = Shade(rng, Hash01(at * 5f) > 0.5f ? new Color(0.58f, 0.42f, 0.24f) : new Color(0.66f, 0.52f, 0.30f), 0.1f);
            float curl = Range(rng, 0.6f, 1.4f);
            const int n = 6;
            Vector3 P(int i, float s)
            {
                float t = i / (float)n, w = Mathf.Sin(Mathf.PI * Mathf.Lerp(0.08f, 1f, t)) * len * 0.3f;
                return at + ax * (t - 0.5f) * len + side * s * w * Mathf.Cos(curl * Mathf.Abs(s)) + Vector3.up * (0.003f * size + w * Mathf.Sin(curl * Mathf.Abs(s)));
            }
            for (int i = 0; i < n; i++)
                for (int s = -1; s <= 0; s++)
                {
                    float s0 = s, s1 = s + 1f;
                    NestTri2(b, P(i, s0), P(i + 1, s0), P(i + 1, s1), col * (s == 0 ? 0.92f : 1f));
                    NestTri2(b, P(i, s0), P(i + 1, s1), P(i, s1), col * (s == 0 ? 0.92f : 1f));
                }
        }

        // Haidomyrmex: the Burmese amber forest: a broken conifer snag weeping resin (the amber that kept
        // the hell ants) down its bark and into pools at its foot, the nest's entrances among its roots
        static void AntResinSnag(Builder b, System.Random rng, float size, Vector3 off, BioworkLook look)
        {
            var ant = look.Tint(new Color(0.14f, 0.10f, 0.08f), 0.04f);
            var resin = new Color(1.25f, 0.68f, 0.14f);
            var foot = new Vector3(0.04f, 0f, 0.08f) * size;
            float r = 0.085f * size, h = 0.34f * size;
            NestLitterFloor(b, rng, Vector3.zero, 0.44f * size, off, size, 0, new Color(0.40f, 0.30f, 0.20f));
            // the spill of the nest round the roots
            NestPatch(b, foot, 0.2f * size, 10, 64, off, (p, d) =>
            {
                float t = Mathf.Clamp01(d / (0.2f * size));
                var c = new Color(0.60f, 0.46f, 0.31f) * (0.85f + 0.3f * Hash01(p * 29f));
                return (0.018f * size * (1f - t * t) + 0.003f * size * NestNoise(p + off, 25f / size), c);
            }, 0.3f, true);
            NestStump(b, rng, off, foot, r, h, size);
            // the broken top: splinters of pale wood
            for (int k = 0; k < 6; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                AddCone(b, rng, foot + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * r * Range(rng, 0.2f, 0.75f) + Vector3.up * (h - 0.015f * size), Range(rng, 0.012f, 0.025f) * size,
                        Range(rng, 0.04f, 0.1f) * size, NestDeadWood * Range(rng, 0.8f, 1f));
            }
            // resin: runs down the bark from wounds, beads and drips, pools on the ground
            for (int k = 0; k < 9; k++)
            {
                float a = -Mathf.PI * 0.5f + Range(rng, -1.6f, 1.6f), y0 = Range(rng, 0.12f, 0.95f) * h;
                for (float y = y0; y > 0.005f * size; y -= Range(rng, 0.012f, 0.022f) * size)
                {
                    float rr = r * (1f + 0.55f * Mathf.Pow(Mathf.Clamp01(1f - y / h), 3f)) + 0.004f * size;
                    var p = foot + new Vector3(Mathf.Cos(a) * rr, y, Mathf.Sin(a) * rr);
                    AddBlob(b, rng, p, Range(rng, 0.008f, 0.014f) * size * (y > y0 - 0.02f * size ? 1.4f : 1f), 1.2f, 0, resin * Range(rng, 0.8f, 1.1f));
                    a += Range(rng, -0.05f, 0.05f);
                }
                var pool = foot + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * (r * 1.7f + 0.02f * size);
                AddBlob(b, rng, pool + Vector3.up * 0.006f * size, Range(rng, 0.018f, 0.03f) * size, 0.35f, 1, resin * 0.85f);
            }
            // the entrances and the dark hell ants coming and going
            var entrances = new List<Vector3>();
            for (int k = 0; k < 4; k++)
            {
                float a = -Mathf.PI * 0.5f + (k - 1.5f) * 0.8f;
                var p = foot + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * (r * 1.9f + 0.015f * size) + Vector3.up * 0.012f * size;
                AddBlob(b, rng, p, 0.014f * size, 0.6f, 0, Hollow, true);
                entrances.Add(p);
            }
            foreach (var e in entrances)
            {
                var tr = NestWander(rng, e, e + (e - foot).normalized * 0.3f * size + Random3(rng) * 0.05f * size, 0.04f * size, 8);
                for (int i = 0; i < 40; i++)
                {
                    var (p, d) = NestAlong(rng, tr, 0.006f * size);
                    p.y = 0.006f * size;
                    NestAnt(b, p, Vector3.up, d, size, ant, ant * 0.8f, 1.2f);
                }
            }
            for (int i = 0; i < 50; i++) // some on the bark
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), y = Range(rng, 0.02f, 0.9f) * h;
                var n = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                NestAnt(b, foot + n * (r * (1f + 0.55f * Mathf.Pow(1f - y / h, 3f)) + 0.002f * size) + Vector3.up * y, n, Vector3.up, size, ant, ant * 0.8f, 1.2f);
            }
        }

        // Colobopsis: up in the canopy, the nest in a tree's hollow branches: a tall trunk, its limbs
        // pierced by entrances, each plugged by a major's flat head, the minor workers filing along the
        // bark, which they graze of its green film of algae, yellow spatters of the goo they burst with
        static void AntCanopyTrunk(Builder b, System.Random rng, float size, Vector3 off, BioworkLook look)
        {
            var ant = look.Tint(new Color(0.30f, 0.20f, 0.12f), 0.04f);
            var foot = new Vector3(0.02f, 0f, 0.1f) * size;
            float H = 0.5f * size, R0 = 0.1f * size;
            NestLitterFloor(b, rng, foot, 0.3f * size, off, size, 60);
            var path = new Vector3[12];
            for (int j = 0; j < path.Length; j++)
            {
                float v = j / (path.Length - 1f);
                path[j] = foot + new Vector3(0.02f * size * Mathf.Sin(v * 2.5f), v * H - 0.01f * size, 0.01f * size * v);
            }
            var bark = new Color(0.40f, 0.31f, 0.22f);
            Color Bark(Vector3 q)
            {
                var col = bark * (0.85f + 0.25f * Hash01(q * 17f));
                if (NestNoise(q + off, 6f / size) > 0.6f) col = Color.Lerp(col, new Color(0.36f, 0.46f, 0.24f), 0.45f); // the algal film they graze
                return col;
            }
            float TrunkR(float v, float th) => R0 * (1f - 0.3f * v) * (1f + 0.8f * Mathf.Pow(Mathf.Max(0f, 1f - v * 6f), 2f) * (0.6f + 0.4f * Mathf.Sin(th * 5f + off.x)));
            NestTube(b, path, 36, off, size, (v, th, q) => (TrunkR(v, th) + 0.004f * size * NestNoise(q + off, 10f / size), Bark(q)));
            // the limbs into the crown, and the nest holes, each plugged by a major's flat head, most
            // on the trunk's sunny (south) side
            var holes = new List<(Vector3 p, Vector3 n)>();
            var leaves = new List<Vector3>();
            for (int k = 0; k < 4; k++)
            {
                float a = Mathf.PI * (0.1f + 0.8f * k / 3f) + Range(rng, -0.2f, 0.2f); // to the sides and back, none over the face
                var start = path[8 + k];
                var dir = new Vector3(Mathf.Cos(a), 0.7f, Mathf.Sin(a)).normalized;
                float l = Range(rng, 0.2f, 0.28f) * size, r0 = 0.035f * size * (1f - 0.12f * k);
                var limb = new Vector3[6];
                for (int j = 0; j < limb.Length; j++) limb[j] = start + dir * (j / 5f) * l;
                NestTube(b, limb, 14, off, size, (v, th, q) => (r0 * (1f - 0.6f * v), Bark(q)));
                leaves.Add(limb[5]); leaves.Add(limb[3]);
            }
            for (int i = 0; i < 7; i++)
            {
                float v = Range(rng, 0.15f, 0.85f), th = -Mathf.PI * 0.5f + Range(rng, -1f, 1f);
                var n = new Vector3(Mathf.Cos(th), 0f, Mathf.Sin(th));
                int j = Mathf.RoundToInt(v * (path.Length - 1));
                holes.Add((path[j] + n * TrunkR(j / (path.Length - 1f), th), n));
            }
            foreach (var (p, n) in holes)
            {
                var t = Vector3.Cross(n, Vector3.up).normalized;
                NestBead(b, p, Vector3.up, n, 0.03f * size, 0.017f * size, Hollow);                                     // the hole
                NestBead(b, p + n * 0.005f * size, Vector3.up, n, 0.019f * size, 0.011f * size, new Color(0.70f, 0.46f, 0.18f)); // the plug of a major's head
                for (int s = 0; s < 4; s++) // yellow goo spattered below, where defenders burst
                    NestBead(b, p + (t * Range(rng, -0.8f, 0.8f) - Vector3.up * Range(rng, 1f, 2.4f)) * 0.016f * size + n * 0.004f * size, Vector3.up, n,
                             Range(rng, 0.006f, 0.012f) * size, 0.004f * size, new Color(1.3f, 1.1f, 0.25f));
            }
            AddBlob(b, rng, path[path.Length - 1], R0 * 0.72f, 0.4f, 1, NestDeadWood * 0.7f, true);
            b.Foliage = true;
            foreach (var l in leaves)
                AddBlob(b, rng, l + Vector3.up * 0.03f * size, Range(rng, 0.07f, 0.1f) * size, 0.7f, 1, Shade(rng, Hash01(l * 3f) > 0.5f ? Leaf : LeafLight, 0.12f));
            b.Foliage = false;
            // the minors: files winding up and down the trunk's face
            for (int k = 0; k < 3; k++)
            {
                float a0 = -Mathf.PI * 0.5f + (k - 1) * 0.6f;
                for (int i = 0; i < 70; i++)
                {
                    float v = Range(rng, 0.02f, 0.95f), a = a0 + 0.4f * Mathf.Sin(v * 9f + k);
                    var n = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    float f = v * (path.Length - 1); int j = Mathf.Min((int)f, path.Length - 2);
                    NestAnt(b, Vector3.Lerp(path[j], path[j + 1], f - j) + n * (TrunkR(v, a) + 0.003f * size), n, Vector3.up, size, ant, ant * 0.7f, 1.3f);
                }
            }
        }

        // Forest floor: a patch of dark litter with dead leaves lying on it (count of them)
        static void NestLitterFloor(Builder b, System.Random rng, Vector3 centre, float r, Vector3 off, float size, int leaves, Color tint = default)
        {
            var baseC = tint == default ? NestLitter : tint;
            NestPatch(b, centre, r, 8, 72, off, (p, d) =>
            {
                float t = Mathf.Clamp01(d / r);
                return (0.003f * size * (1f - t), Color.Lerp(baseC, baseC * 1.35f, Hash01(p * 19f)) * (0.85f + 0.2f * NestNoise(p + off, 8f / size)));
            }, 0.3f, true);
            for (int i = 0; i < leaves; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt(Range(rng, 0f, 1f)) * r * 0.92f, yaw = Range(rng, 0f, Mathf.PI * 2f);
                var p = centre + new Vector3(Mathf.Cos(a) * d, 0.004f * size, Mathf.Sin(a) * d);
                var ax = new Vector3(Mathf.Cos(yaw), 0f, Mathf.Sin(yaw));
                float k = Hash01(p * 7f), l = Range(rng, 0.008f, 0.015f) * size;
                var col = k < 0.4f ? new Color(0.52f, 0.36f, 0.20f) : k < 0.7f ? new Color(0.66f, 0.50f, 0.28f) : k < 0.9f ? new Color(0.36f, 0.26f, 0.16f) : new Color(0.50f, 0.50f, 0.26f);
                NestFlake(b, p - ax * l, p + ax * l, Vector3.up, l * 0.55f, Shade(rng, col, 0.1f));
            }
        }

        // A path from a to c that wanders sideways by up to `wander`, n points on the ground
        static Vector3[] NestWander(System.Random rng, Vector3 a, Vector3 c, float wander, int n)
        {
            var pts = new Vector3[n];
            var side = Vector3.Cross(Vector3.up, c - a).normalized;
            float ph = Range(rng, 0f, 6f), f = Range(rng, 1.5f, 3f);
            for (int i = 0; i < n; i++)
            {
                float t = i / (n - 1f);
                pts[i] = Vector3.Lerp(a, c, t) + side * wander * Mathf.Sin(t * f * Mathf.PI + ph) * Mathf.Sin(t * Mathf.PI);
                pts[i].y = 0f;
            }
            return pts;
        }

        // A random point along a path (and the path's direction there), scattered sideways by `spread`
        static (Vector3, Vector3) NestAlong(System.Random rng, Vector3[] pts, float spread)
        {
            float t = Range(rng, 0f, pts.Length - 1.001f);
            int s = (int)t;
            var dir = (pts[s + 1] - pts[s]).normalized;
            var p = Vector3.Lerp(pts[s], pts[s + 1], t - s) + Vector3.Cross(Vector3.up, dir) * Range(rng, -1f, 1f) * spread;
            return (p, dir);
        }

        // A flat band along a path on the ground (a cleared trail), `w` wide, `lift` above the ground
        static void NestRibbon(Builder b, Vector3[] pts, float w, Color col, float lift)
        {
            for (int i = 0; i + 1 < pts.Length; i++)
            {
                var d0 = Vector3.Cross(Vector3.up, (pts[Mathf.Min(i + 1, pts.Length - 1)] - pts[Mathf.Max(i - 1, 0)])).normalized * w * 0.5f;
                var d1 = Vector3.Cross(Vector3.up, (pts[Mathf.Min(i + 2, pts.Length - 1)] - pts[i])).normalized * w * 0.5f;
                var a = pts[i] + Vector3.up * lift; var c = pts[i + 1] + Vector3.up * lift;
                var shade = col * (0.94f + 0.12f * Hash01(a * 13f));
                b.AddQuad(a - d0, a + d0, c + d1, c - d1, shade, (a + c) * 0.5f - Vector3.up);
            }
        }

        // A box at `c`, half-sizes hx along `ax`, hy up, hz along `fz` (slabs of bark)
        static void NestBox(Builder b, Vector3 c, Vector3 ax, Vector3 fz, float hx, float hy, float hz, Color col)
        {
            ax = ax.normalized; fz = Vector3.ProjectOnPlane(fz, ax).normalized;
            var up = Vector3.Cross(fz, ax).normalized; if (up.y < 0f) up = -up;
            Vector3 P(int i, int j, int k) => c + ax * hx * i + up * hy * j + fz * hz * k;
            b.AddQuad(P(-1, 1, -1), P(1, 1, -1), P(1, 1, 1), P(-1, 1, 1), col * 1.05f, c);
            b.AddQuad(P(-1, -1, -1), P(1, -1, -1), P(1, 1, -1), P(-1, 1, -1), col, c);
            b.AddQuad(P(-1, -1, 1), P(1, -1, 1), P(1, 1, 1), P(-1, 1, 1), col, c);
            b.AddQuad(P(-1, -1, -1), P(-1, 1, -1), P(-1, 1, 1), P(-1, -1, 1), col * 0.9f, c);
            b.AddQuad(P(1, -1, -1), P(1, 1, -1), P(1, 1, 1), P(1, -1, 1), col * 0.9f, c);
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
        static void NestAnt(Builder b, Vector3 p, Vector3 n, float heading, float size) =>
            NestAnt(b, p, n, new Vector3(Mathf.Cos(heading), 0f, Mathf.Sin(heading)), size, NestAntRed, NestAntBlack, 1f);

        // An ant heading along `dir` (on the surface with normal n): head and thorax `fore`, gaster
        // `gaster`, `scale` times a wood ant's length
        static void NestAnt(Builder b, Vector3 p, Vector3 n, Vector3 dir, float size, Color fore, Color gaster, float scale)
        {
            var f = Vector3.ProjectOnPlane(dir, n);
            if (f.sqrMagnitude < 1e-8f) f = Vector3.ProjectOnPlane(Vector3.right, n);
            f.Normalize();
            float l = 0.0045f * size * scale;
            var lift = n * 0.002f * size * scale;
            NestFlake(b, p + lift + f * l * 0.2f, p + lift + f * l * 1.4f, n, 0.0017f * size * scale, fore);
            NestFlake(b, p + lift - f * l * 1.2f, p + lift + f * l * 0.1f, n, 0.0026f * size * scale, gaster);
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

        // The builder's own nest: the honey bee's combs in the cavity of a hollow tree; the stingless
        // bee's resin spout and cerumen pots in an amber tree; Melittosphex's burrows in the ground
        // among flowers; others (and none) the generic open-air colony hanging from a limb.
        // (Before the bees' time no species builds it, so the period changes nothing here.)
        static void FineBeehive(Builder b, System.Random rng, float size, GeologicalAge age, BioworkLook look)
        {
            int from = b.VertexCount;
            var off = NestOffset(rng);
            if (look.Is("apis_mellifera")) BeeTreeHollow(b, rng, size, off, look);
            else if (look.Is("proplebeia_dominicana")) BeeResinSpout(b, rng, size, off, look);
            else if (look.Is("melittosphex_burmensis", "Early bee")) BeeGroundBurrows(b, rng, size, off, look);
            else BeeOpenComb(b, rng, size, off);
            NestPreview(b, from);
        }

        // The generic colony: open-air combs hanging from the limb of an old tree with a knot-hole
        static void BeeOpenComb(Builder b, System.Random rng, float size, Vector3 off)
        {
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
        }

        // Apis: the colony's own home, combs in a hollow tree: an old broad trunk split open on its
        // south side, the parallel wax combs hanging inside the cavity seen through the split, bees
        // crowding its lips and in the air
        static void BeeTreeHollow(Builder b, System.Random rng, float size, Vector3 off, BioworkLook look)
        {
            var foot = new Vector3(0.04f, 0f, 0.12f) * size;
            float R = 0.15f * size, openY = 0.3f * size, openH = 0.14f * size, openA = 0.6f;
            var path = NestHiveTrunk(b, rng, off, size, foot, 0.66f * size, R, NestOldBark, openY, openH, openA, 4);
            // the combs: from the cavity's roof, the front one filling the split
            var cav = foot + Vector3.up * (openY + openH * 0.95f);
            for (int k = 2; k >= 0; k--)
            {
                var top = cav - Vector3.forward * (0.075f - 0.03f * k) * size + Vector3.right * (k - 1) * 0.02f * size;
                NestComb(b, rng, top, Vector3.right, Vector3.forward, (0.13f - 0.015f * k) * size, (0.25f - 0.03f * k) * size, size);
            }
            // bees: thick on the lower lip and over the lower front comb, others in the air
            var hn = -Vector3.forward;
            for (int i = 0; i < 360; i++)
            {
                float a = -Mathf.PI * 0.5f + Range(rng, -1f, 1f) * openA * 1.1f, y = openY - openH * Range(rng, 0.75f, 1.15f);
                var n = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                if (i < 200) NestBee(b, rng, foot + n * (R * 0.98f) + Vector3.up * y, n, size);
                else NestBee(b, rng, cav - Vector3.forward * 0.085f * size + new Vector3(Range(rng, -0.06f, 0.06f), -Range(rng, 0.08f, 0.24f), 0f) * size, hn, size);
            }
            for (int i = 0; i < 60; i++)
            {
                var p = foot + Vector3.up * openY + new Vector3(Range(rng, -1f, 1f) * 0.22f, Range(rng, -0.25f, 0.25f), -Range(rng, 0.18f, 0.4f)) * size;
                NestBee(b, rng, p, Random3(rng).normalized, size);
            }
        }

        // Proplebeia: a stingless bee's nest in an amber tree (Hymenaea): its one entrance a long
        // flared spout of resin and wax, and, behind the cut-away bark, the colony's stacked
        // horizontal brood combs ringed by egg-shaped pots of cerumen for honey and pollen; beads of
        // golden resin on the bark
        static void BeeResinSpout(Builder b, System.Random rng, float size, Vector3 off, BioworkLook look)
        {
            var foot = new Vector3(0.04f, 0f, 0.12f) * size;
            float R = 0.12f * size, openY = 0.32f * size, openH = 0.11f * size, openA = 0.62f;
            var bark = look.Tint(new Color(0.52f, 0.46f, 0.38f), 0.04f); // the smooth, pale bark of Hymenaea
            NestHiveTrunk(b, rng, off, size, foot, 0.64f * size, R, bark, openY, openH, openA, 3);
            var cerumen = new Color(0.56f, 0.34f, 0.14f);
            // the brood combs: thin discs stacked in a column, the young bees' cells on them
            var core = foot - Vector3.forward * 0.03f * size;
            for (int k = 0; k < 5; k++)
            {
                var c = core + Vector3.up * (openY - openH * 0.7f + k * 0.034f * size);
                AddLimb(b, c, c + Vector3.up * 0.012f * size, 0.055f * size, 0.055f * size, Shade(rng, new Color(0.80f, 0.66f, 0.42f), 0.06f));
                for (int s = 0; s < 3; s++) // pillars between the tiers
                {
                    float a = s * 2.1f + k;
                    var q = c + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * 0.035f * size + Vector3.up * 0.012f * size;
                    AddLimb(b, q, q + Vector3.up * 0.022f * size, 0.003f * size, 0.003f * size, cerumen);
                }
            }
            // the storage pots, clustered round the combs on both sides and below
            for (int k = 0; k < 18; k++)
            {
                float side = k % 2 == 0 ? -1f : 1f, a = -Mathf.PI * 0.5f + side * Range(rng, 0.35f, 0.6f);
                var p = foot + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * R * Range(rng, 0.55f, 0.75f) + Vector3.up * (openY + Range(rng, -0.9f, 0.6f) * openH);
                if (k >= 14) p = core + new Vector3(Range(rng, -0.04f, 0.04f), 0f, -0.035f) * size + Vector3.up * (openY - openH * 0.85f);
                AddBlob(b, rng, p, Range(rng, 0.018f, 0.025f) * size, 1.25f, 1, Shade(rng, Hash01(p * 9f) > 0.4f ? cerumen : cerumen * 1.35f, 0.08f));
            }
            // the entrance spout, below the nest: a tube of resin flaring to a wide mouth, bees at it
            float ea = -Mathf.PI * 0.5f + Range(rng, -0.3f, 0.3f);
            var en = new Vector3(Mathf.Cos(ea), 0f, Mathf.Sin(ea));
            var e0 = foot + en * R * 0.8f + Vector3.up * 0.13f * size;
            var spout = new[] { e0, e0 + (en * 0.05f + Vector3.up * 0.01f) * size, e0 + (en * 0.1f + Vector3.up * 0.012f) * size, e0 + (en * 0.15f + Vector3.up * 0.004f) * size };
            NestTube(b, spout, 14, off, size, (v, th, q) => (Mathf.Lerp(0.018f, 0.042f, v * v * v) * size, Color.Lerp(cerumen, cerumen * 1.5f, v) * (0.9f + 0.2f * Hash01(q * 31f))));
            var mouth = spout[3] - en * 0.006f * size;
            NestBead(b, mouth, en, Vector3.up, 0.006f * size, 0.034f * size, Hollow);
            for (int i = 0; i < 40; i++)
            {
                var p = Vector3.Lerp(e0, spout[3], Range(rng, 0.3f, 1.1f)) + Random3(rng) * 0.035f * size;
                NestBead(b, p, Random3(rng), Vector3.up, 0.004f * size, 0.0025f * size, Hash01(p * 7f) > 0.5f ? new Color(0.16f, 0.12f, 0.08f) : new Color(0.32f, 0.22f, 0.12f));
            }
            // resin beads oozing from the bark
            for (int k = 0; k < 16; k++)
            {
                float a = Range(rng, -Mathf.PI, 0f), y = Range(rng, 0.04f, 0.6f) * size;
                if (Mathf.Abs(y - openY) < openH * 1.3f && Mathf.Abs(Mathf.DeltaAngle(a * Mathf.Rad2Deg, -90f)) < openA * 70f) continue;
                var n = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                AddBlob(b, rng, foot + n * R * (y < 0.1f * size ? 1.25f : 0.95f) + Vector3.up * y, Range(rng, 0.008f, 0.014f) * size, 1.3f, 0, new Color(1.25f, 0.72f, 0.16f));
            }
        }

        // Melittosphex: a solitary bee, no hive: an aggregation of little burrows in bare sandy ground,
        // each under a tumulus of the soil dug out, among the small pale flowers of the Cretaceous
        static void BeeGroundBurrows(Builder b, System.Random rng, float size, Vector3 off, BioworkLook look)
        {
            var sand = look.Tint(new Color(0.80f, 0.70f, 0.50f), 0.04f);
            NestPatch(b, Vector3.zero, 0.34f * size, 8, 72, off, (p, r) =>
            {
                float t = Mathf.Clamp01(r / (0.34f * size));
                return (0.004f * size * (1f - t), sand * (0.85f + 0.25f * Hash01(p * 23f)) * (0.95f + 0.1f * NestNoise(p + off, 10f / size)));
            }, 0.35f, true);
            var holes = new List<Vector3>();
            for (int k = 0; k < 14; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt(Range(rng, 0f, 1f)) * 0.28f * size;
                var at = new Vector3(Mathf.Cos(a) * d, 0f, Mathf.Sin(a) * d);
                bool far = false; foreach (var h in holes) if ((h - at).sqrMagnitude < 0.004f * size * size) far = true;
                if (far) continue;
                // the tumulus: a fan of spoil heaped to one side of the hole
                float r = Range(rng, 0.035f, 0.05f) * size, ht = Range(rng, 0.014f, 0.022f) * size, fa = Range(rng, 0f, Mathf.PI * 2f);
                var hole = at - new Vector3(Mathf.Cos(fa), 0f, Mathf.Sin(fa)) * r * 0.35f;
                NestPatch(b, at, r, 6, 22, off, (p, d2) =>
                {
                    float t = Mathf.Clamp01(d2 / r), dh = new Vector2(p.x - hole.x, p.z - hole.z).magnitude / (0.3f * r);
                    float y = ht * (1f - t * t) * (0.8f + 0.4f * Hash01(p * 61f)) - (dh < 1f ? ht * 1.5f * (1f - dh) : 0f);
                    var c = dh < 0.8f ? Hollow : sand * (1.1f + 0.15f * Hash01(p * 41f));
                    return (y + 0.004f * size, c);
                }, 0.35f, true);
                holes.Add(hole);
            }
            // the flowers: low herbs with small, simple cream and pale yellow flowers
            for (int k = 0; k < 9; k++)
            {
                float a = (k + Range(rng, -0.3f, 0.3f)) * Mathf.PI * 2f / 9f, d = Range(rng, 0.3f, 0.42f) * size;
                var root = new Vector3(Mathf.Cos(a) * d, 0f, Mathf.Sin(a) * d);
                var petal = Hash01(root * 3f) > 0.5f ? new Color(0.98f, 0.94f, 0.80f) : new Color(0.96f, 0.86f, 0.42f);
                for (int s = 0; s < 4; s++)
                {
                    var tip = root + new Vector3(Range(rng, -0.025f, 0.025f), Range(rng, 0.06f, 0.11f), Range(rng, -0.025f, 0.025f)) * size;
                    AddLimb(b, root, tip, 0.0025f * size, 0.0018f * size, new Color(0.36f, 0.48f, 0.22f));
                    var lf = Vector3.Lerp(root, tip, 0.4f);
                    NestTri2(b, lf, lf + new Vector3(0.02f, 0.008f, 0.006f) * size, lf + new Vector3(0.012f, 0.012f, -0.006f) * size, new Color(0.34f, 0.50f, 0.22f));
                    for (int p = 0; p < 5; p++)
                    {
                        float pa = p * Mathf.PI * 2f / 5f + s;
                        var o = new Vector3(Mathf.Cos(pa), 0.35f, Mathf.Sin(pa)) * 0.022f * size;
                        var o2 = new Vector3(Mathf.Cos(pa + 0.55f), 0.35f, Mathf.Sin(pa + 0.55f)) * 0.019f * size;
                        NestTri2(b, tip, tip + o, tip + o2, petal * Range(rng, 0.92f, 1.05f));
                    }
                    AddBlob(b, rng, tip + Vector3.up * 0.002f * size, 0.004f * size, 0.8f, 0, new Color(0.95f, 0.66f, 0.18f));
                }
            }
            // the bees: tiny, dark, at the burrows and in the air between them and the flowers
            foreach (var h in holes)
                if (Hash01(h * 5f) > 0.4f) NestBead(b, h + Vector3.up * 0.024f * size + Vector3.right * 0.006f * size, Vector3.right, Vector3.up, 0.005f * size, 0.0028f * size, new Color(0.22f, 0.16f, 0.10f));
            for (int i = 0; i < 14; i++)
            {
                var p = new Vector3(Range(rng, -0.35f, 0.35f), Range(rng, 0.05f, 0.14f), Range(rng, -0.35f, 0.35f)) * size;
                NestBead(b, p, Random3(rng), Vector3.up, 0.005f * size, 0.0028f * size, new Color(0.22f, 0.16f, 0.10f));
            }
        }

        // An old tree for a nest: a trunk `H` tall and `R` thick on buttress roots, its bark split open
        // round angle -90 (south, to the camera) by `openA` either way and from openY - openH to
        // openY + openH, the cavity inside dark, a few boughs and leaves on its broken top
        static Vector3[] NestHiveTrunk(Builder b, System.Random rng, Vector3 off, float size, Vector3 foot, float H, float R, Color bark,
                                        float openY, float openH, float openA, int boughs)
        {
            var path = new Vector3[16];
            for (int j = 0; j < path.Length; j++)
            {
                float v = j / (path.Length - 1f);
                path[j] = foot + new Vector3(0.02f * size * Mathf.Sin(v * 2.2f), v * H - 0.02f * size, 0.015f * size * v * v);
            }
            NestTube(b, path, 56, off, size, (v, th, q) =>
            {
                float fiss = 0.5f + 0.5f * Mathf.Sin(th * 15f + 3.5f * NestNoise(q + off, 5f / size));
                float r = R * (1f - 0.25f * v) * (1f + 0.55f * Mathf.Pow(Mathf.Max(0f, 1f - v * 5f), 2f) * (0.6f + 0.4f * Mathf.Sin(th * 5f + off.y)));
                r *= 1f - 0.07f * fiss * fiss;
                r += 0.006f * size * NestNoise(q + off, 10f / size);
                var col = bark * (1f - 0.4f * fiss * fiss) * (0.88f + 0.24f * Hash01(q * 17f));
                if (Mathf.Sin(th) > 0.4f && NestNoise(q + off, 4f / size) > 0f) col = Color.Lerp(col, new Color(0.42f, 0.46f, 0.36f), 0.5f); // lichen on the north side
                // the split: the bark open, the cavity's dark back wall within
                float dth = Mathf.DeltaAngle(th * Mathf.Rad2Deg, -90f) * Mathf.Deg2Rad;
                float wob = 1f + 0.15f * NestNoise(q + off, 8f / size);
                float e = Mathf.Pow(Mathf.Abs(dth) / (openA * wob), 2f) + Mathf.Pow(Mathf.Abs(q.y - openY) / openH, 4f);
                if (e < 1f) { r *= 0.3f; col = Color.Lerp(new Color(0.22f, 0.16f, 0.11f), Hollow, 0.5f + 0.5f * (1f - e)); }
                else if (e < 1.5f) { r *= 1f + 0.1f * (1.5f - e); col = Color.Lerp(col, new Color(0.45f, 0.36f, 0.25f), 0.6f); } // callus wood round the lips
                return (r, col);
            });
            for (int k = 0; k < 5; k++) // buttress roots
            {
                float a = k * Mathf.PI * 2f / 5f + Range(rng, -0.3f, 0.3f);
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var rp = new[] { foot + d * R * 0.5f + Vector3.up * 0.06f * size, foot + d * (R + 0.06f * size) + Vector3.up * 0.01f * size, foot + d * (R + 0.14f * size) - Vector3.up * 0.01f * size };
                NestTube(b, rp, 12, off, size, (v, th, q) => (R * 0.35f * (1f - 0.75f * v), bark * (0.85f + 0.2f * Hash01(q * 9f))));
            }
            var tips = new List<Vector3>();
            for (int k = 0; k < boughs; k++)
            {
                var dir = new Vector3(Mathf.Cos(k * 1.9f + 0.4f) * 0.8f, 1f, 0.5f + 0.5f * Mathf.Sin(k * 2.3f)).normalized;
                var start = path[path.Length - 2 - k];
                float l = Range(rng, 0.18f, 0.28f) * size, r0 = R * 0.4f * (1f - 0.12f * k);
                var bough = new Vector3[7];
                for (int j = 0; j < bough.Length; j++) bough[j] = start + dir * (j / 6f) * l;
                NestTube(b, bough, 14, off, size, (v, th, q) => (r0 * (1f - 0.65f * v), bark * (0.85f + 0.25f * Hash01(q * 13f))));
                tips.Add(bough[6]); tips.Add(bough[4]);
            }
            AddBlob(b, rng, path[path.Length - 1], R * 0.78f, 0.35f, 1, NestDeadWood * 0.7f, true); // the broken top
            b.Foliage = true;
            foreach (var t in tips)
                AddBlob(b, rng, t + new Vector3(Range(rng, -0.3f, 0.3f), Range(rng, 0f, 0.5f), Range(rng, 0f, 0.6f)) * 0.06f * size, Range(rng, 0.07f, 0.1f) * size, 0.7f, 1,
                        Shade(rng, Hash01(t * 3f) > 0.5f ? Leaf : LeafLight, 0.12f));
            b.Foliage = false;
            return path;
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

        // The builder's own: the golden orb-weavers' huge golden webs (the Joro's between shrubs, with
        // a second web and barrier threads; Nephila jurassica's among horsetails and ferns); Attercopus,
        // before webs, a bank of silk-lined burrows; others (and none) the generic garden spider's orb
        // and funnel-weavers' sheets
        static void FineSpiderWeb(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int from = b.VertexCount;
            var off = NestOffset(rng);
            if (look.Is("joro_spider")) SpiderGoldenOrb(b, rng, size, off, look, false);
            else if (look.Is("mongolarachne_jurassica")) SpiderGoldenOrb(b, rng, size, off, look, true);
            else if (look.Is("attercopus_fimbriunguis", "Uraraneid")) SpiderSilkBurrows(b, rng, size, off, look);
            else SpiderGardenOrb(b, rng, size, off);
            NestPreview(b, from);
        }

        // Araneus (the generic web): an orb between bare twigs and dry stalks, funnel-weavers' sheets
        static void SpiderGardenOrb(Builder b, System.Random rng, float size, Vector3 off)
        {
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
        }

        // Nephila and Trichonephila: a huge orb of golden silk, finely meshed, its hub high and most of
        // it below, slung between tall plants: the Joro's between leafy shrubs, a smaller web hung off
        // the same frame and a tangle of barrier threads beside it; N. jurassica's between the horsetails
        // and tree ferns of a Jurassic lake shore. The great long-legged spider head down at the hub.
        static void SpiderGoldenOrb(Builder b, System.Random rng, float size, Vector3 off, BioworkLook look, bool jurassic)
        {
            var gold = jurassic ? new Color(1.40f, 0.98f, 0.36f) : new Color(1.45f, 1.20f, 0.42f); // golden silk (the fossil's a deeper amber)
            var anchors = new List<Vector3>();
            float side = 0.34f * size;
            if (jurassic)
            {
                // horsetail stands on both sides, a fern or two at their feet
                for (int s = -1; s <= 1; s += 2)
                    for (int k = 0; k < 5; k++)
                    {
                        var root = new Vector3(s * side + Range(rng, -0.06f, 0.06f) * size, 0f, Range(rng, -0.06f, 0.08f) * size);
                        anchors.Add(NestHorsetail(b, rng, root, Range(rng, 0.38f, 0.52f) * size, size));
                    }
                for (int k = 0; k < 4; k++)
                {
                    var root = new Vector3((k < 2 ? -1f : 1f) * side * Range(rng, 0.7f, 1.1f), 0f, Range(rng, -0.12f, 0.02f) * size);
                    for (int f = 0; f < 4; f++)
                        NestFern(b, rng, root, Range(rng, 0f, Mathf.PI * 2f), Range(rng, 0.08f, 0.12f) * size, Range(rng, 0.4f, 0.9f), size, new Color(0.32f, 0.50f, 0.22f));
                }
            }
            else
            {
                // two leafy shrubs, their stems leaning in
                for (int s = -1; s <= 1; s += 2)
                {
                    var tips = new List<Vector3>();
                    var root = new Vector3(s * side, 0f, 0.04f * size);
                    for (int k = 0; k < 4; k++)
                    {
                        float a = k * Mathf.PI * 0.5f + Range(rng, -0.3f, 0.3f);
                        var dir = new Vector3(Mathf.Cos(a) * 0.3f - s * 0.12f, 1f, Mathf.Sin(a) * 0.3f).normalized;
                        NestBranch(b, rng, root, dir, Range(rng, 0.22f, 0.28f) * size, 0.009f * size, 2, tips);
                    }
                    b.Foliage = true;
                    for (int k = 0; k < tips.Count; k += 3)
                        AddBlob(b, rng, tips[k], Range(rng, 0.045f, 0.065f) * size, 0.75f, 1, Shade(rng, Hash01(tips[k] * 3f) > 0.5f ? Leaf : LeafLight, 0.12f));
                    b.Foliage = false;
                    foreach (var t in tips) anchors.Add(t);
                }
            }
            Vector3 Nearest(Vector3 to) { var best = anchors[0]; foreach (var a in anchors) if ((a - to).sqrMagnitude < (best - to).sqrMagnitude) best = a; return best; }
            var e1 = Vector3.right;
            var e2 = new Vector3(0f, 0.93f, 0.36f).normalized;
            var hub = new Vector3(0f, (jurassic ? 0.34f : 0.32f) * size, 0.02f * size);
            float R = 0.24f * size;
            var anc = new[] { Nearest(hub - e1 * side + Vector3.up * 0.1f * size), Nearest(hub + e1 * side + Vector3.up * 0.1f * size),
                              hub + (-e1 * 0.3f - e2 * 1.6f) * R, hub + (e1 * 0.4f - e2 * 1.6f) * R };
            NestOrbWeb(b, rng, hub, e1, e2, R, size, anc, gold, jurassic ? 30 : 26, jurassic ? 30 : 24, 1.45f, 0.65f, 1.35f, false);
            if (!jurassic)
            {
                // a second, smaller web hung off the same frame, lower down and turned
                var e1b = new Vector3(0.8f, 0f, -0.6f).normalized;
                var hub2 = new Vector3(-0.2f * size, 0.17f * size, -0.14f * size);
                NestOrbWeb(b, rng, hub2, e1b, e2, 0.1f * size, size, new[] { Nearest(hub2 - e1b * 0.2f * size), hub2 - Vector3.up * 0.17f * size, hub + (-e1 * 0.8f - e2 * 1.1f) * R },
                           gold, 18, 14, 1.4f, 0.7f, 1.2f, false);
                NestNephila(b, rng, look, hub2 - Vector3.Cross(e1b, e2).normalized * 0.004f * size, e1b, e2, 0.06f * size, true);
                // the barrier tangle behind the main web
                for (int k = 0; k < 36; k++)
                {
                    var a = hub + e1 * Range(rng, -1f, 1f) * R + e2 * Range(rng, -1.2f, 0.6f) * R + Vector3.forward * Range(rng, 0.03f, 0.1f) * size;
                    var c = a + Random3(rng) * 0.08f * size;
                    NestThread(b, a, c, 0.0012f * size, gold * 0.85f);
                }
            }
            var nrm = Vector3.Cross(e1, e2).normalized; // toward the camera
            if (nrm.z > 0f) nrm = -nrm;
            NestNephila(b, rng, look, hub + nrm * 0.004f * size, e1, e2, 0.16f * size, false);
        }

        // The golden orb-weaver at its hub, head down: the builder's own model if it has one, else a
        // long yellow-banded abdomen and eight long legs, banded black and yellow
        static void NestNephila(Builder b, System.Random rng, BioworkLook look, Vector3 at, Vector3 e1, Vector3 e2, float span, bool procedural)
        {
            if (!procedural && AddBuilderModel(b, look, at, span, Mathf.Atan2(-e1.z, e1.x) + Mathf.PI, Mathf.PI * 0.5f - Mathf.Asin(Mathf.Clamp(e2.z, -1f, 1f)), 1f, true)) return;
            var nrm = Vector3.Cross(e1, e2).normalized; if (nrm.z > 0f) nrm = -nrm;
            var abd = at + e2 * span * 0.12f + nrm * span * 0.05f;
            NestBead(b, abd, e2, nrm, span * 0.17f, span * 0.07f, new Color(0.92f, 0.78f, 0.25f));
            NestBead(b, abd + nrm * span * 0.02f, e2, nrm, span * 0.12f, span * 0.05f, new Color(0.25f, 0.30f, 0.32f));
            NestBead(b, at - e2 * span * 0.08f + nrm * span * 0.04f, e2, nrm, span * 0.07f, span * 0.05f, new Color(0.20f, 0.18f, 0.14f));
            for (int k = 0; k < 8; k++)
            {
                float s = k < 4 ? -1f : 1f; int i = k % 4;
                float a = Mathf.Lerp(-1.1f, 1.3f, i / 3f);
                var hip = at - e2 * span * 0.08f + nrm * span * 0.03f;
                var knee = hip + (e1 * s * Mathf.Cos(a) - e2 * Mathf.Sin(a)) * span * 0.28f + nrm * span * 0.06f;
                var tip = knee + (e1 * s * Mathf.Cos(a * 1.3f) - e2 * Mathf.Sin(a * 1.3f)) * span * 0.3f;
                NestThread(b, hip, knee, span * 0.012f, new Color(0.14f, 0.12f, 0.10f));
                NestThread(b, knee, tip, span * 0.009f, new Color(0.70f, 0.58f, 0.20f));
            }
        }

        // Attercopus: no web, as it had no spinnerets to weave one: a damp Devonian bank of moss and
        // leafless early plants, burrows in it each lined with silk that spreads from its mouth in a
        // sheet over the ground, trip lines out to the stems, a silk-wrapped egg mass; the animal at a
        // burrow's mouth
        static void SpiderSilkBurrows(Builder b, System.Random rng, float size, Vector3 off, BioworkLook look)
        {
            NestPatch(b, Vector3.zero, 0.4f * size, 8, 72, off, (p, r) =>
            {
                float t = Mathf.Clamp01(r / (0.4f * size));
                var c = Color.Lerp(new Color(0.30f, 0.26f, 0.20f), new Color(0.36f, 0.40f, 0.22f), Mathf.Clamp01(NestNoise(p + off, 7f / size) + 0.3f)) * (0.85f + 0.25f * Hash01(p * 21f));
                return (0.005f * size * (1f - t) + 0.003f * size * NestNoise(p + off, 15f / size), c);
            }, 0.3f, true);
            // the early plants: clumps of leafless, forking green stems tipped with spore cases
            var stems = new List<Vector3>();
            for (int k = 0; k < 9; k++)
            {
                float a = (k + Range(rng, -0.3f, 0.3f)) * Mathf.PI * 2f / 9f, d = Range(rng, 0.22f, 0.36f) * size;
                var root = new Vector3(Mathf.Cos(a) * d, 0f, Mathf.Sin(a) * d);
                for (int s = 0; s < 3; s++)
                    NestForkStem(b, rng, root + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.015f * size,
                                 new Vector3(Range(rng, -0.25f, 0.25f), 1f, Range(rng, -0.25f, 0.25f)).normalized, Range(rng, 0.05f, 0.08f) * size, 0.004f * size, 2, size, stems);
                AddBlob(b, rng, root + Vector3.up * 0.004f * size, Range(rng, 0.02f, 0.035f) * size, 0.4f, 1, Shade(rng, new Color(0.30f, 0.44f, 0.18f), 0.1f)); // moss
            }
            // the burrows, each with its silk
            var mouths = new List<Vector3>();
            for (int k = 0; k < 5; k++)
            {
                float a = k * Mathf.PI * 2f / 5f + Range(rng, -0.3f, 0.3f), d = k == 0 ? 0.02f * size : Range(rng, 0.1f, 0.2f) * size;
                var at = new Vector3(Mathf.Cos(a) * d, 0f, Mathf.Sin(a) * d);
                mouths.Add(at);
                float r = Range(rng, 0.05f, 0.075f) * size;
                NestPatch(b, at, r, 6, 28, off, (p, dd) =>
                {
                    float t = Mathf.Clamp01(dd / r);
                    var c = t < 0.22f ? Hollow : Silk * Mathf.Lerp(0.95f, 0.55f, t) * (0.9f + 0.15f * Hash01(p * 37f));
                    return (t < 0.22f ? -0.004f * size : 0.007f * size * (1f - t) + 0.002f * size, c);
                }, 0.4f, true);
                AddLimb(b, at + Vector3.up * 0.001f * size, at + Vector3.up * 0.008f * size, 0.014f * size, 0.012f * size, Silk * 0.9f); // the silk collar
                for (int i = 0; i < 9; i++) // trip lines
                {
                    float ta = Range(rng, 0f, Mathf.PI * 2f);
                    var e = at + new Vector3(Mathf.Cos(ta), 0f, Mathf.Sin(ta)) * Range(rng, 0.08f, 0.15f) * size;
                    if (stems.Count > 0 && i < 3) e = stems[rng.Next(stems.Count)];
                    NestThread(b, at + Vector3.up * 0.006f * size, e + Vector3.up * 0.002f * size, 0.0009f * size, Silk * 0.9f);
                }
            }
            // a silk-wrapped egg mass by one burrow
            AddBlob(b, rng, mouths[1] + new Vector3(0.03f, 0.008f, -0.02f) * size, 0.016f * size, 0.7f, 1, Silk * 0.95f);
            // the animal itself, at the main burrow's mouth
            float yaw = Range(rng, 0f, Mathf.PI * 2f);
            var by = mouths[0] + new Vector3(Mathf.Cos(yaw), 0f, Mathf.Sin(yaw)) * 0.03f * size + Vector3.up * 0.006f * size;
            if (!AddBuilderModel(b, look, by, 0.11f * size, yaw, 0f, 1f, true))
            {
                NestBead(b, by + Vector3.up * 0.006f * size, new Vector3(Mathf.Cos(yaw), 0f, Mathf.Sin(yaw)), Vector3.up, 0.014f * size, 0.007f * size, new Color(0.32f, 0.22f, 0.14f));
                AddLimb(b, by, by - new Vector3(Mathf.Cos(yaw), 0f, Mathf.Sin(yaw)) * 0.04f * size, 0.002f * size, 0.0008f * size, new Color(0.32f, 0.22f, 0.14f)); // the whip tail
            }
        }

        // A leafless early land plant's stem (Psilophyton-like), forking `depth` times, each tip a spore case
        static void NestForkStem(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, float size, List<Vector3> tips)
        {
            var to = from + dir * len;
            AddLimb(b, from, to, r, r * 0.8f, Shade(rng, new Color(0.40f, 0.52f, 0.24f), 0.08f));
            if (depth == 0)
            {
                AddBlob(b, rng, to, r * 1.6f, 1.4f, 0, new Color(0.62f, 0.52f, 0.26f));
                tips.Add(to);
                return;
            }
            var side = Vector3.Cross(dir, new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f))).normalized;
            for (int s = -1; s <= 1; s += 2)
                NestForkStem(b, rng, to, (dir + side * s * 0.5f).normalized, len * 0.8f, r * 0.8f, depth - 1, size, tips);
        }

        // A horsetail (Equisetum): a straight green stem jointed by dark nodes, a whorl of slender
        // branches at each, a cone at its tip; returns the tip (for the web's anchor lines)
        static Vector3 NestHorsetail(Builder b, System.Random rng, Vector3 root, float h, float size)
        {
            const int nodes = 6;
            var lean = new Vector3(Range(rng, -0.08f, 0.08f), 1f, Range(rng, -0.08f, 0.08f)).normalized;
            var green = Shade(rng, new Color(0.40f, 0.54f, 0.26f), 0.08f);
            float r = 0.006f * size;
            for (int k = 0; k < nodes; k++)
            {
                var a = root + lean * h * k / nodes; var c = root + lean * h * (k + 1) / nodes;
                AddLimb(b, a, c, r * (1f - 0.08f * k), r * (1f - 0.08f * (k + 1)), k % 2 == 0 ? green : green * 0.92f);
                if (k == 0) continue;
                for (int w = 0; w < 7; w++) // the whorl, drooping
                {
                    float wa = w * Mathf.PI * 2f / 7f + k;
                    var d = new Vector3(Mathf.Cos(wa), -0.35f, Mathf.Sin(wa));
                    float l = 0.045f * size * (1f - 0.12f * k);
                    var side = Vector3.Cross(d, Vector3.up).normalized * 0.0016f * size;
                    NestTri2(b, a - side, a + side, a + d * l, green * 0.9f);
                }
            }
            var tip = root + lean * h;
            AddBlob(b, rng, tip + lean * 0.01f * size, 0.008f * size, 1.6f, 0, new Color(0.46f, 0.38f, 0.22f));
            return tip;
        }

        // A fern frond from `root`, heading `yaw`, `len` long, arching up by `rise` (0..1): a rachis
        // with pairs of leaflets shrinking toward the tip
        static void NestFern(Builder b, System.Random rng, Vector3 root, float yaw, float len, float rise, float size, Color green)
        {
            var dir = new Vector3(Mathf.Cos(yaw), 0f, Mathf.Sin(yaw));
            var side = Vector3.Cross(Vector3.up, dir);
            const int n = 7;
            var pts = new Vector3[n + 1];
            for (int i = 0; i <= n; i++)
            {
                float t = i / (float)n;
                pts[i] = root + dir * len * t + Vector3.up * len * rise * Mathf.Sin(t * Mathf.PI * 0.8f);
            }
            var col = Shade(rng, green, 0.1f);
            for (int i = 0; i < n; i++)
            {
                var a = pts[i]; var c = pts[i + 1];
                NestTri2(b, a - side * 0.002f * size, a + side * 0.002f * size, c, col * 0.8f);
                float w = len * 0.3f * (1f - i / (float)n);
                for (int s = -1; s <= 1; s += 2)
                    NestTri2(b, a, Vector3.Lerp(a, c, 0.8f), Vector3.Lerp(a, c, 0.4f) + side * s * w - Vector3.up * w * 0.25f, col * (s < 0 ? 1f : 0.92f));
            }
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
        // outward, the dense hub, dew drops, the spider (Araneus) head down at the hub. `nr` radii,
        // `turns` of spiral, the frame `below` and `above` times as far from the hub (the golden
        // orb-weavers' hub sits high), threads `thick` times as thick
        static void NestOrbWeb(Builder b, System.Random rng, Vector3 hub, Vector3 e1, Vector3 e2, float R, float size, Vector3[] anchors)
            => NestOrbWeb(b, rng, hub, e1, e2, R, size, anchors, Silk, 22, 19, 1.2f, 1f, 1f, true);

        static void NestOrbWeb(Builder b, System.Random rng, Vector3 hub, Vector3 e1, Vector3 e2, float R, float size, Vector3[] anchors,
                               Color silk, int nr, int turns, float below, float above, float thick, bool araneus)
        {
            float w = 0.0013f * size * thick;
            // the frame: an irregular polygon round the hub, larger below (webs hang so)
            const int nf = 6;
            var frame = new Vector3[nf];
            for (int k = 0; k < nf; k++)
            {
                float a = (k + Range(rng, -0.15f, 0.15f)) * Mathf.PI * 2f / nf + 0.3f;
                float rr = R * Range(rng, 0.92f, 1.08f) * (Mathf.Sin(a) < 0f ? below : above);
                frame[k] = hub + (e1 * Mathf.Cos(a) + e2 * Mathf.Sin(a)) * rr;
            }
            for (int k = 0; k < nf; k++) NestThread(b, frame[k], frame[(k + 1) % nf], w * 1.3f, silk);
            // anchor lines from the frame to the plants and the ground
            foreach (var an in anchors)
            {
                var best = frame[0];
                foreach (var f in frame) if ((f - an).sqrMagnitude < (best - an).sqrMagnitude) best = f;
                NestThread(b, best, an, w * 1.3f, silk);
            }
            // where a ray from the hub meets the frame
            Vector3 Edge(float a)
            {
                var dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                float bestT = R * Mathf.Max(below, above) * 1.2f;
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
            var ang = new float[nr]; var ends = new Vector3[nr];
            for (int k = 0; k < nr; k++)
            {
                ang[k] = (k + Range(rng, -0.2f, 0.2f)) * Mathf.PI * 2f / nr;
                ends[k] = Edge(ang[k]);
                NestThread(b, hub, ends[k], w, silk);
            }
            Vector3 On(int k, float f) => Vector3.Lerp(hub, ends[((k % nr) + nr) % nr], f);
            // the hub: a dense, irregular little spiral; then the free zone; then the capture spiral
            var drops = new List<(Vector3, Vector3)>();
            for (int s = 0; s < turns * nr; s++)
            {
                float f0 = Mathf.Lerp(0.24f, 0.97f, Mathf.Pow(s / (float)(turns * nr), 0.9f));
                float f1 = Mathf.Lerp(0.24f, 0.97f, Mathf.Pow((s + 1) / (float)(turns * nr), 0.9f));
                var a = On(s, f0); var c = On(s + 1, f1);
                NestThread(b, a, c, w * 0.7f, silk * 0.85f);
                if (Hash01(a * 53f) > 0.8f) drops.Add((a, c));
            }
            for (int s = 0; s < 6 * nr; s++)
            {
                float f0 = 0.02f + 0.1f * s / (6f * nr), f1 = 0.02f + 0.1f * (s + 1) / (6f * nr);
                NestThread(b, On(s, f0 * Range(rng, 0.85f, 1.15f)), On(s + 1, f1 * Range(rng, 0.85f, 1.15f)), w * 0.8f, silk);
            }
            foreach (var (a, c) in drops)
                NestBead(b, Vector3.Lerp(a, c, Range(rng, 0.2f, 0.8f)), e1, Vector3.Cross(e1, e2), Range(rng, 0.0026f, 0.0045f) * size, Range(rng, 0.0026f, 0.0045f) * size, NestDew);
            if (!araneus) return;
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

        // Arachnocampa's own grotto (its only builder) adds the New Zealand bush round the cave mouth,
        // tree ferns and ferns, and the stream that runs out of it, as at Waitomo; and more lights
        static void FineGlowwormGrotto(Builder b, System.Random rng, float size, BioworkLook look)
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
            bool own = look.Is("arachnocampa_luminosa");
            for (int k = 0, lights = own ? 175 : 150; k < lights; k++)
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
            if (own) GrottoBush(b, rng, size, off, z0);
            NestPreview(b, from);
        }

        // The bush at the glowworms' cave: the stream out of its mouth, tree ferns either side, ferns
        // along the foot of the rock
        static void GrottoBush(Builder b, System.Random rng, float size, Vector3 off, float z0)
        {
            var stream = NestWander(rng, new Vector3(0.02f * size, 0f, z0 + 0.12f * size), new Vector3(Range(rng, -0.12f, 0.12f) * size, 0f, -0.74f * size), 0.06f * size, 10);
            NestRibbon(b, stream, 0.07f * size, new Color(0.10f, 0.17f, 0.20f), 0.005f * size);
            NestRibbon(b, stream, 0.02f * size, new Color(0.30f, 0.42f, 0.46f), 0.006f * size); // the light on the water
            var fern = new Color(0.24f, 0.44f, 0.20f);
            for (int s = -1; s <= 1; s += 2)
            {
                var root = new Vector3(s * Range(rng, 0.34f, 0.4f) * size, 0f, Range(rng, -0.46f, -0.38f) * size);
                var top = root + new Vector3(-s * 0.02f, Range(rng, 0.2f, 0.26f), 0f) * size;
                AddLimb(b, root, top, 0.022f * size, 0.018f * size, new Color(0.26f, 0.20f, 0.14f));
                for (int k = 0; k < 7; k++)
                    NestFern(b, rng, top, k * Mathf.PI * 2f / 7f + Range(rng, -0.2f, 0.2f), Range(rng, 0.13f, 0.17f) * size, Range(rng, 0.15f, 0.3f), size, fern * Range(rng, 0.9f, 1.15f));
            }
            for (int k = 0; k < 5; k++)
            {
                float x = Range(rng, -0.46f, 0.46f);
                if (Mathf.Abs(x) < 0.14f) x = Mathf.Sign(x) * 0.18f; // not in the stream
                var root = new Vector3(x * size, 0f, Range(rng, -0.36f, -0.28f) * size);
                for (int f = 0; f < 4; f++)
                    NestFern(b, rng, root, Range(rng, 0f, Mathf.PI * 2f), Range(rng, 0.07f, 0.1f) * size, Range(rng, 0.5f, 0.9f), size, fern * Range(rng, 0.95f, 1.2f));
            }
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
