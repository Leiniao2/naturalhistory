using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // The effect on the map when an animal takes one of its special actions (AnimalActions; which one
    // plays is the action's "fx"), built from the same smoke, glow and light parts as the natural
    // phenomena (PhenomenonFx):
    //  ink       a black cloud billowing out over the tile and slowly thinning
    //  electric  crackling bolts from the animal to each foe it hits, a blue-white flash and light
    //  spray     a yellow-green jet arcing onto the target and hanging there as a mist
    //  splash    a white spray of water thrown up over the target
    //  roar      rings of sound rolling out over the tiles around, in warm amber
    //  alarm     quicker, paler rings reaching two tiles out
    //  light     a blue-green burst of light and a ring of glowing specks
    //  puff      a pale ring pulsing out as the animal swells
    //  feign     a little dust as it drops on its back
    //  roll      churned-up water or mud swirling round the grip
    //  camo      a drab shimmer of specks as the animal fades into the ground
    //  sonar     pale blue pings racing out three tiles
    //  howl      slow deep-blue rings reaching three tiles
    //  stampede  a long wake of dust along the dash
    //  sweep     grit and dust flung up all round
    //  stoop     a white streak down out of the sky onto the target, then dust
    //  lunge     a great surge of white water over the prey's tile
    //  bubbles   a ring of bubbles rising round the prey, then the surge
    //  leap      a splash where it leaves the water and where it lands
    //  kick      a burst of dust on the target
    //  bleed     drops of yellow blood around it
    //  silk      a glinting thread drawn up and away along its flight
    //  lure      a curtain of blue-green lights hanging on threads
    //  mud       brown mud splashing round it
    //  heat      an orange glow round the target, pulsing hotter
    //  glue      a white thread of glue onto the target
    //  venom     a fine clear jet onto the target's eyes
    //  snap      a white flash and a ring of bubbles bursting at the target
    //  jet       a straight jet of water to the target
    //  slime     a pale cloud of slime swelling round it
    //  boil      a hot white blast with a puff of steam on the target
    //  flash     fireflies blinking all together over the tiles around
    //  insulin   a faint milky cloud spreading through the water round it
    //  surge     a wave of white water breaking over the shore tile
    //  smash     a crack of light and shell fragments flying off the target
    //  raid      a dark-red tide of ants spreading out round it
    //  goo       a burst of sticky yellow spray all round
    //  threads   white sticky threads stretched out to each foe it tangles
    //  quills    a puff of dust and a white flash where the quills go in
    public class AnimalActionFx : PhenomenonFx
    {
        private string kind;
        private Vector3 from;                 // the animal, in the tile's space
        private Vector3 aim;                  // the target tile, or the animal for untargeted ones
        private readonly List<Vector3> hits = new(); // the foes it hits
        private readonly List<Vector3> trail = new(); // a dash: the start and each tile it crosses
        private bool water;

        private Part[] puffs, sparks, rings, flash;
        private Light light;
        private Vector3[] drift;              // per puff: where it drifts to
        private float[] delay;                // per puff: when it sets out (0..1 of the effect)
        private Vector3[][] bolts;            // per bolt: its jagged points
        private float nextJag;
        private static Mesh ringMesh;

        // Plays the effect for `g` using `a` (aimed at `target`), hitting `victims`
        public static void Play(ColonyGroup g, ActionDefinition a, HexCell target, List<ColonyGroup> victims, List<HexCell> path = null, HexCell origin = null)
        {
            var grid = HexGrid.Instance;
            if (g?.Cell == null || grid == null || string.IsNullOrEmpty(a?.fx)) return;
            bool dash = path != null && path.Count > 0 && origin != null;
            var cell = dash ? origin : g.Cell; // a dash: on the tile it set out from
            var go = new GameObject($"Action_{a.id}");
            go.transform.SetParent(cell.transform, false);
            var fx = go.AddComponent<AnimalActionFx>();
            fx.kind = a.fx;
            fx.from = cell.transform.InverseTransformPoint(g.transform.position);
            if (dash)
            {
                fx.from = Vector3.up * cell.SurfaceHeight;
                fx.trail.Add(fx.from);
                foreach (var t in path) { var o = PhenomenaUtil.Offset(grid, cell, t); o.y = t.SurfaceHeight; fx.trail.Add(o); }
                target = null;
                fx.aim = fx.trail[fx.trail.Count - 1];
            }
            fx.water = cell.IsWater;
            if (target != null) fx.aim = fx.from + PhenomenaUtil.Offset(grid, cell, target);
            else if (fx.trail.Count == 0) fx.aim = fx.from;
            if (victims != null)
                foreach (var v in victims)
                    if (v != null && v != g && v.Cell != null)
                        fx.hits.Add(cell.transform.InverseTransformPoint(v.transform.position) + Vector3.up * 0.04f);
            float seconds = a.fx switch
            {
                "ink" => 6f, "spray" or "slime" => 3.5f, "roar" or "alarm" or "sonar" or "howl" or "stampede" or "mud" or "lure" => 3f,
                "feign" or "kick" or "snap" or "venom" or "jet" or "smash" or "quills" => 2f, "camo" => 2.6f, "heat" => 3.2f,
                "flash" or "insulin" or "raid" or "threads" => 3f, _ => 2.4f,
            };
            fx.Begin(grid, cell, seconds, Random.Range(0, int.MaxValue));
        }

        protected override void Build()
        {
            switch (kind)
            {
                case "ink":
                    puffs = AddSmoke(26, "Ink");
                    Spread(puffs.Length, 0.55f, 0.35f);
                    break;
                case "electric":
                    if (hits.Count == 0) for (int i = 0; i < 4; i++) hits.Add(from + Quaternion.Euler(0f, 90f * i + R(0f, 60f), 0f) * Vector3.forward * s * R(0.5f, 0.8f));
                    bolts = new Vector3[hits.Count * 3][]; // per foe: the bolt, its bright core, a fork off it
                    sparks = new Part[bolts.Length * BoltSegments];
                    for (int i = 0; i < sparks.Length; i++) sparks[i] = AddGlowPart(Bolt, "Bolt");
                    flash = AddGlow(1 + hits.Count, "Flash");
                    light = AddLight(new Color(0.6f, 0.8f, 1f), 3f);
                    break;
                case "spray":
                case "splash":
                    puffs = AddSmoke(kind == "spray" ? 44 : 32, kind == "spray" ? "Spray" : "Splash");
                    delay = new float[puffs.Length];
                    drift = new Vector3[puffs.Length];
                    for (int i = 0; i < puffs.Length; i++)
                    {
                        delay[i] = kind == "spray" ? i / (float)puffs.Length * 0.4f : R(0f, 0.12f);
                        drift[i] = new Vector3(R(-1f, 1f), R(0f, 1f), R(-1f, 1f));
                    }
                    break;
                case "roar":
                case "alarm":
                case "puff":
                    rings = AddRingParts(kind == "puff" ? 2 : 4);
                    break;
                case "light":
                    flash = AddGlow(1, "Burst");
                    sparks = AddGlow(18, "Speck");
                    drift = new Vector3[sparks.Length];
                    for (int i = 0; i < sparks.Length; i++) drift[i] = Quaternion.Euler(0f, i * 20f + R(-8f, 8f), 0f) * Vector3.forward * R(0.6f, 1f);
                    light = AddLight(new Color(0.4f, 1f, 0.85f), 3.5f);
                    break;
                case "feign":
                case "roll":
                    puffs = AddSmoke(kind == "roll" ? 16 : 8, kind == "roll" ? "Churn" : "Dust");
                    Spread(puffs.Length, kind == "roll" ? 0.3f : 0.15f, 0.1f);
                    break;
                case "sonar":
                case "howl":
                    rings = AddRingParts(kind == "sonar" ? 5 : 3);
                    break;
                case "camo":
                case "bleed":
                case "sweep":
                case "mud":
                case "slime":
                    puffs = AddSmoke(kind switch { "sweep" => 22, "mud" => 18, "slime" => 16, _ => 12 }, kind);
                    Spread(puffs.Length, kind switch { "sweep" => 0.6f, "mud" => 0.3f, "slime" => 0.35f, _ => 0.2f }, kind == "slime" ? 0.3f : 0.1f);
                    break;
                case "stampede":
                case "silk":
                    puffs = kind == "silk" ? AddGlow(24, "Silk") : AddSmoke(40, "Wake");
                    delay = new float[puffs.Length];
                    drift = new Vector3[puffs.Length];
                    for (int i = 0; i < puffs.Length; i++) { delay[i] = i / (float)puffs.Length; drift[i] = new Vector3(R(-1f, 1f), R(0f, 1f), R(-1f, 1f)); }
                    break;
                case "leap":
                case "lunge":
                case "kick":
                case "glue":
                case "venom":
                case "jet":
                case "boil":
                case "bubbles":
                case "snap":
                    puffs = AddSmoke(kind is "lunge" or "bubbles" ? 30 : kind is "glue" or "venom" or "jet" or "boil" ? 40 : 20, kind);
                    delay = new float[puffs.Length];
                    drift = new Vector3[puffs.Length];
                    for (int i = 0; i < puffs.Length; i++)
                    {
                        bool jet = kind is "glue" or "venom" or "jet" or "boil";
                        delay[i] = jet ? i / (float)puffs.Length * 0.3f : R(0f, 0.15f);
                        drift[i] = new Vector3(R(-1f, 1f), R(0f, 1f), R(-1f, 1f));
                    }
                    if (kind is "snap" or "boil" or "stoop") flash = AddGlow(1, "Flash");
                    if (kind == "bubbles") rings = AddRingParts(1);
                    break;
                case "stoop":
                    sparks = AddGlow(14, "Streak");
                    puffs = AddSmoke(12, "Dust");
                    Spread(puffs.Length, 0.25f, 0.05f);
                    break;
                case "heat":
                    flash = AddGlow(3, "Heat");
                    light = AddLight(new Color(1f, 0.55f, 0.2f), 2f);
                    break;
                case "flash":
                    sparks = AddGlow(36, "Firefly");
                    drift = new Vector3[sparks.Length];
                    for (int i = 0; i < sparks.Length; i++) drift[i] = Quaternion.Euler(0f, R(0f, 360f), 0f) * Vector3.forward * Mathf.Sqrt(R(0f, 1f)) * 2.6f + Vector3.up * R(0.1f, 0.45f);
                    light = AddLight(new Color(0.85f, 1f, 0.35f), 2.5f);
                    break;
                case "insulin":
                case "raid":
                case "goo":
                    puffs = AddSmoke(kind switch { "raid" => 30, "goo" => 22, _ => 18 }, kind);
                    Spread(puffs.Length, kind switch { "raid" => 0.75f, "goo" => 0.5f, _ => 0.65f }, kind == "goo" ? 0.08f : 0.35f);
                    if (kind == "goo") flash = AddGlow(1, "Flash");
                    break;
                case "surge":
                case "smash":
                case "quills":
                    puffs = AddSmoke(kind == "surge" ? 30 : 18, kind);
                    delay = new float[puffs.Length];
                    drift = new Vector3[puffs.Length];
                    for (int i = 0; i < puffs.Length; i++) { delay[i] = R(0f, 0.15f); drift[i] = new Vector3(R(-1f, 1f), R(0f, 1f), R(-1f, 1f)); }
                    if (kind != "surge") flash = AddGlow(1, "Flash");
                    break;
                case "threads":
                    if (hits.Count == 0) hits.Add(from + Vector3.forward * s * 0.6f);
                    sparks = AddGlow(hits.Count * ThreadBeads, "Thread");
                    break;
                case "lure":
                    sparks = AddGlow(24, "Lure");
                    drift = new Vector3[sparks.Length];
                    for (int i = 0; i < sparks.Length; i++) drift[i] = new Vector3(R(-0.5f, 0.5f), R(0.05f, 0.3f), R(-0.5f, 0.5f));
                    light = AddLight(new Color(0.3f, 0.9f, 1f), 2f);
                    break;
            }
        }

        // Puffs drifting out from the animal in all directions (radius in cells), setting out over `stagger`
        private void Spread(int count, float radius, float stagger)
        {
            drift = new Vector3[count];
            delay = new float[count];
            for (int i = 0; i < count; i++)
            {
                drift[i] = Quaternion.Euler(0f, R(0f, 360f), 0f) * Vector3.forward * R(0.3f, 1f) * radius * s + Vector3.up * R(0f, 0.08f) * s;
                delay[i] = R(0f, stagger);
            }
        }

        protected override void Animate(float u, float t)
        {
            switch (kind)
            {
                case "ink":      InkCloud(u); break;
                case "electric": Electric(u, t); break;
                case "spray":    Jet(u, new Color(0.78f, 0.86f, 0.25f), 0.07f); break;
                case "splash":   Splash(u); break;
                case "roar":     Rings(u, new Color(1f, 0.7f, 0.3f), 1.6f, 0.55f); break;
                case "alarm":    Rings(u, new Color(1f, 0.95f, 0.6f), 2.4f, 0.4f); break;
                case "puff":     Rings(u, new Color(1f, 0.95f, 0.75f), 0.5f, 0.3f); break;
                case "light":    Burst(u, t); break;
                case "feign":    Dust(u, new Color(0.62f, 0.55f, 0.45f), 0.06f); break;
                case "roll":     Churn(u, t); break;
                case "sonar":    Rings(u, new Color(0.7f, 0.9f, 1f), 3.2f, 0.5f); break;
                case "howl":     Rings(u, new Color(0.45f, 0.6f, 1f), 3f, 0.7f); break;
                case "camo":     Dust(u, new Color(0.45f, 0.5f, 0.38f), 0.05f); break;
                case "bleed":    Dust(u, new Color(0.95f, 0.78f, 0.2f), 0.035f); break;
                case "sweep":    Dust(u, new Color(0.55f, 0.47f, 0.36f), 0.1f); break;
                case "mud":      Dust(u, new Color(0.36f, 0.27f, 0.18f), 0.08f); break;
                case "slime":    Dust(u, new Color(0.85f, 0.88f, 0.8f), 0.12f); break;
                case "stampede": Trail(u, new Color(0.6f, 0.52f, 0.4f), 0.1f, false); break;
                case "silk":     Trail(u, new Color(0.9f, 0.95f, 1f), 0.012f, true); break;
                case "leap":     SplashAt(u, from, new Color(0.92f, 0.96f, 1f), 0, puffs.Length / 2); SplashAt(Mathf.Clamp01(u * 1.4f - 0.3f), aim, new Color(0.92f, 0.96f, 1f), puffs.Length / 2, puffs.Length); break;
                case "lunge":    SplashAt(u, Mid(0.6f), new Color(0.92f, 0.96f, 1f), 0, puffs.Length, 1.8f); break;
                case "bubbles":  Bubbles(u); break;
                case "kick":     SplashAt(u, Mid(0.6f), new Color(0.6f, 0.52f, 0.4f), 0, puffs.Length, 0.7f); break;
                case "glue":     Jet(u, new Color(0.95f, 0.95f, 0.9f), 0.04f); break;
                case "venom":    Jet(u, new Color(0.85f, 0.95f, 0.85f), 0.03f); break;
                case "jet":      Jet(u, new Color(0.8f, 0.9f, 1f), 0.035f); break;
                case "boil":     Jet(u, new Color(1f, 0.97f, 0.9f), 0.06f); Pop(u, new Color(1f, 0.85f, 0.6f)); break;
                case "snap":     SplashAt(u, Mid(0.6f), new Color(0.92f, 0.96f, 1f), 0, puffs.Length, 0.6f); Pop(u, new Color(0.8f, 0.9f, 1f)); break;
                case "stoop":    Streak(u); break;
                case "heat":     Heat(u, t); break;
                case "lure":     Lure(u, t); break;
                case "flash":    Fireflies(u, t); break;
                case "insulin":  Dust(u, new Color(0.88f, 0.93f, 0.96f), 0.14f); break;
                case "raid":     Dust(u, new Color(0.42f, 0.18f, 0.1f), 0.07f); break;
                case "goo":      Dust(u, new Color(1f, 0.85f, 0.15f), 0.06f); Pop(u, new Color(1f, 0.9f, 0.4f)); break;
                case "surge":    SplashAt(u, Mid(0.85f), new Color(0.92f, 0.96f, 1f), 0, puffs.Length, 1.6f); break;
                case "smash":    SplashAt(u, Mid(0.6f), new Color(0.9f, 0.84f, 0.7f), 0, puffs.Length, 0.6f); Pop(u, new Color(1f, 0.97f, 0.9f)); break;
                case "quills":   SplashAt(u, Mid(0.6f), new Color(0.55f, 0.48f, 0.38f), 0, puffs.Length, 0.6f); Pop(u, new Color(1f, 1f, 1f)); break;
                case "threads":  Threads(u); break;
            }
        }

        private void InkCloud(float u)
        {
            var colour = new Color(0.07f, 0.06f, 0.09f) * PuffBoost;
            for (int i = 0; i < puffs.Length; i++)
            {
                float k = Mathf.InverseLerp(delay[i], delay[i] + 0.35f, u);
                if (k <= 0f) { Hide(puffs[i]); continue; }
                float grow = 1f - (1f - k) * (1f - k);
                var at = from + drift[i] * grow + Vector3.up * 0.03f * s;
                float size = Mathf.Lerp(0.05f, 0.26f, grow) * s * (0.8f + 0.4f * (i % 3) / 2f);
                Show(puffs[i], at, size, colour, 0.92f * (1f - Ramp(u, 0.55f, 1f)));
            }
        }

        private const int BoltSegments = 9;
        private float strike = 1f;            // how hard the current re-strike hits (a few drop out almost dark)

        private void Electric(float u, float t)
        {
            // new jags every few hundredths of a second, as a real arc re-strikes; per foe a blue bolt,
            // a white core on the same path and a shorter fork leaving it part way along
            if (t >= nextJag)
            {
                nextJag = t + R(0.035f, 0.07f);
                strike = R(0f, 1f) < 0.2f ? R(0.1f, 0.25f) : R(0.7f, 1f);
                for (int b = 0; b < bolts.Length; b += 3)
                {
                    var end = hits[b / 3];
                    var main = bolts[b] ??= new Vector3[BoltSegments + 1];
                    var d = end - from;
                    var side = Vector3.Cross(Vector3.up, d).normalized;
                    for (int i = 0; i <= BoltSegments; i++)
                    {
                        float f = i / (float)BoltSegments;
                        float jag = (i == 0 || i == BoltSegments) ? 0f : R(-1f, 1f) * 0.14f * d.magnitude * Mathf.Sin(f * Mathf.PI) * 1.4f;
                        main[i] = from + d * f + side * jag + Vector3.up * (R(0f, 0.04f) * s + Mathf.Sin(f * Mathf.PI) * 0.1f * s);
                    }
                    bolts[b + 1] = main;
                    var fork = bolts[b + 2] ??= new Vector3[BoltSegments + 1];
                    int at = Random.Range(2, 5);
                    var dir = Quaternion.Euler(0f, R(25f, 50f) * (Random.value < 0.5f ? -1f : 1f), 0f) * d;
                    var tip = main[at] + dir * R(0.25f, 0.45f);
                    for (int i = 0; i <= BoltSegments; i++)
                    {
                        float f = i / (float)BoltSegments;
                        float jag = (i == 0 || i == BoltSegments) ? 0f : R(-1f, 1f) * 0.1f * d.magnitude;
                        fork[i] = Vector3.Lerp(main[at], tip, f) + Vector3.Cross(Vector3.up, dir).normalized * jag + Vector3.up * R(0f, 0.03f) * s;
                    }
                }
            }
            float on = Envelope(u, 0.03f, 0.35f);
            float flicker = on * strike;
            var blue = new Color(0.45f, 0.7f, 1f);
            for (int b = 0; b < bolts.Length; b++)
            {
                int role = b % 3; // 0 bolt, 1 core, 2 fork
                for (int i = 0; i < BoltSegments; i++)
                {
                    var p = sparks[b * BoltSegments + i];
                    var pts = bolts[b];
                    var a = pts[i]; var c = pts[i + 1];
                    var d = c - a;
                    // the fork flickers on its own and thins out toward its tip
                    bool shown = flicker > 0.12f && (role != 2 || (Mathf.Sin(t * 53f + b) > -0.2f && i < BoltSegments - 2));
                    if (!shown || d.sqrMagnitude < 1e-8f) { Hide(p); continue; }
                    float taper = role == 2 ? 1f - i / (float)BoltSegments * 0.7f : 1f;
                    float width = (role == 0 ? 0.02f : role == 1 ? 0.007f : 0.01f) * s * taper;
                    var colour = role == 1 ? new Color(1f, 1f, 1f) * 2.2f : blue * 1.5f;
                    Show(p, (a + c) * 0.5f, new Vector3(width, width, d.magnitude * 1.08f), colour, role == 0 ? flicker * 0.7f : flicker, Quaternion.LookRotation(d));
                }
            }
            // a hot spot where it leaves the animal and where each bolt lands
            Show(flash[0], from + Vector3.up * 0.05f * s, (0.2f + 0.25f * flicker) * s, blue, flicker * 0.8f);
            for (int i = 0; i < hits.Count && i + 1 < flash.Length; i++)
                Show(flash[i + 1], hits[i], (0.1f + 0.16f * flicker) * s, new Color(0.8f, 0.92f, 1f), flicker * 0.9f);
            SetLight(light, from + Vector3.up * 0.3f * s, 4.5f * flicker);
        }

        // A stream of droplets thrown along a low arc onto the target. Each leaves a moment after the
        // last at a slightly different speed and angle, so it reads as a jet and not a row of dots; the
        // stream fans out a little on the way, and at the target the drops burst into mist that drifts
        // and thins. `size` is the drop's: big jets (spray) fan out more than thin ones (venom).
        private void Jet(float u, Color colour, float size)
        {
            var d = aim - from;
            float fan = size > 0.05f ? 0.1f : 0.035f;
            for (int i = 0; i < puffs.Length; i++)
            {
                float flight = 0.2f + 0.04f * drift[i].x;                     // how long the drop is in the air (of the effect)
                float k = Mathf.InverseLerp(delay[i], delay[i] + flight, u);
                if (k <= 0f) { Hide(puffs[i]); continue; }
                float travel = Mathf.Min(k, 1f);
                float reach = 0.8f + 0.1f * drift[i].y;                       // short or long of the target's centre
                var side = Vector3.Cross(Vector3.up, d).normalized;
                var at = from + d * reach * travel
                       + side * drift[i].z * fan * travel * s
                       + Vector3.up * (Mathf.Sin(travel * Mathf.PI) * 0.1f * s * (0.7f + 0.6f * drift[i].y) + 0.05f * s * (1f - travel));
                float burst = Mathf.InverseLerp(delay[i] + flight, 1f, u);    // after landing
                at += new Vector3(drift[i].x, 0f, drift[i].z) * 0.14f * s * burst + Vector3.up * 0.06f * s * Mathf.Sin(Mathf.Min(burst * 2f, 1f) * Mathf.PI) * drift[i].y;
                float scale = Mathf.Lerp(size * 0.6f, size * 0.8f, travel) * (1f + 1.8f * burst);
                float alpha = Mathf.Lerp(0.9f, 0.55f, burst) * (1f - Ramp(u, 0.65f, 1f));
                Show(puffs[i], at, scale * s, colour * PuffBoost, alpha);
            }
        }

        // Water thrown up over the target and falling back
        private void Splash(float u)
        {
            var at0 = from + (aim - from) * 0.5f;
            for (int i = 0; i < puffs.Length; i++)
            {
                float k = Mathf.InverseLerp(delay[i], 1f, u);
                if (k <= 0f) { Hide(puffs[i]); continue; }
                var dir = new Vector3(drift[i].x, 0f, drift[i].z) * 0.3f * s;
                float up = (4f * k * (1f - k)) * (0.18f + 0.3f * drift[i].y) * s;      // a parabola: thrown up, then gravity
                float fall = k > 0.85f ? Mathf.InverseLerp(0.85f, 1f, k) : 0f;       // the drop merges into the surface
                Show(puffs[i], at0 + dir * k + Vector3.up * (up + 0.02f * s), (0.035f + 0.03f * k) * (1f - 0.5f * fall) * s, new Color(0.92f, 0.96f, 1f) * PuffBoost, 0.85f * (1f - Ramp(u, 0.55f, 1f)));
            }
        }

        // Rings rolling out over `reach` cells, one after another
        private void Rings(float u, Color colour, float reach, float spacing)
        {
            for (int i = 0; i < rings.Length; i++)
            {
                float k = Mathf.InverseLerp(i * spacing / rings.Length, i * spacing / rings.Length + 0.6f, u);
                if (k <= 0f || k >= 1f) { Hide(rings[i]); continue; }
                float r = Mathf.Lerp(0.15f, reach, k) * s;
                Show(rings[i], from + Vector3.up * 0.06f * s, new Vector3(r, 1f, r), colour, (1f - k) * 0.9f, Quaternion.identity);
            }
        }

        private void Burst(float u, float t)
        {
            float burst = Envelope(u, 0.05f, 0.7f);
            var teal = new Color(0.35f, 1f, 0.85f);
            Show(flash[0], from + Vector3.up * 0.06f * s, Mathf.Lerp(0.1f, 0.5f, Ramp(u, 0f, 0.3f)) * s, teal, burst);
            for (int i = 0; i < sparks.Length; i++)
            {
                float k = Ramp(u, 0.02f, 0.6f);
                var at = from + drift[i] * k * 0.9f * s + Vector3.up * (0.05f + 0.03f * Mathf.Sin(t * 5f + i)) * s;
                Show(sparks[i], at, 0.025f * s, teal, burst * (0.6f + 0.4f * Mathf.Sin(t * 13f + i * 1.7f)));
            }
            SetLight(light, from + Vector3.up * 0.3f * s, 3.5f * burst);
        }

        private void Dust(float u, Color colour, float size)
        {
            for (int i = 0; i < puffs.Length; i++)
            {
                float k = Mathf.InverseLerp(delay[i], 1f, u);
                if (k <= 0f) { Hide(puffs[i]); continue; }
                Show(puffs[i], from + drift[i] * k, Mathf.Lerp(size * 0.4f, size, k) * s, colour * PuffBoost, 0.6f * (1f - k));
            }
        }

        private void Churn(float u, float t)
        {
            var at0 = from + (aim - from) * 0.45f;
            var colour = water ? new Color(0.85f, 0.92f, 0.95f) : new Color(0.5f, 0.42f, 0.32f);
            for (int i = 0; i < puffs.Length; i++)
            {
                float k = Mathf.InverseLerp(delay[i], 1f, u);
                if (k <= 0f) { Hide(puffs[i]); continue; }
                float angle = i * 22.5f + t * 300f;
                var at = at0 + Quaternion.Euler(0f, angle, 0f) * Vector3.forward * (0.08f + 0.12f * k) * s + Vector3.up * 0.03f * s;
                Show(puffs[i], at, Mathf.Lerp(0.03f, 0.08f, k) * s, colour * PuffBoost, 0.75f * Envelope(u, 0.1f, 0.4f));
            }
        }

        // A point part of the way from the animal to the target
        private Vector3 Mid(float f) => from + (aim - from) * f;

        // Water (or dust) thrown up round `at` by puffs [first, last), and falling back
        private void SplashAt(float u, Vector3 at, Color colour, int first, int last, float scale = 1f)
        {
            for (int i = first; i < last; i++)
            {
                float k = Mathf.InverseLerp(delay[i], 1f, u);
                if (k <= 0f || u <= 0f) { Hide(puffs[i]); continue; }
                var dir = new Vector3(drift[i].x, 0f, drift[i].z) * 0.25f * s * scale;
                float up = (4f * k * (1f - k)) * (0.15f + 0.2f * drift[i].y) * s * scale;
                Show(puffs[i], at + dir * k + Vector3.up * (up + 0.02f * s), (0.04f + 0.05f * k) * s * scale, colour * PuffBoost, 0.85f * (1f - Ramp(u, 0.55f, 1f)));
            }
        }

        // A flash bursting at the target
        private void Pop(float u, Color colour)
        {
            float f = Envelope(u, 0.02f, 0.5f) * (1f - Ramp(u, 0.1f, 0.4f));
            Show(flash[0], Mid(0.6f) + Vector3.up * 0.05f * s, Mathf.Lerp(0.05f, 0.3f, Ramp(u, 0f, 0.3f)) * s, colour, f);
        }

        // Puffs (or glints) laid down along the dash as it goes, lingering behind
        private void Trail(float u, Color colour, float size, bool rising)
        {
            if (trail.Count < 2) { foreach (var p in puffs) Hide(p); return; }
            for (int i = 0; i < puffs.Length; i++)
            {
                float k = Mathf.InverseLerp(delay[i] * 0.6f, delay[i] * 0.6f + 0.4f, u);
                if (k <= 0f) { Hide(puffs[i]); continue; }
                float along = delay[i] * (trail.Count - 1);
                int seg = Mathf.Min(trail.Count - 2, Mathf.FloorToInt(along));
                var at = Vector3.Lerp(trail[seg], trail[seg + 1], along - seg);
                if (rising) at += Vector3.up * (0.15f + 0.25f * Mathf.Sin(delay[i] * Mathf.PI)) * s;
                else at += new Vector3(drift[i].x, 0f, drift[i].z) * 0.12f * s * k + Vector3.up * (0.03f + 0.06f * k) * s;
                Show(puffs[i], at, Mathf.Lerp(size * 0.5f, size * (rising ? 1f : 2f), k) * s, rising ? colour : colour * PuffBoost, (rising ? 0.9f : 0.7f) * (1f - k) * (1f - Ramp(u, 0.75f, 1f)));
            }
        }

        // A white streak from high above the target down onto it, then dust
        private void Streak(float u)
        {
            var top = aim + Vector3.up * 1.6f * s - (aim - from) * 0.3f;
            float head = Ramp(u, 0f, 0.3f);
            for (int i = 0; i < sparks.Length; i++)
            {
                float f = head - i * 0.03f;
                if (f <= 0f) { Hide(sparks[i]); continue; }
                Show(sparks[i], Vector3.Lerp(top, aim + Vector3.up * 0.05f * s, f), (0.035f - i * 0.002f) * s, new Color(1f, 1f, 1f), (1f - i / (float)sparks.Length) * (1f - Ramp(u, 0.35f, 0.55f)));
            }
            for (int i = 0; i < puffs.Length; i++)
            {
                float k = Mathf.InverseLerp(0.3f + delay[i], 1f, u);
                if (k <= 0f) { Hide(puffs[i]); continue; }
                Show(puffs[i], aim + drift[i] * k, Mathf.Lerp(0.03f, 0.09f, k) * s, new Color(0.6f, 0.55f, 0.45f) * PuffBoost, 0.6f * (1f - k));
            }
        }

        // A ring of bubbles rising round the prey's tile, then a surge as the whale comes up through it
        private void Bubbles(float u)
        {
            var at = Mid(0.7f);
            float k = Ramp(u, 0f, 0.5f);
            if (rings != null)
                Show(rings[0], at + Vector3.up * 0.05f * s, new Vector3(0.45f * s, 1f, 0.45f * s), new Color(0.85f, 0.95f, 1f), 0.6f * (1f - Ramp(u, 0.45f, 0.6f)), Quaternion.identity);
            for (int i = 0; i < puffs.Length; i++)
            {
                if (u < 0.5f)
                {
                    float a = i * Mathf.PI * 2f / puffs.Length;
                    var ring = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * 0.45f * s;
                    float rise = Mathf.Repeat(k * 3f + drift[i].y, 1f);
                    Show(puffs[i], at + ring + Vector3.up * rise * 0.15f * s, 0.025f * s, new Color(0.9f, 0.97f, 1f) * PuffBoost, 0.8f * (1f - rise));
                }
                else
                {
                    float m = Mathf.InverseLerp(0.5f, 1f, u);
                    var dir = new Vector3(drift[i].x, 0f, drift[i].z) * 0.35f * s;
                    float up = 4f * m * (1f - m) * (0.2f + 0.25f * drift[i].y) * s;
                    Show(puffs[i], at + dir * m + Vector3.up * up, (0.05f + 0.06f * m) * s, new Color(0.92f, 0.96f, 1f) * PuffBoost, 0.85f * (1f - m));
                }
            }
        }

        // An orange glow swelling round the target, flickering hotter
        private void Heat(float u, float t)
        {
            float on = Envelope(u, 0.15f, 0.35f);
            var at = Mid(1f) + Vector3.up * 0.06f * s;
            for (int i = 0; i < flash.Length; i++)
            {
                float pulse = 0.75f + 0.25f * Mathf.Sin(t * (9f + i * 3f) + i);
                Show(flash[i], at, (0.14f + 0.06f * i) * s * pulse, new Color(1f, 0.5f - 0.1f * i, 0.15f), on * (0.7f - 0.15f * i));
            }
            SetLight(light, at + Vector3.up * 0.2f * s, 2.5f * on);
        }

        // Fireflies round it, dark, then all blinking together
        private void Fireflies(float u, float t)
        {
            float on = Envelope(u, 0.1f, 0.3f);
            float blink = Mathf.Pow(Mathf.Max(0f, Mathf.Sin(t * 6f)), 6f); // all at once
            for (int i = 0; i < sparks.Length; i++)
            {
                var at = from + new Vector3(drift[i].x * s, (drift[i].y + 0.03f * Mathf.Sin(t * 1.7f + i)) * s, drift[i].z * s);
                Show(sparks[i], at, 0.022f * s, new Color(0.85f, 1f, 0.3f), on * (0.08f + 0.92f * blink));
            }
            SetLight(light, from + Vector3.up * 0.3f * s, 2.5f * on * blink);
        }

        // Sticky threads shot out to each foe, sagging, then fading
        private const int ThreadBeads = 10;
        private void Threads(float u)
        {
            float reach = Ramp(u, 0f, 0.25f);
            float fade = 1f - Ramp(u, 0.7f, 1f);
            for (int h = 0; h < hits.Count; h++)
                for (int i = 0; i < ThreadBeads; i++)
                {
                    float f = (i + 1f) / ThreadBeads * reach;
                    var at = Vector3.Lerp(from, hits[h], f) + Vector3.up * (0.04f - 0.05f * Mathf.Sin(f * Mathf.PI)) * s;
                    Show(sparks[h * ThreadBeads + i], at, 0.022f * s, new Color(0.97f, 0.97f, 0.92f), 0.9f * fade);
                }
        }

        // Lights hanging on threads round it, twinkling
        private void Lure(float u, float t)
        {
            float on = Envelope(u, 0.15f, 0.35f);
            for (int i = 0; i < sparks.Length; i++)
            {
                var at = from + new Vector3(drift[i].x * s, (drift[i].y + 0.02f * Mathf.Sin(t * 2f + i)) * s, drift[i].z * s);
                Show(sparks[i], at, 0.018f * s, new Color(0.35f, 0.95f, 1f), on * (0.6f + 0.4f * Mathf.Sin(t * 7f + i * 2.1f)));
            }
            SetLight(light, from + Vector3.up * 0.25f * s, 2f * on);
        }

        // ---------- Meshes ----------

        // A unit box along z (length 1), for bolt segments
        private static Mesh boltMesh;
        private static Mesh Bolt => boltMesh ??= CreateBolt();

        private static Mesh CreateBolt()
        {
            var mesh = new Mesh { name = "FxBolt" };
            var v = new List<Vector3>();
            var tris = new List<int>();
            // a square tube, 1 across, from z = -0.5 to 0.5
            for (int i = 0; i < 4; i++)
            {
                float a0 = i * Mathf.PI * 0.5f, a1 = (i + 1) * Mathf.PI * 0.5f;
                var p0 = new Vector3(Mathf.Cos(a0), Mathf.Sin(a0), 0f) * 0.5f;
                var p1 = new Vector3(Mathf.Cos(a1), Mathf.Sin(a1), 0f) * 0.5f;
                int b = v.Count;
                v.Add(p0 + Vector3.back * 0.5f); v.Add(p1 + Vector3.back * 0.5f);
                v.Add(p1 + Vector3.forward * 0.5f); v.Add(p0 + Vector3.forward * 0.5f);
                tris.AddRange(new[] { b, b + 2, b + 1, b, b + 3, b + 2, b, b + 1, b + 2, b, b + 2, b + 3 }); // both sides
            }
            mesh.SetVertices(v);
            mesh.SetTriangles(tris, 0);
            var colors = new Color[v.Count];
            for (int i = 0; i < colors.Length; i++) colors[i] = Color.white;
            mesh.colors = colors;
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            return mesh;
        }

        private Part[] AddRingParts(int count)
        {
            ringMesh ??= CreateRing();
            var list = new Part[count];
            for (int i = 0; i < count; i++) list[i] = AddGlowPart(ringMesh, "Ring");
            return list;
        }

        // A flat band of radius 1 (x and z scale it), a little thicker at the front edge
        private static Mesh CreateRing()
        {
            const int n = 48;
            var mesh = new Mesh { name = "FxRing" };
            var v = new Vector3[n * 2];
            var c = new Color[n * 2];
            var tris = new int[n * 6];
            for (int i = 0; i < n; i++)
            {
                float a = i * Mathf.PI * 2f / n;
                var d = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
                v[i * 2] = d * 0.9f;
                v[i * 2 + 1] = d;
                c[i * 2] = new Color(1f, 1f, 1f, 0f);
                c[i * 2 + 1] = Color.white;
                int j = (i + 1) % n;
                tris[i * 6 + 0] = i * 2; tris[i * 6 + 1] = i * 2 + 1; tris[i * 6 + 2] = j * 2; // facing up
                tris[i * 6 + 3] = j * 2; tris[i * 6 + 4] = i * 2 + 1; tris[i * 6 + 5] = j * 2 + 1;
            }
            mesh.vertices = v;
            mesh.colors = c;
            mesh.triangles = tris;
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            return mesh;
        }
    }
}
