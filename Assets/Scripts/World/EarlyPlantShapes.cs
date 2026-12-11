using UnityEngine;

namespace NaturalHistory.World
{
    // Looks within the forms of the first land plants (plants.json "shape"), so an Ordovician
    // shore or a Devonian Rhynie marsh isn't one moss cushion and one forked stem repeated:
    //   Moss       Cushion (default), Thalloid (flat forking lobes: liverworts), Crust (patchy
    //              crusts known from spores), Leafy (a turf of tiny shoots), Capsule (stalked
    //              spore capsules over a mat)
    //   Cooksonia  Forked (default), Tall (Rhynia, Aglaophyton: taller, forking twice), Creeping
    //              (Horneophyton, Nothia: upright stems from a runner), Cup (gametophytes: stalks
    //              topped by little cups), Horn (hornworts), Kidney (Renalia: kidney-shaped
    //              sporangia on side stalks), Cluster (Yarravia, Hedeia: tips in tight clusters of sporangia)
    //   Clubmoss   Leafy (default), Spiny (Sawdonia: spiny stems with coiled tips), Lateral
    //              (Zosterophyllum: spore sacs along the stem tops), Creeping (Drepanophycus),
    //              Pole (Pleuromeia: one stout stem, a leaf tuft and a cone), Column (Duisbergia: a stout
    //              stem leafy from bottom to top), Quill (Annalepis: quillwort-like)
    //   Horsetail  Jointed (default), Branching (trimerophytes: side branches ending in sporangia
    //              clusters), Whorled (sphenophylls, Annularia: rings of leaves at the joints), Naked (Hostinella:
    //              bare forking stems, no sporangia known)
    public static partial class MapFeatureMeshes
    {
        static readonly Color CrustDark  = new(0.32f, 0.36f, 0.20f);
        static readonly Color GameteCup  = new(0.74f, 0.70f, 0.34f);
        static readonly Color HornTip    = new(0.46f, 0.40f, 0.20f);

        // `r` is the cushion's radius
        static void AddShapedMoss(Builder b, System.Random rng, Vector3 root, float r, string shape)
        {
            var green = Color.Lerp(L(Moss), L(MossLight), Range(rng, 0f, 1f));
            switch (shape)
            {
                case "Thalloid":
                    Thallus(b, rng, root, r * 1.3f, rng.Next(4, 7), green);
                    break;
                case "Crust":
                    for (int i = 0, n = rng.Next(3, 6); i < n; i++)
                    {
                        var c = root + new Vector3(Range(rng, -1.2f, 1.2f), 0.004f, Range(rng, -1.2f, 1.2f)) * r;
                        var rim = Ring(rng, c, r * Range(rng, 0.4f, 0.75f), 7, 0.35f);
                        var col = Color.Lerp(L(CrustDark), green, Range(rng, 0f, 0.6f));
                        for (int k = 0; k < rim.Length; k++) b.AddTri(c + Vector3.up * 0.01f * r, rim[k], rim[(k + 1) % rim.Length], col, c - Vector3.up);
                    }
                    break;
                case "Leafy":
                    for (int i = 0, n = rng.Next(9, 14); i < n; i++)
                    {
                        var at = root + new Vector3(Range(rng, -0.8f, 0.8f), 0f, Range(rng, -0.8f, 0.8f)) * r;
                        AddBlob(b, rng, at + Vector3.up * 0.25f * r, Range(rng, 0.14f, 0.22f) * r, 1.8f, 0, green * Range(rng, 0.88f, 1.12f));
                    }
                    break;
                case "Capsule":
                    AddBlob(b, rng, root + Vector3.up * r * 0.1f, r, 0.3f, 0, green);
                    for (int i = 0, n = rng.Next(4, 8); i < n; i++)
                    {
                        var foot = root + new Vector3(Range(rng, -0.6f, 0.6f), 0.2f, Range(rng, -0.6f, 0.6f)) * r;
                        var tip  = foot + new Vector3(Range(rng, -0.15f, 0.15f), Range(rng, 0.9f, 1.4f), Range(rng, -0.15f, 0.15f)) * r;
                        AddLimb(b, foot, tip, 0.025f * r, 0.02f * r, Shade(rng, HornTip));
                        SporeBall(b, rng, tip, 0.1f * r, 1.6f);
                    }
                    break;
                default: // "Cushion"
                    AddMossCushion(b, rng, root, r);
                    break;
            }
        }

