using System.Collections.Generic;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    // Detailed models of bioworks (BioworkMeshes.CreateBiowork): BeaverPond, GatorHole, Wallow, BatRoost, BurrowWarren, NestingGround
    //   BeaverPond     a stream dammed by a curved dam of sticks laid with the flow and packed with mud on
    //                  its upstream face, the pond behind it with the domed stick-and-mud lodge and its
    //                  winter food cache, drowned dead trees standing in the water, gnawed stumps with
    //                  their pointed tops and wood chips, felled trunks
    //   GatorHole      a deep pool kept open in the marsh, its muddy banks scored with slide marks, an
    //                  alligator basking on the bank and one afloat
    //                  with only eyes, nostrils and back above water, turtles on a log
    //   Wallow         a pan of churned wet mud with puddles and body-shaped hollows, the ground round
    //                  it trampled bare and printed with round (elephant) and cloven (bison) tracks,
    //                  trails leading in, and a dead rubbing tree caked with mud to the height of a back
    //   BatRoost       a limestone outcrop with a deep cave mouth, bats hanging in clusters under its
    //                  lip with their wings folded, a stream of bats flying out, guano streaking the
    //                  rock and whitening the ground below
    //   BurrowWarren   burrow mouths, each in its crater or fan of dug earth, bare runways worn
    //                  between them
    //   NestingGround  a mudflat colony of mud-cone nests set evenly a neck's length apart, an egg in
    //                  the crater of most, the ground whitened with droppings, shallow puddles
    // `DenFacing` turns the front (the dam, the cave mouth) to -z, toward the game camera.
    public static partial class MapFeatureMeshes
    {
        const float DenFacing = -1f;

        static readonly Color DenPeeled    = new(0.80f, 0.70f, 0.50f); // wood a beaver has stripped of bark
        static readonly Color DenStickBark = new(0.36f, 0.29f, 0.22f);
        static readonly Color DenGreyWood  = new(0.55f, 0.53f, 0.50f); // long dead, weathered
        static readonly Color DenWetMud    = new(0.20f, 0.16f, 0.11f);
        static readonly Color DenMud       = new(0.34f, 0.27f, 0.19f);
        static readonly Color DenDryMud    = new(0.52f, 0.44f, 0.33f);
        static readonly Color DenEarth     = new(0.44f, 0.34f, 0.23f);
        static readonly Color DenShallow   = new(0.30f, 0.33f, 0.22f); // water over mud
        static readonly Color DenDeep      = new(0.06f, 0.13f, 0.14f);
        static readonly Color DenGator     = new(0.15f, 0.16f, 0.12f);
        static readonly Color DenLimestone = new(0.66f, 0.63f, 0.57f);
        static readonly Color DenGuano     = new(0.80f, 0.78f, 0.70f);
        static readonly Color DenBatWing   = new(0.10f, 0.08f, 0.07f);
        static readonly Color DenBatFur    = new(0.30f, 0.22f, 0.15f);
        static readonly Color DenAspenBark = new(0.82f, 0.82f, 0.74f);
        static readonly Color DenNestMud   = new(0.64f, 0.58f, 0.48f);

        // ---------- The works ----------

        // (each through DenOpaque: the map shader reads vertex alpha as a flag, horn, jaw or leaf)
        // The true beavers' dammed pond for the generic look; the giant beaver Castoroides, which ate
        // soft water plants and probably neither felled trees nor dammed, a reed-fringed marsh pond with
        // its heap of cut water plants; the docodont Castorocauda, otter-like, a stream whose banks
        // are holed with its burrows at the waterline
        static void FineBeaverPond(Builder b, System.Random rng, float size, bool sea, BioworkLook look)
        {
            int f = b.VertexCount;
            if (look.Is("castoroides_ohioensis")) DenMarshPond(b, rng, size, sea, look);
            else if (look.Is("castorocauda_lutrasimilis")) DenBurrowedStream(b, rng, size, sea, look);
            else DenBeaverPond(b, rng, size, sea);
            DenOpaque(b, f);
        }
        static void FineGatorHole(Builder b, System.Random rng, float size, bool sea, BioworkLook look)
        {
            int f = b.VertexCount;
            if (look.Is("rhamphosuchus_crassidens")) DenGharialBar(b, rng, size, sea, look);
            else DenGatorHole(b, rng, size, sea, DenGatorHoleOf(look));
            DenOpaque(b, f);
        }
        static void FineWallow(Builder b, System.Random rng, float size, bool sea, BioworkLook look)
        {
            int f = b.VertexCount;
            var form = DenWallowOf(look);
            switch (form.Kind)
            {
                case DenWallowKind.Waterhole: DenElephantWaterhole(b, rng, size, sea, form); break;
                case DenWallowKind.HippoPool: DenHippoPool(b, rng, size, sea, form); break;
                case DenWallowKind.DustBowl:  DenDustWallow(b, rng, size, sea, form); break;
                default: DenWallow(b, rng, size, sea, form); break;
            }
            DenOpaque(b, f);
        }
        // The cave for the generic roost and the vampire bat (which roosts in caves, its guano dark with
        // blood); the Eocene bats' trees (Icaronycteris clustered in a great hollow tree by the Green
        // River lakes, Palaeochiropteryx under the loose bark of drowned trees in the Messel lake,
        // hunting low over the water); the burrowing Vulcanops's fallen, rotting trunk riddled with its
        // burrows, the bats crawling on the forest floor
        static void FineBatRoost(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int f = b.VertexCount;
            if (look.Is("icaronycteris_index")) DenTreeRoost(b, rng, size, look);
            else if (look.Is("palaeochiropteryx_tupaiodon")) DenLakeSnagRoost(b, rng, size, look);
            else if (look.Is("vulcanops_jennyworthyae")) DenBurrowLog(b, rng, size, look);
            else DenBatRoost(b, rng, size, look.Is("desmodus_rotundus"));
            DenOpaque(b, f);
        }
        // Each burrower its own (DenBurrowWarren's runways and mixed mouths the generic, and for the
        // burrowers of the sea floor, which build a bioturbated seabed instead):
        //   Diictodon            helical burrows, each mouth at the heart of a spiral of dug earth
        //   Lystrosaurus         a few broad, flat-floored ramps sloping down, banked with spoil
        //   Oryctodromeus        one or two big S-curved ramps, the dinosaur's den at the end
        //   Thrinaxodon          a small linked warren in the red and green-grey Karoo mudstone
        //   Cistecephalus, Docofossor  molehills of fresh earth over raised tunnel ridges
        //   Epoicotherium        long winding furrows in loose sand, a sand-swimmer's
        //   Ceratogaulus         a pocket gopher's fan mounds in lines, their holes plugged
        //   Peltephilus          the armadillo's big burrows and its many little feeding probes
        //   Smutsia              termite mounds broken open by the pangolin, a burrow beneath one
        //   Mellivora            a burrow under a boulder, and fresh dig-outs everywhere
        //   Hystrix              burrows among the rocks of a hillside, dropped quills and gnawed bones
        //   Kryptobaatar         small burrows in rippled dune sand, crescent fans, tiny tracks
        //   Eopelobates          a rain pool's soft margin, the toads dug in backwards
        //   Megascolides         wet blue-grey clay by a seep, coiled casts and burrow holes
        //   Pneumodesmus         a bare Silurian crust, tiny holes and winding trails
        //   Magicicada           the emergence: a ground riddled with holes, mud turrets, cast skins
        //   Scarabaeus           dung pats and balls, brood burrows with their spoil
        static void FineBurrowWarren(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int f = b.VertexCount;
            if (look.Is("diictodon_feliceps")) DenSpiralWarren(b, rng, size, look);
            else if (look.Is("lystrosaurus_murrayi")) DenRampWarren(b, rng, size, look, 4, 0.22f, 0.04f, 0f);
            else if (look.Is("oryctodromeus_cubicularis")) DenRampWarren(b, rng, size, look, 2, 0.34f, 0.045f, 1f);
            else if (look.Is("thrinaxodon_liorhinus")) DenBurrowWarren(b, rng, size, look.Tint(new Color(0.50f, 0.32f, 0.24f), 0.04f), new Color(0.50f, 0.52f, 0.44f), 9, 0.8f);
            else if (look.Is("cistecephalus_microrhinus")) DenMolehills(b, rng, size, look.Tint(new Color(0.52f, 0.30f, 0.20f), 0.04f), 1f);
            else if (look.Is("docofossor_brachydactylus")) DenMolehills(b, rng, size, look.Tint(new Color(0.30f, 0.23f, 0.15f), 0.04f), 0.85f);
            else if (look.Is("epoicotherium_unicum")) DenSandFurrows(b, rng, size, look);
            else if (look.Is("ceratogaulus_hatcheri")) DenGopherMounds(b, rng, size, look);
            else if (look.Is("peltephilus_ferox")) DenArmadilloDigs(b, rng, size, look);
            else if (look.Is("smutsia_gigantea")) DenPangolinMounds(b, rng, size, look);
            else if (look.Is("mellivora_capensis")) DenBadgerDigs(b, rng, size, look);
            else if (look.Is("hystrix_cristata")) DenPorcupineRocks(b, rng, size, look);
            else if (look.Is("kryptobaatar_dashzevegi")) DenDuneBurrows(b, rng, size, look);
            else if (look.Is("eopelobates_wagneri")) DenToadPool(b, rng, size, look);
            else if (look.Is("megascolides_australis")) DenWormClay(b, rng, size, look);
            else if (look.Is("pneumodesmus_newmani")) DenCrustTrails(b, rng, size, look);
            else if (look.Is("magicicada_septendecim")) DenCicadaEmergence(b, rng, size, look);
            else if (look.Is("scarabaeus_sacer")) DenDungBurrows(b, rng, size, look);
            else DenBurrowWarren(b, rng, size, DenEarth, DenDryMud);
            DenOpaque(b, f);
        }
        // The flamingos' mudflat of mud-cone nests (the generic look, and the flamingo's with the birds
        // brooding on them); Maiasaura's colony on the upland plain, big earth mounds a body length
        // apart, each with its crater of eggs in rings or heaped over with rotting plants
        static void FineNestingGround(Builder b, System.Random rng, float size, BioworkLook look)
        {
            int f = b.VertexCount;
            if (look.Is("maiasaura_peeblesorum")) DenMoundColony(b, rng, size, look);
            else DenNestingGround(b, rng, size, look.Builder != null ? look.Tint(new Color(1.05f, 0.50f, 0.56f), 0.05f) : Color.clear);
            DenOpaque(b, f);
        }

        static void DenOpaque(Builder b, int from)
        {
            for (int i = from; i < b.VertexCount; i++) { var c = b.VertexColor(i); if (c.a != 1f) { c.a = 1f; b.SetVertexColor(i, c); } }
        }

        // Each work brings only the ground it makes (a pond and its banks, a mud pan, runways, a
        // whitened colony): a patch whose edge sinks just under the tile's own surface (DenEdge), so
        // the tile's ground shows round it, and no plants of its own: the tile's own plants are grown
        // round its footprint (Bioworks). The model is laid on the tile's ground, y 0 its surface,
        // which hides anything below it (so a pool can't be dug into it: the work's ground stands a
        // little above the tile, its water just under that).

        static void DenBeaverPond(Builder b, System.Random rng, float size, bool sea)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            // local frame: x across the valley, u downstream (toward the camera)
            Vector3 P(float x, float u, float y) => new Vector3(x, y, u * DenFacing);
            float B = 0.01f * s; // the banks stand this high, so the pond and stream can be sunk into them above the tile
            float damU = 0.24f * s, pondLevel = B - 0.004f * s, lowLevel = B - 0.007f * s;
            float DamAt(float x) => damU - 0.07f * s * (1f - Mathf.Clamp01((x / (0.4f * s)) * (x / (0.4f * s)))); // bowed upstream
            float Shore(float x, float u) => 0.34f * s * (0.85f + 0.3f * Mathf.PerlinNoise(seed + x * 3f, seed + u * 3f));
            float PondD(float x, float u) => Mathf.Sqrt(x * x * 0.8f + (u + 0.06f * s) * (u + 0.06f * s));
            float Meander(float u) => 0.025f * s * Mathf.Sin(u * 9f / s);
            // how much of the ground here is the beavers' (1) rather than the tile's (0): the pond and its
            // banks, the dam, the stream below it
            float M(float x, float u)
            {
                float wob = 0.18f * (DenNoise(seed + 30f, x * 6f / s, u * 6f / s) - 0.5f);
                float pond = u < DamAt(x) + 0.05f * s ? Mathf.InverseLerp(1.42f, 1.08f, PondD(x, u) / Shore(x, u) + wob) : 0f;
                float dam = Mathf.InverseLerp(0.09f * s, 0.05f * s, Mathf.Abs(u - DamAt(x))) * Mathf.InverseLerp(0.5f * s, 0.42f * s, Mathf.Abs(x));
                float stream = u > DamAt(x) ? Mathf.InverseLerp(0.1f * s, 0.045f * s, Mathf.Abs(x - Meander(u)) + wob * 0.05f * s) * Mathf.InverseLerp(0.62f * s, 0.5f * s, u) : 0f;
                return Mathf.Max(pond, Mathf.Max(dam, stream));
            }
            float H(float x, float u)
            {
                float h = B + 0.003f * s * DenNoise(seed, x * 4f / s, u * 4f / s);
                if (u < DamAt(x)) // the pond basin above the dam
                {
                    float bowl = Mathf.Clamp01(1f - PondD(x, u) / Shore(x, u));
                    h = Mathf.Lerp(h, B - 0.009f * s, Mathf.SmoothStep(0f, 1f, bowl * 1.6f));
                }
                else // the stream's bed below it
                {
                    float d = x - Meander(u);
                    h = Mathf.Lerp(h, B - 0.0095f * s, Mathf.Exp(-d * d / (0.0016f * s * s)));
                }
                return DenEdge(h, M(x, u), s);
            }
            Color C(float x, float u, float y)
            {
                float n = DenNoise(seed + 9f, x * 14f / s, u * 14f / s);
                if (u > DamAt(x) + 0.02f * s) return y < lowLevel + 0.002f * s ? Color.Lerp(DenWetMud, DenMud, n) : Color.Lerp(DenMud, DenDryMud, 0.5f * n + 0.5f * Mathf.Clamp01(1f - M(x, u) * 2f));
                if (y < pondLevel + 0.002f * s) return Color.Lerp(DenWetMud, DenMud, n);
                // the banks: trodden mud, drier up the slope and out to where they meet the tile's ground
                var bank = Color.Lerp(Color.Lerp(DenMud, DenEarth, n), DenDryMud, Mathf.InverseLerp(pondLevel, B + 0.003f * s, y) * 0.5f);
                return Color.Lerp(DenDryMud, bank, Mathf.Clamp01(M(x, u) * 2f));
            }
            float Gy(float x, float u) => Mathf.Max(H(x, u), 0f); // on the work's ground or the tile's
            if (!sea)
            {
                DenGround(b, 0.75f * s, 80, 200, (x, z) => H(x, z * DenFacing), (x, z, y) => C(x, z * DenFacing, y));
                DenWater(b, 0.75f * s, pondLevel, (x, z) => H(x, z * DenFacing), (x, z) => z * DenFacing < DamAt(x) + 0.03f * s && PondD(x, z * DenFacing) < Shore(x, z * DenFacing));
                DenWater(b, 0.75f * s, lowLevel, (x, z) => H(x, z * DenFacing), (x, z) => z * DenFacing > DamAt(x) - 0.03f * s && Mathf.Abs(x - Meander(z * DenFacing)) < 0.035f * s && M(x, z * DenFacing) > 0.9f);
                // the dam: a mud bank along the curve, faced with sticks
                var line = new List<Vector3>();
                for (int i = 0; i <= 24; i++)
                {
                    float x = Mathf.Lerp(-0.42f, 0.42f, i / 24f) * s;
                    line.Add(P(x, DamAt(x), 0f));
                }
                DenRidge(b, rng, line, 0.045f * s, pondLevel + 0.011f * s, -0.004f * s, seed, DenMud, DenWetMud);
                for (int k = 0; k < 280; k++)
                {
                    float x = Range(rng, -0.39f, 0.39f) * s, along = Range(rng, -0.03f, 0.045f) * s;
                    float u = DamAt(x) + along;
                    float y = pondLevel + 0.011f * s - 0.5f * Mathf.Max(0f, along) + Range(rng, -0.005f, 0.003f) * s;
                    // most sticks lie with the flow, butt end upstream; some across, piled on top
                    bool across = rng.NextDouble() < 0.35;
                    float len = Range(rng, 0.04f, 0.1f) * s;
                    var dir = across ? new Vector3(1f, Range(rng, -0.1f, 0.1f), Range(rng, -0.3f, 0.3f))
                                     : new Vector3(Range(rng, -0.4f, 0.4f), Range(rng, -0.3f, -0.05f), DenFacing);
                    dir = dir.normalized * len;
                    var mid = P(x, u, y);
                    bool peeled = rng.NextDouble() < 0.55;
                    DenStick(b, rng, mid - dir * 0.5f, mid + dir * 0.5f, Range(rng, 0.0025f, 0.005f) * s, peeled ? DenPeeled : DenStickBark);
                }
            }
            // the lodge: a dome of mud and sticks out in the pond, a little off centre
            float lr = 0.12f * s, lh = 0.085f * s;
            var lodge = P(0.08f * s, -0.12f * s, sea ? -0.02f * s : B - 0.009f * s);
            DenDome(b, rng, lodge, lr, lh, 28, 18, seed + 20f, DenMud, DenStickBark);
            for (int k = 0; k < 200; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), up = Mathf.Sqrt(Range(rng, 0.05f, 1f));
                float ring = Mathf.Sqrt(1f - up * up);
                var n = new Vector3(Mathf.Cos(a) * ring, up, Mathf.Sin(a) * ring);
                var on = lodge + new Vector3(n.x * lr, n.y * lh, n.z * lr) * 1.01f;
                if (on.y < (sea ? 0f : pondLevel) - 0.003f * s) continue;
                var tangent = Vector3.Cross(n, Random3Den(rng)).normalized * Range(rng, 0.035f, 0.09f) * s;
                DenStick(b, rng, on - tangent * 0.5f, on + tangent * 0.5f + n * Range(rng, -0.004f, 0.01f) * s,
                         Range(rng, 0.0025f, 0.005f) * s, rng.NextDouble() < 0.4 ? DenPeeled : DenStickBark);
            }
            // the food cache: branches pushed into the pond bed beside the lodge, their tops out of the water
            var cache = lodge + P(-0.13f * s, 0.02f * s, 0f) - new Vector3(0f, lodge.y, 0f);
            for (int k = 0; k < 40; k++)
            {
                var foot = cache + new Vector3(Range(rng, -0.045f, 0.045f) * s, (sea ? 0f : pondLevel) - 0.012f * s, Range(rng, -0.035f, 0.035f) * s);
                var tip = foot + new Vector3(Range(rng, -0.6f, 0.6f), Range(rng, 0.3f, 0.8f), Range(rng, -0.6f, 0.6f)).normalized * Range(rng, 0.05f, 0.1f) * s;
                DenStick(b, rng, foot, tip, 0.003f * s, DenStickBark);
                DenStick(b, rng, Vector3.Lerp(foot, tip, 0.6f), tip + new Vector3(Range(rng, -0.03f, 0.03f), 0.01f, Range(rng, -0.03f, 0.03f)) * s, 0.0015f * s, DenStickBark * 1.1f);
            }
            // drowned trees: grey snags standing in the flooded ground (the pond killed them)
            for (int k = 0, placed = 0; k < 40 && placed < 4; k++)
            {
                float x = Range(rng, -0.28f, 0.26f) * s, u = Range(rng, -0.34f, 0.08f) * s;
                if (!sea && (u > DamAt(x) - 0.04f * s || M(x, u) < 0.8f)) continue;
                var at = P(x, u, 0f);
                if ((at - new Vector3(lodge.x, 0f, lodge.z)).magnitude < 0.17f * s) continue;
                DenSnag(b, rng, at + Vector3.up * ((sea ? 0f : pondLevel) - 0.01f * s), Range(rng, 0.2f, 0.32f) * s, DenGreyWood);
                placed++;
            }
            if (sea) return;
            // the beavers' felling round the shore: gnawed stumps with chips, trunks felled toward the water
            int stumps = 0, felled = 0;
            for (int k = 0; k < 600 && (stumps < 9 || felled < 3); k++)
            {
                float x = Range(rng, -0.6f, 0.6f) * s, u = Range(rng, -0.6f, 0.3f) * s;
                float shore = PondD(x, u) / Shore(x, u);
                if (u > DamAt(x) - 0.07f * s || shore < 1.0f || shore > 1.55f || x * x + u * u > 0.36f * s * s) continue;
                var at = P(x, u, Gy(x, u));
                if (stumps < 9) { DenStump(b, rng, at, Range(rng, 0.014f, 0.022f) * s, s); stumps++; }
                else
                {
                    // felled toward the water, the chewed point at the stump end
                    var toward = new Vector3(-x, 0f, -(u + 0.06f * s) * DenFacing).normalized;
                    DenLog(b, rng, at, toward, Range(rng, 0.16f, 0.24f) * s, Range(rng, 0.011f, 0.016f) * s, DenAspenBark, true);
                    felled++;
                }
            }
        }

        // The giant beaver's marsh: an open pond in a belt of reeds and cattails, water plants floating
        // on it, a matted heap of cut reed and pondweed at the shore where it fed (no sticks, no dam,
        // no felled trees), its burrow in the bank, the great beaver swimming
        static void DenMarshPond(Builder b, System.Random rng, float size, bool sea, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f), B = sea ? 0f : 0.01f * s, level = B - 0.004f * s;
            float P0 = 0.34f * s;
            float poolR(float a) => P0 * (0.78f + 0.4f * Mathf.PerlinNoise(seed + Mathf.Cos(a) * 1.2f, seed + Mathf.Sin(a) * 1.2f));
            float T(float x, float z) => (Mathf.Sqrt(x * x + z * z) - poolR(Mathf.Atan2(z, x))) / (0.1f * s);
            float M(float x, float z) => Mathf.InverseLerp(2.2f, 1.6f, T(x, z) + 0.6f * (DenNoise(seed + 30f, x * 6f / s, z * 6f / s) - 0.5f));
            float H(float x, float z)
            {
                float t = T(x, z), h = B + 0.002f * s * DenNoise(seed, x * 6f / s, z * 6f / s);
                if (t < 0f) h = Mathf.Lerp(level - 0.001f * s, 0.001f * s, Mathf.SmoothStep(0f, 1f, -t * 1.2f));
                else if (t < 1f) h = Mathf.Lerp(level - 0.001f * s, h, Mathf.SmoothStep(0f, 1f, t)); // the marshy shallows
                return DenEdge(h, M(x, z) * 1.5f, s);
            }
            Color C(float x, float z, float y)
            {
                float n = DenNoise(seed + 5f, x * 16f / s, z * 16f / s);
                if (y < level + 0.002f * s) return Color.Lerp(DenWetMud, DenMud, n);
                return Color.Lerp(Color.Lerp(DenMud, new Color(0.34f, 0.32f, 0.20f), n), DenDryMud, 0.25f); // sedge-meadow mud
            }
            float Gy(float x, float z) => sea ? 0.002f * s : Mathf.Max(H(x, z), level);
            if (!sea)
            {
                DenGround(b, 0.7f * s, 56, 150, H, C);
                DenWater(b, 0.7f * s, level, H, (x, z) => T(x, z) < 1.2f, new Color(0.26f, 0.30f, 0.22f), new Color(0.07f, 0.13f, 0.12f));
            }
            // the reed belt: clumps of reeds and cattails in the shallows and along the shore
            var reed = look.Tint(new Color(0.42f, 0.50f, 0.22f), 0.05f);
            for (int k = 0, clumps = 0; k < 600 && clumps < 50; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), r = poolR(a) + Range(rng, -0.05f, 0.09f) * s;
                if (r > 0.56f * s || DenNoise(seed + 70f, Mathf.Cos(a) * 3f, Mathf.Sin(a) * 3f) < 0.42f) continue;
                var c = new Vector3(Mathf.Cos(a) * r, 0f, Mathf.Sin(a) * r);
                for (int j = 0; j < 8; j++)
                {
                    var foot = c + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.022f * s;
                    foot.y = Gy(foot.x, foot.z) - 0.003f * s;
                    var tip = foot + new Vector3(Range(rng, -0.15f, 0.15f), 1f, Range(rng, -0.15f, 0.15f)).normalized * Range(rng, 0.07f, 0.12f) * s;
                    DenRod(b, foot, tip, 0.0022f * s, 0.0008f * s, Shade(rng, j % 3 == 0 ? reed * 1.25f : reed, 0.12f), Range(rng, 0f, 1f));
                    if (j % 4 == 0) // the cattail's brown head
                        DenRod(b, Vector3.Lerp(foot, tip, 0.72f), Vector3.Lerp(foot, tip, 0.86f), 0.0045f * s, 0.0045f * s, new Color(0.36f, 0.24f, 0.14f), 0f);
                }
                clumps++;
            }
            // water plants on the open water
            for (int k = 0, placed = 0; k < 500 && placed < 60; k++)
            {
                float x = Range(rng, -0.4f, 0.4f) * s, z = Range(rng, -0.4f, 0.4f) * s;
                if (T(x, z) > -0.1f || DenNoise(seed + 61f, x * 7f / s, z * 7f / s) < 0.55f) continue;
                DenPad(b, rng, new Vector3(x, level + 0.0006f * s, z), Range(rng, 0.01f, 0.017f) * s, Color.Lerp(new Color(0.24f, 0.40f, 0.16f), new Color(0.36f, 0.46f, 0.18f), Range(rng, 0f, 1f)));
                placed++;
            }
            // the heap of cut reed and pondweed at the shore, matted and yellowing
            float ha = Range(rng, 0f, Mathf.PI * 2f);
            var heap = new Vector3(Mathf.Cos(ha), 0f, Mathf.Sin(ha)) * poolR(ha) * 0.98f;
            heap.y = Gy(heap.x, heap.z) - 0.004f * s;
            var straw = new Color(0.60f, 0.56f, 0.30f);
            DenDome(b, rng, heap, 0.075f * s, 0.03f * s, 20, 7, seed + 7f, Color.Lerp(straw, DenMud, 0.4f), new Color(0.40f, 0.44f, 0.20f));
            for (int k = 0; k < 60; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), up = Mathf.Sqrt(Range(rng, 0.1f, 1f)), ring = Mathf.Sqrt(1f - up * up);
                var on = heap + new Vector3(Mathf.Cos(a) * ring * 0.075f * s, up * 0.03f * s, Mathf.Sin(a) * ring * 0.075f * s);
                var d = new Vector3(Range(rng, -1f, 1f), Range(rng, -0.2f, 0.2f), Range(rng, -1f, 1f)).normalized * Range(rng, 0.03f, 0.06f) * s;
                DenRod(b, on - d * 0.5f, on + d * 0.5f, 0.0018f * s, 0.0012f * s, Shade(rng, rng.NextDouble() < 0.5 ? straw : reed, 0.12f), Range(rng, 0f, 1f));
            }
            // its burrow in the bank beside the heap
            var burrowAt = new Vector3(Mathf.Cos(ha + 0.5f), 0f, Mathf.Sin(ha + 0.5f)) * (poolR(ha + 0.5f) + 0.08f * s);
            burrowAt.y = Gy(burrowAt.x, burrowAt.z);
            DenSpoilFan(b, rng, burrowAt, 0.065f * s, ha + 0.5f + Mathf.PI, s);
            // the bear-sized beaver swimming, head and back out of the water
            float sa = ha + Mathf.PI + Range(rng, -0.5f, 0.5f);
            var swim = new Vector3(Mathf.Cos(sa), 0f, Mathf.Sin(sa)) * P0 * 0.35f;
            DenSwimmer(b, rng, swim + Vector3.up * level, sa + Mathf.PI * 0.5f, 0.16f * s, look.Tint(new Color(0.30f, 0.20f, 0.12f), 0.05f), 0.25f);
        }

        // Castorocauda's stream: a winding stream between steep earth banks, the docodont's burrows
        // opening in the bank faces at the waterline, a second way out on the bank top in its fan of
        // dug earth, slide marks worn down to the water, and the swimmers with their flat scaly tails
        static void DenBurrowedStream(Builder b, System.Random rng, float size, bool sea, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f), B = sea ? 0f : 0.016f * s, level = B - 0.011f * s;
            float th = Range(rng, 0.3f, 0.8f), ph = Range(rng, 0f, 6f);
            var along = new Vector3(Mathf.Cos(th), 0f, Mathf.Sin(th));
            var across = new Vector3(-along.z, 0f, along.x);
            float U(float wx, float wz) => wx * along.x + wz * along.z;
            float X(float wx, float wz) => wx * across.x + wz * across.z;
            float Mid(float u) => 0.12f * s * Mathf.Sin(u * 4.5f / s + ph);
            float halfW = 0.085f * s;
            float M(float x, float u)
            {
                float wob = 0.35f * (DenNoise(seed + 30f, x * 5f / s, u * 5f / s) - 0.5f);
                return Mathf.InverseLerp(2.6f, 2f, Mathf.Abs(x - Mid(u)) / halfW + wob) * Mathf.InverseLerp(0.7f * s, 0.6f * s, Mathf.Sqrt(x * x + u * u) + wob * 0.2f * s);
            }
            float Hl(float x, float u)
            {
                float t = Mathf.Abs(x - Mid(u)) / halfW;
                float h = B + 0.002f * s * DenNoise(seed, x * 6f / s, u * 6f / s);
                if (t < 1.25f) h = Mathf.Lerp(level - 0.004f * s, h, Mathf.SmoothStep(0.9f, 1.2f, t)); // steep cut banks
                return DenEdge(h, M(x, u) * 1.5f, s);
            }
            float H(float wx, float wz) => Hl(X(wx, wz), U(wx, wz));
            var bankC = look.Tint(new Color(0.30f, 0.29f, 0.19f), 0.05f);
            Color C(float wx, float wz, float y)
            {
                float x = X(wx, wz), u = U(wx, wz), n = DenNoise(seed + 6f, x * 20f / s, u * 20f / s);
                if (y < level + 0.003f * s) return Color.Lerp(DenWetMud, DenMud, n);
                if (y < B - 0.002f * s) return Color.Lerp(DenMud, bankC, n) * 0.85f; // the bank faces
                return Color.Lerp(bankC, new Color(0.26f, 0.30f, 0.17f), n * 0.6f); // fern-shaded loam
            }
            float Gy(float wx, float wz) => Mathf.Max(H(wx, wz), 0f);
            if (!sea)
            {
                DenGround(b, 0.7f * s, 56, 150, H, C);
                DenWater(b, 0.7f * s, level, H, (wx, wz) => M(X(wx, wz), U(wx, wz)) > 0.5f, new Color(0.20f, 0.27f, 0.25f), new Color(0.05f, 0.11f, 0.12f));
            }
            // the burrows: in the bank faces just above the water, each with its slide and a bolt-hole up top
            for (int k = 0; k < 6; k++)
            {
                float u = Mathf.Lerp(-0.42f, 0.42f, (k + Range(rng, 0.2f, 0.8f)) / 6f) * s, sd = (k & 1) == 0 ? 1f : -1f;
                float x = Mid(u) + sd * halfW * 1.08f;
                var at = along * u + across * x;
                at.y = Mathf.Max(Hl(x, u), level + 0.003f * s);
                var n = (-across * sd + Vector3.up * 0.25f).normalized;
                DenHole(b, at - across * sd * 0.002f * s, n, 0.013f * s, along);
                // the slide: a dark wet strip from the hole down into the water
                var dn = -across * sd * 0.022f * s - Vector3.up * 0.004f * s;
                b.AddQuad(at - along * 0.006f * s + Vector3.up * 0.0005f * s, at + along * 0.006f * s + Vector3.up * 0.0005f * s, at + along * 0.007f * s + dn, at - along * 0.007f * s + dn, DenWetMud * 0.8f, at - Vector3.up * s);
                var top = along * (u + Range(rng, -0.03f, 0.03f) * s) + across * (x + sd * 0.07f * s);
                top.y = Gy(top.x, top.z);
                DenSpoilFan(b, rng, top, 0.045f * s, th + (sd > 0 ? -1f : 1f) * Mathf.PI * 0.5f, s);
            }
            // the swimmers
            var fur = look.Tint(new Color(0.30f, 0.24f, 0.17f), 0.05f);
            for (int k = 0; k < 2; k++)
            {
                float u = Range(rng, -0.25f, 0.25f) * s;
                var at = along * u + across * Mid(u) + Vector3.up * level;
                DenSwimmer(b, rng, at, th + (k == 0 ? 0f : Mathf.PI) + Range(rng, -0.3f, 0.3f), 0.1f * s, fur, 0.35f);
            }
        }

        // A furry swimmer at the surface (a beaver, a docodont): back and head out of the water, the
        // flat paddle of a tail trailing; `tail` its tail's breadth against its length
        static void DenSwimmer(Builder b, System.Random rng, Vector3 at, float heading, float len, Color fur, float tail)
        {
            var f = new Vector3(Mathf.Cos(heading), 0f, Mathf.Sin(heading));
            var side = new Vector3(-f.z, 0f, f.x);
            DenDome(b, rng, at - f * len * 0.05f - Vector3.up * len * 0.03f, len * 0.22f, len * 0.11f, 12, 4, Range(rng, 0f, 50f), fur, fur * 0.8f);
            var head = at + f * len * 0.25f;
            AddBlob(b, rng, head + Vector3.up * len * 0.02f, len * 0.09f, 0.7f, 0, fur * 0.9f);
            AddBlob(b, rng, head + f * len * 0.07f + Vector3.up * len * 0.02f, len * 0.05f, 0.7f, 0, fur * 0.7f);
            // the flat scaly tail, just awash behind it, and its wake
            var t0 = at - f * len * 0.26f + Vector3.up * len * 0.005f;
            var t1 = t0 - f * len * 0.28f;
            var scale = new Color(0.20f, 0.17f, 0.14f);
            b.AddQuad(t0 - side * len * tail * 0.25f, t0 + side * len * tail * 0.25f, t1 + side * len * tail * 0.35f, t1 - side * len * tail * 0.35f, scale, t0 - Vector3.up * len);
            for (int k = -1; k <= 1; k += 2)
            {
                var w0 = head + f * len * 0.08f + Vector3.up * len * 0.002f;
                var w1 = at - f * len * 0.5f + side * k * len * 0.3f + Vector3.up * len * 0.002f;
                b.AddQuad(w0, w0 + side * k * len * 0.02f, w1 + side * k * len * 0.03f, w1, new Color(0.55f, 0.60f, 0.56f), w0 - Vector3.up * len);
            }
        }

        // How a crocodilian builds its hole (DenGatorHole): the pool's width and depth against an
        // alligator's, the builder's length and body, the banks and water, and what lies about it
        sealed class DenHoleForm
        {
            public float Pool = 1f, Depth = 1f, Len = 0.3f;
            public DenCroc Croc = DenCroc.Alligator;
            public Color Bank = DenMud, Trodden = DenEarth, Shallow = DenShallow, Deep = DenDeep;
            public int Slides = 3;
            public bool Basker = true, Afloat = true, Turtles = true;
            public bool Creek, Oysters, Mats, Litter, Snag, Shells;
        }

        // A crocodilian's body (DenAlligator): its snout's breadth and length and its head's depth
        // against an alligator's, whether it stands up on its legs, the colour of its back
        struct DenCroc
        {
            public float SnoutW, SnoutL, Deep;
            public bool Upright;
            public Color Back;
            public static DenCroc Alligator => new() { SnoutW = 1f, SnoutL = 1f, Deep = 1f, Back = DenGator };
        }

        // Each crocodilian's hole its own: the alligator's deep marsh pool (and the generic one);
        // Deinosuchus's broad brackish pool on a tidal creek, oyster clumps on its rim and sea
        // turtles' shells on the bank; Purussaurus's huge blackwater pool in the flooded forest;
        // Mourasuchus's wide, shallow straining pond, mudbanks breaking its surface and floating
        // plants on it; the land-hunting Boverisuchus's small forest puddle, the hoofed croc standing
        // tall on the leaf litter by it; the gharial-like Rhamphosuchus no hole but a river's sandbar
        static DenHoleForm DenGatorHoleOf(BioworkLook look)
        {
            var f = new DenHoleForm();
            if (look.Is("deinosuchus_riograndensis"))
            {
                f.Pool = 1.3f; f.Len = 0.48f; f.Slides = 4; f.Creek = true; f.Oysters = true; f.Shells = true; f.Turtles = false;
                f.Croc.SnoutW = 1.2f; f.Croc.Back = new Color(0.20f, 0.20f, 0.17f);
                f.Bank = new Color(0.46f, 0.43f, 0.36f); f.Trodden = new Color(0.62f, 0.58f, 0.46f); // estuarine sand and silt
                f.Shallow = new Color(0.30f, 0.36f, 0.32f); f.Deep = new Color(0.07f, 0.17f, 0.19f);
            }
            else if (look.Is("purussaurus_brasiliensis"))
            {
                f.Pool = 1.38f; f.Depth = 1.2f; f.Len = 0.52f; f.Slides = 4; f.Snag = true;
                f.Croc.SnoutW = 1.4f; f.Croc.Back = new Color(0.17f, 0.15f, 0.11f);
                f.Bank = new Color(0.40f, 0.24f, 0.15f); f.Trodden = new Color(0.50f, 0.33f, 0.21f); // red Amazon clay
                f.Shallow = new Color(0.36f, 0.24f, 0.12f); f.Deep = new Color(0.11f, 0.06f, 0.03f);  // tea-dark blackwater
            }
            else if (look.Is("mourasuchus_arendsi"))
            {
                f.Pool = 1.5f; f.Depth = 0.25f; f.Len = 0.44f; f.Slides = 2; f.Mats = true; f.Basker = false; f.Turtles = false;
                f.Croc.SnoutW = 1.9f; f.Croc.SnoutL = 1.35f; f.Croc.Deep = 0.5f; f.Croc.Back = new Color(0.22f, 0.21f, 0.14f); // the flat duck bill
                f.Bank = new Color(0.36f, 0.31f, 0.20f); f.Trodden = new Color(0.46f, 0.40f, 0.27f);
                f.Shallow = new Color(0.31f, 0.30f, 0.18f); f.Deep = new Color(0.20f, 0.22f, 0.13f);
            }
            else if (look.Is("boverisuchus_magnifrontis"))
            {
                f.Pool = 0.65f; f.Depth = 0.7f; f.Len = 0.34f; f.Slides = 1; f.Afloat = false; f.Turtles = false; f.Litter = true;
                f.Croc.SnoutW = 0.6f; f.Croc.Deep = 1.6f; f.Croc.Upright = true; f.Croc.Back = new Color(0.27f, 0.22f, 0.15f);
                f.Bank = new Color(0.26f, 0.20f, 0.13f); f.Trodden = new Color(0.33f, 0.25f, 0.15f); // forest loam
            }
            f.Croc.Back = look.Tint(f.Croc.Back, 0.06f);
            f.Bank = look.Tint(f.Bank, 0.05f);
            return f;
        }

        static void DenGatorHole(Builder b, System.Random rng, float size, bool sea, DenHoleForm form)
        {
            float s = size, seed = Range(rng, 0f, 100f), B = sea ? 0f : 0.012f * s, level = B - 0.004f * s;
            float P0 = 0.25f * s * form.Pool;
            float poolR(float a) => P0 * (0.85f + 0.3f * Mathf.PerlinNoise(seed + Mathf.Cos(a) * 1.5f, seed + Mathf.Sin(a) * 1.5f));
            var slides = new List<float>();
            for (int k = form.Slides + rng.Next(0, 2); k > 0; k--) slides.Add(Range(rng, 0f, Mathf.PI * 2f));
            float SlideAt(float a)
            {
                float best = 0f;
                foreach (var sa in slides) best = Mathf.Max(best, Mathf.Exp(-Mathf.Pow(Mathf.DeltaAngle(a * Mathf.Rad2Deg, sa * Mathf.Rad2Deg) / 6f, 2f)));
                return best;
            }
            // a tidal creek winding from the pool out of the tile (Deinosuchus's estuary)
            float creekA = slides[0] + Mathf.PI * 0.8f;
            var creekDir = new Vector2(Mathf.Cos(creekA), Mathf.Sin(creekA));
            float Creek(float x, float z)
            {
                if (!form.Creek) return 0f;
                float along = x * creekDir.x + z * creekDir.y, across = -x * creekDir.y + z * creekDir.x;
                if (along < P0 * 0.6f) return 0f;
                float d = across - 0.03f * s * Mathf.Sin(along * 14f / s + seed);
                return Mathf.Exp(-d * d / (0.0011f * s * s)) * Mathf.InverseLerp(0.66f * s, 0.56f * s, along);
            }
            // 0 at the waterline, 1 up the bank
            float bankW = 0.09f * s * Mathf.Lerp(1f, form.Pool, 0.5f);
            float T(float x, float z) => (Mathf.Sqrt(x * x + z * z) - poolR(Mathf.Atan2(z, x))) / bankW;
            // the gator's own ground: the hole and its banks, worn bare where it slides in
            float M(float x, float z)
            {
                float t = T(x, z) + 0.5f * (DenNoise(seed + 30f, x * 7f / s, z * 7f / s) - 0.5f);
                return Mathf.Max(Mathf.Max(Mathf.InverseLerp(1.9f, 1.3f, t), SlideAt(Mathf.Atan2(z, x)) * Mathf.InverseLerp(3f, 2.2f, t)), Creek(x, z) * 1.6f);
            }
            float bottom = Mathf.Lerp(level, 0.001f * s, form.Depth);
            float H(float x, float z)
            {
                float a = Mathf.Atan2(z, x), t = T(x, z);
                float h = B + 0.002f * s * DenNoise(seed, x * 6f / s, z * 6f / s);
                if (t < 0f)
                {
                    h = Mathf.Lerp(level, bottom, Mathf.SmoothStep(0f, 1f, -t * 1.5f)); // the deep hole
                    if (form.Mats) // mudbanks just breaking the shallow pond's surface
                        h += 0.006f * s * Mathf.Max(0f, DenNoise(seed + 44f, x * 6f / s, z * 6f / s) - 0.55f) * 3f;
                }
                else if (t < 1f) h = Mathf.Lerp(level, h + 0.002f * s, Mathf.SmoothStep(0f, 1f, t)) - 0.002f * s * SlideAt(a) * (1f - t);
                else h += 0.002f * s - 0.0015f * s * SlideAt(a) * Mathf.Clamp01(2f - t);
                h = Mathf.Lerp(h, level - 0.003f * s, Mathf.Clamp01(Creek(x, z) * 1.3f));
                return DenEdge(h, M(x, z) * 1.5f, s);
            }
            Color C(float x, float z, float y)
            {
                float a = Mathf.Atan2(z, x), t = T(x, z);
                float n = DenNoise(seed + 5f, x * 16f / s, z * 16f / s);
                if (t < 1.1f || SlideAt(a) > 0.5f && t < 2f || Creek(x, z) > 0.4f) return Color.Lerp(DenWetMud, form.Bank, Mathf.Clamp01(t) * 0.8f + 0.2f * n);
                return Color.Lerp(form.Bank, form.Trodden, 0.3f + 0.5f * n); // the trampled bank above
            }
            float R = Mathf.Max(0.6f, 0.42f + 0.18f * form.Pool) * s;
            if (!sea)
            {
                DenGround(b, R, 48, 140, H, C);
                DenWater(b, R, level, H, (x, z) => M(x, z) > 0.5f && (T(x, z) < 0.6f || Creek(x, z) > 0.4f), form.Shallow, form.Deep);
            }
            float Gy(float x, float z) => sea ? 0.002f * s : Mathf.Max(H(x, z), 0f);
            // one hauled out on a slide, its tail toward the water (the hoofed croc farther off, up on
            // its legs, its narrow trackway leading back to the water); one afloat
            float sa0 = slides[0], br = poolR(sa0) + (form.Croc.Upright ? 0.17f : 0.05f) * s * Mathf.Lerp(1f, form.Pool, 0.5f);
            var bank = new Vector3(Mathf.Cos(sa0) * br, 0f, Mathf.Sin(sa0) * br);
            bank.y = Gy(bank.x, bank.z);
            var outward = new Vector3(Mathf.Cos(sa0), 0f, Mathf.Sin(sa0));
            if (form.Basker)
            {
                var facing = form.Croc.Upright ? new Vector3(Mathf.Cos(sa0 + 1.2f), 0f, Mathf.Sin(sa0 + 1.2f)) : outward;
                DenAlligator(b, rng, bank, facing, form.Len * s, -1f, form.Croc);
            }
            if (form.Croc.Upright) // tracks: feet set under the body, a narrow gauge, no tail drag
                for (int k = 0; k < 16; k++)
                {
                    float r = poolR(sa0) + Range(rng, 0.01f, 0.13f) * s;
                    var side = new Vector3(-outward.z, 0f, outward.x) * ((k & 1) == 0 ? 0.012f : -0.012f) * s;
                    var at = outward * r + side;
                    at.y = Gy(at.x, at.z) + 0.0008f * s;
                    DenPrint(b, rng, at, 0.006f * s, 1.3f, sa0 + Mathf.PI, false);
                }
            float fa = sa0 + Range(rng, 1.8f, 3.2f);
            if (form.Afloat)
            {
                var afloat = new Vector3(Mathf.Cos(fa), 0f, Mathf.Sin(fa)) * 0.1f * s * form.Pool;
                DenAlligator(b, rng, afloat + Vector3.up * level, new Vector3(Mathf.Cos(fa + 1.4f), 0f, Mathf.Sin(fa + 1.4f)), form.Len * 0.9f * s, level, form.Croc);
            }
            if (form.Mats) // the second straining in the shallows, and rafts of floating plants
            {
                float ma = fa + Range(rng, 2f, 2.6f);
                var shallows = new Vector3(Mathf.Cos(ma), 0f, Mathf.Sin(ma)) * poolR(ma) * 0.62f;
                DenAlligator(b, rng, shallows + Vector3.up * level, new Vector3(Mathf.Cos(ma - 1.6f), 0f, Mathf.Sin(ma - 1.6f)), form.Len * 0.8f * s, level, form.Croc);
                for (int k = 0, placed = 0; k < 600 && placed < 110; k++)
                {
                    float x = Range(rng, -0.5f, 0.5f) * s, z = Range(rng, -0.5f, 0.5f) * s;
                    if (T(x, z) > -0.08f || H(x, z) > level - 0.0005f * s || DenNoise(seed + 60f, x * 8f / s, z * 8f / s) < 0.5f) continue;
                    DenPad(b, rng, new Vector3(x, level + 0.0006f * s, z), Range(rng, 0.008f, 0.016f) * s, Color.Lerp(new Color(0.26f, 0.42f, 0.14f), new Color(0.44f, 0.52f, 0.20f), Range(rng, 0f, 1f)));
                    placed++;
                }
            }
            float la = sa0 + Mathf.PI * Range(rng, 0.7f, 1.3f);
            var logAt = new Vector3(Mathf.Cos(la), 0f, Mathf.Sin(la)) * (poolR(la) - 0.03f * s) + Vector3.up * (level - 0.003f * s);
            var logDir = new Vector3(-Mathf.Sin(la), 0f, Mathf.Cos(la));
            if (form.Turtles) // a half-sunk log with turtles basking on it
            {
                DenLog(b, rng, logAt - logDir * 0.07f * s, logDir, 0.15f * s, 0.011f * s, DenGreyWood * 0.8f, false);
                for (int k = 0; k < 3; k++)
                    DenTurtle(b, rng, logAt + logDir * Range(rng, -0.05f, 0.06f) * s + Vector3.up * 0.009f * s, 0.016f * s);
            }
            if (form.Snag) // a drowned tree of the flooded forest standing in the pool
                DenSnag(b, rng, new Vector3(Mathf.Cos(la + 0.6f), 0f, Mathf.Sin(la + 0.6f)) * poolR(la + 0.6f) * 0.55f + Vector3.up * (level - 0.01f * s), 0.34f * s, DenGreyWood * 0.75f);
            if (form.Shells) // the big gator's leavings: sea turtles' shells, bleached, on the bank
                for (int k = 0; k < 3; k++)
                {
                    float a = sa0 + Range(rng, 0.8f, 5.4f), r = poolR(a) + Range(rng, 0.04f, 0.1f) * s;
                    var at = new Vector3(Mathf.Cos(a) * r, 0f, Mathf.Sin(a) * r);
                    at.y = Gy(at.x, at.z);
                    DenDome(b, rng, at, Range(rng, 0.022f, 0.03f) * s, 0.012f * s, 14, 5, Range(rng, 0f, 50f), new Color(0.80f, 0.76f, 0.66f), new Color(0.62f, 0.56f, 0.44f));
                }
            if (form.Oysters) // oyster clumps along the waterline of the brackish pool
                for (int k = 0; k < 9; k++)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), r = poolR(a) + Range(rng, -0.01f, 0.012f) * s;
                    for (int j = 0; j < 5; j++)
                    {
                        var at = new Vector3(Mathf.Cos(a) * r, 0f, Mathf.Sin(a) * r) + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.012f * s;
                        at.y = Mathf.Max(Gy(at.x, at.z), level) - 0.002f * s;
                        AddRock(b, rng, at, Range(rng, 0.006f, 0.011f) * s, Color.Lerp(ShellGrey, DenGreyWood, Range(rng, 0f, 0.6f)));
                    }
                }
            if (form.Litter) // the forest floor's leaf litter round the puddle
            {
                for (int k = 0; k < 260; k++)
                {
                    float x = Range(rng, -0.45f, 0.45f) * s, z = Range(rng, -0.45f, 0.45f) * s;
                    if (T(x, z) < 0.25f || M(x, z) < 0.3f) continue;
                    DenFlake(b, rng, new Vector3(x, Gy(x, z) + 0.0008f * s, z), Range(rng, 0.016f, 0.028f) * s,
                             rng.NextDouble() < 0.5 ? new Color(0.58f, 0.38f, 0.16f) : rng.NextDouble() < 0.5 ? new Color(0.42f, 0.40f, 0.18f) : new Color(0.66f, 0.52f, 0.24f));
                }
                // and a mossy fallen trunk half across it
                float ta = la + Mathf.PI * 0.5f;
                var trunk = new Vector3(Mathf.Cos(ta), 0f, Mathf.Sin(ta)) * (poolR(ta) + 0.05f * s);
                trunk.y = Gy(trunk.x, trunk.z);
                DenLog(b, rng, trunk, new Vector3(-Mathf.Sin(ta), 0f, Mathf.Cos(ta)), 0.24f * s, 0.016f * s, new Color(0.30f, 0.34f, 0.18f), false);
            }
        }

        // Rhamphosuchus, a giant cousin of the gharials, kept no pool: it fished the river and hauled out
        // on its sandbars, the long-snouted crocs basking side by side on a pale bar in the bend, slide
        // marks down its edge, one afloat in the channel
        static void DenGharialBar(Builder b, System.Random rng, float size, bool sea, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f), B = sea ? 0f : 0.012f * s, level = B - 0.005f * s;
            float th = Range(rng, 0.35f, 0.75f);
            var along = new Vector3(Mathf.Cos(th), 0f, Mathf.Sin(th));
            var across = new Vector3(-along.z, 0f, along.x);
            // local frame: u along the river, x across it
            Vector3 P(float x, float u, float y) => along * u + across * x + Vector3.up * y;
            float U(float wx, float wz) => wx * along.x + wz * along.z;
            float X(float wx, float wz) => wx * across.x + wz * across.z;
            float Mid(float u) => 0.11f * s * Mathf.Sin(u * 4.2f / s + 0.4f);
            const float halfW = 0.18f;
            // the bar on the inside of the bend, a low whaleback of sand in the channel's edge
            float barU = -0.02f * s, barX = Mid(barU) - 0.14f * s;
            float Bar(float x, float u) => Mathf.Exp(-Mathf.Pow((x - barX) / (0.08f * s), 2f) - Mathf.Pow((u - barU) / (0.24f * s), 2f));
            float M(float x, float u)
            {
                float wob = 0.15f * (DenNoise(seed + 30f, x * 6f / s, u * 6f / s) - 0.5f);
                return Mathf.InverseLerp(1.75f, 1.35f, Mathf.Abs(x - Mid(u)) / (halfW * s) + wob) * Mathf.InverseLerp(0.7f * s, 0.6f * s, Mathf.Sqrt(x * x + u * u) + wob * 0.2f * s);
            }
            float Hl(float x, float u)
            {
                float t = Mathf.Abs(x - Mid(u)) / (halfW * s);
                float h = B + 0.002f * s * DenNoise(seed, x * 5f / s, u * 5f / s);
                if (t < 1.15f) h = Mathf.Lerp(level - 0.009f * s, h, Mathf.SmoothStep(0.45f, 1.15f, t));
                h = Mathf.Lerp(h, level + 0.004f * s, Mathf.SmoothStep(0f, 1f, Bar(x, u) * 1.6f));
                return DenEdge(h, M(x, u) * 1.5f, s);
            }
            float H(float wx, float wz) => Hl(X(wx, wz), U(wx, wz));
            var sand = look.Tint(new Color(0.76f, 0.69f, 0.52f), 0.04f);
            Color C(float wx, float wz, float y)
            {
                float x = X(wx, wz), u = U(wx, wz), n = DenNoise(seed + 5f, x * 18f / s, u * 18f / s);
                float bar = Bar(x, u);
                if (bar > 0.25f) return Color.Lerp(sand * 0.85f, sand, Mathf.InverseLerp(level, level + 0.004f * s, y)) * (0.94f + 0.1f * n);
                if (y < level + 0.002f * s) return Color.Lerp(DenWetMud, DenMud, n);
                return Color.Lerp(Color.Lerp(DenMud, sand * 0.8f, n), DenDryMud, 0.4f);
            }
            float Gy(float wx, float wz) => Mathf.Max(H(wx, wz), 0f);
            if (!sea)
            {
                DenGround(b, 0.7f * s, 46, 130, H, C);
                DenWater(b, 0.7f * s, level, H, (wx, wz) => M(X(wx, wz), U(wx, wz)) > 0.5f, new Color(0.34f, 0.36f, 0.28f), new Color(0.12f, 0.20f, 0.20f));
            }
            var croc = DenCroc.Alligator;
            croc.SnoutW = 0.42f; croc.SnoutL = 2f; croc.Deep = 0.8f; croc.Back = look.Tint(new Color(0.24f, 0.25f, 0.18f), 0.06f);
            // basking side by side along the bar, heads toward the water
            for (int k = 0; k < 3; k++)
            {
                float u = barU + (k - 1) * 0.11f * s + Range(rng, -0.02f, 0.02f) * s;
                var at = P(barX + Range(rng, -0.01f, 0.02f) * s, u, 0f);
                at.y = Gy(at.x, at.z);
                var head = (across * (Mid(u) > barX ? 1f : -1f) + along * Range(rng, -0.4f, 0.4f)).normalized;
                DenAlligator(b, rng, at, head, Range(rng, 0.3f, 0.36f) * s, -1f, croc);
            }
            var swim = P(Mid(0.2f * s) + 0.03f * s, 0.2f * s, 0f);
            DenAlligator(b, rng, swim + Vector3.up * level, -along, 0.34f * s, level, croc);
            // slide marks and prints worn down the bar's edge into the water
            for (int k = 0; k < 24; k++)
            {
                float u = barU + Range(rng, -0.2f, 0.2f) * s, x = barX + Range(rng, -0.02f, 0.08f) * s;
                var at = P(x, u, 0f);
                at.y = Mathf.Max(Gy(at.x, at.z), level) + 0.0008f * s;
                if (Bar(x, u) < 0.25f) continue;
                DenPrint(b, rng, at, Range(rng, 0.005f, 0.007f) * s, 1.2f, th + Mathf.PI * 0.5f + Range(rng, -0.5f, 0.5f), false);
            }
        }

        enum DenWallowKind { Pan, Waterhole, HippoPool, DustBowl }

        // How a wallower makes its wallow (FineWallow): the kind, its muds and water, its feet
        sealed class DenWallowForm
        {
            public DenWallowKind Kind = DenWallowKind.Pan;
            public float Pan = 1f, Foot = 1f, Round = 0.5f; // the pan's width; the prints' size; how many are round (elephant), not cloven
            public int Pits = 3, Pod = 0;                    // the waterhole's dug pits; the hippos in the pool
            public int Post;                                 // 0 a dead rubbing tree, 1 a rubbing boulder (treeless steppe), -1 none
            public Color Wet = DenWetMud, Mud = DenMud, Dry = DenDryMud, Trodden = DenEarth;
            public Color Water = new(0.36f, 0.31f, 0.22f), Sky = new(0.30f, 0.30f, 0.27f);
            public Color Hide = new(0.34f, 0.30f, 0.32f), Hair = Color.clear;
            public bool Frost, Pads;
        }

        // Each wallower's its own: the elephants' (African, Gomphotherium, Deinotherium, Phiomia)
        // waterholes dug with tusks and feet in the sand of a dry riverbed, pits of water in the bed
        // ringed with round prints and dung; the mammoth's pan of grey loess mud on the frost-cracked
        // steppe, tufts of red-brown wool and a polished rubbing boulder; Platybelodon's swampy pan
        // with floating plants; the hippo's deep pool, double-rutted hippo paths running out from it
        // and dung sprayed along them, the pod afloat with only backs, eyes and ears showing
        // (Moeritherium's a smaller swamp pool); the steppe bison's dry dust bowls, cloven prints and
        // shed hair. The generic: a mud pan of elephants and bison.
        static DenWallowForm DenWallowOf(BioworkLook look)
        {
            var f = new DenWallowForm();
            if (look.Is("hippopotamus_amphibius"))
            {
                f.Kind = DenWallowKind.HippoPool; f.Pod = 6; f.Post = -1;
                f.Water = new Color(0.30f, 0.30f, 0.22f); f.Sky = new Color(0.10f, 0.15f, 0.14f);
            }
            else if (look.Is("moeritherium_lyonsi"))
            {
                f.Kind = DenWallowKind.HippoPool; f.Pod = 4; f.Pan = 0.8f; f.Foot = 0.7f; f.Post = -1; f.Pads = true;
                f.Hide = new Color(0.40f, 0.33f, 0.25f); f.Water = new Color(0.27f, 0.28f, 0.17f); f.Sky = new Color(0.12f, 0.15f, 0.10f);
                f.Mud = new Color(0.27f, 0.23f, 0.15f); f.Trodden = new Color(0.36f, 0.31f, 0.20f);
            }
            else if (look.Is("bison_priscus"))
            {
                f.Kind = DenWallowKind.DustBowl; f.Round = 0f; f.Post = 1; f.Hair = new Color(0.24f, 0.16f, 0.10f);
                f.Dry = new Color(0.64f, 0.56f, 0.42f); f.Trodden = new Color(0.46f, 0.40f, 0.28f); f.Mud = new Color(0.54f, 0.47f, 0.34f);
            }
            else if (look.Is("woolly_mammoth"))
            {
                f.Round = 1f; f.Post = 1; f.Frost = true; f.Hair = new Color(0.48f, 0.28f, 0.15f);
                f.Wet = new Color(0.22f, 0.21f, 0.19f); f.Mud = new Color(0.33f, 0.32f, 0.29f); f.Dry = new Color(0.48f, 0.46f, 0.41f); f.Trodden = new Color(0.42f, 0.40f, 0.34f);
                f.Water = new Color(0.34f, 0.34f, 0.32f); f.Sky = new Color(0.30f, 0.32f, 0.34f); // grey glacial silt
            }
            else if (look.Is("platybelodon_grangeri"))
            {
                f.Round = 1f; f.Pads = true; f.Pan = 1.1f;
                f.Wet = new Color(0.17f, 0.16f, 0.10f); f.Mud = new Color(0.28f, 0.26f, 0.17f); f.Trodden = new Color(0.36f, 0.33f, 0.22f);
                f.Water = new Color(0.27f, 0.29f, 0.18f); f.Sky = new Color(0.20f, 0.24f, 0.18f);
            }
            else if (look.Is("Proboscidean"))
            {
                f.Kind = DenWallowKind.Waterhole; f.Round = 1f; f.Water = new Color(0.46f, 0.38f, 0.26f); f.Sky = new Color(0.36f, 0.33f, 0.28f);
                f.Dry = new Color(0.80f, 0.64f, 0.45f); f.Trodden = new Color(0.62f, 0.43f, 0.28f); f.Mud = new Color(0.46f, 0.32f, 0.21f); // ochre sand, red earth
                if (look.Is("deinotherium_giganteum")) { f.Pits = 3; f.Foot = 1.15f; f.Dry = new Color(0.66f, 0.60f, 0.48f); f.Trodden = new Color(0.50f, 0.44f, 0.33f); }
                else if (look.Is("gomphotherium_angustidens")) { f.Pits = 3; f.Dry = new Color(0.72f, 0.66f, 0.52f); f.Trodden = new Color(0.54f, 0.47f, 0.34f); }
                else if (look.Is("phiomia_serridens")) { f.Pits = 5; f.Foot = 0.7f; f.Dry = new Color(0.58f, 0.52f, 0.40f); f.Trodden = new Color(0.36f, 0.31f, 0.21f); f.Mud = new Color(0.30f, 0.25f, 0.17f); }
                else f.Pits = 4;
            }
            f.Dry = look.Tint(f.Dry, 0.04f);
            f.Trodden = look.Tint(f.Trodden, 0.04f);
            return f;
        }

        static void DenWallow(Builder b, System.Random rng, float size, bool sea, DenWallowForm form)
        {
            float s = size, seed = Range(rng, 0f, 100f), B = sea ? 0f : 0.012f * s, level = B - 0.007f * s;
            float panR(float a) => 0.3f * s * form.Pan * (0.8f + 0.35f * Mathf.PerlinNoise(seed + Mathf.Cos(a) * 1.3f, seed + Mathf.Sin(a) * 1.3f));
            var hollows = new List<(Vector2 c, Vector2 dir, float len)>();
            for (int k = rng.Next(3, 6); k > 0; k--)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0f, 0.17f) * s, o = Range(rng, 0f, Mathf.PI);
                hollows.Add((new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * d, new Vector2(Mathf.Cos(o), Mathf.Sin(o)), Range(rng, 0.07f, 0.11f) * s));
            }
            var trails = new List<float>();
            for (int k = rng.Next(3, 6); k > 0; k--) trails.Add(Range(rng, 0f, 360f));
            float TrailAt(float a, float r)
            {
                float best = 0f;
                foreach (var t in trails) best = Mathf.Max(best, Mathf.Exp(-Mathf.Pow(Mathf.DeltaAngle(a * Mathf.Rad2Deg, t + 8f * Mathf.Sin(r * 9f / s)) * r / (0.03f * s * Mathf.Rad2Deg), 2f)));
                return best;
            }
            // the wallowers' ground: the pan, the trampled ring round it and the trails leading in
            float M(float x, float z)
            {
                float r = Mathf.Sqrt(x * x + z * z), a = Mathf.Atan2(z, x), t = r / panR(a);
                float wob = 0.3f * (DenNoise(seed + 30f, x * 7f / s, z * 7f / s) - 0.5f);
                return Mathf.Max(Mathf.InverseLerp(1.65f, 1.35f, t + wob), TrailAt(a, r) * Mathf.InverseLerp(0.66f * s, 0.56f * s, r));
            }
            float H(float x, float z)
            {
                float r = Mathf.Sqrt(x * x + z * z), a = Mathf.Atan2(z, x), t = r / panR(a);
                float churn = 0.002f * s * (DenNoise(seed + 1f, x * 30f / s, z * 30f / s) - 0.5f);
                float h = B + 0.002f * s * DenNoise(seed, x * 5f / s, z * 5f / s);
                if (t < 1f)
                {
                    h = Mathf.Lerp(B - 0.011f * s, h, Mathf.SmoothStep(0f, 1f, Mathf.Pow(t, 2.2f))) + churn * (1.2f - t)
                        - 0.003f * s * Mathf.Max(0f, DenNoise(seed + 2f, x * 7f / s, z * 7f / s) - 0.4f);
                    foreach (var (c, dir, len) in hollows) // where a body lay in the mud
                    {
                        var p = new Vector2(x, z) - c;
                        float along = Vector2.Dot(p, dir) / len, across = (p.x * dir.y - p.y * dir.x) / (len * 0.45f);
                        h -= 0.004f * s * Mathf.Exp(-(along * along + across * across) * 2.5f);
                    }
                }
                else if (t < 1.25f) h += 0.003f * s * Mathf.Sin((t - 1f) * Mathf.PI * 4f); // the lip of thrown-out mud
                else h = Mathf.Lerp(h, 0.004f * s, Mathf.Clamp01(t - 1.25f) * 2f); // the trampled ground and trails, barely above the tile
                return DenEdge(h, M(x, z) * 1.6f, s);
            }
            Color C(float x, float z, float y)
            {
                float r = Mathf.Sqrt(x * x + z * z), a = Mathf.Atan2(z, x), t = r / panR(a);
                float n = DenNoise(seed + 6f, x * 20f / s, z * 20f / s);
                if (t < 0.85f) return Color.Lerp(form.Wet, form.Mud, 0.4f * n);
                if (t < 1.3f) // drying mud, cracked at the edge
                {
                    float crack = Mathf.Abs(DenNoise(seed + 8f, x * 40f / s, z * 40f / s) - 0.5f) < 0.04f ? 0.7f : 1f;
                    return Color.Lerp(form.Mud, form.Dry, Mathf.InverseLerp(0.85f, 1.3f, t)) * crack;
                }
                // trodden bare (on the mammoth steppe, frost-cracked into polygons)
                float frost = form.Frost && Mathf.Abs(DenNoise(seed + 12f, x * 11f / s, z * 11f / s) - 0.5f) < 0.025f ? 0.72f : 1f;
                return Color.Lerp(form.Trodden, form.Dry, n) * frost;
            }
            if (!sea) DenGround(b, 0.7f * s, 60, 160, H, C);
            DenWater(b, 0.7f * s, level, H, (x, z) => sea || M(x, z) > 0.5f && Mathf.Sqrt(x * x + z * z) < panR(Mathf.Atan2(z, x)),
                     form.Water, form.Sky); // muddy water, the sky in it
            // tracks: round elephant prints and cloven bison prints, thick on the lip and along the trails
            for (int k = 0; k < 260; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), t = Range(rng, 0.75f, 1.9f), r = t * panR(a);
                if (r > 0.62f * s) continue;
                float x = Mathf.Cos(a) * r, z = Mathf.Sin(a) * r;
                if (!sea && M(x, z) < 0.4f) continue;
                float facing = a + Mathf.PI + Range(rng, -0.6f, 0.6f);
                var at = new Vector3(x, Mathf.Max(sea ? 0f : H(x, z), level) + 0.0008f * s, z);
                if (rng.NextDouble() < form.Round) DenPrint(b, rng, at, Range(rng, 0.012f, 0.017f) * s * form.Foot, 1f, facing, false);
                else DenPrint(b, rng, at, Range(rng, 0.007f, 0.009f) * s, 1.3f, facing, true);
            }
            if (form.Pads) // floating plants in the swampy pan, cropped back where the shovel-tuskers fed
                for (int k = 0, placed = 0; k < 500 && placed < 70; k++)
                {
                    float x = Range(rng, -0.4f, 0.4f) * s, z = Range(rng, -0.4f, 0.4f) * s;
                    if (Mathf.Sqrt(x * x + z * z) > panR(Mathf.Atan2(z, x)) * 0.92f || DenNoise(seed + 61f, x * 7f / s, z * 7f / s) < 0.52f) continue;
                    DenPad(b, rng, new Vector3(x, level + 0.0006f * s, z), Range(rng, 0.008f, 0.015f) * s, Color.Lerp(new Color(0.26f, 0.40f, 0.14f), new Color(0.40f, 0.48f, 0.18f), Range(rng, 0f, 1f)));
                    placed++;
                }
            if (form.Hair.a > 0f) // shed tufts of the winter coat, rubbed off in the mud
                for (int k = 0; k < 40; k++)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), r = Range(rng, 1.05f, 1.6f) * panR(a);
                    if (r > 0.6f * s) continue;
                    DenFlake(b, rng, new Vector3(Mathf.Cos(a) * r, H(Mathf.Cos(a) * r, Mathf.Sin(a) * r) + 0.001f * s, Mathf.Sin(a) * r), Range(rng, 0.012f, 0.02f) * s, form.Hair);
                }
            if (sea) return;
            float ra = Range(rng, 0f, Mathf.PI * 2f), rr = Mathf.Min(1.3f * panR(ra), 0.5f * s);
            var root = new Vector3(Mathf.Cos(ra) * rr, 0f, Mathf.Sin(ra) * rr);
            root.y = Mathf.Max(H(root.x, root.z), 0f);
            if (form.Post == 1) { DenRubbingStone(b, rng, root, 0.07f * s, form.Dry, form.Hair); return; }
            // the rubbing post: a dead tree by the pan, its bark worn and caked with mud to the height of a back
            int from = b.VertexCount;
            DenSnag(b, rng, root, 0.36f * s, DenGreyWood * 0.85f);
            for (int i = from; i < b.VertexCount; i++)
            {
                var v = b.Vertex(i);
                if (v.y - root.y < 0.1f * s)
                    b.SetVertexColor(i, Color.Lerp(form.Dry, form.Mud, Hash01(v)) * (0.85f + 0.3f * (v.y - root.y) / (0.1f * s)));
            }
        }

        // Elephants dig for water in a dry riverbed: tusks and forefeet scrape pits through the sand down
        // to the water under it. The bed winds across the tile between low cut banks, its sand pale and
        // trodden with round prints, a few pits full of muddy water, their dug sand thrown up round
        // them, dung boli dropped about, and a dead tree on the bank rubbed with mud
        static void DenElephantWaterhole(Builder b, System.Random rng, float size, bool sea, DenWallowForm form)
        {
            float s = size, seed = Range(rng, 0f, 100f), B = sea ? 0f : 0.012f * s, level = B - 0.008f * s;
            float th = Range(rng, 0.2f, 0.9f), ph = Range(rng, 0f, 6f);
            var along = new Vector3(Mathf.Cos(th), 0f, Mathf.Sin(th));
            var across = new Vector3(-along.z, 0f, along.x);
            float U(float wx, float wz) => wx * along.x + wz * along.z;
            float X(float wx, float wz) => wx * across.x + wz * across.z;
            float Mid(float u) => 0.08f * s * Mathf.Sin(u * 4f / s + ph);
            float bedW = 0.17f * s;
            var pits = new List<(float x, float u, float r)>();
            for (int k = 0; k < form.Pits; k++)
            {
                float u = Mathf.Lerp(-0.3f, 0.3f, (k + Range(rng, 0.2f, 0.8f)) / form.Pits) * s;
                pits.Add((Mid(u) + Range(rng, -0.06f, 0.06f) * s, u, Range(rng, 0.06f, 0.08f) * s * form.Foot));
            }
            float PitD(float x, float u)
            {
                float best = 9f;
                foreach (var (px, pu, pr) in pits) best = Mathf.Min(best, Mathf.Sqrt((x - px) * (x - px) + (u - pu) * (u - pu)) / pr);
                return best;
            }
            float M(float x, float u)
            {
                float wob = 0.55f * (DenNoise(seed + 30f, x * 4f / s, u * 4f / s) - 0.5f);
                return Mathf.InverseLerp(1.55f, 1.2f, Mathf.Abs(x - Mid(u)) / bedW + wob) * Mathf.InverseLerp(0.7f * s, 0.6f * s, Mathf.Sqrt(x * x + u * u) + wob * 0.2f * s);
            }
            float Hl(float x, float u)
            {
                float t = Mathf.Abs(x - Mid(u)) / bedW;
                float h = B + 0.002f * s * DenNoise(seed, x * 5f / s, u * 5f / s);
                // the flat sandy bed, a little under its cut banks
                h = Mathf.Lerp(B - 0.003f * s + 0.001f * s * DenNoise(seed + 3f, x * 20f / s, u * 20f / s), h + 0.002f * s, Mathf.SmoothStep(0.8f, 1.15f, t));
                float d = PitD(x, u);
                if (d < 1f) h = Mathf.Lerp(B - 0.012f * s, h, Mathf.SmoothStep(0f, 1f, d * d));
                else if (d < 1.7f) h += 0.003f * s * Mathf.Sin((d - 1f) / 0.7f * Mathf.PI); // the sand thrown out
                return DenEdge(h, M(x, u) * 1.5f, s);
            }
            float H(float wx, float wz) => Hl(X(wx, wz), U(wx, wz));
            Color C(float wx, float wz, float y)
            {
                float x = X(wx, wz), u = U(wx, wz), n = DenNoise(seed + 6f, x * 20f / s, u * 20f / s);
                float d = PitD(x, u), t = Mathf.Abs(x - Mid(u)) / bedW;
                if (d < 1f) return Color.Lerp(form.Wet, form.Mud, d * 0.7f + 0.3f * n);
                if (d < 1.4f) return Color.Lerp(form.Mud, form.Dry, (d - 1f) / 0.4f); // wet sand dug up
                if (t < 1f) return Color.Lerp(form.Dry * 0.92f, form.Dry * 1.05f, n); // the bed's sand
                return Color.Lerp(form.Trodden, form.Dry * 0.85f, n * 0.6f);         // the banks
            }
            float Gy(float wx, float wz) => Mathf.Max(H(wx, wz), 0f);
            if (!sea) DenGround(b, 0.7f * s, 56, 150, H, C);
            DenWater(b, 0.7f * s, level, H, (wx, wz) => PitD(X(wx, wz), U(wx, wz)) < 1.05f, form.Water, form.Sky);
            // round prints, thickest round the pits
            for (int k = 0; k < 130; k++)
            {
                var (px, pu, pr) = pits[rng.Next(pits.Count)];
                float a = Range(rng, 0f, Mathf.PI * 2f), r = pr * Range(rng, 1.1f, 4f);
                float x = px + Mathf.Cos(a) * r, u = pu + Mathf.Sin(a) * r;
                if (M(x, u) < 0.5f || Mathf.Abs(u) > 0.55f * s) continue;
                var at = along * u + across * x;
                at.y = Gy(at.x, at.z) + 0.0008f * s;
                DenPrint(b, rng, at, Range(rng, 0.012f, 0.017f) * s * form.Foot, 1f, Range(rng, 0f, Mathf.PI * 2f), false);
            }
            // dung boli, in little heaps of three or four
            for (int k = 0; k < 6; k++)
            {
                float u = Range(rng, -0.4f, 0.4f) * s, x = Mid(u) + Range(rng, -0.14f, 0.14f) * s;
                if (PitD(x, u) < 1.8f) continue;
                var at = along * u + across * x;
                for (int j = rng.Next(3, 5); j > 0; j--)
                {
                    var p = at + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.012f * s;
                    p.y = Gy(p.x, p.z) + 0.004f * s * form.Foot;
                    AddBlob(b, rng, p, 0.008f * s * form.Foot, 0.8f, 0, Shade(rng, new Color(0.40f, 0.34f, 0.20f), 0.1f));
                }
            }
            if (sea) return;
            // the rubbing tree on the bank, caked with mud to the height of a back
            float tu = Range(rng, -0.25f, 0.25f) * s, side = rng.NextDouble() < 0.5 ? 1f : -1f;
            var root = along * tu + across * (Mid(tu) + side * bedW * 1.35f);
            root.y = Gy(root.x, root.z);
            int from = b.VertexCount;
            DenSnag(b, rng, root, 0.36f * s, DenGreyWood * 0.85f);
            for (int i = from; i < b.VertexCount; i++)
            {
                var v = b.Vertex(i);
                if (v.y - root.y < 0.11f * s)
                    b.SetVertexColor(i, Color.Lerp(form.Trodden, form.Mud, Hash01(v)) * (0.85f + 0.3f * (v.y - root.y) / (0.11f * s)));
            }
        }

        // A hippo pool: a deep bend of the river, its banks trodden to mud, and the hippos' paths, each
        // two ruts worn by the feet of the two sides with a ridge between, running out to the grazing
        // grounds; dung sprayed along them by the tail (the hippo's way of marking), the pod lying
        // in the pool with backs, eyes, ears and nostrils above the water
        static void DenHippoPool(Builder b, System.Random rng, float size, bool sea, DenWallowForm form)
        {
            float s = size, seed = Range(rng, 0f, 100f), B = sea ? 0f : 0.012f * s, level = B - 0.004f * s;
            float P0 = 0.32f * s * form.Pan;
            float poolR(float a) => P0 * (0.82f + 0.32f * Mathf.PerlinNoise(seed + Mathf.Cos(a) * 1.4f, seed + Mathf.Sin(a) * 1.4f));
            var paths = new List<float>();
            for (int k = rng.Next(3, 5); k > 0; k--) paths.Add(Range(rng, 0f, 360f));
            float gauge = 0.013f * s * Mathf.Lerp(1f, form.Foot, 0.6f);
            // (along a path: 1 in a rut, the ridge between barely worn)
            float Ruts(float x, float z, out float worn)
            {
                float r = Mathf.Sqrt(x * x + z * z), a = Mathf.Atan2(z, x) * Mathf.Rad2Deg;
                worn = 0f; float rut = 0f;
                foreach (var pa in paths)
                {
                    float off = Mathf.DeltaAngle(a, pa + 10f * Mathf.Sin(r * 8f / s + pa)) * Mathf.Deg2Rad * r;
                    float w = Mathf.Exp(-off * off / (gauge * gauge * 4f));
                    worn = Mathf.Max(worn, w);
                    float o1 = Mathf.Abs(off) - gauge * 0.8f;
                    rut = Mathf.Max(rut, Mathf.Exp(-o1 * o1 / (gauge * gauge * 0.22f)));
                }
                float far = Mathf.InverseLerp(0.66f * s, 0.56f * s, r);
                worn *= far; return rut * far;
            }
            float T(float x, float z) => (Mathf.Sqrt(x * x + z * z) - poolR(Mathf.Atan2(z, x))) / (0.08f * s);
            float M(float x, float z)
            {
                float t = T(x, z) + 0.5f * (DenNoise(seed + 30f, x * 7f / s, z * 7f / s) - 0.5f);
                Ruts(x, z, out float worn);
                return Mathf.Max(Mathf.InverseLerp(1.8f, 1.2f, t), worn * 1.4f);
            }
            float H(float x, float z)
            {
                float t = T(x, z), h = B + 0.002f * s * DenNoise(seed, x * 6f / s, z * 6f / s);
                if (t < 0f) h = Mathf.Lerp(level, 0.001f * s, Mathf.SmoothStep(0f, 1f, -t * 2f));
                else if (t < 1f) h = Mathf.Lerp(level, h + 0.002f * s, Mathf.SmoothStep(0f, 1f, t));
                float rut = Ruts(x, z, out float worn);
                if (t > 0.3f) h -= (0.0012f * worn + 0.0035f * rut) * s;
                return DenEdge(h, M(x, z) * 1.5f, s);
            }
            Color C(float x, float z, float y)
            {
                float t = T(x, z), n = DenNoise(seed + 5f, x * 16f / s, z * 16f / s);
                float rut = Ruts(x, z, out float worn);
                if (t < 1f) return Color.Lerp(form.Wet, form.Mud, Mathf.Clamp01(t) * 0.8f + 0.2f * n);
                var c = Color.Lerp(form.Mud, form.Trodden, 0.4f + 0.4f * n);
                return Color.Lerp(c, form.Wet * 1.2f, rut * 0.8f) * (1f - 0.12f * worn);
            }
            float R = Mathf.Max(0.62f, 0.45f + 0.2f * form.Pan) * s;
            if (!sea)
            {
                DenGround(b, R, 56, 150, H, C);
                DenWater(b, R, level, H, (x, z) => T(x, z) < 0.6f, form.Water, form.Sky);
            }
            float Gy(float x, float z) => Mathf.Max(H(x, z), 0f);
            // dung sprayed on the banks along the paths
            for (int k = 0; k < 90; k++)
            {
                float pa = paths[rng.Next(paths.Count)] * Mathf.Deg2Rad + Range(rng, -0.12f, 0.12f), r = Range(rng, 1.05f, 1.7f) * poolR(pa);
                var at = new Vector3(Mathf.Cos(pa) * r, 0f, Mathf.Sin(pa) * r);
                at.y = Gy(at.x, at.z) + 0.0008f * s;
                DenFlake(b, rng, at, Range(rng, 0.008f, 0.016f) * s, new Color(0.26f, 0.24f, 0.14f));
            }
            // the pod, packed close in the middle of the pool
            float pa0 = Range(rng, 0f, Mathf.PI * 2f);
            var centre = new Vector3(Mathf.Cos(pa0), 0f, Mathf.Sin(pa0)) * P0 * 0.2f;
            for (int k = 0; k < form.Pod; k++)
            {
                var at = centre + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * P0 * 0.5f;
                DenHippoAfloat(b, rng, at + Vector3.up * level, Range(rng, 0f, Mathf.PI * 2f), Range(rng, 0.13f, 0.16f) * s * form.Foot, form.Hide);
            }
            if (form.Pads)
                for (int k = 0, placed = 0; k < 400 && placed < 50; k++)
                {
                    float x = Range(rng, -0.4f, 0.4f) * s, z = Range(rng, -0.4f, 0.4f) * s;
                    if (T(x, z) > -0.2f || DenNoise(seed + 61f, x * 7f / s, z * 7f / s) < 0.5f) continue;
                    DenPad(b, rng, new Vector3(x, level + 0.0006f * s, z), Range(rng, 0.008f, 0.014f) * s, Color.Lerp(new Color(0.26f, 0.40f, 0.14f), new Color(0.40f, 0.48f, 0.18f), Range(rng, 0f, 1f)));
                    placed++;
                }
        }

        // A hippo lying in the water: the broad back and the head just breaking the surface, eyes,
        // ears and nostrils up on top of it
        static void DenHippoAfloat(Builder b, System.Random rng, Vector3 at, float heading, float len, Color hide)
        {
            var f = new Vector3(Mathf.Cos(heading), 0f, Mathf.Sin(heading));
            var side = new Vector3(-f.z, 0f, f.x);
            var skin = Shade(rng, hide, 0.08f);
            DenDome(b, rng, at - f * len * 0.12f - Vector3.up * len * 0.04f, len * 0.3f, len * 0.13f, 14, 5, Range(rng, 0f, 50f), skin, skin * 0.85f);
            var head = at + f * len * 0.32f - Vector3.up * len * 0.02f;
            DenDome(b, rng, head, len * 0.15f, len * 0.07f, 10, 4, Range(rng, 0f, 50f), skin, skin * 0.9f);
            var pink = Color.Lerp(skin, new Color(0.70f, 0.44f, 0.40f), 0.5f);
            for (int k = -1; k <= 1; k += 2)
            {
                AddBlob(b, rng, head - f * len * 0.06f + side * k * len * 0.07f + Vector3.up * len * 0.055f, len * 0.03f, 0.8f, 0, skin);          // eye
                AddBlob(b, rng, head - f * len * 0.11f + side * k * len * 0.06f + Vector3.up * len * 0.07f, len * 0.022f, 1.2f, 0, pink);         // ear
                AddBlob(b, rng, head + f * len * 0.12f + side * k * len * 0.035f + Vector3.up * len * 0.05f, len * 0.022f, 0.7f, 0, pink * 0.9f); // nostril
            }
        }

        // Bison wallow in dust: a scatter of shallow saucers rolled bare in the turf, flat-floored and
        // pale, the ground round them trampled with cloven prints, shed hair and dung pats about, and
        // a rubbing stone worn smooth and hung with hair
        static void DenDustWallow(Builder b, System.Random rng, float size, bool sea, DenWallowForm form)
        {
            float s = size, seed = Range(rng, 0f, 100f), B = sea ? 0f : 0.008f * s;
            var bowls = new List<(Vector2 c, float r)>();
            foreach (var p in Scatter(rng, 7, 0.42f * s, 0.2f * s, new List<Vector2>()))
                bowls.Add((p, Range(rng, 0.065f, 0.1f) * s));
            float BowlD(float x, float z)
            {
                float best = 9f;
                foreach (var (c, r) in bowls)
                {
                    var d = new Vector2(x, z) - c;
                    best = Mathf.Min(best, d.magnitude / (r * (0.9f + 0.2f * DenNoise(seed + c.x * 10f, Mathf.Atan2(d.y, d.x), 0f))));
                }
                return best;
            }
            float M(float x, float z)
            {
                float wob = 0.4f * (DenNoise(seed + 30f, x * 7f / s, z * 7f / s) - 0.5f);
                return Mathf.InverseLerp(2.4f, 1.6f, BowlD(x, z) + wob) * Mathf.InverseLerp(0.64f * s, 0.54f * s, Mathf.Sqrt(x * x + z * z));
            }
            float H(float x, float z)
            {
                float d = BowlD(x, z), h = B + 0.0015f * s * DenNoise(seed, x * 6f / s, z * 6f / s);
                if (d < 1f) h -= 0.006f * s * Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((1f - d) * 2.5f)); // flat-floored
                else if (d < 1.35f) h += 0.0018f * s * Mathf.Sin((d - 1f) / 0.35f * Mathf.PI); // the dust thrown out
                return DenEdge(h, M(x, z) * 1.6f, s);
            }
            Color C(float x, float z, float y)
            {
                float d = BowlD(x, z), n = DenNoise(seed + 6f, x * 22f / s, z * 22f / s);
                if (d < 1.15f) return Color.Lerp(form.Dry, form.Dry * 1.08f, n);
                return Color.Lerp(form.Trodden, form.Mud, n * 0.7f) * (0.95f + 0.1f * DenNoise(seed + 9f, x * 50f / s, z * 50f / s));
            }
            float Gy(float x, float z) => Mathf.Max(H(x, z), 0f);
            if (!sea) DenGround(b, 0.66f * s, 56, 150, H, C);
            // cloven prints, thick round the bowls
            for (int k = 0; k < 230; k++)
            {
                var (c, r) = bowls[rng.Next(bowls.Count)];
                float a = Range(rng, 0f, Mathf.PI * 2f), d = r * Range(rng, 0.3f, 2.2f);
                float x = c.x + Mathf.Cos(a) * d, z = c.y + Mathf.Sin(a) * d;
                if (M(x, z) < 0.5f) continue;
                DenPrint(b, rng, new Vector3(x, Gy(x, z) + 0.0008f * s, z), Range(rng, 0.007f, 0.009f) * s, 1.3f, Range(rng, 0f, Mathf.PI * 2f), true);
            }
            // shed winter hair, and dung pats
            for (int k = 0; k < 70; k++)
            {
                float x = Range(rng, -0.5f, 0.5f) * s, z = Range(rng, -0.5f, 0.5f) * s;
                if (M(x, z) < 0.6f) continue;
                var at = new Vector3(x, Gy(x, z) + 0.001f * s, z);
                if (k % 3 == 0) DenPad(b, rng, at, Range(rng, 0.01f, 0.015f) * s, new Color(0.24f, 0.20f, 0.13f));
                else DenFlake(b, rng, at, Range(rng, 0.012f, 0.02f) * s, form.Hair);
            }
            if (sea || form.Post < 0) return;
            var (c0, r0) = bowls[0];
            var root = new Vector3(c0.x, 0f, c0.y) + new Vector3(r0 * 1.4f, 0f, 0f);
            root.y = Gy(root.x, root.z);
            DenRubbingStone(b, rng, root, 0.06f * s, form.Dry, form.Hair);
        }

        // A boulder the herds rub against: grey stone polished smooth and dirtied to the height of a
        // back, the ground round it trodden, hair caught in its cracks
        static void DenRubbingStone(Builder b, System.Random rng, Vector3 root, float r, Color dirt, Color hair)
        {
            int from = b.VertexCount;
            AddBlob(b, rng, root + Vector3.up * r * 0.35f, r, 0.75f, 1, Shade(rng, DenLimestone * 0.8f, 0.06f), true);
            for (int i = from; i < b.VertexCount; i++)
            {
                var v = b.Vertex(i);
                float up = (v.y - root.y) / (r * 0.9f);
                if (up < 1f) b.SetVertexColor(i, Color.Lerp(dirt * 0.7f, b.VertexColor(i), Mathf.Clamp01(up * up)));
            }
            if (hair.a <= 0f) return;
            for (int k = 0; k < 10; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = r * Range(rng, 1.0f, 1.6f);
                DenFlake(b, rng, root + new Vector3(Mathf.Cos(a) * d, 0.001f * r, Mathf.Sin(a) * d), Range(rng, 0.2f, 0.32f) * r, hair);
            }
        }

        static void DenBatRoost(Builder b, System.Random rng, float size, bool vampire)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            // (the vampires' guano is digested blood: dark, tarry, reddish; their colonies far smaller)
            var guano = vampire ? new Color(0.24f, 0.12f, 0.10f) : DenGuano * 0.85f;
            // the azimuth the cave mouth faces (toward the camera)
            float mouthAz = DenFacing > 0f ? Mathf.PI * 0.5f : -Mathf.PI * 0.5f;
            var front = new Vector3(Mathf.Cos(mouthAz), 0f, Mathf.Sin(mouthAz));
            var center = -front * 0.08f * s;
            const float mouthW = 0.55f; // half-width of the mouth, radians round the outcrop
            // limestone beds stacked in steps, each set back a little from the one below; the lowest two
            // cut back deep into the rock at the mouth, so the third spans over it as the cave's roof
            float[] thick = { 0.09f, 0.075f, 0.08f, 0.065f, 0.06f }; // (stood taller by Enlarge)
            float[] reach = { 0.54f, 0.53f, 0.52f, 0.5f, 0.46f };
            const int segs = 84;
            float y0 = -0.02f * s, roofY = 0f;
            var roofAt = center;
            var beds = new List<System.Func<float, float>>();
            var drifts = new List<Vector3>();
            for (int k = 0; k < thick.Length; k++)
            {
                int kk = k;
                float bs = seed + k * 17f, shift = 0.015f * k;
                var drift = new Vector3(Range(rng, -0.02f, 0.02f), 0f, Range(rng, -0.02f, 0.02f)) * s * k; // the beds don't sit square
                float R(float a)
                {
                    var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    float r = reach[kk] * s * (0.78f + 0.4f * DenNoise(bs, Mathf.Cos(a) * 1.4f + 3f, Mathf.Sin(a) * 1.4f + 3f))
                            * (0.95f + 0.1f * DenNoise(bs + 1f, Mathf.Cos(a) * 5f, Mathf.Sin(a) * 5f)); // weathered outline
                    r -= Vector3.Dot(dir, front) * shift * s;                 // each bed set back from the front
                    if (kk < 3)
                    {
                        float off = Mathf.Abs(Mathf.DeltaAngle(a * Mathf.Rad2Deg, mouthAz * Mathf.Rad2Deg)) * Mathf.Deg2Rad;
                        float cut = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((mouthW * (kk == 0 ? 1f : kk == 1 ? 0.85f : 0.6f) - off) / 0.18f));
                        r *= 1f - 0.62f * cut; // the cave runs back into the rock, an arch narrowing upward
                    }
                    return r;
                }
                beds.Add(R);
                drifts.Add(drift);
                float top = y0 + thick[k] * s;
                DenSlab(b, center + drift, R, y0, top, segs, (a, y, up, depthIn, p) =>
                {
                    var c = up ? Color.Lerp(DenLimestone * 1.05f, DenLimestone * 0.8f, DenNoise(bs + 3f, p.x * 12f / s, p.z * 12f / s))
                               : Color.Lerp(DenLimestone * 1.15f, DenLimestone * 0.88f, DenNoise(bs + 3f, a * 6f, y * 40f / s));
                    if (!up)
                    {
                        c *= 0.86f + 0.14f * Mathf.Sin(y * 260f / s + DenNoise(bs + 4f, a * 3f, 0f) * 5f); // fine bedding lines
                        c *= 1f - 0.3f * Mathf.Pow(DenNoise(bs + 5f, a * 16f, 0f), 3f) * 2f;             // dark streaks where water runs
                    }
                    if (up) // weathered tops: grey lichen crusts and darker solution pits
                        c *= 0.66f + 0.24f * DenNoise(bs + 6f, p.x * 20f / s, p.z * 20f / s) - 0.15f * Mathf.Clamp01(DenNoise(bs + 8f, p.x * 50f / s, p.z * 50f / s) * 2f - 1.2f);
                    return Color.Lerp(c, new Color(0.035f, 0.03f, 0.028f), depthIn); // dark deep in the cave
                }, kk < 3 ? mouthAz : float.NaN, mouthW);
                if (k == 3) { roofY = y0; roofAt = center + drift; }
                y0 = top;
            }
            var roof = beds[3];
            var floor0 = beds[0];
            // the cave floor: guano piled deep inside, the litter spilling out of the mouth
            var apron = center + front * 0.5f * s;
            // (a thin, ragged spill, longer out from the mouth than across it)
            float Spill(float x, float z)
            {
                float along = Vector3.Dot(new Vector3(x, 0f, z), front), across = Vector3.Dot(new Vector3(x, 0f, z), Vector3.Cross(front, Vector3.up));
                float d = Mathf.Sqrt(across * across + (along + 0.05f * s) * (along + 0.05f * s) * 0.45f) / (0.15f * s);
                return Mathf.InverseLerp(1.15f, 0.8f, d + 0.35f * (DenNoise(seed + 52f, x * 12f / s, z * 12f / s) - 0.5f));
            }
            DenGround(b, 0.24f * s, 30, 90, (x, z) => DenEdge(0.0025f * s + 0.002f * s * DenNoise(seed + 50f, x * 25f / s, z * 25f / s), Spill(x, z) * 1.5f, s),
                      (x, z, y) => Color.Lerp(DenEarth, guano, Mathf.Clamp01(Spill(x, z) * 1.2f) * (0.4f + 0.6f * DenNoise(seed + 51f, x * 40f / s, z * 40f / s))),
                      new Vector3(apron.x, 0f, apron.z));
            // bats hanging in packed clusters from the roof just inside the mouth, heads down, wings folded
            int hung = 0;
            for (int tries = 0; tries < 6000 && hung < (vampire ? 70 : 170); tries++)
            {
                float a = mouthAz + Range(rng, -mouthW, mouthW) * 0.85f;
                if (DenNoise(seed + 40f, a * 5f, 0f) < 0.4f) continue; // in clusters
                float rOut = roof(a) - 0.015f * s, rIn = Mathf.Max(floor0(a) * 1.05f, rOut - 0.2f * s);
                float r = Mathf.Lerp(rOut, rIn, Mathf.Pow(Range(rng, 0f, 1f), 1.5f));
                var at = roofAt + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * r + Vector3.up * (roofY - 0.002f * s);
                DenHangingBat(b, rng, at, Range(rng, 0.028f, 0.034f) * s);
                hung++;
            }
            // scree and boulders fallen from the beds round the foot
            for (int k = 0; k < 46; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                if (Mathf.Abs(Mathf.DeltaAngle(a * Mathf.Rad2Deg, mouthAz * Mathf.Rad2Deg)) < 25f) continue;
                float r = floor0(a) + Range(rng, 0.01f, 0.12f) * s;
                var at = center + new Vector3(Mathf.Cos(a) * r, 0f, Mathf.Sin(a) * r);
                if (at.magnitude > 0.7f * s) continue;
                AddRock(b, rng, at, Range(rng, 0.01f, 0.04f) * s, DenLimestone * Range(rng, 0.75f, 0.95f));
            }
            // and a stream of them flying out at dusk, spiralling up and away
            var outAt = center + front * 0.42f * s + Vector3.up * roofY * 0.6f;
            for (int k = 0; k < (vampire ? 14 : 60); k++)
            {
                float t = Mathf.Pow(Range(rng, 0f, 1f), 0.7f);
                var p = outAt + front * t * 0.3f * s + Vector3.up * (0.04f + t * t * 0.55f) * s
                      + new Vector3(Mathf.Cos(t * 9f + seed), 0f, Mathf.Sin(t * 9f + seed)) * t * 0.14f * s
                      + Random3Den(rng) * (0.02f + 0.06f * t) * s;
                DenFlyingBat(b, rng, p, Range(rng, 0.035f, 0.045f) * s, Range(rng, 0f, Mathf.PI * 2f));
            }
        }

        // A great old tree gone hollow: a broad trunk on buttress roots, its top broken off, a few heavy
        // limbs left, a dark split up its side facing the camera; the bats packed in a dark mass at the
        // split and hanging under the limbs, more flitting round the crown, the guano and litter below
        static void DenTreeRoost(Builder b, System.Random rng, float size, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            var fur = look.Tint(DenBatFur, 0.08f);
            var bark = look.Tint(new Color(0.34f, 0.29f, 0.23f), 0.05f);
            var foot = new Vector3(0.03f, 0f, 0.05f) * s;
            float h = 0.44f * s, r0 = 0.075f * s;
            // forest floor: litter, and the guano piled at the tree's foot
            float G(float x, float z) => Mathf.Exp(-((x - foot.x) * (x - foot.x) + (z - foot.z - 0.05f * DenFacing * s) * (z - foot.z - 0.05f * DenFacing * s)) / (0.012f * s * s));
            DenGround(b, 0.5f * s, 30, 96, (x, z) => DenEdge(0.003f * s + 0.003f * s * G(x, z), Mathf.InverseLerp(0.5f * s, 0.38f * s, Mathf.Sqrt(x * x + z * z) + 0.06f * s * DenNoise(seed, x * 8f / s, z * 8f / s)) * 1.5f, s),
                      (x, z, y) => Color.Lerp(Color.Lerp(new Color(0.30f, 0.23f, 0.14f), new Color(0.44f, 0.34f, 0.20f), DenNoise(seed + 2f, x * 30f / s, z * 30f / s)), DenGuano * 0.8f, G(x, z) * 0.8f));
            var top = DenRoostTrunk(b, rng, foot, h, r0, bark, true);
            // heavy limbs from the upper trunk, a cluster under each
            var limbs = new List<(Vector3 from, Vector3 to)>();
            for (int k = 0; k < 4; k++)
            {
                float a = k * Mathf.PI * 0.5f + Range(rng, -0.4f, 0.4f) + 0.6f;
                // out nearly level, then turning up (the old limbs of an open-grown tree)
                var from = foot + Vector3.up * h * Range(rng, 0.6f, 0.88f);
                var out1 = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var elbow = from + (out1 + Vector3.up * Range(rng, 0.1f, 0.3f)).normalized * Range(rng, 0.12f, 0.16f) * s;
                var to = elbow + (out1 * 0.5f + Vector3.up).normalized * Range(rng, 0.08f, 0.14f) * s;
                AddLimb(b, from, elbow, r0 * 0.36f, r0 * 0.24f, Shade(rng, bark, 0.06f));
                AddLimb(b, elbow, to, r0 * 0.24f, r0 * 0.08f, Shade(rng, bark, 0.06f));
                limbs.Add((from, elbow));
            }
            // the colony: packed round the split in the trunk, and under the limbs
            var split = foot + new Vector3(0f, h * 0.4f, DenFacing * r0 * 0.95f);
            for (int k = 0; k < 70; k++)
            {
                float a = Mathf.PI * 0.5f * DenFacing + Range(rng, -0.7f, 0.7f) * (k < 40 ? 0.45f : 1.3f), y = Range(rng, -0.1f, 0.1f) * s * (k < 40 ? 0.8f : 1.2f);
                var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var at = foot + Vector3.up * (split.y - foot.y + y) + dir * r0 * 1.12f;
                DenHangingBat(b, rng, at, Range(rng, 0.024f, 0.03f) * s, fur);
            }
            foreach (var (from, to) in limbs)
                for (int k = 0; k < 9; k++)
                {
                    var at = Vector3.Lerp(from, to, Range(rng, 0.25f, 0.85f)) - Vector3.up * r0 * 0.3f;
                    DenHangingBat(b, rng, at, Range(rng, 0.022f, 0.028f) * s, fur);
                }
            for (int k = 0; k < 18; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), r = Range(rng, 0.12f, 0.3f) * s;
                var p = foot + new Vector3(Mathf.Cos(a) * r, h * Range(rng, 0.6f, 1.4f), Mathf.Sin(a) * r);
                DenFlyingBat(b, rng, p, Range(rng, 0.04f, 0.05f) * s, a + Mathf.PI * 0.5f, fur);
            }
        }

        // A roost trunk from `foot` `h` tall, `r0` thick at its foot: buttress roots, a jagged broken
        // top; `split` a long dark hollow up the side facing the camera. Its top
        static Vector3 DenRoostTrunk(Builder b, System.Random rng, Vector3 foot, float h, float r0, Color bark, bool split)
        {
            var prev = foot - Vector3.up * 0.01f * h;
            var lean = new Vector3(Range(rng, -0.04f, 0.04f), 0f, Range(rng, -0.04f, 0.04f)) * h;
            for (int k = 1; k <= 4; k++)
            {
                var p = foot + Vector3.up * h * k / 4f + lean * (k / 4f) * (k / 4f);
                AddLimb(b, prev, p, r0 * (1f - 0.12f * (k - 1)), r0 * (1f - 0.12f * k), Shade(rng, bark, 0.06f));
                prev = p;
            }
            for (int k = 0; k < 5; k++) // buttress roots
            {
                float a = k * Mathf.PI * 0.4f + Range(rng, -0.2f, 0.2f);
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                AddLimb(b, foot + d * r0 * 0.55f + Vector3.up * r0 * 0.9f, foot + d * r0 * 1.8f - Vector3.up * 0.004f * h, r0 * 0.45f, r0 * 0.2f, Shade(rng, bark, 0.06f));
            }
            for (int k = 0; k < 4; k++) // the broken top: splinters
            {
                float a = k * Mathf.PI * 0.5f + Range(rng, -0.3f, 0.3f);
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * r0 * 0.4f;
                AddCone(b, rng, prev + d - Vector3.up * 0.01f * h, r0 * 0.3f, Range(rng, 0.05f, 0.12f) * h, Shade(rng, Color.Lerp(bark, DenGreyWood, 0.4f), 0.08f));
            }
            if (split) // the hollow: a dark slot down the face of the trunk
            {
                var face = new Vector3(0f, 0f, DenFacing);
                var side = Vector3.right;
                float y0 = h * 0.12f, y1 = h * 0.62f;
                for (int k = 0; k < 4; k++)
                {
                    float t0 = k / 4f, t1 = (k + 1) / 4f;
                    float w0 = r0 * 0.38f * Mathf.Sin(Mathf.PI * Mathf.Lerp(0.08f, 0.92f, t0)), w1 = r0 * 0.38f * Mathf.Sin(Mathf.PI * Mathf.Lerp(0.08f, 0.92f, t1));
                    var c0 = foot + Vector3.up * Mathf.Lerp(y0, y1, t0) + face * r0 * (1.02f - 0.12f * t0);
                    var c1 = foot + Vector3.up * Mathf.Lerp(y0, y1, t1) + face * r0 * (1.02f - 0.12f * t1);
                    b.AddQuad(c0 - side * w0, c0 + side * w0, c1 + side * w1, c1 - side * w1, new Color(0.05f, 0.04f, 0.035f), c0 - face * r0);
                }
            }
            return prev;
        }

        // Palaeochiropteryx of the Messel lake: drowned trees standing in the shallows, the small bats
        // packed under their loose bark and on the trunks, many hawking moths low over the water
        static void DenLakeSnagRoost(Builder b, System.Random rng, float size, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f), B = 0.01f * s, level = B - 0.004f * s;
            var fur = look.Tint(DenBatFur * 1.15f, 0.08f);
            // the shore: the lake across the back of the tile, reed-mud toward the front
            float Shore(float x) => 0.04f * s + 0.06f * s * Mathf.Sin(x * 5f / s + seed);
            float M(float x, float z) => Mathf.InverseLerp(0.64f * s, 0.54f * s, Mathf.Sqrt(x * x + z * z) + 0.06f * s * DenNoise(seed + 4f, x * 6f / s, z * 6f / s));
            float H(float x, float z)
            {
                float into = (z * -DenFacing - Shore(x)) / (0.1f * s); // >0 out in the lake
                float h = Mathf.Lerp(B + 0.002f * s * DenNoise(seed, x * 6f / s, z * 6f / s), level - 0.008f * s, Mathf.SmoothStep(0f, 1f, into));
                return DenEdge(h, M(x, z) * 1.5f, s);
            }
            Color C(float x, float z, float y) => y < level + 0.001f * s ? Color.Lerp(DenWetMud, DenMud, DenNoise(seed + 3f, x * 14f / s, z * 14f / s))
                                                                         : Color.Lerp(DenMud, new Color(0.36f, 0.34f, 0.22f), DenNoise(seed + 5f, x * 20f / s, z * 20f / s));
            DenGround(b, 0.66f * s, 40, 120, H, C);
            DenWater(b, 0.66f * s, level, H, (x, z) => M(x, z) > 0.5f, new Color(0.28f, 0.33f, 0.26f), new Color(0.08f, 0.15f, 0.15f));
            var bark = look.Tint(DenGreyWood * 0.8f, 0.05f);
            var trunks = new List<(Vector3 foot, float h, float r)>();
            for (int k = 0; k < 3; k++)
            {
                float x = (k - 1) * 0.2f * s + Range(rng, -0.04f, 0.04f) * s;
                var foot = new Vector3(x, level - 0.006f * s, -DenFacing * (Shore(x) + Range(rng, 0.06f, 0.2f) * s));
                float h = Range(rng, 0.26f, 0.36f) * s, r = Range(rng, 0.032f, 0.042f) * s;
                var top = DenRoostTrunk(b, rng, foot, h, r, bark, false);
                for (int j = rng.Next(2, 4); j > 0; j--) // bare broken branches
                {
                    var fork = Vector3.Lerp(foot, top, Range(rng, 0.5f, 0.9f));
                    float a = Range(rng, 0f, Mathf.PI * 2f);
                    AddLimb(b, fork, fork + new Vector3(Mathf.Cos(a), Range(rng, 0.3f, 0.8f), Mathf.Sin(a)) * Range(rng, 0.06f, 0.11f) * s, r * 0.35f, r * 0.1f, Shade(rng, bark, 0.06f));
                }
                trunks.Add((foot, h, r));
            }
            // the bats under the bark: clinging head down round the upper trunks, packed in bands
            foreach (var (foot, h, r) in trunks)
                for (int k = 0; k < 26; k++)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f);
                    var at = foot + Vector3.up * h * Range(rng, 0.5f, 0.85f) + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * r * 1.15f;
                    DenHangingBat(b, rng, at, Range(rng, 0.026f, 0.032f) * s, fur);
                }
            // and hawking low over the water
            for (int k = 0; k < 34; k++)
            {
                float x = Range(rng, -0.45f, 0.45f) * s, z = -DenFacing * Range(rng, 0.05f, 0.45f) * s;
                if (x * x + z * z > 0.3f * s * s) continue;
                DenFlyingBat(b, rng, new Vector3(x, level + Range(rng, 0.03f, 0.12f) * s, z), Range(rng, 0.045f, 0.055f) * s, Range(rng, 0f, Mathf.PI * 2f), fur);
            }
        }

        // Vulcanops, a giant burrowing bat of New Zealand's forest: like the living burrowing bats it
        // chewed its roosts into the soft rotten wood of fallen and standing dead trees, and crawled on
        // the forest floor on folded wings. A great fallen trunk, moss-green and rotting, riddled with
        // round burrow holes, the bats crawling over it and over the litter round it
        static void DenBurrowLog(Builder b, System.Random rng, float size, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            var fur = look.Tint(new Color(0.36f, 0.27f, 0.18f), 0.06f);
            float M(float x, float z) => Mathf.InverseLerp(0.6f * s, 0.48f * s, Mathf.Sqrt(x * x + z * z) + 0.08f * s * DenNoise(seed + 4f, x * 6f / s, z * 6f / s));
            DenGround(b, 0.6f * s, 36, 110, (x, z) => DenEdge(0.004f * s + 0.002f * s * DenNoise(seed, x * 8f / s, z * 8f / s), M(x, z) * 1.5f, s),
                      (x, z, y) => Color.Lerp(new Color(0.24f, 0.18f, 0.11f), new Color(0.40f, 0.30f, 0.17f), DenNoise(seed + 2f, x * 28f / s, z * 28f / s)));
            // the trunk lying across the tile, its broken end toward the camera's right, the root plate at the other
            float th = Range(rng, -0.35f, 0.35f);
            var dir = new Vector3(Mathf.Cos(th), 0f, Mathf.Sin(th));
            float len = 0.72f * s, r = 0.085f * s;
            var start = -dir * len * 0.5f;
            var wood = look.Tint(new Color(0.42f, 0.32f, 0.22f), 0.05f);
            var moss = new Color(0.30f, 0.36f, 0.18f);
            var spine = new Vector3[7];
            var w = new float[7];
            var hh = new float[7];
            for (int i = 0; i < 7; i++)
            {
                spine[i] = start + dir * len * i / 6f + Vector3.up * r * (0.75f - 0.05f * i);
                w[i] = r * (1.1f - 0.05f * i); hh[i] = r * (0.9f - 0.05f * i); // sagging, settling as it rots
            }
            DenLoft(b, spine, w, hh, 14, (i, up) => Color.Lerp(wood, moss, Mathf.Clamp01(up * 1.2f) * Mathf.Clamp01((DenNoise(seed + 9f, i * 1.3f, up * 3f) - 0.5f) * 4f)) * (0.9f + 0.2f * Hash01(spine[i] + Vector3.one * up)), 0.3f);
            // the root plate torn up at its foot: a disc of earth and roots on edge
            var plate = start - dir * r * 0.3f + Vector3.up * r * 1.1f;
            DenDome(b, rng, plate - Vector3.up * r * 1.1f, r * 1.9f, r * 2.6f, 14, 6, seed + 3f, new Color(0.30f, 0.22f, 0.14f), new Color(0.22f, 0.16f, 0.10f));
            for (int k = 0; k < 8; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var from = plate + new Vector3(Mathf.Sin(a) * dir.z, Mathf.Cos(a), -Mathf.Sin(a) * dir.x) * r * 1.6f;
                DenStick(b, rng, from, from + (from - plate).normalized * Range(rng, 0.03f, 0.07f) * s - dir * 0.02f * s, 0.004f * s, new Color(0.30f, 0.24f, 0.16f));
            }
            // the burrows chewed into it: round dark holes on its upper sides, rotten wood fanned out below each
            var side = Vector3.Cross(Vector3.up, dir);
            for (int k = 0; k < 16; k++)
            {
                float t = Range(rng, 0.1f, 0.92f), a = Range(rng, 0.25f, 1.25f) * (rng.NextDouble() < 0.5 ? 1f : -1f);
                int i = Mathf.Clamp(Mathf.RoundToInt(t * 6f), 0, 6);
                var n = (side * Mathf.Sin(a) + Vector3.up * Mathf.Cos(a)).normalized;
                var at = start + dir * len * t + Vector3.up * spine[i].y + new Vector3(n.x * w[i], n.y * hh[i], n.z * w[i]) * 1.01f;
                DenHole(b, at, n, Range(rng, 0.016f, 0.022f) * s, dir);
                DenFlake(b, rng, new Vector3(at.x, 0.005f * s, at.z) + side * Mathf.Sign(a) * (w[i] + 0.015f * s), 0.02f * s, new Color(0.58f, 0.44f, 0.26f));
            }
            // the bats crawling over the trunk and the litter, wings folded
            for (int k = 0; k < 22; k++)
            {
                Vector3 at, heading = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)).normalized;
                if (k < 12)
                {
                    float t = Range(rng, 0.1f, 0.95f);
                    int i = Mathf.Clamp(Mathf.RoundToInt(t * 6f), 0, 6);
                    at = start + dir * len * t + Vector3.up * (spine[i].y + hh[i]) + side * Range(rng, -0.5f, 0.5f) * w[i];
                }
                else
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.12f, 0.42f) * s;
                    at = new Vector3(Mathf.Cos(a) * d, 0.006f * s, Mathf.Sin(a) * d);
                }
                DenCrawlingBat(b, rng, at, Range(rng, 0.055f, 0.07f) * s, heading, fur);
            }
        }

        // A round hole into a surface at `at` facing `n`: a dark disc, sunk a little
        static void DenHole(Builder b, Vector3 at, Vector3 n, float r, Vector3 hint)
        {
            var u = Vector3.Cross(n, hint).normalized;
            var v = Vector3.Cross(n, u);
            const int segs = 8;
            for (int j = 0; j < segs; j++)
            {
                float a0 = j * Mathf.PI * 2f / segs, a1 = (j + 1) * Mathf.PI * 2f / segs;
                b.AddTri(at + n * r * 0.05f, at + (u * Mathf.Cos(a0) + v * Mathf.Sin(a0)) * r, at + (u * Mathf.Cos(a1) + v * Mathf.Sin(a1)) * r,
                         new Color(0.05f, 0.04f, 0.03f), at - n * r * 2f);
            }
        }

        // A bat crawling on its folded wings and hind feet, body low, the folded forearms like elbows
        static void DenCrawlingBat(Builder b, System.Random rng, Vector3 at, float len, Vector3 heading, Color fur)
        {
            var f = heading.normalized;
            var side = Vector3.Cross(Vector3.up, f);
            AddBlob(b, rng, at + Vector3.up * len * 0.12f, len * 0.22f, 0.6f, 0, Shade(rng, fur, 0.1f));
            AddBlob(b, rng, at + f * len * 0.26f + Vector3.up * len * 0.12f, len * 0.13f, 0.9f, 0, Shade(rng, fur * 0.9f, 0.1f));
            for (int k = -1; k <= 1; k += 2) // the folded wings: forearms angled up like a crawling bat's elbows
            {
                var elbow = at + side * k * len * 0.3f + Vector3.up * len * 0.22f + f * len * 0.05f;
                DenRod(b, at + side * k * len * 0.12f + f * len * 0.12f + Vector3.up * len * 0.1f, elbow, len * 0.05f, len * 0.04f, DenBatWing, 0f);
                DenRod(b, elbow, elbow + f * len * 0.25f - Vector3.up * len * 0.2f + side * k * len * 0.04f, len * 0.04f, len * 0.02f, DenBatWing, 0f);
            }
        }

        // A bed of rock: an outline `R(angle)` round `at` from `y0` up to `y1`, sides slightly bulging,
        // a flat top and an underside (seen under overhangs). `color(angle, y, top?, deepIn)`; deepIn
        // (0..1) is how far a side lies back inside the cave mouth at `mouthAz` (NaN: none)
        static void DenSlab(Builder b, Vector3 at, System.Func<float, float> R, float y0, float y1, int segs,
                            System.Func<float, float, bool, float, Vector3, Color> color, float mouthAz, float mouthW)
        {
            var side = new DenMesh();
            float[] ys = { y0, Mathf.Lerp(y0, y1, 0.35f), Mathf.Lerp(y0, y1, 0.8f), y1 };
            float[] bulge = { 0.985f, 1.015f, 1.01f, 0.975f };
            float Deep(float a)
            {
                if (float.IsNaN(mouthAz)) return 0f;
                float off = Mathf.Abs(Mathf.DeltaAngle(a * Mathf.Rad2Deg, mouthAz * Mathf.Rad2Deg)) * Mathf.Deg2Rad;
                return Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((mouthW * 0.85f - off) / 0.25f));
            }
            for (int i = 0; i < ys.Length; i++)
            for (int j = 0; j < segs; j++)
            {
                float a = j * Mathf.PI * 2f / segs, r = R(a) * bulge[i];
                float wob = (y1 - y0) * 0.35f * (Mathf.PerlinNoise(at.x * 40f + Mathf.Cos(a) * 2.5f + i * 0.3f, at.z * 40f + Mathf.Sin(a) * 2.5f) - 0.5f);
                float yy = ys[i] + (i == 0 || i == ys.Length - 1 ? wob * 0.3f : wob);
                var p = at + new Vector3(Mathf.Cos(a) * r, yy, Mathf.Sin(a) * r);
                side.Add(p, color(a, yy, false, Deep(a), p));
            }
            for (int i = 0; i + 1 < ys.Length; i++)
            for (int j = 0; j < segs; j++)
            {
                int p = i * segs + j, q = i * segs + (j + 1) % segs, u = (i + 1) * segs + j, v = (i + 1) * segs + (j + 1) % segs;
                var inside = at + Vector3.up * (ys[i] + ys[i + 1]) * 0.5f;
                side.Tri(p, q, v, inside); side.Tri(p, v, u, inside);
            }
            side.Flush(b);
            // top and underside: discs on a polar grid, each its own vertices (a hard edge at the rim)
            const int capRings = 16;
            for (int face = 0; face < 2; face++)
            {
                var cap = new DenMesh();
                float y = face == 0 ? y1 : y0;
                cap.Add(at + Vector3.up * y, color(0f, y, face == 0, 0f, at + Vector3.up * y));
                for (int i = 1; i <= capRings; i++)
                for (int j = 0; j < segs; j++)
                {
                    float a = j * Mathf.PI * 2f / segs, r = R(a) * (face == 0 ? 0.975f : 0.985f) * i / capRings;
                    var p = at + new Vector3(Mathf.Cos(a) * r, y, Mathf.Sin(a) * r);
                    if (face == 0 && i < capRings) // a weathered top: uneven, pitted
                        p.y += (y1 - y0) * 0.12f * (DenNoise(at.x * 7f + 3f, p.x * 30f, p.z * 30f) - 0.5f) * Mathf.Clamp01(2f * (capRings - i) / capRings);
                    cap.Add(p, color(a, y, face == 0, face == 1 ? 0.6f : 0f, p));
                }
                var inside = at + Vector3.up * (face == 0 ? y - 1f : y + 1f);
                for (int j = 0; j < segs; j++) cap.Tri(0, 1 + j, 1 + (j + 1) % segs, inside);
                for (int i = 1; i < capRings; i++)
                for (int j = 0; j < segs; j++)
                {
                    int p0 = 1 + (i - 1) * segs + j, q0 = 1 + (i - 1) * segs + (j + 1) % segs, p1 = 1 + i * segs + j, q1 = 1 + i * segs + (j + 1) % segs;
                    cap.Tri(p0, p1, q1, inside); cap.Tri(p0, q1, q0, inside);
                }
                cap.Flush(b);
            }
        }

        static void DenBurrowWarren(Builder b, System.Random rng, float size, Color earth, Color dry, int count = 14, float holeK = 1f)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            var holes = Scatter(rng, count, 0.45f * s, 0.13f * s, new List<Vector2>());
            // runways: each burrow joined to its two nearest
            var runs = new List<(Vector2, Vector2)>();
            foreach (var p in holes)
            {
                var near = new List<Vector2>(holes);
                near.Sort((a, c) => (a - p).sqrMagnitude.CompareTo((c - p).sqrMagnitude));
                for (int k = 1; k < Mathf.Min(3, near.Count); k++) runs.Add((p, near[k]));
            }
            float RunAt(float x, float z)
            {
                var q = new Vector2(x, z);
                float best = 0f;
                foreach (var (a, c) in runs)
                {
                    var ab = c - a;
                    float t = Mathf.Clamp01(Vector2.Dot(q - a, ab) / ab.sqrMagnitude);
                    // the path wanders a little
                    var on = a + ab * t + new Vector2(-ab.y, ab.x).normalized * 0.012f * s * Mathf.Sin(t * 7f + a.x * 20f);
                    best = Mathf.Max(best, Mathf.Exp(-(q - on).sqrMagnitude / (0.0001f * s * s)));
                }
                return best;
            }
            // the runways worn bare between the mounds, just over the tile's grass
            float H(float x, float z) => DenEdge(0.0015f * s + 0.001f * s * DenNoise(seed, x * 9f / s, z * 9f / s), RunAt(x, z) * 2.2f - 0.4f, s);
            Color C(float x, float z, float y) => Color.Lerp(earth, dry, DenNoise(seed + 2f, x * 22f / s, z * 22f / s)) * (0.9f + 0.2f * DenNoise(seed + 9f, x * 60f / s, z * 60f / s));
            DenGround(b, 0.6f * s, 50, 150, H, C);
            foreach (var p in holes)
            {
                var at = new Vector3(p.x, 0f, p.y);
                if (rng.NextDouble() < 0.5) DenCraterMound(b, rng, at, Range(rng, 0.055f, 0.08f) * s, s, earth, holeK); // a raised rim round the mouth
                else DenSpoilFan(b, rng, at, Range(rng, 0.06f, 0.09f) * s, Range(rng, 0f, Mathf.PI * 2f), s, earth, holeK); // a fan of earth kicked out
            }
        }

        // A warren's patch of worked ground `R` across, its edge ragged, coloured by `color`; `bump` adds
        // to its height. Its height function, for setting things on it
        static System.Func<float, float, float> DenPatch(Builder b, float s, float seed, float R, int rings, int segs,
                                                         System.Func<float, float, float, Color> color, System.Func<float, float, float> bump = null)
        {
            float M(float x, float z) => Mathf.InverseLerp(R, R * 0.8f, Mathf.Sqrt(x * x + z * z) + 0.1f * s * (DenNoise(seed + 30f, x * 5f / s, z * 5f / s) - 0.5f));
            float H(float x, float z) => DenEdge(0.0025f * s + 0.0015f * s * DenNoise(seed, x * 8f / s, z * 8f / s) + (bump?.Invoke(x, z) ?? 0f), M(x, z) * 1.6f, s);
            DenGround(b, R, rings, segs, H, color);
            return (x, z) => Mathf.Max(H(x, z), 0f);
        }

        // Diictodon's helical burrows: each went down in a tight corkscrew of a few turns to a chamber
        // at the bottom; the earth dug from the coils lies round its mouth in a spiral bank
        static void DenSpiralWarren(Builder b, System.Random rng, float size, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            var soil = look.Tint(new Color(0.50f, 0.46f, 0.38f), 0.04f); // Karoo mudstone, grey-green and maroon
            var gy = DenPatch(b, s, seed, 0.6f * s, 44, 130, (x, z, y) => Color.Lerp(soil, new Color(0.48f, 0.32f, 0.26f), DenNoise(seed + 2f, x * 10f / s, z * 10f / s)) * (0.92f + 0.14f * DenNoise(seed + 9f, x * 50f / s, z * 50f / s)));
            foreach (var p in Scatter(rng, 7, 0.44f * s, 0.2f * s, new List<Vector2>()))
            {
                var at = new Vector3(p.x, 0f, p.y);
                at.y = gy(at.x, at.z);
                float r = Range(rng, 0.07f, 0.085f) * s, a0 = Range(rng, 0f, Mathf.PI * 2f), turn = rng.NextDouble() < 0.5 ? 1f : -1f;
                var line = new List<Vector3>();
                for (int i = 0; i <= 26; i++)
                {
                    float t = i / 26f, a = a0 + turn * t * Mathf.PI * 3.2f, rr = Mathf.Lerp(0.3f, 1f, t) * r;
                    line.Add(new Vector3(p.x + Mathf.Cos(a) * rr, 0f, p.y + Mathf.Sin(a) * rr));
                }
                DenRidge(b, rng, line, 0.014f * s, at.y + 0.009f * s, at.y - 0.001f * s, seed + p.x * 30f, soil * 1.1f, soil * 0.85f);
                DenCraterMound(b, rng, at, 0.03f * s, s, soil, 0.8f);
            }
        }

        // Ramp burrows: a broad trench sloping down from the surface into the dark, banked with its spoil
        // on both sides and roofed over at the mouth; `curve` bends it into an S (Oryctodromeus's)
        static void DenRampWarren(Builder b, System.Random rng, float size, BioworkLook look, int count, float len, float width, float curve)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            bool trias = look.Is("lystrosaurus_murrayi");
            var soil = look.Tint(trias ? new Color(0.52f, 0.38f, 0.28f) : new Color(0.56f, 0.48f, 0.36f), 0.04f);
            var gy = DenPatch(b, s, seed, 0.62f * s, 44, 130, (x, z, y) => Color.Lerp(soil, soil * 0.82f, DenNoise(seed + 2f, x * 14f / s, z * 14f / s)) * (0.92f + 0.14f * DenNoise(seed + 9f, x * 50f / s, z * 50f / s)));
            var dark = new Color(0.06f, 0.045f, 0.035f);
            var places = Scatter(rng, count, count > 2 ? 0.3f * s : 0.18f * s, len * s * 0.9f, new List<Vector2>());
            foreach (var p in places)
            {
                // heading away from the camera a little, so the mouths are seen
                float h = Range(rng, 0f, Mathf.PI * 2f);
                var dir = new Vector3(Mathf.Cos(h), 0f, Mathf.Sin(h));
                if (dir.z * DenFacing > 0.3f) dir = -dir;
                var side = new Vector3(-dir.z, 0f, dir.x);
                var start = new Vector3(p.x, 0f, p.y) - dir * len * s * 0.5f;
                float bend = curve * (rng.NextDouble() < 0.5 ? 1f : -1f);
                Vector3 On(float t) => start + dir * len * s * t + side * bend * 0.06f * s * Mathf.Sin(t * Mathf.PI * 2f);
                var left = new List<Vector3>();
                var right = new List<Vector3>();
                const int n = 14;
                for (int i = 0; i <= n; i++)
                {
                    float t = i / (float)n;
                    var tan = (On(Mathf.Min(1f, t + 0.02f)) - On(Mathf.Max(0f, t - 0.02f))).normalized;
                    var nrm = new Vector3(-tan.z, 0f, tan.x);
                    float w = width * s * Mathf.Lerp(1.3f, 0.9f, t);
                    left.Add(On(t) + nrm * w);
                    right.Add(On(t) - nrm * w);
                    // the floor, sloping down toward the mouth at the far end, darkening into the burrow
                    if (i < n)
                    {
                        float t1 = (i + 1f) / n;
                        var tan1 = (On(Mathf.Min(1f, t1 + 0.02f)) - On(Mathf.Max(0f, t1 - 0.02f))).normalized;
                        var nrm1 = new Vector3(-tan1.z, 0f, tan1.x);
                        float w1 = width * s * Mathf.Lerp(1.3f, 0.9f, t1) * 0.85f, w0 = w * 0.85f;
                        float y0 = gy(On(t).x, On(t).z) + 0.0015f * s, y1 = gy(On(t1).x, On(t1).z) + 0.0015f * s;
                        var c = Color.Lerp(soil * 0.7f, dark, Mathf.Pow(t, 1.6f));
                        b.AddQuad(On(t) - nrm * w0 + Vector3.up * y0, On(t) + nrm * w0 + Vector3.up * y0, On(t1) + nrm1 * w1 + Vector3.up * y1, On(t1) - nrm1 * w1 + Vector3.up * y1, c, On(t) - Vector3.up * s);
                    }
                }
                float top = gy(p.x, p.y);
                DenRidge(b, rng, left, 0.036f * s, top + 0.007f * s, top - 0.001f * s, seed + p.x * 20f, soil * 0.98f, soil * 0.86f);
                DenRidge(b, rng, right, 0.036f * s, top + 0.007f * s, top - 0.001f * s, seed + p.y * 20f, soil * 0.98f, soil * 0.86f);
                // the low roof of earth over the mouth, and the dark arch under its front
                var mouth = On(1f);
                mouth.y = gy(mouth.x, mouth.z);
                var tanEnd = (On(1f) - On(0.96f)).normalized;
                DenDome(b, rng, mouth + tanEnd * width * s * 1.7f, width * s * 2f, width * s * 0.4f, 16, 5, seed + p.x, soil * 1.02f, soil * 0.9f);
                var arch = mouth + tanEnd * width * s * 0.05f;
                var aside = new Vector3(-tanEnd.z, 0f, tanEnd.x);
                const int archSegs = 6;
                for (int j = 0; j < archSegs; j++)
                {
                    float a0 = j * Mathf.PI / archSegs, a1 = (j + 1) * Mathf.PI / archSegs;
                    float aw = width * s * 0.95f, ah = width * s * 0.4f;
                    b.AddTri(arch + Vector3.up * 0.0016f * s, arch + aside * Mathf.Cos(a0) * aw + Vector3.up * (Mathf.Sin(a0) * ah + 0.0016f * s) + tanEnd * Mathf.Sin(a0) * ah * 0.4f,
                             arch + aside * Mathf.Cos(a1) * aw + Vector3.up * (Mathf.Sin(a1) * ah + 0.0016f * s) + tanEnd * Mathf.Sin(a1) * ah * 0.4f, dark, arch + tanEnd * s);
                }
                // and a fan of spoil thrown out at its foot
                var foot = On(0f) - dir * 0.02f * s;
                foot.y = gy(foot.x, foot.z);
                DenSpoilFan(b, rng, foot, width * s * 1.4f, Mathf.Atan2(-dir.z, -dir.x), s, soil, 0.01f, true);
            }
        }

        // Molehills: heaps of fresh loose earth pushed up from the tunnels, no open hole, and the shallow
        // feeding runs showing as low raised ridges winding between them; `k` their size
        static void DenMolehills(Builder b, System.Random rng, float size, Color soil, float k)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            var gy = DenPatch(b, s, seed, 0.6f * s, 40, 120, (x, z, y) => Color.Lerp(soil * 0.8f, soil * 0.7f, DenNoise(seed + 2f, x * 14f / s, z * 14f / s)));
            var hills = Scatter(rng, 26, 0.48f * s, 0.07f * s * k, new List<Vector2>());
            foreach (var p in hills)
            {
                var at = new Vector3(p.x, gy(p.x, p.y), p.y);
                float r = Range(rng, 0.03f, 0.042f) * s * k, h = r * Range(rng, 0.5f, 0.7f);
                var c = Shade(rng, soil * 1.1f, 0.06f);
                DenLathe(b, rng, at, new (float, float, Color)[] { (r * 1.1f, -0.002f * s, c * 0.85f), (r * 0.8f, h * 0.55f, c), (r * 0.45f, h * 0.92f, c * 1.05f), (0.001f, h, c * 1.08f) }, 10, 0.18f);
            }
            // the runs: each hill joined toward its nearest, a low ridge wandering between
            for (int i = 0; i < hills.Count; i += 2)
            {
                var p = hills[i];
                var q = hills[(i + 1 + rng.Next(Mathf.Max(1, hills.Count - 1))) % hills.Count];
                if ((q - p).magnitude > 0.3f * s) continue;
                var line = new List<Vector3>();
                for (int j = 0; j <= 12; j++)
                {
                    float t = j / 12f;
                    var o = Vector2.Lerp(p, q, t) + new Vector2(-(q - p).y, (q - p).x).normalized * 0.02f * s * Mathf.Sin(t * Mathf.PI * 2f + i);
                    line.Add(new Vector3(o.x, 0f, o.y));
                }
                float y = gy(p.x, p.y);
                DenRidge(b, rng, line, 0.008f * s * k, y + 0.004f * s, y - 0.001f * s, seed + i, soil * 0.95f, soil * 0.8f);
            }
        }

        // Epoicotherium swam through loose sand like a golden mole, leaving long winding furrows, the
        // sand heaved up over each run, here and there a collapsed dip where it surfaced
        static void DenSandFurrows(Builder b, System.Random rng, float size, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            var sand = look.Tint(new Color(0.78f, 0.68f, 0.50f), 0.04f);
            var gy = DenPatch(b, s, seed, 0.62f * s, 40, 120, (x, z, y) => Color.Lerp(sand * 0.92f, sand, DenNoise(seed + 2f, x * 16f / s, z * 16f / s)));
            for (int k = 0; k < 7; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), turn = Range(rng, -2.5f, 2.5f);
                var p = new Vector2(Range(rng, -0.3f, 0.3f), Range(rng, -0.3f, 0.3f)) * s;
                var line = new List<Vector3>();
                for (int j = 0; j < 30; j++)
                {
                    a += turn / 30f + Range(rng, -0.25f, 0.25f);
                    p += new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * 0.018f * s;
                    if (p.magnitude > 0.52f * s) break;
                    line.Add(new Vector3(p.x, 0f, p.y));
                }
                if (line.Count < 4) continue;
                float y = gy(line[0].x, line[0].z);
                DenRidge(b, rng, line, 0.009f * s, y + 0.0045f * s, y - 0.001f * s, seed + k * 7f, sand * 1.08f, sand * 0.85f);
                var end = line[line.Count - 1];
                DenCraterMound(b, rng, end + Vector3.up * gy(end.x, end.z), 0.025f * s, s, sand, 0.5f);
            }
        }

        // A pocket gopher's work: fan-shaped mounds of earth pushed out along its tunnels in lines,
        // each with its hole plugged with earth, no runways between
        static void DenGopherMounds(Builder b, System.Random rng, float size, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            var soil = look.Tint(new Color(0.46f, 0.36f, 0.24f), 0.04f);
            var gy = DenPatch(b, s, seed, 0.6f * s, 40, 120, (x, z, y) => Color.Lerp(new Color(0.50f, 0.46f, 0.34f), new Color(0.44f, 0.42f, 0.30f), DenNoise(seed + 2f, x * 14f / s, z * 14f / s)));
            for (int line = 0; line < 3; line++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var p = new Vector2(Range(rng, -0.3f, 0.3f), Range(rng, -0.3f, 0.3f)) * s;
                for (int j = 0; j < 7; j++)
                {
                    a += Range(rng, -0.6f, 0.6f);
                    p += new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * Range(rng, 0.07f, 0.1f) * s;
                    if (p.magnitude > 0.48f * s) { a += Mathf.PI * 0.7f; continue; }
                    // the fan thrown out to one side of the tunnel
                    float toward = a + (j % 2 == 0 ? 1.4f : -1.4f);
                    DenSpoilFan(b, rng, new Vector3(p.x, gy(p.x, p.y), p.y), Range(rng, 0.045f, 0.06f) * s, toward, s, soil * 1.1f, 0.9f, true);
                }
            }
        }

        // The horned armadillo: a few big burrows, each dug into a low bank of its own spoil, and the
        // ground pocked with the small conical probes it dug feeding on grubs
        static void DenArmadilloDigs(Builder b, System.Random rng, float size, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            var soil = look.Tint(new Color(0.58f, 0.50f, 0.38f), 0.04f);
            var gy = DenPatch(b, s, seed, 0.6f * s, 40, 120, (x, z, y) => Color.Lerp(soil * 0.82f, soil * 0.7f, DenNoise(seed + 2f, x * 14f / s, z * 14f / s)));
            var big = Scatter(rng, 4, 0.36f * s, 0.24f * s, new List<Vector2>());
            foreach (var p in big)
                DenSpoilFan(b, rng, new Vector3(p.x, gy(p.x, p.y), p.y), Range(rng, 0.1f, 0.12f) * s, Range(rng, 0f, Mathf.PI * 2f), s, soil * 1.08f, 1.6f);
            foreach (var p in Scatter(rng, 40, 0.5f * s, 0.035f * s, big))
            {
                var at = new Vector3(p.x, gy(p.x, p.y), p.y);
                float r = Range(rng, 0.008f, 0.012f) * s;
                var c = Shade(rng, soil, 0.06f);
                DenLathe(b, rng, at, new (float, float, Color)[] { (r * 1.8f, -0.001f * s, c * 0.9f), (r * 1.2f, 0.003f * s, c * 1.08f), (r * 0.8f, 0.002f * s, c * 0.5f), (0.001f, 0.001f * s, new Color(0.08f, 0.06f, 0.05f)) }, 8, 0.15f);
            }
        }

        // The giant pangolin tears open termite mounds for their termites and dens in burrows, often
        // under a mound: tall laterite mounds, their sides broken into dark galleries, a spill of
        // broken clods at each, and a burrow dug in under one
        static void DenPangolinMounds(Builder b, System.Random rng, float size, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            var laterite = look.Tint(new Color(0.62f, 0.40f, 0.24f), 0.04f);
            var gy = DenPatch(b, s, seed, 0.6f * s, 36, 110, (x, z, y) => Color.Lerp(laterite * 0.85f, new Color(0.46f, 0.36f, 0.24f), DenNoise(seed + 2f, x * 12f / s, z * 12f / s)));
            var dark = new Color(0.08f, 0.05f, 0.04f);
            int k = 0;
            foreach (var p in Scatter(rng, 3, 0.32f * s, 0.26f * s, new List<Vector2>()))
            {
                var at = new Vector3(p.x, gy(p.x, p.y), p.y);
                float r = Range(rng, 0.085f, 0.1f) * s, h = Range(rng, 0.17f, 0.22f) * s;
                var c = Shade(rng, laterite, 0.05f);
                DenLathe(b, rng, at, new (float, float, Color)[] { (r * 1.3f, -0.002f * s, c * 0.85f), (r, h * 0.2f, c), (r * 0.75f, h * 0.55f, c * 1.04f), (r * 0.42f, h * 0.85f, c * 1.08f), (0.001f, h, c * 1.1f) }, 14, 0.12f);
                // the broken side toward the camera: dark galleries torn open, the clods below
                var face = new Vector3(Range(rng, -0.4f, 0.4f), 0f, DenFacing).normalized;
                var side = new Vector3(-face.z, 0f, face.x);
                for (int j = 0; j < 3; j++)
                {
                    var g = at + face * r * (0.95f - 0.15f * j) + Vector3.up * h * (0.15f + 0.2f * j) + side * Range(rng, -0.3f, 0.3f) * r;
                    DenHole(b, g, (face + Vector3.up * 0.2f).normalized, r * Range(rng, 0.28f, 0.38f), Vector3.up);
                }
                for (int j = 0; j < 7; j++)
                {
                    var clod = at + face * r * Range(rng, 1.2f, 2f) + side * Range(rng, -0.8f, 0.8f) * r;
                    clod.y = gy(clod.x, clod.z);
                    AddRock(b, rng, clod, Range(rng, 0.006f, 0.012f) * s, laterite * 1.05f);
                }
                if (k++ == 0) // its den dug in under the mound
                {
                    var den = at - face * r * 1.1f + side * r * 0.5f;
                    den.y = gy(den.x, den.z);
                    DenSpoilFan(b, rng, den, 0.08f * s, Mathf.Atan2(-face.z, -face.x), s, laterite, 1.5f);
                }
            }
        }

        // The honey badger: its burrow dug under a boulder, and the ground all round dug over where it
        // hunted, fresh holes each with its scatter of thrown clods
        static void DenBadgerDigs(Builder b, System.Random rng, float size, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            var soil = look.Tint(new Color(0.62f, 0.50f, 0.36f), 0.04f);
            var gy = DenPatch(b, s, seed, 0.6f * s, 40, 120, (x, z, y) => Color.Lerp(soil * 0.82f, soil * 0.7f, DenNoise(seed + 2f, x * 14f / s, z * 14f / s)));
            var home = new Vector2(Range(rng, -0.08f, 0.08f), Range(rng, -0.08f, 0.08f)) * s;
            var rock = new Vector3(home.x, gy(home.x, home.y), home.y - 0.05f * DenFacing * s);
            AddBlob(b, rng, rock + Vector3.up * 0.03f * s, 0.09f * s, 0.6f, 1, Shade(rng, new Color(0.56f, 0.52f, 0.46f), 0.05f), true);
            DenSpoilFan(b, rng, new Vector3(home.x, gy(home.x, home.y), home.y + 0.04f * DenFacing * s), 0.1f * s, -Mathf.PI * 0.5f * -DenFacing, s, soil * 1.1f, 1.4f);
            foreach (var p in Scatter(rng, 14, 0.5f * s, 0.1f * s, new List<Vector2> { home }))
            {
                var at = new Vector3(p.x, gy(p.x, p.y), p.y);
                float a = Range(rng, 0f, Mathf.PI * 2f);
                DenSpoilFan(b, rng, at, Range(rng, 0.035f, 0.05f) * s, a, s, soil * 1.12f, 0.8f);
                for (int j = 0; j < 3; j++)
                {
                    var clod = at + new Vector3(Mathf.Cos(a + Range(rng, -0.7f, 0.7f)), 0f, Mathf.Sin(a + Range(rng, -0.7f, 0.7f))) * Range(rng, 0.05f, 0.08f) * s;
                    clod.y = gy(clod.x, clod.z);
                    AddRock(b, rng, clod, Range(rng, 0.005f, 0.009f) * s, soil * 1.05f);
                }
            }
        }

        // The crested porcupine dens in burrows among rocks on a hillside, the ground at the mouths
        // littered with dropped black-and-white quills and the bones it gnaws for their minerals
        static void DenPorcupineRocks(Builder b, System.Random rng, float size, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            var soil = look.Tint(new Color(0.54f, 0.46f, 0.34f), 0.04f);
            float Rise(float x, float z) => 0.03f * s * Mathf.Exp(-(x * x + z * z) / (0.08f * s * s)); // the stony knoll
            var gy = DenPatch(b, s, seed, 0.6f * s, 40, 120, (x, z, y) => Color.Lerp(soil * 0.85f, new Color(0.50f, 0.48f, 0.42f), DenNoise(seed + 2f, x * 12f / s, z * 12f / s)), Rise);
            var stone = new Color(0.48f, 0.45f, 0.40f);
            var rocks = Scatter(rng, 7, 0.3f * s, 0.12f * s, new List<Vector2>());
            foreach (var p in rocks)
                AddBlob(b, rng, new Vector3(p.x, gy(p.x, p.y) + 0.015f * s, p.y), Range(rng, 0.05f, 0.08f) * s, 0.65f, 1, Shade(rng, stone, 0.08f), true);
            // the burrow mouths, each beside a rock
            for (int k = 0; k < 3; k++)
            {
                var p = rocks[k % rocks.Count];
                var at = new Vector3(p.x, 0f, p.y + 0.07f * DenFacing * s);
                at.y = gy(at.x, at.z);
                DenSpoilFan(b, rng, at, 0.075f * s, -Mathf.PI * 0.5f * -DenFacing + Range(rng, -0.5f, 0.5f), s, soil * 1.1f, 1.4f);
                for (int j = 0; j < 12; j++) // dropped quills
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.03f, 0.12f) * s;
                    var q0 = at + new Vector3(Mathf.Cos(a) * d, 0.002f * s, Mathf.Sin(a) * d);
                    float qa = Range(rng, 0f, Mathf.PI * 2f);
                    var q1 = q0 + new Vector3(Mathf.Cos(qa), 0.05f, Mathf.Sin(qa)) * Range(rng, 0.03f, 0.05f) * s;
                    DenRod(b, q0, Vector3.Lerp(q0, q1, 0.5f), 0.0018f * s, 0.0018f * s, new Color(0.10f, 0.09f, 0.08f), 0f);
                    DenRod(b, Vector3.Lerp(q0, q1, 0.5f), q1, 0.0018f * s, 0.0008f * s, new Color(0.92f, 0.90f, 0.85f), 0f);
                }
                for (int j = 0; j < 3; j++) // gnawed bones
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.04f, 0.1f) * s;
                    var b0 = at + new Vector3(Mathf.Cos(a) * d, 0.003f * s, Mathf.Sin(a) * d);
                    var b1 = b0 + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)).normalized * Range(rng, 0.03f, 0.05f) * s;
                    DenRod(b, b0, b1, 0.004f * s, 0.003f * s, new Color(0.86f, 0.82f, 0.70f), 0f);
                    AddBlob(b, rng, b1, 0.006f * s, 0.8f, 0, new Color(0.84f, 0.80f, 0.68f));
                }
            }
        }

        // Kryptobaatar in the Gobi's dunes: small burrows in rippled red-orange sand, each with a
        // crescent of sand kicked out, the tiny tracks of the multituberculates between
        static void DenDuneBurrows(Builder b, System.Random rng, float size, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            var sand = look.Tint(new Color(0.80f, 0.56f, 0.38f), 0.04f);
            float ripple(float x, float z) => 0.0012f * s * Mathf.Sin((x * 0.8f + z * 0.6f) * 90f / s + 3f * DenNoise(seed + 4f, x * 4f / s, z * 4f / s));
            var gy = DenPatch(b, s, seed, 0.62f * s, 48, 150, (x, z, y) => sand * (0.9f + 0.08f * Mathf.Sin((x * 0.8f + z * 0.6f) * 90f / s + 3f * DenNoise(seed + 4f, x * 4f / s, z * 4f / s))), ripple);
            foreach (var p in Scatter(rng, 16, 0.48f * s, 0.1f * s, new List<Vector2>()))
            {
                var at = new Vector3(p.x, gy(p.x, p.y), p.y);
                DenSpoilFan(b, rng, at, Range(rng, 0.035f, 0.045f) * s, Range(rng, 0f, Mathf.PI * 2f), s, sand * 1.04f, 0.6f);
                for (int j = 0; j < 6; j++) // tracks: tiny paired dots leading off
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f);
                    var t = at + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * (0.04f + 0.012f * j) * s;
                    t.y = gy(t.x, t.z) + 0.0006f * s;
                    DenFlake(b, rng, t, 0.005f * s, sand * 0.7f);
                }
            }
        }

        // Spadefoot toads dig themselves in backwards with their spades; Eopelobates by its Eocene forest
        // lake: the soft margin of a rain pool dotted with the low rounded humps of loosened soil where
        // toads have dug in, one or two eyes still showing, and a few toads at the water's edge
        static void DenToadPool(Builder b, System.Random rng, float size, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f), level = 0.004f * s;
            var soil = look.Tint(new Color(0.34f, 0.28f, 0.19f), 0.04f);
            float pool(float x, float z) => Mathf.Sqrt(x * x + z * z) / (0.17f * s * (0.8f + 0.4f * DenNoise(seed + 6f, x * 4f / s, z * 4f / s)));
            float Dip(float x, float z) { float d = pool(x, z); return d < 1.2f ? -0.006f * s * Mathf.SmoothStep(0f, 1f, (1.2f - d) / 1.2f) : 0f; }
            var gy = DenPatch(b, s, seed, 0.56f * s, 40, 120, (x, z, y) => y < level + 0.001f * s ? DenWetMud : Color.Lerp(soil, soil * 0.8f, DenNoise(seed + 2f, x * 16f / s, z * 16f / s)), Dip);
            DenWater(b, 0.56f * s, level, (x, z) => gy(x, z), (x, z) => pool(x, z) < 1.3f, new Color(0.28f, 0.30f, 0.22f), new Color(0.12f, 0.16f, 0.12f));
            var skin = look.Tint(new Color(0.42f, 0.38f, 0.24f), 0.05f);
            foreach (var p in Scatter(rng, 20, 0.44f * s, 0.06f * s, new List<Vector2>()))
            {
                if (pool(p.x, p.y) < 1.3f) continue;
                var at = new Vector3(p.x, gy(p.x, p.y), p.y);
                float r = Range(rng, 0.026f, 0.034f) * s;
                DenDome(b, rng, at - Vector3.up * 0.002f * s, r, r * 0.5f, 10, 3, seed + p.x * 40f, soil * 1.15f, soil);
                if (rng.NextDouble() < 0.4) // eyes peeping out
                    for (int k = -1; k <= 1; k += 2)
                        AddBlob(b, rng, at + new Vector3(k * r * 0.2f, r * 0.4f, 0f), r * 0.14f, 0.8f, 0, new Color(0.62f, 0.50f, 0.18f));
            }
            for (int k = 0; k < 5; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = 0.19f * s;
                var at = new Vector3(Mathf.Cos(a) * d, 0f, Mathf.Sin(a) * d);
                at.y = gy(at.x, at.z);
                DenToad(b, rng, at, Range(rng, 0.04f, 0.048f) * s, a + Mathf.PI, skin);
            }
        }

        // A squat toad: the broad body, the head with its big eyes, folded hind legs
        static void DenToad(Builder b, System.Random rng, Vector3 at, float len, float heading, Color skin)
        {
            var f = new Vector3(Mathf.Cos(heading), 0f, Mathf.Sin(heading));
            var side = new Vector3(-f.z, 0f, f.x);
            AddBlob(b, rng, at + Vector3.up * len * 0.25f, len * 0.42f, 0.6f, 0, Shade(rng, skin, 0.08f));
            for (int k = -1; k <= 1; k += 2)
            {
                AddBlob(b, rng, at + f * len * 0.3f + side * k * len * 0.15f + Vector3.up * len * 0.42f, len * 0.1f, 1f, 0, new Color(0.60f, 0.48f, 0.16f));
                AddBlob(b, rng, at - f * len * 0.2f + side * k * len * 0.35f + Vector3.up * len * 0.12f, len * 0.16f, 0.6f, 0, skin * 0.9f);
            }
        }

        // The giant Gippsland earthworm lives in deep burrows in wet blue-grey clay by streams: a seep's
        // dark wet clay, the worms' burrow mouths and their coiled casts heaped by them
        static void DenWormClay(Builder b, System.Random rng, float size, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            var clay = look.Tint(new Color(0.48f, 0.52f, 0.54f), 0.03f);
            var gy = DenPatch(b, s, seed, 0.56f * s, 40, 120, (x, z, y) => Color.Lerp(clay * 0.62f, new Color(0.26f, 0.26f, 0.24f), DenNoise(seed + 2f, x * 10f / s, z * 10f / s)));
            foreach (var p in Scatter(rng, 16, 0.44f * s, 0.09f * s, new List<Vector2>()))
            {
                var at = new Vector3(p.x, gy(p.x, p.y), p.y);
                DenHole(b, at + Vector3.up * 0.0012f * s, Vector3.up, Range(rng, 0.01f, 0.013f) * s, Vector3.right);
                // the cast: a coil of clay pellets heaped beside the mouth
                float a0 = Range(rng, 0f, Mathf.PI * 2f);
                var cast = at + new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0)) * 0.03f * s;
                for (int j = 0; j < 5; j++)
                {
                    float a = j * 1.5f, rr = 0.014f * s * (1f - j / 6f);
                    AddBlob(b, rng, cast + new Vector3(Mathf.Cos(a) * rr, 0.004f * s + j * 0.002f * s, Mathf.Sin(a) * rr), 0.008f * s, 0.8f, 0, Shade(rng, clay * 1.2f, 0.06f));
                }
            }
        }

        // Pneumodesmus's Silurian ground: bare damp sand with a dark crust of microbial mat and the first
        // low mosses, tiny burrow holes and the winding trails of millipedes, a few of them out on it
        static void DenCrustTrails(Builder b, System.Random rng, float size, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            var sand = new Color(0.54f, 0.50f, 0.42f);
            var gy = DenPatch(b, s, seed, 0.56f * s, 36, 110, (x, z, y) => Color.Lerp(sand, new Color(0.20f, 0.24f, 0.16f), Mathf.Clamp01((DenNoise(seed + 2f, x * 9f / s, z * 9f / s) - 0.45f) * 4f)));
            for (int k = 0; k < 10; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var p = new Vector2(Range(rng, -0.35f, 0.35f), Range(rng, -0.35f, 0.35f)) * s;
                var line = new List<Vector3>();
                for (int j = 0; j < 18; j++)
                {
                    a += Range(rng, -0.6f, 0.6f);
                    p += new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * 0.016f * s;
                    if (p.magnitude > 0.48f * s) break;
                    line.Add(new Vector3(p.x, 0f, p.y));
                }
                if (line.Count < 4) continue;
                float y = gy(line[0].x, line[0].z);
                DenRidge(b, rng, line, 0.004f * s, y + 0.0012f * s, y + 0.0002f * s, seed + k, sand * 0.62f, sand * 0.7f);
                var end = line[line.Count - 1];
                DenHole(b, end + Vector3.up * (gy(end.x, end.z) + 0.0015f * s), Vector3.up, 0.006f * s, Vector3.right);
                if (k % 2 == 0) DenMillipede(b, rng, line[line.Count / 2] + Vector3.up * (y + 0.002f * s), a, 0.05f * s, look.Tint(new Color(0.30f, 0.20f, 0.14f), 0.05f));
            }
        }

        // A millipede: a long, thin, ringed body curving over the ground
        static void DenMillipede(Builder b, System.Random rng, Vector3 at, float heading, float len, Color shell)
        {
            var spine = new Vector3[7];
            var w = new float[7];
            float bend = Range(rng, -0.8f, 0.8f);
            for (int i = 0; i < 7; i++)
            {
                float a = heading + bend * (i / 6f - 0.5f);
                spine[i] = at + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * len * (i / 6f - 0.5f) + Vector3.up * len * 0.04f;
                w[i] = len * 0.05f;
            }
            DenLoft(b, spine, w, w, 5, (i, up) => shell * ((i & 1) == 0 ? 1f : 0.8f));
        }

        // The seventeen-year cicadas' emergence: the ground under the trees riddled with their exit holes,
        // a thumb across, mud turrets built over some where the soil was wet, the nymphs' cast skins
        // clinging to a stump
        static void DenCicadaEmergence(Builder b, System.Random rng, float size, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            var soil = look.Tint(new Color(0.36f, 0.28f, 0.19f), 0.04f);
            var gy = DenPatch(b, s, seed, 0.58f * s, 40, 120, (x, z, y) => Color.Lerp(soil, new Color(0.44f, 0.34f, 0.20f), DenNoise(seed + 2f, x * 16f / s, z * 16f / s)));
            var stump = new Vector2(0.05f, 0.08f) * s;
            foreach (var p in Scatter(rng, 150, 0.5f * s, 0.028f * s, new List<Vector2> { stump }))
            {
                var at = new Vector3(p.x, gy(p.x, p.y), p.y);
                if (rng.NextDouble() < 0.16) // a turret of mud, open at the top
                {
                    float r = 0.008f * s, h = Range(rng, 0.014f, 0.022f) * s;
                    var c = Shade(rng, soil * 1.15f, 0.06f);
                    DenLathe(b, rng, at, new (float, float, Color)[] { (r * 1.4f, -0.001f * s, c), (r, h * 0.6f, c), (r * 0.8f, h, c * 1.05f), (r * 0.5f, h * 0.95f, new Color(0.08f, 0.06f, 0.05f)), (0.001f, h * 0.7f, new Color(0.05f, 0.04f, 0.03f)) }, 7, 0.1f);
                }
                else DenHole(b, at + Vector3.up * 0.001f * s, Vector3.up, Range(rng, 0.006f, 0.008f) * s, Vector3.right);
            }
            // the stump, cast skins all over it
            var sAt = new Vector3(stump.x, gy(stump.x, stump.y), stump.y);
            AddLimb(b, sAt - Vector3.up * 0.005f * s, sAt + Vector3.up * 0.09f * s, 0.045f * s, 0.04f * s, new Color(0.34f, 0.28f, 0.20f));
            AddLimb(b, sAt + Vector3.up * 0.09f * s, sAt + Vector3.up * 0.1f * s, 0.04f * s, 0.035f * s, new Color(0.62f, 0.50f, 0.34f));
            for (int k = 0; k < 14; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var on = sAt + new Vector3(Mathf.Cos(a) * 0.045f * s, Range(rng, 0.015f, 0.085f) * s, Mathf.Sin(a) * 0.045f * s);
                AddBlob(b, rng, on, 0.007f * s, 1.5f, 0, new Color(0.62f, 0.44f, 0.22f));
            }
        }

        // The sacred scarab's ground: dung pats, balls of dung cut from them and rolled away (the track
        // of one behind it), the beetles' burrows each with its heap of soil, a ball at the mouth
        // being buried for the brood
        static void DenDungBurrows(Builder b, System.Random rng, float size, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            var sand = look.Tint(new Color(0.72f, 0.62f, 0.46f), 0.04f);
            var gy = DenPatch(b, s, seed, 0.58f * s, 40, 120, (x, z, y) => Color.Lerp(sand, sand * 0.85f, DenNoise(seed + 2f, x * 14f / s, z * 14f / s)));
            var dung = new Color(0.30f, 0.24f, 0.14f);
            var pats = Scatter(rng, 3, 0.3f * s, 0.25f * s, new List<Vector2>());
            foreach (var p in pats)
                DenDome(b, rng, new Vector3(p.x, gy(p.x, p.y) - 0.002f * s, p.y), Range(rng, 0.06f, 0.08f) * s, 0.014f * s, 16, 4, seed + p.x * 9f, dung, dung * 0.8f);
            var burrows = Scatter(rng, 7, 0.46f * s, 0.12f * s, pats);
            foreach (var p in burrows)
            {
                var at = new Vector3(p.x, gy(p.x, p.y), p.y);
                DenCraterMound(b, rng, at, 0.035f * s, s, sand * 1.05f, 0.7f);
                // the brood ball at the mouth, and the beetle at it
                var ball = at + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)).normalized * 0.03f * s;
                ball.y = gy(ball.x, ball.z) + 0.012f * s;
                AddBlob(b, rng, ball, 0.013f * s, 1f, 1, Shade(rng, dung * 1.1f, 0.08f));
                DenBeetle(b, rng, ball + new Vector3(0.012f * s, -0.008f * s, 0f), 0.014f * s);
            }
            // balls on their way, a rolled track behind each
            for (int k = 0; k < 4; k++)
            {
                var from = pats[k % pats.Count];
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                var end = from + dir * Range(rng, 0.12f, 0.2f) * s;
                if (end.magnitude > 0.48f * s) continue;
                for (int j = 2; j <= 10; j++)
                {
                    var t = Vector2.Lerp(from, end, j / 10f) + new Vector2(-dir.y, dir.x) * 0.01f * s * Mathf.Sin(j * 1.3f);
                    DenFlake(b, rng, new Vector3(t.x, gy(t.x, t.y) + 0.0006f * s, t.y), 0.008f * s, sand * 0.72f);
                }
                var ball = new Vector3(end.x, gy(end.x, end.y) + 0.012f * s, end.y);
                AddBlob(b, rng, ball, 0.012f * s, 1f, 1, Shade(rng, dung * 1.1f, 0.08f));
                DenBeetle(b, rng, ball - new Vector3(dir.x, 0f, dir.y) * 0.016f * s - Vector3.up * 0.008f * s, 0.014f * s);
            }
        }

        // A black beetle: the shiny domed body and the head shield
        static void DenBeetle(Builder b, System.Random rng, Vector3 at, float len)
        {
            AddBlob(b, rng, at + Vector3.up * len * 0.2f, len * 0.4f, 0.55f, 0, new Color(0.08f, 0.08f, 0.09f));
            AddBlob(b, rng, at + new Vector3(len * 0.35f, len * 0.15f, 0f), len * 0.22f, 0.5f, 0, new Color(0.10f, 0.10f, 0.11f));
        }

        static void DenNestingGround(Builder b, System.Random rng, float size, Color birds)
        {
            float s = size, seed = Range(rng, 0f, 100f), B = 0.008f * s, level = B - 0.0015f * s;
            float Outline(float x, float z) => 0.6f * s * (0.85f + 0.3f * Mathf.PerlinNoise(seed + x * 3f, seed + z * 3f));
            // the colony's ground, whitened by its droppings, out to its irregular edge
            float M(float x, float z) => Mathf.InverseLerp(1.1f, 0.96f, Mathf.Sqrt(x * x + z * z) / Outline(x, z));
            float H(float x, float z) => DenEdge(B + 0.006f * s * (DenNoise(seed, x * 4f / s, z * 4f / s) - 0.5f), M(x, z) * 1.5f, s);
            Color C(float x, float z, float y)
            {
                float r = Mathf.Sqrt(x * x + z * z), n = DenNoise(seed + 2f, x * 30f / s, z * 30f / s);
                var mud = Color.Lerp(DenMud, DenDryMud, DenNoise(seed + 3f, x * 8f / s, z * 8f / s));
                // droppings whiten the ground, thickest among the nests
                float white = Mathf.Clamp01(1.2f - r / Outline(x, z)) * (0.3f + 0.7f * n);
                return Color.Lerp(mud, DenGuano, white * 0.55f);
            }
            DenGround(b, 0.75f * s, 60, 160, H, C);
            DenWater(b, 0.75f * s, level, H, (x, z) => M(x, z) > 0.7f, new Color(0.40f, 0.38f, 0.30f), new Color(0.30f, 0.32f, 0.28f));
            // the nests on a jittered hex lattice, a neck's reach apart
            float gap = 0.068f * s;
            for (int row = -10; row <= 10; row++)
            for (int col = -10; col <= 10; col++)
            {
                float x = (col + 0.5f * (row & 1)) * gap + Range(rng, -0.2f, 0.2f) * gap, z = row * gap * 0.866f + Range(rng, -0.2f, 0.2f) * gap;
                if (M(x, z) < 0.9f || rng.NextDouble() < 0.08) continue;
                float y = H(x, z);
                if (y < level - 0.001f * s) continue; // none in the puddles
                float r = Range(rng, 0.018f, 0.022f) * s;
                DenMudNest(b, rng, new Vector3(x, y, z), r, s);
                // a bird brooding on one nest in five or so
                if (birds.a > 0f && rng.NextDouble() < 0.24) DenFlamingo(b, rng, new Vector3(x, y + r * 0.75f, z), 0.085f * s, birds, true);
            }
            // and some standing about among the nests
            for (int k = 0; birds.a > 0f && k < 8; k++)
            {
                float x = Range(rng, -0.45f, 0.45f) * s, z = Range(rng, -0.45f, 0.45f) * s;
                if (M(x, z) < 0.9f) continue;
                DenFlamingo(b, rng, new Vector3(x, H(x, z), z), 0.1f * s, birds, false);
            }
            // pebbles, broken shell and moulted feathers about the colony
            for (int k = 0; k < (birds.a > 0f ? 70 : 160); k++)
            {
                float x = Range(rng, -0.7f, 0.7f) * s, z = Range(rng, -0.7f, 0.7f) * s;
                if (M(x, z) < 0.6f) continue;
                var at = new Vector3(x, H(x, z), z);
                if (rng.NextDouble() < 0.5) AddRock(b, rng, at, Range(rng, 0.002f, 0.005f) * s, Color.Lerp(DenDryMud, ShellGrey, Range(rng, 0f, 1f)));
                else DenFeather(b, rng, at + Vector3.up * 0.0008f * s, Range(rng, 0.008f, 0.014f) * s);
            }
        }

        // Maiasaura's colony (Egg Mountain): nest mounds of earth about two metres across with a bowl
        // in the top, spaced about an adult's length apart; eggs laid in rings in the bowl, some nests
        // covered with a heap of plants whose rotting warmed them, in some the hatchlings, which stayed
        // in the nest and trampled the shells to fragments; the ground between trodden bare
        static void DenMoundColony(Builder b, System.Random rng, float size, BioworkLook look)
        {
            float s = size, seed = Range(rng, 0f, 100f), B = 0.006f * s;
            float Outline(float x, float z) => 0.58f * s * (0.85f + 0.3f * Mathf.PerlinNoise(seed + x * 3f, seed + z * 3f));
            float M(float x, float z) => Mathf.InverseLerp(1.1f, 0.94f, Mathf.Sqrt(x * x + z * z) / Outline(x, z));
            float H(float x, float z) => DenEdge(B + 0.004f * s * (DenNoise(seed, x * 4f / s, z * 4f / s) - 0.5f), M(x, z) * 1.5f, s);
            var earth = look.Tint(new Color(0.55f, 0.47f, 0.34f), 0.04f);
            Color C(float x, float z, float y) => Color.Lerp(earth, new Color(0.47f, 0.42f, 0.30f), DenNoise(seed + 2f, x * 14f / s, z * 14f / s)) * (0.94f + 0.1f * DenNoise(seed + 3f, x * 40f / s, z * 40f / s));
            DenGround(b, 0.7f * s, 48, 140, H, C);
            // the nests: a hex lattice an adult's length apart, jittered
            float gap = 0.21f * s;
            var plants = new Color(0.36f, 0.38f, 0.18f);
            int n = 0;
            for (int row = -3; row <= 3; row++)
            for (int col = -3; col <= 3; col++)
            {
                float x = (col + 0.5f * (row & 1)) * gap + Range(rng, -0.12f, 0.12f) * gap, z = row * gap * 0.866f + Range(rng, -0.12f, 0.12f) * gap;
                if (M(x, z) < 0.95f || Mathf.Sqrt(x * x + z * z) > 0.5f * s) continue;
                var at = new Vector3(x, H(x, z), z);
                float r = Range(rng, 0.055f, 0.065f) * s, h = r * 0.42f;
                var mound = Shade(rng, Color.Lerp(earth, DenEarth, 0.5f), 0.06f);
                var profile = new (float, float, Color)[]
                {
                    (r * 1.25f, -0.002f * s, mound * 0.9f), (r * 1.0f, h * 0.55f, mound), (r * 0.72f, h, mound * 1.05f),
                    (r * 0.5f, h * 0.92f, mound), (r * 0.36f, h * 0.55f, mound * 0.75f), (0.001f, h * 0.45f, mound * 0.7f),
                };
                DenLathe(b, rng, at, profile, 20, 0.06f);
                int kind = n++ % 3; // eggs in rings; heaped over with plants; hatched, with the young in it
                var bowl = at + Vector3.up * h * 0.5f;
                if (kind == 0)
                    for (int ring = 0; ring < 2; ring++)
                    {
                        int count = ring == 0 ? 11 : 6;
                        float rr = r * (ring == 0 ? 0.34f : 0.17f);
                        for (int j = 0; j < count; j++)
                        {
                            float a = j * Mathf.PI * 2f / count + ring * 0.3f;
                            var egg = bowl + new Vector3(Mathf.Cos(a) * rr, 0.01f * s + ring * 0.006f * s, Mathf.Sin(a) * rr);
                            DenEgg(b, egg, new Vector3(Mathf.Cos(a), 0.8f, Mathf.Sin(a)), 0.016f * s, new Color(0.66f, 0.60f, 0.52f));
                        }
                    }
                else if (kind == 1)
                {
                    DenDome(b, rng, bowl - Vector3.up * 0.004f * s, r * 0.62f, r * 0.42f, 14, 5, Range(rng, 0f, 50f), plants, new Color(0.42f, 0.32f, 0.18f));
                    for (int j = 0; j < 14; j++)
                    {
                        float a = Range(rng, 0f, Mathf.PI * 2f);
                        var on = bowl + new Vector3(Mathf.Cos(a) * r * 0.5f, r * 0.25f, Mathf.Sin(a) * r * 0.5f);
                        var d = new Vector3(Range(rng, -1f, 1f), Range(rng, -0.3f, 0.3f), Range(rng, -1f, 1f)).normalized * Range(rng, 0.03f, 0.05f) * s;
                        DenStick(b, rng, on - d * 0.5f, on + d * 0.5f, 0.0025f * s, Shade(rng, new Color(0.40f, 0.36f, 0.20f), 0.12f));
                    }
                }
                else
                {
                    for (int j = 0; j < 12; j++) // the trampled shell
                    {
                        float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0f, 0.4f) * r;
                        DenFlake(b, rng, bowl + new Vector3(Mathf.Cos(a) * d, 0.004f * s, Mathf.Sin(a) * d), Range(rng, 0.006f, 0.01f) * s, new Color(0.66f, 0.60f, 0.52f));
                    }
                    for (int j = rng.Next(3, 5); j > 0; j--)
                    {
                        float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.05f, 0.35f) * r;
                        DenHatchling(b, rng, bowl + new Vector3(Mathf.Cos(a) * d, 0.003f * s, Mathf.Sin(a) * d), Range(rng, 0.03f, 0.038f) * s, look.Tint(new Color(0.48f, 0.44f, 0.32f), 0.05f));
                    }
                }
            }
            // shell fragments and trodden plant litter between the nests
            for (int k = 0; k < 90; k++)
            {
                float x = Range(rng, -0.55f, 0.55f) * s, z = Range(rng, -0.55f, 0.55f) * s;
                if (M(x, z) < 0.7f) continue;
                DenFlake(b, rng, new Vector3(x, H(x, z) + 0.0008f * s, z), Range(rng, 0.008f, 0.016f) * s,
                         rng.NextDouble() < 0.4 ? new Color(0.66f, 0.60f, 0.52f) : new Color(0.40f, 0.38f, 0.20f));
            }
        }

        // An egg `len` long, its long axis along `axis`
        static void DenEgg(Builder b, Vector3 at, Vector3 axis, float len, Color shell)
        {
            axis = axis.normalized;
            DenLoft(b, new[] { at - axis * len * 0.5f, at - axis * len * 0.2f, at + axis * len * 0.15f, at + axis * len * 0.5f },
                    new[] { 0.16f * len, 0.36f * len, 0.36f * len, 0.2f * len }, new[] { 0.16f * len, 0.34f * len, 0.34f * len, 0.18f * len }, 6,
                    (i, up) => shell * (0.85f + 0.15f * up));
        }

        // A hatchling duckbill crouched in the nest: body, big head, tail
        static void DenHatchling(Builder b, System.Random rng, Vector3 at, float len, Color skin)
        {
            float a = Range(rng, 0f, Mathf.PI * 2f);
            var f = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
            DenLoft(b, new[] { at - f * len * 0.5f + Vector3.up * len * 0.05f, at - f * len * 0.15f + Vector3.up * len * 0.14f, at + f * len * 0.12f + Vector3.up * len * 0.16f, at + f * len * 0.28f + Vector3.up * len * 0.22f, at + f * len * 0.42f + Vector3.up * len * 0.2f },
                    new[] { 0.02f * len, 0.12f * len, 0.13f * len, 0.11f * len, 0.06f * len }, new[] { 0.02f * len, 0.12f * len, 0.13f * len, 0.1f * len, 0.05f * len }, 6,
                    (i, up) => skin * (0.85f + 0.2f * up));
        }

        // A flamingo: pink body, the long S of the neck, the bent bill black-tipped; brooding, sitting
        // folded on its nest, or standing on its long legs
        static void DenFlamingo(Builder b, System.Random rng, Vector3 at, float h, Color pink, bool brooding)
        {
            float a = Range(rng, 0f, Mathf.PI * 2f);
            var f = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
            var body = at + Vector3.up * (brooding ? h * 0.18f : h * 0.62f);
            if (!brooding)
                for (int k = -1; k <= 1; k += 2)
                    DenRod(b, body + new Vector3(-f.z, 0f, f.x) * k * h * 0.04f, at + new Vector3(-f.z, 0f, f.x) * k * h * 0.05f, h * 0.012f, h * 0.01f, pink * 0.85f, 0f);
            AddBlob(b, rng, body, h * 0.16f, 0.75f, 0, pink);
            AddBlob(b, rng, body - f * h * 0.14f + Vector3.up * h * 0.02f, h * 0.08f, 0.6f, 0, new Color(0.14f, 0.10f, 0.10f)); // black flight feathers at the tail
            var n0 = body + f * h * 0.12f + Vector3.up * h * 0.06f;
            var n1 = n0 + f * h * 0.08f + Vector3.up * h * (brooding ? 0.12f : 0.22f);
            var n2 = n1 - f * h * 0.02f + Vector3.up * h * (brooding ? 0.1f : 0.16f);
            DenRod(b, n0, n1, h * 0.025f, h * 0.02f, pink * 1.05f, 0f);
            DenRod(b, n1, n2, h * 0.02f, h * 0.02f, pink * 1.05f, 0f);
            AddBlob(b, rng, n2, h * 0.04f, 0.9f, 0, pink * 1.05f);
            DenRod(b, n2 + f * h * 0.02f, n2 + f * h * 0.08f - Vector3.up * h * 0.04f, h * 0.018f, h * 0.008f, new Color(0.12f, 0.10f, 0.10f), 0f);
        }

        // ---------- Ground and water ----------

        // A work's ground fading into the tile's: `m` 1 where it is the work's (height h), eased down to
        // just under the tile's surface where it is 0, so the work's patch ends in an irregular edge
        static float DenEdge(float h, float m, float s) => Mathf.Lerp(-0.006f * s, h, Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(m)));

        // Fractal value noise 0..1 (Perlin, three octaves)
        static float DenNoise(float seed, float x, float z) =>
            (Mathf.PerlinNoise(seed + x, seed * 1.7f + z) * 0.57f + Mathf.PerlinNoise(seed + 31f + x * 2.1f, seed + z * 2.1f) * 0.29f +
             Mathf.PerlinNoise(seed + 77f + x * 4.3f, seed + 13f + z * 4.3f) * 0.14f);

        static float DenNoise3(float seed, Vector3 p) =>
            (DenNoise(seed, p.x, p.y) + DenNoise(seed + 11f, p.y, p.z) + DenNoise(seed + 23f, p.z, p.x)) / 3f * 1.3f - 0.15f;

        static Vector3 Random3Den(System.Random rng) => new(Range(rng, -1f, 1f), Range(rng, -1f, 1f), Range(rng, -1f, 1f));

        // A smooth-shaded mesh of shared vertices: normals summed from the faces round each vertex.
        // Each triangle is wound to face away from its `inside` point.
        sealed class DenMesh
        {
            readonly List<Vector3> v = new();
            readonly List<Color> c = new();
            readonly List<int> t = new();
            readonly List<Vector3> ins = new();
            public int Count => v.Count;
            public Vector3 this[int i] => v[i];
            public int Add(Vector3 p, Color col) { v.Add(p); c.Add(col); return v.Count - 1; }
            public void Tri(int a, int b, int d, Vector3 inside) { t.Add(a); t.Add(b); t.Add(d); ins.Add(inside); }
            public void TriUp(int a, int b, int d) => Tri(a, b, d, (v[a] + v[b] + v[d]) / 3f - Vector3.up);
            public void Flush(Builder b)
            {
                var n = new Vector3[v.Count];
                for (int i = 0, f = 0; i < t.Count; i += 3, f++)
                {
                    int a = t[i], bb = t[i + 1], cc = t[i + 2];
                    var fn = Vector3.Cross(v[bb] - v[a], v[cc] - v[a]);
                    if (Vector3.Dot(fn, (v[a] + v[bb] + v[cc]) / 3f - ins[f]) < 0f) { t[i + 1] = cc; t[i + 2] = bb; fn = -fn; }
                    n[a] += fn; n[bb] += fn; n[cc] += fn;
                }
                int o = b.VertexCount;
                for (int i = 0; i < v.Count; i++) b.AddVertex(v[i], n[i].sqrMagnitude > 1e-12f ? n[i].normalized : Vector3.up, c[i]);
                for (int i = 0; i < t.Count; i += 3)
                {
                    var fn = Vector3.Cross(v[t[i + 1]] - v[t[i]], v[t[i + 2]] - v[t[i]]);
                    var cen = (v[t[i]] + v[t[i + 1]] + v[t[i + 2]]) / 3f;
                    b.AddSharedTri(o + t[i], o + t[i + 1], o + t[i + 2], cen - fn.normalized);
                }
            }
        }

        // A disc of ground of `radius` on a polar grid, heights and colours from the functions
        static void DenGround(Builder b, float radius, int rings, int segs, System.Func<float, float, float> height,
                              System.Func<float, float, float, Color> color, Vector3 offset = default)
        {
            var m = new DenMesh();
            float h0 = height(0f, 0f);
            m.Add(offset + new Vector3(0f, h0, 0f), color(0f, 0f, h0));
            for (int i = 1; i <= rings; i++)
            {
                float r = radius * i / rings;
                for (int j = 0; j < segs; j++)
                {
                    float a = (j + 0.5f * (i & 1)) * Mathf.PI * 2f / segs;
                    float x = Mathf.Cos(a) * r, z = Mathf.Sin(a) * r, y = height(x, z);
                    m.Add(offset + new Vector3(x, y, z), color(x, z, y) * (0.96f + 0.08f * Hash01(new Vector3(x, 0f, z))));
                }
            }
            // (none where the patch has sunk under the tile's surface)
            float under = offset.y - 0.003f * radius;
            DenPolarTris(m, rings, segs, (a, c, d) => m[a].y > under || m[c].y > under || m[d].y > under);
            m.Flush(b);
        }

        // Triangles of a polar grid (centre 0, then `segs` a ring); `keep` drops triangles
        static void DenPolarTris(DenMesh m, int rings, int segs, System.Func<int, int, int, bool> keep)
        {
            int R(int i, int j) => 1 + (i - 1) * segs + ((j % segs) + segs) % segs;
            void T(int a, int c, int d) { if (keep == null || keep(a, c, d)) m.TriUp(a, c, d); }
            for (int j = 0; j < segs; j++) T(0, R(1, j), R(1, j + 1));
            for (int i = 1; i < rings; i++)
            for (int j = 0; j < segs; j++)
            {
                // (ring i+1 is turned half a step from ring i: the quad's diagonal is close enough)
                int a = R(i, j), c = R(i, j + 1), d = R(i + 1, j), e = R(i + 1, j + 1);
                T(a, d, e); T(a, e, c);
            }
        }

        // Still water at `level` over the ground (shown where the ground is lower), dark where deep;
        // `where` keeps part of it (x, z)
        static void DenWater(Builder b, float radius, float level, System.Func<float, float, float> ground,
                             System.Func<float, float, bool> where, Color? shallow = null, Color? deep = null)
        {
            const int rings = 40, segs = 110;
            var m = new DenMesh();
            var wet = new List<bool>();
            Color sh = shallow ?? DenShallow, dp = deep ?? DenDeep;
            void Add(float x, float z)
            {
                float depth = level - ground(x, z);
                wet.Add(depth > -0.01f * radius && x * x + z * z < 0.6f * radius * radius && (where == null || where(x, z)));
                var c = Color.Lerp(sh, dp, Mathf.SmoothStep(0f, 1f, depth / (0.008f * radius)));
                c *= 0.94f + 0.12f * Mathf.PerlinNoise(x * 9f / radius + 5f, z * 3f / radius); // ripples of light
                m.Add(new Vector3(x, level, z), c);
            }
            Add(0f, 0f);
            for (int i = 1; i <= rings; i++)
            for (int j = 0; j < segs; j++)
            {
                float a = (j + 0.5f * (i & 1)) * Mathf.PI * 2f / segs, r = radius * 0.97f * i / rings;
                Add(Mathf.Cos(a) * r, Mathf.Sin(a) * r);
            }
            DenPolarTris(m, rings, segs, (a, c, d) => wet[a] || wet[c] || wet[d]);
            m.Flush(b);
        }

        // ---------- Shapes ----------

        // A surface of revolution round `at`: profile points (radius, height, colour) from the outside in;
        // `stretch` (0..1) pushes it out on one side, toward `toward`
        static void DenLathe(Builder b, System.Random rng, Vector3 at, (float r, float y, Color c)[] profile, int segs,
                             float jitter, float stretch = 0f, float toward = 0f)
        {
            var m = new DenMesh();
            float rot = Range(rng, 0f, Mathf.PI * 2f);
            var wob = new float[segs];
            for (int j = 0; j < segs; j++) wob[j] = 1f + Range(rng, -jitter, jitter);
            for (int i = 0; i < profile.Length; i++)
            for (int j = 0; j < segs; j++)
            {
                float a = rot + j * Mathf.PI * 2f / segs;
                float k = (1f + stretch * Mathf.Max(0f, Mathf.Cos(a - toward)) * (i < profile.Length - 2 ? 1f : 0.3f)) * Mathf.Lerp(1f, wob[j], 0.7f + 0.3f * Mathf.Sin(i * 1.7f));
                var p = at + new Vector3(Mathf.Cos(a) * profile[i].r * k, profile[i].y, Mathf.Sin(a) * profile[i].r * k);
                m.Add(p, profile[i].c * (0.92f + 0.16f * Hash01(p)));
            }
            for (int i = 0; i + 1 < profile.Length; i++)
            for (int j = 0; j < segs; j++)
            {
                int a = i * segs + j, c = i * segs + (j + 1) % segs, d = (i + 1) * segs + j, e = (i + 1) * segs + (j + 1) % segs;
                // outward and upward: away from a point below on the axis
                var inside = at + Vector3.up * (Mathf.Min(profile[i].y, profile[i + 1].y) - 0.05f);
                bool hollow = profile[i + 1].y < profile[i].y && profile[i + 1].r < profile[i].r; // going down into a crater: faces up and in
                if (hollow) { var cen = (m[a] + m[e]) * 0.5f; inside = cen - Vector3.up * 0.01f + (cen - new Vector3(at.x, cen.y, at.z)) * 0.5f; }
                m.Tri(a, c, e, inside); m.Tri(a, e, d, inside);
            }
            m.Flush(b);
        }

        // A bent stick from a to b (two six-sided lengths), a pale cut end
        static void DenStick(Builder b, System.Random rng, Vector3 a, Vector3 c, float r, Color color)
        {
            var mid = (a + c) * 0.5f + Random3Den(rng) * (c - a).magnitude * 0.04f;
            var col = Shade(rng, color, 0.12f);
            DenRod(b, a, mid, r, r * 0.92f, col, Range(rng, 0f, 1f));
            DenRod(b, mid, c, r * 0.92f, r * 0.75f, col * 0.95f, Range(rng, 0f, 1f));
        }

        // A four-sided rod (a stick seen from afar), each side its own shade
        static void DenRod(Builder b, Vector3 from, Vector3 to, float r0, float r1, Color color, float turn)
        {
            var axis = (to - from).normalized;
            var u = Vector3.Cross(axis, Mathf.Abs(axis.y) < 0.99f ? Vector3.up : Vector3.right).normalized;
            var v = Vector3.Cross(axis, u);
            var inside = (from + to) * 0.5f;
            for (int i = 0; i < 4; i++)
            {
                float a0 = (i + turn) * Mathf.PI * 0.5f, a1 = (i + 1 + turn) * Mathf.PI * 0.5f;
                var d0 = u * Mathf.Cos(a0) + v * Mathf.Sin(a0);
                var d1 = u * Mathf.Cos(a1) + v * Mathf.Sin(a1);
                b.AddQuad(from + d0 * r0, from + d1 * r0, to + d1 * r1, to + d0 * r1, color * (0.88f + 0.08f * i), inside);
            }
        }

        // A grey dead tree standing in the water, a few bare broken branches
        static void DenSnag(Builder b, System.Random rng, Vector3 root, float h, Color color)
        {
            var lean = new Vector3(Range(rng, -0.05f, 0.05f), 0f, Range(rng, -0.05f, 0.05f)) * h;
            var top = root + Vector3.up * h + lean;
            AddLimb(b, root, Vector3.Lerp(root, top, 0.5f), 0.022f * h, 0.017f * h, Shade(rng, color, 0.1f));
            AddLimb(b, Vector3.Lerp(root, top, 0.5f), top, 0.017f * h, 0.006f * h, Shade(rng, color, 0.1f));
            for (int k = rng.Next(3, 6); k > 0; k--)
            {
                var fork = Vector3.Lerp(root, top, Range(rng, 0.45f, 0.9f));
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var tip = fork + new Vector3(Mathf.Cos(a), Range(rng, 0.3f, 0.9f), Mathf.Sin(a)) * Range(rng, 0.12f, 0.3f) * h;
                AddLimb(b, fork, tip, 0.009f * h, 0.003f * h, Shade(rng, color, 0.1f));
            }
        }

        // A gnawed stump: bark below, the beaver's hourglass cut tapering to a pale point, chips round it
        static void DenStump(Builder b, System.Random rng, Vector3 root, float r, float s)
        {
            float h = Range(rng, 0.025f, 0.04f) * s;
            AddLimb(b, root - Vector3.up * 0.005f * s, root + Vector3.up * h, r * 1.1f, r, Shade(rng, DenAspenBark * 0.85f, 0.08f));
            var top = root + Vector3.up * h;
            AddLimb(b, top, top + Vector3.up * r * 1.6f + Random3Den(rng) * r * 0.3f, r, r * 0.08f, Shade(rng, new Color(0.92f, 0.74f, 0.48f), 0.05f));
            for (int k = 0; k < 14; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 1.3f, 3.5f) * r;
                var at = root + new Vector3(Mathf.Cos(a) * d, 0.001f * s, Mathf.Sin(a) * d);
                DenFlake(b, rng, at, Range(rng, 0.003f, 0.006f) * s, DenPeeled);
            }
        }

        // A fallen trunk lying from `foot` along `dir`, branches on the far end; `chewed`: the cut end
        // is a point, the bark gnawed off in patches
        static void DenLog(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float len, float r, Color bark, bool chewed)
        {
            dir = dir.normalized;
            var end = foot + dir * len;
            int n = 5;
            var prev = foot + Vector3.up * r * 0.7f;
            for (int k = 1; k <= n; k++)
            {
                var p = foot + dir * len * k / n + Vector3.up * r * 0.7f;
                var col = chewed && rng.NextDouble() < 0.35 ? DenPeeled : bark;
                AddLimb(b, prev, p, r * (1f - 0.08f * (k - 1)), r * (1f - 0.08f * k), Shade(rng, col, 0.08f));
                prev = p;
            }
            if (chewed) AddLimb(b, foot + Vector3.up * r * 0.7f, foot - dir * r * 1.6f + Vector3.up * r * 0.7f, r, r * 0.1f, Shade(rng, DenPeeled, 0.05f));
            for (int k = rng.Next(3, 6); k > 0; k--)
            {
                var fork = foot + dir * len * Range(rng, 0.5f, 1f) + Vector3.up * r * 0.7f;
                var side = Vector3.Cross(dir, Vector3.up) * (rng.NextDouble() < 0.5 ? 1f : -1f);
                var tip = fork + (dir * 0.6f + side * Range(rng, 0.3f, 0.9f) + Vector3.up * Range(rng, 0f, 0.4f)).normalized * len * Range(rng, 0.25f, 0.45f);
                AddLimb(b, fork, tip, r * 0.35f, r * 0.12f, Shade(rng, bark, 0.08f));
            }
        }

        // A small flat flake (a wood chip, a feather's vane) lying on the ground
        static void DenFlake(Builder b, System.Random rng, Vector3 at, float len, Color color)
        {
            float a = Range(rng, 0f, Mathf.PI * 2f);
            var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * len * 0.5f;
            var w = new Vector3(-d.z, 0f, d.x) * 0.45f;
            var lift = Vector3.up * len * 0.15f;
            b.AddTri(at - d, at + w + lift, at + d, Shade(rng, color, 0.1f), at - Vector3.up);
            b.AddTri(at - d, at + d, at - w, Shade(rng, color, 0.1f) * 0.9f, at - Vector3.up);
        }

        static void DenFeather(Builder b, System.Random rng, Vector3 at, float len)
        {
            var col = rng.NextDouble() < 0.5 ? new Color(0.95f, 0.78f, 0.78f) : new Color(0.96f, 0.94f, 0.92f);
            DenFlake(b, rng, at, len, col);
        }







        // A dome (half an ellipsoid) of mud with sticks' colour worked through it, lumpy
        static void DenDome(Builder b, System.Random rng, Vector3 at, float r, float h, int segs, int rings, float seed, Color mud, Color sticks)
        {
            var m = new DenMesh();
            for (int i = 0; i <= rings; i++)
            for (int j = 0; j < segs; j++)
            {
                float lat = i / (float)rings * Mathf.PI * 0.5f, a = j * Mathf.PI * 2f / segs;
                var d = new Vector3(Mathf.Cos(a) * Mathf.Cos(lat), Mathf.Sin(lat), Mathf.Sin(a) * Mathf.Cos(lat));
                float k = 1f + 0.12f * (DenNoise3(seed, d * 3f) - 0.5f) + 0.06f * (DenNoise3(seed + 4f, d * 9f) - 0.5f);
                var p = at + new Vector3(d.x * r, d.y * h, d.z * r) * k;
                var c = Color.Lerp(mud, sticks, DenNoise3(seed + 9f, d * 12f)) * (0.85f + 0.15f * d.y);
                m.Add(p, c);
            }
            int top = m.Add(at + Vector3.up * h * 1.02f, mud);
            for (int i = 0; i < rings; i++)
            for (int j = 0; j < segs; j++)
            {
                int a = i * segs + j, c = i * segs + (j + 1) % segs, d = (i + 1) * segs + j, e = (i + 1) * segs + (j + 1) % segs;
                m.Tri(a, c, e, at); m.Tri(a, e, d, at);
            }
            for (int j = 0; j < segs; j++) m.Tri(rings * segs + j, rings * segs + (j + 1) % segs, top, at);
            m.Flush(b);
        }

        // A ridge along `line`: a rounded bank `width` across rising to `top`, its foot at `foot`
        static void DenRidge(Builder b, System.Random rng, List<Vector3> line, float width, float top, float foot, float seed, Color c0, Color c1)
        {
            var m = new DenMesh();
            const int across = 9;
            for (int i = 0; i < line.Count; i++)
            {
                var t = (line[Mathf.Min(i + 1, line.Count - 1)] - line[Mathf.Max(i - 1, 0)]).normalized;
                var side = new Vector3(-t.z, 0f, t.x);
                float end = Mathf.Min(i, line.Count - 1 - i) < 2 ? 0.6f : 1f;
                for (int k = 0; k < across; k++)
                {
                    float u = k / (float)(across - 1) * 2f - 1f;
                    float y = Mathf.Lerp(foot, top * end + foot * (1f - end), Mathf.Pow(Mathf.Max(0f, Mathf.Cos(u * Mathf.PI * 0.5f)), 0.6f));
                    y += 0.006f * width / 0.05f * (DenNoise(seed, i * 0.7f, k * 0.9f) - 0.5f);
                    var p = line[i] + side * u * width * (1.3f - 0.3f * Mathf.Abs(u)) + Vector3.up * y;
                    m.Add(p, Color.Lerp(c0, c1, DenNoise(seed + 5f, i * 1.3f, k * 1.7f)));
                }
            }
            for (int i = 0; i + 1 < line.Count; i++)
            for (int k = 0; k + 1 < across; k++)
            {
                int a = i * across + k, c = i * across + k + 1, d = (i + 1) * across + k, e = (i + 1) * across + k + 1;
                var inside = (line[i] + line[i + 1]) * 0.5f + Vector3.up * (foot - 0.05f);
                m.Tri(a, c, e, inside); m.Tri(a, e, d, inside);
            }
            m.Flush(b);
        }

        // A rock mass: an ellipsoid whose radius each way is scaled by `shape(direction)` and coloured by `color`
        static void DenRockMass(Builder b, Vector3 at, Vector3 radii, int rings, int segs, System.Func<Vector3, float> shape,
                                System.Func<Vector3, Vector3, Color> color)
        {
            var m = new DenMesh();
            for (int i = 0; i <= rings; i++)
            for (int j = 0; j < segs; j++)
            {
                // from a little below the ground to the top
                float lat = Mathf.Lerp(-0.15f, 1f, i / (float)rings) * Mathf.PI * 0.5f, a = j * Mathf.PI * 2f / segs;
                var d = new Vector3(Mathf.Cos(a) * Mathf.Cos(lat), Mathf.Sin(lat), Mathf.Sin(a) * Mathf.Cos(lat));
                var p = at + Vector3.Scale(d, radii) * shape(d);
                m.Add(p, color(d, p));
            }
            int top = m.Add(at + Vector3.up * radii.y * shape(Vector3.up), color(Vector3.up, at + Vector3.up * radii.y));
            for (int i = 0; i < rings; i++)
            for (int j = 0; j < segs; j++)
            {
                int a = i * segs + j, c = i * segs + (j + 1) % segs, d = (i + 1) * segs + j, e = (i + 1) * segs + (j + 1) % segs;
                // outward from the axis at this height (the cave mouth's recess still faces out of the rock)
                var cen = (m[a] + m[e]) * 0.5f;
                float latMid = Mathf.Lerp(-0.15f, 1f, (i + 0.5f) / rings) * Mathf.PI * 0.5f, aMid = (j + 0.5f) * Mathf.PI * 2f / segs;
                var dir = new Vector3(Mathf.Cos(aMid) * Mathf.Cos(latMid), Mathf.Sin(latMid), Mathf.Sin(aMid) * Mathf.Cos(latMid));
                m.Tri(a, c, e, cen - dir); m.Tri(a, e, d, cen - dir);
            }
            for (int j = 0; j < segs; j++) m.Tri(rings * segs + j, rings * segs + (j + 1) % segs, top, at);
            m.Flush(b);
        }

        // A lofted body: rings of ellipses (half-width, half-height) along a spine, closed at both ends
        static void DenLoft(Builder b, Vector3[] spine, float[] w, float[] h, int sides, System.Func<int, float, Color> color, float flatBelly = 0f)
        {
            var m = new DenMesh();
            int n = spine.Length;
            for (int i = 0; i < n; i++)
            {
                var t = (spine[Mathf.Min(i + 1, n - 1)] - spine[Mathf.Max(i - 1, 0)]).normalized;
                var side = Vector3.Cross(Vector3.up, t);
                if (side.sqrMagnitude < 1e-6f) side = Vector3.right;
                side.Normalize();
                var up = Vector3.Cross(t, side);
                for (int k = 0; k < sides; k++)
                {
                    float a = k * Mathf.PI * 2f / sides, sn = Mathf.Sin(a);
                    if (sn < 0f) sn *= 1f - flatBelly;
                    m.Add(spine[i] + side * Mathf.Cos(a) * w[i] + up * sn * h[i], color(i, Mathf.Sin(a)));
                }
            }
            int c0 = m.Add(spine[0] - (spine[1] - spine[0]).normalized * Mathf.Min(w[0], h[0]) * 0.5f, color(0, 0f));
            int c1 = m.Add(spine[n - 1] + (spine[n - 1] - spine[n - 2]).normalized * Mathf.Min(w[n - 1], h[n - 1]) * 0.5f, color(n - 1, 0f));
            for (int i = 0; i + 1 < n; i++)
            for (int k = 0; k < sides; k++)
            {
                int a = i * sides + k, c = i * sides + (k + 1) % sides, d = (i + 1) * sides + k, e = (i + 1) * sides + (k + 1) % sides;
                var inside = (spine[i] + spine[i + 1]) * 0.5f;
                m.Tri(a, c, e, inside); m.Tri(a, e, d, inside);
            }
            for (int k = 0; k < sides; k++)
            {
                m.Tri(k, (k + 1) % sides, c0, spine[0] + (spine[1] - spine[0]) * 0.5f);
                m.Tri((n - 1) * sides + k, (n - 1) * sides + (k + 1) % sides, c1, spine[n - 1] + (spine[n - 2] - spine[n - 1]) * 0.5f);
            }
            m.Flush(b);
        }

        // ---------- Animals ----------

        // A crocodilian `len` long lying with its head toward `facing`; `water` above the ground: afloat,
        // with only its eyes, nostrils and the ridge of its back clear of the water. `croc` its build
        // (an alligator's by default): a broad or narrow, long or short, flat or deep snout, and the
        // land croc's legs held straight under it, the body clear of the ground
        static void DenAlligator(Builder b, System.Random rng, Vector3 at, Vector3 facing, float len, float water, DenCroc? build = null)
        {
            var croc = build ?? DenCroc.Alligator;
            facing = new Vector3(facing.x, 0f, facing.z).normalized;
            var side = Vector3.Cross(Vector3.up, facing);
            bool afloat = water > -0.5f;
            // along the body from the tail tip (0) to the snout (1): half-width, half-height
            float[] u  = { 0.00f, 0.10f, 0.22f, 0.34f, 0.44f, 0.52f, 0.60f, 0.68f, 0.75f, 0.80f, 0.84f, 0.88f, 0.92f, 0.96f, 1.00f };
            float[] hw = { 0.004f, 0.010f, 0.018f, 0.028f, 0.040f, 0.056f, 0.064f, 0.062f, 0.052f, 0.040f, 0.040f, 0.034f, 0.028f, 0.025f, 0.018f };
            float[] hh = { 0.006f, 0.014f, 0.022f, 0.028f, 0.030f, 0.032f, 0.034f, 0.033f, 0.030f, 0.024f, 0.022f, 0.016f, 0.011f, 0.010f, 0.007f };
            int n = u.Length;
            var spine = new Vector3[n];
            var w = new float[n];
            var h = new float[n];
            float wave = Range(rng, 0.3f, 0.7f) * (rng.NextDouble() < 0.5 ? 1f : -1f);
            float lift = croc.Upright && !afloat ? 0.05f * len : 0f;
            for (int i = 0; i < n; i++)
            {
                // the snout drawn out past the eyes, and made broader or narrower, flatter or deeper
                float along = (Mathf.Min(u[i], 0.84f) - 0.55f + Mathf.Max(0f, u[i] - 0.84f) * croc.SnoutL) * len;
                float snout = Mathf.InverseLerp(0.8f, 0.9f, u[i]);
                // the tail curves to one side as it lies
                float sway = wave * 0.08f * len * Mathf.Pow(Mathf.Max(0f, 0.5f - u[i]) * 2f, 2f);
                w[i] = hw[i] * len * Mathf.Lerp(1f, croc.SnoutW, snout); h[i] = hh[i] * len * Mathf.Lerp(1f, croc.Deep, snout);
                float y = afloat ? water - h[i] * 0.55f : at.y + h[i] * 0.85f + lift * Mathf.InverseLerp(0.2f, 0.45f, u[i]);
                spine[i] = new Vector3(at.x, 0f, at.z) + facing * along + side * sway + Vector3.up * y;
            }
            var top = croc.Back;
            DenLoft(b, spine, w, h, 12, (i, up) => Color.Lerp(new Color(0.42f, 0.40f, 0.30f), top, Mathf.Clamp01(up * 2f + 0.6f)) * (0.9f + 0.2f * Hash01(spine[i] * 50f + Vector3.one * up)), 0.5f);
            // the bony scutes: rows of keeled plates down the back, two crests along the tail
            for (int i = 2; i < n - 5; i++)
            for (int k = 0; k < 3; k++)
            {
                var p = Vector3.Lerp(spine[i], spine[i + 1], k / 3f);
                float hp = Mathf.Lerp(h[i], h[i + 1], k / 3f), wp = Mathf.Lerp(w[i], w[i + 1], k / 3f);
                int rows = u[i] < 0.45f ? 2 : 4;
                for (int r = 0; r < rows; r++)
                {
                    float off = rows == 2 ? (r == 0 ? -0.35f : 0.35f) : (r - 1.5f) * 0.32f;
                    var q = p + side * off * wp + Vector3.up * hp * (0.92f - 0.25f * off * off);
                    if (afloat && q.y < water) continue;
                    AddCone(b, rng, q - Vector3.up * 0.003f * len, 0.012f * len, (u[i] < 0.45f ? 0.022f : 0.012f) * len, Shade(rng, top * 0.85f, 0.08f));
                }
            }
            // eyes on their bumps (where the skull widens behind the snout), nostrils on the snout tip
            int ei = croc.SnoutL > 1.2f ? n - 5 : n - 4;
            var head = spine[ei];
            for (int k = -1; k <= 1; k += 2)
            {
                var eye = head + side * k * w[ei] * 0.55f + Vector3.up * h[ei] * 0.9f;
                AddBlob(b, rng, eye, 0.009f * len, 0.7f, 0, top * 0.9f, true);
                AddBlob(b, rng, eye + facing * 0.002f * len + side * k * 0.004f * len + Vector3.up * 0.003f * len, 0.004f * len, 0.8f, 0, new Color(0.55f, 0.48f, 0.18f), true);
            }
            AddBlob(b, rng, spine[n - 1] + Vector3.up * h[n - 1] * 0.8f - facing * 0.01f * len, 0.008f * len * Mathf.Max(1f, croc.SnoutW * 0.8f), 0.5f, 0, top * 0.85f, true);
            if (afloat) return;
            // four legs, the hind ones the bigger: short and sprawling, or the land croc's long and upright
            for (int k = -1; k <= 1; k += 2)
            for (int leg = 0; leg < 2; leg++)
            {
                int i = leg == 0 ? 5 : 8;
                var hip = spine[i] + side * k * w[i] * (croc.Upright ? 0.55f : 0.75f);
                float l = (leg == 0 ? 0.11f : 0.09f) * len;
                Vector3 knee, foot;
                if (croc.Upright)
                {
                    foot = hip + side * k * 0.12f * l + facing * (leg == 0 ? -0.1f : 0.1f) * l;
                    foot.y = at.y + 0.004f * len;
                    knee = Vector3.Lerp(hip, foot, 0.5f) + facing * (leg == 0 ? -0.15f : 0.15f) * l;
                }
                else
                {
                    knee = hip + side * k * l * 0.6f + facing * (leg == 0 ? -0.2f : 0.25f) * l + Vector3.up * 0.1f * l;
                    foot = knee + side * k * l * 0.15f + facing * (leg == 0 ? -0.25f : 0.2f) * l;
                    foot.y = at.y + 0.004f * len;
                }
                AddLimb(b, hip, knee, 0.022f * len, 0.014f * len, top);
                AddLimb(b, knee, foot, 0.014f * len, 0.01f * len, top);
                for (int t = croc.Upright ? -1 : -2; t <= (croc.Upright ? 1 : 2); t++) // splayed toes (the land croc's blunt, hoof-like claws)
                {
                    var toe = foot + (facing * (leg == 0 ? -0.2f : 1f) + side * k * (croc.Upright ? 0.1f : 0.5f)).normalized * (croc.Upright ? 0.018f : 0.03f) * len + Vector3.Cross(Vector3.up, facing) * t * 0.008f * len;
                    toe.y = foot.y;
                    AddLimb(b, foot, toe, 0.004f * len, 0.002f * len, top);
                }
            }
        }

        // A floating leaf (a water lettuce rosette, a lily pad): a flat, slightly cupped disc
        static void DenPad(Builder b, System.Random rng, Vector3 at, float r, Color color)
        {
            const int sides = 6;
            float rot = Range(rng, 0f, Mathf.PI * 2f);
            var c = Shade(rng, color, 0.1f);
            for (int j = 0; j < sides; j++)
            {
                float a0 = rot + j * Mathf.PI * 2f / sides, a1 = rot + (j + 1) * Mathf.PI * 2f / sides;
                var p0 = at + new Vector3(Mathf.Cos(a0) * r, r * 0.15f, Mathf.Sin(a0) * r);
                var p1 = at + new Vector3(Mathf.Cos(a1) * r, r * 0.15f, Mathf.Sin(a1) * r);
                b.AddTri(at, p0, p1, c * (0.92f + 0.03f * j), at - Vector3.up);
            }
        }

        // A turtle: a domed, keeled shell, head stretched out to bask
        static void DenTurtle(Builder b, System.Random rng, Vector3 at, float r)
        {
            float a = Range(rng, 0f, Mathf.PI * 2f);
            var f = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
            DenDome(b, rng, at, r, r * 0.55f, 14, 6, Range(rng, 0f, 50f), new Color(0.20f, 0.20f, 0.14f), new Color(0.30f, 0.27f, 0.16f));
            AddLimb(b, at + f * r * 0.9f + Vector3.up * r * 0.15f, at + f * r * 1.5f + Vector3.up * r * 0.35f, r * 0.2f, r * 0.17f, new Color(0.25f, 0.24f, 0.15f));
            AddBlob(b, rng, at + f * r * 1.55f + Vector3.up * r * 0.38f, r * 0.2f, 0.8f, 0, new Color(0.22f, 0.22f, 0.13f));
        }

        // A bat hanging head down from `at`, wings folded round it like a cloak
        static void DenHangingBat(Builder b, System.Random rng, Vector3 at, float len, Color? coat = null)
        {
            var tilt = new Vector3(Range(rng, -0.15f, 0.15f), 0f, Range(rng, -0.15f, 0.15f));
            var down = (Vector3.down + tilt).normalized;
            float[] t = { 0f, 0.1f, 0.35f, 0.62f, 0.78f, 0.9f, 1f };
            float[] wr = { 0.06f, 0.16f, 0.2f, 0.17f, 0.11f, 0.12f, 0.06f };
            var spine = new Vector3[t.Length];
            var w = new float[t.Length];
            var h = new float[t.Length];
            for (int i = 0; i < t.Length; i++)
            {
                spine[i] = at + down * t[i] * len;
                w[i] = wr[i] * len; h[i] = wr[i] * len * (i < 4 ? 0.8f : 1f);
            }
            var fur = Shade(rng, coat ?? DenBatFur, 0.15f);
            DenLoft(b, spine, w, h, 7, (i, up) => i >= 5 ? fur : Color.Lerp(DenBatWing, fur * 0.8f, Mathf.Clamp01(up) * 0.4f));
            // ears pointing down (the feet, gripping the rock, are hidden in the fur)
            var headAt = spine[5];
            var side = Vector3.Cross(down, Vector3.forward).normalized;
            for (int k = -1; k <= 1; k += 2)
                DenRod(b, headAt + side * k * 0.06f * len, headAt + down * 0.22f * len + side * k * 0.1f * len, 0.04f * len, 0.004f * len, DenBatWing, 0f);
        }

        // A bat on the wing: body, and two membranes stretched over the arm and fingers, scalloped
        static void DenFlyingBat(Builder b, System.Random rng, Vector3 at, float span, float heading, Color? coat = null)
        {
            var f = new Vector3(Mathf.Cos(heading), 0f, Mathf.Sin(heading));
            var side = new Vector3(-f.z, 0f, f.x);
            float beat = Range(rng, -0.6f, 0.6f); // wings caught at different points of the beat
            var fur = coat ?? DenBatFur;
            AddBlob(b, rng, at, span * 0.08f, 1f, 0, fur * 0.8f);
            AddBlob(b, rng, at + f * span * 0.09f, span * 0.05f, 1f, 0, fur * 0.7f);
            for (int k = -1; k <= 1; k += 2)
            {
                var sd = side * k;
                var lift = Vector3.up * beat * span * 0.25f;
                var wrist = at + sd * span * 0.24f + f * span * 0.08f + lift * 0.6f;
                var tip = at + sd * span * 0.5f - f * span * 0.05f + lift;
                var f4 = at + sd * span * 0.42f - f * span * 0.18f + lift * 0.8f;
                var f5 = at + sd * span * 0.26f - f * span * 0.2f + lift * 0.5f;
                var hip = at - f * span * 0.1f + sd * span * 0.03f;
                var col = Shade(rng, DenBatWing, 0.15f);
                // the membrane in panels between the fingers, each edge sagging toward the body
                var mid1 = (tip + f4) * 0.5f + f * span * 0.04f;
                var mid2 = (f4 + f5) * 0.5f + f * span * 0.04f;
                var mid3 = (f5 + hip) * 0.5f + f * span * 0.04f;
                foreach (var (p, q, r) in new[] { (at, wrist, tip), (at, tip, mid1), (at, mid1, f4), (at, f4, mid2), (at, mid2, f5), (at, f5, mid3), (at, mid3, hip) })
                {
                    b.AddTri(p, q, r, col, (p + q + r) / 3f - Vector3.up * 0.01f);
                    b.AddTri(p, q, r, col * 0.8f, (p + q + r) / 3f + Vector3.up * 0.01f);
                }
            }
        }

        // ---------- Burrows, prints and nests ----------

        // A burrow mouth at the top of a crater of packed dug earth (prairie dog style)
        static void DenCraterMound(Builder b, System.Random rng, Vector3 at, float r, float s, Color? soil = null, float holeK = 1f)
        {
            Color earth = Shade(rng, soil ?? DenEarth, 0.08f), dry = Shade(rng, soil.HasValue ? soil.Value * 1.15f : DenDryMud, 0.08f), dark = new Color(0.07f, 0.05f, 0.04f);
            float hole = 0.018f * s * holeK;
            var profile = new (float, float, Color)[]
            {
                (r * 1.15f, -0.002f * s, earth * 0.9f), (r * 0.9f, 0.006f * s, earth), (r * 0.6f, 0.016f * s, dry), (r * 0.42f, 0.022f * s, dry),
                (hole * 1.4f, 0.024f * s, dry * 0.95f), (hole * 1.05f, 0.018f * s, earth * 0.7f), (hole * 0.9f, 0.008f * s, dark * 2f),
                (hole * 0.75f, 0.003f * s, dark), (0.001f, 0.0025f * s, dark), // (its floor above the tile, which hides what is below)
            };
            DenLathe(b, rng, at, profile, 22, 0.08f);
        }

        // A burrow mouth with a fan of loose earth thrown out downhill of it (rabbit style); `plugged`:
        // the mouth stopped with earth (a gopher's mound)
        static void DenSpoilFan(Builder b, System.Random rng, Vector3 at, float r, float toward, float s, Color? soil = null, float holeK = 1f, bool plugged = false)
        {
            Color earth = Shade(rng, soil ?? DenEarth, 0.08f), dark = plugged ? earth * 0.6f : new Color(0.07f, 0.05f, 0.04f);
            float hole = 0.016f * s * holeK;
            var profile = new (float, float, Color)[]
            {
                (r * 1.1f, -0.002f * s, earth * 0.95f), (r * 0.75f, 0.006f * s, earth * 1.1f), (r * 0.4f, 0.01f * s, earth * 1.05f),
                (hole * 1.3f, 0.008f * s, earth * 0.8f), (hole, 0.0045f * s, plugged ? dark : dark * 2f), (hole * 0.8f, 0.0025f * s, dark), (0.001f, 0.002f * s, dark),
            };
            if (plugged) profile[4].Item2 = profile[5].Item2 = profile[6].Item2 = 0.007f * s;
            DenLathe(b, rng, at, profile, 22, 0.12f, 1.6f, toward);
        }

        // A footprint pressed in mud: a dark hollow and its squeezed-up rim; `cloven`: two halves
        static void DenPrint(Builder b, System.Random rng, Vector3 at, float r, float elong, float heading, bool cloven)
        {
            var f = new Vector3(Mathf.Cos(heading), 0f, Mathf.Sin(heading));
            var side = new Vector3(-f.z, 0f, f.x);
            int halves = cloven ? 2 : 1;
            for (int hv = 0; hv < halves; hv++)
            {
                var c = cloven ? at + side * (hv == 0 ? -0.55f : 0.55f) * r : at;
                float rr = cloven ? r * 0.55f : r;
                var m = new DenMesh();
                const int segs = 12;
                int c0 = m.Add(c - Vector3.up * 0.25f * r, Shade(rng, DenWetMud * 0.75f, 0.05f));
                for (int j = 0; j < segs; j++)
                {
                    float a = j * Mathf.PI * 2f / segs;
                    var dir = f * Mathf.Cos(a) * elong + side * Mathf.Sin(a);
                    m.Add(c + dir * rr * 0.8f - Vector3.up * 0.15f * r, DenWetMud * 0.85f);
                }
                for (int j = 0; j < segs; j++)
                {
                    float a = j * Mathf.PI * 2f / segs;
                    var dir = f * Mathf.Cos(a) * elong + side * Mathf.Sin(a);
                    m.Add(c + dir * rr * 1.15f + Vector3.up * 0.12f * r, DenMud * 1.1f);
                }
                for (int j = 0; j < segs; j++)
                {
                    int k = (j + 1) % segs;
                    m.TriUp(c0, 1 + j, 1 + k);
                    m.TriUp(1 + j, 1 + segs + j, 1 + segs + k);
                    m.TriUp(1 + j, 1 + segs + k, 1 + k);
                }
                m.Flush(b);
            }
        }

        // A truncated cone of mud with a shallow crater on top, an egg in most
        static void DenMudNest(Builder b, System.Random rng, Vector3 at, float r, float s)
        {
            float h = r * Range(rng, 0.55f, 0.8f);
            Color mud = Shade(rng, DenNestMud, 0.08f), top = Color.Lerp(mud, DenGuano, 0.3f);
            var profile = new (float, float, Color)[]
            {
                (r * 1.25f, -0.002f * s, mud * 0.85f), (r * 1.05f, h * 0.3f, mud * 0.95f), (r * 0.8f, h * 0.75f, mud),
                (r * 0.62f, h, top), (r * 0.45f, h * 0.97f, top * 0.95f), (r * 0.25f, h * 0.85f, mud * 0.8f), (0.001f, h * 0.82f, mud * 0.75f),
            };
            DenLathe(b, rng, at, profile, 12, 0.06f);
            if (rng.NextDouble() < 0.2) return;
            // the single chalky egg (a flamingo's), lying on its side
            var egg = at + Vector3.up * (h * 0.82f + 0.3f * r) + new Vector3(Range(rng, -0.1f, 0.1f), 0f, Range(rng, -0.1f, 0.1f)) * r;
            float ea = Range(rng, 0f, Mathf.PI);
            var axis = new Vector3(Mathf.Cos(ea), 0f, Mathf.Sin(ea));
            float el = 0.6f * r;
            DenLoft(b, new[] { egg - axis * el * 0.5f, egg - axis * el * 0.2f, egg + axis * el * 0.15f, egg + axis * el * 0.5f },
                    new[] { 0.16f * r, 0.36f * r, 0.36f * r, 0.2f * r }, new[] { 0.16f * r, 0.34f * r, 0.34f * r, 0.18f * r }, 8,
                    (i, up) => EggShell * (0.85f + 0.15f * up));
        }
    }
}
