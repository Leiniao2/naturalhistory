using System.Collections.Generic;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    // Detailed models of the reef bioworks (BioworkMeshes.CreateBiowork), each a whole patch of reef
    // on its own bed, built from smooth surfaces (ReefGrid) rather than the map's faceted props:
    //   TubeReef      the Ediacaran Nama reefs: thickets of Cloudina, tubes of funnels stacked one in
    //                 another, and goblet-shaped Namacalathus, on clotted microbial mounds and mats
    //   SpongeReef    archaeocyath–calcimicrobe mounds: double-walled porous cups, bushy Epiphyton,
    //                 globular radiocyaths, with vase, glass and encrusting sponges
    //   CoralReef     before the Triassic tabulate heads (honeycomb Favosites, chain Halysites,
    //                 organ-pipe Syringopora), rugose horn corals and colonies, stromatoporoid domes,
    //                 lacy bryozoans, crinoids and brachiopods; after, a scleractinian reef: staghorn
    //                 and table Acropora, brain corals, Porites boulders, pillar coral, sea fans,
    //                 leather and finger soft corals, giant clams, barrel and tube sponges, coralline
    //                 rock, sand channels and rubble
    //   CrinoidGarden stalked sea lilies with jointed stems, cirri and pinnulate arms spread into
    //                 filtering fans across the current, lacy and screw-shaped bryozoans, brachiopods
    //                 and broken stems on a bed of skeletal debris
    // Those are the generic reefs (no builder). A builder's reef is made of the builder itself
    // (ReefColony: copies of its own map model, then smaller members drawn in its likeness), on the
    // bed it lived on and grown as it grew: Cloudina thickets, Funisia clumps, archaeocyath cups,
    // glass-sponge meadows, plate sponges, tabulate heads, chain corals, horn-coral grounds, staghorn
    // thickets, table tiers, sea-lily meadows, a raft of Uintacrinus, bryozoan groves
    public static partial class MapFeatureMeshes
    {
        // The tile's size, for what depends on how big a part is against it (ReefTube's sides)
        static float reefSize = 1f;

        // Each builder's reef is made of the builder (BioworkLook): mostly copies of its own model,
        // grown the way that species grew; no builder (older saves), the period's mixed reef
        static void FineTubeReef(Builder b, System.Random rng, float size, BioworkLook look)
        {
            reefSize = Mathf.Max(size, 1e-4f);
            ReefDense = ReefDenser;
            if (look.Builder == null) ReefNama(b, rng, size);
            else if (look.Is("funisia_dorothea")) ReefFunisiaClumps(b, rng, size, look);
            else if (look.Is("namacalathus_hermanastes")) ReefGobletMeadow(b, rng, size, look);
            else if (look.Is("sabellidites_cambriensis")) ReefSabelliditesTangle(b, rng, size, look);
            else if (look.Is("sinotubulites_baimatuoensis")) ReefSinotubulitesHeaps(b, rng, size, look);
            else if (look.Is("conotubus_hemiannulatus")) ReefConotubusBouquets(b, rng, size, look);
            else ReefCloudinaThickets(b, rng, size, look); // the Cloudinas, and any other tube builder
            SeaFinish(b, size); // spread over the tile, varied in colour, crevices and undersides darker
        }

        static void FineSpongeReef(Builder b, System.Random rng, float size, BioworkLook look)
        {
            reefSize = Mathf.Max(size, 1e-4f);
            ReefDense = ReefDenser;
            if (look.Builder == null) ReefArchaeocyath(b, rng, size);
            else if (look.Is("Archaeocyath", "antarcticocyathus_webersi")) ReefArchaeocyathCups(b, rng, size, look);
            else if (look.Is("namapoikia_rietoogensis")) ReefNamapoikiaCrusts(b, rng, size, look);
            else if (look.Is("actinostroma_clathratum")) ReefStromatoporoidDomes(b, rng, size, look);
            else if (look.Is("gigantospongia_discoforma")) ReefPlateSponges(b, rng, size, look);
            else if (look.Is("tedania_ignis")) ReefFireSponge(b, rng, size, look);
            else if (look.Is("eocyathispongia_qiania", "coronacollina_acula", "thectardis_avalonensis", "palaeophragmodictya_reticulata"))
                ReefEdiacaranSponges(b, rng, size, look);
            else ReefSpongeMeadow(b, rng, size, look); // glass sponges, Hazelia, Choia and the rest of the soft bottoms
            SeaFinish(b, size); // spread over the tile, varied in colour, crevices and undersides darker
        }

        static void FineCoralReef(Builder b, System.Random rng, float size, GeologicalAge age, BioworkLook look)
        {
            reefSize = Mathf.Max(size, 1e-4f);
            ReefDense = ReefDenser;
            if (look.Builder == null)
            {
                if (age >= GeologicalAge.Triassic) ReefScleractinian(b, rng, size);
                else ReefPaleozoic(b, rng, size);
            }
            else if (look.Is("Coralomorph")) ReefCoralomorphCups(b, rng, size, look);
            else if (look.Is("halysites_catenularia", "halysites_priscus")) ReefChainCorals(b, rng, size, look);
            else if (look.Is("streptelasma_corniculum", "grewingkia_canadensis", "goniophyllum_pyramidale", "heliophyllum_halli"))
                ReefHornCorals(b, rng, size, look);
            else if (look.Is("lithostrotion_vorticale", "waagenophyllum_indicum")) ReefRugoseThickets(b, rng, size, look);
            else if (look.Is("columnaria_alveolata")) ReefMassiveHeads(b, rng, size, look);
            else if (look.Is("table_coral")) ReefTableTiers(b, rng, size, look);
            else if (look.Is("staghorn_coral", "thecosmilia_trichotoma", "retiophyllia_frechi")) ReefBranchingThicket(b, rng, size, look);
            else if (look.Is("Rugose coral")) ReefHornCorals(b, rng, size, look);
            else ReefMassiveHeads(b, rng, size, look); // Favosites, Columnaria, Moorowipora, brain coral, and any other
            SeaFinish(b, size); // spread over the tile, varied in colour, crevices and undersides darker
        }

        static void FineCrinoidGarden(Builder b, System.Random rng, float size, BioworkLook look)
        {
            reefSize = Mathf.Max(size, 1e-4f);
            ReefDense = CrinoidDenser;
            if (look.Builder == null) ReefCrinoids(b, rng, size);
            else if (look.Is("uintacrinus_socialis")) ReefUintacrinusRaft(b, rng, size, look);
            else if (look.Is("scyphocrinites_elegans")) ReefScyphocrinitesFloats(b, rng, size, look);
            else if (look.Is("Bryozoan")) ReefBryozoanColonies(b, rng, size, look);
            else ReefCrinoidMeadow(b, rng, size, look);
            SeaFinish(b, size); // spread over the tile, varied in colour, crevices and undersides darker
        }

        // ---------- The builder's own colony ----------

        // How many vertices of builder-model copies each reef takes (about the mixed reef's own count, less its bed)
        const int TubeBudget = 26000, SpongeBudget = 28000, CoralBudget = 36000, CrinoidBudget = 36000; // (so no reef comes to 100k triangles)

        // How much denser every reef's animals stand (ReefSpots, ReefClump) and how much bigger, above
        // all taller, its colony members grow (ReefColony) than each reef asks: a reef is a thicket of
        // its builders, standing well above the seabed, not a scatter over it
        // (sea lilies 1.2 times only: each a stem, cirri and pinnulate arms, they are the heaviest)
        const float ReefDenser = 1.6f, CrinoidDenser = 1.2f, ReefGrow = 1.45f;
        static float ReefDense = ReefDenser; // the reef being built's (Fine*Reef, FineCrinoidGarden)

        // One member of a colony: where it stands, its size (its largest extent), turned and leaning
        // (radians, toward its yaw: AddBuilderModel)
        struct ReefMember
        {
            public Vector3 Foot; public float Size, Yaw, Tilt;
            public ReefMember(Vector3 foot, float size, float yaw, float tilt) { Foot = foot; Size = size; Yaw = yaw; Tilt = tilt; }
        }

        // How many copies of the builder's model `budget` vertices allow, at most `most` (0: it has no model)
        static int ReefCopies(BioworkLook look, int budget, int most)
        {
            int v = BuilderModelVertices(look);
            return v > 0 ? Mathf.Clamp(budget / v, 1, most) : 0;
        }

        // The colony: the biggest members copies of the builder's own model, `copies` of them, the
        // rest (all of them if it has no model) drawn by `draw` in its likeness
        static void ReefColony(Builder b, System.Random rng, BioworkLook look, List<ReefMember> members, int copies, System.Action<ReefMember> draw)
        {
            members.Sort((x, y) => y.Size.CompareTo(x.Size));
            foreach (var m0 in members)
            {
                var m = m0; m.Size *= ReefGrow;
                if (copies > 0 && AddBuilderModel(b, look, m.Foot, m.Size, m.Yaw, m.Tilt, Range(rng, 0.84f, 1.06f), true)) { copies--; continue; }
                draw?.Invoke(m);
            }
        }

        // Members in a clump round `centre`, `spread` across: the biggest in the middle, smaller and
        // leaning out (by up to `lean`) toward its edge
        static void ReefClump(System.Random rng, List<ReefMember> into, int count, Vector2 centre, float spread, float min, float max, float lean,
                              System.Func<Vector2, Vector3> on)
        {
            count = Mathf.CeilToInt(count * ReefDense);
            for (int k = 0; k < count; k++)
            {
                float t = count == 1 ? 0f : Mathf.Sqrt((k + Range(rng, 0f, 1f)) / count), a = Range(rng, 0f, 6.28f);
                var out1 = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                into.Add(new ReefMember(on(centre + out1 * spread * t), Mathf.Lerp(max, min, t) * Range(rng, 0.88f, 1.08f), Mathf.Atan2(out1.x, out1.y),
                                        lean * t * Range(rng, 0.5f, 1f)));
            }
        }

        // Members spread over the bed, at least `gap` apart, leaning any way by up to `lean`
        static void ReefSpread(System.Random rng, List<ReefMember> into, int count, float radius, float gap, float min, float max, float lean,
                               System.Func<Vector2, Vector3> on, List<Vector2> taken)
        {
            foreach (var p in ReefSpots(rng, count, radius, gap, taken))
                into.Add(new ReefMember(on(p), Range(rng, min, max), Range(rng, 0f, 6.28f), Range(rng, 0f, lean)));
        }

        // The builder's own colour, for the members drawn in its likeness: its model's mean colour
        // (`fallback`, in the builder's tint, if it has none)
        static readonly Dictionary<string, Color> builderTones = new();
        static Color ReefTone(BioworkLook look, Color fallback)
        {
            var mesh = BuilderMesh(look);
            if (mesh == null) return look.Tint(fallback);
            if (builderTones.TryGetValue(look.Builder.model, out var tone)) return tone;
            var colors = mesh.colors;
            tone = look.Tint(fallback);
            if (colors.Length > 0)
            {
                var sum = Color.black;
                foreach (var c in colors) sum += c;
                tone = sum / colors.Length * 1.1f; // a little lighter: the mean of a model takes in its shaded hollows
                tone.a = 1f;
            }
            return builderTones[look.Builder.model] = tone;
        }

        // A point on a mound (`c` its centre, `r` across) or on the bed round it, up its flank as far as it reaches
        static Vector3 ReefOnMound(System.Func<Vector2, Vector3> on, Vector2 c, float r, Vector2 p, float rise = 0.47f) =>
            on(p) + Vector3.up * r * rise * Mathf.Sqrt(Mathf.Max(0f, 1f - (p - c).magnitude / r));

        // ---------- Colours ----------

        static readonly Color ReefSand        = new(0.70f, 0.66f, 0.56f);
        static readonly Color ReefRock        = new(0.50f, 0.47f, 0.41f);
        static readonly Color ReefCoralline   = new(0.74f, 0.50f, 0.58f); // crustose coralline algae
        static readonly Color ReefTurf        = new(0.44f, 0.42f, 0.36f); // dead, crusted skeleton
        static readonly Color ReefStaghorn    = new(0.72f, 0.54f, 0.46f);
        static readonly Color ReefStagTip     = new(0.88f, 0.84f, 0.74f); // pale growing tips
        static readonly Color ReefTablePlate  = new(0.54f, 0.60f, 0.40f);
        static readonly Color ReefBrainRidge  = new(0.76f, 0.66f, 0.40f);
        static readonly Color ReefBrainGroove = new(0.30f, 0.42f, 0.28f);
        static readonly Color ReefPorites     = new(0.78f, 0.66f, 0.38f);
        static readonly Color ReefPillar      = new(0.72f, 0.64f, 0.48f);
        static readonly Color ReefFanPurple   = new(0.62f, 0.36f, 0.60f);
        static readonly Color ReefFanOrange   = new(0.78f, 0.42f, 0.22f);
        static readonly Color ReefLeather     = new(0.80f, 0.74f, 0.50f);
        static readonly Color ReefFinger      = new(0.58f, 0.46f, 0.58f);
        static readonly Color ReefClamShell   = new(0.82f, 0.78f, 0.68f);
        static readonly Color ReefClamMantle  = new(0.18f, 0.46f, 0.58f);
        static readonly Color ReefBarrel      = new(0.54f, 0.32f, 0.24f);
        static readonly Color ReefTubePurple  = new(0.50f, 0.32f, 0.52f);
        static readonly Color ReefTubeYellow  = new(0.84f, 0.68f, 0.28f);
        static readonly Color ReefRubble      = new(0.66f, 0.64f, 0.58f);
        // Paleozoic (their living colours are unknown: the muted browns, olives and tans of living reef builders)
        static readonly Color ReefLimeMud     = new(0.50f, 0.47f, 0.40f);
        static readonly Color ReefFavosites   = new(0.80f, 0.68f, 0.48f);
        static readonly Color ReefHalysites   = new(0.86f, 0.78f, 0.60f);
        static readonly Color ReefSyringopora = new(0.94f, 0.82f, 0.62f);
        static readonly Color ReefRugose      = new(0.84f, 0.64f, 0.44f);
        static readonly Color ReefStromato    = new(0.56f, 0.50f, 0.40f);
        static readonly Color ReefBryozoan    = new(0.98f, 0.84f, 0.60f);
        static readonly Color ReefBrachiopod  = new(0.74f, 0.66f, 0.52f);
        // Ediacaran and Cambrian
        static readonly Color ReefMat         = new(0.42f, 0.42f, 0.30f); // microbial mat
        static readonly Color ReefPinkMat     = new(0.62f, 0.54f, 0.48f); // the Nama mats' pinkish cream
        static readonly Color ReefClot        = new(0.36f, 0.34f, 0.28f); // thrombolite clots
        static readonly Color ReefCloudina    = new(0.92f, 0.86f, 0.76f);
        static readonly Color ReefArchaeo     = new(0.90f, 0.80f, 0.60f);
        static readonly Color ReefEpiphyton   = new(0.26f, 0.28f, 0.22f);
        static readonly Color ReefGlassSponge = new(0.80f, 0.80f, 0.74f);
        // Living colours of modern reef corals, each colony tinted toward one (ReefTint): tans,
        // ochres, greens, purples, pinks (white: as drawn)
        static readonly Color[] ReefLiveTints =
        {
            Color.white, new(0.86f, 0.72f, 0.52f), new(0.92f, 0.70f, 0.36f), new(0.56f, 0.72f, 0.46f), new(0.64f, 0.50f, 0.70f),
            new(0.90f, 0.60f, 0.64f), new(0.70f, 0.78f, 0.56f), new(0.80f, 0.62f, 0.44f),
        };

        // Everything added since `from` tinted toward `tint` (its lightness kept)
        static void ReefTint(Builder b, int from, Color tint)
        {
            if (tint == Color.white) return;
            float lum = Mathf.Max(0.05f, tint.grayscale);
            var k = new Color(Mathf.Lerp(1f, tint.r / lum, 0.6f), Mathf.Lerp(1f, tint.g / lum, 0.6f), Mathf.Lerp(1f, tint.b / lum, 0.6f));
            for (int i = from; i < b.VertexCount; i++)
            {
                var c = b.VertexColor(i);
                b.SetVertexColor(i, new Color(c.r * k.r, c.g * k.g, c.b * k.b, c.a));
            }
        }

        static readonly Color[] ReefCrinoidColors =
        {
            new(0.92f, 0.82f, 0.62f), new(0.80f, 0.32f, 0.26f), new(0.94f, 0.58f, 0.26f), new(0.56f, 0.32f, 0.54f), new(0.92f, 0.78f, 0.36f),
            new(0.64f, 0.24f, 0.32f), new(0.86f, 0.56f, 0.58f),
        };

        // ---------- Surfaces ----------

        // A smooth surface through a grid of points (rows i, columns j; `wrap`: the last column meets the
        // first), normals from the grid and facing away from `inside` (judged on the first rows), so
        // a sweep that folds over a rim into a cup keeps facing out of its solid all the way
        // cutBelow: triangles lying wholly below this height are left out (a bed's edge sunk under the
        // tile's own seabed), their corners with them
        static void ReefGrid(Builder b, Vector3[,] P, Color[,] C, bool wrap, Vector3 inside, float cutBelow = float.NegativeInfinity)
        {
            int R = P.GetLength(0), N = P.GetLength(1);
            var nrm = new Vector3[R, N];
            for (int i = 0; i < R; i++)
                for (int j = 0; j < N; j++)
                {
                    int jp = wrap ? (j + 1) % N : Mathf.Min(j + 1, N - 1), jm = wrap ? (j + N - 1) % N : Mathf.Max(j - 1, 0);
                    nrm[i, j] = Vector3.Cross(P[Mathf.Min(i + 1, R - 1), j] - P[Mathf.Max(i - 1, 0), j], P[i, jp] - P[i, jm]);
                }
            for (int i = 0; i < R; i++) // a pole or a tip (a row that is one point): the next row's mean
                for (int j = 0; j < N; j++)
                {
                    if (nrm[i, j].sqrMagnitude > 1e-20f) continue;
                    int k = i + 1 < R ? i + 1 : i - 1;
                    var sum = Vector3.zero;
                    if (k >= 0) for (int l = 0; l < N; l++) sum += nrm[k, l].normalized;
                    nrm[i, j] = sum.sqrMagnitude > 1e-12f ? sum : Vector3.up;
                }
            float vote = 0f;
            for (int i = 0; i < Mathf.Max(1, R / 4); i++)
                for (int j = 0; j < N; j++)
                {
                    nrm[i, j].Normalize();
                    vote += Vector3.Dot(nrm[i, j], P[i, j] - inside);
                }
            float sign = vote >= 0f ? 1f : -1f;
            var idx = new int[R, N];
            for (int i = 0; i < R; i++)
                for (int j = 0; j < N; j++)
                {
                    nrm[i, j] = nrm[i, j].normalized * sign;
                    idx[i, j] = -1; // added when a triangle first uses it
                }
            int J = wrap ? N : N - 1;
            for (int i = 0; i < R - 1; i++)
                for (int j = 0; j < J; j++)
                {
                    int j2 = (j + 1) % N;
                    ReefTri(b, P, C, nrm, idx, i, j, i, j2, i + 1, j2, cutBelow);
                    ReefTri(b, P, C, nrm, idx, i, j, i + 1, j2, i + 1, j, cutBelow);
                }
        }

        static void ReefTri(Builder b, Vector3[,] P, Color[,] C, Vector3[,] n, int[,] idx, int i0, int j0, int i1, int j1, int i2, int j2, float cutBelow)
        {
            var a = P[i0, j0]; var c = P[i1, j1]; var d = P[i2, j2];
            if (a.y < cutBelow && c.y < cutBelow && d.y < cutBelow) return;
            if (Vector3.Cross(c - a, d - a).sqrMagnitude < 1e-16f) return; // collapsed at a pole
            var mid = (a + c + d) / 3f - (n[i0, j0] + n[i1, j1] + n[i2, j2]) * 1e-4f;
            int V(int i, int j) => idx[i, j] >= 0 ? idx[i, j] : idx[i, j] = b.AddVertex(P[i, j], n[i, j], C[i, j]);
            b.AddSharedTri(V(i0, j0), V(i1, j1), V(i2, j2), mid);
        }

        // A tube along `path`, radius[i] round it (0: closed there), `sides` round, rmul(i, j) roughening it
        static void ReefTube(Builder b, IList<Vector3> path, IList<float> radius, int sides, System.Func<int, int, Color> col,
                             System.Func<int, int, float> rmul = null)
        {
            // the thicker tubes rounder than asked, so they don't show as prisms close up (not the
            // ribbed ones, whose ribs are counted in sides)
            if (rmul == null)
            {
                float thick = 0f;
                foreach (var r in radius) thick = Mathf.Max(thick, r);
                sides = Mathf.Max(sides, Mathf.Min(9, Mathf.RoundToInt(thick / reefSize * 950f)));
            }
            int R = path.Count;
            var P = new Vector3[R, sides];
            var C = new Color[R, sides];
            var t0 = (path[1] - path[0]).normalized;
            var u = Vector3.Cross(t0, Mathf.Abs(t0.y) < 0.95f ? Vector3.up : Vector3.right).normalized;
            for (int i = 0; i < R; i++)
            {
                var t = (path[Mathf.Min(i + 1, R - 1)] - path[Mathf.Max(i - 1, 0)]).normalized;
                u = (u - Vector3.Dot(u, t) * t).normalized; // carried along without twisting
                var v = Vector3.Cross(t, u);
                for (int j = 0; j < sides; j++)
                {
                    float a = j * Mathf.PI * 2f / sides;
                    float r = radius[i] * (rmul != null ? rmul(i, j) : 1f);
                    P[i, j] = path[i] + (u * Mathf.Cos(a) + v * Mathf.Sin(a)) * r;
                    C[i, j] = col(i, j);
                }
            }
            ReefGrid(b, P, C, true, path[0]);
        }

        // A surface of revolution about `axis` through profile points (radius, height): up the outside,
        // over a lip and down the inside for a cup
        static void ReefRevolve(Builder b, Vector3 foot, Vector3 axis, IList<Vector2> profile, int segs,
                                System.Func<int, int, Color> col, System.Func<int, int, float> rmul = null, float phase = 0f)
        {
            axis = axis.normalized;
            var u = Vector3.Cross(axis, Mathf.Abs(axis.y) < 0.95f ? Vector3.up : Vector3.right).normalized;
            var v = Vector3.Cross(axis, u);
            int R = profile.Count;
            var P = new Vector3[R, segs];
            var C = new Color[R, segs];
            for (int i = 0; i < R; i++)
                for (int j = 0; j < segs; j++)
                {
                    float a = phase + j * Mathf.PI * 2f / segs;
                    float r = profile[i].x * (rmul != null ? rmul(i, j) : 1f);
                    P[i, j] = foot + axis * profile[i].y + (u * Mathf.Cos(a) + v * Mathf.Sin(a)) * r;
                    C[i, j] = col(i, j);
                }
            ReefGrid(b, P, C, true, foot + axis * profile[0].y - axis * 0.001f);
        }

        // A closed or capped body: from the top pole down to polar angle maxTheta, shape(dir) placing
        // each point (dir: the unit direction from the centre), coloured col(dir, point)
        static void ReefDome(Builder b, Vector3 inside, int rings, int segs, float maxTheta,
                             System.Func<Vector3, Vector3> shape, System.Func<Vector3, Vector3, Color> col)
        {
            var P = new Vector3[rings + 1, segs];
            var C = new Color[rings + 1, segs];
            for (int i = 0; i <= rings; i++)
            {
                float th = maxTheta * i / rings;
                for (int j = 0; j < segs; j++)
                {
                    float ph = j * Mathf.PI * 2f / segs;
                    var dir = new Vector3(Mathf.Sin(th) * Mathf.Cos(ph), Mathf.Cos(th), Mathf.Sin(th) * Mathf.Sin(ph));
                    P[i, j] = shape(dir);
                    C[i, j] = col(dir, P[i, j]);
                }
            }
            ReefGrid(b, P, C, true, inside);
        }

        // A thin sheet (a sea fan, a bryozoan frond) drawn on both sides, `front` its front's direction
        static void ReefSheet(Builder b, Vector3[,] P, Color[,] C, Vector3 front, float thick)
        {
            int R = P.GetLength(0), N = P.GetLength(1);
            var F = new Vector3[R, N]; var K = new Vector3[R, N]; var D = new Color[R, N];
            var mean = Vector3.zero;
            for (int i = 0; i < R; i++)
                for (int j = 0; j < N; j++)
                {
                    F[i, j] = P[i, j] + front * thick * 0.5f;
                    K[i, j] = P[i, j] - front * thick * 0.5f;
                    D[i, j] = C[i, j] * 0.85f;
                    mean += P[i, j];
                }
            mean /= R * N;
            ReefGrid(b, F, C, false, mean - front * 100f);
            ReefGrid(b, K, D, false, mean + front * 100f);
        }

        // A bed: a disc of radius `radius` at height h(x, z), sinking under the seabed at its rim. A
        // square grid mapped onto the disc, so there is no pinched centre
        // The ground a work makes, as heights h(x, z) over a square of half-width `radius`: where h
        // falls below the tile's seabed (y 0) the surface is left out, so it shows only as the
        // work's own patch, its edge sinking into the tile's ground (h is to go below 0 outside it)
        static void ReefBed(Builder b, float radius, int n, System.Func<float, float, float> h, System.Func<float, float, float, Color> col)
        {
            var P = new Vector3[n + 1, n + 1];
            var C = new Color[n + 1, n + 1];
            for (int i = 0; i <= n; i++)
                for (int j = 0; j <= n; j++)
                {
                    float x = (-1f + 2f * i / n) * radius, z = (-1f + 2f * j / n) * radius;
                    float y = h(x, z);
                    P[i, j] = new Vector3(x, y, z);
                    C[i, j] = SeaFade(col(x, z, y), y, 0.012f * radius); // fading into the tile's floor where it sinks under it
                }
            ReefGrid(b, P, C, false, new Vector3(0f, -10f, 0f), 0.001f * radius); // (cut at the floor: the part faded into it would show its grid steps)
        }

        // ---------- Patterns ----------

        // Smooth noise in 3D, about 0.25–0.75
        static float ReefNoise(Vector3 p) =>
            (Mathf.PerlinNoise(p.x + 31.7f, p.y + 11.3f) + Mathf.PerlinNoise(p.y + 5.1f, p.z + 71.9f) + Mathf.PerlinNoise(p.z + 47.3f, p.x + 23.9f)) / 3f;

        // 0 below e0, 1 above e1, smooth between (GLSL smoothstep; Mathf.SmoothStep interpolates instead)
        static float ReefStep(float e0, float e1, float x)
        {
            float t = Mathf.Clamp01((x - e0) / (e1 - e0));
            return t * t * (3f - 2f * t);
        }

        static Color ReefMottle(Color c, Vector3 p, float amount) => c * (1f - amount + 2f * amount * Hash01(p * 7.31f));

        // Irregular polygonal cells (jittered Voronoi): 0 on the walls between cells, larger inside
        static float ReefCellWall(Vector2 q, float seed)
        {
            int ix = Mathf.FloorToInt(q.x), iy = Mathf.FloorToInt(q.y);
            float f1 = 9f, f2 = 9f;
            for (int dx = -1; dx <= 1; dx++)
                for (int dy = -1; dy <= 1; dy++)
                {
                    int cx = ix + dx, cy = iy + dy;
                    var pt = new Vector2(cx + 0.15f + 0.7f * Hash01(new Vector3(cx, cy, seed)), cy + 0.15f + 0.7f * Hash01(new Vector3(cy, seed, cx)));
                    float d = (q - pt).magnitude;
                    if (d < f1) { f2 = f1; f1 = d; } else if (d < f2) f2 = d;
                }
            return f2 - f1;
        }

        static Vector3 ReefRandomDir(System.Random rng) =>
            new Vector3(Range(rng, -1f, 1f), Range(rng, -1f, 1f), Range(rng, -1f, 1f)).normalized;

        static Vector3 ReefOffset(System.Random rng) => new(Range(rng, -50f, 50f), Range(rng, -50f, 50f), Range(rng, -50f, 50f));

        // Places up to `count` things inside `radius`, at least `gap` from each other and from `taken` (added to it):
        // ReefDense times as many as asked, as much closer together
        static List<Vector2> ReefSpots(System.Random rng, int count, float radius, float gap, List<Vector2> taken)
        {
            var spots = Scatter(rng, Mathf.CeilToInt(count * ReefDense), radius, gap / Mathf.Sqrt(ReefDense), taken);
            taken.AddRange(spots);
            return spots;
        }

        // ---------- Scleractinian reef (Triassic on) ----------

        // The knoll of a scleractinian reef: its height H, where its coral rock is (Body, 0..1) and its
        // apron of sand and rubble (Halo)
        static (System.Func<float, float, float> H, System.Func<float, float, float> Body, System.Func<float, float, float> Halo) ReefKnollBed(Builder b, System.Random rng, float s)
        {
            var o = ReefOffset(rng);
            float R = 0.58f * s; // a knoll in the tile, the tile's own seabed round it
            // the reef framework: a lobed knoll of coral rock, cut by sand grooves at its edge
            float Body(float x, float z)
            {
                float r = Mathf.Sqrt(x * x + z * z) / R;
                float body = 1f - ReefStep(0.55f, 0.97f, r + 0.25f * (ReefNoise(new Vector3(x, 0f, z) * 2.4f / s + o) - 0.5f) * 2f);
                float groove = Mathf.Abs(Mathf.Sin(Mathf.Atan2(z, x) * 6f + 3f * ReefNoise(new Vector3(x, 0f, z) * 1.5f / s + o)));
                return body * Mathf.Lerp(Mathf.Lerp(1f, 0.2f, ReefStep(0.45f, 0.8f, r)), 1f, ReefStep(0.15f, 0.6f, groove)); // grooves only toward the edge
            }
            // the apron of coral sand and rubble the reef sheds round itself, sinking into the tile's seabed
            float Halo(float x, float z)
            {
                float r = Mathf.Sqrt(x * x + z * z) / R;
                return 1f - ReefStep(0.85f, 1.15f, r + 0.3f * (ReefNoise(new Vector3(x, 0f, z) * 3.1f / s - o) - 0.5f) * 2f);
            }
            float H(float x, float z)
            {
                float body = Body(x, z);
                return 0.13f * s * body + 0.02f * s * (ReefNoise(new Vector3(x, 0f, z) * 9f / s + o) - 0.5f) * body + 0.018f * s * Halo(x, z) - 0.016f * s;
            }
            Color BedColor(float x, float z, float y)
            {
                var p = new Vector3(x, y, z);
                float t = ReefStep(0.15f, 0.45f, Body(x, z));
                float patch = ReefNoise(p * 6f / s + o * 1.3f);
                var rock = Color.Lerp(ReefRock * 0.85f, ReefRock, ReefStep(0.35f, 0.6f, patch)); // bare dead coral rock
                rock = Color.Lerp(rock, ReefCoralline, ReefStep(0.58f, 0.72f, ReefNoise(p * 11f / s - o)));
                float crust = ReefNoise(p * 8f / s + o * 0.7f); // encrusting corals between the colonies
                rock = Color.Lerp(rock, crust > 0.5f ? ReefBrainRidge * 0.85f : ReefTablePlate, ReefStep(0.6f, 0.7f, Mathf.Abs(crust - 0.5f) + 0.5f));
                return ReefMottle(Color.Lerp(ReefSand, rock, t), p, t > 0.5f ? 0.14f : 0.06f);
            }
            ReefBed(b, 1.45f * R, 64, H, BedColor);
            return (H, Body, Halo);
        }

        static void ReefScleractinian(Builder b, System.Random rng, float s)
        {
            float R = 0.58f * s;
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            var current = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            var (H, Body, Halo) = ReefKnollBed(b, rng, s);
            Vector3 On(Vector2 p, float sink = 0.004f) => new(p.x, H(p.x, p.y) - sink * s, p.y);

            // colonies crowded over the knoll, each kind where it grows: the big massive heads and
            // tables first, then branching thickets and the rest in the gaps; soft corals, fans and
            // sponges on the flanks; mushroom corals and rubble in the sand
            var taken = new List<Vector2>();
            foreach (var p in ReefSpots(rng, 4, 0.3f * s, 0.18f * s, taken)) // the big massive heads the knoll is built of
                ReefPoritesBoulder(b, rng, On(p, 0.02f), Range(rng, 0.12f, 0.16f) * s);
            foreach (var p in ReefSpots(rng, 3, 0.4f * s, 0.18f * s, taken))
                ReefTableCoral(b, rng, On(p), Range(rng, 0.11f, 0.16f) * s);
            int v0 = b.VertexCount; var tint = Color.white;
            foreach (var p in ReefSpots(rng, 56, 0.56f * s, 0.066f * s, taken))
            {
                float body = Body(p.x, p.y), r = p.magnitude / R;
                float g = 0.8f + 0.55f * body * (1f - 0.5f * r); // the biggest colonies up on the knoll's heart, smaller down its flanks
                ReefTint(b, v0, tint); // the colony before this one in its own living colour
                v0 = b.VertexCount; tint = ReefLiveTints[rng.Next(ReefLiveTints.Length)];
                var at = On(p, 0.008f);
                double roll = rng.NextDouble();
                if (body < 0.2f)
                {
                    if (roll < 0.5 && Halo(p.x, p.y) > 0.5f) ReefMushroom(b, rng, On(p, 0.002f), Range(rng, 0.018f, 0.028f) * s * g);
                    continue;
                }
                if (r > 0.6f && roll < 0.3)
                {
                    if (roll < 0.1) ReefSeaFan(b, rng, On(p), Range(rng, 0.09f, 0.14f) * s, current, rng.NextDouble() < 0.65 ? ReefFanPurple : ReefFanOrange);
                    else if (roll < 0.2) ReefTubeSponges(b, rng, at, s, rng.NextDouble() < 0.5 ? ReefTubePurple : ReefTubeYellow);
                    else ReefLeatherCoral(b, rng, On(p), Range(rng, 0.04f, 0.06f) * s * g);
                    continue;
                }
                if (roll < 0.22) ReefStaghornClump(b, rng, at, s * g);
                else if (roll < 0.40) ReefCorymbose(b, rng, at, Range(rng, 0.045f, 0.065f) * s * g);
                else if (roll < 0.55) ReefBrain(b, rng, On(p, 0.012f), Range(rng, 0.05f, 0.08f) * s * g);
                else if (roll < 0.68) ReefFoliaceous(b, rng, at, Range(rng, 0.05f, 0.075f) * s * g);
                else if (roll < 0.74) ReefFingerCoral(b, rng, at, Range(rng, 0.035f, 0.05f) * s * g);
                else if (roll < 0.78) ReefLeatherCoral(b, rng, On(p), Range(rng, 0.035f, 0.05f) * s * g);
                else if (roll < 0.82) ReefGiantClam(b, rng, On(p, 0.01f), Range(rng, 0.03f, 0.042f) * s * g);
                else if (roll < 0.84) ReefBarrelSponge(b, rng, On(p, 0.01f), Range(rng, 0.045f, 0.06f) * s * g);
                else if (roll < 0.9) ReefPillarCoral(b, rng, at, s * 0.7f * g);
                else ReefPoritesBoulder(b, rng, On(p, 0.01f), Range(rng, 0.05f, 0.075f) * s * g);
            }
            ReefTint(b, v0, tint);
            // rubble and broken branches in the sand
            for (int k = 0; k < 70; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt(Range(rng, 0.05f, 1f)) * 1.3f * R;
                var p = new Vector2(Mathf.Cos(a) * d, Mathf.Sin(a) * d);
                if (Body(p.x, p.y) > 0.2f || Halo(p.x, p.y) < 0.45f) continue;
                var at = On(p, 0.002f);
                if (rng.NextDouble() < 0.5)
                    AddBlob(b, rng, at, Range(rng, 0.005f, 0.012f) * s, 0.5f, 0, ReefMottle(ReefRubble, at, 0.1f), true);
                else
                {
                    var dir = new Vector3(Mathf.Cos(a * 3f), Range(rng, -0.05f, 0.15f), Mathf.Sin(a * 3f)).normalized;
                    float len = Range(rng, 0.02f, 0.04f) * s, r = 0.005f * s;
                    ReefTube(b, new[] { at - dir * len * 0.5f, at, at + dir * len * 0.5f, at + dir * (len * 0.5f + r * 0.6f) },
                             new[] { r, r, r * 0.9f, 0f }, 5, (i, j) => ReefMottle(ReefRubble, at + Vector3.one * (i + j), 0.08f));
                }
            }
        }

        // A thicket of staghorn branches from one patch of rock
        static void ReefStaghornClump(Builder b, System.Random rng, Vector3 at, float s)
        {
            var body = ReefStaghorn * Range(rng, 0.85f, 1.1f);
            for (int k = rng.Next(5, 8); k > 0; k--)
            {
                float el = Range(rng, 0.5f, 1.1f), az = Range(rng, 0f, Mathf.PI * 2f);
                var dir = new Vector3(Mathf.Cos(az) * Mathf.Cos(el), Mathf.Sin(el), Mathf.Sin(az) * Mathf.Cos(el));
                ReefAcropora(b, rng, at + new Vector3(Range(rng, -0.015f, 0.015f), 0f, Range(rng, -0.015f, 0.015f)) * s, dir,
                             Range(rng, 0.08f, 0.12f) * s, 0.0095f * s, 1, body, ReefStagTip);
            }
        }

        // Corymbose Acropora: a low, flat-topped bush of short upright branchlets on a spreading base
        static void ReefCorymbose(Builder b, System.Random rng, Vector3 at, float R)
        {
            var body = Color.Lerp(ReefStaghorn, ReefPorites, Range(rng, 0f, 0.6f)) * Range(rng, 0.8f, 1.05f);
            var tip = Color.Lerp(body, ReefStagTip, 0.6f);
            AddBlob(b, rng, at + Vector3.up * 0.15f * R, R * 0.85f, 0.35f, 1, body * 0.7f);
            float top = R * Range(rng, 0.7f, 0.9f), r = R * 0.075f;
            for (int k = rng.Next(18, 26); k > 0; k--)
            {
                float a = Range(rng, 0f, 6.28f), d = Mathf.Sqrt(Range(rng, 0f, 1f)) * R * 0.9f;
                var foot = at + new Vector3(Mathf.Cos(a) * d * 0.6f, 0.2f * R, Mathf.Sin(a) * d * 0.6f);
                var end = at + new Vector3(Mathf.Cos(a) * d, top * Range(rng, 0.85f, 1f) * (1f - 0.3f * d / R), Mathf.Sin(a) * d);
                var dir = (end - foot).normalized;
                var pts = new[] { foot, Vector3.Lerp(foot, end, 0.5f), end, end + dir * r * 0.6f, end + dir * r };
                ReefTube(b, pts, new[] { r * 1.2f, r, r * 0.95f, r * 0.6f, 0f }, 5, (i, j) => i >= 2 ? tip : ReefMottle(body, pts[i] * 5f + Vector3.one * j, 0.08f));
            }
        }

        // Foliaceous plates (Montipora, Turbinaria): thin leafy plates in an overlapping whorl
        static void ReefFoliaceous(Builder b, System.Random rng, Vector3 at, float R)
        {
            var o = ReefOffset(rng);
            var body = Color.Lerp(ReefTablePlate, ReefBrainRidge, Range(rng, 0f, 1f)) * Range(rng, 0.85f, 1.1f);
            float a0 = Range(rng, 0f, 6.28f);
            for (int k = 0, n = rng.Next(4, 7); k < n; k++)
            {
                float a = a0 + k * 6.28f / n + Range(rng, -0.3f, 0.3f), h = Range(rng, 0.1f, 0.8f) * R;
                var c = at + new Vector3(Mathf.Cos(a) * R * 0.45f, h, Mathf.Sin(a) * R * 0.45f);
                var rot = Quaternion.AngleAxis(Range(rng, 25f, 55f), new Vector3(-Mathf.Sin(a), 0f, Mathf.Cos(a))); // tilted up and out
                float pr = R * Range(rng, 0.5f, 0.75f);
                ReefDome(b, c, 6, 28, Mathf.PI, dir =>
                {
                    var flat = new Vector3(dir.x, 0f, dir.z);
                    float lobe = 1f + 0.25f * (ReefNoise(flat * 2f + o + Vector3.one * k) - 0.5f) * 2f;
                    return c + rot * new Vector3(dir.x * pr * lobe, dir.y * pr * 0.06f, dir.z * pr * lobe);
                }, (dir, pos) => ReefMottle(dir.y >= 0f ? Color.Lerp(body, ReefStagTip, ReefStep(0.85f, 1f, new Vector2(dir.x, dir.z).magnitude) * 0.6f) : body * 0.6f, pos * 4f, 0.08f));
            }
        }

        // A mushroom coral (Fungia): a free-living oval disc lying on the sand, ridged with radial septa
        static void ReefMushroom(Builder b, System.Random rng, Vector3 at, float R)
        {
            var rot = Quaternion.Euler(Range(rng, -6f, 6f), Range(rng, 0f, 360f), 0f);
            var body = Color.Lerp(ReefBrainRidge, ReefCoralline, Range(rng, 0f, 0.5f));
            const int septa = 36;
            ReefDome(b, at, 10, septa * 2, Mathf.PI, dir =>
            {
                float ph = Mathf.Atan2(dir.z, dir.x);
                float ridge = dir.y > 0f ? 0.06f * Mathf.Abs(Mathf.Cos(ph * septa * 0.5f)) : 0f;
                return at + rot * new Vector3(dir.x * R * 1.25f, dir.y * R * 0.3f + ridge * R, dir.z * R * 0.9f);
            }, (dir, pos) =>
            {
                float ph = Mathf.Atan2(dir.z, dir.x);
                float mouth = new Vector2(dir.x, dir.z).magnitude < 0.25f ? 0.6f : 1f;
                return body * mouth * (dir.y > 0f ? Mathf.Lerp(0.8f, 1.1f, Mathf.Abs(Mathf.Cos(ph * septa * 0.5f))) : 0.7f);
            });
        }

        // Staghorn Acropora: round branches of near-even thickness forking at narrow angles, pale at the tips
        static void ReefAcropora(Builder b, System.Random rng, Vector3 at, Vector3 dir, float length, float r, int depth, Color body, Color tip)
        {
            const int steps = 6;
            var pts = new List<Vector3> { at - dir * r };
            var rad = new List<float> { r };
            var p = at; var d = dir.normalized;
            float step = length / steps;
            for (int s = 1; s <= steps; s++)
            {
                d = (d + ReefRandomDir(rng) * 0.16f + Vector3.up * 0.06f).normalized;
                p += d * step;
                pts.Add(p); rad.Add(Mathf.Lerp(r, r * 0.8f, s / (float)steps));
                if (depth < 3 && s >= 2 && s < steps - 1 && rng.NextDouble() < 0.32)
                {
                    var side = Vector3.Cross(d, ReefRandomDir(rng)).normalized;
                    float ang = Range(rng, 0.45f, 0.8f);
                    ReefAcropora(b, rng, p, d * Mathf.Cos(ang) + side * Mathf.Sin(ang), length * Range(rng, 0.45f, 0.65f), r * 0.85f, depth + 1, body, tip);
                }
            }
            pts.Add(p + d * r * 0.6f); rad.Add(r * 0.6f);
            pts.Add(p + d * r * 1.0f); rad.Add(0f);
            int n = pts.Count;
            ReefTube(b, pts, rad, 5,
                     (i, j) => ReefMottle(Color.Lerp(body, tip, Mathf.InverseLerp(n * 0.72f, n - 1, i)), pts[i] + Vector3.one * (j * 0.37f), 0.07f),
                     (i, j) => 1f + 0.22f * (Hash01(pts[i] * 3.7f + Vector3.one * (j * 0.53f)) - 0.5f)); // the bumps of its radial corallites
        }

        // Table Acropora: a thin, lobed, slightly dished plate on a short stalk, rough with upright branchlets, pale at its growing rim
        static void ReefTableCoral(Builder b, System.Random rng, Vector3 at, float R)
        {
            var o = ReefOffset(rng);
            var lean = new Vector3(Range(rng, -0.15f, 0.15f), 1f, Range(rng, -0.15f, 0.15f)).normalized;
            float stalkH = R * Range(rng, 0.4f, 0.55f);
            var top = at + lean * stalkH;
            var body = ReefTablePlate * Range(rng, 0.9f, 1.1f);
            ReefTube(b, new[] { at - Vector3.up * 0.01f, at + lean * stalkH * 0.5f, top, top + lean * 0.01f },
                     new[] { R * 0.16f, R * 0.12f, R * 0.18f, R * 0.25f }, 10, (i, j) => ReefMottle(body * 0.8f, at + Vector3.one * (i * 0.3f + j), 0.1f));
            float tilt = Range(rng, -0.08f, 0.08f);
            ReefDome(b, top, 12, 56, Mathf.PI, dir =>
            {
                var flat = new Vector3(dir.x, 0f, dir.z);
                float horiz = flat.magnitude;
                float lobe = 1f + 0.22f * (ReefNoise(flat * 2.4f + o) - 0.5f) * 2.5f;
                float rr = R * lobe;
                float y = dir.y * R * 0.055f + 0.14f * R * horiz * horiz + tilt * dir.x * R;
                if (dir.y > 0f) y += R * 0.025f * (ReefNoise(flat * 16f + o) - 0.3f) * dir.y; // the upright branchlets
                return top + new Vector3(dir.x * rr, y, dir.z * rr);
            }, (dir, pos) =>
            {
                float horiz = new Vector2(dir.x, dir.z).magnitude;
                var c = dir.y >= 0f ? Color.Lerp(body, ReefStagTip, ReefStep(0.9f, 1f, horiz)) : body * 0.62f;
                return ReefMottle(c, pos * 3f, 0.12f);
            });
        }

        // Brain coral (Diploria, Platygyra): a hemisphere of meandering ridges and valleys
        static void ReefBrain(Builder b, System.Random rng, Vector3 at, float R)
        {
            var o = ReefOffset(rng);
            float k = Range(rng, 22f, 28f);
            var radii = new Vector3(R, R * Range(rng, 0.68f, 0.82f), R * Range(rng, 0.85f, 1.1f));
            var ridge = ReefBrainRidge * Range(rng, 0.9f, 1.1f);
            float Meander(Vector3 dir) => Mathf.Abs(Mathf.Sin(ReefNoise(dir * 2.6f + o) * k * Mathf.PI));
            ReefDome(b, at, 20, 52, 1.85f, dir =>
            {
                float lump = 0.07f * (ReefNoise(dir * 1.1f - o) - 0.5f);
                return at + Vector3.Scale(dir * (1f + lump + 0.06f * (Mathf.Sqrt(Meander(dir)) - 0.7f)), radii);
            }, (dir, pos) =>
            {
                var c = Color.Lerp(ReefBrainGroove * 0.8f, ridge * 1.1f, ReefStep(0.3f, 0.8f, Meander(dir)));
                if (dir.y < 0.1f) c = Color.Lerp(c, ReefTurf, Mathf.InverseLerp(0.1f, -0.3f, dir.y));
                return ReefMottle(c, pos * 2f, 0.05f);
            });
        }

        // Massive Porites: a lumpy, lobed boulder, finely pitted, with dead turf-covered patches low down
        static void ReefPoritesBoulder(Builder b, System.Random rng, Vector3 at, float R)
        {
            var o = ReefOffset(rng);
            var radii = new Vector3(R, R * Range(rng, 0.65f, 0.85f), R * Range(rng, 0.8f, 1.05f));
            var body = ReefPorites * Range(rng, 0.88f, 1.08f);
            ReefDome(b, at, 20, 48, 1.9f, dir =>
            {
                float lobes = 0.5f * (ReefNoise(dir * 1.4f + o) - 0.5f) + 0.05f * (ReefNoise(dir * 7f - o) - 0.5f);
                return at + Vector3.Scale(dir * (1f + lobes), radii);
            }, (dir, pos) =>
            {
                float dead = ReefStep(0.6f, 0.75f, ReefNoise(dir * 3f - o)) * Mathf.InverseLerp(0.5f, -0.1f, dir.y);
                var c = Color.Lerp(body, ReefTurf, Mathf.Max(dead, Mathf.InverseLerp(0.05f, -0.3f, dir.y)));
                return ReefMottle(c, pos * 5f, 0.09f);
            });
        }

        // Pillar coral (Dendrogyra): upright round-topped columns from one base, furred with polyps
        static void ReefPillarCoral(Builder b, System.Random rng, Vector3 at, float s)
        {
            for (int k = rng.Next(5, 9); k > 0; k--)
            {
                var foot = at + new Vector3(Range(rng, -0.04f, 0.04f), 0f, Range(rng, -0.04f, 0.04f)) * s;
                float h = Range(rng, 0.1f, 0.24f) * s, r = Range(rng, 0.012f, 0.018f) * s;
                var pts = new List<Vector3>(); var rad = new List<float>();
                var sway = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.015f * s;
                for (int i = 0; i <= 8; i++)
                {
                    float t = i / 8f;
                    pts.Add(foot + Vector3.up * (h * t - 0.01f * s) + sway * Mathf.Sin(t * 2.5f));
                    rad.Add(r * (1f + 0.08f * Mathf.Sin(t * 9f)));
                }
                var top = pts[pts.Count - 1];
                pts.Add(top + Vector3.up * r * 0.6f); rad.Add(r * 0.7f);
                pts.Add(top + Vector3.up * r); rad.Add(0f);
                ReefTube(b, pts, rad, 10, (i, j) => ReefMottle(ReefPillar, pts[i] * 4f + Vector3.one * j, 0.16f),
                         (i, j) => 1f + 0.12f * (Hash01(pts[i] * 9f + Vector3.one * j) - 0.5f));
            }
        }

        // Sea fan (Gorgonia): a broad lacy fan across the current on a short stalk, ribbed by its main branches
        static void ReefSeaFan(Builder b, System.Random rng, Vector3 at, float H, Vector3 current, Color color)
        {
            var o = ReefOffset(rng);
            var side = Vector3.Cross(Vector3.up, current).normalized;
            float W = H * Range(rng, 0.8f, 1.1f), seed = Range(rng, 0f, 100f);
            const int R = 16, N = 22;
            var P = new Vector3[R, N]; var C = new Color[R, N];
            Vector3 Point(float u, float v)
            {
                float rad = u * (0.8f + 0.35f * ReefNoise(new Vector3(v * 1.6f, 0f, 0f) + o));
                return at + Vector3.up * 0.025f * H + (Vector3.up * Mathf.Cos(v) * H + side * Mathf.Sin(v) * W) * rad
                       + current * (0.12f * H * rad * rad * Mathf.Cos(v));
            }
            for (int i = 0; i < R; i++)
                for (int j = 0; j < N; j++)
                {
                    float u = (i + 0.6f) / R, v = Mathf.Lerp(-1.15f, 1.15f, j / (N - 1f));
                    P[i, j] = Point(u, v);
                    float wall = ReefCellWall(new Vector2(u * 16f, v * 12f), seed);
                    C[i, j] = ReefMottle(color * Mathf.Lerp(1.25f, 0.55f, ReefStep(0.04f, 0.16f, wall)), P[i, j], 0.05f);
                }
            ReefSheet(b, P, C, current, 0.006f * H);
            for (int k = 0; k < 9; k++) // the main branches, raised on both faces
            {
                float v = Mathf.Lerp(-1f, 1f, k / 8f) + Range(rng, -0.08f, 0.08f);
                var pts = new List<Vector3>(); var rad = new List<float>();
                pts.Add(at - Vector3.up * 0.01f); rad.Add(0.03f * H);
                for (int i = 1; i <= 8; i++) { float u = i / 8f * 0.95f; pts.Add(Point(u, v * Mathf.Min(1f, u * 3f))); rad.Add(Mathf.Lerp(0.022f, 0.006f, u) * H); }
                pts.Add(pts[pts.Count - 1] + (pts[pts.Count - 1] - pts[pts.Count - 2]).normalized * 0.005f * H); rad.Add(0f);
                ReefTube(b, pts, rad, 5, (i, j) => color * 0.9f);
            }
        }

        // Leather coral (Sarcophyton): a smooth stalk and a broad cap folded at its margin, fuzzy with polyps
        static void ReefLeatherCoral(Builder b, System.Random rng, Vector3 at, float R)
        {
            var o = ReefOffset(rng);
            float h = R * Range(rng, 0.6f, 0.9f);
            var top = at + Vector3.up * h;
            var tone = ReefLeather * Range(rng, 0.9f, 1.08f);
            ReefTube(b, new[] { at - Vector3.up * 0.01f, at + Vector3.up * h * 0.5f, top, top + Vector3.up * 0.002f },
                     new[] { R * 0.45f, R * 0.36f, R * 0.5f, R * 0.7f }, 14, (i, j) => ReefMottle(tone * 1.1f, at + Vector3.one * (i + j * 0.3f), 0.05f));
            float folds = rng.Next(5, 9);
            ReefDome(b, top, 10, 44, Mathf.PI, dir =>
            {
                var flat = new Vector3(dir.x, 0f, dir.z);
                float horiz = flat.magnitude, ph = Mathf.Atan2(dir.z, dir.x);
                float rr = R * (1f + 0.15f * (ReefNoise(flat * 2f + o) - 0.5f) * 2f);
                float fold = 0.22f * R * Mathf.Sin(ph * folds + 4f * ReefNoise(flat + o)) * Mathf.Pow(horiz, 6f);
                return top + new Vector3(dir.x * rr, dir.y * R * 0.12f + 0.12f * R * horiz * horiz + fold, dir.z * rr);
            }, (dir, pos) => ReefMottle(dir.y > 0f ? tone : tone * 0.8f, pos * 6f, dir.y > 0f ? 0.16f : 0.06f));
        }

        // Finger leather coral (Sinularia): blunt finger lobes crowded on a low encrusting base
        static void ReefFingerCoral(Builder b, System.Random rng, Vector3 at, float R)
        {
            var tone = ReefFinger * Range(rng, 0.9f, 1.1f);
            AddBlob(b, rng, at, R * 0.9f, 0.3f, 1, tone * 0.85f);
            for (int k = rng.Next(10, 16); k > 0; k--)
            {
                var foot = at + new Vector3(Range(rng, -0.7f, 0.7f) * R, 0.1f * R, Range(rng, -0.7f, 0.7f) * R);
                var dir = (Vector3.up + new Vector3(Range(rng, -0.5f, 0.5f), 0f, Range(rng, -0.5f, 0.5f))).normalized;
                float len = Range(rng, 0.5f, 1.1f) * R, r = Range(rng, 0.12f, 0.18f) * R;
                var bend = ReefRandomDir(rng) * 0.2f * len;
                var pts = new[] { foot - dir * r, foot + dir * len * 0.4f + bend * 0.3f, foot + dir * len * 0.8f + bend, foot + dir * (len * 0.8f + r * 0.7f) + bend, foot + dir * (len * 0.8f + r) + bend };
                ReefTube(b, pts, new[] { r * 1.1f, r, r * 0.95f, r * 0.6f, 0f }, 8, (i, j) => ReefMottle(tone, pts[i] * 5f + Vector3.one * j, 0.1f));
            }
        }

        // Giant clam (Tridacna): a heavy fluted shell with a wavy gape, its blue-green mantle spread in it
        static void ReefGiantClam(Builder b, System.Random rng, Vector3 at, float L)
        {
            var rot = Quaternion.Euler(Range(rng, -8f, 8f), Range(rng, 0f, 360f), Range(rng, -8f, 8f));
            float Wd = L * 0.55f, Hh = L * 0.5f;
            ReefDome(b, at, 14, 44, Mathf.PI, dir =>
            {
                float ang = Mathf.Atan2(dir.z, dir.x + 1.3f); // ribs fanning from the hinge
                float rib = 0.07f * Mathf.Abs(Mathf.Sin(ang * 7f));
                float gape = 0.22f * Hh * Mathf.Sin(ang * 14f) * Mathf.Pow(1f - Mathf.Abs(dir.y), 4f);
                var local = new Vector3(dir.x * L, dir.y * Hh + gape, dir.z * Wd) * (1f + rib);
                return at + rot * local;
            }, (dir, pos) => ReefMottle(ReefClamShell * (dir.y > 0f ? 1f : 0.8f), pos * 4f, 0.08f));
            var mantle = ReefClamMantle * Range(rng, 0.85f, 1.2f);
            ReefDome(b, at + rot * Vector3.up * Hh * 0.2f, 8, 40, Mathf.PI * 0.55f, dir =>
            {
                float ang = Mathf.Atan2(dir.z, dir.x + 1.3f);
                float edge = 1f + 0.06f * Mathf.Sin(ang * 14f);
                return at + rot * new Vector3(dir.x * L * 0.9f * edge, Hh * 0.2f + dir.y * Hh * 0.35f, dir.z * Wd * 0.45f * edge);
            }, (dir, pos) =>
            {
                float spot = Hash01(pos * 40f) > 0.8f ? 1.5f : 1f; // the iridescent spots
                float rim = new Vector2(dir.x, dir.z).magnitude;
                return Color.Lerp(mantle * spot, mantle * 0.45f + new Color(0.2f, 0.18f, 0.05f), ReefStep(0.75f, 1f, rim));
            });
        }

        // Barrel sponge (Xestospongia): a thick-walled, ridged barrel open at the top
        static void ReefBarrelSponge(Builder b, System.Random rng, Vector3 at, float R)
        {
            float H = R * Range(rng, 1.6f, 2.2f);
            var profile = new List<Vector2>
            {
                new(0f, -0.02f * R), new(0.55f * R, -0.02f * R), new(0.62f * R, 0.12f * H), new(0.78f * R, 0.38f * H), new(0.92f * R, 0.68f * H),
                new(1f * R, 0.95f * H), new(0.94f * R, 1.02f * H), new(0.8f * R, 1.0f * H), new(0.72f * R, 0.85f * H), new(0.6f * R, 0.6f * H),
                new(0.45f * R, 0.42f * H), new(0f, 0.36f * H),
            };
            var tone = ReefBarrel * Range(rng, 0.9f, 1.1f);
            float ridges = rng.Next(9, 13), twist = Range(rng, -1f, 1f);
            ReefRevolve(b, at, Vector3.up + new Vector3(Range(rng, -0.1f, 0.1f), 0f, Range(rng, -0.1f, 0.1f)), profile, 56,
                        (i, j) => i < 7 ? ReefMottle(tone, at + Vector3.one * (i * 0.7f + j * 0.13f), 0.08f) : tone * 1.25f,
                        (i, j) => i is > 1 and < 7 ? 1f + 0.09f * Mathf.Pow(Mathf.Abs(Mathf.Sin(j * Mathf.PI * ridges / 56f + i * 0.25f * twist)), 3f) : 1f);
        }

        // Tube sponges (Aplysina, Callyspongia): a cluster of upright tubes, each open at the top
        static void ReefTubeSponges(Builder b, System.Random rng, Vector3 at, float s, Color color)
        {
            for (int k = rng.Next(4, 8); k > 0; k--)
            {
                float r = Range(rng, 0.012f, 0.018f) * s, h = Range(rng, 0.06f, 0.14f) * s;
                var foot = at + new Vector3(Range(rng, -0.025f, 0.025f), 0f, Range(rng, -0.025f, 0.025f)) * s;
                var axis = (Vector3.up + new Vector3(Range(rng, -0.3f, 0.3f), 0f, Range(rng, -0.3f, 0.3f))).normalized;
                var profile = new List<Vector2>
                {
                    new(0f, -0.01f * s), new(r * 1.1f, -0.01f * s), new(r, 0.3f * h), new(r * 1.05f, 0.7f * h), new(r * 1.15f, h),
                    new(r * 0.95f, h * 1.02f), new(r * 0.72f, h * 0.98f), new(r * 0.66f, h * 0.7f), new(0f, h * 0.62f),
                };
                var c = color * Range(rng, 0.88f, 1.1f);
                ReefRevolve(b, foot, axis, profile, 14, (i, j) => i < 6 ? ReefMottle(c, foot + Vector3.one * (i + j * 0.2f), 0.07f) : c * 0.55f);
            }
        }

        // ---------- Paleozoic reef (Ordovician to Permian) ----------

        // The mound of a Paleozoic reef, its lime-mud flanks crusted with stromatoporoids (H: its height)
        static System.Func<float, float, float> ReefPaleozoicBed(Builder b, System.Random rng, float s)
        {
            var o = ReefOffset(rng);
            float R = 0.6f * s; // a mound in the tile, the tile's own seabed round it
            float H(float x, float z)
            {
                float r = Mathf.Sqrt(x * x + z * z) / R;
                float body = 1f - ReefStep(0.3f, 0.95f, r + 0.3f * (ReefNoise(new Vector3(x, 0f, z) * 2.2f / s + o) - 0.5f) * 2f);
                float apron = 1f - ReefStep(0.8f, 1.12f, r + 0.3f * (ReefNoise(new Vector3(x, 0f, z) * 3.3f / s - o) - 0.5f) * 2f); // its skeletal debris
                return 0.14f * s * body + 0.018f * s * (ReefNoise(new Vector3(x, 0f, z) * 8f / s - o) - 0.5f) * body + 0.018f * s * apron - 0.016f * s;
            }
            Color BedColor(float x, float z, float y)
            {
                var p = new Vector3(x, y, z);
                var c = Color.Lerp(ReefLimeMud, ReefRock * 0.9f, ReefStep(0.0f, 0.03f * s, y));
                c = Color.Lerp(c, ReefRock * 0.8f, 0.45f * ReefStep(0.5f, 0.68f, ReefNoise(p * 7f / s + o)));
                c = Color.Lerp(c, ReefStromato * 1.1f, ReefStep(0.6f, 0.7f, ReefNoise(p * 10f / s - o)) * ReefStep(0.01f, 0.03f * s, y)); // encrusting stromatoporoids and bryozoans
                return ReefMottle(c, p, 0.1f); // speckled with shell and crinoid debris
            }
            ReefBed(b, 1.4f * R, 60, H, BedColor);
            return H;
        }

        static void ReefPaleozoic(Builder b, System.Random rng, float s)
        {
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            var current = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            var H = ReefPaleozoicBed(b, rng, s);
            Vector3 On(Vector2 p, float sink = 0.004f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            var taken = new List<Vector2>();
            foreach (var p in ReefSpots(rng, 5, 0.36f * s, 0.18f * s, taken)) ReefStromatoporoid(b, rng, On(p, 0.02f), Range(rng, 0.1f, 0.15f) * s);
            foreach (var p in ReefSpots(rng, 46, 0.55f * s, 0.066f * s, taken))
            {
                var at = On(p, 0.006f);
                double roll = rng.NextDouble();
                if (roll < 0.17) ReefFavositesHead(b, rng, On(p, 0.01f), Range(rng, 0.05f, 0.08f) * s);
                else if (roll < 0.29) ReefHalysitesChain(b, rng, On(p), s, H);
                else if (roll < 0.4) ReefSyringoporaBundle(b, rng, at, s);
                else if (roll < 0.52) ReefPhaceloid(b, rng, at, s);
                else if (roll < 0.66)
                    for (int k = rng.Next(2, 5); k > 0; k--)
                        ReefHornCoral(b, rng, On(p + new Vector2(Range(rng, -0.03f, 0.03f), Range(rng, -0.03f, 0.03f)) * s, 0.003f), Range(rng, 0.04f, 0.07f) * s, rng.NextDouble() < 0.35);
                else if (roll < 0.76) ReefFenestella(b, rng, On(p), Range(rng, 0.07f, 0.1f) * s, current);
                else if (roll < 0.84) ReefCrinoid(b, rng, On(p, 0.002f), Range(rng, 0.14f, 0.22f) * s, current, ReefCrinoidColors[rng.Next(ReefCrinoidColors.Length)]);
                else if (roll < 0.92)
                    for (int k = rng.Next(3, 6); k > 0; k--)
                        ReefBrachiopodShell(b, rng, On(p + new Vector2(Range(rng, -0.03f, 0.03f), Range(rng, -0.03f, 0.03f)) * s, 0.004f), Range(rng, 0.014f, 0.022f) * s);
                else ReefStromatoporoid(b, rng, On(p, 0.01f), Range(rng, 0.04f, 0.06f) * s);
            }
        }

        // Stromatoporoid: a broad, low dome of stacked layers, bumped with mamelons
        static void ReefStromatoporoid(Builder b, System.Random rng, Vector3 at, float R)
        {
            var o = ReefOffset(rng);
            float seed = Range(rng, 0f, 100f);
            var radii = new Vector3(R, R * Range(rng, 0.35f, 0.5f), R * Range(rng, 0.8f, 1f));
            ReefDome(b, at, 20, 56, 1.8f, dir =>
            {
                float mamelon = 0.06f * ReefStep(0.55f, 0.7f, ReefNoise(dir * 7f + Vector3.one * seed)) * Mathf.Max(0f, dir.y);
                return at + Vector3.Scale(dir * (1f + 0.15f * (ReefNoise(dir * 1.5f + o) - 0.5f) + mamelon), radii);
            }, (dir, pos) =>
            {
                float band = 0.5f + 0.5f * Mathf.Sin((pos.y - at.y) / R * 60f); // the growth layers showing on its flanks
                var c = ReefStromato * Mathf.Lerp(0.82f, 1.05f, band * (1f - Mathf.Max(0f, dir.y)) + Mathf.Max(0f, dir.y) * 0.8f);
                return ReefMottle(c, pos * 3f, 0.06f);
            });
        }

        // Favosites: a head of crowded polygonal corallites, a honeycomb of pale walls round dark pits
        // (`tone`: another colony's colour; `squash`: flatter, a cushion such as Columnaria's)
        static void ReefFavositesHead(Builder b, System.Random rng, Vector3 at, float R, Color? tone = null, float squash = 1f)
        {
            var o = ReefOffset(rng);
            var c0 = tone ?? ReefFavosites;
            float seed = Range(rng, 0f, 100f), cells = Range(rng, 5f, 6.5f);
            var radii = new Vector3(R, R * Range(rng, 0.65f, 0.85f) * squash, R * Range(rng, 0.85f, 1.05f));
            float Wall(Vector3 dir)
            {
                float th = Mathf.Acos(Mathf.Clamp(dir.y, -1f, 1f)), ph = Mathf.Atan2(dir.z, dir.x);
                return ReefCellWall(new Vector2(Mathf.Cos(ph), Mathf.Sin(ph)) * th * cells, seed);
            }
            ReefDome(b, at, 18, 56, 1.85f, dir =>
            {
                float pit = 0.04f * ReefStep(0.05f, 0.3f, Wall(dir));
                return at + Vector3.Scale(dir * (1f + 0.1f * (ReefNoise(dir * 1.3f + o) - 0.5f) - pit), radii);
            }, (dir, pos) =>
            {
                var c = Color.Lerp(c0 * 1.15f, c0 * 0.5f, ReefStep(0.08f, 0.3f, Wall(dir)));
                if (dir.y < 0.05f) c = Color.Lerp(c, ReefTurf, Mathf.InverseLerp(0.05f, -0.3f, dir.y));
                return c;
            });
        }

        // Halysites, chain coral: walls of small oval corallites joined edge to edge, looping into a mesh of open cells
        static void ReefHalysitesChain(Builder b, System.Random rng, Vector3 at, float s, System.Func<float, float, float> H, Color? color = null, float grain = 1f)
        {
            var o = ReefOffset(rng);
            float r = 0.0065f * s * grain, h = Range(rng, 0.03f, 0.045f) * s;
            var tone = (color ?? ReefHalysites) * Range(rng, 0.9f, 1.1f);
            for (int loop = rng.Next(3, 5); loop > 0; loop--)
            {
                var c = at + new Vector3(Range(rng, -0.06f, 0.06f), 0f, Range(rng, -0.06f, 0.06f)) * s;
                float lr = Range(rng, 0.025f, 0.042f) * s, a0 = Range(rng, 0f, 6.28f);
                int n = Mathf.RoundToInt(Mathf.PI * 2f * lr / (r * 1.9f));
                for (int k = 0; k < n; k++)
                {
                    float a = a0 + k * Mathf.PI * 2f / n;
                    float wob = 1f + 0.25f * (ReefNoise(new Vector3(Mathf.Cos(a), Mathf.Sin(a), loop) * 1.5f + o) - 0.5f) * 2f;
                    var p = c + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * lr * wob;
                    p.y = H(p.x, p.z) - 0.004f * s;
                    float hh = h * Range(rng, 0.85f, 1.1f);
                    var tangent = new Vector3(-Mathf.Sin(a), 0f, Mathf.Cos(a));
                    var pts = new[] { p, p + Vector3.up * hh * 0.5f, p + Vector3.up * hh, p + Vector3.up * hh * 1.02f, p + Vector3.up * hh * 0.9f };
                    var rad = new[] { r, r, r, r * 0.75f, 0f };
                    ReefTube(b, pts, rad, 6, (i, j) => i >= 3 ? tone * 0.45f : ReefMottle(tone, p + Vector3.one * (i + j), 0.08f),
                             (i, j) => 1f + 0.35f * Mathf.Abs(Vector3.Dot(tangent, new Vector3(Mathf.Cos(j * Mathf.PI / 3f), 0f, Mathf.Sin(j * Mathf.PI / 3f))))); // oval, long along the chain
                }
            }
        }

        // Syringopora: a bundle of slender, slightly wavy tubes rising side by side, linked by thin cross-tubules
        static void ReefSyringoporaBundle(Builder b, System.Random rng, Vector3 at, float s)
        {
            var tone = ReefSyringopora * Range(rng, 0.9f, 1.1f);
            var tops = new List<(Vector3 foot, float h)>();
            float h0 = Range(rng, 0.06f, 0.1f) * s, r = 0.0045f * s;
            for (int k = rng.Next(14, 22); k > 0; k--)
            {
                var foot = at + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.045f * s;
                float h = h0 * Range(rng, 0.75f, 1.1f), ph = Range(rng, 0f, 6.28f);
                var pts = new List<Vector3>(); var rad = new List<float>();
                for (int i = 0; i <= 7; i++)
                {
                    float t = i / 7f;
                    pts.Add(foot + new Vector3(Mathf.Sin(t * 5f + ph), 0f, Mathf.Cos(t * 4f + ph)) * 0.003f * s + Vector3.up * (h * t - 0.005f * s) + (foot - at) * 0.4f * t);
                    rad.Add(r);
                }
                var top = pts[7];
                pts.Add(top + Vector3.up * 0.001f * s); rad.Add(r * 0.7f);
                pts.Add(top - Vector3.up * 0.002f * s); rad.Add(0f);
                ReefTube(b, pts, rad, 6, (i, j) => i >= 8 ? tone * 0.45f : ReefMottle(tone, pts[i] * 3f + Vector3.one * j, 0.06f));
                tops.Add((foot, h));
            }
            for (int k = 0; k < tops.Count - 1; k++) // the connecting tubules
            {
                float y = Range(rng, 0.3f, 0.8f) * Mathf.Min(tops[k].h, tops[k + 1].h);
                var p0 = tops[k].foot + Vector3.up * y; var p1 = tops[k + 1].foot + Vector3.up * y;
                if ((p1 - p0).magnitude > 0.03f * s) continue;
                ReefTube(b, new[] { p0, (p0 + p1) * 0.5f, p1 }, new[] { r * 0.4f, r * 0.4f, r * 0.4f }, 4, (i, j) => tone);
            }
        }

        // A phaceloid rugose colony (Lithostrotion): parallel round corallites, each with its septate cup at the top
        // (`color`, `tall`, `thin`, `spread`: another colony's colour and proportions)
        static void ReefPhaceloid(Builder b, System.Random rng, Vector3 at, float s, Color? color = null, float tall = 1f, float thin = 1f, float spread = 1f)
        {
            var tone = (color ?? ReefRugose) * Range(rng, 0.9f, 1.15f);
            float h0 = Range(rng, 0.06f, 0.09f) * s * tall;
            for (int k = rng.Next(10, 16); k > 0; k--)
            {
                var foot = at + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.035f * s * spread;
                float h = h0 * Range(rng, 0.8f, 1.15f), r = Range(rng, 0.006f, 0.009f) * s * thin;
                var axis = (Vector3.up + (foot - at) / s * 3f).normalized;
                var profile = new List<Vector2>
                {
                    new(0f, -0.005f * s), new(r, -0.005f * s), new(r * 0.95f, h * 0.3f), new(r * 1.04f, h * 0.55f), new(r * 0.97f, h * 0.8f),
                    new(r * 1.05f, h), new(r * 0.8f, h * 1.01f), new(r * 0.4f, h * 0.95f), new(0f, h * 0.9f),
                };
                ReefRevolve(b, foot, axis, profile, 10, (i, j) => i >= 6 ? (j % 2 == 0 ? tone * 0.55f : tone * 0.85f) : ReefMottle(tone, foot + Vector3.one * (i + j * 0.3f), 0.07f));
            }
        }

        // A solitary rugose horn coral: a curved, wrinkled horn, its cup lined with radiating septa
        static void ReefHornCoral(Builder b, System.Random rng, Vector3 at, float L, bool lying, Color? color = null)
        {
            var tone = (color ?? ReefRugose) * Range(rng, 0.85f, 1.15f);
            float az = Range(rng, 0f, 6.28f);
            var flat = new Vector3(Mathf.Cos(az), 0f, Mathf.Sin(az));
            var pts = new List<Vector3>(); var rad = new List<float>();
            float R = L * Range(rng, 0.22f, 0.3f);
            const int n = 12;
            for (int i = 0; i <= n; i++)
            {
                float t = i / (float)n;
                // the horn curves from its tip, lying on the bed or standing up out of it
                float ang = lying ? t * 0.5f : 0.2f + t * 1.1f;
                var dir = flat * Mathf.Cos(ang) + Vector3.up * Mathf.Sin(ang);
                pts.Add(i == 0 ? at : pts[i - 1] + dir * L / n);
                rad.Add(R * Mathf.Pow(t, 0.7f) * (1f + 0.06f * Mathf.Sin(t * 40f))); // growth wrinkles
            }
            var tipDir = (pts[n] - pts[n - 1]).normalized;
            ReefTube(b, pts, rad, 10, (i, j) => ReefMottle(tone, pts[i] * 5f + Vector3.one * j, 0.08f));
            // the calyx: down from the rim into a cup, the septa as ridges round it
            var profile = new List<Vector2> { new(R, 0f), new(R * 0.85f, -0.08f * L), new(R * 0.55f, -0.18f * L), new(R * 0.25f, -0.24f * L), new(0f, -0.26f * L) };
            ReefRevolve(b, pts[n], tipDir, profile, 20,
                        (i, j) => j % 2 == 0 ? tone * 1.05f : tone * 0.5f,
                        (i, j) => i == 0 ? 1f : (j % 2 == 0 ? 1f : 1.15f));
        }

        // Fenestella: a bryozoan's erect lacy funnel, a net of fine branches with rows of little windows,
        // open toward the current (the side it faces) and to the water above
        static void ReefFenestella(Builder b, System.Random rng, Vector3 at, float H, Vector3 current)
        {
            const int R = 12, N = 24;
            var P = new Vector3[R, N]; var C = new Color[R, N];
            float arc = Range(rng, 1.6f, 2.4f), flare = Range(rng, 0.5f, 0.75f);
            float face = Mathf.Atan2(current.z, current.x) + Mathf.PI; // the funnel's open side upstream
            var tone = ReefBryozoan * Range(rng, 0.9f, 1.1f);
            for (int i = 0; i < R; i++)
                for (int j = 0; j < N; j++)
                {
                    float u = (i + 0.5f) / R, a = face + Mathf.PI + Mathf.Lerp(-arc, arc, j / (N - 1f));
                    var radial = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    P[i, j] = at + Vector3.up * H * u + radial * H * flare * Mathf.Pow(u, 1.3f) * (1f + 0.1f * Mathf.Sin(u * 9f + j));
                    bool window = (j % 2 == 1) && (i % 2 == 1);
                    C[i, j] = window ? tone * 0.75f : ReefMottle(tone * 1.08f, P[i, j], 0.05f);
                }
            // drawn both ways: a funnel's inside and outside
            var inner = at + Vector3.up * H * 0.7f;
            var Ci = new Color[R, N];
            for (int i = 0; i < R; i++) for (int j = 0; j < N; j++) Ci[i, j] = C[i, j] * 0.9f;
            var Pin = new Vector3[R, N];
            for (int i = 0; i < R; i++) for (int j = 0; j < N; j++) Pin[i, j] = P[i, j] + (inner - P[i, j]).normalized * 0.004f * H;
            ReefGrid(b, P, C, false, inner);
            ReefGrid(b, Pin, Ci, false, at + Vector3.up * H * 0.5f + (P[R - 1, N / 2] - inner) * 3f);
            ReefTube(b, new[] { at - Vector3.up * 0.005f, at + Vector3.up * 0.12f * H }, new[] { 0.04f * H, 0.025f * H }, 6, (i, j) => tone * 0.8f);
        }

        // A spiriferid brachiopod: two ribbed valves, wide along the hinge, half sunk in the mud
        static void ReefBrachiopodShell(Builder b, System.Random rng, Vector3 at, float L)
        {
            var rot = Quaternion.Euler(Range(rng, -20f, 20f), Range(rng, 0f, 360f), Range(rng, -20f, 20f));
            var tone = ReefBrachiopod * Range(rng, 0.85f, 1.12f);
            float ribs = rng.Next(10, 16);
            ReefDome(b, at, 12, 40, Mathf.PI, dir =>
            {
                float ang = Mathf.Atan2(dir.x, dir.z + 1.1f);
                float rib = 0.06f * Mathf.Abs(Mathf.Sin(ang * ribs));
                var local = new Vector3(dir.x * L * 1.3f, dir.y * L * 0.45f, dir.z * L * 0.8f) * (1f + rib);
                return at + rot * local;
            }, (dir, pos) => ReefMottle(tone, pos * 8f, 0.06f));
        }

        // ---------- Crinoid garden ----------

        // A low bank of skeletal debris (crinoid ossicles and shells), mottled `low` to `high`, its edge
        // thinning out into the tile's seabed (H: its height)
        static System.Func<float, float, float> ReefDebrisBed(Builder b, System.Random rng, float s, Color low, Color high)
        {
            var o = ReefOffset(rng);
            float R = 0.6f * s; // a meadow in the tile, the tile's own seabed round it
            // the bank of ossicles and shells the meadow sheds, thinning out into the tile's seabed
            float Bank(float x, float z) =>
                1f - ReefStep(0.75f, 1.2f, Mathf.Sqrt(x * x + z * z) / R + 0.35f * (ReefNoise(new Vector3(x, 0f, z) * 2.8f / s - o) - 0.5f) * 2f);
            float H(float x, float z) => (0.006f * s * (ReefNoise(new Vector3(x, 0f, z) * 3f / s + o) - 0.5f) * 2f + 0.08f * s) * Bank(x, z) - 0.017f * s;
            Color BedColor(float x, float z, float y)
            {
                var p = new Vector3(x, y, z);
                var c = Color.Lerp(low, high, ReefStep(0.4f, 0.65f, ReefNoise(p * 5f / s - o)));
                return ReefMottle(c, p, 0.12f); // the debris of ossicles and shells
            }
            ReefBed(b, 1.4f * R, 60, H, BedColor);
            return H;
        }

        static void ReefCrinoids(Builder b, System.Random rng, float s)
        {
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            var current = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            var H = ReefDebrisBed(b, rng, s, ReefLimeMud, ReefSand * 0.9f);
            Vector3 On(Vector2 p, float sink = 0.003f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            var taken = new List<Vector2>();
            // thickets of sea lilies on the bank, each mostly of one kind and colour, the tallest in
            // the middle and younger ones crowding round; all leaning the same way, their crowns open
            // downstream as filtering fans
            var groves = ReefSpots(rng, 6, 0.42f * s, 0.17f * s, new List<Vector2>());
            foreach (var g in groves)
            {
                var kind = ReefCrinoidColors[rng.Next(ReefCrinoidColors.Length)];
                float tall = Range(rng, 0.28f, 0.4f) * s;
                foreach (var p in ReefSpots(rng, rng.Next(3, 5), 0.07f * s, 0.035f * s, new List<Vector2>()))
                {
                    var q = g + p; taken.Add(q);
                    float near = 1f - p.magnitude / (0.07f * s);
                    var c = rng.NextDouble() < 0.15 ? ReefCrinoidColors[rng.Next(ReefCrinoidColors.Length)] : kind;
                    ReefCrinoid(b, rng, On(q), tall * Mathf.Lerp(0.55f, 1f, near) * Range(rng, 0.9f, 1.1f), current, c);
                }
                for (int k = rng.Next(14, 19); k > 0; k--) // the young, low round the grove
                {
                    float a = Range(rng, 0f, 6.28f), d = Range(rng, 0.03f, 0.11f) * s;
                    var q = g + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * d;
                    ReefYoungCrinoid(b, rng, On(q), Range(rng, 0.07f, 0.13f) * s, current, rng.NextDouble() < 0.8 ? kind : ReefCrinoidColors[rng.Next(ReefCrinoidColors.Length)]);
                }
            }
            // between the groves: lacy bryozoan fronds facing the current, screw-shaped Archimedes,
            // brachiopods, broken stems and shell debris
            foreach (var p in ReefSpots(rng, 9, 0.52f * s, 0.06f * s, taken)) ReefFenestella(b, rng, On(p), Range(rng, 0.07f, 0.11f) * s, current);
            foreach (var p in ReefSpots(rng, 3, 0.5f * s, 0.06f * s, taken)) ReefArchimedes(b, rng, On(p), Range(rng, 0.08f, 0.12f) * s);
            foreach (var p in ReefSpots(rng, 18, 0.56f * s, 0.03f * s, taken)) ReefBrachiopodShell(b, rng, On(p, 0.004f), Range(rng, 0.016f, 0.024f) * s);
            for (int k = 0; k < 90; k++)
            {
                float a = Range(rng, 0f, 6.28f), d = Mathf.Sqrt((float)rng.NextDouble()) * 0.55f * s;
                var p = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * d;
                float cs = Range(rng, 0.008f, 0.018f) * s;
                SeaShellChip(b, rng, On(p, 0f) + Vector3.up * 0.15f * cs, cs, ReefBrachiopod * 1.1f, ReefBrachiopod * 0.75f);
            }
            ReefBrokenStems(b, rng, s, 14, p => On(p, 0.001f), null);
        }

        // Broken crinoid stems lying on the bed, in `color` (null: the crinoids' many colours)
        static void ReefBrokenStems(Builder b, System.Random rng, float s, int count, System.Func<Vector2, Vector3> on, Color? color)
        {
            for (int k = 0; k < count; k++)
            {
                float a = Range(rng, 0f, 6.28f), d = Mathf.Sqrt(Range(rng, 0.05f, 1f)) * 0.55f * s;
                var p = on(new Vector2(Mathf.Cos(a) * d, Mathf.Sin(a) * d));
                var dir = new Vector3(Mathf.Cos(a * 2.3f), 0f, Mathf.Sin(a * 2.3f));
                float len = Range(rng, 0.03f, 0.07f) * s, r = 0.004f * s;
                var pts = new List<Vector3>(); var rad = new List<float>();
                int n = Mathf.RoundToInt(len / (r * 0.9f));
                for (int i = 0; i <= n; i++) { pts.Add(p + dir * (len * i / n - len * 0.5f) + Vector3.up * r * 0.6f); rad.Add(i == 0 || i == n ? r * 0.85f : (i % 2 == 0 ? r : r * 0.85f)); }
                var c = (color ?? ReefCrinoidColors[rng.Next(ReefCrinoidColors.Length)]) * 0.9f;
                ReefTube(b, pts, rad, 6, (i, j) => i % 2 == 0 ? c : c * 0.8f);
            }
        }

        // A stalked crinoid: a jointed stem from a rooted holdfast, whorls of cirri, a small cup and ten
        // pinnulate arms spread into a bowl-shaped filtering fan facing downstream, the stem leaning with the current
        static void ReefCrinoid(Builder b, System.Random rng, Vector3 root, float height, Vector3 current, Color color)
        {
            var c = color * Range(rng, 0.92f, 1.08f);
            float r = height * Range(rng, 0.018f, 0.024f);
            var stem = new List<Vector3>(); var stemR = new List<float>();
            float lean = Range(rng, 0.12f, 0.22f);
            int n = Mathf.Clamp(Mathf.RoundToInt(height / (r * 1.6f)), 20, 36);
            for (int i = 0; i <= n; i++)
            {
                float t = i / (float)n;
                stem.Add(root + Vector3.up * height * t + current * height * lean * t * t);
                stemR.Add(r * (i % 2 == 0 ? 1f : 0.82f) * (i < 2 ? 1.3f : 1f)); // the columnals
            }
            ReefTube(b, stem, stemR, 6, (i, j) => i % 2 == 0 ? ReefMottle(c * 1.05f, stem[i] + Vector3.one * j, 0.05f) : c * 0.88f);
            for (int k = 0; k < 5; k++) // the holdfast's rootlets
            {
                float a = k * 1.2566f + Range(rng, -0.3f, 0.3f);
                var d = new Vector3(Mathf.Cos(a), -0.25f, Mathf.Sin(a));
                ReefTube(b, new[] { root + Vector3.up * r, root + d * r * 3f, root + d * r * 6f, root + d * r * 6.5f }, new[] { r * 0.7f, r * 0.5f, r * 0.35f, 0f }, 4, (i, j) => c * 0.8f);
            }
            for (int w = 3; w < n / 4; w += 4) // a few whorls of cirri low on the stem, holding it down
            {
                var at = stem[w];
                var t = (stem[w + 1] - stem[w - 1]).normalized;
                var u = Vector3.Cross(t, Vector3.right).normalized; var v = Vector3.Cross(t, u);
                for (int k = 0; k < 5; k++)
                {
                    float a = k * 1.2566f + w;
                    var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                    var p1 = at + d * r * 3.5f - t * r; var p2 = at + d * r * 5f - t * r * 3.5f;
                    ReefTube(b, new[] { at, p1, p2, p2 - t * r * 0.4f }, new[] { r * 0.35f, r * 0.3f, r * 0.2f, 0f }, 3, (i, j) => c * 0.85f);
                }
            }
            // the cup
            var top = stem[n];
            var axis = (stem[n] - stem[n - 1]).normalized;
            float cupR = r * 2.4f;
            ReefRevolve(b, top - axis * r, axis, new List<Vector2> { new(r, 0f), new(cupR * 0.8f, cupR * 0.6f), new(cupR, cupR * 1.2f), new(cupR * 0.6f, cupR * 1.45f), new(0f, cupR * 1.5f) },
                        10, (i, j) => j % 2 == 0 ? c * 1.05f : c * 0.85f); // its pentagonal plates
            var calyx = top + axis * cupR * 1.2f;
            // ten arms forking from five, round a bowl that opens downstream
            var bowl = (current + Vector3.up * 0.35f).normalized;
            var bu = Vector3.Cross(bowl, Vector3.up).normalized; var bv = Vector3.Cross(bowl, bu);
            float armL = height * Range(rng, 0.3f, 0.38f), ar = r * 0.9f;
            float spin = Range(rng, 0f, 6.28f);
            for (int k = 0; k < 10; k++)
            {
                float a = spin + (k / 2) * 1.2566f + (k % 2 == 0 ? -0.22f : 0.22f);
                var radial = bu * Mathf.Cos(a) + bv * Mathf.Sin(a);
                var pts = new List<Vector3>(); var rad = new List<float>();
                const int m = 9;
                for (int i = 0; i <= m; i++)
                {
                    float t = i / (float)m;
                    float curl = t > 0.85f ? (t - 0.85f) * 2.5f : 0f; // the tips curling in
                    pts.Add(calyx + radial * armL * (0.75f * t - curl * 0.3f) + bowl * armL * (0.55f * t * t + 0.1f * t) - radial * 0f);
                    rad.Add(ar * Mathf.Lerp(1f, 0.35f, t));
                }
                pts.Add(pts[m] + (pts[m] - pts[m - 1]).normalized * ar * 0.4f); rad.Add(0f);
                ReefTube(b, pts, rad, 4, (i, j) => ReefMottle(c, pts[i] * 9f + Vector3.one * j, 0.08f));
                // the pinnules: a fine fringe on both sides of each arm, in the fan's surface
                for (int i = 1; i < m; i++)
                {
                    var at = pts[i];
                    var along = (pts[i + 1] - pts[i - 1]).normalized;
                    var normal = Vector3.Cross(along, radial).normalized;
                    var out1 = Vector3.Cross(normal, along).normalized;
                    float len = armL * 0.2f * Mathf.Lerp(1f, 0.55f, i / (float)m);
                    for (int sgn = -1; sgn <= 1; sgn += 2)
                    {
                        var tip = at + (out1 * sgn + along * 0.6f).normalized * len;
                        var wid = along * Mathf.Max(ar * 1.1f, armL * 0.035f);
                        var pc = c * 1.08f;
                        b.AddTri(at - wid, at + wid, tip, pc, at + normal);
                        b.AddTri(at - wid, at + wid, tip, pc * 0.85f, at - normal);
                    }
                }
            }
        }

        // A young sea lily, simply drawn (to fill out a meadow cheaply): a jointed stem leaning with the
        // current and a crown of five arms opening downstream
        static void ReefYoungCrinoid(Builder b, System.Random rng, Vector3 root, float height, Vector3 current, Color color)
        {
            var c = color * Range(rng, 0.9f, 1.08f);
            float r = height * 0.022f, lean = Range(rng, 0.1f, 0.22f);
            var stem = new List<Vector3>(); var stemR = new List<float>();
            for (int i = 0; i <= 10; i++)
            {
                float t = i / 10f;
                stem.Add(root + Vector3.up * height * 0.75f * t + current * height * lean * t * t);
                stemR.Add(r * (i % 2 == 0 ? 1f : 0.8f));
            }
            ReefTube(b, stem, stemR, 5, (i, j) => i % 2 == 0 ? c : c * 0.85f);
            var top = stem[10];
            var bowl = (current + Vector3.up * 0.6f).normalized;
            var bu = Vector3.Cross(bowl, Vector3.up).normalized; var bv = Vector3.Cross(bowl, bu);
            float spin = Range(rng, 0f, 6.28f), armL = height * 0.3f;
            for (int k = 0; k < 5; k++)
            {
                float a = spin + k * 1.2566f;
                var radial = bu * Mathf.Cos(a) + bv * Mathf.Sin(a);
                var pts = new[] { top, top + radial * armL * 0.3f + bowl * armL * 0.35f, top + radial * armL * 0.55f + bowl * armL * 0.8f, top + radial * armL * 0.5f + bowl * armL * 1.05f };
                ReefTube(b, pts, new[] { r * 1.2f, r, r * 0.7f, 0f }, 4, (i, j) => c * 1.05f);
            }
        }

        // Archimedes: a screw-shaped bryozoan, a lacy flange spiralling round a stout axis
        static void ReefArchimedes(Builder b, System.Random rng, Vector3 at, float H)
        {
            var tone = ReefBryozoan * Range(rng, 0.85f, 1.05f);
            float r = 0.05f * H, wing = 0.32f * H, turns = Range(rng, 4f, 6f);
            var axisPts = new List<Vector3>(); var axisR = new List<float>();
            for (int i = 0; i <= 10; i++) { axisPts.Add(at + Vector3.up * (H * i / 10f - 0.01f * H)); axisR.Add(r * (1.1f - 0.4f * i / 10f)); }
            axisPts.Add(at + Vector3.up * (H + r * 0.5f)); axisR.Add(0f);
            ReefTube(b, axisPts, axisR, 10, (i, j) => ReefMottle(tone * 0.9f, axisPts[i] + Vector3.one * j, 0.06f));
            const int R = 80, N = 4;
            var P = new Vector3[R, N]; var C = new Color[R, N];
            for (int i = 0; i < R; i++)
            {
                float t = i / (R - 1f), a = t * turns * Mathf.PI * 2f;
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                for (int j = 0; j < N; j++)
                {
                    float w = Mathf.Lerp(r * 0.9f, wing * (1f - 0.5f * t), j / (N - 1f));
                    P[i, j] = at + Vector3.up * (H * t * 0.95f + 0.05f * H) + d * w + Vector3.down * 0.04f * H * (j / (N - 1f));
                    C[i, j] = (i + j) % 3 == 0 ? tone * 0.5f : ReefMottle(tone, P[i, j], 0.05f);
                }
            }
            // the flange's two faces, up and down
            var mean = at + Vector3.up * H * 0.5f;
            var F = new Vector3[R, N]; var K = new Vector3[R, N];
            for (int i = 0; i < R; i++) for (int j = 0; j < N; j++) { F[i, j] = P[i, j] + Vector3.up * 0.004f * H; K[i, j] = P[i, j] - Vector3.up * 0.004f * H; }
            ReefGrid(b, F, C, false, P[0, 0] - Vector3.up * 100f);
            ReefGrid(b, K, C, false, P[0, 0] + Vector3.up * 100f);
        }

        // ---------- Ediacaran tube reef ----------

        // A microbial mat round `mounds` (each moundR[m] across), coloured `mat` with patches of `mud`
        // (H: its height)
        static System.Func<float, float, float> ReefMatBed(Builder b, System.Random rng, float s, List<Vector2> mounds, List<float> moundR, Color mat, Color mud)
        {
            var o = ReefOffset(rng);
            float R = 0.6f * s, seed = Range(rng, 0f, 100f);
            // the microbial mat the reef grows on, wrinkled into a polygonal "elephant skin" texture,
            // round the mounds only, its ragged edge sinking into the tile's seabed
            float Mat(float x, float z)
            {
                float best = 9f;
                for (int m = 0; m < mounds.Count; m++) best = Mathf.Min(best, (new Vector2(x, z) - mounds[m]).magnitude / (moundR[m] * 2.2f));
                return 1f - ReefStep(0.8f, 1.3f, best + 0.4f * (ReefNoise(new Vector3(x, 0f, z) * 4f / s - o) - 0.5f) * 2f);
            }
            float H(float x, float z)
            {
                float wall = ReefCellWall(new Vector2(x, z) * 30f / s, seed);
                return (0.006f * s * (ReefNoise(new Vector3(x, 0f, z) * 3f / s + o) - 0.5f) + 0.003f * s * (1f - ReefStep(0f, 0.12f, wall)) + 0.032f * s) * Mat(x, z) - 0.016f * s;
            }
            Color BedColor(float x, float z, float y)
            {
                var p = new Vector3(x, y, z);
                var c = Color.Lerp(mat, mat * 1.25f, Mathf.InverseLerp(0.002f * s, 0.01f * s, y));
                return ReefMottle(Color.Lerp(c, mud, 0.4f * ReefStep(0.55f, 0.7f, ReefNoise(p * 6f / s - o))), p, 0.06f);
            }
            ReefBed(b, 1.4f * R, 80, H, BedColor);
            return H;
        }

        static void ReefNama(Builder b, System.Random rng, float s)
        {
            var taken = new List<Vector2>();
            // a reef core of a few big clotted mounds grown together, smaller ones round it
            var mounds = new List<Vector2> { new(Range(rng, -0.03f, 0.03f) * s, Range(rng, -0.03f, 0.03f) * s) };
            mounds.AddRange(ReefSpots(rng, 3, 0.2f * s, 0.14f * s, new List<Vector2>(mounds)));
            int core = mounds.Count;
            mounds.AddRange(ReefSpots(rng, 4, 0.44f * s, 0.16f * s, new List<Vector2>(mounds)));
            var moundR = new List<float>();
            for (int m = 0; m < mounds.Count; m++) moundR.Add((m == 0 ? Range(rng, 0.2f, 0.24f) : m < core ? Range(rng, 0.13f, 0.17f) : Range(rng, 0.07f, 0.1f)) * s);
            var H = ReefMatBed(b, rng, s, mounds, moundR, ReefPinkMat, ReefSandMat); // a pinkish-cream microbial mat over the sand
            Vector3 On(Vector2 p, float sink = 0.002f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            for (int m = 0; m < mounds.Count; m++) ReefThrombolite(b, rng, On(mounds[m], 0.01f), moundR[m]);
            Vector3 Up(int m, Vector2 p, out float over)
            {
                over = Mathf.Max(0f, 1f - (p - mounds[m]).magnitude / moundR[m]);
                return On(p) + Vector3.up * moundR[m] * 0.47f * Mathf.Sqrt(over);
            }
            // Cloudina in tight thickets crowning the mounds (the biggest at the reef's heart, tubes
            // growing up and out from where they settled, one in another), a few Namacalathus goblets
            int thickets = 0;
            for (int m = 0; m < mounds.Count; m++)
            {
                int clumps = m == 0 ? 4 : m < core ? 2 : 1;
                for (int c = 0; c < clumps; c++, thickets++)
                {
                    float a0 = Range(rng, 0f, 6.28f), d0 = moundR[m] * (c == 0 ? Range(rng, 0f, 0.25f) : Range(rng, 0.35f, 0.65f));
                    var centre = mounds[m] + new Vector2(Mathf.Cos(a0), Mathf.Sin(a0)) * d0;
                    bool hero = m < core && c == 0;
                    int tubes = hero ? rng.Next(16, 22) : rng.Next(8, 13);
                    for (int k = 0; k < tubes; k++)
                    {
                        float a = Range(rng, 0f, 6.28f), d = Mathf.Sqrt((float)rng.NextDouble()) * (hero ? 0.05f : 0.035f) * s;
                        var p = centre + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * d;
                        var foot = Up(m, p, out float over);
                        var outward = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                        var dir = (Vector3.up * Range(rng, 0.8f, 1.3f) + outward * (0.25f + 0.5f * d / (0.05f * s)) + ReefRandomDir(rng) * 0.3f).normalized;
                        float len = (hero ? Range(rng, 0.08f, 0.14f) : Range(rng, 0.05f, 0.1f)) * s * (1f - 0.4f * d / (0.05f * s));
                        if (rng.NextDouble() < 0.05) ReefNamacalathus(b, rng, foot, dir, Range(rng, 0.035f, 0.055f) * s, s);
                        else ReefCloudinaTube(b, rng, foot, dir, len, Range(rng, 0.007f, 0.0095f) * s);
                    }
                }
            }
            // stragglers on the mat between the mounds, and broken tubes lying on it
            for (int k = 0; k < 40; k++)
            {
                int m = rng.Next(mounds.Count);
                float a = Range(rng, 0f, 6.28f), d = moundR[m] * Range(rng, 1f, 1.8f);
                var p = mounds[m] + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * d;
                bool lying = k % 2 == 0;
                var dir = lying ? new Vector3(Mathf.Cos(a + 1.3f), 0.08f, Mathf.Sin(a + 1.3f)).normalized : (Vector3.up + ReefRandomDir(rng) * 0.5f).normalized;
                ReefCloudinaTube(b, rng, On(p) + (lying ? Vector3.up * 0.004f * s : Vector3.zero), dir, Range(rng, 0.03f, 0.06f) * s, Range(rng, 0.005f, 0.007f) * s);
            }
        }

        // A thrombolite: a mound of microbial clots
        static void ReefThrombolite(Builder b, System.Random rng, Vector3 at, float R)
        {
            var o = ReefOffset(rng);
            float seed = Range(rng, 0f, 100f);
            var radii = new Vector3(R, R * Range(rng, 0.45f, 0.65f), R * Range(rng, 0.8f, 1.05f));
            ReefDome(b, at, 16, 44, 1.85f, dir =>
            {
                float clot = 0.12f * ReefStep(0.0f, 0.4f, ReefCellWall(new Vector2(dir.x * 6f + dir.y * 3f, dir.z * 6f - dir.y * 2f), seed));
                return at + Vector3.Scale(dir * (1f + 0.2f * (ReefNoise(dir * 1.6f + o) - 0.5f) + clot), radii);
            }, (dir, pos) => ReefMottle(Color.Lerp(ReefClot * 1.3f, ReefMat * 1.3f, ReefStep(0.3f, 0.7f, ReefNoise(dir * 4f - o))) * (0.8f + 0.25f * Mathf.Clamp01(dir.y)), pos * 3f, 0.1f)); // the clots paler on top
        }

        // Cloudina: a slightly curved tube of funnels, each set in the flared rim of the one before
        // (`color`; `bend`: how far it curves; `ridges`: a fluted wall, as Cloudina carinata's)
        static void ReefCloudinaTube(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float length, float r,
                                     Color? color = null, float bend = 0.35f, int ridges = 0)
        {
            int funnels = Mathf.Clamp(Mathf.RoundToInt(length / (r * 2.2f)), 4, 9);
            var pts = new List<Vector3>(); var rad = new List<float>();
            var curve = ReefRandomDir(rng) * bend;
            var c0 = (color ?? ReefCloudina) * Range(rng, 0.9f, 1.05f);
            var p = foot - dir * r;
            pts.Add(p); rad.Add(r * 0.8f);
            float step = length / funnels;
            var d = dir;
            for (int f = 0; f < funnels; f++)
            {
                d = (d + curve * (1f / funnels)).normalized;
                pts.Add(p + d * step * 0.8f); rad.Add(r * 1.08f);
                pts.Add(p + d * step * 0.97f); rad.Add(r * 1.24f); // the flared rim
                pts.Add(p + d * step * 1.0f); rad.Add(r * 0.92f);
                p += d * step;
            }
            pts.Add(p - d * r * 0.8f); rad.Add(r * 0.7f); // down into the open end
            pts.Add(p - d * r * 1.6f); rad.Add(0f);
            int n = pts.Count;
            ReefTube(b, pts, rad, ridges > 0 ? 8 : 5, (i, j) => i >= n - 2 ? c0 * 0.55f : (rad[i] > r * 1.2f ? c0 * 1.06f : ReefMottle(c0, pts[i] + Vector3.one * j, 0.05f)),
                     ridges > 0 ? (i, j) => i < n - 2 && j % 2 == 0 ? 1.25f : 1f : null);
        }

        // Namacalathus: a goblet on a thin stalk, its cup pierced by a ring of side openings
        static void ReefNamacalathus(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float height, float s, Color? color = null)
        {
            var c = (color ?? ReefCloudina) * 0.95f;
            float stalkR = 0.0022f * s, R = height * 0.32f;
            var top = foot + dir * height * 0.6f;
            ReefTube(b, new[] { foot - dir * 0.003f * s, foot + dir * height * 0.3f, top }, new[] { stalkR, stalkR, stalkR * 1.3f }, 5, (i, j) => c);
            var profile = new List<Vector2>
            {
                new(stalkR, 0f), new(R * 0.6f, R * 0.25f), new(R * 0.95f, R * 0.65f), new(R, R * 1.0f), new(R * 0.85f, R * 1.35f),
                new(R * 0.55f, R * 1.5f), new(R * 0.45f, R * 1.42f), new(R * 0.5f, R * 1.1f), new(0f, R * 0.8f),
            };
            ReefRevolve(b, top, dir, profile, 21,
                        (i, j) => i is 3 or 4 && j % 3 == 0 ? c * 0.3f : (i >= 6 ? c * 0.45f : ReefMottle(c, top + Vector3.one * (i + j), 0.05f)));
        }

        // ---------- Archaeocyath–calcimicrobe reef (Cambrian) and sponge reefs ----------

        // The low mound of an archaeocyath–calcimicrobe reef, clotted on top (H: its height)
        static System.Func<float, float, float> ReefArchaeoBed(Builder b, System.Random rng, float s)
        {
            var o = ReefOffset(rng);
            float R = 0.6f * s; // a mound in the tile, the tile's own seabed round it
            float H(float x, float z)
            {
                float r = Mathf.Sqrt(x * x + z * z) / R;
                float body = 1f - ReefStep(0.3f, 0.95f, r + 0.3f * (ReefNoise(new Vector3(x, 0f, z) * 2.5f / s + o) - 0.5f) * 2f);
                float apron = 1f - ReefStep(0.8f, 1.12f, r + 0.3f * (ReefNoise(new Vector3(x, 0f, z) * 3.3f / s - o) - 0.5f) * 2f); // lime mud and debris shed round it
                return 0.1f * s * body + 0.014f * s * (ReefNoise(new Vector3(x, 0f, z) * 9f / s - o) - 0.5f) * apron + 0.018f * s * apron - 0.016f * s;
            }
            Color BedColor(float x, float z, float y)
            {
                var p = new Vector3(x, y, z);
                var c = Color.Lerp(ReefLimeMud, ReefClot, Mathf.InverseLerp(0.005f * s, 0.04f * s, y) * ReefStep(0.35f, 0.6f, ReefNoise(p * 7f / s + o)));
                return ReefMottle(c, p, 0.08f);
            }
            ReefBed(b, 1.4f * R, 64, H, BedColor);
            return H;
        }

        static void ReefArchaeocyath(Builder b, System.Random rng, float s)
        {
            var H = ReefArchaeoBed(b, rng, s);
            Vector3 On(Vector2 p, float sink = 0.003f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            var taken = new List<Vector2>();
            var mounds = ReefSpots(rng, 5, 0.34f * s, 0.18f * s, taken);
            var moundR = new List<float>();
            foreach (var p in mounds) { moundR.Add(Range(rng, 0.12f, 0.17f) * s); ReefThrombolite(b, rng, On(p, 0.01f), moundR[moundR.Count - 1]); }
            // a point on the mounds' clotted tops (or the bed between them)
            Vector3 Up(Vector2 p)
            {
                float lift = 0f;
                for (int m = 0; m < mounds.Count; m++)
                    lift = Mathf.Max(lift, moundR[m] * 0.47f * Mathf.Sqrt(Mathf.Max(0f, 1f - (p - mounds[m]).magnitude / moundR[m])));
                return On(p, 0.004f) + Vector3.up * lift;
            }
            // Epiphyton: dark, bushy calcimicrobes hanging and branching in the framework
            for (int k = 0; k < 22; k++)
            {
                float a = Range(rng, 0f, 6.28f), d = Mathf.Sqrt(Range(rng, 0f, 1f)) * 0.5f * s;
                var at = Up(new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * d);
                for (int j = rng.Next(3, 5); j > 0; j--)
                    ReefEpiphytonBranch(b, rng, at, (Vector3.up + ReefRandomDir(rng) * 0.7f).normalized, Range(rng, 0.02f, 0.035f) * s, 0.0022f * s, 0);
            }
            // archaeocyath cups crowded on the mounds, the biggest on their tops, budded in clusters;
            // fewer and smaller on the mud between
            for (int k = 0, made = 0; k < 400 && made < 58; k++)
            {
                Vector2 p; float big;
                if (rng.NextDouble() < 0.72)
                {
                    int m = rng.Next(mounds.Count);
                    float a = Range(rng, 0f, 6.28f), d = Mathf.Sqrt((float)rng.NextDouble()) * 0.85f;
                    p = mounds[m] + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * d * moundR[m];
                    big = 1.25f - 0.5f * d;
                }
                else { float a = Range(rng, 0f, 6.28f), d = Mathf.Sqrt((float)rng.NextDouble()) * 0.52f * s; p = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * d; big = 0.8f; }
                if (taken.Exists(q => (q - p).sqrMagnitude < 0.03f * 0.03f * s * s)) continue;
                taken.Add(p); made++;
                var foot = Up(p);
                int buds = rng.NextDouble() < 0.35 ? rng.Next(2, 4) : 1;
                for (int j = 0; j < buds; j++)
                {
                    var axis = (Vector3.up + ReefRandomDir(rng) * (buds > 1 ? 0.45f : 0.25f)).normalized;
                    ReefArchaeocyathCup(b, rng, foot + new Vector3(Range(rng, -0.01f, 0.01f), 0f, Range(rng, -0.01f, 0.01f)) * s, axis,
                                        Range(rng, 0.06f, 0.12f) * s * big, Range(rng, 0.016f, 0.026f) * s * big, Color.Lerp(ReefArchaeo, SpongeOchre, Range(rng, 0f, 0.55f)));
                }
            }
            foreach (var p in ReefSpots(rng, 4, 0.5f * s, 0.06f * s, taken)) ReefRadiocyath(b, rng, On(p, 0.004f), Range(rng, 0.014f, 0.02f) * s);
            // the sponges of sponge reefs: ochre vases and barrels, pale lattice-walled glass sponges, encrusting sheets
            foreach (var p in ReefSpots(rng, 3, 0.5f * s, 0.1f * s, taken))
                ReefVaseSponge(b, rng, On(p, 0.006f), Range(rng, 0.03f, 0.045f) * s, Range(rng, 0.08f, 0.13f) * s, rng.NextDouble() < 0.5 ? SpongeOchre : SpongeTan, false);
            foreach (var p in ReefSpots(rng, 2, 0.5f * s, 0.1f * s, taken))
                ReefVaseSponge(b, rng, On(p, 0.006f), Range(rng, 0.03f, 0.04f) * s, Range(rng, 0.1f, 0.15f) * s, ReefGlassSponge, true);
            foreach (var p in ReefSpots(rng, 3, 0.46f * s, 0.09f * s, taken))
                AddBlob(b, rng, On(p, 0.01f), Range(rng, 0.04f, 0.06f) * s, 0.22f, 2, ReefMottle(SpongeOchre * 0.9f, On(p), 0.1f));
        }

        static void ReefEpiphytonBranch(Builder b, System.Random rng, Vector3 at, Vector3 dir, float len, float r, int depth) =>
            ReefTwig(b, rng, at, dir, len, r, depth, ReefEpiphyton, 0.8f);

        // A forking twig, twice at its middle and its end down to depth 2 (Epiphyton, a bryozoan's
        // stony branches), each fork `splay` off its parent
        static void ReefTwig(Builder b, System.Random rng, Vector3 at, Vector3 dir, float len, float r, int depth, Color tone, float splay)
        {
            var mid = at + dir * len * 0.5f + ReefRandomDir(rng) * len * 0.1f;
            var end = at + dir * len;
            ReefTube(b, new[] { at - dir * r, mid, end, end + dir * r * 0.5f }, new[] { r, r * 0.85f, r * 0.7f, 0f }, 4, (i, j) => ReefMottle(tone, at + Vector3.one * (i + j), 0.1f));
            if (depth >= 2) return;
            for (int k = 0; k < 2; k++)
                ReefTwig(b, rng, k == 0 ? mid : end, (dir + ReefRandomDir(rng) * splay).normalized, len * 0.6f, r * 0.8f, depth + 1, tone, splay);
        }

        // An archaeocyath: a cone of two porous walls joined by radial septa, open at the top
        static void ReefArchaeocyathCup(Builder b, System.Random rng, Vector3 foot, Vector3 axis, float H, float R, Color? color = null)
        {
            var c = (color ?? ReefArchaeo) * Range(rng, 0.88f, 1.08f);
            float inner = Range(rng, 0.45f, 0.6f);
            var profile = new List<Vector2>
            {
                new(0f, -0.004f), new(R * 0.2f, -0.002f), new(R * 0.35f, H * 0.1f), new(R * 0.6f, H * 0.35f), new(R * 0.82f, H * 0.65f),
                new(R * 0.97f, H * 0.92f), new(R, H), new(R * 0.97f, H * 1.01f), new(R * (inner + 0.05f), H * 1.01f), new(R * inner, H * 0.99f),
                new(R * inner * 0.8f, H * 0.7f), new(R * inner * 0.45f, H * 0.4f), new(0f, H * 0.25f),
            };
            int segs = 16;
            ReefRevolve(b, foot, axis, profile, segs, (i, j) =>
            {
                if (i >= 7 && i <= 8) return j % 2 == 0 ? c * 0.98f : c * 0.6f; // the septa across the rim
                if (i >= 9) return c * 0.6f;                                         // inside the cup
                bool pore = i >= 2 && (i + j) % 2 == 0;
                return pore ? c * 0.72f : ReefMottle(c, foot + Vector3.one * (i * 0.5f + j * 0.21f), 0.05f);
            }, (i, j) => i is >= 2 and <= 6 ? 1f + 0.04f * Mathf.Sin(j * Mathf.PI * 2f * 11f / segs) : 1f); // the outer wall ribbed by the septa
        }

        // A radiocyath: a ball of a skeleton tiled with star-shaped rosettes
        static void ReefRadiocyath(Builder b, System.Random rng, Vector3 at, float R)
        {
            float seed = Range(rng, 0f, 100f);
            ReefDome(b, at, 14, 32, 2.2f, dir => at + Vector3.up * R * 0.7f + dir * R * (1f - 0.04f * ReefStep(0.1f, 0.3f, ReefCellWall(new Vector2(dir.x + dir.y, dir.z - dir.y) * 4f, seed))),
                     (dir, pos) => Color.Lerp(ReefArchaeo * 1.05f, ReefArchaeo * 0.6f, ReefStep(0.05f, 0.3f, ReefCellWall(new Vector2(dir.x + dir.y, dir.z - dir.y) * 4f, seed))));
        }

        // A vase sponge, thick-walled and open at the top; `lattice`: a glass sponge's chequered wall
        static void ReefVaseSponge(Builder b, System.Random rng, Vector3 foot, float R, float H, Color tone, bool lattice)
        {
            tone *= Range(rng, 0.9f, 1.08f);
            var axis = (Vector3.up + ReefRandomDir(rng) * 0.12f).normalized;
            var profile = new List<Vector2>
            {
                new(0f, -0.004f), new(R * 0.35f, -0.004f), new(R * 0.4f, H * 0.15f), new(R * 0.65f, H * 0.45f), new(R * 0.9f, H * 0.78f),
                new(R, H), new(R * 0.9f, H * 1.02f), new(R * 0.75f, H * 0.98f), new(R * 0.6f, H * 0.7f), new(R * 0.3f, H * 0.4f), new(0f, H * 0.32f),
            };
            ReefRevolve(b, foot, axis, profile, 24, (i, j) =>
            {
                if (i >= 7) return tone * 0.55f;
                if (lattice) return ((i + j / 2) % 2 == 0) ? tone : tone * 0.7f;
                return ReefMottle(tone, foot + Vector3.one * (i * 0.4f + j * 0.17f), 0.09f);
            }, (i, j) => lattice || i < 2 || i > 6 ? 1f : 1f + 0.06f * (Hash01(foot + new Vector3(i, j, 0f)) - 0.5f));
        }

        // ---------- Tube reefs, each of its builder ----------

        static readonly Color ReefSandMat  = new(0.62f, 0.56f, 0.42f); // the Ediacara Member's sandstone, under its mat
        static readonly Color ReefDarkMud  = new(0.34f, 0.33f, 0.30f); // Lagerstätte mudstone and shale
        static readonly Color ReefOliveMud = new(0.42f, 0.40f, 0.32f);

        // Cloudina: tangled thickets of cone-in-cone tubes, the builder's own, grown over and between
        // low clotted microbial mounds. C. hartmannae in a few big thickets crowning the mounds; the
        // slender C. riemkeae in a carpet of fine tubes over the whole mat; the ridged C. carinata in
        // many small, spiny patches
        static void ReefCloudinaThickets(Builder b, System.Random rng, float s, BioworkLook look)
        {
            bool slender = look.Is("cloudina_riemkeae"), ridged = look.Is("cloudina_carinata");
            var tone = ReefTone(look, ReefCloudina);
            var taken = new List<Vector2>();
            var mounds = ReefSpots(rng, slender ? 6 : ridged ? 12 : 5, 0.44f * s, (ridged ? 0.12f : 0.2f) * s, taken);
            var moundR = new List<float>();
            foreach (var p in mounds) moundR.Add(Range(rng, ridged ? 0.05f : 0.08f, ridged ? 0.07f : 0.12f) * s);
            // the mat under the thickets; riemkeae's carpet over all of it
            var matSpots = new List<Vector2>(mounds); var matR = new List<float>(moundR);
            if (slender) { matSpots.Add(Vector2.zero); matR.Add(0.25f * s); }
            var H = ReefMatBed(b, rng, s, matSpots, matR, ReefMat, ReefLimeMud);
            Vector3 On(Vector2 p, float sink = 0.002f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            for (int m = 0; m < mounds.Count; m++) ReefThrombolite(b, rng, On(mounds[m], 0.02f), moundR[m] * 0.7f);
            Vector3 Up(int m, Vector2 p, float rise = 0.33f) => ReefOnMound(p2 => On(p2), mounds[m], moundR[m] * 0.7f, p, rise);
            int copies = ReefCopies(look, TubeBudget, 16);
            var members = new List<ReefMember>();
            if (slender) ReefSpread(rng, members, Mathf.Max(copies, 8), 0.5f * s, 0.11f * s, 0.15f * s, 0.2f * s, 0.25f, p => On(p, 0.006f), new List<Vector2>());
            else
                for (int k = 0; k < Mathf.Max(copies, mounds.Count); k++)
                {
                    int m = k % mounds.Count;
                    float a = Range(rng, 0f, 6.28f), d = moundR[m] * (k < mounds.Count ? Range(rng, 0f, 0.2f) : Range(rng, 0.5f, 1.1f));
                    var out1 = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                    members.Add(new ReefMember(Up(m, mounds[m] + out1 * d) - Vector3.up * 0.01f * s, Range(rng, ridged ? 0.13f : 0.2f, ridged ? 0.18f : 0.27f) * s,
                                               Mathf.Atan2(out1.x, out1.y), 0.15f + 0.5f * d / moundR[m]));
                }
            ReefColony(b, rng, look, members, copies, m => ReefCloudinaTube(b, rng, m.Foot, Vector3.up, m.Size * 0.6f, 0.006f * s, tone, 0.35f, ridged ? 1 : 0));
            // single tubes tangled through and round the thickets
            float r0 = slender ? 0.0032f : 0.0055f, r1 = slender ? 0.0042f : 0.007f;
            for (int k = 0, n = slender ? 150 : ridged ? 80 : 120; k < n; k++)
            {
                int m = rng.Next(mounds.Count);
                float a = Range(rng, 0f, 6.28f), d = slender ? 0f : moundR[m] * Mathf.Sqrt(Range(rng, 0f, 2.4f));
                var out1 = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var p = slender ? new Vector2(out1.x, out1.z) * Mathf.Sqrt(Range(rng, 0f, 1f)) * 0.55f * s : mounds[m] + new Vector2(out1.x, out1.z) * d;
                float over = slender ? 0f : Mathf.Max(0f, 1f - d / moundR[m]);
                var dir = (Vector3.up * Range(rng, 0.6f, 1.2f) + out1 * (0.3f + over * 0.6f) + ReefRandomDir(rng) * 0.45f).normalized;
                ReefCloudinaTube(b, rng, slender ? On(p) : Up(m, p), dir, Range(rng, slender ? 0.04f : 0.05f, slender ? 0.08f : 0.1f) * s,
                                 Range(rng, r0, r1) * s, tone, slender ? 0.5f : 0.35f, ridged ? 1 : 0);
            }
        }

        // Namacalathus: a meadow of stalked goblets on the mat, a few low clotted mounds and Cloudina among them
        static void ReefGobletMeadow(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefCloudina);
            var taken = new List<Vector2>();
            var mounds = ReefSpots(rng, 4, 0.4f * s, 0.2f * s, taken);
            var moundR = new List<float>();
            foreach (var p in mounds) moundR.Add(Range(rng, 0.05f, 0.08f) * s);
            var patches = new List<Vector2>(mounds) { Vector2.zero };
            var patchR = new List<float>(moundR) { 0.26f * s };
            var H = ReefMatBed(b, rng, s, patches, patchR, ReefMat * 1.05f, ReefLimeMud);
            Vector3 On(Vector2 p, float sink = 0.002f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            for (int m = 0; m < mounds.Count; m++) ReefThrombolite(b, rng, On(mounds[m], 0.01f), moundR[m] * 0.8f);
            int copies = ReefCopies(look, TubeBudget, 14);
            var members = new List<ReefMember>();
            ReefSpread(rng, members, Mathf.Max(copies, 8), 0.5f * s, 0.15f * s, 0.18f * s, 0.25f * s, 0.2f, p => On(p, 0.008f), new List<Vector2>());
            ReefColony(b, rng, look, members, copies, m => ReefNamacalathus(b, rng, m.Foot, Vector3.up, m.Size * 0.5f, s, tone));
            // single goblets between the groups, leaning every way on their stalks
            for (int k = 0; k < 46; k++)
            {
                float a = Range(rng, 0f, 6.28f), d = Mathf.Sqrt(Range(rng, 0f, 1f)) * 0.52f * s;
                var dir = (Vector3.up + ReefRandomDir(rng) * 0.45f).normalized;
                ReefNamacalathus(b, rng, On(new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * d), dir, Range(rng, 0.05f, 0.09f) * s, s, tone);
            }
            for (int k = 0; k < 24; k++) // Cloudina on the mounds
            {
                int m = rng.Next(mounds.Count);
                float a = Range(rng, 0f, 6.28f);
                var p = mounds[m] + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * moundR[m] * Range(rng, 0f, 0.9f);
                ReefCloudinaTube(b, rng, ReefOnMound(p2 => On(p2), mounds[m], moundR[m] * 0.8f, p, 0.4f), (Vector3.up + ReefRandomDir(rng) * 0.5f).normalized,
                                 Range(rng, 0.03f, 0.06f) * s, 0.005f * s);
            }
        }

        // Funisia: dense clumps of tall, upright, segmented tubes, each clump grown at once from one
        // settling, on the sandy, mat-bound bottom of the Ediacara Member
        static void ReefFunisiaClumps(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefCloudina * 0.8f);
            var taken = new List<Vector2>();
            var clumps = ReefSpots(rng, 7, 0.42f * s, 0.15f * s, taken);
            var clumpR = new List<float>();
            foreach (var p in clumps) clumpR.Add(Range(rng, 0.07f, 0.1f) * s);
            var H = ReefMatBed(b, rng, s, clumps, clumpR, ReefSandMat * 0.8f, ReefSandMat);
            Vector3 On(Vector2 p, float sink = 0.003f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            int copies = ReefCopies(look, TubeBudget, 36);
            var members = new List<ReefMember>();
            int per = Mathf.Max(3, (copies + clumps.Count - 1) / clumps.Count);
            for (int m = 0; m < clumps.Count; m++)
                ReefClump(rng, members, per, clumps[m], clumpR[m] * 0.8f, 0.17f * s, 0.27f * s, 0.25f, p => On(p, 0.006f));
            ReefColony(b, rng, look, members, copies, m => ReefSegmentedTube(b, rng, m.Foot, Vector3.up, m.Size, 0.006f * s, tone));
            // younger tubes round the clumps' edges
            for (int k = 0; k < 56; k++)
            {
                int m = rng.Next(clumps.Count);
                float a = Range(rng, 0f, 6.28f);
                var out1 = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var p = clumps[m] + new Vector2(out1.x, out1.z) * clumpR[m] * Range(rng, 0.7f, 1.3f);
                ReefSegmentedTube(b, rng, On(p), (Vector3.up + out1 * Range(rng, 0.1f, 0.4f) + ReefRandomDir(rng) * 0.1f).normalized,
                                  Range(rng, 0.06f, 0.13f) * s, Range(rng, 0.004f, 0.0055f) * s, tone);
            }
        }

        // Sinotubulites: stubby tubes of wrinkled, nested layers, leaning and lying in heaps round
        // clotted mounds, as they grew beside Cloudina
        static void ReefSinotubulitesHeaps(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefCloudina);
            var taken = new List<Vector2>();
            var mounds = ReefSpots(rng, 6, 0.42f * s, 0.18f * s, taken);
            var moundR = new List<float>();
            foreach (var p in mounds) moundR.Add(Range(rng, 0.07f, 0.11f) * s);
            var H = ReefMatBed(b, rng, s, mounds, moundR, ReefMat * 0.95f, ReefLimeMud * 1.05f);
            Vector3 On(Vector2 p, float sink = 0.002f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            for (int m = 0; m < mounds.Count; m++) ReefThrombolite(b, rng, On(mounds[m], 0.02f), moundR[m] * 0.6f);
            int copies = ReefCopies(look, TubeBudget, 12);
            var members = new List<ReefMember>();
            for (int k = 0; k < Mathf.Max(copies, mounds.Count); k++)
            {
                int m = k % mounds.Count;
                float a = Range(rng, 0f, 6.28f), d = moundR[m] * Range(rng, 0.3f, 1.2f);
                var out1 = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                members.Add(new ReefMember(ReefOnMound(p2 => On(p2), mounds[m], moundR[m] * 0.6f, mounds[m] + out1 * d, 0.3f) - Vector3.up * 0.008f * s,
                                           Range(rng, 0.2f, 0.27f) * s, Mathf.Atan2(out1.x, out1.y), Range(rng, 0.2f, 0.6f)));
            }
            ReefColony(b, rng, look, members, copies, m => ReefWrinkledTube(b, rng, m.Foot, Vector3.up, m.Size * 0.5f, 0.008f * s, tone));
            // loose tubes heaped round the mounds, most lying low
            for (int k = 0; k < 90; k++)
            {
                int m = rng.Next(mounds.Count);
                float a = Range(rng, 0f, 6.28f);
                var out1 = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var p = mounds[m] + new Vector2(out1.x, out1.z) * moundR[m] * Mathf.Sqrt(Range(rng, 0.2f, 2.4f));
                var dir = (out1 + Vector3.up * Range(rng, 0.1f, 0.6f) + ReefRandomDir(rng) * 0.5f).normalized;
                ReefWrinkledTube(b, rng, ReefOnMound(p2 => On(p2), mounds[m], moundR[m] * 0.6f, p, 0.3f), dir, Range(rng, 0.05f, 0.09f) * s, Range(rng, 0.008f, 0.012f) * s, tone);
            }
            for (int k = 0; k < 16; k++) // Cloudina among them
            {
                int m = rng.Next(mounds.Count);
                float a = Range(rng, 0f, 6.28f);
                var p = mounds[m] + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * moundR[m] * Range(rng, 0f, 0.8f);
                ReefCloudinaTube(b, rng, ReefOnMound(p2 => On(p2), mounds[m], moundR[m] * 0.6f, p, 0.3f), (Vector3.up + ReefRandomDir(rng) * 0.5f).normalized,
                                 Range(rng, 0.03f, 0.06f) * s, 0.005f * s);
            }
        }

        // Conotubus: bouquets of small curved tubes of flared funnels on the muddy bottom, fanning out
        // from where they settled together
        static void ReefConotubusBouquets(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefRugose);
            var taken = new List<Vector2>();
            var spots = ReefSpots(rng, 10, 0.46f * s, 0.12f * s, taken);
            var spotR = new List<float>();
            foreach (var p in spots) spotR.Add(Range(rng, 0.06f, 0.09f) * s);
            var H = ReefMatBed(b, rng, s, spots, spotR, ReefOliveMud, ReefDarkMud * 1.2f);
            Vector3 On(Vector2 p, float sink = 0.003f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            int copies = ReefCopies(look, TubeBudget, 12);
            var members = new List<ReefMember>();
            for (int k = 0; k < Mathf.Max(copies, spots.Count); k++)
            {
                var p = spots[k % spots.Count] + new Vector2(Range(rng, -0.03f, 0.03f), Range(rng, -0.03f, 0.03f)) * s;
                members.Add(new ReefMember(On(p, 0.008f), Range(rng, 0.19f, 0.25f) * s, Range(rng, 0f, 6.28f), Range(rng, 0f, 0.15f)));
            }
            ReefColony(b, rng, look, members, copies, null);
            // each bouquet's tubes curving up and out from its heart
            foreach (var c in spots)
                for (int k = rng.Next(6, 10); k > 0; k--)
                {
                    float a = Range(rng, 0f, 6.28f);
                    var out1 = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    var foot = On(c + new Vector2(out1.x, out1.z) * Range(rng, 0.01f, 0.04f) * s);
                    ReefCloudinaTube(b, rng, foot, (out1 + Vector3.up * Range(rng, 0.3f, 1f)).normalized, Range(rng, 0.05f, 0.09f) * s, Range(rng, 0.006f, 0.008f) * s,
                                     tone, 1.1f);
                }
        }

        // Sabellidites: long, thin, flexible ringed tubes in loose tufts and lying in tangles across the mud
        static void ReefSabelliditesTangle(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefRugose * 0.6f);
            var taken = new List<Vector2>();
            var tufts = ReefSpots(rng, 8, 0.44f * s, 0.14f * s, taken);
            var tuftR = new List<float>();
            foreach (var p in tufts) tuftR.Add(Range(rng, 0.08f, 0.11f) * s);
            var H = ReefMatBed(b, rng, s, tufts, tuftR, ReefDarkMud * 1.15f, ReefOliveMud);
            Vector3 On(Vector2 p, float sink = 0.002f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            int copies = ReefCopies(look, TubeBudget, 18);
            var members = new List<ReefMember>();
            int per = Mathf.Max(2, (copies + tufts.Count - 1) / tufts.Count);
            for (int m = 0; m < tufts.Count; m++) ReefClump(rng, members, per, tufts[m], tuftR[m] * 0.5f, 0.2f * s, 0.28f * s, 0.3f, p => On(p, 0.006f));
            ReefColony(b, rng, look, members, copies, m => ReefLyingThread(b, rng, new Vector2(m.Foot.x, m.Foot.z), m.Size, 0.003f * s, tone, p => On(p)));
            for (int k = 0; k < 60; k++) // the tubes fallen over and lying in tangles between
            {
                float a = Range(rng, 0f, 6.28f), d = Mathf.Sqrt(Range(rng, 0f, 1f)) * 0.55f * s;
                ReefLyingThread(b, rng, new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * d, Range(rng, 0.06f, 0.12f) * s, Range(rng, 0.0025f, 0.0035f) * s, tone, p => On(p));
            }
        }

        // Funisia's tube: long and upright, divided along its length into short serial units, swaying a little
        static void ReefSegmentedTube(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float len, float r, Color tone)
        {
            int units = Mathf.Clamp(Mathf.RoundToInt(len / (r * 2.6f)), 6, 14);
            var sway = ReefRandomDir(rng) * 0.25f;
            var pts = new List<Vector3> { foot - dir * r }; var rad = new List<float> { r };
            var p = foot; var d = dir;
            for (int u = 0; u < units; u++)
            {
                d = (d + sway / units).normalized;
                pts.Add(p + d * len / units * 0.5f); rad.Add(r * 1.08f);
                p += d * len / units;
                pts.Add(p); rad.Add(r * 0.84f); // the constriction between units
            }
            pts.Add(p + d * r * 0.5f); rad.Add(r * 0.5f);
            pts.Add(p + d * r * 0.7f); rad.Add(0f);
            var c = tone * Range(rng, 0.9f, 1.08f);
            ReefTube(b, pts, rad, 5, (i, j) => i % 2 == 0 ? c * 0.82f : ReefMottle(c, pts[i] + Vector3.one * j, 0.05f));
        }

        // Sinotubulites' tube: stubby, widening, its wall of thin wrinkled layers nested one in the next
        static void ReefWrinkledTube(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float len, float r, Color tone)
        {
            const int n = 10;
            var bend = ReefRandomDir(rng) * 0.3f;
            var pts = new List<Vector3>(); var rad = new List<float>();
            var p = foot - dir * r * 0.5f; var d = dir;
            for (int i = 0; i <= n; i++)
            {
                pts.Add(p); rad.Add(r * (0.7f + 0.3f * i / n) * (i % 2 == 0 ? 1.08f : 0.93f));
                d = (d + bend / n).normalized;
                p += d * len / n;
            }
            p -= d * len / n;
            pts.Add(p - d * r * 0.6f); rad.Add(r * 0.6f); // down into its open end
            pts.Add(p - d * r * 1.2f); rad.Add(0f);
            var c = tone * Range(rng, 0.88f, 1.06f);
            int m = pts.Count;
            ReefTube(b, pts, rad, 6, (i, j) => i >= m - 2 ? c * 0.5f : (i % 2 == 0 ? c * 1.05f : c * 0.8f),
                     (i, j) => 1f + 0.1f * (Hash01(pts[i] * 31f + Vector3.one * j) - 0.5f));
        }

        // A long, thin, ringed tube lying across the bottom in loose curves, its end lifted (Sabellidites)
        static void ReefLyingThread(Builder b, System.Random rng, Vector2 at, float len, float r, Color tone, System.Func<Vector2, Vector3> on)
        {
            const int n = 14;
            float a = Range(rng, 0f, 6.28f), wave = Range(rng, 1.5f, 3.5f), amp = Range(rng, 0.3f, 0.7f), phase = Range(rng, 0f, 6.28f);
            var pts = new List<Vector3>(); var rad = new List<float>();
            var p = at;
            for (int i = 0; i <= n; i++)
            {
                float t = i / (float)n;
                pts.Add(on(p) + Vector3.up * (r * 0.8f + (t > 0.75f ? (t - 0.75f) * len * 0.6f : 0f)));
                rad.Add(r);
                float h = a + amp * Mathf.Sin(t * wave * Mathf.PI + phase);
                p += new Vector2(Mathf.Cos(h), Mathf.Sin(h)) * len / n;
            }
            pts.Add(pts[n] + (pts[n] - pts[n - 1]).normalized * r * 0.6f); rad.Add(0f);
            var c = tone * Range(rng, 0.85f, 1.1f);
            ReefTube(b, pts, rad, 4, (i, j) => i % 2 == 0 ? c : c * 0.78f);
        }

        // ---------- Sponge reefs, each of its builder ----------

        static readonly Color ReefBurgessMud = new(0.40f, 0.39f, 0.35f); // the dark mud of the Burgess Shale and its like
        static readonly Color ReefSlate      = new(0.34f, 0.36f, 0.40f); // the Hunsrück Slate
        static readonly Color ReefFireRed    = new(0.86f, 0.30f, 0.14f);
        static readonly Color ReefMangrove   = new(0.36f, 0.27f, 0.20f);

        // Archaeocyaths: a calcimicrobe mound crowded with the builder's double-walled cups, solitary
        // and budded, dark bushy Epiphyton between. Ethmophyllum tall slender horns, Coscinocyathus
        // wide cones, Metaldetes cylinders, Protopharetra crooked cups budding into clumps
        static void ReefArchaeocyathCups(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefArchaeo);
            bool tall = look.Is("ethmophyllum_whitneyi"), wide = look.Is("coscinocyathus_dianthus"), crooked = look.Is("protopharetra_polymorpha");
            var H = ReefArchaeoBed(b, rng, s);
            Vector3 On(Vector2 p, float sink = 0.003f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            var taken = new List<Vector2>();
            foreach (var p in ReefSpots(rng, 3, 0.36f * s, 0.2f * s, taken)) ReefThrombolite(b, rng, On(p, 0.015f), Range(rng, 0.06f, 0.09f) * s);
            for (int k = 0; k < 12; k++)
            {
                float a = Range(rng, 0f, 6.28f), d = Mathf.Sqrt(Range(rng, 0f, 1f)) * 0.5f * s;
                var at = On(new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * d, 0.002f);
                for (int j = rng.Next(2, 4); j > 0; j--)
                    ReefEpiphytonBranch(b, rng, at, (Vector3.up + ReefRandomDir(rng) * 0.7f).normalized, Range(rng, 0.02f, 0.035f) * s, 0.0022f * s, 0);
            }
            int copies = ReefCopies(look, SpongeBudget, 14);
            var members = new List<ReefMember>();
            ReefSpread(rng, members, copies, 0.48f * s, 0.13f * s, (tall ? 0.26f : 0.2f) * s, (tall ? 0.34f : 0.27f) * s, 0.25f, p => On(p, 0.01f), new List<Vector2>());
            ReefColony(b, rng, look, members, copies, null);
            // younger cups between: the builder's proportions, in its colour
            float h0 = tall ? 0.1f : wide ? 0.055f : 0.075f, h1 = tall ? 0.17f : wide ? 0.09f : 0.13f;
            float r0 = tall ? 0.011f : wide ? 0.022f : 0.015f, r1 = tall ? 0.016f : wide ? 0.032f : 0.022f;
            foreach (var p in ReefSpots(rng, crooked ? 14 : 34, 0.54f * s, 0.05f * s, new List<Vector2>()))
            {
                var foot = On(p, 0.004f);
                int buds = crooked ? rng.Next(3, 5) : rng.NextDouble() < 0.25 ? 2 : 1;
                for (int k = 0; k < buds; k++)
                {
                    var axis = (Vector3.up + ReefRandomDir(rng) * (crooked ? 0.7f : buds > 1 ? 0.4f : 0.2f)).normalized;
                    ReefArchaeocyathCup(b, rng, foot + new Vector3(Range(rng, -0.01f, 0.01f), 0f, Range(rng, -0.01f, 0.01f)) * s, axis,
                                        Range(rng, h0, h1) * s * (crooked ? 0.7f : 1f), Range(rng, r0, r1) * s, tone);
                }
            }
        }

        // Namapoikia: lumpy crusts of its maze-walled skeleton filling the cracks and hollows of a
        // microbial reef, Cloudina in the gaps (the Nama reefs of Namibia)
        static void ReefNamapoikiaCrusts(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefArchaeo);
            var taken = new List<Vector2>();
            var mounds = ReefSpots(rng, 7, 0.4f * s, 0.17f * s, taken);
            var moundR = new List<float>();
            foreach (var p in mounds) moundR.Add(Range(rng, 0.09f, 0.14f) * s);
            var H = ReefMatBed(b, rng, s, mounds, moundR, ReefMat, ReefLimeMud);
            Vector3 On(Vector2 p, float sink = 0.002f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            for (int m = 0; m < mounds.Count; m++) ReefThrombolite(b, rng, On(mounds[m], 0.012f), moundR[m]);
            // the crusts: between neighbouring mounds, plastered up their flanks
            int copies = ReefCopies(look, SpongeBudget, 14);
            var members = new List<ReefMember>();
            for (int k = 0; k < Mathf.Max(copies, 8); k++)
            {
                int m = k % mounds.Count;
                float a = Range(rng, 0f, 6.28f), d = moundR[m] * Range(rng, 0.6f, 1.05f);
                var out1 = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                members.Add(new ReefMember(ReefOnMound(p2 => On(p2), mounds[m], moundR[m], mounds[m] + out1 * d, 0.5f) - Vector3.up * 0.012f * s,
                                           Range(rng, 0.2f, 0.3f) * s, Mathf.Atan2(out1.x, out1.y), Range(rng, 0.35f, 0.75f)));
            }
            ReefColony(b, rng, look, members, copies, m => AddBlob(b, rng, m.Foot, m.Size * 0.45f, 0.3f, 1, ReefMottle(tone, m.Foot, 0.1f)));
            for (int k = 0; k < 40; k++) // Cloudina in the gaps
            {
                int m = rng.Next(mounds.Count);
                float a = Range(rng, 0f, 6.28f);
                var p = mounds[m] + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * moundR[m] * Range(rng, 0.2f, 1.3f);
                ReefCloudinaTube(b, rng, ReefOnMound(p2 => On(p2), mounds[m], moundR[m], p, 0.4f), (Vector3.up + ReefRandomDir(rng) * 0.5f).normalized,
                                 Range(rng, 0.03f, 0.06f) * s, 0.005f * s);
            }
        }

        // Actinostroma: a reef of the stromatoporoid's own layered domes, big and small, crowding the mound
        static void ReefStromatoporoidDomes(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var H = ReefPaleozoicBed(b, rng, s);
            Vector3 On(Vector2 p, float sink = 0.004f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            int copies = ReefCopies(look, SpongeBudget, 24);
            var members = new List<ReefMember>();
            var taken = new List<Vector2>();
            foreach (var p in ReefSpots(rng, 5, 0.3f * s, 0.2f * s, taken)) members.Add(new ReefMember(On(p, 0.02f), Range(rng, 0.24f, 0.32f) * s, Range(rng, 0f, 6.28f), Range(rng, 0f, 0.1f)));
            ReefSpread(rng, members, Mathf.Max(0, copies - 5), 0.54f * s, 0.09f * s, 0.09f * s, 0.17f * s, 0.25f, p => On(p, 0.01f), taken);
            ReefColony(b, rng, look, members, copies, m => ReefStromatoporoid(b, rng, m.Foot, m.Size * 0.5f));
            foreach (var p in ReefSpots(rng, 4, 0.55f * s, 0.06f * s, taken)) // a few horn corals and lamp shells between
                ReefHornCoral(b, rng, On(p, 0.003f), Range(rng, 0.04f, 0.06f) * s, rng.NextDouble() < 0.5);
            foreach (var p in ReefSpots(rng, 8, 0.58f * s, 0.03f * s, taken)) ReefBrachiopodShell(b, rng, On(p, 0.004f), Range(rng, 0.014f, 0.02f) * s);
        }

        // Gigantospongia: a few huge thin plates on short stalks, overlapping in tiers on the reef
        static void ReefPlateSponges(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, SpongeTan);
            var H = ReefPaleozoicBed(b, rng, s);
            Vector3 On(Vector2 p, float sink = 0.004f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            int copies = ReefCopies(look, SpongeBudget, 16);
            var members = new List<ReefMember>();
            var taken = new List<Vector2>();
            ReefSpread(rng, members, Mathf.Max(copies, 8), 0.46f * s, 0.15f * s, 0.24f * s, 0.36f * s, 0.25f, p => On(p, 0.01f), taken);
            ReefColony(b, rng, look, members, copies, m =>
            {
                ReefTube(b, new[] { m.Foot, m.Foot + Vector3.up * m.Size * 0.12f }, new[] { m.Size * 0.06f, m.Size * 0.05f }, 6, (i, j) => tone * 0.8f);
                AddBlob(b, rng, m.Foot + Vector3.up * m.Size * 0.14f, m.Size * 0.5f, 0.12f, 1, tone);
            });
            foreach (var p in ReefSpots(rng, 10, 0.58f * s, 0.03f * s, taken)) ReefBrachiopodShell(b, rng, On(p, 0.004f), Range(rng, 0.014f, 0.02f) * s);
        }

        // Tedania, the fire sponge: bright red-orange crusts over reef rocks and the arching prop roots of mangroves
        static void ReefFireSponge(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefFireRed);
            var (H, Body, Halo) = ReefKnollBed(b, rng, s);
            Vector3 On(Vector2 p, float sink = 0.004f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            var members = new List<ReefMember>();
            var taken = new List<Vector2>();
            // the rocks it crusts
            foreach (var p in ReefSpots(rng, 7, 0.42f * s, 0.14f * s, taken))
            {
                float r = Range(rng, 0.05f, 0.08f) * s;
                var at = On(p, 0.01f);
                AddBlob(b, rng, at, r, 0.6f, 1, ReefMottle(ReefRock, at, 0.1f), true);
                for (int k = rng.Next(2, 4); k > 0; k--)
                {
                    float a = Range(rng, 0f, 6.28f);
                    var out1 = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                    members.Add(new ReefMember(at + new Vector3(out1.x, 0f, out1.y) * r * Range(rng, 0f, 0.6f) + Vector3.up * r * 0.2f, Range(rng, 0.13f, 0.2f) * s,
                                               Mathf.Atan2(out1.x, out1.y), Range(rng, 0f, 0.5f)));
                }
            }
            // mangrove prop roots arching down into the water on one side, sponges on them
            float side = Range(rng, 0f, 6.28f);
            for (int k = 0; k < 5; k++)
            {
                float a = side + Range(rng, -0.6f, 0.6f);
                var foot = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * Range(rng, 0.36f, 0.5f) * s;
                var top = new Vector3(Mathf.Cos(side), 0f, Mathf.Sin(side)) * 0.62f * s + Vector3.up * Range(rng, 0.2f, 0.26f) * s;
                var root = On(foot, 0.01f);
                var mid = Vector3.Lerp(root, top, 0.5f) + Vector3.up * 0.05f * s;
                var pts = new[] { root - Vector3.up * 0.01f * s, Vector3.Lerp(root, mid, 0.5f) + Vector3.up * 0.01f * s, mid, Vector3.Lerp(mid, top, 0.6f), top };
                ReefTube(b, pts, new[] { 0.011f * s, 0.01f * s, 0.009f * s, 0.008f * s, 0.008f * s }, 6, (i, j) => ReefMottle(ReefMangrove, pts[i] + Vector3.one * j, 0.1f));
                members.Add(new ReefMember(Vector3.Lerp(root, mid, 0.3f), Range(rng, 0.08f, 0.12f) * s, Range(rng, 0f, 6.28f), Range(rng, 0.2f, 0.6f)));
            }
            ReefSpread(rng, members, 10, 0.5f * s, 0.08f * s, 0.1f * s, 0.16f * s, 0.2f, p => On(p, 0.006f), taken);
            int copies = ReefCopies(look, SpongeBudget, 34);
            ReefColony(b, rng, look, members, copies, m => AddBlob(b, rng, m.Foot, m.Size * 0.4f, 0.4f, 1, tone));
        }

        // The Ediacaran sponges on their microbial mat: Coronacollina's thimbles with long needles,
        // Thectardis' cones standing point-down, Palaeophragmodictya's latticed domes, and crowds of
        // tiny Eocyathispongia, each a few tubes on a shared base
        static void ReefEdiacaranSponges(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefGlassSponge);
            bool cones = look.Is("thectardis_avalonensis"), domes = look.Is("palaeophragmodictya_reticulata"), tiny = look.Is("eocyathispongia_qiania");
            var taken = new List<Vector2>();
            var patches = ReefSpots(rng, 5, 0.36f * s, 0.18f * s, taken);
            var patchR = new List<float>();
            foreach (var p in patches) patchR.Add(Range(rng, 0.12f, 0.16f) * s);
            // Thectardis on the deep, ash-laid mud of Mistaken Point; the others on the shallow mat
            var H = cones ? ReefMatBed(b, rng, s, patches, patchR, ReefDarkMud * 1.1f, ReefSlate) : ReefMatBed(b, rng, s, patches, patchR, ReefMat, ReefSandMat * 0.85f);
            Vector3 On(Vector2 p, float sink = 0.002f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            int copies = ReefCopies(look, SpongeBudget, cones ? 44 : 60);
            var members = new List<ReefMember>();
            float min = cones ? 0.17f : domes ? 0.24f : tiny ? 0.13f : 0.22f, max = cones ? 0.25f : domes ? 0.32f : tiny ? 0.18f : 0.32f;
            ReefSpread(rng, members, Mathf.Max(copies, 10), 0.52f * s, (domes ? 0.18f : tiny ? 0.13f : 0.08f) * s, min * s, max * s, cones ? 0.15f : 0.05f,
                       p => On(p, 0.004f), new List<Vector2>());
            ReefColony(b, rng, look, members, copies, m =>
            {
                if (cones) ReefInvertedCone(b, m.Foot, m.Size, m.Size * 0.2f, tone);
                else if (domes) ReefLowDome(b, rng, m.Foot, m.Size * 0.5f, m.Size * 0.12f, 1, tone);
                else if (tiny) ReefTubeTuft(b, rng, m.Foot, m.Size, tone);
                else ReefSpinyDisc(b, rng, m.Foot, m.Size * 0.1f, m.Size * 0.08f, 5, m.Size * 0.5f, tone);
            });
            if (tiny) // Eocyathispongia crowded in the mat: more tufts than its copies
                for (int k = 0; k < 60; k++)
                {
                    float a = Range(rng, 0f, 6.28f), d = Mathf.Sqrt(Range(rng, 0f, 1f)) * 0.54f * s;
                    ReefTubeTuft(b, rng, On(new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * d), Range(rng, 0.05f, 0.09f) * s, tone);
                }
            if (domes)
                foreach (var p in ReefSpots(rng, 14, 0.54f * s, 0.07f * s, new List<Vector2>()))
                    ReefLowDome(b, rng, On(p), Range(rng, 0.04f, 0.08f) * s, Range(rng, 0.012f, 0.022f) * s, 1, tone);
        }

        // The sponges of Cambrian to Devonian soft bottoms, standing in the mud as the builder grew:
        // Vauxia's branching tufts, Leptomitus' long thin tubes, the glass sponges' latticed vases and
        // globes, Hazelia's cupped hands, Choia's spiny discs and Astraeospongium's saucers lying flat,
        // Brachiospongia's crowns on their finger-lobes
        static void ReefSpongeMeadow(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefGlassSponge);
            bool lying = look.Is("choia_carteri", "choia_hindei", "astraeospongium_meniscum", "brachiospongia_digitata");
            bool tubes = look.Is("leptomitus_zitteli"), branching = look.Is("vauxia_gracilenta", "vauxia_pregracilenta");
            bool lattice = look.Is("protospongia_fenestrata", "protospongia_hicksi", "protospongia_novaki", "cyathophycus_rhenanus", "diagoniella_cyathiformis",
                                   "triticispongia_diagonata", "takakkawia_lineata");
            // its own bottom: the Burgess Shale's dark mud, the Hunsrück Slate, the paler lime muds of later seas
            var mud = look.Is("cyathophycus_rhenanus") ? ReefSlate : look.Builder.firstAge == "Cambrian" ? ReefBurgessMud : ReefLimeMud;
            var H = ReefDebrisBed(b, rng, s, mud * 0.9f, mud * 1.15f);
            Vector3 On(Vector2 p, float sink = 0.003f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            // sizes: small Triticispongia and P. novaki, tall Leptomitus, broad lying discs
            float min = 0.2f, max = 0.28f;
            if (look.Is("triticispongia_diagonata", "protospongia_novaki")) { min = 0.14f; max = 0.2f; }
            else if (tubes) { min = 0.28f; max = 0.4f; }
            else if (branching || look.Is("cyathophycus_rhenanus", "diagoniella_cyathiformis", "takakkawia_lineata")) { min = 0.24f; max = 0.34f; }
            else if (lying) { min = 0.18f; max = 0.28f; }
            int copies = ReefCopies(look, SpongeBudget, 26);
            var members = new List<ReefMember>();
            var taken = new List<Vector2>();
            if (tubes || branching) // in groups, as they are found
            {
                var groups = ReefSpots(rng, 6, 0.42f * s, 0.16f * s, taken);
                int per = Mathf.Max(2, (copies + groups.Count - 1) / groups.Count);
                foreach (var g in groups) ReefClump(rng, members, per, g, 0.07f * s, min * s, max * s, 0.3f, p => On(p, 0.006f));
            }
            else ReefSpread(rng, members, Mathf.Max(copies, 12), 0.52f * s, (min + max) * 0.3f * s, min * s, max * s, lying ? 0.08f : 0.18f, p => On(p, 0.006f), taken);
            ReefColony(b, rng, look, members, copies, m => ReefSpongeLike(b, rng, m, tone, lying, tubes, branching, lattice));
            // younger ones between
            var young = new List<ReefMember>();
            ReefSpread(rng, young, tubes ? 60 : branching ? 40 : min < 0.15f ? 50 : 34, 0.56f * s, 0.045f * s, min * 0.4f * s, min * 0.75f * s, 0.15f, p => On(p, 0.003f), taken);
            foreach (var m in young) ReefSpongeLike(b, rng, m, tone, lying, tubes, branching, lattice);
        }

        // A sponge drawn in the builder's likeness, `m.Size` its largest extent
        static void ReefSpongeLike(Builder b, System.Random rng, ReefMember m, Color tone, bool lying, bool tubes, bool branching, bool lattice)
        {
            float h = m.Size;
            var axis = new Vector3(Mathf.Sin(m.Yaw) * m.Tilt, 1f, Mathf.Cos(m.Yaw) * m.Tilt).normalized;
            if (lying) ReefLowDome(b, rng, m.Foot, h * 0.5f, h * 0.12f, 0, tone);
            else if (tubes) ReefSpongeTube(b, m.Foot, axis, h, h * 0.05f, tone);
            else if (branching)
                for (int k = rng.Next(2, 4); k > 0; k--)
                    ReefSpongeTube(b, m.Foot, (axis + ReefRandomDir(rng) * 0.4f).normalized, h * Range(rng, 0.6f, 1f), h * 0.05f, tone);
            else ReefVaseSponge(b, rng, m.Foot, h * (lattice ? 0.22f : 0.35f), h, tone, lattice);
        }

        // A thin-walled tube sponge open at the top (Leptomitus; Vauxia's branches; Eocyathispongia's tubes)
        static void ReefSpongeTube(Builder b, Vector3 foot, Vector3 axis, float H, float r, Color c, int segs = 8)
        {
            var profile = new List<Vector2>
            {
                new(0f, -0.004f), new(r * 0.8f, -0.004f), new(r, H * 0.3f), new(r * 1.05f, H * 0.8f), new(r * 1.1f, H),
                new(r * 0.85f, H * 1.01f), new(r * 0.7f, H * 0.9f), new(0f, H * 0.8f),
            };
            ReefRevolve(b, foot, axis, profile, segs, (i, j) => i >= 5 ? c * 0.5f : ReefMottle(c, foot + Vector3.one * (i + j * 0.3f), 0.06f));
        }

        // Eocyathispongia: three hollow tubes on a shared base, the largest opening wide
        static void ReefTubeTuft(Builder b, System.Random rng, Vector3 foot, float H, Color c)
        {
            for (int k = 0; k < 3; k++)
            {
                var axis = (Vector3.up + ReefRandomDir(rng) * 0.35f).normalized;
                ReefSpongeTube(b, foot, axis, H * (k == 0 ? 1f : Range(rng, 0.5f, 0.75f)), H * (k == 0 ? 0.16f : 0.1f), c * Range(rng, 0.9f, 1.05f), 7);
            }
        }

        // Thectardis: a slender cone standing point-down in the mud, open at its top
        static void ReefInvertedCone(Builder b, Vector3 foot, float H, float R, Color c)
        {
            var profile = new List<Vector2> { new(0f, -0.006f), new(R * 0.1f, 0f), new(R * 0.55f, H * 0.5f), new(R, H), new(R * 0.85f, H * 1.01f), new(R * 0.6f, H * 0.8f), new(0f, H * 0.6f) };
            ReefRevolve(b, foot, Vector3.up, profile, 10, (i, j) => i >= 4 ? c * 0.5f : ReefMottle(c, foot + Vector3.one * (i + j * 0.3f), 0.06f));
        }

        // A low cone of fine spicules ringed by long, stiff ones lying out over the mud (Choia;
        // Coronacollina's few long needles)
        static void ReefSpinyDisc(Builder b, System.Random rng, Vector3 at, float R, float h, int spines, float reach, Color c)
        {
            ReefRevolve(b, at, Vector3.up, new List<Vector2> { new(R, -0.003f), new(R * 0.85f, h * 0.4f), new(R * 0.4f, h * 0.9f), new(0f, h) }, 12,
                        (i, j) => ReefMottle(c, at + Vector3.one * (i + j * 0.4f), 0.08f));
            for (int k = 0; k < spines; k++)
            {
                float a = k * 6.283f / spines + Range(rng, -0.2f, 0.2f);
                var d = new Vector3(Mathf.Cos(a), Range(rng, 0.02f, 0.2f), Mathf.Sin(a)).normalized;
                var from = at + d * R * 0.6f + Vector3.up * h * 0.3f;
                ReefTube(b, new[] { from, from + d * reach * 0.5f, from + d * reach }, new[] { R * 0.06f, R * 0.04f, 0f }, 3, (i, j) => c * 1.1f);
            }
        }

        // A low dome or saucer, patterned (0: tiled with star-shaped spicules, Astraeospongium; 1: a
        // raised lattice of radiating struts crossed by rings, Palaeophragmodictya; 2: pitted with the
        // openings of its tubes, Prasopora's gumdrop)
        static void ReefLowDome(Builder b, System.Random rng, Vector3 at, float R, float h, int pattern, Color tone)
        {
            float seed = Range(rng, 0f, 100f);
            var c = tone * Range(rng, 0.9f, 1.08f);
            ReefDome(b, at, 7, 24, 1.7f, dir => at + new Vector3(dir.x * R, dir.y * h, dir.z * R), (dir, pos) =>
            {
                if (dir.y < 0.05f) return c * 0.7f;
                var flat = new Vector2(dir.x, dir.z);
                float th = Mathf.Acos(Mathf.Clamp(dir.y, -1f, 1f)), ph = Mathf.Atan2(dir.z, dir.x);
                bool mark = pattern switch
                {
                    0 => ReefCellWall(flat * 4f, seed) < 0.12f,
                    1 => Mathf.Abs(Mathf.Sin(ph * 8f)) > 0.8f || Mathf.Abs(Mathf.Sin(th * 9f)) > 0.85f,
                    _ => ReefCellWall(flat * 5f, seed) > 0.3f,
                };
                return pattern == 2 ? (mark ? c * 0.55f : c) : (mark ? c * 1.15f : c * 0.82f);
            });
        }

        // ---------- Coral reefs, each of its builder ----------

        // The coralomorphs of the Cambrian: clusters of the builder's budding cups (Cothonion's
        // lidded cups, Cambroctoconus' eight-sided cones) over a calcimicrobe mound
        static void ReefCoralomorphCups(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefRugose);
            var H = ReefArchaeoBed(b, rng, s);
            Vector3 On(Vector2 p, float sink = 0.003f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            var taken = new List<Vector2>();
            var mounds = ReefSpots(rng, 4, 0.36f * s, 0.2f * s, taken);
            var moundR = new List<float>();
            foreach (var p in mounds) { moundR.Add(Range(rng, 0.07f, 0.1f) * s); ReefThrombolite(b, rng, On(p, 0.015f), moundR[moundR.Count - 1] * 0.8f); }
            for (int k = 0; k < 8; k++)
            {
                float a = Range(rng, 0f, 6.28f), d = Mathf.Sqrt(Range(rng, 0f, 1f)) * 0.5f * s;
                ReefEpiphytonBranch(b, rng, On(new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * d, 0.002f), (Vector3.up + ReefRandomDir(rng) * 0.7f).normalized,
                                    Range(rng, 0.02f, 0.035f) * s, 0.0022f * s, 0);
            }
            int copies = ReefCopies(look, CoralBudget, 18);
            var members = new List<ReefMember>();
            for (int k = 0; k < Mathf.Max(copies, mounds.Count); k++)
            {
                int m = k % mounds.Count;
                float a = Range(rng, 0f, 6.28f), d = moundR[m] * Range(rng, 0f, 1.3f);
                var out1 = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                members.Add(new ReefMember(ReefOnMound(p2 => On(p2), mounds[m], moundR[m] * 0.8f, mounds[m] + out1 * d, 0.4f) - Vector3.up * 0.01f * s,
                                           Range(rng, 0.17f, 0.23f) * s, Mathf.Atan2(out1.x, out1.y), Range(rng, 0f, 0.35f)));
            }
            ReefColony(b, rng, look, members, copies, null);
            foreach (var p in ReefSpots(rng, 34, 0.54f * s, 0.035f * s, new List<Vector2>())) // single cups and small buds between
                for (int k = rng.Next(1, 4); k > 0; k--)
                    ReefConeCup(b, rng, On(p, 0.004f), (Vector3.up + ReefRandomDir(rng) * 0.4f).normalized, Range(rng, 0.035f, 0.06f) * s, Range(rng, 0.014f, 0.02f) * s, tone);
        }

        // Massive heads, the builder's own, crowded over the reef, the biggest at its heart: Favosites'
        // honeycomb domes and Columnaria's cushions on a Paleozoic mound, Moorowipora's on a Cambrian
        // calcimicrobe one, the brain coral's boulders on a modern knoll
        static void ReefMassiveHeads(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefFavosites);
            bool cambrian = look.Builder.firstAge == "Cambrian", modern = look.Is("Stony coral");
            System.Func<float, float, float> H;
            if (modern) H = ReefKnollBed(b, rng, s).H;
            else if (cambrian) H = ReefArchaeoBed(b, rng, s);
            else H = ReefPaleozoicBed(b, rng, s);
            Vector3 On(Vector2 p, float sink = 0.004f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            int copies = ReefCopies(look, CoralBudget, 40);
            var members = new List<ReefMember>();
            var taken = new List<Vector2>();
            foreach (var p in ReefSpots(rng, Mathf.Max(copies, 16), 0.54f * s, 0.1f * s, taken))
            {
                float heart = 1f - p.magnitude / (0.54f * s);
                members.Add(new ReefMember(On(p, 0.016f), Mathf.Lerp(0.14f, 0.32f, heart) * s * Range(rng, 0.85f, 1.15f), Range(rng, 0f, 6.28f), Range(rng, 0f, 0.15f)));
            }
            bool cushions = look.Is("columnaria_alveolata");
            ReefColony(b, rng, look, members, copies, m =>
            {
                if (modern) ReefBrain(b, rng, m.Foot, m.Size * 0.5f);
                else ReefFavositesHead(b, rng, m.Foot, m.Size * 0.5f, cushions ? tone * 0.6f : tone, cushions ? 0.45f : 1f);
            });
            if (cambrian)
                foreach (var p in ReefSpots(rng, 10, 0.56f * s, 0.05f * s, taken))
                    ReefArchaeocyathCup(b, rng, On(p, 0.004f), (Vector3.up + ReefRandomDir(rng) * 0.2f).normalized, Range(rng, 0.05f, 0.08f) * s, Range(rng, 0.012f, 0.018f) * s);
            else if (!modern)
                foreach (var p in ReefSpots(rng, 10, 0.58f * s, 0.03f * s, taken)) ReefBrachiopodShell(b, rng, On(p, 0.004f), Range(rng, 0.014f, 0.02f) * s);
        }

        // Halysites, chain coral: the builder's chains of corallites looping over the mound into a mesh
        static void ReefChainCorals(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefHalysites);
            var H = ReefPaleozoicBed(b, rng, s);
            Vector3 On(Vector2 p, float sink = 0.004f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            int copies = ReefCopies(look, CoralBudget, 30);
            var members = new List<ReefMember>();
            var taken = new List<Vector2>();
            ReefSpread(rng, members, Mathf.Max(copies, 8), 0.52f * s, 0.1f * s, 0.11f * s, 0.19f * s, 0.1f, p => On(p, 0.008f), taken);
            ReefColony(b, rng, look, members, copies, m => ReefHalysitesChain(b, rng, m.Foot, s, H, tone));
            foreach (var p in ReefSpots(rng, look.Is("halysites_priscus") ? 5 : 2, 0.5f * s, 0.1f * s, taken)) // more chains between
                ReefHalysitesChain(b, rng, On(p), s, H, tone, look.Is("halysites_priscus") ? 0.8f : 1f);
            foreach (var p in ReefSpots(rng, 8, 0.58f * s, 0.03f * s, taken)) ReefBrachiopodShell(b, rng, On(p, 0.004f), Range(rng, 0.014f, 0.02f) * s);
        }

        // Solitary horn corals, the builder's, strewn over the bottom: Streptelasma's and Grewingkia's
        // lying on soft lime mud, Goniophyllum's four-sided pyramids and Heliophyllum's ringed horns
        // standing on a reef
        static void ReefHornCorals(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefRugose);
            bool onReef = look.Is("goniophyllum_pyramidale", "heliophyllum_halli");
            var H = onReef ? ReefPaleozoicBed(b, rng, s) : ReefDebrisBed(b, rng, s, ReefLimeMud * 0.92f, ReefLimeMud * 1.12f);
            Vector3 On(Vector2 p, float sink = 0.004f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            int copies = ReefCopies(look, CoralBudget, 46);
            var members = new List<ReefMember>();
            var taken = new List<Vector2>();
            // in loose patches, as they settled
            var patches = ReefSpots(rng, 6, 0.42f * s, 0.17f * s, taken);
            int per = Mathf.Max(2, (copies + patches.Count - 1) / patches.Count);
            float big = look.Is("grewingkia_canadensis") ? 0.3f : look.Is("goniophyllum_pyramidale") ? 0.26f : 0.26f;
            foreach (var c in patches) ReefClump(rng, members, per, c, 0.17f * s, big * 0.7f * s, big * s, onReef ? 0.3f : 0.1f, p => On(p, 0.008f));
            ReefColony(b, rng, look, members, copies, m => ReefHornCoral(b, rng, m.Foot, m.Size * 0.6f, !onReef, tone));
            // younger and broken horns in and round the patches
            for (int k = 0, n = look.Is("goniophyllum_pyramidale") ? 16 : 48; k < n; k++)
            {
                float a = Range(rng, 0f, 6.28f);
                var p = patches[k % patches.Count] + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * Mathf.Sqrt(Range(rng, 0f, 1f)) * 0.22f * s;
                ReefHornCoral(b, rng, On(p, 0.003f), Range(rng, 0.06f, 0.12f) * s, !onReef || rng.NextDouble() < 0.3, tone);
            }
            foreach (var p in ReefSpots(rng, 8, 0.58f * s, 0.03f * s, taken)) ReefBrachiopodShell(b, rng, On(p, 0.004f), Range(rng, 0.014f, 0.02f) * s);
        }

        // Colonial rugose thickets: Lithostrotion's bundles of slender parallel tubes, Waagenophyllum's
        // taller, finer bushes, side by side over the mound
        static void ReefRugoseThickets(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefRugose);
            bool bushes = look.Is("waagenophyllum_indicum");
            var H = ReefPaleozoicBed(b, rng, s);
            Vector3 On(Vector2 p, float sink = 0.004f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            int copies = ReefCopies(look, CoralBudget, 10);
            var members = new List<ReefMember>();
            var taken = new List<Vector2>();
            ReefSpread(rng, members, copies, 0.42f * s, 0.16f * s, 0.2f * s, 0.27f * s, 0.1f, p => On(p, 0.01f), taken);
            ReefColony(b, rng, look, members, copies, m => ReefPhaceloid(b, rng, m.Foot, s, tone, bushes ? 1.6f : 1.2f, bushes ? 0.7f : 1f, 1.6f));
            foreach (var p in ReefSpots(rng, 9, 0.54f * s, 0.08f * s, taken))
                ReefPhaceloid(b, rng, On(p, 0.006f), s, tone, bushes ? 1.4f : 1f, bushes ? 0.7f : 1f, 1.2f);
            foreach (var p in ReefSpots(rng, 8, 0.58f * s, 0.03f * s, taken)) ReefBrachiopodShell(b, rng, On(p, 0.004f), Range(rng, 0.014f, 0.02f) * s);
        }

        // Table Acropora: broad flat tables, the builder's own, overlapping in tiers across the knoll
        static void ReefTableTiers(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var H = ReefKnollBed(b, rng, s).H;
            Vector3 On(Vector2 p, float sink = 0.004f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            int copies = ReefCopies(look, CoralBudget, 20);
            var members = new List<ReefMember>();
            var taken = new List<Vector2>();
            ReefSpread(rng, members, Mathf.Max(copies, 10), 0.5f * s, 0.12f * s, 0.18f * s, 0.3f * s, 0.12f, p => On(p, 0.006f), taken);
            ReefColony(b, rng, look, members, copies, m => ReefTableCoral(b, rng, m.Foot, m.Size * 0.5f));
            foreach (var p in ReefSpots(rng, 4, 0.56f * s, 0.06f * s, taken)) ReefTableCoral(b, rng, On(p), Range(rng, 0.04f, 0.06f) * s); // young tables
        }

        // Branching stony corals in thickets, the builder's own: staghorn's interlocking antlers, and
        // the forked bushes of Thecosmilia and Retiophyllia, side by side across the knoll
        static void ReefBranchingThicket(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefStaghorn);
            bool staghorn = look.Is("staghorn_coral");
            var H = ReefKnollBed(b, rng, s).H;
            Vector3 On(Vector2 p, float sink = 0.004f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            int copies = ReefCopies(look, CoralBudget, 18);
            var members = new List<ReefMember>();
            var taken = new List<Vector2>();
            ReefSpread(rng, members, Mathf.Max(copies, 10), 0.5f * s, (staghorn ? 0.1f : 0.12f) * s, 0.17f * s, 0.26f * s, 0.15f, p => On(p, 0.008f), taken);
            ReefColony(b, rng, look, members, copies, m =>
            {
                if (staghorn) ReefStaghornClump(b, rng, m.Foot, s);
                else ReefPhaceloid(b, rng, m.Foot, s, tone, 1.5f, 1.3f, 1.5f);
            });
            foreach (var p in ReefSpots(rng, staghorn ? 4 : 6, 0.56f * s, 0.07f * s, taken))
            {
                if (staghorn) ReefStaghornClump(b, rng, On(p, 0.006f), s * 0.6f);
                else ReefPhaceloid(b, rng, On(p, 0.006f), s, tone, 1f, 1.2f, 1f);
            }
        }

        // A coralomorph's cup: an eight-sided cone open at the top (Cambroctoconus, Cothonion)
        static void ReefConeCup(Builder b, System.Random rng, Vector3 foot, Vector3 axis, float H, float R, Color tone)
        {
            var c = tone * Range(rng, 0.88f, 1.08f);
            var profile = new List<Vector2> { new(0f, -0.004f), new(R * 0.2f, 0f), new(R * 0.6f, H * 0.45f), new(R, H), new(R * 0.82f, H * 1.0f), new(R * 0.6f, H * 0.7f), new(0f, H * 0.5f) };
            ReefRevolve(b, foot, axis, profile, 8, (i, j) => i >= 4 ? c * 0.5f : ReefMottle(c, foot + Vector3.one * (i + j * 0.3f), 0.06f));
        }

        // ---------- Crinoid gardens, each of its builder ----------

        static readonly Color ReefChalk = new(0.80f, 0.76f, 0.64f); // the Niobrara chalk

        // Stalked sea lilies, the builder's own, in a meadow leaning with the current: Iocrinus small,
        // in clusters; Platycrinites and Encrinus tall and dense, as in the meadows whose ossicles made
        // whole limestones; Glyptocrinus scattered; Eucalyptocrinites and Cupressocrinites rooted
        // round the stony knobs of a reef
        static void ReefCrinoidMeadow(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefCrinoidColors[0]);
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            var current = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            bool dense = look.Is("platycrinites_laevis", "encrinus_liliiformis"), clustered = look.Is("iocrinus_subcrassus");
            bool onReef = look.Is("eucalyptocrinites_crassus", "cupressocrinites_crassus");
            float min = 0.3f, max = 0.42f;
            if (look.Is("iocrinus_subcrassus", "cupressocrinites_crassus")) { min = 0.24f; max = 0.34f; }
            else if (look.Is("platycrinites_laevis", "encrinus_liliiformis")) { min = 0.32f; max = 0.46f; }
            // the bottom of its sea: Ordovician lime mud, Carboniferous crinoidal sand, the Muschelkalk's shelly grey
            var mud = look.Builder.firstAge switch { "Carboniferous" => ReefSand, "Triassic" => ReefLimeMud * 1.15f, _ => ReefLimeMud };
            var H = ReefDebrisBed(b, rng, s, mud * 0.92f, mud * 1.1f);
            Vector3 On(Vector2 p, float sink = 0.003f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            var taken = new List<Vector2>();
            if (onReef) foreach (var p in ReefSpots(rng, 4, 0.36f * s, 0.2f * s, taken)) ReefStromatoporoid(b, rng, On(p, 0.02f), Range(rng, 0.07f, 0.1f) * s);
            int copies = ReefCopies(look, CrinoidBudget, 48);
            var members = new List<ReefMember>();
            float yaw = Mathf.Atan2(current.x, current.z);
            if (clustered)
            {
                var groups = ReefSpots(rng, 6, 0.42f * s, 0.16f * s, taken);
                int per = Mathf.Max(2, (copies + groups.Count - 1) / groups.Count);
                foreach (var g in groups) ReefClump(rng, members, per, g, 0.07f * s, min * s, max * s, 0.15f, p => On(p, 0.004f));
            }
            else ReefSpread(rng, members, Mathf.Max(copies, 16), 0.54f * s, (dense ? 0.05f : 0.075f) * s, min * s, max * s, 0f, p => On(p, 0.004f), taken);
            for (int k = 0; k < members.Count; k++) // all leaning downstream
                members[k] = new ReefMember(members[k].Foot, members[k].Size, yaw + Range(rng, -0.4f, 0.4f), Range(rng, 0.04f, 0.16f));
            ReefColony(b, rng, look, members, copies, m => ReefCrinoid(b, rng, m.Foot, m.Size, current, tone));
            foreach (var p in ReefSpots(rng, dense ? 40 : 26, 0.56f * s, 0.04f * s, taken)) // younger ones between
                ReefYoungCrinoid(b, rng, On(p), Range(rng, 0.45f, 0.75f) * min * s, current, tone);
            foreach (var p in ReefSpots(rng, 12, 0.56f * s, 0.03f * s, taken)) ReefBrachiopodShell(b, rng, On(p, 0.004f), Range(rng, 0.014f, 0.022f) * s);
            ReefBrokenStems(b, rng, s, 8, p => On(p, 0.001f), tone);
        }

        // Scyphocrinites: giant sea lilies on very long stems, and the bed strewn with the chambered
        // bulbs (loboliths) their stems ended in
        static void ReefScyphocrinitesFloats(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefCrinoidColors[3]);
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            var current = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            var H = ReefDebrisBed(b, rng, s, ReefLimeMud * 0.85f, ReefLimeMud);
            Vector3 On(Vector2 p, float sink = 0.003f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            int copies = ReefCopies(look, CrinoidBudget, 12);
            var members = new List<ReefMember>();
            var taken = new List<Vector2>();
            ReefSpread(rng, members, Mathf.Max(copies, 6), 0.46f * s, 0.12f * s, 0.42f * s, 0.56f * s, 0f, p => On(p, 0.004f), taken);
            float yaw = Mathf.Atan2(current.x, current.z);
            for (int k = 0; k < members.Count; k++) members[k] = new ReefMember(members[k].Foot, members[k].Size, yaw + Range(rng, -0.3f, 0.3f), Range(rng, 0.05f, 0.2f));
            ReefColony(b, rng, look, members, copies, m => ReefCrinoid(b, rng, m.Foot, m.Size, current, tone));
            foreach (var p in ReefSpots(rng, 26, 0.58f * s, 0.04f * s, taken)) // the loboliths, chambered and ribbed
            {
                var at = On(p, 0.004f);
                float r = Range(rng, 0.012f, 0.022f) * s;
                AddBlob(b, rng, at + Vector3.up * r * 0.4f, r, 0.6f, 1, ReefMottle(tone * 0.9f, at, 0.1f));
            }
            ReefBrokenStems(b, rng, s, 12, p => On(p, 0.001f), tone);
        }

        // Uintacrinus: stalkless sea lilies, the builder's own, lying together in a great raft on the
        // chalky bottom of the Western Interior Sea, their long arms tangled
        static void ReefUintacrinusRaft(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefCrinoidColors[0]);
            var H = ReefDebrisBed(b, rng, s, ReefChalk * 0.92f, ReefChalk * 1.05f);
            Vector3 On(Vector2 p, float sink = 0.003f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            int copies = ReefCopies(look, CrinoidBudget, 16);
            var members = new List<ReefMember>();
            ReefSpread(rng, members, Mathf.Max(copies, 10), 0.42f * s, 0.12f * s, 0.28f * s, 0.38f * s, 0.12f, p => On(p, 0.004f), new List<Vector2>());
            ReefColony(b, rng, look, members, copies, m => ReefStalklessCrinoid(b, rng, new Vector2(m.Foot.x, m.Foot.z), m.Size * 0.5f, tone, p => On(p)));
            for (int k = 0; k < 22; k++) // more, smaller, lying over and round them
            {
                float a = Range(rng, 0f, 6.28f), d = Mathf.Sqrt(Range(rng, 0f, 1f)) * 0.52f * s;
                ReefStalklessCrinoid(b, rng, new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * d, Range(rng, 0.05f, 0.08f) * s, tone, p => On(p));
            }
        }

        // The bryozoans' colonies, the builder's own: Prasopora's gumdrop mounds strewn over the mud,
        // Archimedes' screws standing in a grove, Constellaria's flat star-dotted fronds and
        // Hallopora's slender forking stony bushes
        static void ReefBryozoanColonies(Builder b, System.Random rng, float s, BioworkLook look)
        {
            var tone = ReefTone(look, ReefBryozoan);
            bool mounds = look.Is("prasopora_simulatrix"), screws = look.Is("archimedes_wortheni");
            var mud = look.Is("archimedes_wortheni") ? ReefSand : ReefLimeMud;
            var H = ReefDebrisBed(b, rng, s, mud * 0.92f, mud * 1.1f);
            Vector3 On(Vector2 p, float sink = 0.003f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            float min = mounds ? 0.13f : screws ? 0.2f : 0.18f, max = mounds ? 0.19f : screws ? 0.28f : 0.26f;
            int copies = ReefCopies(look, CrinoidBudget, 24);
            var members = new List<ReefMember>();
            var taken = new List<Vector2>();
            ReefSpread(rng, members, Mathf.Max(copies, 10), 0.52f * s, (min + max) * 0.33f * s, min * s, max * s, 0.05f, p => On(p, 0.01f), taken);
            ReefColony(b, rng, look, members, copies, m => ReefBryozoanLike(b, rng, m, tone, mounds, screws));
            var young = new List<ReefMember>();
            ReefSpread(rng, young, mounds ? 40 : screws ? 4 : 24, 0.56f * s, 0.04f * s, min * 0.4f * s, min * 0.75f * s, 0.15f, p => On(p, 0.003f), taken);
            foreach (var m in young) ReefBryozoanLike(b, rng, m, tone, mounds, screws);
            foreach (var p in ReefSpots(rng, 10, 0.58f * s, 0.03f * s, taken)) ReefBrachiopodShell(b, rng, On(p, 0.004f), Range(rng, 0.014f, 0.02f) * s);
        }

        // A bryozoan colony drawn in the builder's likeness, `m.Size` its largest extent
        static void ReefBryozoanLike(Builder b, System.Random rng, ReefMember m, Color tone, bool mounds, bool screws)
        {
            if (mounds) ReefLowDome(b, rng, m.Foot, m.Size * 0.5f, m.Size * 0.35f, 2, tone);
            else if (screws) ReefArchimedes(b, rng, m.Foot, m.Size);
            else
                for (int k = rng.Next(2, 4); k > 0; k--)
                    ReefTwig(b, rng, m.Foot, (Vector3.up + ReefRandomDir(rng) * 0.3f).normalized, m.Size * 0.55f, m.Size * 0.035f, 0, tone, 0.7f);
        }

        // A stalkless sea lily lying on the bottom: a round cup and ten long, slender arms spread and
        // curling over the mud
        static void ReefStalklessCrinoid(Builder b, System.Random rng, Vector2 at, float L, Color tone, System.Func<Vector2, Vector3> on)
        {
            var c = tone * Range(rng, 0.9f, 1.08f);
            var cup = on(at);
            AddBlob(b, rng, cup + Vector3.up * L * 0.08f, L * 0.13f, 0.75f, 0, c);
            float spin = Range(rng, 0f, 6.28f), curl = Range(rng, -1.2f, 1.2f);
            for (int k = 0; k < 10; k++)
            {
                float a = spin + k * 0.628f;
                var pts = new List<Vector3>(); var rad = new List<float>();
                var p = at;
                for (int i = 0; i <= 6; i++)
                {
                    float t = i / 6f;
                    pts.Add(on(p) + Vector3.up * L * (0.04f + 0.06f * (1f - t)));
                    rad.Add(L * 0.022f * (1f - 0.6f * t));
                    p += new Vector2(Mathf.Cos(a + curl * t), Mathf.Sin(a + curl * t)) * L / 6f;
                }
                pts.Add(pts[6] + (pts[6] - pts[5]).normalized * L * 0.01f); rad.Add(0f);
                ReefTube(b, pts, rad, 4, (i, j) => i % 2 == 0 ? c : c * 0.85f);
            }
        }
    }
}