        // `h` is the plant's height
        static void AddShapedCooksonia(Builder b, System.Random rng, Vector3 root, float h, string shape)
        {
            var green = Shade(rng, L(Rhynia));
            var up = Vector3.up;
            switch (shape)
            {
                case "Tall": // forking twice, each tip a long spore sac
                    for (int i = rng.Next(4, 7); i > 0; i--)
                    {
                        var foot = root + new Vector3(Range(rng, -0.35f, 0.35f), 0f, Range(rng, -0.35f, 0.35f)) * h;
                        Fork(b, rng, foot, up * Range(rng, 0.5f, 0.65f) * h, 2, 0.06f * h, green, 1.9f, 0.08f * h);
                    }
                    break;
                case "Creeping": // a runner along the ground sending up short stems
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f);
                    var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    var p0 = root - dir * 0.5f * h + up * 0.02f * h;
                    var p1 = root + dir * 0.5f * h + up * 0.02f * h;
                    AddLimb(b, p0, p1, 0.07f * h, 0.06f * h, green * 0.9f);
                    for (int i = 0, n = rng.Next(4, 7); i < n; i++)
                    {
                        var at = Vector3.Lerp(p0, p1, (i + 0.5f) / n);
                        AddBlob(b, rng, at, 0.09f * h, 0.8f, 0, green * 0.85f); // lumpy base
                        var tip = at + new Vector3(Range(rng, -0.1f, 0.1f) * h, Range(rng, 0.45f, 0.7f) * h, Range(rng, -0.1f, 0.1f) * h);
                        AddLimb(b, at, tip, 0.05f * h, 0.04f * h, green);
                        SporeBall(b, rng, tip, 0.08f * h, 1.4f);
                    }
                    break;
                }
                case "Cup": // gametophytes: stalks ending in shallow, pale cups
                    for (int i = rng.Next(3, 6); i > 0; i--)
                    {
                        var foot = root + new Vector3(Range(rng, -0.4f, 0.4f), 0f, Range(rng, -0.4f, 0.4f)) * h;
                        var tip  = foot + new Vector3(Range(rng, -0.08f, 0.08f) * h, Range(rng, 0.45f, 0.7f) * h, Range(rng, -0.08f, 0.08f) * h);
                        AddLimb(b, foot, tip, 0.05f * h, 0.04f * h, green);
                        var cup = Shade(rng, L(GameteCup));
                        var lip = Ring(rng, tip + up * 0.1f * h, 0.16f * h, 7, 0.1f);
                        for (int k = 0; k < lip.Length; k++) // the outside, tapering down to the stalk
                            b.AddTri(lip[k], lip[(k + 1) % lip.Length], tip, cup * 0.85f, tip + up * 0.2f * h);
                        var hollow = tip + up * 0.06f * h; // the inside, open to the sky
                        for (int k = 0; k < lip.Length; k++)
                            b.AddTri(hollow, lip[k], lip[(k + 1) % lip.Length], cup * 1.05f, hollow - up);
                    }
                    break;
                case "Horn": // hornworts: a flat thallus bristling with slender horns
                    Thallus(b, rng, root, 0.45f * h, rng.Next(4, 6), Shade(rng, L(MossLight)));
                    for (int i = rng.Next(6, 10); i > 0; i--)
                    {
                        var foot = root + new Vector3(Range(rng, -0.25f, 0.25f), 0.02f, Range(rng, -0.25f, 0.25f)) * h;
                        var tip  = foot + new Vector3(Range(rng, -0.08f, 0.08f) * h, Range(rng, 0.45f, 0.75f) * h, Range(rng, -0.08f, 0.08f) * h);
                        AddLimb(b, foot, Vector3.Lerp(foot, tip, 0.7f), 0.03f * h, 0.025f * h, green);
                        AddLimb(b, Vector3.Lerp(foot, tip, 0.7f), tip, 0.025f * h, 0.008f * h, Shade(rng, HornTip));
                    }
                    break;
                case "Kidney": // forked stems with kidney-shaped sporangia on short side stalks
                    for (int i = rng.Next(3, 6); i > 0; i--)
                    {
                        var foot = root + new Vector3(Range(rng, -0.4f, 0.4f), 0f, Range(rng, -0.4f, 0.4f)) * h;
                        var tip  = foot + new Vector3(Range(rng, -0.12f, 0.12f) * h, Range(rng, 0.7f, 0.95f) * h, Range(rng, -0.12f, 0.12f) * h);
                        AddLimb(b, foot, tip, 0.06f * h, 0.04f * h, green);
                        for (int k = 0, m = rng.Next(2, 4); k < m; k++)
                        {
                            var at  = Vector3.Lerp(foot, tip, Range(rng, 0.55f, 1f));
                            float a = Range(rng, 0f, Mathf.PI * 2f);
                            var end = at + new Vector3(Mathf.Cos(a) * 0.12f * h, 0.05f * h, Mathf.Sin(a) * 0.12f * h);
                            AddLimb(b, at, end, 0.03f * h, 0.025f * h, green);
                            SporeBall(b, rng, end, 0.1f * h, 0.55f);
                        }
                    }
                    break;
                case "Cluster": // forked stems, each tip a tight cluster of spore sacs (Yarravia, Hedeia)
                    for (int i = rng.Next(3, 6); i > 0; i--)
                    {
                        var foot = root + new Vector3(Range(rng, -0.4f, 0.4f), 0f, Range(rng, -0.4f, 0.4f)) * h;
                        var fork = foot + new Vector3(Range(rng, -0.1f, 0.1f) * h, Range(rng, 0.45f, 0.6f) * h, Range(rng, -0.1f, 0.1f) * h);
                        AddLimb(b, foot, fork, 0.07f * h, 0.055f * h, green);
                        float a = Range(rng, 0f, Mathf.PI * 2f);
                        var side = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * 0.2f * h;
                        for (int k = -1; k <= 1; k += 2)
                        {
                            var tip = fork + side * k + up * 0.35f * h;
                            AddLimb(b, fork, tip, 0.055f * h, 0.045f * h, green);
                            for (int c = 0, m = rng.Next(4, 7); c < m; c++)
                                SporeBall(b, rng, tip + new Vector3(Range(rng, -1f, 1f), Range(rng, 0f, 0.8f), Range(rng, -1f, 1f)) * 0.06f * h, 0.055f * h, 1.3f);
                        }
                    }
                    break;
                default: // "Forked"
                    AddCooksonia(b, rng, root, h);
                    break;
            }
        }

        // `h` is the plant's height
        static void AddShapedClubmoss(Builder b, System.Random rng, Vector3 root, float h, string shape)
        {
            var leafy = Shade(rng, L(LycopsidLeaf));
            var naked = Shade(rng, L(Rhynia)) * 0.9f;
            var up = Vector3.up;
            switch (shape)
            {
                case "Spiny": // forking, leafless stems prickled with spines, tips coiled like fiddleheads
                    for (int i = rng.Next(4, 7); i > 0; i--)
                    {
                        var foot = root + new Vector3(Range(rng, -0.45f, 0.45f), 0f, Range(rng, -0.45f, 0.45f)) * h;
                        var tip  = foot + new Vector3(Range(rng, -0.25f, 0.25f) * h, Range(rng, 0.6f, 0.9f) * h, Range(rng, -0.25f, 0.25f) * h);
                        AddLimb(b, foot, tip, 0.045f * h, 0.035f * h, naked);
                        for (int k = 0; k < 6; k++)
                        {
                            var at  = Vector3.Lerp(foot, tip, Range(rng, 0.1f, 0.95f));
                            float a = Range(rng, 0f, Mathf.PI * 2f);
                            AddLimb(b, at, at + new Vector3(Mathf.Cos(a), 0.4f, Mathf.Sin(a)) * 0.07f * h, 0.012f * h, 0.002f * h, naked * 0.9f);
                        }
                        Coil(b, tip, (tip - foot).normalized, 0.09f * h, 0.03f * h, naked);
                    }
                    break;
                case "Lateral": // a tuft of naked stems, spore sacs in rows along their upper part
                    for (int i = rng.Next(5, 8); i > 0; i--)
                    {
                        var foot = root + new Vector3(Range(rng, -0.4f, 0.4f), 0f, Range(rng, -0.4f, 0.4f)) * h;
                        var tip  = foot + new Vector3(Range(rng, -0.12f, 0.12f) * h, Range(rng, 0.65f, 1f) * h, Range(rng, -0.12f, 0.12f) * h);
                        AddLimb(b, foot, tip, 0.04f * h, 0.03f * h, naked);
                        float a = Range(rng, 0f, Mathf.PI * 2f);
                        var side = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * 0.05f * h;
                        for (int k = 0; k < 5; k++)
                        {
                            var at = Vector3.Lerp(foot, tip, 0.55f + k * 0.09f);
                            SporeBall(b, rng, at + (k % 2 == 0 ? side : -side), 0.055f * h, 0.8f);
                        }
                    }
                    break;
                case "Creeping": // leafy stems lying along the ground, their tips turned up
                    for (int i = rng.Next(3, 5); i > 0; i--)
                    {
                        float a = Range(rng, 0f, Mathf.PI * 2f);
                        var dir  = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                        var bend = root + dir * Range(rng, 0.35f, 0.55f) * h + up * 0.06f * h;
                        var tip  = bend + dir * 0.1f * h + up * Range(rng, 0.25f, 0.4f) * h;
                        AddBlob(b, rng, Vector3.Lerp(root, bend, 0.5f) + up * 0.04f * h, 0.1f * h, 0.45f, 0, leafy * 0.92f);
                        AddBlob(b, rng, bend, 0.09f * h, 0.6f, 0, leafy);
                        AddBlob(b, rng, Vector3.Lerp(bend, tip, 0.6f), 0.08f * h, 2.2f, 0, leafy * 1.05f);
                    }
                    break;
                case "Pole": // one stout, unbranched stem, a tuft of long leaves and a cone on top
                {
                    var tip = root + up * Range(rng, 0.85f, 1.05f) * h;
                    AddBlob(b, rng, root + up * 0.06f * h, 0.14f * h, 0.6f, 0, Shade(rng, Bark) * 1.2f); // bulb-like base
                    AddLimb(b, root, tip, 0.09f * h, 0.07f * h, Shade(rng, Bark) * 1.3f);
                    AddLeafSpray(b, rng, tip, 0.35f * h, rng.Next(10, 15), leafy);
                    Strobilus(b, rng, tip, Vector3.up, 0.22f * h, 0.06f * h, Shade(rng, Sporangium, 0.08f));
                    break;
                }
                case "Column": // Duisbergia: a stout unbranched trunk, swollen at the foot, clothed from bottom to top in long strap leaves
                {
                    var tip = root + up * Range(rng, 0.9f, 1.05f) * h + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.03f * h;
                    var trunk = Shade(rng, Bark) * 1.25f;
                    AddBlob(b, rng, root + up * 0.05f * h, 0.13f * h, 0.55f, 0, trunk); // the swollen base
                    var waist = Vector3.Lerp(root, tip, 0.5f);
                    AddLimb(b, root, waist, 0.085f * h, 0.07f * h, trunk);
                    AddLimb(b, waist, tip, 0.07f * h, 0.045f * h, trunk);
                    // leaves in a tight spiral (the golden angle apart): the lowest, oldest ones spread
                    // and droop and are going brown, those above rise ever more steeply
                    var old = Color.Lerp(leafy, Shade(rng, Bark) * 1.6f, 0.45f);
                    float a0 = Turn(rng);
                    for (int i = 0, n = rng.Next(46, 58); i < n; i++)
                    {
                        float t = 0.1f + 0.86f * i / (n - 1f);
                        var at = Vector3.Lerp(root, tip, t);
                        var outward = Around(a0 + i * 2.39996f);
                        float len = Mathf.Lerp(0.42f, 0.3f, t) * h;
                        Blade(b, at + outward * Mathf.Lerp(0.08f, 0.045f, t) * h, outward + up * Mathf.Lerp(0.15f, 1.7f, t * t), len,
                              0.03f * h, Mathf.Lerp(0.22f, 0.04f, t) * len, Vary(rng, Color.Lerp(old, leafy, Mathf.Clamp01(t * 2.2f))), LeafCut.Strap);
                    }
                    for (int i = 0, n = rng.Next(6, 9); i < n; i++) // a tight tuft of young leaves at the top
                        Blade(b, tip, Around(a0 + i * 2.39996f) + up * 3f, 0.26f * h, 0.025f * h, 0.02f * h, Vary(rng, leafy * 1.08f), LeafCut.Strap);
                    break;
                }
                case "Quill": // quillwort-like (Annalepis, Isoetes): a squat corm with a tuft of long, stiff leaves
                {
                    var corm = root + up * 0.05f * h;
                    AddBlob(b, rng, corm, 0.12f * h, 0.6f, 0, Shade(rng, Bark) * 1.25f);
                    for (int i = 0, n = rng.Next(12, 18); i < n; i++)
                    {
                        float a = Range(rng, 0f, Mathf.PI * 2f), e = Range(rng, 0.9f, 1.4f);
                        var dir = new Vector3(Mathf.Cos(a) * Mathf.Cos(e), Mathf.Sin(e), Mathf.Sin(a) * Mathf.Cos(e));
                        AddLimb(b, corm, corm + dir * Range(rng, 0.6f, 0.9f) * h, 0.03f * h, 0.008f * h, leafy * Range(rng, 0.9f, 1.1f));
                    }
                    break;
                }
                default: // "Leafy"
                    AddClubmoss(b, rng, root, h);
                    break;
            }
        }

        // `h` is the tallest stem
        static void AddShapedHorsetail(Builder b, System.Random rng, Vector3 root, float h, string shape, Color color)
        {
            var up = Vector3.up;
            switch (shape)
            {
                case "Branching": // a main stem with side branches that fork into clusters of spore sacs
                    for (int i = rng.Next(2, 4); i > 0; i--)
                    {
                        var foot = root + new Vector3(Range(rng, -0.3f, 0.3f), 0f, Range(rng, -0.3f, 0.3f)) * h;
                        var tip  = foot + new Vector3(Range(rng, -0.06f, 0.06f) * h, Range(rng, 0.8f, 1f) * h, Range(rng, -0.06f, 0.06f) * h);
                        var stem = Shade(rng, color);
                        AddLimb(b, foot - up * 0.005f, tip, 0.05f * h, 0.025f * h, stem);
                        float a0 = Range(rng, 0f, Mathf.PI * 2f);
                        for (int k = 0; k < 5; k++)
                        {
                            var at = Vector3.Lerp(foot, tip, 0.3f + k * 0.15f);
                            float a = a0 + k * 2.4f, reach = Mathf.Lerp(0.28f, 0.12f, k / 4f) * h;
                            var end = at + new Vector3(Mathf.Cos(a) * reach, 0.12f * h, Mathf.Sin(a) * reach);
                            AddLimb(b, at, end, 0.02f * h, 0.012f * h, stem);
                            for (int s = 0; s < 3; s++)
                                SporeBall(b, rng, end + new Vector3(Range(rng, -1f, 1f), Range(rng, -0.6f, 0.2f), Range(rng, -1f, 1f)) * 0.03f * h, 0.025f * h, 1.6f);
                        }
                    }
                    break;
                case "Whorled": // jointed stems with a ring of small, once-forked leaves at every joint, a slender cone on top
                    for (int i = rng.Next(3, 6); i > 0; i--)
                    {
                        var foot = root + new Vector3(Range(rng, -0.35f, 0.35f), 0f, Range(rng, -0.35f, 0.35f)) * h;
                        var tip  = foot + new Vector3(Range(rng, -0.12f, 0.12f) * h, Range(rng, 0.6f, 0.95f) * h, Range(rng, -0.12f, 0.12f) * h);
                        var stem = Shade(rng, color);
                        AddLimb(b, foot - up * 0.005f, tip, 0.035f * h, 0.02f * h, stem);
                        for (int k = 1; k <= 4; k++)
                        {
                            var at = Vector3.Lerp(foot, tip, k / 4.5f);
                            float r = Mathf.Lerp(0.16f, 0.08f, k / 4f) * h, a0 = Range(rng, 0f, Mathf.PI * 2f);
                            for (int s = 0, n = rng.Next(6, 9); s < n; s++)
                            {
                                float a = a0 + s * Mathf.PI * 2f / n;
                                var fork = at + new Vector3(Mathf.Cos(a) * r * 0.6f, 0.01f * h, Mathf.Sin(a) * r * 0.6f);
                                AddLimb(b, at, fork, 0.016f * h, 0.01f * h, stem * 1.08f);
                                for (int f = -1; f <= 1; f += 2)
                                {
                                    float af = a + f * 0.28f;
                                    AddLimb(b, fork, fork + new Vector3(Mathf.Cos(af) * r * 0.45f, -0.015f * h, Mathf.Sin(af) * r * 0.45f), 0.01f * h, 0.004f * h, stem * 1.1f);
                                }
                            }
                        }
                        if (showCones) Strobilus(b, rng, tip, (tip - foot).normalized, 0.14f * h, 0.03f * h, Shade(rng, Sporangium, 0.08f));
                    }
                    break;
                case "Naked": // bare, forking stems with no spore cones known (Hostinella, Eohostimella)
                    for (int i = rng.Next(4, 7); i > 0; i--)
                    {
                        var foot = root + new Vector3(Range(rng, -0.35f, 0.35f), 0f, Range(rng, -0.35f, 0.35f)) * h;
                        var fork = foot + new Vector3(Range(rng, -0.08f, 0.08f) * h, Range(rng, 0.45f, 0.65f) * h, Range(rng, -0.08f, 0.08f) * h);
                        var stem = Shade(rng, L(Rhynia));
                        AddLimb(b, foot - up * 0.005f, fork, 0.04f * h, 0.032f * h, stem);
                        float a = Range(rng, 0f, Mathf.PI * 2f);
                        var side = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * 0.15f * h;
                        for (int k = -1; k <= 1; k += 2)
                            AddLimb(b, fork, fork + side * k + up * Range(rng, 0.3f, 0.45f) * h, 0.032f * h, 0.012f * h, stem);
                    }
                    break;
                default: // "Jointed"
                    AddHorsetails(b, rng, root, h, color);
                    break;
            }
        }

        // Flat, forking lobes lying on the ground round `root` (liverworts, hornwort thalli): ribbons
        // with some thickness, a raised midrib and rounded edges, forking twice, overlapping a little
        static void Thallus(Builder b, System.Random rng, Vector3 root, float r, int lobes, Color color)
        {
            float a0 = Turn(rng);
            for (int i = 0; i < lobes; i++)
            {
                float a = a0 + (i + Range(rng, -0.2f, 0.2f)) * Mathf.PI * 2f / lobes;
                ThallusLobe(b, rng, root + Vector3.up * Range(rng, 0.005f, 0.03f) * r, Around(a), Range(rng, 0.28f, 0.36f) * r,
                            Range(rng, 0.16f, 0.2f) * r, 2, color * Range(rng, 0.9f, 1.1f));
            }
        }

        // One ribbon of a thallus from `foot` along `dir`, `width` across, then forking `levels` more
        // times; the last forks end in a rounded, notched tip that turns up a little
        static void ThallusLobe(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float len, float width, int levels, Color c)
        {
            var up = Vector3.up;
            var side = new Vector3(-dir.z, 0f, dir.x);
            float thick = width * 0.3f;
            var end = foot + dir * len + up * len * (levels == 0 ? 0.3f : 0.1f); // arching up off the ground, more so at the tips
            for (int s = 0; s < 2; s++)
            {
                float t0 = s * 0.5f, t1 = t0 + 0.5f;
                var c0 = Vector3.Lerp(foot, end, t0); var c1 = Vector3.Lerp(foot, end, t1);
                float w0 = width * Mathf.Lerp(0.42f, 0.5f, t0), w1 = width * Mathf.Lerp(0.42f, 0.5f, t1);
                var below = (c0 + c1) * 0.5f - up * thick;
                var top0 = c0 + up * thick; var top1 = c1 + up * thick;
                for (int k = -1; k <= 1; k += 2)
                {
                    // the margins a little raised and wavy
                    var e0 = c0 + side * w0 * k + up * thick * (0.45f + 0.25f * Mathf.Sin(t0 * 9f + k));
                    var e1 = c1 + side * w1 * k + up * thick * (0.45f + 0.25f * Mathf.Sin(t1 * 9f + k));
                    b.AddQuad(top0, e0, e1, top1, Tone(c, k < 0 ? 1.04f : 0.96f), below);              // the upper face, either side of the midrib
                    b.AddQuad(e0, c0 + side * w0 * k, c1 + side * w1 * k, e1, Tone(c, 0.78f), (c0 + c1) * 0.5f); // its edge
                }
            }
            if (levels > 0)
            {
                float spread = Range(rng, 0.35f, 0.55f);
                for (int k = -1; k <= 1; k += 2)
                    ThallusLobe(b, rng, end, Quaternion.AngleAxis(k * spread * Mathf.Rad2Deg, up) * dir, len * Range(rng, 0.75f, 0.95f),
                                width * 0.86f, levels - 1, c * Range(rng, 1f, 1.06f));
                return;
            }
            // the growing tip: rounded, with a notch in the middle
            float w = width * 0.5f;
            var topEnd = end + up * thick;
            var notch = topEnd - dir * w * 0.3f;
            for (int k = -1; k <= 1; k += 2)
            {
                var edge = end + side * w * k + up * thick * 0.45f;
                var round = end + dir * w * 0.55f + side * w * 0.6f * k + up * thick * 0.6f;
                var cc = Tone(c, k < 0 ? 1.08f : 1f);
                b.AddTri(topEnd, edge, round, cc, end - up * thick);
                b.AddTri(topEnd, round, notch, cc, end - up * thick);
                b.AddTri(edge, round, end + side * w * k, Tone(c, 0.78f), end);
                b.AddTri(round, end + dir * w * 0.55f + side * w * 0.6f * k, end + side * w * k, Tone(c, 0.78f), end);
            }
        }

        // Forking `levels` times from `foot` along `axis`; each tip a spore sac `squash` times taller than wide
        static void Fork(Builder b, System.Random rng, Vector3 foot, Vector3 axis, int levels, float radius, Color green, float squash, float sac)
        {
            var tip = foot + axis;
            AddLimb(b, foot, tip, radius, radius * 0.8f, green);
            if (levels == 0) { SporeBall(b, rng, tip + axis.normalized * sac * 0.5f, sac * 0.5f, squash); return; }
            float a = Range(rng, 0f, Mathf.PI * 2f);
            var side = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * axis.magnitude * 0.45f;
            for (int k = -1; k <= 1; k += 2)
                Fork(b, rng, tip, (axis * 0.75f + side * k), levels - 1, radius * 0.8f, green, squash, sac);
        }

        // A tip curled over like a fiddlehead: three short segments bending down
        static void Coil(Builder b, Vector3 tip, Vector3 dir, float size, float radius, Color color)
        {
            var side = Vector3.Cross(dir, Vector3.up);
            if (side.sqrMagnitude < 1e-6f) side = Vector3.right;
            side.Normalize();
            var p0 = tip;
            var p1 = p0 + (dir + side * 0.8f).normalized * size * 0.5f;
            var p2 = p1 + (side - dir * 0.6f).normalized * size * 0.4f;
            var p3 = p2 + (-dir - side * 0.5f).normalized * size * 0.3f;
            AddLimb(b, p0, p1, radius, radius * 0.9f, color);
            AddLimb(b, p1, p2, radius * 0.9f, radius * 0.75f, color);
            AddLimb(b, p2, p3, radius * 0.75f, radius * 0.6f, color);
        }
    }
}
