using System;
using System.Collections.Generic;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    // Detailed models of the seabed banks among the bioworks (BioworkMeshes.CreateBiowork), each on a
    // patch of its own sediment in the middle of the tile, tapering into the tile's own seabed
    // (a heightfield, BankGround), with its shells built from their real
    // anatomy (BankShell: two valves round a beak, ribs radiating from it, growth lines round it):
    //   ShellBank          an oyster reef: clumps of tall, frilly oysters cemented one on another,
    //                      beds of blue-black mussels tied down by byssus threads, barnacles, loose
    //                      valves and shell hash on dark mud
    //   ForamBank          a nummulite bank: hundreds of lens-shaped Nummulites tests, flat, stacked
    //                      like fallen coins (imbricated) and split open on their spiral, drifted into
    //                      a bank and its ripples on pale carbonate sand
    //   BrachiopodBank     a Palaeozoic shell bed: winged, ribbed spiriferids with fold and sulcus,
    //                      flat strophomenids, spiny productids, small ribbed rhynchonellids, loose
    //                      valves, shell hash and bryozoan fronds on grey lime mud (SeaBrachiopod)
    //   BioturbatedSeabed  mud worked by burrowers: lugworm cast coils beside their feeding funnels,
    //                      ghost-shrimp volcano mounds, burrow openings, crawling trails with levees
    //                      and ripple marks
    public static partial class MapFeatureMeshes
    {
        static readonly Color BankMud        = new(0.40f, 0.37f, 0.31f);
        static readonly Color BankMudDark    = new(0.30f, 0.28f, 0.24f);
        static readonly Color BankHash       = new(0.62f, 0.59f, 0.53f);
        static readonly Color BankOyster     = new(0.74f, 0.71f, 0.66f);
        static readonly Color BankOysterDark = new(0.55f, 0.49f, 0.50f);
        static readonly Color BankOysterIn   = new(0.88f, 0.87f, 0.84f);
        static readonly Color BankMussel     = new(0.32f, 0.34f, 0.44f); // blue-black, but light enough not to read as a hole
        static readonly Color BankMusselEdge = new(0.30f, 0.24f, 0.16f);
        static readonly Color BankByssus     = new(0.46f, 0.38f, 0.22f);
        static readonly Color BankBarnacle   = new(0.86f, 0.84f, 0.78f);
        static readonly Color BankSand       = new(0.80f, 0.78f, 0.70f);
        static readonly Color BankSandDark   = new(0.70f, 0.64f, 0.52f);
        static readonly Color BankNummulite  = new(0.95f, 0.88f, 0.74f); // warm cream-white
        static readonly Color BankNummLine   = new(0.52f, 0.44f, 0.32f);
        static readonly Color BankLimeMud    = new(0.50f, 0.49f, 0.45f);
        static readonly Color BankBrachTan   = new(0.78f, 0.68f, 0.52f);
        static readonly Color BankBrachBrown = new(0.60f, 0.47f, 0.34f);
        static readonly Color BankBrachIn    = new(0.86f, 0.82f, 0.74f);
        static readonly Color BankBryozoan   = new(0.80f, 0.70f, 0.54f);
        static readonly Color BankSilt       = new(0.47f, 0.42f, 0.34f);
        static readonly Color BankCast       = new(0.66f, 0.60f, 0.48f);
        static readonly Color BankBurrow     = new(0.10f, 0.09f, 0.08f);

        // ---------- Shell bank ----------

        // A bed of the builder's own shells (copies of its model among procedural ones of its shape
        // and colours), grown as it lived:
        //   oysters           reef clumps cemented one on another (with mussels: the generic bank)
        //   mussels           Mytilus tied down by byssus in a black bed over stones; Dreissena
        //                     crusting a sunken log and the stones round it
        //   rudists           upright horns packed side by side, lids on top
        //   giant clams       hinge-down, mantles spread to the sun: T. gigas huge on coral sand,
        //                     T. maxima set into rock heads, T. crocea bored into coral boulders,
        //                     T. tevoroa few and dull on a dim rubble slope
        //   scallops          lying in hollows on sand, ribbed fans with ears
        //   Gryphaea          heaps of curled "devil's toenails" on grey mud
        //   flat clams        Daonella paving black mud, Platyceramus giant discs on chalk,
        //                     Shikamaia boomerangs on lagoon sand
        //   byssate clams     Ambonychia upright in tufts on shell hash, Cardiola hung on drifted weed
        //   shipworms         a sunken log riddled with their chalk-lined tunnels
        //   burrowing clams   half sunk on edge with siphon holes and dead valves, each in its own
        //                     sediment (ShellBuriedClams)
        static void FineShellBank(Builder b, System.Random rng, float size, BioworkLook look)
        {
            // the bank itself (but under the giant clams, on their reef, and the shipworms' log): the
            // builders' shells heaped over the generations into a high ridge, its flanks paved with valves
            bool heap = !look.Is("Giant clam", "Shipworm");
            if (heap) ShellHeapBegin(rng, look);
            try { FineShellBankOn(b, rng, size, look); }
            finally { shellHeap = false; }
            if (heap) ShellHeapCover(b, rng, size);
            SeaFinish(b, size); // spread over the tile, varied in colour, crevices and undersides darker
        }

        // ---- The heap of shell under a shell bank (BankFloor raises it while shellHeap is set)
        static bool shellHeap;
        static float heapAng, heapBend, heapLen, heapWide, heapTall;
        static int heapSeed;
        static readonly List<(Vector2 p, float r, float h)> heapKnolls = new();
        static Color heapLight, heapDark;
        static Func<float, float, float> heapGround; // the floor it was raised in (world units)

        static void ShellHeapBegin(System.Random rng, BioworkLook look)
        {
            shellHeap = true; heapGround = null;
            heapSeed = rng.Next(1, 100000);
            heapAng = Range(rng, 0f, Mathf.PI); heapBend = Range(rng, -0.18f, 0.18f);
            heapLen = Range(rng, 0.4f, 0.48f); heapWide = Range(rng, 0.18f, 0.24f); heapTall = Range(rng, 0.3f, 0.38f);
            heapKnolls.Clear(); // lesser heaps against its flanks
            for (int i = rng.Next(3, 6); i > 0; i--)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.1f, 0.26f);
                heapKnolls.Add((new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * d, Range(rng, 0.09f, 0.16f), heapTall * Range(rng, 0.55f, 1.05f)));
            }
            var (light, dark) = BankTones(look, BankOysterIn, BankOyster);
            heapLight = light; heapDark = dark; // the builder's own shells
        }

        // its height in units of the tile's size: a long, slightly bent ridge, knolls against it, a ragged top
        static float ShellHeap(float x, float z)
        {
            float c = Mathf.Cos(heapAng), s = Mathf.Sin(heapAng);
            float u = x * c + z * s, v = -x * s + z * c;
            v -= heapBend * (1f - Sq(u / heapLen)) ; // bent like a chenier
            float h = heapTall * BankBump(Mathf.Sqrt(Sq(u / heapLen) + Sq(v / heapWide)));
            foreach (var (p, r, kh) in heapKnolls) h = Mathf.Max(h, kh * BankBump((new Vector2(x, z) - p).magnitude / r));
            float lumps = BankFbm(x * 9f, z * 9f, heapSeed, 3), clumps = BankNoise(x * 34f, z * 34f, heapSeed + 11); // slumped lobes, and clumps of shell
            return h * (0.8f + 0.36f * lumps) + 0.022f * Mathf.Clamp01(h / 0.06f) * clumps;
        }

        // its colour: pale shell hash, flecked with whole valves light and dark, over the work's own ground
        static Color ShellHeapColour(Color c, float x, float z)
        {
            float k = Mathf.Clamp01(ShellHeap(x, z) / 0.04f);
            if (k <= 0f) return c;
            float fleck = BankNoise(x * 70f, z * 70f, heapSeed + 3), grain = BankFbm(x * 26f, z * 26f, heapSeed + 7, 3);
            var hash = Color.Lerp(Color.Lerp(BankHash, heapDark, 0.5f), Color.Lerp(BankOysterIn, heapLight, 0.5f), Mathf.SmoothStep(0.25f, 0.75f, fleck)) * (0.84f + 0.3f * grain);
            return Color.Lerp(c, hash, 0.9f * k);
        }

        // whole valves strewn thick over the heap's flanks, lying with its slope, some open side up
        static void ShellHeapCover(Builder b, System.Random rng, float size)
        {
            if (heapGround == null) return;
            float e = 0.01f * size;
            foreach (var p in Scatter(rng, 700, 0.5f * size, 0.02f * size, new List<Vector2>()))
            {
                if (ShellHeap(p.x / size, p.y / size) < 0.02f) continue;
                float y = heapGround(p.x, p.y);
                var n = new Vector3(heapGround(p.x - e, p.y) - heapGround(p.x + e, p.y), 2f * e, heapGround(p.x, p.y - e) - heapGround(p.x, p.y + e)).normalized;
                // jumbled: tipped every way, some standing up out of the pile
                var rot = Quaternion.FromToRotation(Vector3.up, n) * Quaternion.Euler(0f, Range(rng, 0f, 360f), 0f) * Quaternion.Euler(Range(rng, -40f, 40f), 0f, 0f);
                float sz = Range(rng, 0.028f, 0.06f) * size;
                bool up = rng.NextDouble() < 0.65;
                var outer = Color.Lerp(heapDark, heapLight, Range(rng, 0f, 1f)) * Range(rng, 0.85f, 1.1f);
                ShellHeapValve(b, rng, new Vector3(p.x, y - 0.004f * size, p.y), rot, sz, Color.Lerp(BankOysterIn, heapLight, 0.3f), outer, up);
            }
        }

        // a light loose valve (as BankLooseValve, fewer rings and spokes: there are hundreds)
        static void ShellHeapValve(Builder b, System.Random rng, Vector3 at, Quaternion rot, float s, Color inside, Color outer, bool outside)
        {
            float w = Range(rng, 0.6f, 0.85f);
            float Outline(float th) { float t = Mathf.Cos(th); return t > 0f ? Mathf.Lerp(w, 1f, t) : Mathf.Lerp(w, 0.2f, -t); }
            if (outside)
                BankShell(b, at, rot, s, 2, 12, Outline, (rho, th) => 0.25f * (1f - rho * rho), null, th => 0f,
                          (rho, th, upside) => outer * (rho > 0.6f ? 0.88f : 1.04f)); // a growth band round the beak
            else
                BankShell(b, at + rot * Vector3.up * 0.08f * s, rot, s, 2, 12, Outline, (rho, th) => -0.15f * (1f - rho * rho), null, th => 0f,
                          (rho, th, upside) => rho > 0.8f ? outer : inside);
        }

        static void FineShellBankOn(Builder b, System.Random rng, float size, BioworkLook look)
        {
            if (look.Is("Rudist")) ShellRudistThicket(b, rng, size, look);
            else if (look.Is("Giant clam")) ShellGiantClams(b, rng, size, look);
            else if (look.Is("Scallop")) ShellScallopBed(b, rng, size, look);
            else if (look.Is("gryphaea_arcuata")) ShellGryphaeaHeaps(b, rng, size, look);
            else if (look.Is("Mussel")) ShellMusselBed(b, rng, size, look);
            else if (look.Is("dreissena_polymorpha")) ShellZebraCrust(b, rng, size, look);
            else if (look.Is("Shipworm")) ShellShipwormLog(b, rng, size, look);
            else if (look.Is("daonella_lommeli", "shikamaia_akasakaensis", "Inoceramid")) ShellFlatPavement(b, rng, size, look);
            else if (look.Is("ambonychia_radiata", "cardiola_interrupta")) ShellByssateClusters(b, rng, size, look);
            else if (look.Builder == null || look.Is("Oyster")) ShellOysterReef(b, rng, size, look);
            else ShellBuriedClams(b, rng, size, look);
        }

        // The oyster reef: the generic bank, oysters and mussels; a Pacific oyster's of its oysters only
        static void ShellOysterReef(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            bool pure = look.Builder != null;
            const float R = 0.6f;
            // a low reef mound of dead shell, ridged by the clumps, on soft mud
            var mounds = new List<(Vector2 p, float r, float h)> { (new Vector2(Range(rng, -0.04f, 0.04f), Range(rng, -0.04f, 0.04f)), 0.32f, pure ? 0.1f : 0.07f) };
            for (int i = 0; i < 5; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.1f, 0.28f);
                mounds.Add((new Vector2(Mathf.Sin(a) * d, Mathf.Cos(a) * d), Range(rng, 0.1f, 0.2f), Range(rng, 0.03f, 0.06f)));
            }
            float Reef(float x, float z)
            {
                float h = 0f;
                foreach (var (p, r, mh) in mounds) h += mh * BankBump((new Vector2(x, z) - p).magnitude / r);
                return h;
            }
            var H = BankFloor(b, size, R, 72, seed, (x, z) => Reef(x, z) + 0.006f * BankFbm(x * 18f, z * 18f, seed, 3), (x, z, h) =>
            {
                float reef = Mathf.Clamp01(Reef(x, z) / 0.03f);
                float hash = BankNoise(x * 36f, z * 36f, seed + 5); // shell hash: speckled fragments
                var c = Color.Lerp(BankMud, BankHash, reef * 0.8f);
                c = Color.Lerp(c, BankOysterIn, 0.35f * reef * Mathf.Clamp01((hash - 0.6f) / 0.3f));
                return c * (0.86f + 0.24f * BankFbm(x * 30f, z * 30f, seed + 9, 3));
            });

            // oyster clumps: shells growing upward on one another, the newest on top (Crassostrea reefs)
            var clumps = Scatter(rng, pure ? 7 : 6, 0.3f * size, (pure ? 0.14f : 0.16f) * size, new List<Vector2>());
            int copies = pure ? BankCopies(look, 9000, 1) : 0;
            foreach (var c in clumps)
            {
                var foot = new Vector3(c.x, H(c.x, c.y), c.y);
                for (int k = pure ? rng.Next(10, 13) : rng.Next(9, 12); k > 0; k--)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), lean = Range(rng, 0.4f, 2f) * (pure ? 0.6f : 1f), facing = a + Range(rng, -0.9f, 0.9f);
                    // young ones settle on older ones, so the clump grows up as well as out
                    var at = foot + new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * Range(rng, 0f, 0.07f) * size * (1f - 0.5f * k / 12f) + Vector3.up * Range(rng, 0f, pure ? 0.1f : 0.08f) * size * Mathf.Sqrt(k / 12f); // the clump built up, the newest highest in its middle
                    // the beak down among the others, the shell's growing edge reaching up and out
                    var dir = (Vector3.up + new Vector3(Mathf.Sin(facing), 0f, Mathf.Cos(facing)) * lean).normalized;
                    // the flat upper valve turned to the light, the cupped lower one under it
                    var rot = Quaternion.LookRotation(dir, Vector3.up) * Quaternion.Euler(0f, 0f, Range(rng, -30f, 30f));
                    BankOysterShell(b, rng, at, rot, Range(rng, 0.06f, 0.1f) * size);
                }
                // the builder's own oysters crowning the clump, reaching up the highest
                if (copies-- > 0) BankCopy(b, look, foot + Vector3.up * 0.03f * size, 0.15f * size, Range(rng, 0f, 360f), Range(rng, -20f, 20f));
            }
            // mussel beds on the reef's flanks and between the clumps (a Pacific oyster's reef: more oysters)
            foreach (var p in Scatter(rng, 4, 0.36f * size, 0.16f * size, clumps))
            {
                for (int k = rng.Next(8, 12); k > 0; k--)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0f, 0.08f) * size;
                    var q = p + new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * d;
                    var at = new Vector3(q.x, H(q.x, q.y), q.y);
                    if (pure)
                    {
                        if (k % 3 == 0) BankOysterShell(b, rng, at, Quaternion.Euler(-Range(rng, 10f, 40f), Range(rng, 0f, 360f), 0f), Range(rng, 0.05f, 0.08f) * size);
                    }
                    else BankMusselShell(b, rng, at, Range(rng, 0f, 360f), Range(rng, 0.035f, 0.055f) * size, H);
                }
            }
            // loose valves on the mud: convex side up, or lying open with the white inside up
            foreach (var p in Scatter(rng, 16, 0.5f * size, 0.05f * size, new List<Vector2>()))
            {
                var at = new Vector3(p.x, H(p.x, p.y) - 0.002f * size, p.y);
                var rot = Quaternion.Euler(Range(rng, -6f, 6f), Range(rng, 0f, 360f), Range(rng, -6f, 6f));
                float s = Range(rng, 0.03f, 0.07f) * size;
                if (pure || rng.NextDouble() < 0.4) BankLooseValve(b, rng, at, rot, s, BankOysterIn, BankOyster, 0.25f, rng.NextDouble() < 0.4);
                else BankLooseValve(b, rng, at, rot, s * 0.8f, BankMussel * 1.4f, BankOysterIn, 0.3f, true);
            }
        }

        // Blue mussels (Mytilus): a black bed of them tied to one another and to the stones under it by
        // byssus, hummocky where they pile up, the builder's own among them
        static void ShellMusselBed(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.6f;
            var (_, dark) = BankTones(look, BankMussel, BankMussel);
            var shell = Color.Lerp(dark, BankMussel, 0.5f); // the model's dark blue-black, not its brown byssus
            var hummocks = new List<(Vector2 p, float r)>();
            foreach (var p in Scatter(rng, 7, 0.34f, 0.12f, new List<Vector2>())) hummocks.Add((p, Range(rng, 0.08f, 0.14f)));
            float Bed(float x, float z)
            {
                float h = 0.03f * BankBump(new Vector2(x, z).magnitude / 0.5f);
                foreach (var (p, r) in hummocks) h += 0.03f * BankBump((new Vector2(x, z) - p).magnitude / r);
                return h;
            }
            var H = BankFloor(b, size, R, 72, seed, (x, z) => Bed(x, z) + 0.008f * BankFbm(x * 30f, z * 30f, seed, 3), (x, z, h) =>
            {
                // the bed: a carpet of shells, blue-black with brown rims and the odd pale empty valve
                float bed = Mathf.Clamp01(Bed(x, z) / 0.02f), fleck = BankNoise(x * 90f, z * 90f, seed + 3);
                var c = Color.Lerp(BankMud, Color.Lerp(shell, BankMusselEdge, 0.35f * fleck), bed);
                if (fleck > 0.82f) c = Color.Lerp(c, BankOysterIn, 0.5f * bed);
                return c * (0.85f + 0.25f * BankFbm(x * 40f, z * 40f, seed + 9, 2));
            });
            // stones the bed grew over, showing through at its edge
            foreach (var p in Scatter(rng, 5, 0.5f * size, 0.12f * size, new List<Vector2>()))
                if (p.magnitude > 0.3f * size) AddRock(b, rng, new Vector3(p.x, H(p.x, p.y), p.y), Range(rng, 0.03f, 0.05f) * size, BankLimeMud);
            int copies = BankCopies(look, 14000, 3);
            foreach (var (p, r) in hummocks)
            {
                var c = p * size;
                for (int k = rng.Next(10, 14); k > 0; k--)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt((float)rng.NextDouble()) * r * size;
                    var q = c + new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * d;
                    BankMusselShell(b, rng, new Vector3(q.x, H(q.x, q.y), q.y), Range(rng, 0f, 360f), Range(rng, 0.04f, 0.06f) * size, H, shell);
                }
                if (copies-- > 0) BankCopy(b, look, new Vector3(c.x, H(c.x, c.y) - 0.005f * size, c.y), 0.11f * size, Range(rng, 0f, 360f), Range(rng, 20f, 45f));
            }
            foreach (var q in Scatter(rng, 22, 0.44f * size, 0.04f * size, new List<Vector2>()))
                BankMusselShell(b, rng, new Vector3(q.x, H(q.x, q.y), q.y), Range(rng, 0f, 360f), Range(rng, 0.035f, 0.05f) * size, H, shell);
        }

        // Zebra mussels (Dreissena): crusts of small striped shells, thousands to the square metre, over
        // a sunken log and the stones round it on the lake mud, and in clumps (druses) of their own
        static void ShellZebraCrust(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.58f;
            var (light, dark) = BankTones(look, new Color(0.80f, 0.74f, 0.58f), new Color(0.30f, 0.24f, 0.16f));
            var H = BankFloor(b, size, R, 64, seed, (x, z) => 0.012f * BankBump(new Vector2(x, z).magnitude / 0.5f) + 0.006f * BankFbm(x * 12f, z * 12f, seed, 3),
                (x, z, h) => Color.Lerp(BankSilt, new Color(0.36f, 0.36f, 0.24f), BankFbm(x * 10f, z * 10f, seed + 1, 3)) * (0.88f + 0.2f * BankFbm(x * 50f, z * 50f, seed + 2, 2)));
            void Crust(Vector3 p, Vector3 normal, float s)
            {
                var along = Vector3.ProjectOnPlane(new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)), normal);
                if (along.sqrMagnitude < 1e-4f) along = Vector3.Cross(normal, Vector3.right);
                BankZebraMussel(b, rng, p, Quaternion.LookRotation(along.normalized, normal) * Quaternion.Euler(0f, 0f, Range(rng, -40f, 40f)), s, light, dark);
            }
            // the log: half sunk, its upper side crusted all over
            float yaw = Range(rng, 0f, 180f) * Mathf.Deg2Rad;
            var axis = new Vector3(Mathf.Sin(yaw), 0f, Mathf.Cos(yaw));
            var side = Vector3.Cross(Vector3.up, axis);
            float logR = 0.055f * size, half = 0.32f * size;
            var logPts = new List<Vector3>();
            for (int k = 0; k <= 8; k++)
            {
                var q = axis * Mathf.Lerp(-half, half, k / 8f) + side * Mathf.Sin(k * 0.5f) * 0.02f * size;
                logPts.Add(new Vector3(q.x, H(q.x, q.z) + logR * 0.5f, q.z));
            }
            BankTube(b, logPts, t => logR * (0.9f + 0.15f * Mathf.Sin(t * 9f)), 10, Driftwood);
            for (int k = 0; k < 70; k++)
            {
                float t = Range(rng, 0.03f, 0.97f), a = Range(rng, -1.4f, 1.4f);
                int i = Mathf.Min(7, (int)(t * 8f));
                var c = Vector3.Lerp(logPts[i], logPts[i + 1], t * 8f - i);
                var n = (Vector3.up * Mathf.Cos(a) + side * Mathf.Sin(a)).normalized;
                Crust(c + n * logR * 0.95f, n, Range(rng, 0.028f, 0.04f) * size);
            }
            // stones, crusted on top
            foreach (var p in Scatter(rng, 4, 0.42f * size, 0.14f * size, new List<Vector2> { Vector2.zero }))
            {
                float r = Range(rng, 0.035f, 0.05f) * size;
                var at = new Vector3(p.x, H(p.x, p.y), p.y);
                AddRock(b, rng, at, r, BankLimeMud);
                for (int k = 0; k < 9; k++)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), up = Range(rng, 0.35f, 1.2f);
                    var n = new Vector3(Mathf.Sin(a) * Mathf.Cos(up), Mathf.Sin(up), Mathf.Cos(a) * Mathf.Cos(up));
                    Crust(at + Vector3.up * r * 0.2f + new Vector3(n.x, n.y * 0.6f, n.z) * r * 0.9f, n, Range(rng, 0.025f, 0.035f) * size);
                }
            }
            // druses on the mud: clumps tied to one another, and the builder's own among them
            int copies = BankCopies(look, 12000, 3);
            foreach (var p in Scatter(rng, 6, 0.44f * size, 0.1f * size, new List<Vector2>()))
            {
                var foot = new Vector3(p.x, H(p.x, p.y), p.y);
                for (int k = 0; k < 7; k++)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), up = Range(rng, 0.5f, 1.4f);
                    var n = new Vector3(Mathf.Sin(a) * Mathf.Cos(up), Mathf.Sin(up), Mathf.Cos(a) * Mathf.Cos(up));
                    Crust(foot + n * 0.025f * size, n, Range(rng, 0.026f, 0.036f) * size);
                }
                if (copies-- > 0) BankCopy(b, look, foot + Vector3.up * 0.015f * size, 0.06f * size, Range(rng, 0f, 360f), Range(rng, 10f, 40f));
            }
        }

        // A zebra mussel: a small, keeled triangle, the beaks at its point, cream with dark zig-zag
        // stripes; lying on its flat ventral side (local +y out from what it is tied to)
        static void BankZebraMussel(Builder b, System.Random rng, Vector3 at, Quaternion rot, float s, Color light, Color dark)
        {
            float ph = Range(rng, 0f, 6.3f);
            float Outline(float th)
            {
                float cs = Mathf.Cos(th), sn = Mathf.Sin(th);
                float r = cs > 0f ? Mathf.Lerp(0.4f, 1f, Mathf.Pow(cs, 2f)) : Mathf.Lerp(0.4f, 0.08f, Mathf.Pow(-cs, 0.6f));
                return r * (1f + 0.18f * sn);
            }
            BankShell(b, at, rot, s, 5, 14, Outline,
                (rho, th) => 0.24f * Mathf.Pow(1f - rho * rho, 0.6f) * (0.6f + 0.4f * Mathf.Abs(Mathf.Sin(th))), // the keel
                (rho, th) => 0.06f * (1f - rho * rho), th => 0f,
                (rho, th, up) =>
                {
                    float band = Mathf.Sin(rho * 15f + 2.6f * Mathf.Abs(Mathf.Sin(th * 3f + ph)));
                    var c = band > 0.15f ? dark : light;
                    return up ? c : c * 0.8f;
                });
        }

        // Rudists (Hippurites): the lower valves grown into ribbed horns, cemented upright side by side
        // in bouquets, each capped by its flat, porous upper valve; carbonate sand between them
        static void ShellRudistThicket(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.6f;
            var (light, dark) = BankTones(look, new Color(0.82f, 0.76f, 0.64f), new Color(0.56f, 0.46f, 0.36f));
            var bouquets = Scatter(rng, 7, 0.3f, 0.15f, new List<Vector2>());
            float Rise(float x, float z)
            {
                float h = 0.025f * BankBump(new Vector2(x, z).magnitude / 0.5f);
                foreach (var p in bouquets) h += 0.025f * BankBump((new Vector2(x, z) - p).magnitude / 0.13f);
                return h;
            }
            var H = BankFloor(b, size, R, 64, seed, (x, z) => Rise(x, z) + 0.005f * BankFbm(x * 20f, z * 20f, seed, 3), (x, z, h) =>
            {
                var c = Color.Lerp(BankSand, BankSandDark, 0.5f * BankFbm(x * 14f, z * 14f, seed + 1, 3));
                if (BankNoise(x * 120f, z * 120f, seed + 2) > 0.78f) c = Color.Lerp(c, dark, 0.4f); // broken horn pieces
                return c * (0.9f + 0.15f * BankFbm(x * 50f, z * 50f, seed + 3, 2));
            });
            int copies = BankCopies(look, 22000, 14);
            foreach (var bq in bouquets)
            {
                // packed: each horn as close to the next as their widths allow, the middle ones tallest
                var taken = new List<Vector2>();
                foreach (var q in Scatter(rng, rng.Next(13, 19), 0.1f * size, 0.034f * size, taken))
                {
                    var p = bq * size + q;
                    float mid = 1f - q.magnitude / (0.1f * size);
                    float r = Range(rng, 0.016f, 0.024f) * size, h = (0.06f + 0.08f * mid) * size * Range(rng, 0.8f, 1.15f);
                    var foot = new Vector3(p.x, H(p.x, p.y) - 0.01f * size, p.y);
                    var lean = new Vector3(q.x, 0f, q.y) * 0.9f + new Vector3(Range(rng, -0.02f, 0.02f), 0f, Range(rng, -0.02f, 0.02f)) * size; // splaying out a little
                    if (copies > 0 && rng.NextDouble() < 0.3)
                    {
                        copies--;
                        BankCopy(b, look, foot, h * 1.1f, Range(rng, 0f, 360f), lean.magnitude / size * 60f, 1f, true);
                    }
                    else BankRudist(b, rng, foot, foot + Vector3.up * h + lean * (h / size), r, light, dark);
                }
            }
            // a few dead horns broken off and lying on the sand
            foreach (var p in Scatter(rng, 7, 0.5f * size, 0.06f * size, new List<Vector2>()))
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), r = Range(rng, 0.012f, 0.02f) * size;
                var from = new Vector3(p.x, H(p.x, p.y) + r * 0.6f, p.y);
                BankRudist(b, rng, from, from + new Vector3(Mathf.Sin(a), 0.05f, Mathf.Cos(a)) * Range(rng, 0.05f, 0.08f) * size, r, light * 0.9f, dark, false);
            }
        }

        // A rudist: the horn-shaped lower valve, narrow at its cemented tip and widening up, with
        // the deep longitudinal ribs of Hippurites; capped (if `lid`) by the porous upper valve
        static void BankRudist(Builder b, System.Random rng, Vector3 foot, Vector3 top, float r, Color light, Color dark, bool lid = true)
        {
            const int sides = 10;
            var pts = new List<Vector3>();
            for (int k = 0; k <= 4; k++) pts.Add(Vector3.Lerp(foot, top, k / 4f));
            int first = b.VertexCount;
            var col = Shade(rng, light, 0.06f);
            BankTube(b, pts, t => r * (0.3f + 0.7f * Mathf.Pow(t, 0.6f)), sides, col);
            for (int k = 0; k <= 4; k++) // the ribs: every other side darker
                for (int i = 1; i < sides; i += 2)
                    b.SetVertexColor(first + k * sides + i, Color.Lerp(col, dark, 0.55f));
            if (!lid) return;
            var axis = (top - foot).normalized;
            BankShell(b, top, Quaternion.FromToRotation(Vector3.up, axis), r * 1.04f, 2, 10, th => 1f,
                      (rho, th) => 0.1f * (1f - rho * rho), null, th => 0f,
                      (rho, th, up) => Color.Lerp(col, dark, rho < 0.3f ? 0.85f : 0.55f + 0.2f * Mathf.Abs(Mathf.Sin(th * 5f)))); // the darker lid, pores round its centre
        }

        // Giant clams (Tridacna), lying hinge-down with their mantles spread to the sun between the
        // scalloped valves, on coral sand among coral heads
        static void ShellGiantClams(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.6f;
            bool deep = look.Is("tridacna_tevoroa"), bored = look.Is("tridacna_crocea"), inRock = look.Is("tridacna_maxima");
            // the mantles: T. gigas golden-brown with blue-green spots, T. maxima brilliant blue and
            // green, T. crocea blue, purple or orange, the deep T. tevoroa dull brown
            Color[] mantles = deep ? new[] { new Color(0.42f, 0.34f, 0.24f), new Color(0.36f, 0.32f, 0.26f) }
                : bored ? new[] { new Color(0.15f, 0.42f, 0.95f), new Color(0.48f, 0.22f, 0.70f), new Color(0.95f, 0.52f, 0.15f), new Color(0.12f, 0.70f, 0.78f) }
                : inRock ? new[] { new Color(0.10f, 0.45f, 0.90f), new Color(0.12f, 0.68f, 0.48f), new Color(0.22f, 0.30f, 0.75f) }
                : new[] { new Color(0.62f, 0.50f, 0.22f), new Color(0.52f, 0.46f, 0.20f) };
            var spot = deep ? new Color(0.30f, 0.30f, 0.30f) : new Color(0.30f, 0.85f, 0.85f);
            var sand = deep ? new Color(0.52f, 0.52f, 0.50f) : new Color(0.86f, 0.82f, 0.70f);
            var rock = deep ? new Color(0.40f, 0.38f, 0.36f) : new Color(0.62f, 0.56f, 0.46f);
            float tilt = Range(rng, 0f, Mathf.PI * 2f);
            var slope = deep ? new Vector2(Mathf.Sin(tilt), Mathf.Cos(tilt)) * 0.12f : Vector2.zero; // a reef slope going down into the dark
            var H = BankFloor(b, size, R, 64, seed, (x, z) => Vector2.Dot(new Vector2(x, z), slope) + 0.06f + 0.015f * BankBump(new Vector2(x, z).magnitude / 0.5f) + 0.008f * BankFbm(x * 16f, z * 16f, seed, 3),
                (x, z, h) =>
                {
                    float rub = BankNoise(x * 70f, z * 70f, seed + 2); // coral rubble in the sand
                    var c = Color.Lerp(sand, rock, rub > 0.7f ? 0.6f : 0.15f * BankFbm(x * 12f, z * 12f, seed + 1, 2));
                    return c * (0.9f + 0.15f * BankFbm(x * 50f, z * 50f, seed + 3, 2));
                });
            // coral heads (T. maxima's rock heads, T. crocea's boulders, big and many)
            // the free clams first (T. gigas in the middle of the bed), the heads round them
            float big = bored ? 0.05f : inRock ? 0.07f : deep ? 0.1f : 0.15f;
            var free = Scatter(rng, bored ? 3 : inRock ? 4 : 5, (bored || inRock ? 0.42f : 0.3f) * size, big * 1.5f * size, new List<Vector2>());
            int heads = bored ? 6 : inRock ? 5 : 3;
            var headAt = Scatter(rng, heads, 0.4f * size, (bored ? 0.2f : 0.22f) * size, free);
            var surfaces = new List<Func<float, float, (Vector3 p, Vector3 n)>>();
            foreach (var p in headAt)
            {
                float r = (bored ? Range(rng, 0.12f, 0.16f) : inRock ? Range(rng, 0.1f, 0.14f) : Range(rng, 0.07f, 0.1f)) * size;
                surfaces.Add(BankHead(b, rng, new Vector3(p.x, H(p.x, p.y) - 0.01f * size, p.y), r, r * Range(rng, 0.55f, 0.75f), rock, rock * 0.6f));
            }
            int copies = BankCopies(look, bored ? 12000 : 26000, bored ? 4 : 7);
            Color Mantle() => mantles[rng.Next(mantles.Length)] * Range(rng, 0.85f, 1.1f);
            if (bored || inRock)
            {
                // set into the heads, only the shell's rim and the mantle above the rock
                foreach (var surf in surfaces)
                    for (int k = bored ? 9 : 4; k > 0; k--)
                    {
                        var (p, n) = surf(Range(rng, 0.1f, 0.75f), Range(rng, -Mathf.PI, Mathf.PI));
                        float yaw = Range(rng, 0f, 360f);
                        if (copies > 0 && rng.NextDouble() < 0.35)
                        {
                            copies--;
                            BankCopy(b, look, p - n * 0.02f * size, (bored ? 0.07f : 0.1f) * size, yaw, Vector3.Angle(Vector3.up, n));
                        }
                        else BankTridacna(b, rng, p - n * 0.006f * size, Quaternion.FromToRotation(Vector3.up, n) * Quaternion.Euler(0f, yaw, 0f),
                                          (bored ? Range(rng, 0.025f, 0.035f) : Range(rng, 0.04f, 0.055f)) * size, Mantle(), spot, 0.3f);
                    }
            }
            // free on the sand between the heads: T. gigas huge, the others smaller
            foreach (var p in free)
            {
                var at = new Vector3(p.x, H(p.x, p.y), p.y);
                float yaw = Range(rng, 0f, 360f), s = big * Range(rng, 0.8f, 1.1f) * size;
                if (copies-- > 0) BankCopy(b, look, at - Vector3.up * 0.01f * size, s * 2f, yaw, Range(rng, 0f, 10f), deep ? 0.8f : 1f);
                else BankTridacna(b, rng, at + Vector3.up * 0.25f * s, Quaternion.Euler(Range(rng, -8f, 8f), yaw, Range(rng, -8f, 8f)), s, Mantle(), spot, 1f);
            }
        }

        // A head of coral or reef rock at `at`, `r` across and `h` high, lumpy and pitted; returns its
        // surface at (ρ, θ) with the normal there, for what grows on it
        static Func<float, float, (Vector3 p, Vector3 n)> BankHead(Builder b, System.Random rng, Vector3 at, float r, float h, Color c, Color pit)
        {
            float ph = Range(rng, 0f, 6.3f), k = h / r;
            float Outline(float th) => 1f + 0.14f * Mathf.Sin(th * 3f + ph) + 0.07f * Mathf.Sin(th * 5f + ph * 2f);
            float Top(float rho, float th) => k * Mathf.Pow(Mathf.Max(0f, 1f - rho * rho), 0.45f) * (1f + 0.06f * Mathf.Sin(th * 7f + rho * 9f + ph));
            BankShell(b, at, Quaternion.identity, r, 6, 20, Outline, Top, null, th => 0f,
                      (rho, th, up) => Color.Lerp(c, pit, Mathf.Pow(Mathf.Abs(Mathf.Sin(th * 11f + ph) * Mathf.Sin(rho * 13f)), 4f) * 0.7f) * (0.9f + 0.1f * rho));
            Vector3 P(float rho, float th) => at + new Vector3(Mathf.Sin(th) * Outline(th) * rho, Top(rho, th), Mathf.Cos(th) * Outline(th) * rho) * r;
            return (rho, th) =>
            {
                var p = P(rho, th);
                var n = Vector3.Cross(P(rho, th + 0.05f) - P(rho, th - 0.05f), P(rho + 0.05f, th) - P(Mathf.Max(0f, rho - 0.05f), th)).normalized;
                if (n.y < 0f) n = -n;
                return (p, n);
            };
        }

        // A giant clam seen from above, lying hinge-down: the gape long across, the mantle (spotted
        // with `spot`) filling it, the heavy white valves round it folded into great scallops; `deep`
        // how much of the lower valve shows under its rim
        static void BankTridacna(Builder b, System.Random rng, Vector3 at, Quaternion rot, float s, Color mantle, Color spot, float deep)
        {
            int folds = rng.Next(4, 6); float ph = Range(rng, 0f, 6.3f);
            float Outline(float th) => 1f / Mathf.Sqrt(Mathf.Pow(Mathf.Sin(th), 2f) + Mathf.Pow(Mathf.Cos(th) / 0.62f, 2f));
            float Fold(float th) => Mathf.Abs(Mathf.Sin(th * folds + ph));
            BankShell(b, at, rot, s, 6, 26, Outline,
                (rho, th) => 0.05f * (1f - rho * rho) + 0.03f * Mathf.Exp(-Mathf.Pow(Mathf.Cos(th) * rho * 3f, 2f)) * (1f - rho), // the mantle, raised along the gape
                (rho, th) => 0.5f * deep * Mathf.Pow(1f - rho * rho, 0.6f),
                th => 0.12f * Fold(th) - 0.04f,
                (rho, th, up) =>
                {
                    if (!up || rho > 0.84f) return Color.Lerp(BankOysterIn, BankHash, 0.5f * Fold(th)) * (rho > 0.84f ? 1f : 0.85f);
                    float sp = Hash01(new Vector3(Mathf.Round(rho * 8f), Mathf.Round(th * 6f), ph));
                    var c = sp > 0.72f ? spot : mantle;
                    if (Mathf.Abs(Mathf.Cos(th)) * rho < 0.08f) c *= 0.45f; // the inhalant opening
                    return c;
                });
        }

        // Scallops (Pecten, Chesapecten): ribbed fans with ears beside the hinge, lying free on sand in
        // the hollows they wriggle out; the Great scallop's upper valve flat and red-brown, Jefferson's
        // both valves convex, broad-ribbed and grey-orange
        static void ShellScallopBed(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.6f;
            bool pecten = look.Is("pecten_maximus");
            var (light, dark) = BankTones(look, pecten ? new Color(0.72f, 0.42f, 0.30f) : new Color(0.80f, 0.66f, 0.50f), pecten ? new Color(0.48f, 0.26f, 0.20f) : new Color(0.56f, 0.44f, 0.34f));
            var spots = Scatter(rng, 70, 0.46f, 0.07f, new List<Vector2>());
            float Floor(float x, float z)
            {
                float h = 0.015f * BankBump(new Vector2(x, z).magnitude / 0.52f) + 0.005f * BankFbm(x * 14f, z * 14f, seed, 3);
                if (pecten) // each one in its hollow
                    foreach (var p in spots) { float d = (new Vector2(x, z) - p).magnitude; if (d < 0.05f) h -= 0.008f * BankBump(d / 0.05f); }
                return h;
            }
            var H = BankFloor(b, size, R, 80, seed, Floor, (x, z, h) =>
                Color.Lerp(BankSand, BankSandDark, 0.45f * BankFbm(x * 9f, z * 9f, seed + 1, 3)) * (0.9f + 0.15f * BankFbm(x * 60f, z * 60f, seed + 2, 2)));
            int copies = BankCopies(look, 18000, 8), ribs = pecten ? 16 : 11;
            foreach (var p in spots)
            {
                var w = p * size;
                var at = new Vector3(w.x, H(w.x, w.y), w.y);
                float s = Range(rng, 0.045f, 0.065f) * size * (pecten ? 1f : 1.15f), yaw = Range(rng, 0f, 360f);
                if (copies > 0 && rng.NextDouble() < 0.18) { copies--; BankCopy(b, look, at - Vector3.up * 0.004f * size, s * 2.1f, yaw, Range(rng, 0f, 8f)); continue; }
                double k = rng.NextDouble();
                if (k < 0.2) // a dead valve, often lying open
                    BankLooseValve(b, rng, at, Quaternion.Euler(0f, yaw, 0f), s * 0.9f, Color.Lerp(light, BankOysterIn, 0.6f), light, 0.15f, rng.NextDouble() < 0.5);
                else BankScallop(b, rng, at, yaw, s, light, dark, ribs, pecten ? 0.03f : 0.12f, pecten ? 0.2f : 0.15f, !pecten);
            }
        }

        // A scallop lying on its lower valve, the fan of ribs out from the beak and the two ears along
        // the straight hinge, the row of blue eyes round the gape of a live one
        static void BankScallop(Builder b, System.Random rng, Vector3 at, float yaw, float s, Color light, Color dark, int ribs, float upper, float lower, bool broadRibs)
        {
            float Outline(float th)
            {
                float cs = Mathf.Cos(th), sn = Mathf.Abs(Mathf.Sin(th));
                float r = cs > 0f ? Mathf.Pow(cs, 0.3f) * (1f - 0.1f * sn) : 0.06f;
                return sn > 0.85f && cs > -0.35f ? Mathf.Max(r, 0.36f) : Mathf.Max(r, 0.06f); // the ears
            }
            ribs = Mathf.Min(ribs, 10); // a rib to each 2 of the 40 columns: whole ribs, not aliased into stripes
            float Rib(float th) { float k = Mathf.Abs(Mathf.Cos(th * ribs)); return broadRibs ? Mathf.Sqrt(k) : k * k; }
            var rot = Quaternion.Euler(Range(rng, -5f, 5f), yaw, Range(rng, -5f, 5f));
            float tone = Range(rng, 0.85f, 1.12f);
            bool live = rng.NextDouble() < 0.6;
            BankShell(b, at + Vector3.up * lower * 0.55f * s, rot, s, 6, 40, Outline,
                (rho, th) => upper * Mathf.Pow(1f - rho * rho, 0.6f) + 0.025f * Rib(th) * rho * (1f - rho * rho),
                (rho, th) => lower * Mathf.Pow(1f - rho * rho, 0.6f),
                th => 0.015f * Rib(th),
                (rho, th, up) =>
                {
                    var c = Color.Lerp(dark, light, 0.35f + 0.65f * Rib(th)) * tone * (0.96f - 0.08f * rho);
                    if (live && up && rho > 0.92f && Mathf.Abs(Mathf.Cos(th)) > 0.3f && Mathf.Sin(th * 26f) > 0.6f) c = new Color(0.25f, 0.5f, 1.1f); // eyes
                    return up ? c : Color.Lerp(c, BankOysterIn, 0.4f);
                });
        }

        // Gryphaea: heaps of the curled "devil's toenails" lying free on grey Liassic mud, the hook of
        // the lower valve down, the flat lid up, piled where the current dropped them
        static void ShellGryphaeaHeaps(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.6f;
            var (light, dark) = BankTones(look, new Color(0.66f, 0.64f, 0.62f), new Color(0.44f, 0.42f, 0.42f));
            var heaps = Scatter(rng, 7, 0.32f, 0.14f, new List<Vector2>());
            float Heap(float x, float z)
            {
                float h = 0.015f * BankBump(new Vector2(x, z).magnitude / 0.5f);
                foreach (var p in heaps) h += 0.03f * BankBump((new Vector2(x, z) - p).magnitude / 0.12f);
                return h;
            }
            var H = BankFloor(b, size, R, 64, seed, (x, z) => Heap(x, z) + 0.004f * BankFbm(x * 20f, z * 20f, seed, 3), (x, z, h) =>
            {
                var c = Color.Lerp(new Color(0.42f, 0.44f, 0.44f), new Color(0.32f, 0.33f, 0.34f), BankFbm(x * 10f, z * 10f, seed + 1, 3)); // blue-grey Lias mud
                if (BankNoise(x * 110f, z * 110f, seed + 2) > 0.72f) c = Color.Lerp(c, light, 0.5f * Mathf.Clamp01(Heap(x, z) / 0.02f)); // broken shell
                return c * (0.9f + 0.14f * BankFbm(x * 50f, z * 50f, seed + 3, 2));
            });
            int copies = BankCopies(look, 22000, 5);
            foreach (var hp in heaps)
            {
                var c = hp * size;
                for (int k = rng.Next(9, 13); k > 0; k--)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt((float)rng.NextDouble()) * 0.09f * size;
                    var q = c + new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * d;
                    float s = Range(rng, 0.03f, 0.045f) * size, yaw = Range(rng, 0f, 360f);
                    var at = new Vector3(q.x, H(q.x, q.y) + Range(rng, 0f, 0.015f) * size, q.y);
                    // most hook-down, lid up; some rolled onto their side
                    var rot = Quaternion.Euler(0f, yaw, 0f) * (rng.NextDouble() < 0.7 ? Quaternion.Euler(Range(rng, -15f, 15f), 0f, Range(rng, -15f, 15f)) : Quaternion.Euler(0f, 0f, Range(rng, 60f, 100f)));
                    BankGryphaea(b, rng, at, rot, s, light, dark);
                }
                if (copies-- > 0) BankCopy(b, look, new Vector3(c.x, H(c.x, c.y) + 0.01f * size, c.y), 0.1f * size, Range(rng, 0f, 360f));
            }
            foreach (var q in Scatter(rng, 14, 0.48f * size, 0.06f * size, new List<Vector2>()))
                BankGryphaea(b, rng, new Vector3(q.x, H(q.x, q.y), q.y), Quaternion.Euler(Range(rng, -10f, 10f), Range(rng, 0f, 360f), 0f), Range(rng, 0.025f, 0.04f) * size, light, dark);
        }

        // A Gryphaea: the thick lower valve a horn widening from the beak, curled down, under and up
        // round on itself (local y-z), its mouth at the front closed by the small flat upper valve
        static void BankGryphaea(Builder b, System.Random rng, Vector3 at, Quaternion rot, float s, Color light, Color dark)
        {
            var pts = new List<Vector3>();
            float curl = Range(rng, 2.4f, 3.1f);
            const int n = 8;
            for (int k = 0; k <= n; k++)
            {
                float t = k / (float)n, a = Mathf.Lerp(-curl, 0.5f * Mathf.PI, t); // from the beak, curled behind, to the mouth
                float rc = s * 0.5f * Mathf.Lerp(0.45f, 1f, t);                     // a spiral: the curl tightening to the beak
                pts.Add(at + rot * new Vector3(0f, rc * (1f - Mathf.Cos(a)), rc * Mathf.Sin(a)));
            }
            int first = b.VertexCount;
            var col = Shade(rng, light, 0.06f);
            BankTube(b, pts, t => s * Mathf.Lerp(0.07f, 0.3f, t), 8, col);
            for (int k = 0; k <= n; k++) // growth lamellae: rings darker
                if (k % 2 == 1) for (int i = 0; i < 8; i++) b.SetVertexColor(first + k * 8 + i, Color.Lerp(col, dark, 0.45f));
            var mouth = pts[n];
            var dir = (pts[n] - pts[n - 1]).normalized;
            BankShell(b, mouth, Quaternion.FromToRotation(Vector3.up, dir), s * 0.29f, 2, 10, th => 1f,
                      (rho, th) => 0.08f * (1f - rho * rho), null, th => 0f, (rho, th, up) => Color.Lerp(col, dark, 0.3f * Mathf.Abs(Mathf.Sin(rho * 9f))));
        }

        // Flat clams lying on soft floors their width kept them on: Daonella's thin half-moons paving
        // black mud, overlapping; Platyceramus' huge rippled discs on chalk, small oysters settled on
        // them; Shikamaia's boomerang wings on lagoon sand
        static void ShellFlatPavement(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.6f;
            bool daonella = look.Is("daonella_lommeli"), shikamaia = look.Is("shikamaia_akasakaensis");
            var (light, dark) = BankTones(look, daonella ? new Color(0.60f, 0.58f, 0.54f) : new Color(0.84f, 0.80f, 0.72f), daonella ? new Color(0.36f, 0.35f, 0.33f) : new Color(0.60f, 0.56f, 0.50f));
            Color floorA = daonella ? new Color(0.16f, 0.16f, 0.17f) : shikamaia ? BankSand : new Color(0.90f, 0.88f, 0.80f);
            Color floorB = daonella ? new Color(0.24f, 0.23f, 0.22f) : shikamaia ? BankSandDark : new Color(0.78f, 0.76f, 0.68f);
            var H = BankFloor(b, size, R, 64, seed, (x, z) => 0.012f * BankBump(new Vector2(x, z).magnitude / 0.5f) + 0.004f * BankFbm(x * 12f, z * 12f, seed, 3),
                (x, z, h) => Color.Lerp(floorA, floorB, BankFbm(x * 10f, z * 10f, seed + 1, 3)) * (0.92f + 0.12f * BankFbm(x * 50f, z * 50f, seed + 2, 2)));
            if (daonella)
            {
                // shell on shell: thin single valves in overlapping layers, a pavement
                int copies = BankCopies(look, 18000, 3);
                foreach (var p in Scatter(rng, copies, 0.3f * size, 0.2f * size, new List<Vector2>()))
                    BankCopy(b, look, new Vector3(p.x, H(p.x, p.y) + 0.006f * size, p.y), 0.15f * size, Range(rng, 0f, 360f), Range(rng, 0f, 6f));
                for (int k = 0; k < 150; k++)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt((float)rng.NextDouble()) * 0.47f * size;
                    var q = new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * d;
                    float s = Range(rng, 0.04f, 0.065f) * size;
                    var rot = Quaternion.Euler(Range(rng, -7f, 7f), Range(rng, 0f, 360f), Range(rng, -7f, 7f));
                    BankDaonella(b, rng, new Vector3(q.x, H(q.x, q.y) + (k % 4) * 0.002f * size, q.y), rot, s, light, dark);
                }
                return;
            }
            if (shikamaia)
            {
                int copies = BankCopies(look, 22000, 10);
                foreach (var p in Scatter(rng, copies + 8, 0.4f * size, 0.13f * size, new List<Vector2>()))
                {
                    var at = new Vector3(p.x, H(p.x, p.y), p.y);
                    float yaw = Range(rng, 0f, 360f), s = Range(rng, 0.08f, 0.12f) * size;
                    if (copies-- > 0) BankCopy(b, look, at - Vector3.up * 0.003f * size, s * 2f, yaw, Range(rng, 0f, 5f));
                    else BankShikamaia(b, rng, at, yaw, s, light, dark);
                }
                return;
            }
            // Platyceramus: a few giants, the biggest wider than the rest of the bed
            int giants = BankCopies(look, 20000, 3);
            var spots = Scatter(rng, 5, 0.3f * size, 0.28f * size, new List<Vector2>());
            for (int i = 0; i < spots.Count; i++)
            {
                var p = spots[i];
                var at = new Vector3(p.x, H(p.x, p.y), p.y);
                float s = (i == 0 ? 0.28f : Range(rng, 0.13f, 0.18f)) * size, yaw = Range(rng, 0f, 360f);
                if (i < giants) BankCopy(b, look, at - Vector3.up * 0.004f * size, s * 2f, yaw, Range(rng, 0f, 4f));
                else BankPlatyceramus(b, rng, at, yaw, s, light, dark);
                // small oysters cemented on the giant's back (Pseudoperna)
                float top = i < giants ? BankCopyHeight(look, s * 2f) * 0.85f : 0.09f * s;
                for (int k = rng.Next(4, 8); k > 0; k--)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0f, 0.45f) * s;
                    BankLooseValve(b, rng, at + new Vector3(Mathf.Sin(a) * d, top * (1f - d * d / (s * s)), Mathf.Cos(a) * d), Quaternion.Euler(0f, Range(rng, 0f, 360f), 0f),
                                   Range(rng, 0.014f, 0.022f) * size, BankOysterIn, BankOyster, 0.3f, true);
                }
            }
        }

        // A Daonella valve: a thin half-moon on a long straight hinge, fine radial ribs in bundles
        static void BankDaonella(Builder b, System.Random rng, Vector3 at, Quaternion rot, float s, Color light, Color dark)
        {
            float Outline(float th) { float cs = Mathf.Cos(th); return cs < -0.05f ? 0.06f : Mathf.Lerp(1.3f, 1f, cs * cs); }
            float tone = Range(rng, 0.85f, 1.15f);
            BankShell(b, at, rot, s, 4, 24, Outline, (rho, th) => 0.05f * (1f - rho * rho), null, th => 0f,
                      (rho, th, up) => Color.Lerp(dark, light, 0.5f + 0.5f * Mathf.Abs(Mathf.Sin(th * 7f)) * Mathf.Abs(Mathf.Sin(th * 28f))) * tone);
        }

        // A Platyceramus: a vast, thin, roundish valve rippled with broad concentric folds
        static void BankPlatyceramus(Builder b, System.Random rng, Vector3 at, float yaw, float s, Color light, Color dark)
        {
            float ph = Range(rng, 0f, 6.3f);
            BankShell(b, at + Vector3.up * 0.03f * s, Quaternion.Euler(Range(rng, -3f, 3f), yaw, Range(rng, -3f, 3f)), s, 9, 28,
                      th => Mathf.Cos(th) > -0.2f ? 1f + 0.06f * Mathf.Sin(th * 2f + ph) : 0.75f,
                      (rho, th) => 0.07f * (1f - rho * rho) + 0.02f * Mathf.Sin(rho * 22f) * (1f - rho), (rho, th) => 0.03f * (1f - rho * rho), th => 0f,
                      (rho, th, up) => Color.Lerp(dark, light, 0.55f + 0.45f * Mathf.Sin(rho * 22f)));
        }

        // A Shikamaia: a thick body in the middle drawn out on both sides into long, thin, swept-back wings
        static void BankShikamaia(Builder b, System.Random rng, Vector3 at, float yaw, float s, Color light, Color dark)
        {
            float sweep = Range(rng, 1.8f, 2.2f);
            float Outline(float th) => 0.16f + 0.84f * Mathf.Exp(-Mathf.Pow(Mathf.Abs(th) - sweep, 2f) / 0.06f);
            BankShell(b, at + Vector3.up * 0.04f * s, Quaternion.Euler(0f, yaw, 0f), s, 6, 40, Outline,
                      (rho, th) => 0.04f * (1f - rho * rho) + 0.16f * Mathf.Exp(-rho * rho * 25f), (rho, th) => 0.03f * (1f - rho * rho), th => 0f,
                      (rho, th, up) => Color.Lerp(light, dark, 0.3f * Mathf.Abs(Mathf.Sin(rho * 18f)) + 0.3f * Mathf.Exp(-rho * rho * 25f)));
        }

        // Byssate clams: Ambonychia upright on its edge in tufts tied to the shell hash of the bottom;
        // Cardiola, swollen and beaded, hung in clusters along drifted weed on dark mud
        static void ShellByssateClusters(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.6f;
            bool cardiola = look.Is("cardiola_interrupta");
            var (light, dark) = BankTones(look, cardiola ? new Color(0.62f, 0.56f, 0.48f) : new Color(0.72f, 0.64f, 0.52f), cardiola ? new Color(0.40f, 0.36f, 0.32f) : new Color(0.48f, 0.40f, 0.32f));
            var form = cardiola
                ? new ClamForm { Width = 0.95f, Swell = 0.34f, Ribs = 22, Rings = 9f, Beads = true, Relief = 0.05f, Outer = light, Inner = BankOysterIn }
                : new ClamForm { Width = 0.5f, Snout = 0.15f, Swell = 0.26f, Ribs = 26, Relief = 0.045f, Outer = light, Inner = BankOysterIn };
            var H = BankFloor(b, size, R, 64, seed, (x, z) => 0.015f * BankBump(new Vector2(x, z).magnitude / 0.5f) + 0.005f * BankFbm(x * 14f, z * 14f, seed, 3), (x, z, h) =>
            {
                var c = cardiola ? Color.Lerp(new Color(0.40f, 0.37f, 0.32f), new Color(0.32f, 0.31f, 0.29f), BankFbm(x * 9f, z * 9f, seed + 1, 3))
                                 : Color.Lerp(BankLimeMud, BankHash, 0.4f * BankFbm(x * 9f, z * 9f, seed + 1, 3));
                if (!cardiola && BankNoise(x * 150f, z * 150f, seed + 2) > 0.7f) c = Color.Lerp(c, BankBrachIn, 0.45f); // shell hash
                return c * (0.9f + 0.14f * BankFbm(x * 50f, z * 50f, seed + 3, 2));
            });
            int copies = BankCopies(look, 20000, 8);
            if (cardiola)
            {
                // strands of weed sunk to the bottom, the clams still clustered along them
                for (int w = 0; w < 4; w++)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), heading = Range(rng, 0f, Mathf.PI * 2f);
                    var p = new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * Range(rng, 0.05f, 0.25f) * size;
                    var pts = new List<Vector3>();
                    for (int k = 0; k < 10; k++)
                    {
                        pts.Add(new Vector3(p.x, H(p.x, p.y) + 0.006f * size, p.y));
                        heading += Range(rng, -0.4f, 0.4f);
                        p += new Vector2(Mathf.Sin(heading), Mathf.Cos(heading)) * 0.045f * size;
                        if (p.magnitude > 0.48f * size) break;
                    }
                    BankTube(b, pts, t => 0.008f * size, 5, new Color(0.30f, 0.32f, 0.16f));
                    for (int k = 1; k < pts.Count; k++)
                    {
                        var at = Vector3.Lerp(pts[k - 1], pts[k], 0.5f);
                        if (copies > 0 && k % 3 == 0) { copies--; BankCopy(b, look, at - Vector3.up * 0.004f * size, 0.06f * size, Range(rng, 0f, 360f), Range(rng, 10f, 40f)); continue; }
                        for (int j = rng.Next(2, 4); j > 0; j--)
                        {
                            var o = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.018f * size;
                            BankClam(b, rng, at + o + Vector3.up * 0.012f * size, Quaternion.Euler(Range(rng, 0f, 360f), Range(rng, 0f, 360f), 0f), Range(rng, 0.018f, 0.026f) * size, form);
                        }
                    }
                }
                foreach (var q in Scatter(rng, 20, 0.48f * size, 0.05f * size, new List<Vector2>())) // fallen off
                    BankClam(b, rng, new Vector3(q.x, H(q.x, q.y) + 0.006f * size, q.y), Quaternion.Euler(Range(rng, -10f, 10f), Range(rng, 0f, 360f), 0f), Range(rng, 0.018f, 0.026f) * size, form);
                return;
            }
            // Ambonychia: tufts standing on their edges, beaks up, tied to the hash and to each other
            foreach (var c in Scatter(rng, 9, 0.38f * size, 0.12f * size, new List<Vector2>()))
            {
                if (copies-- > 0) BankCopy(b, look, new Vector3(c.x, H(c.x, c.y) - 0.004f * size, c.y), 0.085f * size, Range(rng, 0f, 360f));
                for (int k = rng.Next(5, 8); k > 0; k--)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.025f, 0.06f) * size;
                    var q = c + new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * d;
                    float s = Range(rng, 0.03f, 0.042f) * size;
                    BankClam(b, rng, new Vector3(q.x, H(q.x, q.y) + s * 0.9f, q.y), ClamOnEdge(Range(rng, 0f, 360f), Range(rng, -15f, 15f)), s, form);
                }
            }
            foreach (var q in Scatter(rng, 18, 0.48f * size, 0.05f * size, new List<Vector2>())) // dead valves
                BankLooseValve(b, rng, new Vector3(q.x, H(q.x, q.y), q.y), Quaternion.Euler(0f, Range(rng, 0f, 360f), 0f), Range(rng, 0.025f, 0.04f) * size, BankOysterIn, light, 0.2f, rng.NextDouble() < 0.5);
        }

        // Shipworms (Teredo): sunken logs riddled by their tunnels, the openings dark on the wood, the
        // white chalky linings showing where the wood has rotted and broken, the worm-like clams
        // themselves pulled out of a split end
        static void ShellShipwormLog(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.6f;
            var H = BankFloor(b, size, R, 64, seed, (x, z) => 0.012f * BankBump(new Vector2(x, z).magnitude / 0.5f) + 0.005f * BankFbm(x * 14f, z * 14f, seed, 3), (x, z, h) =>
            {
                var c = Color.Lerp(BankSilt, BankMud, BankFbm(x * 10f, z * 10f, seed + 1, 3));
                if (BankNoise(x * 140f, z * 140f, seed + 2) > 0.75f) c = Color.Lerp(c, Driftwood * 0.8f, 0.6f); // bored sawdust and wood scraps
                return c * (0.9f + 0.14f * BankFbm(x * 50f, z * 50f, seed + 3, 2));
            });
            var wood = new Color(0.36f, 0.28f, 0.20f);
            int copies = BankCopies(look, 14000, 6);
            float yaw0 = Range(rng, 0f, Mathf.PI);
            for (int l = 0; l < 3; l++)
            {
                float yaw = yaw0 + l * Range(rng, 0.6f, 1.1f), logR = (l == 0 ? 0.07f : Range(rng, 0.035f, 0.05f)) * size, half = (l == 0 ? 0.34f : Range(rng, 0.14f, 0.22f)) * size;
                var axis = new Vector3(Mathf.Sin(yaw), 0f, Mathf.Cos(yaw));
                var side = Vector3.Cross(Vector3.up, axis);
                var mid = l == 0 ? Vector3.zero : side * (l == 1 ? 1f : -1f) * Range(rng, 0.2f, 0.28f) * size;
                var pts = new List<Vector3>();
                for (int k = 0; k <= 8; k++)
                {
                    var q = mid + axis * Mathf.Lerp(-half, half, k / 8f) + side * Mathf.Sin(k * 0.45f + l) * 0.015f * size;
                    pts.Add(new Vector3(q.x, H(q.x, q.z) + logR * 0.55f, q.z));
                }
                // the wood eaten thin in places, swollen in others
                BankTube(b, pts, t => logR * (0.82f + 0.2f * Mathf.Sin(t * 11f + l) + 0.1f * Mathf.Sin(t * 29f)), 10, wood, BankOysterIn);
                // the tunnels' openings all over its upper side, and the white linings
                for (int k = 0; k < (l == 0 ? 55 : 22); k++)
                {
                    float t = Range(rng, 0.03f, 0.97f), a = Range(rng, -1.3f, 1.3f);
                    int i = Mathf.Min(7, (int)(t * 8f));
                    var c = Vector3.Lerp(pts[i], pts[i + 1], t * 8f - i);
                    var n = (Vector3.up * Mathf.Cos(a) + side * Mathf.Sin(a)).normalized;
                    BankSpot(b, c + n * logR * 0.86f, n, Range(rng, 0.005f, 0.009f) * size, BankBurrow, BankOysterIn);
                }
                for (int k = 0; k < (l == 0 ? 7 : 3); k++) // linings laid bare: white tubes along the log, winding
                {
                    float t = Range(rng, 0.1f, 0.7f), a = Range(rng, -0.9f, 0.9f), len = Range(rng, 0.15f, 0.3f);
                    var line = new List<Vector3>();
                    for (int j = 0; j <= 5; j++)
                    {
                        float tt = Mathf.Clamp01(t + len * j / 5f), aa = a + Mathf.Sin(j * 1.3f + k) * 0.25f;
                        int i = Mathf.Min(7, (int)(tt * 8f));
                        var c = Vector3.Lerp(pts[i], pts[i + 1], tt * 8f - i);
                        line.Add(c + (Vector3.up * Mathf.Cos(aa) + side * Mathf.Sin(aa)) * logR * 0.9f);
                    }
                    BankTube(b, line, tt => 0.006f * size, 5, BankOysterIn);
                }
                if (l == 0) // the split end: the shipworms themselves
                    for (int k = 0; k < copies; k++)
                    {
                        var end = pts[8] + axis * Range(rng, 0.02f, 0.1f) * size + side * Range(rng, -0.08f, 0.08f) * size;
                        BankCopy(b, look, new Vector3(end.x, H(end.x, end.z), end.z), Range(rng, 0.1f, 0.14f) * size, Range(rng, 0f, 360f));
                    }
            }
        }

        // Burrowing clams, each in its own sediment, half sunk on edge (the hind end up, where its
        // siphons are), with siphon holes and dead valves round them:
        //   Fordilla        crowds of tiny smooth clams in Cambrian mud
        //   Babinka         smooth ovals in mud, ploughed furrows where they fed
        //   Ctenodonta      snouted nut clams in mud, their tracks
        //   Trigonia        thick, keeled triangles with concentric ribs, a lag on clean sand
        //   Venericardia    heavy, swollen, broad-ribbed, in sand
        //   Arctica         glossy black, deep in mud: mostly siphon holes, white dead valves
        //   Carbonicola     elongate, upright in a crowd in coal-swamp mud with plant scraps
        //   Margaritifera   thick dark mussels in rows across river gravel, facing the current
        //   Panenka         round, finely ribbed, reclining on one valve on mud
        static void ShellBuriedClams(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.6f;
            string id = look.Id;
            var (light, dark) = BankTones(look, new Color(0.74f, 0.68f, 0.58f), new Color(0.50f, 0.44f, 0.36f));
            var form = new ClamForm { Width = 0.8f, Swell = 0.25f, Outer = light, Inner = BankOysterIn };
            Color floorA = BankMud, floorB = BankMudDark;
            float sMin = 0.03f, sMax = 0.045f, sink = 0.45f, gravel = 0f, flow = Range(rng, 0f, 360f);
            int count = 60, siphons = 20, dead = 14;
            bool lie = false, rows = false, furrows = false, plants = false;
            switch (id)
            {
                case "fordilla_troyensis": form.Width = 0.72f; form.Swell = 0.2f; sMin = 0.022f; sMax = 0.03f; count = 130; siphons = 0; dead = 30; floorA = new Color(0.46f, 0.44f, 0.38f); floorB = new Color(0.40f, 0.40f, 0.34f); sink = 0.3f; break;
                case "babinka_prima": form.Width = 0.9f; form.Swell = 0.24f; count = 55; furrows = true; floorA = new Color(0.44f, 0.40f, 0.34f); break;
                case "ctenodonta_nasuta": form.Width = 0.75f; form.Snout = 0.35f; form.Swell = 0.22f; count = 55; furrows = true; floorA = new Color(0.42f, 0.40f, 0.36f); break;
                case "trigonia_costata": form.Width = 0.7f; form.Snout = 0.25f; form.Rings = 7f; form.Relief = 0.05f; form.Swell = 0.3f; count = 50; sink = 0.15f; floorA = BankSand; floorB = BankSandDark; dead = 18; break;
                case "venericardia_planicosta": form.Width = 0.9f; form.Ribs = 20; form.Relief = 0.04f; form.Swell = 0.34f; count = 45; sink = 0.3f; sMin = 0.035f; sMax = 0.05f; floorA = BankSand; floorB = BankSandDark; break;
                case "arctica_islandica": form.Width = 0.92f; form.Swell = 0.3f; form.Gloss = 1f; count = 18; siphons = 60; dead = 26; sink = 0.6f; floorA = new Color(0.40f, 0.36f, 0.30f); break;
                case "carbonicola_communis": form.Width = 0.6f; form.Snout = 0.55f; form.Swell = 0.2f; count = 80; sink = 0.5f; siphons = 30; plants = true; floorA = new Color(0.32f, 0.30f, 0.26f); floorB = new Color(0.38f, 0.34f, 0.28f); break;
                case "margaritifera_margaritifera": form.Width = 0.6f; form.Snout = 0.6f; form.Swell = 0.22f; form.Gloss = 1f; count = 45; sMin = 0.04f; sMax = 0.055f; sink = 0.45f; gravel = 1f; rows = true; siphons = 0; floorA = new Color(0.52f, 0.48f, 0.40f); floorB = new Color(0.40f, 0.38f, 0.33f); break;
                case "panenka_canadensis": form.Width = 1f; form.Ribs = 46; form.Relief = 0.02f; form.Swell = 0.28f; count = 40; lie = true; siphons = 0; sMin = 0.04f; sMax = 0.055f; break;
            }
            var H = BankFloor(b, size, R, 72, seed, (x, z) => 0.015f * BankBump(new Vector2(x, z).magnitude / 0.5f) + (0.005f + 0.006f * gravel) * BankFbm(x * (14f + 30f * gravel), z * (14f + 30f * gravel), seed, 3),
                (x, z, h) =>
                {
                    var c = Color.Lerp(floorA, floorB, BankFbm(x * 10f, z * 10f, seed + 1, 3));
                    if (gravel > 0f) c = Color.Lerp(c, BankNoise(x * 70f, z * 70f, seed + 4) > 0.5f ? new Color(0.62f, 0.58f, 0.50f) : new Color(0.36f, 0.34f, 0.32f), 0.5f * BankNoise(x * 35f, z * 35f, seed + 5));
                    return c * (0.9f + 0.15f * BankFbm(x * 50f, z * 50f, seed + 3, 2));
                });
            int copies = BankCopies(look, 22000, 10);
            var across = Quaternion.Euler(0f, flow, 0f) * Vector3.right;
            var spots = Scatter(rng, count, 0.44f * size, Mathf.Max(sMax * 1.5f, 0.034f) * size, new List<Vector2>());
            foreach (var p in spots)
            {
                var q = p;
                if (rows) // in rows across the current, like the riffles they sit in
                {
                    var d = new Vector2(across.x, across.z);
                    float t = Vector2.Dot(p, d), row = Mathf.Round(Vector2.Dot(p, new Vector2(-d.y, d.x)) / (0.12f * size)) * 0.12f * size;
                    q = d * t + new Vector2(-d.y, d.x) * row;
                }
                var at = new Vector3(q.x, H(q.x, q.y), q.y);
                float s = Range(rng, sMin, sMax) * size, yaw = rows ? flow + Range(rng, -20f, 20f) : Range(rng, 0f, 360f);
                if (copies > 0 && rng.NextDouble() < 0.2)
                {
                    copies--;
                    BankCopy(b, look, at - Vector3.up * (lie ? 0.003f : 0.01f) * size, Mathf.Max(s * 2.2f, 0.07f * size), yaw, lie ? Range(rng, 0f, 8f) : Range(rng, 40f, 70f));
                    continue;
                }
                if (lie) BankClam(b, rng, at + Vector3.up * form.Swell * 0.6f * s, Quaternion.Euler(Range(rng, -8f, 8f), yaw, Range(rng, -8f, 8f)), s, form);
                else BankClam(b, rng, at + Vector3.up * s * (1f - sink), ClamOnEdge(yaw, Range(rng, -30f, 10f)), s, form);
                if (furrows) // the clam's track: a short furrow ploughed behind it
                {
                    var dir = Quaternion.Euler(0f, yaw + 90f, 0f) * Vector3.forward;
                    for (int k = 1; k <= 3; k++)
                    {
                        var f = at - dir * (k * 0.9f * s);
                        BankSpot(b, new Vector3(f.x, H(f.x, f.z) - 0.002f * size, f.z), Vector3.up, s * 0.4f, Color.Lerp(floorA, BankBurrow, 0.3f), floorA);
                    }
                }
            }
            // siphon holes: pairs, from the clams out of sight
            foreach (var p in Scatter(rng, siphons, 0.48f * size, 0.03f * size, spots))
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), r = Range(rng, 0.005f, 0.008f) * size;
                var o = new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * r * 1.6f;
                foreach (var q in new[] { p + o, p - o })
                    BankSpot(b, new Vector3(q.x, H(q.x, q.y), q.y), Vector3.up, r, BankBurrow, floorA);
            }
            foreach (var p in Scatter(rng, dead, 0.5f * size, 0.04f * size, spots))
                BankLooseValve(b, rng, new Vector3(p.x, H(p.x, p.y), p.y), Quaternion.Euler(0f, Range(rng, 0f, 360f), 0f), Range(rng, sMin, sMax) * size,
                               BankOysterIn, form.Gloss > 0f ? dark : light, 0.22f, rng.NextDouble() < 0.35);
            if (plants) // coal-swamp plant scraps: fern pinnules and strips of bark
                foreach (var p in Scatter(rng, 14, 0.48f * size, 0.06f * size, spots))
                    BankShell(b, new Vector3(p.x, H(p.x, p.y) + 0.001f * size, p.y), Quaternion.Euler(0f, Range(rng, 0f, 360f), 0f), Range(rng, 0.02f, 0.04f) * size, 1, 8,
                              th => 0.3f + 0.7f * Mathf.Abs(Mathf.Cos(th)), (rho, th) => 0.02f * (1f - rho * rho), null, th => 0f, (rho, th, up) => new Color(0.16f, 0.15f, 0.10f));
        }

        // ---------- Clams ----------

        // A clam's shape and colours, for the procedural members of its bed (BankClam)
        sealed class ClamForm
        {
            public float Width = 0.8f;    // along the hinge either side of the beak, against beak to margin (1)
            public float Snout;           // the hind end drawn out
            public float Swell = 0.25f;   // each valve's depth
            public int Ribs;              // radial ribs (0: smooth)
            public float Rings;           // concentric ribs, beak to margin
            public float Relief = 0.03f;  // how high the ribs stand
            public bool Beads;            // ribs and growth lines cut each other into beads
            public float Gloss;           // a glossy skin (MapFeature shader: horn light)
            public Color Outer = BankOyster, Inner = BankOysterIn;
        }

        // A clam with both valves closed, its beak at `at`, beak to margin along local +z (s long),
        // the valves to local ±y
        static void BankClam(Builder b, System.Random rng, Vector3 at, Quaternion rot, float s, ClamForm f, int nr = 5, int nt = 20)
        {
            float tone = Range(rng, 0.88f, 1.1f);
            // ribs and concentric ribs sampled whole (at least two columns or rings to each), so they
            // read as ribs instead of aliasing into a fan of stripes: more than nr and nt allow, fewer and broader
            int ribs = Mathf.Min(f.Ribs, nt / 2), rings = f.Rings > 0f ? Mathf.Clamp(Mathf.RoundToInt(f.Rings), 1, nr / 2) : 0;
            if (ribs > 0) nt = 2 * ribs * Mathf.Max(1, Mathf.RoundToInt(nt / (2f * ribs)));
            if (rings > 0) nr = 2 * rings * Mathf.Max(1, Mathf.RoundToInt(nr / (2f * rings)));
            float Outline(float th)
            {
                float cs = Mathf.Cos(th), sn = Mathf.Sin(th);
                float r = cs > 0f ? Mathf.Lerp(f.Width, 1f, Mathf.Pow(cs, 1.4f)) : Mathf.Lerp(f.Width, 0.16f, Mathf.Pow(-cs, 0.8f));
                return r + f.Snout * Mathf.Pow(Mathf.Max(sn, 0f), 3f) * (1f - 0.5f * cs);
            }
            float Sculpture(float rho, float th)
            {
                float rib = ribs > 0 ? 0.5f + 0.5f * Mathf.Cos(ribs * (th + Mathf.PI)) : 0f;
                float ring = rings > 0 ? 0.5f + 0.5f * Mathf.Cos(2f * Mathf.PI * rings * rho) : 0f;
                return f.Beads ? rib * ring : Mathf.Max(rib, ring);
            }
            float Valve(float rho, float th) => f.Swell * Mathf.Pow(1f - rho * rho, 0.6f) + f.Relief * Sculpture(rho, th) * rho * (1f - rho * rho) * 2.5f;
            BankShell(b, at, rot, s, nr, nt, Outline, Valve, Valve, th => 0f, (rho, th, up) =>
            {
                var c = f.Outer * tone * (0.8f + 0.2f * Sculpture(rho, th)) * (1.04f - 0.1f * rho);
                c.a = f.Gloss > 0f ? 0.11f : 1f;
                return up ? c : new Color(c.r * 0.85f, c.g * 0.85f, c.b * 0.85f, c.a);
            });
        }

        // A clam standing on its margin, the hinge up, its valves facing across `yaw`, leaning `lean` degrees
        static Quaternion ClamOnEdge(float yaw, float lean) =>
            Quaternion.Euler(0f, yaw, 0f) * Quaternion.LookRotation(new Vector3(0f, -1f, Mathf.Tan(lean * Mathf.Deg2Rad)), Vector3.right);

        // ---------- The builder's own model ----------

        // The builder's map model (BuilderMesh) without the round plinth of ground it is modelled on:
        // its parts (welded by position) that are wide, flat and at the very bottom are left out, so a
        // copy is the animal alone, sized by its own body
        sealed class BankBody
        {
            public Vector3[] Verts, Normals;
            public Color[] Colors;
            public int[] Tris;
            public Bounds Bounds;
        }

        static readonly Dictionary<string, BankBody> bankBodies = new();

        static BankBody BankBodyOf(BioworkLook look)
        {
            var path = look?.Builder?.model;
            if (string.IsNullOrEmpty(path)) return null;
            if (bankBodies.TryGetValue(path, out var known)) return known;
            var m = BuilderMesh(look);
            BankBody body = null;
            if (m != null)
            {
                var verts = m.vertices; var normals = m.normals; var colors = m.colors;
                var tris = new List<int>();
                for (int s = 0; s < m.subMeshCount; s++) tris.AddRange(m.GetTriangles(s));
                // parts: vertices joined by triangles or sharing a position
                var weld = new Dictionary<Vector3Int, int>();
                var part = new int[verts.Length];
                for (int i = 0; i < verts.Length; i++)
                {
                    var key = Vector3Int.RoundToInt(verts[i] * 2000f);
                    if (!weld.TryGetValue(key, out int w)) weld[key] = w = weld.Count;
                    part[i] = w;
                }
                var parent = new int[weld.Count];
                for (int i = 0; i < parent.Length; i++) parent[i] = i;
                int Root(int x) { while (parent[x] != x) x = parent[x] = parent[parent[x]]; return x; }
                for (int t = 0; t + 2 < tris.Count; t += 3)
                {
                    int a = Root(part[tris[t]]), c = Root(part[tris[t + 1]]), d = Root(part[tris[t + 2]]);
                    parent[c] = a; parent[Root(d)] = a;
                }
                var all = m.bounds;
                float wide = Mathf.Max(all.size.x, all.size.z);
                var boxes = new Dictionary<int, Bounds>();
                var counts = new Dictionary<int, int>();
                for (int i = 0; i < verts.Length; i++)
                {
                    int r = Root(part[i]);
                    if (boxes.TryGetValue(r, out var bb)) { bb.Encapsulate(verts[i]); boxes[r] = bb; counts[r]++; }
                    else { boxes[r] = new Bounds(verts[i], Vector3.zero); counts[r] = 1; }
                }
                var plinth = new HashSet<int>();
                foreach (var (r, bb) in boxes)
                    if (bb.min.y <= all.min.y + 0.3f * all.size.y + 1e-4f && Mathf.Max(bb.size.x, bb.size.z) > 0.85f * wide &&
                        bb.size.y < 0.25f * Mathf.Max(bb.size.x, bb.size.z) && counts[r] < verts.Length / 2)
                        plinth.Add(r);
                // the rest, its vertices renumbered
                var map = new int[verts.Length];
                var bv = new List<Vector3>(); var bn = new List<Vector3>(); var bc = new List<Color>();
                for (int i = 0; i < verts.Length; i++)
                {
                    if (plinth.Contains(Root(part[i]))) { map[i] = -1; continue; }
                    map[i] = bv.Count;
                    bv.Add(verts[i]);
                    bn.Add(normals.Length == verts.Length ? normals[i] : Vector3.up);
                    bc.Add(colors.Length == verts.Length ? colors[i] : Color.white);
                }
                var bt = new List<int>();
                for (int t = 0; t + 2 < tris.Count; t += 3)
                    if (map[tris[t]] >= 0 && map[tris[t + 1]] >= 0 && map[tris[t + 2]] >= 0) { bt.Add(map[tris[t]]); bt.Add(map[tris[t + 1]]); bt.Add(map[tris[t + 2]]); }
                if (bv.Count > 0 && bt.Count > 0)
                {
                    var bounds = new Bounds(bv[0], Vector3.zero);
                    foreach (var v in bv) bounds.Encapsulate(v);
                    body = new BankBody { Verts = bv.ToArray(), Normals = bn.ToArray(), Colors = bc.ToArray(), Tris = bt.ToArray(), Bounds = bounds };
                }
            }
            return bankBodies[path] = body;
        }

        // How many copies of the builder's own model fit in `budget` vertices, at most `max` (0: it has none)
        static int BankCopies(BioworkLook look, int budget, int max)
        {
            var body = BankBodyOf(look);
            return body == null ? 0 : Mathf.Clamp(budget / body.Verts.Length, 0, max);
        }

        // A copy of the builder's own model (as AddBuilderModel, without its plinth: BankBodyOf), its
        // bottom at `foot`, `len` along its longest side (or tall, if `byHeight`), turned `yaw` and
        // leaning `tilt` degrees, its colours times `shade`
        static bool BankCopy(Builder b, BioworkLook look, Vector3 foot, float len, float yaw, float tilt = 0f, float shade = 1f, bool byHeight = false)
        {
            var body = BankBodyOf(look);
            if (body == null) return false;
            var bounds = body.Bounds;
            float extent = byHeight ? bounds.size.y : Mathf.Max(bounds.size.x, Mathf.Max(bounds.size.y, bounds.size.z));
            if (extent <= 1e-5f || len <= 0f) return false;
            float k = len / extent;
            var rot = Quaternion.Euler(0f, yaw, 0f) * Quaternion.Euler(tilt, 0f, 0f);
            var pivot = new Vector3(bounds.center.x, bounds.min.y, bounds.center.z);
            int first = b.VertexCount;
            for (int i = 0; i < body.Verts.Length; i++)
            {
                var c = body.Colors[i];
                b.AddVertex(foot + rot * ((body.Verts[i] - pivot) * k), rot * body.Normals[i], new Color(c.r * shade, c.g * shade, c.b * shade, 1f));
            }
            for (int t = 0; t + 2 < body.Tris.Length; t += 3) b.AddRawTri(first + body.Tris[t], first + body.Tris[t + 1], first + body.Tris[t + 2]);
            return true;
        }

        // How tall a copy `len` along its longest side stands (BankCopy)
        static float BankCopyHeight(BioworkLook look, float len)
        {
            var size = BankBodyOf(look)?.Bounds.size ?? Vector3.zero;
            float longest = Mathf.Max(size.x, Mathf.Max(size.y, size.z));
            return longest > 0f ? len * size.y / longest : 0f;
        }

        // The builder model's colours, its lighter and darker halves each averaged, so the procedural
        // members of its bed match it (`light`, `dark` if it has no model)
        static readonly Dictionary<string, (Color, Color)> bankTones = new();
        static (Color light, Color dark) BankTones(BioworkLook look, Color light, Color dark)
        {
            var path = look?.Builder?.model;
            if (string.IsNullOrEmpty(path)) return (light, dark);
            if (bankTones.TryGetValue(path, out var known)) return known;
            var cols = BankBodyOf(look)?.Colors;
            if (cols != null && cols.Length > 0)
            {
                float mean = 0f;
                foreach (var c in cols) mean += c.grayscale;
                mean /= cols.Length;
                Color hi = Color.clear, lo = Color.clear; int nh = 0, nl = 0;
                foreach (var c in cols) { if (c.grayscale >= mean) { hi += c; nh++; } else { lo += c; nl++; } }
                if (nh > 0) { light = hi / nh; light.a = 1f; }
                if (nl > 0) { dark = lo / nl; dark.a = 1f; }
            }
            return bankTones[path] = (light, dark);
        }

        // The ground of a bank: a patch of its own sediment `R` across (BankGround), its relief and
        // colour given in units of the tile's size; returns its height there, for what is set on it
        static Func<float, float, float> BankFloor(Builder b, float size, float R, int n, int seed, Func<float, float, float> relief, Func<float, float, float, Color> color)
        {
            // a shell bank's heap of shell under it all (FineShellBank)
            bool heap = shellHeap;
            float H0(float x, float z) => (relief(x / size, z / size) + (heap ? ShellHeap(x / size, z / size) : 0f)) * size;
            BankGround(b, R * size, n, H0, (x, z, h) => heap ? ShellHeapColour(color(x / size, z / size, h / size), x / size, z / size) : color(x / size, z / size, h / size), seed);
            Func<float, float, float> H = (x, z) => Mathf.Max(0f, BankPatchY(x, z, R * size, seed, H0(x, z)));
            if (heap) heapGround = H;
            return H;
        }

        // A little spot on a surface facing `n`: a hole's dark mouth on a low collar of `rim`
        static void BankSpot(Builder b, Vector3 at, Vector3 n, float r, Color hole, Color rim)
        {
            BankShell(b, at, Quaternion.FromToRotation(Vector3.up, n), r, 2, 7, th => 1f, (rho, th) => 0.3f * (1f - rho * rho), null, th => 0f,
                      (rho, th, up) => rho < 0.6f ? hole : rim);
        }

        // An oyster: an elongate, irregular shell, the lower (left) valve deep and cemented, the upper
        // flat; both rough with foliated growth lamellae whose frilly edges stand out; grey-white with
        // purplish streaks. Built along its local +z from the beak.
        static void BankOysterShell(Builder b, System.Random rng, Vector3 at, Quaternion rot, float s)
        {
            float w = Range(rng, 0.26f, 0.36f), bend = Range(rng, -0.25f, 0.25f);
            float[] wob = { Range(rng, 0f, 6.3f), Range(rng, 0f, 6.3f), Range(rng, 0f, 6.3f) };
            const int lam = 4, nr = 8, nt = 30; // two rings to a lamella, so each shows as a step with a pale frilled edge (finer would alias)
            float Outline(float th)
            {
                float t = Mathf.Cos(th); // 1 at the growing edge, -1 behind the beak
                float r = t > 0f ? Mathf.Lerp(w, 1f, Mathf.Pow(t, 1.6f)) : Mathf.Lerp(w, 0.12f, Mathf.Pow(-t, 0.7f));
                return r * (1f + 0.12f * Mathf.Sin(th * 3f + wob[0]) + 0.05f * Mathf.Sin(th * 5f + wob[1]));
            }
            float Shingle(float rho) // the growth lamellae: steps whose edges flare out
            {
                float f = rho * lam, k = f - Mathf.Floor(f);
                return Mathf.SmoothStep(0f, 1f, k) * 0.5f + Mathf.Floor(f) * 0.5f;
            }
            // the frilly, wavy margin: waves of 3 and 5 columns (sampled whole, not aliased)
            float Frill(float th) => 0.05f * Mathf.Sin(th * 10f + wob[1]) + 0.02f * Mathf.Sin(th * 6f + wob[2]) + bend * 0.1f * Mathf.Sin(th);
            BankShell(b, at, rot, s, nr, nt, Outline,
                (rho, th) => 0.07f * Mathf.Pow(1f - rho * rho, 0.8f) + 0.03f * (1f - rho) * Shingle(rho) / lam + 0.01f * Mathf.Sin(th * 5f + wob[2]) * rho,
                (rho, th) => 0.17f * Mathf.Pow(1f - rho * rho, 0.7f) + 0.03f * (1f - rho) * Shingle(rho) / lam,
                Frill,
                (rho, th, up) =>
                {
                    float f = rho * lam + 1e-3f, edge = f - Mathf.Floor(f);
                    var c = Color.Lerp(BankOyster, BankOysterDark, 0.5f + 0.4f * Mathf.Sin(th * 2f + wob[0] + rho * 2f)); // broad purplish streaks
                    if (edge >= 0.45f) c = Color.Lerp(c, BankOysterIn, 0.4f); // pale frill edges
                    if (rho > 0.8f) c = Color.Lerp(c, new Color(0.50f, 0.36f, 0.40f), 0.6f * (rho - 0.8f) / 0.2f); // purple-brown at the growing margin
                    c *= 1.05f - 0.15f * rho * (1f - edge);
                    if (!up) c *= 0.82f;
                    c.a = 1f;
                    return c;
                });
        }

        // A blue mussel (Mytilus): an elongate wedge, the beaks at the narrow end, smooth with fine
        // growth lines, blue-black with a brown rim; lying on its side or half upright, byssus
        // threads holding it to the bed.
        static void BankMusselShell(Builder b, System.Random rng, Vector3 at, float yaw, float s, Func<float, float, float> ground, Color? shell = null)
        {
            float up = Range(rng, 10f, 55f); // how far its growing end is raised
            var rot = Quaternion.Euler(0f, yaw, 0f) * Quaternion.Euler(-up, 0f, 0f) * Quaternion.Euler(0f, 0f, Range(rng, 60f, 90f));
            var foot = at + Vector3.up * 0.005f * s;
            float Outline(float th)
            {
                float t = Mathf.Cos(th), side = Mathf.Sin(th);
                float r = t > 0f ? Mathf.Lerp(0.42f, 1f, Mathf.Pow(t, 2.2f)) : Mathf.Lerp(0.42f, 0.08f, Mathf.Pow(-t, 0.6f));
                return r * (1f + 0.12f * side); // the ventral side straighter, the dorsal side bulging
            }
            BankShell(b, foot, rot, s, 7, 16, Outline,
                (rho, th) => 0.17f * Mathf.Pow(1f - rho * rho, 0.6f) * (1f - 0.3f * rho),
                (rho, th) => 0.17f * Mathf.Pow(1f - rho * rho, 0.6f) * (1f - 0.3f * rho),
                th => 0f,
                (rho, th, side) =>
                {
                    var c = (shell ?? BankMussel) * (0.9f + 0.14f * (Mathf.RoundToInt(rho * 7f) % 2)); // growth bands, one to a ring (finer would alias)
                    c = rho > 0.9f ? Color.Lerp(c, BankMusselEdge, (rho - 0.9f) * 8f) : c;
                    c.a = 0.11f; // glossy (MapFeature shader: horn light)
                    return c;
                });
            for (int k = rng.Next(2, 4); k > 0; k--) // byssus threads down to the bed
            {
                var from = foot + rot * new Vector3(0f, 0f, 0.25f * s);
                var to = from + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.45f * s;
                to.y = ground(to.x, to.z);
                AddLimb(b, from, to, 0.012f * s, 0.008f * s, BankByssus);
            }
        }

        // One valve on its own: convex side up (`outside`) or lying open, its smooth inside up
        static void BankLooseValve(Builder b, System.Random rng, Vector3 at, Quaternion rot, float s, Color inside, Color outer, float depth, bool outside)
        {
            float w = Range(rng, 0.55f, 0.85f), ph = Range(rng, 0f, 6.3f);
            float Outline(float th)
            {
                float t = Mathf.Cos(th);
                float r = t > 0f ? Mathf.Lerp(w, 1f, t) : Mathf.Lerp(w, 0.15f, Mathf.Pow(-t, 0.8f));
                return r * (1f + 0.08f * Mathf.Sin(th * 4f + ph));
            }
            if (outside)
                BankShell(b, at, rot, s, 8, 20, Outline, (rho, th) => depth * (1f - rho * rho) * 0.7f, null, th => 0f,
                          (rho, th, up) => outer * (0.88f + 0.16f * (Mathf.RoundToInt(rho * 8f) % 2)));
            else // the hollow inside, a rim of the outer shell round it
                BankShell(b, at + Vector3.up * depth * 0.4f * s, rot, s, 8, 20, Outline, (rho, th) => -depth * (1f - rho * rho) * 0.55f, null, th => 0f,
                          (rho, th, up) => rho > 0.86f ? outer : inside * (0.92f + 0.08f * rho));
        }

        // ---------- Foram bank ----------

        // The bank is the builder's own tests, heaped as they were:
        //   Nummulites     coins in a current-swept bank, stacked and split (the generic bank)
        //   Ammodiscus     coiled sand-grain tubes strewn over silty mud, threads of their nets out
        //   Globigerina    deep-sea ooze: a smooth white floor of fallen globular tests
        //   fusulinids     rice-grain beds of spindles lined up by the current, by species: Fusulina
        //                  small and plump, Schwagerina hawkinsi long, blunt rods, S. hessensis
        //                  inflated with pointed ends, S. crassitectoria stout and thick-walled,
        //                  S. guembeli slender needles
        static void FineForamBank(Builder b, System.Random rng, float size, BioworkLook look)
        {
            if (look.Is("ammodiscus_incertus")) ForamAmmodiscus(b, rng, size, look);
            else if (look.Is("globigerina_bulloides")) ForamOoze(b, rng, size, look);
            else if (look.Is("fusulina_cylindrica", "schwagerina_hawkinsi", "schwagerina_hessensis", "schwagerina_crassitectoria", "schwagerina_guembeli")) ForamFusulinids(b, rng, size, look);
            else ForamNummuliteBank(b, rng, size, look);
            SeaFinish(b, size); // spread over the tile, varied in colour, crevices and undersides darker
        }

        // A nummulite bank: hundreds of lens-shaped tests on pale carbonate sand
        static void ForamNummuliteBank(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.62f;
            float crest = Range(rng, 0f, Mathf.PI), ripple = crest + Mathf.PI * 0.5f + Range(rng, -0.3f, 0.3f);
            var along = new Vector2(Mathf.Sin(crest), Mathf.Cos(crest));
            var rip = new Vector2(Mathf.Sin(ripple), Mathf.Cos(ripple));
            float Bank(float x, float z) // a long bank, steeper on its lee side
            {
                var p = new Vector2(x, z);
                float across = Vector2.Dot(p, new Vector2(-along.y, along.x)), len = Vector2.Dot(p, along);
                float prof = across < 0f ? Mathf.Exp(-across * across / 0.032f) : Mathf.Exp(-across * across / 0.011f);
                return 0.15f * prof * BankBump(Mathf.Abs(len) / 0.55f);
            }
            float Ripples(float x, float z)
            {
                float t = Vector2.Dot(new Vector2(x, z), rip) * 26f + 1.2f * BankFbm(x * 4f, z * 4f, seed, 2);
                float k = t - Mathf.Floor(t);
                return 0.007f * (k < 0.7f ? k / 0.7f : (1f - k) / 0.3f); // asymmetric current ripples
            }
            float H0(float x, float z) => (Bank(x / size, z / size) + Ripples(x / size, z / size)) * size;
            float H(float x, float z) => Mathf.Max(0f, BankPatchY(x, z, R * size, seed, H0(x, z))); // (off the patch: on the tile's floor)
            BankGround(b, R * size, 84, H0, (x, z, h) =>
            {
                float bank = Mathf.Clamp01(Bank(x / size, z / size) / 0.05f);
                float t = Vector2.Dot(new Vector2(x, z) / size, rip) * 26f + 1.2f * BankFbm(x / size * 4f, z / size * 4f, seed, 2);
                float trough = 1f - Mathf.Abs((t - Mathf.Floor(t)) * 2f - 1f);
                var c = Color.Lerp(BankSand, BankSandDark, 0.35f * (1f - trough));
                c = Color.Lerp(c, BankNummulite, bank * 0.5f);
                return c * (0.9f + 0.18f * BankFbm(x / size * 40f, z / size * 40f, seed + 3, 3));
            }, seed);

            // the tests: crowded on the bank, fewer on the sand around; flat, tilted in stacks, or split
            float Density(Vector2 p) => 0.2f + 0.8f * Mathf.Clamp01(Bank(p.x, p.y) / 0.04f);
            int placed = 0;
            for (int tries = 0; tries < 2200 && placed < 190; tries++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt((float)rng.NextDouble()) * 0.5f;
                var p = new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * d;
                if (rng.NextDouble() > Density(p)) continue;
                placed++;
                var w = p * size;
                float s = Range(rng, 0.03f, 0.05f) * size * (rng.NextDouble() < 0.08 ? 1.5f : 1f);
                double kind = rng.NextDouble();
                if (kind < 0.12 && placed < 175) // a stack of fallen coins, leaning the same way (imbrication)
                {
                    float yaw = Mathf.Atan2(rip.x, rip.y) * Mathf.Rad2Deg + Range(rng, -20f, 20f), tilt = Range(rng, 18f, 35f);
                    var dir = Quaternion.Euler(0f, yaw, 0f) * Vector3.forward;
                    for (int k = 0; k < rng.Next(3, 6); k++)
                    {
                        var q = w + new Vector2(dir.x, dir.z) * k * s * 1.25f;
                        var at = new Vector3(q.x, H(q.x, q.y) + s * 0.25f, q.y);
                        BankNummulite_(b, rng, at, Quaternion.Euler(0f, yaw, 0f) * Quaternion.Euler(-tilt, 0f, 0f), s, false);
                        placed++;
                    }
                }
                else if (kind < 0.24) // split along its middle, the spiral of chambers face up
                    BankNummulite_(b, rng, new Vector3(w.x, H(w.x, w.y) + 0.002f * size, w.y), Quaternion.Euler(Range(rng, -5f, 5f), Range(rng, 0f, 360f), 0f), s, true);
                else if (kind < 0.26) // on its edge, half sunk in the sand
                    BankNummulite_(b, rng, new Vector3(w.x, H(w.x, w.y) + s * 0.55f, w.y), Quaternion.Euler(0f, Range(rng, 0f, 360f), 0f) * Quaternion.Euler(0f, 0f, Range(rng, 70f, 90f)), s, false);
                else
                {
                    // piled up on the crest: two or three deep, each lying askew on the ones under it
                    int deep = Bank(p.x, p.y) > 0.07f ? rng.Next(1, 4) : 1;
                    for (int k = 0; k < deep; k++)
                    {
                        var q = w + new Vector2(Range(rng, -0.5f, 0.5f), Range(rng, -0.5f, 0.5f)) * s * k;
                        BankNummulite_(b, rng, new Vector3(q.x, H(q.x, q.y) + s * (0.08f + 0.2f * k), q.y),
                                       Quaternion.Euler(Range(rng, -10f, 10f) * (1 + k), Range(rng, 0f, 360f), Range(rng, -10f, 10f) * (1 + k)), s * (1f - 0.1f * k), false);
                        if (k > 0) placed++;
                    }
                }
            }
            // the builder's own, big ones lying on the crest of the bank
            int copies = BankCopies(look, 12000, 5);
            for (int k = 0; k < copies; k++)
            {
                var p = along * Range(rng, -0.3f, 0.3f) * size + new Vector2(-along.y, along.x) * Range(rng, -0.06f, 0.06f) * size;
                BankCopy(b, look, new Vector3(p.x, H(p.x, p.y), p.y), Range(rng, 0.08f, 0.1f) * size, Range(rng, 0f, 360f), Range(rng, 0f, 25f));
            }
        }

        // Ammodiscus: its test a single undivided tube of cemented sand grains coiled flat like a
        // rope, strewn thick over silty mud, a few with the fine threads of their feeding nets spread
        static void ForamAmmodiscus(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.6f;
            var (light, dark) = BankTones(look, new Color(0.66f, 0.58f, 0.46f), new Color(0.46f, 0.40f, 0.32f));
            var H = BankFloor(b, size, R, 72, seed, (x, z) => 0.03f * BankBump(new Vector2(x, z).magnitude / 0.5f) + 0.006f * BankFbm(x * 16f, z * 16f, seed, 3), (x, z, h) =>
            {
                var c = Color.Lerp(new Color(0.46f, 0.46f, 0.40f), new Color(0.38f, 0.38f, 0.33f), BankFbm(x * 10f, z * 10f, seed + 1, 3));
                if (BankNoise(x * 160f, z * 160f, seed + 2) > 0.78f) c = Color.Lerp(c, light, 0.3f); // loose grains and broken tubes
                return c * (0.9f + 0.14f * BankFbm(x * 50f, z * 50f, seed + 3, 2));
            });
            int copies = BankCopies(look, 11000, 8), placed = 0;
            foreach (var p in Scatter(rng, 85, 0.45f * size, 0.06f * size, new List<Vector2>()))
            {
                var at = new Vector3(p.x, H(p.x, p.y), p.y);
                float s = Range(rng, 0.035f, 0.05f) * size, yaw = Range(rng, 0f, 360f);
                if (placed++ % 9 == 0 && copies-- > 0) { BankCopy(b, look, at, s * 1.6f, yaw, Range(rng, 0f, 10f)); continue; }
                BankCoiledTube(b, rng, at + Vector3.up * s * 0.12f, Quaternion.Euler(Range(rng, -8f, 8f), yaw, Range(rng, -8f, 8f)), s, Shade(rng, Color.Lerp(light, dark, 0.3f), 0.08f));
                if (rng.NextDouble() < 0.12) // the net: sticky threads out over the mud from the open end
                    for (int k = 0; k < 3; k++)
                    {
                        float a = yaw * Mathf.Deg2Rad + Range(rng, -1.2f, 1.2f);
                        var to = at + new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * Range(rng, 1.2f, 1.8f) * s;
                        to.y = H(to.x, to.z) + 0.001f * size;
                        AddLimb(b, at + Vector3.up * s * 0.2f, to, 0.0016f * size, 0.0008f * size, new Color(0.92f, 0.90f, 0.82f));
                    }
            }
        }

        // A flat coil of tube `s` across, its whorls widening outward, its open end at the last whorl
        static void BankCoiledTube(Builder b, System.Random rng, Vector3 at, Quaternion rot, float s, Color c)
        {
            float turns = Range(rng, 3f, 4.2f);
            var pts = new List<Vector3>();
            int n = Mathf.RoundToInt(turns * 7f);
            for (int k = 0; k <= n; k++)
            {
                float t = k / (float)n, a = t * turns * Mathf.PI * 2f, r = s * (0.12f + 0.38f * t);
                pts.Add(at + rot * new Vector3(Mathf.Sin(a) * r, 0f, Mathf.Cos(a) * r));
            }
            BankTube(b, pts, t => s * (0.04f + 0.06f * t), 6, c, BankBurrow * 2f);
        }

        // Globigerina ooze: the deep-ocean floor, smooth and white, made of the tests that rained down,
        // four swollen chambers each; a few dark manganese nodules
        static void ForamOoze(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.62f;
            var (light, dark) = BankTones(look, new Color(0.94f, 0.90f, 0.80f), new Color(0.80f, 0.74f, 0.62f));
            var ooze = new Color(0.90f, 0.88f, 0.80f);
            var H = BankFloor(b, size, R, 72, seed, (x, z) => 0.012f * BankBump(new Vector2(x, z).magnitude / 0.55f) + 0.008f * BankFbm(x * 5f, z * 5f, seed, 3), (x, z, h) =>
            {
                var c = Color.Lerp(ooze, new Color(0.82f, 0.80f, 0.72f), BankFbm(x * 8f, z * 8f, seed + 1, 3));
                if (BankNoise(x * 220f, z * 220f, seed + 2) > 0.66f) c = Color.Lerp(c, light, 0.7f); // tests too small to see one by one
                return c * (0.93f + 0.1f * BankFbm(x * 60f, z * 60f, seed + 3, 2));
            });
            int copies = BankCopies(look, 12000, 8);
            foreach (var p in Scatter(rng, 85, 0.48f * size, 0.04f * size, new List<Vector2>()))
            {
                var at = new Vector3(p.x, H(p.x, p.y), p.y);
                if (copies > 0 && rng.NextDouble() < 0.12) { copies--; BankCopy(b, look, at, Range(rng, 0.05f, 0.065f) * size, Range(rng, 0f, 360f)); continue; }
                BankGlobigerina(b, rng, at, Range(rng, 0.012f, 0.018f) * size, Shade(rng, light, 0.05f));
            }
            foreach (var p in Scatter(rng, 5, 0.45f * size, 0.1f * size, new List<Vector2>()))
                AddRock(b, rng, new Vector3(p.x, H(p.x, p.y), p.y), Range(rng, 0.015f, 0.025f) * size, new Color(0.18f, 0.15f, 0.13f));
        }

        // A Globigerina test: four round chambers in a low spiral, each bigger than the last
        static void BankGlobigerina(Builder b, System.Random rng, Vector3 at, float s, Color c)
        {
            float a = Range(rng, 0f, Mathf.PI * 2f);
            var o = at;
            for (int k = 0; k < 4; k++)
            {
                float r = s * (0.45f + 0.18f * k);
                var p = o + new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * r * 0.9f;
                AddBlob(b, rng, new Vector3(p.x, at.y + r * 0.8f, p.z), r, 0.95f, 0, c * (0.95f + 0.03f * k), true);
                a += 1.75f;
            }
        }

        // Fusulinids: beds of spindle-shaped tests lined up by the current, packed like rice
        static void ForamFusulinids(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.6f;
            // each species' spindle: length, length to width, how blunt its ends, its septal furrows
            float len = 0.05f, aspect = 2.3f, blunt = 0.55f, packing = 0.035f, align = 25f; int furrows = 5;
            Color light0 = new(0.84f, 0.76f, 0.60f), dark0 = new(0.56f, 0.48f, 0.36f);
            switch (look.Id)
            {
                case "schwagerina_hawkinsi": len = 0.08f; aspect = 3.3f; blunt = 0.2f; packing = 0.045f; align = 12f; furrows = 6; break;
                case "schwagerina_hessensis": len = 0.06f; aspect = 2f; blunt = 0.95f; packing = 0.04f; dark0 = new Color(0.46f, 0.38f, 0.28f); break;
                case "schwagerina_crassitectoria": len = 0.065f; aspect = 1.8f; blunt = 0.4f; packing = 0.045f; light0 = new Color(0.74f, 0.66f, 0.52f); break;
                case "schwagerina_guembeli": len = 0.05f; aspect = 3.8f; blunt = 0.65f; packing = 0.028f; align = 18f; furrows = 6; break;
            }
            var (light, dark) = BankTones(look, light0, dark0);
            float flow = Range(rng, 0f, 180f);
            var H = BankFloor(b, size, R, 64, seed, (x, z) => 0.03f * BankBump(new Vector2(x, z).magnitude / 0.5f) + 0.005f * BankFbm(x * 16f, z * 16f, seed, 3), (x, z, h) =>
            {
                var c = Color.Lerp(BankLimeMud, new Color(0.58f, 0.55f, 0.48f), BankFbm(x * 10f, z * 10f, seed + 1, 3));
                if (BankNoise(x * 180f, z * 180f, seed + 2) > 0.62f) c = Color.Lerp(c, light, 0.55f); // the bed below: grains on grains
                return c * (0.9f + 0.14f * BankFbm(x * 50f, z * 50f, seed + 3, 2));
            });
            int copies = BankCopies(look, 14000, 6), placed = 0;
            foreach (var p in Scatter(rng, 280, 0.47f * size, packing * size, new List<Vector2>()))
            {
                float l = len * size * Range(rng, 0.8f, 1.15f), yaw = flow + Range(rng, -align, align) + (rng.NextDouble() < 0.15 ? 90f : 0f);
                var at = new Vector3(p.x, H(p.x, p.y), p.y);
                if (placed++ % 40 == 7 && copies-- > 0) { BankCopy(b, look, at, l * 1.5f, yaw, 0f); continue; }
                var axis = Quaternion.Euler(Range(rng, -6f, 6f), yaw, 0f) * Vector3.forward;
                BankSpindle(b, rng, at + Vector3.up * l / aspect * 0.4f, axis, l, l / aspect * 0.5f, blunt, furrows, Shade(rng, light, 0.06f), dark);
            }
        }

        // A fusulinid test: a spindle `len` long and `r` thick about `axis`, coiled round it, its ends
        // pointed or (`blunt` toward 0) rounded off, its septal furrows lines along it
        static void BankSpindle(Builder b, System.Random rng, Vector3 at, Vector3 axis, float len, float r, float blunt, int furrows, Color c, Color line)
        {
            const int rings = 8;
            var u = Vector3.Cross(axis, Vector3.up).normalized;
            var v = Vector3.Cross(axis, u);
            int sides = furrows * 2;
            var idx = new int[rings + 1, sides];
            float twist = Range(rng, 0f, 6.3f);
            for (int k = 0; k <= rings; k++)
            {
                float t = k / (float)rings, profile = Mathf.Pow(Mathf.Max(0f, Mathf.Sin(Mathf.PI * t)), blunt);
                var center = at + axis * (t - 0.5f) * len;
                for (int i = 0; i < sides; i++)
                {
                    float a = Mathf.PI * 2f * i / sides + twist;
                    var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                    float rr = r * profile * (i % 2 == 0 ? 1f : 0.93f); // the furrows
                    var col = i % 2 == 0 ? c : Color.Lerp(c, line, 0.45f);
                    idx[k, i] = b.AddVertex(center + d * rr, (d + axis * (0.5f - t) * 0.6f).normalized, col * (0.85f + 0.15f * (0.5f + 0.5f * d.y)));
                }
            }
            for (int k = 0; k < rings; k++)
                for (int i = 0; i < sides; i++)
                {
                    int i1 = (i + 1) % sides;
                    var mid = at + axis * ((k + 0.5f) / rings - 0.5f) * len;
                    b.AddSharedTri(idx[k, i], idx[k + 1, i], idx[k + 1, i1], mid);
                    b.AddSharedTri(idx[k, i], idx[k + 1, i1], idx[k, i1], mid);
                }
        }

        // A Nummulites test: a lens, both faces gently convex round a central boss, with sinuous septal
        // filaments curving out from the middle; split open, the flat inner face shows its spiral of
        // whorls and chambers
        static void BankNummulite_(Builder b, System.Random rng, Vector3 at, Quaternion rot, float s, bool split)
        {
            float ph = Range(rng, 0f, 6.3f);
            float Lens(float rho, float th) => 0.12f * (1f - rho * rho) + 0.025f * Mathf.Exp(-rho * rho * 30f); // thin, with a sharp rim
            Color Face(float rho, float th, bool up)
            {
                // septal filaments: radial lines bending as they go out
                float f = Mathf.Abs(Mathf.Sin((th + 0.9f * rho * rho + ph) * 14f));
                var c = Color.Lerp(BankNummulite, BankNummLine, Mathf.Pow(1f - f, 6f) * 0.7f * Mathf.Clamp01(rho * 3f));
                return c * (0.94f + 0.08f * Hash01(new Vector3(rho, th, ph)));
            }
            Color Spiral(float rho, float th, bool up)
            {
                // the equatorial section: whorls coiling out (spacing ~ 1/6 of the radius), cut by septa
                float turn = (th + Mathf.PI) / (Mathf.PI * 2f);
                float whorl = rho * 6f - turn, k = whorl - Mathf.Floor(whorl);
                float septa = Mathf.Abs(Mathf.Sin((th + ph) * (10f + rho * 18f)));
                var c = BankNummulite;
                if (k < 0.16f || septa < 0.12f) c = BankNummLine;
                return rho > 0.94f ? BankNummLine : c;
            }
            float Out(float th) => 1f;
            if (split) BankShell(b, at, rot, s, 9, 28, Out, (rho, th) => 0f, (rho, th) => Lens(rho, th), th => 0f, Spiral);
            else BankShell(b, at, rot, s, 4, 16, Out, Lens, Lens, th => 0f, Face);
        }

        // ---------- Brachiopod bank ----------

        // The bed is the builder's own shells, lying as they lived:
        //   mixed          a Palaeozoic shell bed of all kinds (the generic bank)
        //   lingulids      upright in burrows: Lingula's slits on a rippled tidal flat, Lingulella
        //                  in Cambrian mud with many dead shells lying
        //   spiriferids    winged shells crowding the mud: Mucrospirifer's long points on Hamilton
        //                  shale, Eospirifer short-winged and finely ribbed
        //   Platystrophia  plump, coarse-ribbed shells in Cincinnatian hash with bryozoan twigs
        //   Pentamerus     packed upright, beaks sunk in the mud, a pavement of smooth ovals
        //   productids     Gigantoproductus' huge convex shells lying dense among their broken
        //                  valves; Leptodus' leaf plates cemented over a Permian reef
        //   Rafinesquina   a pavement of flat D-shaped shells, convex side up
        // How much higher every brachiopod bank is heaped in its middle, how much denser its shells
        // lie and how much bigger they grow than each bank below asks: a bank is generations of
        // shells grown on the dead, a mound standing out of the seabed, not a scatter over it
        const float BrachMound = 3.5f, BrachDense = 1.7f, BrachGrow = 1.3f;

        static void FineBrachiopodBank(Builder b, System.Random rng, float size, BioworkLook look)
        {
            if (look.Is("Lingulid brachiopod")) BrachLingulids(b, rng, size, look);
            else if (look.Is("Pentamerid brachiopod")) BrachPentamerus(b, rng, size, look);
            else if (look.Is("leptodus_americanus")) BrachLeptodusReef(b, rng, size, look);
            else if (look.Is("Spiriferid brachiopod", "Productid brachiopod", "Strophomenid brachiopod", "Orthide brachiopod")) BrachShellBed(b, rng, size, look);
            else BrachMixedBed(b, rng, size, look);
            SeaFinish(b, size); // spread over the tile, varied in colour, crevices and undersides darker
        }

        // A Palaeozoic shell bed of all kinds, on grey lime mud: shells lying in clusters where the
        // current left them, loose valves and shell hash between, bryozoan fronds
        static void BrachMixedBed(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.6f;
            float H0(float x, float z) => (0.035f * BrachMound * BankBump(new Vector2(x, z).magnitude / size / 0.52f) + 0.008f * BankFbm(x / size * 9f, z / size * 9f, seed, 3)) * size;
            float H(float x, float z) => Mathf.Max(0f, BankPatchY(x, z, R * size, seed, H0(x, z))); // (off the patch: on the tile's floor)
            BankGround(b, R * size, 64, H0, (x, z, h) =>
            {
                float hash = BankNoise(x / size * 260f, z / size * 260f, seed + 2);
                var c = Color.Lerp(BankLimeMud, BankBrachIn, hash > 0.8f ? 0.3f : 0f); // flecks of shell hash in the mud
                return c * (0.86f + 0.22f * BankFbm(x / size * 25f, z / size * 25f, seed + 4, 3));
            }, seed);
            var taken = new List<Vector2>();
            // a few clusters, where most of the shells lie
            var heaps = Scatter(rng, 6, 0.36f * size, 0.18f * size, new List<Vector2>());
            Vector2 Spot()
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var dir = new Vector2(Mathf.Sin(a), Mathf.Cos(a));
                if (heaps.Count > 0 && rng.NextDouble() < 0.75) return heaps[rng.Next(heaps.Count)] + dir * Mathf.Sqrt((float)rng.NextDouble()) * 0.1f * size;
                return dir * Mathf.Sqrt((float)rng.NextDouble()) * 0.46f * size;
            }
            void Place(int count, float gap, Action<Vector3, float> make)
            {
                count = Mathf.CeilToInt(count * BrachDense); gap /= Mathf.Sqrt(BrachDense);
                for (int tries = 0, made = 0; tries < count * 10 && made < count; tries++)
                {
                    var p = Spot();
                    if (p.magnitude > 0.48f * size || taken.Exists(q => (q - p).sqrMagnitude < gap * gap * 0.72f * size * size)) continue;
                    taken.Add(p); made++;
                    make(new Vector3(p.x, H(p.x, p.y), p.y), Range(rng, 0f, 360f));
                }
            }
            float D(float s) => BrachDetail(s, size);
            float Grow(float s) => s * BrachGrow;
            Place(14, 0.1f, (at, yaw) => { float s = Grow(Range(rng, 0.055f, 0.08f) * size); BankSpiriferid(b, rng, at, yaw, s, detail: D(s)); });
            Place(9, 0.1f, (at, yaw) => { float s = Grow(Range(rng, 0.055f, 0.075f) * size); BankStrophomenid(b, rng, at, yaw, s, detail: D(s)); });
            Place(6, 0.12f, (at, yaw) => { float s = Grow(Range(rng, 0.06f, 0.08f) * size); BankProductid(b, rng, at, yaw, s, detail: D(s)); });
            Place(22, 0.05f, (at, yaw) => { float s = Grow(Range(rng, 0.03f, 0.042f) * size); BankRhynchonellid(b, rng, at, yaw, s, detail: D(s)); });
            Place(22, 0.05f, (at, yaw) => BrachLoose(b, rng, at, yaw, Range(rng, 0.035f, 0.055f) * size, rng.Next(4), BankBrachTan, BankBrachBrown));
            BrachHash(b, rng, size, H, 150, taken, BankBrachTan, BankBrachBrown);
            // bryozoans: lace-like fenestellid fans (branches joined by crossbars) and branching twigs
            Place(6, 0.09f, (at, yaw) =>
            {
                if (rng.NextDouble() < 0.6) BankFenestellid(b, rng, at, yaw, Range(rng, 0.05f, 0.08f) * size);
                else BankRamose(b, rng, at, Range(rng, 0.04f, 0.06f) * size);
            });
        }

        // Shell hash: broken bits of valves strewn over the bed, thickest round its shells
        static void BrachHash(Builder b, System.Random rng, float size, Func<float, float, float> H, int count, List<Vector2> near, Color light, Color dark)
        {
            for (int k = 0; k < count; k++)
            {
                Vector2 p;
                if (near.Count > 0 && rng.NextDouble() < 0.55)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f);
                    p = near[rng.Next(near.Count)] + new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * Range(rng, 0.03f, 0.07f) * size;
                }
                else { float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt((float)rng.NextDouble()) * 0.5f * size; p = new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * d; }
                float s = Range(rng, 0.008f, 0.02f) * size;
                SeaShellChip(b, rng, new Vector3(p.x, H(p.x, p.y) + 0.15f * s, p.y), s, Color.Lerp(light, BankBrachIn, 0.3f), dark);
            }
        }

        // How finely a brachiopod `s` long is drawn (SeaBrachiopod's detail): the big ones finest
        static float BrachDetail(float s, float size) => Mathf.Clamp01((s / size - 0.025f) / 0.06f);

        // A brachiopod lying closed on the mud, its lower valve half sunk in it
        static void BrachLying(Builder b, System.Random rng, Vector3 at, float yaw, float s, BrachForm f, float detail, float tilt = 6f)
        {
            var rot = Quaternion.Euler(0f, yaw, 0f) * Quaternion.Euler(Range(rng, -tilt, tilt), 0f, Range(rng, -tilt, tilt));
            float sink = rng.NextDouble() < 0.4 ? Range(rng, 0.06f, 0.16f) : 0f; // some half buried, nested into the mud
            SeaBrachiopod(b, rng, at + Vector3.up * ((Mathf.Max(f.Bottom, 0f) * 0.5f - sink) * s + 0.004f * s), rot, s, f, detail);
        }

        // A lone valve of one of the bed's kinds (0 spiriferid, 1 strophomenid, 2 rhynchonellid, 3
        // productid), its outside or (often) its pale inside up
        static void BrachLoose(Builder b, System.Random rng, Vector3 at, float yaw, float s, int kind, Color light, Color dark)
        {
            var f = kind switch
            {
                0 => SpiriferForm(rng, Range(rng, 0.9f, 1.3f), 0, light, dark),
                1 => StrophomenidForm(rng, light, dark),
                2 => RhynchonellidForm(rng, false, light, dark),
                _ => ProductidForm(rng, light, dark),
            };
            f.Beak = 0f;
            var pose = rng.NextDouble() < 0.5 ? BrachPose.ValveInside : BrachPose.ValveUp;
            var rot = Quaternion.Euler(0f, yaw, 0f) * Quaternion.Euler(Range(rng, -5f, 5f), 0f, Range(rng, -5f, 5f));
            SeaBrachiopod(b, rng, at + Vector3.up * 0.01f * s, rot, s, f, 0.25f, pose);
        }

        static BrachForm SpiriferForm(System.Random rng, float wing, int ribs, Color light, Color dark)
        {
            bool mucronate = wing > 1.5f; // Mucrospirifer: the hinge drawn out into long points, the fold smooth
            return new BrachForm
            {
                Hinge = wing * 0.95f, Width = Range(rng, 0.68f, 0.8f), Waist = mucronate ? 0.4f : 0.32f, Wing = mucronate ? 3.2f : 1.6f,
                Top = Range(rng, 0.2f, 0.26f), Bottom = Range(rng, 0.24f, 0.3f), Peak = 0.32f, Umbo = 0.6f, Round = 0.7f,
                Ribs = ribs > 0 ? ribs : rng.Next(16, 24), RibDepth = 0.024f, Fold = 0.07f, FoldWidth = 0.17f, SmoothFold = mucronate,
                Plica = 0.08f, Zigzag = 0.025f, Growth = 3, GrowthStep = 0.01f, Beak = 0.12f, Light = light, Dark = dark,
            };
        }

        static BrachForm StrophomenidForm(System.Random rng, Color light, Color dark)
        {
            float wide = Range(rng, 1.15f, 1.35f);
            return new BrachForm
            {
                Hinge = wide, Width = wide * 0.98f, Waist = 0.06f, Wing = 1f, Top = Range(rng, 0.08f, 0.11f), Bottom = -0.04f,
                Peak = 0.3f, Umbo = 0.45f, Round = 0.9f, Ribs = rng.Next(18, 23), Sharp = true, RibDepth = 0.006f,
                Growth = 4, GrowthStep = 0.006f, Rugae = 0.006f, Beak = 0.03f, Light = light, Dark = dark,
            };
        }

        static BrachForm ProductidForm(System.Random rng, Color light, Color dark, bool giant = false) => new()
        {
            Hinge = giant ? Range(rng, 1.1f, 1.25f) : 0.95f, Width = giant ? Range(rng, 1.0f, 1.12f) : 0.88f, Waist = 0.2f, Wing = 1.6f,
            Top = giant ? Range(rng, 0.42f, 0.52f) : 0.42f, Bottom = -0.12f, Peak = 0.26f, Umbo = 0.8f, Round = 0.45f,
            Ribs = giant ? rng.Next(26, 32) : rng.Next(16, 22), RibDepth = giant ? 0.014f : 0.02f, Growth = 3, GrowthStep = 0.012f,
            Rugae = 0.02f, Beak = 0.12f, Light = light, Dark = dark,
        };

        static BrachForm RhynchonellidForm(System.Random rng, bool orthide, Color light, Color dark) => orthide
            ? new BrachForm // Platystrophia: wide on a straight hinge, plump, coarse angular ribs, a high fold
            {
                Hinge = Range(rng, 1.05f, 1.2f), Width = 1f, Waist = 0.22f, Wing = 1.4f, Top = 0.34f, Bottom = 0.32f, Peak = 0.42f, Umbo = 0.55f,
                Round = 0.55f, Ribs = rng.Next(14, 18), Sharp = true, RibDepth = 0.045f, Fold = 0.14f, FoldWidth = 0.2f, Plica = 0.15f,
                Zigzag = 0.06f, Growth = 2, GrowthStep = 0.01f, Beak = 0.1f, Light = light, Dark = dark,
            }
            : new BrachForm // small, plump, triangular, a pointed beak, sharp ribs zig-zagging at the margin
            {
                Hinge = 0.14f, Width = Range(rng, 0.78f, 0.9f), Waist = 0.58f, Wing = 2.2f, Top = 0.36f, Bottom = 0.3f, Peak = 0.45f, Umbo = 0.45f,
                Round = 0.6f, Ribs = rng.Next(10, 14), Sharp = true, RibDepth = 0.038f, Fold = 0.12f, FoldWidth = 0.24f, Plica = 0.2f,
                Zigzag = 0.06f, Growth = 1, GrowthStep = 0.012f, Beak = 0.14f, Light = light, Dark = dark,
            };

        // Spiriferids (Mucrospirifer and kin): very wide along the straight hinge, drawn out into
        // pointed wings, strong radial ribs, a raised fold down the middle of the dorsal valve and a
        // matching sulcus in the ventral, so the front margin bows up
        static void BankSpiriferid(Builder b, System.Random rng, Vector3 at, float yaw, float s, float wing = 0f, int ribs = 0, Color? tan = null, Color? brown = null, float detail = 1f)
        {
            if (wing <= 0f) wing = Range(rng, 0.9f, 1.35f);
            BrachLying(b, rng, at, yaw, s, SpiriferForm(rng, wing, ribs, tan ?? BankBrachTan, brown ?? BankBrachBrown), detail);
        }

        // Strophomenids (Rafinesquina, Strophomena): semicircular, almost flat, the dorsal valve gently
        // concave in the convex ventral one, very fine radial ribs and wrinkles by the hinge
        static void BankStrophomenid(Builder b, System.Random rng, Vector3 at, float yaw, float s, Color? tan = null, Color? brown = null, float detail = 1f)
        {
            var f = StrophomenidForm(rng, tan ?? BankBrachTan, brown ?? BankBrachBrown);
            if (rng.NextDouble() < 0.25) // a lone ventral valve lying open: muscle scars in its middle
                SeaBrachiopod(b, rng, at + Vector3.up * 0.01f * s, Quaternion.Euler(0f, yaw, 0f), s, f, detail, BrachPose.ValveInside);
            else BrachLying(b, rng, at, yaw, s, f, detail, 3f);
        }

        // Productids: the ventral valve deeply convex, lying convex side up on the mud, the concave
        // dorsal valve set in it; ears at the hinge wrinkled, ribs, and long hollow spines out over the bottom
        static void BankProductid(Builder b, System.Random rng, Vector3 at, float yaw, float s, Color? tan = null, Color? brown = null, int spines = -1, float detail = 1f)
        {
            Color light = tan ?? BankBrachTan;
            var f = ProductidForm(rng, light, brown ?? BankBrachBrown, spines == 0);
            var rot = Quaternion.Euler(0f, yaw, 0f) * Quaternion.Euler(Range(rng, -5f, 5f), 0f, Range(rng, -5f, 5f));
            var mid = at + Vector3.up * 0.01f * s;
            SeaBrachiopod(b, rng, mid, rot, s, f, detail);
            for (int k = spines >= 0 ? spines : rng.Next(8, 13); k > 0; k--) // spines: from the ears and the flanks of the ventral valve
            {
                float side = rng.NextDouble() < 0.5 ? -1f : 1f, z = Range(rng, 0.05f, 0.7f);
                var o = mid + rot * new Vector3(side * f.Width * Range(rng, 0.75f, 0.95f) * (z < 0.2f ? f.Hinge / f.Width : 1f), f.Top * 0.25f, z - 0.5f) * s;
                var dir = (rot * new Vector3(side, Range(rng, -0.35f, 0.05f), Range(rng, -0.4f, 0.4f))).normalized;
                AddLimb(b, o, o + dir * Range(rng, 0.45f, 0.8f) * s, 0.02f * s, 0.005f * s, light * 0.95f);
            }
        }

        // Rhynchonellids: small, plump and triangular, the beak pointed, a few strong sharp ribs that
        // meet in a zig-zag commissure lifted into a high fold at the front
        static void BankRhynchonellid(Builder b, System.Random rng, Vector3 at, float yaw, float s, bool orthide = false, Color? tan = null, Color? brown = null, float detail = 1f)
        {
            BrachLying(b, rng, at, yaw, s, RhynchonellidForm(rng, orthide, tan ?? BankBrachTan, brown ?? BankBrachBrown), detail, 14f);
        }

        // A bed of one kind of brachiopod, the builder's own among its procedural shells, on the floor it
        // lived on: spiriferids (Mucrospirifer on dark Hamilton shale, Eospirifer on Silurian lime
        // mud), Gigantoproductus (huge, spineless, crowded on pale Carboniferous lime mud among their
        // broken valves), Platystrophia and Rafinesquina (Cincinnatian shell hash with bryozoan twigs)
        static void BrachShellBed(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.6f;
            bool mucro = look.Is("mucrospirifer_mucronatus"), giant = look.Is("Productid brachiopod"), flat = look.Is("Strophomenid brachiopod"), orthide = look.Is("Orthide brachiopod");
            bool spirifer = !giant && !flat && !orthide;
            var (light, dark) = BankTones(look, BankBrachTan, BankBrachBrown);
            Color floorA = mucro ? new Color(0.30f, 0.30f, 0.30f) : giant ? new Color(0.66f, 0.62f, 0.54f) : spirifer ? BankLimeMud : new Color(0.44f, 0.46f, 0.48f);
            Color floorB = mucro ? new Color(0.22f, 0.22f, 0.23f) : giant ? new Color(0.56f, 0.52f, 0.46f) : spirifer ? BankLimeMud * 0.85f : new Color(0.36f, 0.38f, 0.40f);
            var H = BankFloor(b, size, R, 64, seed, (x, z) => 0.035f * BrachMound * BankBump(new Vector2(x, z).magnitude / 0.52f) + 0.007f * BankFbm(x * 9f, z * 9f, seed, 3), (x, z, h) =>
            {
                var c = Color.Lerp(floorA, floorB, BankFbm(x * 10f, z * 10f, seed + 1, 3));
                float hash = BankNoise(x * 220f, z * 220f, seed + 2);
                if (hash > (flat || orthide ? 0.62f : 0.8f)) c = Color.Lerp(c, BankBrachIn, 0.35f); // shell hash
                return c * (0.88f + 0.2f * BankFbm(x * 25f, z * 25f, seed + 4, 3));
            });
            int count = Mathf.CeilToInt((giant ? 18 : flat ? 36 : orthide ? 40 : 32) * BrachDense);
            float gap = (giant ? 0.19f : flat ? 0.075f : orthide ? 0.075f : 0.1f) * BrachGrow / Mathf.Sqrt(BrachDense);
            float sMin = (giant ? 0.085f : flat ? 0.055f : orthide ? 0.042f : 0.055f) * BrachGrow, sMax = (giant ? 0.12f : flat ? 0.075f : orthide ? 0.055f : 0.08f) * BrachGrow;
            int copies = BankCopies(look, 22000, 8);
            var taken = new List<Vector2>();
            foreach (var p in Scatter(rng, count, 0.47f * size, gap * 0.85f * size, taken))
            {
                taken.Add(p);
                var at = new Vector3(p.x, H(p.x, p.y) + (flat ? (taken.Count % 3) * 0.002f * size : 0f), p.y);
                float s = Range(rng, sMin, sMax) * size, yaw = Range(rng, 0f, 360f);
                if (copies > 0 && rng.NextDouble() < (giant ? 0.3 : 0.14)) { copies--; BankCopy(b, look, at - Vector3.up * 0.003f * size, s * (mucro ? 3f : 2.2f), yaw, Range(rng, 0f, 8f)); continue; }
                float detail = BrachDetail(s, size);
                if (giant) BankProductid(b, rng, at, yaw, s, light, dark, 0, detail);
                else if (flat) BankStrophomenid(b, rng, at, yaw, s, light, dark, detail);
                else if (orthide) BankRhynchonellid(b, rng, at, yaw, s, true, light, dark, detail);
                else BankSpiriferid(b, rng, at, yaw, s, mucro ? Range(rng, 1.7f, 2f) : Range(rng, 0.75f, 0.95f), mucro ? rng.Next(14, 18) : rng.Next(24, 30), light, dark, detail);
            }
            int kind = giant ? 3 : flat ? 1 : orthide ? 2 : 0;
            foreach (var p in Scatter(rng, Mathf.CeilToInt((giant ? 16 : 20) * BrachDense), 0.5f * size, 0.05f * size, taken)) // loose valves, many lying open
                BrachLoose(b, rng, new Vector3(p.x, H(p.x, p.y), p.y), Range(rng, 0f, 360f), Range(rng, sMin, sMax) * size * 0.85f, kind, light, dark);
            BrachHash(b, rng, size, H, giant ? 160 : 120, taken, light, dark);
            if (flat || orthide) // Cincinnatian bryozoans: branching twigs broken off
                foreach (var p in Scatter(rng, 6, 0.46f * size, 0.1f * size, taken))
                    BankRamose(b, rng, new Vector3(p.x, H(p.x, p.y), p.y), Range(rng, 0.04f, 0.06f) * size);
        }

        // Lingulids, upright in their burrows: only the slit at the top shows, the front edge of the
        // tongue-shaped shell in some; Lingula on a rippled tidal flat, Lingulella in Cambrian mud,
        // where many dead shells lie
        static void BrachLingulids(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.6f;
            bool cambrian = look.Is("lingulella_chengjiangensis");
            var (light, dark) = BankTones(look, cambrian ? new Color(0.55f, 0.42f, 0.30f) : new Color(0.46f, 0.54f, 0.38f), cambrian ? new Color(0.35f, 0.26f, 0.20f) : new Color(0.28f, 0.34f, 0.22f));
            Color floorA = cambrian ? new Color(0.38f, 0.38f, 0.32f) : new Color(0.72f, 0.68f, 0.58f), floorB = cambrian ? new Color(0.30f, 0.30f, 0.26f) : new Color(0.62f, 0.58f, 0.50f);
            float ripAng = Range(rng, 0f, Mathf.PI);
            var rip = new Vector2(Mathf.Sin(ripAng), Mathf.Cos(ripAng));
            var H = BankFloor(b, size, R, 80, seed, (x, z) =>
                0.012f * BankBump(new Vector2(x, z).magnitude / 0.52f) + (cambrian ? 0.005f * BankFbm(x * 14f, z * 14f, seed, 3)
                      : 0.0025f * Mathf.Sin((Vector2.Dot(new Vector2(x, z), rip) * 24f + BankFbm(x * 4f, z * 4f, seed, 2)) * Mathf.PI * 2f)), // ripple marks
                (x, z, h) => Color.Lerp(floorA, floorB, BankFbm(x * 10f, z * 10f, seed + 1, 3)) * (0.9f + 0.14f * BankFbm(x * 50f, z * 50f, seed + 3, 2)));
            var horn = cambrian ? new Color(0.62f, 0.48f, 0.32f) : new Color(0.50f, 0.62f, 0.40f); // brown phosphate; Lingula's green horn
            var form = new ClamForm { Width = 0.3f, Swell = 0.14f, Outer = Color.Lerp(light, horn, 0.6f), Gloss = 1f };
            int copies = BankCopies(look, 20000, 6);
            var burrows = Scatter(rng, Mathf.CeilToInt((cambrian ? 40 : 55) * BrachDense), 0.44f * size, 0.055f * size / Mathf.Sqrt(BrachDense), new List<Vector2>());
            foreach (var p in burrows)
            {
                float yaw = Range(rng, 0f, 360f), s = Range(rng, 0.05f, 0.065f) * size * (cambrian ? 0.8f : 1f) * BrachGrow;
                var at = new Vector3(p.x, H(p.x, p.y), p.y);
                // the slit: three openings in a row, where the setae part to let water in and out
                var along = Quaternion.Euler(0f, yaw + 90f, 0f) * Vector3.forward;
                for (int k = -1; k <= 1; k++)
                {
                    var q = at + along * k * s * 0.22f;
                    BankSpot(b, new Vector3(q.x, H(q.x, q.z), q.z), Vector3.up, s * 0.13f, BankBurrow, floorA);
                }
                double kind = rng.NextDouble();
                if (kind < 0.16 && copies-- > 0) // the builder pulled up out of its burrow
                    BankCopy(b, look, at - Vector3.up * 0.004f * size, s * 2.6f, yaw, Range(rng, 0f, 10f));
                else if (kind < 0.8) // the front edge of the shell out of the slit, leaning with the current
                    BankClam(b, rng, at - Vector3.up * s * 0.5f, Quaternion.Euler(0f, yaw, 0f) * Quaternion.LookRotation(new Vector3(0f, 1f, 0.8f), Vector3.forward), s, form, 4, 14);
            }
            foreach (var p in Scatter(rng, cambrian ? 34 : 10, 0.5f * size, 0.04f * size, burrows)) // dead shells, lying flat
                BankClam(b, rng, new Vector3(p.x, H(p.x, p.y) + 0.004f * size, p.y), Quaternion.Euler(Range(rng, -6f, 6f), Range(rng, 0f, 360f), Range(rng, -6f, 6f)), Range(rng, 0.035f, 0.05f) * size, form, 4, 14);
        }

        // Pentamerus banks: smooth, oval shells packed so tight that they stood upright, beaks sunk in
        // the mud, a pavement of their fronts
        static void BrachPentamerus(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.6f;
            var (light, dark) = BankTones(look, new Color(0.76f, 0.70f, 0.58f), new Color(0.52f, 0.46f, 0.38f));
            var H = BankFloor(b, size, R, 64, seed, (x, z) => 0.04f * BrachMound * BankBump(new Vector2(x, z).magnitude / 0.5f) + 0.004f * BankFbm(x * 12f, z * 12f, seed, 3),
                (x, z, h) => Color.Lerp(BankLimeMud, dark, 0.35f * BankFbm(x * 12f, z * 12f, seed + 1, 3)) * (0.88f + 0.18f * BankFbm(x * 50f, z * 50f, seed + 3, 2)));
            var form = new ClamForm { Width = 0.42f, Swell = 0.3f, Outer = light };
            int copies = BankCopies(look, 12000, 6);
            float lean = Range(rng, 0f, 360f);
            foreach (var p in Scatter(rng, Mathf.CeilToInt(190 * BrachDense), 0.44f * size, 0.032f * size * BrachGrow / Mathf.Sqrt(BrachDense), new List<Vector2>()))
            {
                var at = new Vector3(p.x, H(p.x, p.y), p.y);
                float s = Range(rng, 0.04f, 0.052f) * size * BrachGrow, yaw = lean + Range(rng, -25f, 25f);
                if (copies > 0 && rng.NextDouble() < 0.04) { copies--; BankCopy(b, look, at - Vector3.up * 0.01f * size, s * 1.6f, yaw, Range(rng, 60f, 80f)); continue; }
                var up = (Vector3.up + Quaternion.Euler(0f, yaw, 0f) * Vector3.forward * Range(rng, 0.1f, 0.35f)).normalized; // all leaning a little the same way
                BankClam(b, rng, at - Vector3.up * s * 0.45f, Quaternion.LookRotation(up, Quaternion.Euler(0f, yaw + 90f, 0f) * Vector3.forward), s, form, 4, 14);
            }
        }

        // Leptodus on a Permian reef: its flat, leaf-shaped lower valves cemented over the reef rock
        // like oysters, their comb-like ridges up, among sponges and rubble
        static void BrachLeptodusReef(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.6f;
            var (light, dark) = BankTones(look, new Color(0.78f, 0.68f, 0.52f), new Color(0.50f, 0.42f, 0.32f));
            var rock = new Color(0.60f, 0.56f, 0.50f);
            var H = BankFloor(b, size, R, 64, seed, (x, z) => 0.03f * BrachMound * BankBump(new Vector2(x, z).magnitude / 0.5f) + 0.008f * BankFbm(x * 12f, z * 12f, seed, 3),
                (x, z, h) => Color.Lerp(rock, BankSandDark, 0.4f * BankFbm(x * 10f, z * 10f, seed + 1, 3)) * (0.88f + 0.18f * BankFbm(x * 50f, z * 50f, seed + 3, 2)));
            int copies = BankCopies(look, 26000, 4);
            var heads = Scatter(rng, Mathf.CeilToInt(5 * BrachDense), 0.34f * size, 0.2f * size / Mathf.Sqrt(BrachDense), new List<Vector2>());
            foreach (var p in heads)
            {
                float r = Range(rng, 0.08f, 0.11f) * size * BrachGrow;
                var surf = BankHead(b, rng, new Vector3(p.x, H(p.x, p.y) - 0.01f * size, p.y), r, r * Range(rng, 0.45f, 0.6f) * BrachMound * 0.5f, rock, rock * 0.65f);
                for (int k = 0; k < 8; k++)
                {
                    var (q, n) = surf(Range(rng, 0.15f, 0.85f), Range(rng, -Mathf.PI, Mathf.PI));
                    BankLeptodus(b, rng, q + n * 0.002f * size, Quaternion.FromToRotation(Vector3.up, n) * Quaternion.Euler(0f, Range(rng, 0f, 360f), 0f), Range(rng, 0.035f, 0.05f) * size, light, dark);
                }
                if (copies-- > 0) { var (top, _) = surf(0f, 0f); BankCopy(b, look, top - Vector3.up * 0.004f * size, 0.13f * size, Range(rng, 0f, 360f)); }
            }
            foreach (var p in Scatter(rng, Mathf.CeilToInt(26 * BrachDense), 0.48f * size, 0.06f * size / Mathf.Sqrt(BrachDense), heads))
                BankLeptodus(b, rng, new Vector3(p.x, H(p.x, p.y) + 0.002f * size, p.y), Quaternion.Euler(Range(rng, -10f, 10f), Range(rng, 0f, 360f), Range(rng, -10f, 10f)), Range(rng, 0.035f, 0.05f) * size, light, dark);
        }

        // A Leptodus: a flat, leaf-shaped valve, divided by a median ridge and comb-like ridges off it
        static void BankLeptodus(Builder b, System.Random rng, Vector3 at, Quaternion rot, float s, Color light, Color dark)
        {
            float teeth = Range(rng, 5f, 6.5f);
            float Outline(float th) => 1f / Mathf.Sqrt(Mathf.Pow(Mathf.Sin(th) / 0.38f, 2f) + Mathf.Pow(Mathf.Cos(th), 2f));
            float Ridge(float rho, float th)
            {
                float along = Mathf.Cos(th) * rho * Outline(th), across = Mathf.Sin(th) * rho * Outline(th);
                return Mathf.Max(Mathf.Exp(-across * across * 300f), Mathf.Pow(Mathf.Abs(Mathf.Sin(along * teeth * Mathf.PI)), 6f));
            }
            BankShell(b, at, rot, s, 6, 22, Outline, (rho, th) => 0.05f * (1f - rho * rho) + 0.04f * Ridge(rho, th) * (1f - rho * rho), null, th => 0f,
                      (rho, th, up) => Color.Lerp(dark * 0.7f, light, Ridge(rho, th)));
        }

        // A fenestellid bryozoan fan: a net of fine branches spreading from a base, joined at regular
        // spaces by crossbars, leaving rows of windows; lying broken on the bottom or still standing
        static void BankFenestellid(Builder b, System.Random rng, Vector3 at, float yaw, float s)
        {
            bool standing = rng.NextDouble() < 0.5;
            var rot = Quaternion.Euler(0f, yaw, 0f) * Quaternion.Euler(standing ? Range(rng, -15f, 15f) : -80f, 0f, 0f);
            int branches = rng.Next(6, 9), rows = 5;
            float spread = Range(rng, 0.9f, 1.3f);
            Vector3 P(int i, float t)
            {
                float a = (i / (branches - 1f) - 0.5f) * spread;
                var local = new Vector3(Mathf.Sin(a) * t, Mathf.Cos(a) * t, 0.06f * Mathf.Sin(t * 3f + i) * t);
                return at + Vector3.up * (standing ? 0f : 0.004f * s / s * s) + rot * local * s;
            }
            var col = Shade(rng, BankBryozoan, 0.06f);
            for (int i = 0; i < branches; i++)
                for (int k = 0; k < rows; k++)
                    BankStrut(b, P(i, (k + 0.15f) / rows), P(i, (k + 1.15f) / rows), 0.012f * s, col);
            for (int i = 0; i < branches - 1; i++)
                for (int k = 1; k < rows; k++)
                    BankStrut(b, P(i, (k + 0.15f + 0.5f * (i % 2)) / rows), P(i + 1, (k + 0.15f + 0.5f * (i % 2)) / rows), 0.007f * s, col * 0.95f);
        }

        // A thin, four-sided rod from a to c (a bryozoan's branch)
        static void BankStrut(Builder b, Vector3 a, Vector3 c, float r, Color col)
        {
            var axis = (c - a).normalized;
            var u = Vector3.Cross(axis, Mathf.Abs(axis.y) < 0.99f ? Vector3.up : Vector3.right).normalized * r;
            var v = Vector3.Cross(axis, u.normalized) * r;
            var mid = (a + c) * 0.5f;
            var d = new[] { u, v, -u, -v };
            for (int i = 0; i < 4; i++) b.AddQuad(a + d[i], a + d[(i + 1) % 4], c + d[(i + 1) % 4], c + d[i], col, mid);
        }

        // A ramose (branching twig) bryozoan, broken off and lying on the bottom
        static void BankRamose(Builder b, System.Random rng, Vector3 at, float s)
        {
            var col = Shade(rng, BankBryozoan * 0.92f, 0.06f);
            void Branch(Vector3 from, Vector3 dir, float len, float r, int depth)
            {
                var to = from + dir * len;
                to.y = Mathf.Max(to.y, at.y + r);
                AddLimb(b, from, to, r, r * 0.85f, col);
                AddBlob(b, rng, to, r * 0.9f, 1f, 0, col); // the rounded tip
                if (depth == 0) return;
                for (int k = -1; k <= 1; k += 2)
                    Branch(to, Quaternion.Euler(0f, k * Range(rng, 25f, 45f), 0f) * dir, len * Range(rng, 0.6f, 0.8f), r * 0.85f, depth - 1);
            }
            Branch(at + Vector3.up * 0.04f * s, Quaternion.Euler(0f, Range(rng, 0f, 360f), 0f) * Vector3.forward, 0.4f * s, 0.05f * s, 3);
        }

        // ---------- Bioturbated seabed ----------

        // Mud worked by burrowers, the traces those of the builder (SeabedTraces on the patch's
        // heightfield, its few standing parts modelled):
        //   mixed           lugworm casts and funnels, ghost-shrimp volcanoes, burrow holes, crawling
        //                   trails (the generic seabed)
        //   Arenicola       a lugworm flat: coiled casts beside the feeding funnels of U-burrows
        //   Uncus           an Ediacaran microbial mat, wrinkled, long winding tunnels just under it
        //   Palaeoscolex    priapulid probing traces: zig-zag chains of short burrows (Treptichnus)
        //   Selkirkia       a "pipe rock" of upright tubes, standing out of the mud and as holes
        //   Facivermis      collared tube mouths, the animals reaching up out of them
        //   Spartobranchus  thin branching tubes over the mud, spiral faecal coils at their mouths
        //   trilobites      Bumastoides' resting burrows (Rusophycus); Trimerus' long bilobed
        //                   ploughing trails with scratch marks (Cruziana)
        //   synziphosurines crescent resting marks (Selenichnites) and trackways: leg marks either
        //                   side of the tail spine's drag line
        //   Micraster       white chalk ooze: broad back-filled meanders (Scolicia), funnel holes
        //   bristle worms   Kenostrychus' lobed trails (Nereites); Kootenayscolex' fine meanders
        //                   (Helminthopsis) and little burrows
        //   ambush worms    Eunice and Websteroprion: big holes in coarse sand, antennae out
        //   Palola          reef rubble bored through and through, a film of grazed algae
        //   Aphrodita       broad ploughed furrows over soft mud, the sea mice in them
        //   aestivators     dried mud, cracked, plugged with their burrows: Brachydectes many and
        //                   small, Gnathorhiza's big burrow casts standing proud
        //   Palingenia      river clay crowded with the paired mouths of mayfly larvae U-burrows
        //   clams           almond resting marks (Lockeia), siphon holes, escape traces
        static void FineBioturbatedSeabed(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int seed = rng.Next();
            const float R = 0.62f;
            var tr = new SeabedTraces();
            var floor = new SeabedFloor();
            var extras = new List<Action<Func<float, float, float>>>(); // the standing parts, set on the finished floor
            string form = look.Is("arenicola_marina") ? "lugworm"
                : look.Is("uncus_dzaugisi") ? "mat"
                : look.Is("palaeoscolex_piscatorum") ? "probe"
                : look.Is("selkirkia_columbia") ? "tubes"
                : look.Is("facivermis_yunnanicus") ? "facivermis"
                : look.Is("Acorn worm") ? "acorn"
                : look.Is("bumastoides_milleri") ? "rusophycus"
                : look.Is("Trilobite") ? "cruziana"
                : look.Is("Synziphosurine") ? "xiphosuran"
                : look.Is("micraster_coranguinum") ? "urchin"
                : look.Is("kenostrychus_clementsi") ? "nereites"
                : look.Is("kootenayscolex_barbarensis") ? "helminth"
                : look.Is("palola_viridis") ? "palolo"
                : look.Is("aphrodita_aculeata") ? "seamouse"
                : look.Is("Polychaete") ? "ambush"
                : look.Is("brachydectes_newberryi", "gnathorhiza_serrata") ? "aestivate"
                : look.Is("palingenia_longicauda", "Mayfly") ? "mayfly"
                : look.Is("Early bivalve", "Pteriomorph bivalve", "Trigoniid bivalve", "Protobranch bivalve", "Praecardiid bivalve", "Heterodont clam", "Freshwater mussel", "Shipworm", "Mussel", "Oyster", "Scallop") ? "clam"
                : "mixed";
            float Wander(List<Vector2> path, Vector2 p, float heading, int steps, float step, float wander, float turn = 0f)
            {
                for (int k = 0; k < steps; k++)
                {
                    path.Add(p);
                    heading += turn + Mathf.Sin(k * 0.35f * wander / 3f) * 0.18f + Range(rng, -0.1f, 0.1f);
                    p += new Vector2(Mathf.Sin(heading), Mathf.Cos(heading)) * step;
                    if (p.magnitude > 0.42f) break;
                }
                return heading;
            }
            Vector2 Somewhere(float r) { float a = Range(rng, 0f, Mathf.PI * 2f); return new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * Mathf.Sqrt((float)rng.NextDouble()) * r; }
            var taken = new List<Vector2>();

            switch (form)
            {
                case "lugworm":
                case "mixed":
                {
                    bool lug = form == "lugworm";
                    floor.Ripple = lug ? 0.004f : 0.0022f;
                    if (lug) { floor.A = new Color(0.62f, 0.58f, 0.48f); floor.B = new Color(0.50f, 0.46f, 0.38f); }
                    // lugworm (Arenicola) burrows: a feeding funnel and, a few centimetres off, the coiled cast
                    var lugs = new List<(Vector2 funnel, Vector2 cast)>();
                    foreach (var p in Scatter(rng, lug ? 24 : 13, 0.64f * R, lug ? 0.085f : 0.1f, taken))
                    {
                        float a = Range(rng, 0f, Mathf.PI * 2f);
                        lugs.Add((p, p + new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * Range(rng, 0.05f, 0.07f)));
                    }
                    foreach (var l in lugs) { taken.Add(l.funnel); taken.Add(l.cast); tr.Point(SeabedTraces.Kind.Funnel, l.funnel, 0.05f, 0.02f); }
                    if (!lug)
                    {
                        // ghost shrimp (Callianassa) mounds: cones of ejected sand round a crater
                        foreach (var v in Scatter(rng, 7, 0.6f * R, 0.13f, taken)) { taken.Add(v); tr.Point(SeabedTraces.Kind.Mound, v, Range(rng, 0.1f, 0.14f), Range(rng, 0.05f, 0.075f)); }
                        // burrow openings: single holes (Skolithos-like dwelling tubes) and pairs (U-burrows)
                        foreach (var p in Scatter(rng, 40, 0.7f * R, 0.04f, taken))
                        {
                            tr.Point(SeabedTraces.Kind.Hole, p, Range(rng, 0.008f, 0.014f), 0.006f);
                            if (rng.NextDouble() < 0.35)
                            {
                                float a = Range(rng, 0f, Mathf.PI * 2f);
                                tr.Point(SeabedTraces.Kind.Hole, p + new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * Range(rng, 0.03f, 0.05f), Range(rng, 0.005f, 0.009f), 0.006f);
                            }
                        }
                        // crawling trails: meandering grooves with raised levees (snails, heart urchins)
                        for (int t = rng.Next(3, 5); t > 0; t--)
                        {
                            var path = new List<Vector2>();
                            Wander(path, Somewhere(0.3f), Range(rng, 0f, Mathf.PI * 2f), 40, 0.012f, Range(rng, 2f, 5f));
                            tr.Path(SeabedTraces.Kind.Groove, path, 0.018f, 0.004f);
                        }
                    }
                    // the casts: a coil of sand string laid in loops on a little heap
                    extras.Add(H =>
                    {
                        foreach (var (funnel, cast) in lugs) BankLugwormCast(b, rng, cast * size, size, H);
                    });
                    break;
                }
                case "mat":
                {
                    // the mat: olive, wrinkled like elephant skin, no holes through it; the tunnels under
                    // it show as low winding ridges, crossing and doubling back
                    floor.A = new Color(0.44f, 0.46f, 0.34f); floor.B = new Color(0.36f, 0.38f, 0.28f); floor.Wrinkle = 1f; floor.Ripple = 0f; floor.Churn = 0.3f;
                    for (int t = 0; t < 9; t++)
                    {
                        var path = new List<Vector2>();
                        Wander(path, Somewhere(0.4f), Range(rng, 0f, Mathf.PI * 2f), 70, 0.011f, Range(rng, 3f, 6f), Range(rng, -0.05f, 0.05f));
                        tr.Path(SeabedTraces.Kind.Ridge, path, 0.009f, 0.004f);
                    }
                    break;
                }
                case "probe":
                {
                    // Treptichnus: a chain of short, straight probes, each set off at an angle from the last
                    floor.A = new Color(0.46f, 0.44f, 0.38f); floor.B = new Color(0.38f, 0.37f, 0.32f); floor.Wrinkle = 0.35f;
                    for (int t = 0; t < 14; t++)
                    {
                        var p = Somewhere(0.36f);
                        float heading = Range(rng, 0f, Mathf.PI * 2f), side = 1f;
                        for (int k = 0; k < 9 && p.magnitude < 0.42f; k++)
                        {
                            var dir = new Vector2(Mathf.Sin(heading + side * 0.5f), Mathf.Cos(heading + side * 0.5f));
                            var q = p + dir * Range(rng, 0.03f, 0.04f);
                            tr.Path(SeabedTraces.Kind.Ridge, new List<Vector2> { p, q }, 0.011f, 0.006f);
                            tr.Point(SeabedTraces.Kind.Hole, q, 0.005f, 0.004f);
                            p = Vector2.Lerp(p, q, 0.7f);
                            side = -side;
                            heading += Range(rng, -0.25f, 0.25f);
                        }
                    }
                    break;
                }
                case "tubes":
                case "facivermis":
                {
                    // dwelling tubes set upright in the mud: crowded holes, and tubes standing out
                    bool facivermis = form == "facivermis";
                    floor.A = new Color(0.44f, 0.42f, 0.36f); floor.B = new Color(0.36f, 0.35f, 0.30f);
                    var mouths = Scatter(rng, facivermis ? 30 : 75, 0.38f, facivermis ? 0.055f : 0.032f, taken);
                    foreach (var p in mouths) tr.Point(SeabedTraces.Kind.Hole, p, facivermis ? 0.011f : 0.008f, facivermis ? 0.01f : 0.006f);
                    extras.Add(H =>
                    {
                        int copies = BankCopies(look, 12000, 5);
                        var tube = facivermis ? new Color(0.52f, 0.46f, 0.36f) : new Color(0.74f, 0.66f, 0.50f);
                        for (int i = 0; i < mouths.Count; i++)
                        {
                            var w = mouths[i] * size;
                            var foot = new Vector3(w.x, H(w.x, w.y), w.y);
                            if (copies > 0 && i % 6 == 0) { copies--; BankCopy(b, look, foot - Vector3.up * 0.02f * size, Range(rng, 0.09f, 0.12f) * size, Range(rng, 0f, 360f), Range(rng, 0f, 15f), 1f, true); continue; }
                            if (!facivermis && rng.NextDouble() < 0.55) // Selkirkia's tube, tapering down into the mud, open at the top
                            {
                                var top = foot + new Vector3(Range(rng, -0.012f, 0.012f), Range(rng, 0.035f, 0.07f), Range(rng, -0.012f, 0.012f)) * size;
                                BankTube(b, new List<Vector3> { foot - Vector3.up * 0.01f * size, Vector3.Lerp(foot, top, 0.5f), top }, t => (0.004f + 0.004f * t) * size, 6, Shade(rng, tube, 0.08f), BankBurrow);
                            }
                            else if (facivermis) // a collar of tube round the mouth
                                BankTube(b, new List<Vector3> { foot - Vector3.up * 0.004f * size, foot + Vector3.up * 0.008f * size }, t => 0.012f * size, 8, tube, BankBurrow);
                        }
                    });
                    break;
                }
                case "acorn":
                {
                    // thin tubes, some branched, lying over and in the mud; at their mouths the spiral coils of faeces
                    floor.A = new Color(0.46f, 0.44f, 0.38f); floor.B = new Color(0.40f, 0.38f, 0.32f);
                    var tubes = new List<List<Vector2>>();
                    for (int t = 0; t < 9; t++)
                    {
                        var path = new List<Vector2>();
                        float h = Wander(path, Somewhere(0.4f), Range(rng, 0f, Mathf.PI * 2f), 12, 0.014f, 2f);
                        tubes.Add(path);
                        if (path.Count > 6) // a branch
                        {
                            var br = new List<Vector2>();
                            Wander(br, path[path.Count / 2], h + Range(rng, 0.8f, 1.2f) * (rng.NextDouble() < 0.5 ? 1f : -1f), 7, 0.014f, 2f);
                            tubes.Add(br);
                        }
                    }
                    var coils = new List<Vector2>();
                    foreach (var path in tubes) { coils.Add(path[path.Count - 1]); tr.Point(SeabedTraces.Kind.Hole, path[0], 0.007f, 0.005f); }
                    extras.Add(H =>
                    {
                        var tubeCol = new Color(0.74f, 0.70f, 0.58f);
                        foreach (var path in tubes)
                        {
                            var pts = path.ConvertAll(p => new Vector3(p.x * size, H(p.x * size, p.y * size) + 0.002f * size, p.y * size));
                            if (pts.Count > 1) BankTube(b, pts, t => 0.006f * size, 5, tubeCol);
                        }
                        foreach (var c in coils)
                            BankCoiledTube(b, rng, new Vector3(c.x * size, H(c.x * size, c.y * size) + 0.002f * size, c.y * size), Quaternion.Euler(0f, Range(rng, 0f, 360f), 0f), 0.06f * size, BankCast);
                    });
                    break;
                }
                case "rusophycus":
                case "cruziana":
                {
                    bool resting = form == "rusophycus";
                    floor.A = new Color(0.50f, 0.47f, 0.40f); floor.B = new Color(0.42f, 0.40f, 0.34f); floor.Ripple = 0.003f;
                    var rests = new List<(Vector2 p, float yaw)>();
                    if (resting) // dug in where it sat, scratched by its legs: paired lobes, the trilobite in a few
                        foreach (var p in Scatter(rng, 22, 0.38f, 0.1f, taken))
                        {
                            float yaw = Range(rng, 0f, Mathf.PI * 2f);
                            rests.Add((p, yaw));
                            tr.Oriented(SeabedTraces.Kind.Rusophycus, p, new Vector2(Mathf.Sin(yaw), Mathf.Cos(yaw)), 0.045f, 0.036f, 0.016f);
                        }
                    for (int t = resting ? 3 : 8; t > 0; t--) // ploughing trails, bilobed, the scratches in V's
                    {
                        var path = new List<Vector2>();
                        Wander(path, Somewhere(0.4f), Range(rng, 0f, Mathf.PI * 2f), 45, 0.014f, Range(rng, 1f, 3f));
                        tr.Path(SeabedTraces.Kind.Cruziana, path, resting ? 0.02f : 0.032f, resting ? 0.006f : 0.009f);
                        if (path.Count > 2) rests.Add((path[path.Count - 1], Mathf.Atan2(path[path.Count - 1].x - path[path.Count - 2].x, path[path.Count - 1].y - path[path.Count - 2].y)));
                    }
                    extras.Add(H =>
                    {
                        int copies = BankCopies(look, 12000, 4);
                        for (int i = rests.Count - 1; i >= 0 && copies > 0; i -= resting ? 5 : 1, copies--)
                        {
                            var w = rests[i].p * size;
                            BankCopy(b, look, new Vector3(w.x, H(w.x, w.y) - 0.008f * size, w.y), (resting ? 0.09f : 0.11f) * size, rests[i].yaw * Mathf.Rad2Deg);
                        }
                    });
                    break;
                }
                case "xiphosuran":
                {
                    floor.A = new Color(0.48f, 0.46f, 0.40f); floor.B = new Color(0.40f, 0.38f, 0.33f); floor.Ripple = 0f;
                    var ends = new List<(Vector2 p, float yaw)>();
                    foreach (var p in Scatter(rng, 10, 0.38f, 0.12f, taken)) // where they settled: crescents, the head shield's outline
                    {
                        float yaw = Range(rng, 0f, Mathf.PI * 2f);
                        tr.Oriented(SeabedTraces.Kind.Crescent, p, new Vector2(Mathf.Sin(yaw), Mathf.Cos(yaw)), 0.05f, 0.05f, 0.012f);
                        ends.Add((p, yaw));
                    }
                    for (int t = 0; t < 5; t++) // trackways: the tail spine's line, a row of leg marks each side
                    {
                        var path = new List<Vector2>();
                        Wander(path, Somewhere(0.3f), Range(rng, 0f, Mathf.PI * 2f), 36, 0.015f, Range(rng, 1f, 2.5f));
                        tr.Path(SeabedTraces.Kind.Crack, path, 0.0045f, 0.004f);
                        for (int k = 1; k < path.Count; k += 2)
                        {
                            var d = (path[k] - path[k - 1]).normalized;
                            var n = new Vector2(-d.y, d.x);
                            foreach (float s in new[] { -1f, 1f })
                                for (int j = 0; j < 3; j++) // the pusher leg's spread digits
                                    tr.Oriented(SeabedTraces.Kind.Pit, path[k] + n * s * (0.024f + 0.006f * j) - d * 0.007f * j, d, 0.006f, 0.003f, 0.005f);
                        }
                    }
                    extras.Add(H =>
                    {
                        int copies = BankCopies(look, 12000, 3);
                        for (int i = 0; i < ends.Count && copies-- > 0; i++)
                        {
                            var w = ends[i].p * size;
                            BankCopy(b, look, new Vector3(w.x, H(w.x, w.y) - 0.006f * size, w.y), 0.1f * size, ends[i].yaw * Mathf.Rad2Deg);
                        }
                    });
                    break;
                }
                case "urchin":
                {
                    // white chalk ooze, broad meanders packed with back-filled crescents, the respiratory
                    // funnel's hole above each buried urchin
                    floor.A = new Color(0.88f, 0.86f, 0.80f); floor.B = new Color(0.80f, 0.78f, 0.72f); floor.Ripple = 0f; floor.Pale = new Color(0.94f, 0.93f, 0.88f);
                    floor.Dark = new Color(0.50f, 0.48f, 0.44f);
                    for (int t = 0; t < 6; t++)
                    {
                        var path = new List<Vector2>();
                        Wander(path, Somewhere(0.35f), Range(rng, 0f, Mathf.PI * 2f), 40, 0.016f, Range(rng, 3f, 6f), Range(rng, 0.04f, 0.09f) * (rng.NextDouble() < 0.5 ? 1f : -1f));
                        tr.Path(SeabedTraces.Kind.Scolicia, path, 0.03f, 0.006f);
                        tr.Point(SeabedTraces.Kind.Funnel, path[path.Count - 1], 0.03f, 0.01f);
                    }
                    foreach (var p in Scatter(rng, 14, 0.46f, 0.07f, taken)) tr.Point(SeabedTraces.Kind.Funnel, p, 0.022f, 0.008f);
                    break;
                }
                case "nereites":
                case "helminth":
                {
                    bool lobed = form == "nereites";
                    floor.A = lobed ? new Color(0.46f, 0.44f, 0.40f) : new Color(0.44f, 0.42f, 0.36f); floor.B = floor.A * 0.85f; floor.Wrinkle = lobed ? 0f : 0.3f;
                    for (int t = 0; t < (lobed ? 9 : 16); t++)
                    {
                        var path = new List<Vector2>();
                        Wander(path, Somewhere(0.42f), Range(rng, 0f, Mathf.PI * 2f), lobed ? 55 : 60, lobed ? 0.012f : 0.008f, lobed ? Range(rng, 4f, 7f) : Range(rng, 5f, 9f), Range(rng, -0.12f, 0.12f));
                        tr.Path(lobed ? SeabedTraces.Kind.Nereites : SeabedTraces.Kind.Groove, path, lobed ? 0.028f : 0.011f, lobed ? 0.006f : 0.004f);
                    }
                    if (!lobed) // and little burrows, back-filled darker (Planolites)
                        for (int t = 0; t < 30; t++)
                        {
                            var path = new List<Vector2>();
                            Wander(path, Somewhere(0.45f), Range(rng, 0f, Mathf.PI * 2f), 5, 0.01f, 2f);
                            tr.Path(SeabedTraces.Kind.Ridge, path, 0.006f, 0.002f);
                        }
                    break;
                }
                case "ambush":
                {
                    // coarse sand, a few big burrows with collars, the worm's five antennae out of each
                    bool devonian = look.Is("websteroprion_armstrongi");
                    floor.A = devonian ? new Color(0.52f, 0.48f, 0.40f) : new Color(0.72f, 0.68f, 0.58f); floor.B = floor.A * 0.82f; floor.Grit = 1f; floor.Ripple = 0.004f;
                    var holes = Scatter(rng, 7, 0.4f, 0.16f, taken);
                    foreach (var p in holes) tr.Point(SeabedTraces.Kind.Hole, p, 0.02f, 0.016f);
                    extras.Add(H =>
                    {
                        var feeler = devonian ? new Color(0.50f, 0.36f, 0.30f) : new Color(0.55f, 0.32f, 0.50f);
                        foreach (var p in holes)
                        {
                            var w = p * size;
                            var at = new Vector3(w.x, H(w.x, w.y) - 0.004f * size, w.y);
                            for (int k = 0; k < 5; k++)
                            {
                                float a = k * 1.25f + Range(rng, -0.2f, 0.2f);
                                var mid = at + new Vector3(Mathf.Sin(a) * 0.006f, 0.025f, Mathf.Cos(a) * 0.006f) * size;
                                var tip = mid + new Vector3(Mathf.Sin(a) * 0.012f, Range(rng, 0.015f, 0.025f), Mathf.Cos(a) * 0.012f) * size;
                                AddLimb(b, at, mid, 0.0025f * size, 0.002f * size, feeler);
                                AddLimb(b, mid, tip, 0.002f * size, 0.001f * size, Color.Lerp(feeler, Color.white, 0.4f)); // banded paler to the tips
                            }
                        }
                    });
                    break;
                }
                case "palolo":
                {
                    // reef rubble, coral heads and slabs riddled with the worms' tunnels, greened by algae
                    floor.A = new Color(0.68f, 0.64f, 0.54f); floor.B = new Color(0.56f, 0.56f, 0.44f); floor.Grit = 1f; floor.Ripple = 0f;
                    extras.Add(H =>
                    {
                        var rock = new Color(0.58f, 0.58f, 0.46f);
                        foreach (var p in Scatter(rng, 7, 0.4f * size, 0.17f * size, new List<Vector2>()))
                        {
                            float r = Range(rng, 0.07f, 0.11f) * size;
                            var surf = BankHead(b, rng, new Vector3(p.x, H(p.x, p.y) - 0.008f * size, p.y), r, r * Range(rng, 0.4f, 0.6f), rock, new Color(0.30f, 0.40f, 0.22f));
                            for (int k = 0; k < 16; k++)
                            {
                                var (q, n) = surf(Range(rng, 0.1f, 0.92f), Range(rng, -Mathf.PI, Mathf.PI));
                                BankSpot(b, q + n * 0.001f * size, n, Range(rng, 0.004f, 0.007f) * size, BankBurrow, rock);
                            }
                        }
                    });
                    break;
                }
                case "seamouse":
                {
                    floor.A = new Color(0.40f, 0.38f, 0.32f); floor.B = new Color(0.32f, 0.30f, 0.26f); floor.Ripple = 0.002f;
                    var ends = new List<(Vector2 p, float yaw)>();
                    for (int t = 0; t < 6; t++)
                    {
                        var path = new List<Vector2>();
                        Wander(path, Somewhere(0.38f), Range(rng, 0f, Mathf.PI * 2f), 30, 0.016f, Range(rng, 1f, 2.5f));
                        tr.Path(SeabedTraces.Kind.Furrow, path, 0.04f, 0.008f);
                        if (path.Count > 2) ends.Add((path[path.Count - 1], Mathf.Atan2(path[path.Count - 1].x - path[path.Count - 2].x, path[path.Count - 1].y - path[path.Count - 2].y)));
                    }
                    extras.Add(H =>
                    {
                        int copies = BankCopies(look, 16000, 2);
                        for (int i = 0; i < ends.Count && copies-- > 0; i++)
                        {
                            var w = ends[i].p * size;
                            BankCopy(b, look, new Vector3(w.x, H(w.x, w.y) - 0.006f * size, w.y), 0.1f * size, ends[i].yaw * Mathf.Rad2Deg);
                        }
                    });
                    break;
                }
                case "aestivate":
                {
                    // a dried-out pool's mud, cracked into plates; the burrows sealed with mud plugs
                    bool lungfish = look.Is("gnathorhiza_serrata");
                    floor.A = new Color(0.56f, 0.50f, 0.40f); floor.B = new Color(0.48f, 0.43f, 0.35f); floor.Cracks = lungfish ? 9f : 13f; floor.Ripple = 0f;
                    var plugs = Scatter(rng, lungfish ? 12 : 34, 0.45f, lungfish ? 0.1f : 0.055f, taken);
                    foreach (var p in plugs) tr.Point(SeabedTraces.Kind.Plug, p, lungfish ? 0.03f : 0.016f, lungfish ? 0.006f : 0.004f);
                    if (lungfish)
                        extras.Add(H =>
                        {
                            // burrow casts, the mud round them washed away: short, flask-shaped columns
                            for (int i = 0; i < plugs.Count; i += 2)
                            {
                                var w = plugs[i] * size;
                                var foot = new Vector3(w.x, H(w.x, w.y) - 0.005f * size, w.y);
                                var top = foot + new Vector3(Range(rng, -0.005f, 0.005f), Range(rng, 0.03f, 0.05f), Range(rng, -0.005f, 0.005f)) * size;
                                BankTube(b, new List<Vector3> { foot, Vector3.Lerp(foot, top, 0.5f), top }, t => (0.024f - 0.008f * t) * size, 8, new Color(0.62f, 0.56f, 0.46f), new Color(0.50f, 0.44f, 0.36f));
                            }
                        });
                    break;
                }
                case "mayfly":
                {
                    // firm river-bank clay, blue-grey, crowded with the paired openings of U-burrows
                    floor.A = new Color(0.50f, 0.52f, 0.52f); floor.B = new Color(0.42f, 0.44f, 0.45f); floor.Ripple = 0f; floor.Churn = 0.4f;
                    foreach (var p in Scatter(rng, 110, 0.47f, 0.035f, taken))
                    {
                        float a = Range(rng, 0f, Mathf.PI * 2f);
                        var o = new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * 0.011f;
                        tr.Point(SeabedTraces.Kind.Hole, p + o, 0.0055f, 0.004f);
                        tr.Point(SeabedTraces.Kind.Hole, p - o, 0.0055f, 0.004f);
                    }
                    break;
                }
                case "clam":
                {
                    floor.A = new Color(0.54f, 0.50f, 0.42f); floor.B = new Color(0.46f, 0.42f, 0.35f); floor.Ripple = 0.003f;
                    foreach (var p in Scatter(rng, 30, 0.46f, 0.06f, taken)) // resting marks: almonds, in rows where it moved on
                    {
                        float yaw = Range(rng, 0f, Mathf.PI * 2f);
                        var d = new Vector2(Mathf.Sin(yaw), Mathf.Cos(yaw));
                        for (int k = 0; k < rng.Next(1, 4); k++) tr.Oriented(SeabedTraces.Kind.Pit, p + d * k * 0.04f, d, 0.022f, 0.011f, 0.008f);
                    }
                    foreach (var p in Scatter(rng, 40, 0.46f, 0.035f, taken)) // siphon holes in pairs
                    {
                        float a = Range(rng, 0f, Mathf.PI * 2f);
                        var o = new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * 0.008f;
                        tr.Point(SeabedTraces.Kind.Hole, p + o, 0.0045f, 0.004f);
                        tr.Point(SeabedTraces.Kind.Hole, p - o, 0.0045f, 0.004f);
                    }
                    break;
                }
            }

            tr.Build();
            float ripAng = Range(rng, 0f, Mathf.PI);
            var rip = new Vector2(Mathf.Sin(ripAng), Mathf.Cos(ripAng));
            float Unit(float x, float z, out float dark, out float pale, out float fill)
            {
                var q = new Vector2(x, z);
                // faint, half-erased symmetric ripples, broken up by the digging
                float rp = Vector2.Dot(q, rip) * 30f + 1.5f * BankFbm(x * 5f, z * 5f, seed, 2);
                float h = floor.Ripple * Mathf.Sin(rp * Mathf.PI * 2f) * (0.4f + 0.6f * BankFbm(x * 3f, z * 3f, seed + 7, 2));
                h += 0.004f * floor.Churn * BankFbm(x * 22f, z * 22f, seed + 1, 3); // lumpy, churned mud
                h += 0.004f * floor.Grit * BankNoise(x * 90f, z * 90f, seed + 8);  // coarse grains
                if (floor.Wrinkle > 0f) // the mat's wrinkles
                    h += 0.0025f * floor.Wrinkle * Mathf.Abs(Mathf.Sin((BankFbm(x * 9f, z * 9f, seed + 9, 3) * 9f + x * 20f) * Mathf.PI));
                h += tr.Eval(q, out dark, out pale, out fill);
                if (floor.Cracks > 0f)
                {
                    float crack = BankCracks(x * floor.Cracks, z * floor.Cracks, seed);
                    float k = BankBump(crack / 0.07f);
                    h -= 0.006f * k; dark = Mathf.Max(dark, 0.55f * k);
                    h += 0.002f * Mathf.Clamp01(crack * 3f); // the plates curling up from their cracks
                }
                return h;
            }
            float H0(float x, float z) => Unit(x / size, z / size, out _, out _, out _) * size;
            float H(float x, float z) => Mathf.Max(0f, BankPatchY(x, z, R * size, seed, H0(x, z))); // (off the patch: on the tile's floor)
            BankGround(b, R * size, 150, H0, (x, z, h) =>
            {
                Unit(x / size, z / size, out float dark, out float pale, out float fill);
                // oxidised brown surface, darker grey mud thrown up from below
                float churn = BankFbm(x / size * 14f, z / size * 14f, seed + 11, 3);
                var c = Color.Lerp(floor.A, floor.B, 0.6f * Mathf.Clamp01((churn - 0.4f) * 2.5f));
                if (floor.Wrinkle > 0f) c = Color.Lerp(c, floor.A * 1.12f, 0.4f * floor.Wrinkle * BankNoise(x / size * 70f, z / size * 70f, seed + 14));
                c *= 0.9f + 0.15f * BankFbm(x / size * 60f, z / size * 60f, seed + 12, 2);
                c = Color.Lerp(c, floor.B * 0.75f, fill);
                c = Color.Lerp(c, floor.Pale * (0.9f + 0.2f * BankNoise(x / size * 120f, z / size * 120f, seed + 13)), pale * 0.8f);
                return Color.Lerp(c, floor.Dark, dark);
            }, seed);
            foreach (var e in extras) e(H);
            SeaFinish(b, size); // spread over the tile, varied in colour, crevices and undersides darker
        }

        // A bioturbated floor's own sediment: its colours, ripples and texture
        sealed class SeabedFloor
        {
            public Color A = BankSilt, B = BankMudDark;   // the surface, mottled between the two
            public Color Pale = BankCast, Dark = BankBurrow;     // sediment thrown up from below; burrow mouths
            public float Ripple = 0.0015f, Churn = 1f, Grit, Wrinkle, Cracks;
        }

        // The traces on a bioturbated floor, in units of the tile's size: each adds to the floor's height
        // and darkens it (holes), pales it (sediment thrown up) or fills it (darker back-filled burrows).
        // Kept in a coarse grid, so a point looks only at the traces near it.
        sealed class SeabedTraces
        {
            public enum Kind { Hole, Funnel, Mound, Plug, Groove, Ridge, Cruziana, Scolicia, Nereites, Furrow, Crack, Rusophycus, Crescent, Pit }

            struct Mark { public Kind K; public Vector2 A, B; public float W, D, S0, Reach; }

            const int G = 28;          // grid cells across
            const float Span = 0.66f;  // the grid's half-width
            readonly List<Mark> marks = new();
            List<int>[,] grid;

            // a round trace at p, r across (its rim further), d deep or high
            public void Point(Kind k, Vector2 p, float r, float d) =>
                marks.Add(new Mark { K = k, A = p, W = r, D = d, Reach = r * (k == Kind.Hole ? 3f : 1.05f) });

            // an oriented one: `len` along `dir`, `w` across
            public void Oriented(Kind k, Vector2 p, Vector2 dir, float len, float w, float d) =>
                marks.Add(new Mark { K = k, A = p, B = dir.normalized * len, W = w, D = d, Reach = Mathf.Max(len, w) * 1.1f });

            // a trail or burrow along `path`, `w` the half-width of its whole mark
            public void Path(Kind k, List<Vector2> path, float w, float d)
            {
                float s = 0f;
                for (int i = 0; i + 1 < path.Count; i++)
                {
                    marks.Add(new Mark { K = k, A = path[i], B = path[i + 1], W = w, D = d, S0 = s, Reach = w * 1.3f });
                    s += (path[i + 1] - path[i]).magnitude;
                }
            }

            public void Build()
            {
                grid = new List<int>[G, G];
                for (int i = 0; i < marks.Count; i++)
                {
                    var m = marks[i];
                    bool seg = IsSegment(m.K);
                    var lo = Vector2.Min(m.A, seg ? m.B : m.A) - Vector2.one * m.Reach;
                    var hi = Vector2.Max(m.A, seg ? m.B : m.A) + Vector2.one * m.Reach;
                    int x0 = Cell(lo.x), x1 = Cell(hi.x), z0 = Cell(lo.y), z1 = Cell(hi.y);
                    for (int x = x0; x <= x1; x++)
                        for (int z = z0; z <= z1; z++)
                            (grid[x, z] ??= new List<int>()).Add(i);
                }
            }

            static bool IsSegment(Kind k) => k >= Kind.Groove && k <= Kind.Crack;
            static int Cell(float v) => Mathf.Clamp(Mathf.FloorToInt((v + Span) / (2f * Span) * G), 0, G - 1);

            public float Eval(Vector2 q, out float dark, out float pale, out float fill)
            {
                dark = pale = fill = 0f;
                var list = grid?[Cell(q.x), Cell(q.y)];
                if (list == null) return 0f;
                float h = 0f, trench = 0f; // segments of one trail overlap at their joints: their depths don't add (the deepest counts)
                foreach (int i in list)
                {
                    var m = marks[i];
                    if (IsSegment(m.K))
                    {
                        var ab = m.B - m.A;
                        float t = Mathf.Clamp01(Vector2.Dot(q - m.A, ab) / Mathf.Max(ab.sqrMagnitude, 1e-8f));
                        float d = (q - m.A - ab * t).magnitude;
                        if (d > m.Reach) continue;
                        float s = m.S0 + t * ab.magnitude, x = d / m.W, v = 0f;
                        switch (m.K)
                        {
                            case Kind.Groove: v = -m.D * BankBump(x / 0.45f) + 0.6f * m.D * BankBump(Mathf.Abs(x - 0.65f) / 0.3f); fill = Mathf.Max(fill, 0.3f * BankBump(x / 0.45f)); break;
                            case Kind.Ridge: v = m.D * BankBump(x); fill = Mathf.Max(fill, 0.55f * BankBump(x)); break;
                            case Kind.Crack: v = -m.D * BankBump(x); dark = Mathf.Max(dark, 0.5f * BankBump(x)); break;
                            case Kind.Furrow: v = -m.D * BankBump(x / 0.75f) + 0.8f * m.D * BankBump(Mathf.Abs(x - 1f) / 0.3f); break;
                            case Kind.Cruziana: // two lobes either side of a low middle line, scratched in V's
                            {
                                v = -m.D * BankBump(Mathf.Abs(x - 0.42f) / 0.42f) + 0.35f * m.D * BankBump(Mathf.Abs(x - 0.95f) / 0.2f);
                                float k = Mathf.Repeat(s / (m.W * 0.5f) + x * 0.9f, 1f);
                                if (x < 0.85f && k < 0.3f) dark = Mathf.Max(dark, 0.35f);
                                break;
                            }
                            case Kind.Scolicia: // a broad, flat-floored band between raised margins, packed with back-filled crescents
                            {
                                v = -0.5f * m.D * BankBump(x / 0.8f) + 0.8f * m.D * BankBump(Mathf.Abs(x - 0.9f) / 0.22f);
                                float k = Mathf.Repeat(s / (m.W * 0.3f) - x * x * 0.7f, 1f);
                                if (x < 0.78f) { fill = Mathf.Max(fill, k < 0.45f ? 0.45f : 0.1f); if (k > 0.6f && k < 0.8f) pale = Mathf.Max(pale, 0.4f); }
                                break;
                            }
                            case Kind.Nereites: // a middle furrow, its lobed margins pressed out by the paddles
                            {
                                float we = 0.6f + 0.4f * Mathf.Abs(Mathf.Sin(s / m.W * 2.4f));
                                x /= we;
                                v = -m.D * BankBump(x / 0.3f) + 0.7f * m.D * BankBump(Mathf.Abs(x - 0.62f) / 0.33f);
                                fill = Mathf.Max(fill, 0.55f * BankBump(x / 0.45f));
                                break;
                            }
                        }
                        if (v < 0f) trench = Mathf.Min(trench, v); else h += v;
                        continue;
                    }
                    var o = q - m.A;
                    float dist = o.magnitude;
                    if (dist > m.Reach) continue;
                    switch (m.K)
                    {
                        case Kind.Hole: // a little rim round the hole
                            h += m.D * 0.5f * BankBump(dist / (m.W * 3f)) - m.D * BankBump(dist / (m.W * 1.1f));
                            if (dist < m.W) dark = 1f;
                            break;
                        case Kind.Funnel:
                            h -= m.D * BankBump(dist / m.W);
                            if (dist < m.W * 0.18f) dark = 1f;
                            break;
                        case Kind.Mound: // the cone and its crater, of fresh, paler sand from below
                            h += m.D * BankBump(dist / m.W) - 0.7f * m.D * BankBump(dist / (m.W * 0.23f));
                            pale = Mathf.Max(pale, BankBump(dist / m.W));
                            if (dist < m.W * 0.075f) dark = 1f;
                            break;
                        case Kind.Plug: // a low dome of fresh mud, a crack round its edge
                            h += m.D * BankBump(dist / m.W);
                            pale = Mathf.Max(pale, 0.5f * BankBump(dist / m.W));
                            if (Mathf.Abs(dist / m.W - 0.8f) < 0.08f) dark = Mathf.Max(dark, 0.6f);
                            break;
                        default:
                        {
                            float len = m.B.magnitude;
                            var dir = m.B / Mathf.Max(len, 1e-6f);
                            float u = Vector2.Dot(o, dir), w = Vector2.Dot(o, new Vector2(-dir.y, dir.x));
                            if (m.K == Kind.Rusophycus) // two coffee-bean lobes, scratched across by the legs
                            {
                                float lobe = BankBump(Mathf.Sqrt(Mathf.Pow(u / len, 2f) + Mathf.Pow((Mathf.Abs(w) - 0.45f * m.W) / (0.55f * m.W), 2f)));
                                h -= m.D * lobe;
                                if (lobe > 0.15f && Mathf.Repeat(Mathf.Abs(w) / m.W * 4f + u / len * 1.5f, 1f) < 0.3f) dark = Mathf.Max(dark, 0.3f);
                            }
                            else if (m.K == Kind.Crescent) // the head shield's rim pressed in: a horseshoe
                            {
                                float rr = dist / len, mask = Mathf.Clamp01((Vector2.Dot(o / Mathf.Max(dist, 1e-6f), dir) + 0.35f) / 0.4f);
                                h -= m.D * BankBump(Mathf.Abs(rr - 0.78f) / 0.2f) * mask;
                                h -= 0.3f * m.D * BankBump(rr) * mask;
                            }
                            else // an almond pit
                            {
                                float e = Mathf.Sqrt(Mathf.Pow(u / len, 2f) + Mathf.Pow(w / m.W, 2f));
                                h -= m.D * BankBump(e);
                                dark = Mathf.Max(dark, 0.2f * BankBump(e));
                            }
                            break;
                        }
                    }
                }
                return h + trench;
            }
        }

        // Mud cracks: 0 on the cracks between the cells (jittered-grid Voronoi, the gap between the
        // nearest two seeds), rising inside the plates
        static float BankCracks(float x, float z, int seed)
        {
            int ix = Mathf.FloorToInt(x), iz = Mathf.FloorToInt(z);
            float f1 = 9f, f2 = 9f;
            for (int dx = -1; dx <= 1; dx++)
                for (int dz = -1; dz <= 1; dz++)
                {
                    int cx = ix + dx, cz = iz + dz;
                    float px = cx + 0.15f + 0.7f * BankLattice(cx, cz, seed), pz = cz + 0.15f + 0.7f * BankLattice(cx, cz, seed + 1);
                    float d = Mathf.Sqrt((px - x) * (px - x) + (pz - z) * (pz - z));
                    if (d < f1) { f2 = f1; f1 = d; } else if (d < f2) f2 = d;
                }
            return f2 - f1;
        }

        // A lugworm's cast: a string of cleaned sand squeezed out in loose, tangled loops piling up on
        // a little heap at `c`
        static void BankLugwormCast(Builder b, System.Random rng, Vector2 c, float size, Func<float, float, float> H)
        {
            float baseY = H(c.x, c.y);
            var pts = new List<Vector3>();
            float a = Range(rng, 0f, Mathf.PI * 2f), turn = (rng.NextDouble() < 0.5 ? 1f : -1f) * Range(rng, 0.35f, 0.55f);
            var head = c + new Vector2(Range(rng, -1f, 1f), Range(rng, -1f, 1f)) * 0.01f * size;
            int n = rng.Next(80, 110);
            float step = 0.0075f * size, y = baseY + 0.004f * size;
            for (int k = 0; k < n; k++)
            {
                pts.Add(new Vector3(head.x, y, head.y));
                a += turn + Range(rng, -0.35f, 0.35f);
                head += new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * step;
                var back = c - head; // kept on its heap
                if (back.magnitude > 0.03f * size) head += back * 0.25f;
                y = Mathf.Max(y + 0.00028f * size, H(head.x, head.y) + 0.004f * size);
            }
            BankTube(b, pts, t => Mathf.Lerp(0.0075f, 0.0055f, t) * size, 7, BankCast);
        }

        // ---------- Primitives ----------

        // 1 at the middle, falling smoothly to 0 at d = 1
        static float BankBump(float d) => d >= 1f ? 0f : (1f - d * d) * (1f - d * d);

        static float BankLattice(int x, int z, int seed)
        {
            unchecked
            {
                int h = x * 374761393 + z * 668265263 + seed * 982451653;
                h = (h ^ (h >> 13)) * 1274126177;
                return ((h ^ (h >> 16)) & 0xFFFFFF) / (float)0xFFFFFF;
            }
        }

        // Smooth value noise, 0..1
        static float BankNoise(float x, float z, int seed)
        {
            int ix = Mathf.FloorToInt(x), iz = Mathf.FloorToInt(z);
            float fx = x - ix, fz = z - iz;
            fx = fx * fx * (3f - 2f * fx); fz = fz * fz * (3f - 2f * fz);
            float a = Mathf.Lerp(BankLattice(ix, iz, seed), BankLattice(ix + 1, iz, seed), fx);
            float c = Mathf.Lerp(BankLattice(ix, iz + 1, seed), BankLattice(ix + 1, iz + 1, seed), fx);
            return Mathf.Lerp(a, c, fz);
        }

        static float BankFbm(float x, float z, int seed, int octaves)
        {
            float sum = 0f, amp = 0.5f, norm = 0f;
            for (int o = 0; o < octaves; o++)
            {
                sum += amp * BankNoise(x, z, seed + o * 31);
                norm += amp; amp *= 0.5f; x *= 2.03f; z *= 2.03f;
            }
            return sum / norm;
        }

        // The patch's surface at (x, z) for the work's own height `h` there: `h` (raised a little, so
        // its burrows and hollows stay above the tile's floor) in the middle, tapering with its relief
        // over the outer part of a lobed, irregular outline (smooth noise round the circle) to just
        // under the floor. Shells and casts are set on this too.
        static float BankPatchY(float x, float z, float radius, int seed, float h)
        {
            float ang = Mathf.Atan2(x, z);
            float lobe = BankFbm(Mathf.Sin(ang) * 1.7f + 5f, Mathf.Cos(ang) * 1.7f + 5f, seed + 77, 3);
            float rim = Mathf.Lerp(0.8f, 1f, Mathf.Clamp01((lobe - 0.3f) / 0.45f));
            float rho = Mathf.Sqrt(x * x + z * z) / (radius * rim);
            float w = Mathf.Clamp01((1f - rho) / 0.55f);
            w = w * w * (3f - 2f * w);
            float bank = 0.06f * radius * (1f - rho * rho) * w; // the bank the work has built up, rising gently out of the floor
            return Mathf.Lerp(-0.045f * radius, (h + 0.02f * radius) * w + bank, w);
        }

        // A patch of the work's own sediment on the tile's seabed, at most `radius` from the middle (a
        // square grid of n×n squares mapped onto a disc): its outline lobed and irregular, its height
        // from `height` tapering over its outer part down to just under the tile's floor, so the
        // tile's own seabed (and its plants, grown round the work's footprint) take over with no rim.
        // Colour from `color`, smooth-shaded. The part sunk under the floor is left out.
        static void BankGround(Builder b, float radius, int n, Func<float, float, float> height, Func<float, float, float, Color> color, int seed = 0)
        {
            float Faded(float x, float z) => BankPatchY(x, z, radius, seed, height(x, z));
            var idx = new int[n + 1, n + 1];
            float e = radius / n * 0.5f;
            for (int i = 0; i <= n; i++)
            for (int j = 0; j <= n; j++)
            {
                float u = i * 2f / n - 1f, v = j * 2f / n - 1f;
                float x = radius * u * Mathf.Sqrt(1f - v * v * 0.5f), z = radius * v * Mathf.Sqrt(1f - u * u * 0.5f);
                float y = Faded(x, z);
                var nrm = new Vector3(Faded(x - e, z) - Faded(x + e, z), 2f * e, Faded(x, z - e) - Faded(x, z + e)).normalized;
                idx[i, j] = b.AddVertex(new Vector3(x, y, z), nrm, SeaFade(color(x, z, y), y, 0.035f * radius)); // fading into the floor at its edge
            }
            for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++)
            {
                int a = idx[i, j], c = idx[i + 1, j], d = idx[i + 1, j + 1], f = idx[i, j + 1];
                var below = (b.Vertex(a) + b.Vertex(d)) * 0.5f - Vector3.up * radius;
                float sunk = -0.022f * radius; // wholly under the floor: unseen, and not the work's footprint
                if (b.Vertex(a).y > sunk || b.Vertex(c).y > sunk || b.Vertex(d).y > sunk) b.AddSharedTri(a, c, d, below);
                if (b.Vertex(a).y > sunk || b.Vertex(d).y > sunk || b.Vertex(f).y > sunk) b.AddSharedTri(a, d, f, below);
            }
        }

        // A shell round its beak at `at`: polar about the beak, the margin `outline(θ)` away (θ 0 the
        // front, along local +z, scaled by s), the upper surface `upper(ρ, θ)` above the commissure and
        // the lower `lower` below it (null: no lower surface, a single valve seen from above), the
        // commissure lifted `edge(θ)` at the margin. Both surfaces must come to 0 at ρ = 1.
        static void BankShell(Builder b, Vector3 at, Quaternion rot, float s, int nr, int nt,
                              Func<float, float> outline, Func<float, float, float> upper, Func<float, float, float> lower,
                              Func<float, float> edge, Func<float, float, bool, Color> color)
        {
            var up = rot * Vector3.up;
            Vector3 Local(float rho, float th, bool top)
            {
                float r = outline(th) * rho;
                float y = edge(th) * rho * rho + (top ? upper(rho, th) : -lower(rho, th));
                return new Vector3(Mathf.Sin(th) * r, y, Mathf.Cos(th) * r);
            }
            foreach (bool top in new[] { true, false })
            {
                if (!top && lower == null) continue;
                var side = top ? Vector3.up : Vector3.down;
                var ring = new int[nr + 1, nt];
                int center = b.AddVertex(at + rot * Local(0f, 0f, top) * s, rot * side, color(0f, 0f, top));
                for (int i = 1; i <= nr; i++)
                {
                    float rho = i / (float)nr;
                    for (int j = 0; j < nt; j++)
                    {
                        float th = (j / (float)nt) * Mathf.PI * 2f - Mathf.PI;
                        var p = Local(rho, th, top);
                        float er = 0.5f / nr, et = Mathf.PI / nt;
                        var dr = Local(Mathf.Min(rho + er, 1f), th, top) - Local(rho - er, th, top);
                        var dt = Local(rho, th + et, top) - Local(rho, th - et, top);
                        var n = Vector3.Cross(dt, dr).normalized;
                        if (Vector3.Dot(n, side) < 0f) n = -n;
                        var c = color(rho, th, top) * (0.95f + 0.1f * Hash01(p * 37f + at));
                        ring[i, j] = b.AddVertex(at + rot * p * s, rot * n, c);
                    }
                }
                for (int j = 0; j < nt; j++)
                {
                    int j1 = (j + 1) % nt;
                    var pc = (b.Vertex(center) + b.Vertex(ring[1, j]) + b.Vertex(ring[1, j1])) / 3f;
                    b.AddSharedTri(center, ring[1, j], ring[1, j1], pc - (top ? up : -up) * s);
                    for (int i = 1; i < nr; i++)
                    {
                        int a = ring[i, j], c = ring[i + 1, j], d = ring[i + 1, j1], f = ring[i, j1];
                        var inside = (b.Vertex(a) + b.Vertex(d)) * 0.5f - (top ? up : -up) * s;
                        b.AddSharedTri(a, c, d, inside);
                        b.AddSharedTri(a, d, f, inside);
                    }
                }
            }
        }

        // A smooth tube along `pts`, `sides` round, its radius along it from radius(t), capped at the ends
        // (flat with `canal` the colour at their middle)
        static void BankTube(Builder b, List<Vector3> pts, Func<float, float> radius, int sides, Color color, Color? canal = null)
        {
            int n = pts.Count;
            if (n < 2) return;
            var rings = new int[n, sides];
            var prevU = Vector3.zero;
            for (int k = 0; k < n; k++)
            {
                var tan = (pts[Mathf.Min(k + 1, n - 1)] - pts[Mathf.Max(k - 1, 0)]).normalized;
                var u = k == 0 ? Vector3.Cross(tan, Mathf.Abs(tan.y) < 0.95f ? Vector3.up : Vector3.right).normalized
                               : Vector3.ProjectOnPlane(prevU, tan).normalized; // carried along, so the tube doesn't twist
                var v = Vector3.Cross(tan, u);
                prevU = u;
                float r = radius(k / (n - 1f));
                for (int i = 0; i < sides; i++)
                {
                    float a = Mathf.PI * 2f * i / sides;
                    var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                    var c = color * (0.88f + 0.2f * Hash01(pts[k] * 53f + d)) * (0.8f + 0.2f * (0.5f + 0.5f * d.y));
                    rings[k, i] = b.AddVertex(pts[k] + d * r, d, c);
                }
            }
            for (int k = 0; k + 1 < n; k++)
            {
                var mid = (pts[k] + pts[k + 1]) * 0.5f;
                for (int i = 0; i < sides; i++)
                {
                    int i1 = (i + 1) % sides;
                    b.AddSharedTri(rings[k, i], rings[k + 1, i], rings[k + 1, i1], mid);
                    b.AddSharedTri(rings[k, i], rings[k + 1, i1], rings[k, i1], mid);
                }
            }
            foreach (int k in new[] { 0, n - 1 })
            {
                var dir = (k == 0 ? pts[0] - pts[1] : pts[n - 1] - pts[n - 2]).normalized;
                // rounded ends, or flat ones (a jointed face) darkening to the canal in the middle
                int tip = b.AddVertex(pts[k] + dir * radius(k / (n - 1f)) * (canal.HasValue ? 0f : 0.6f), dir, canal ?? color * 0.95f);
                for (int i = 0; i < sides; i++)
                    b.AddSharedTri(rings[k, i], rings[k, (i + 1) % sides], tip, pts[k] - dir * radius(0f));
            }
        }
    }
}
