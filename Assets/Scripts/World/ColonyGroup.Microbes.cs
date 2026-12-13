using System.Collections.Generic;
using NaturalHistory.Data;
using UnityEngine;

namespace NaturalHistory.World
{
    // How single cells get about, instead of the slow tumbling the other drifting microbes do:
    //   Flagellate  flagellates and ciliates swim along their body axis, flagella first or (pushed:
    //               choanoflagellates, apusomonads...) with them trailing, in a surge with every beat
    //               (evenly under a coat of cilia), and every few seconds turn off on a new course (run
    //               and tumble; a ciliate's avoiding reaction). They keep their belly down: settled on
    //               their spot they only rock a little about that axis; on the move the free swimmers
    //               (ciliates, choanoflagellates...) roll slowly about it so the path is a loose
    //               corkscrew, while the gliders (apusomonads, malawimonads), which skim over the
    //               bottom on a trailing flagellum, never roll
    //   Amoeba      amoebae crawl over the floor without ever turning over: the shader (ApplyOoze)
    //               keeps reshaping the cell with pseudopods, and the cell creeps forward each time
    //               the leading one swells, slowly changing course. Testate amoebae (a rigid shell)
    //               and Vampyrella (latched onto the alga it feeds on) keep their shape and just creep.
    // SpeciesColonies sets them up (MicrobeOf); they wander round their spot as the others do.
    public partial class ColonyGroup
    {
        public enum Microbe { None, Flagellate, Amoeba }

        private static readonly HashSet<string> FlagellateGroups = new()
            { "Apusomonad", "Telonemid", "Malawimonad", "Ciliate", "Choanoflagellate", "Kinetoplastid", "Diplomonad", "Parabasalid" };
        private static readonly HashSet<string> AmoebaGroups = new()
            { "Amoebozoan", "Archamoeba", "Heterolobosean", "Vampyrellid", "Testate amoeba" };
        private static readonly HashSet<string> KeepShape = new() { "Vampyrellid", "Testate amoeba" };
        private static readonly HashSet<string> Gliders = new() { "Apusomonad", "Malawimonad" };

        public const float OozeRate   = 0.22f; // pseudopods formed per second (the shader's _Ooze.z)
        public const float OozeAmount = 0.35f; // how far one reaches out, as a share of the cell's radius
        private const float RollRate  = 55f;   // degrees per second a free swimmer on the move turns about its axis
        private const float Corkscrew = 0.03f; // the corkscrew's radius, in body lengths
        private const float Rock      = 10f;   // degrees a cell rocks about its axis otherwise
        private const float SwimTurnRate  = 140f;  // degrees per second a swimming cell turns to a new course

        // How a species' cell moves (None: tumbles as before); oozes: its shape flows; way: the
        // way it swims, in its mesh's space; rolls: a free swimmer that rolls about that way on the move
        public static Microbe MicrobeOf(SpeciesDefinition def, Mesh mesh, out bool oozes, out Vector3 way, out bool rolls)
        {
            oozes = false;
            rolls = false;
            way = Vector3.forward;
            if (def == null || def.mapUndulate) return Microbe.None;
            if (AmoebaGroups.Contains(def.group))
            {
                oozes = !KeepShape.Contains(def.group);
                return Microbe.Amoeba; // the models face +z, the way they crawl
            }
            if (!FlagellateGroups.Contains(def.group) || !FlagellaMeshes.Beats(mesh)) return Microbe.None;
            way = FlagellaMeshes.Way(mesh);
            if (def.mapPushed) way = -way; // flagella trailing behind, pushing the cell along
            rolls = !Gliders.Contains(def.group);
            return Microbe.Flagellate;
        }

        // Settled: a meander round its spot, back towards it when it strays too far
        private void MicrobeIdle(Member m, float t, float dt, out Vector3 pos, out Quaternion rot)
        {
            bool swims = m.microbe == Microbe.Flagellate;
            if (!m.microbeInit)
            {
                m.microbeInit = true;
                m.position    = m.basePosition;
                m.heading     = m.turnTo = (float)motionRng.NextDouble() * 360f;
                m.restUntil   = t + (float)motionRng.NextDouble() * 3f;
            }
            var home = m.basePosition - m.position;
            home.y = 0f;
            if (home.magnitude > m.radius) m.turnTo = Yaw(home);
            else if (swims && t >= m.restUntil) // a tumble: off on a new course
            {
                m.turnTo    = m.heading + (motionRng.NextDouble() < 0.5 ? -1f : 1f) * (60f + (float)motionRng.NextDouble() * 90f);
                m.restUntil = t + 2f + (float)motionRng.NextDouble() * 3f;
            }
            m.turnTo += (Mathf.PerlinNoise(t * 0.25f, m.phase * 3f) - 0.5f) * (swims ? 90f : 40f) * dt;
            m.heading = Mathf.MoveTowardsAngle(m.heading, m.turnTo, (swims ? SwimTurnRate : 25f) * dt);
            float turning = Mathf.Abs(Mathf.DeltaAngle(m.heading, m.turnTo));
            var ahead = Quaternion.Euler(0f, m.heading, 0f) * Vector3.forward;
            m.position += ahead * (m.speed * Surge(m, t) * (swims ? Mathf.Clamp01(1f - turning / 120f) : 1f) * dt);
            pos = m.position;
            pos.y = m.basePosition.y + (swims ? Mathf.Sin(t * 0.7f + m.phase) * 0.01f : 0f);
            rot = MicrobeFacing(m, ahead, t, false, ref pos);
        }

        // Travelling: in the group's formation, still surging with the beats and rolling
        private void MicrobeTravel(Member m, float t, Vector3 forward, ref Vector3 pos, out Quaternion rot)
        {
            pos += forward * ((Surge(m, t) - 0.6f) * 0.08f * m.span);
            rot = MicrobeFacing(m, forward, t, true, ref pos);
        }

        // The cell's swimming axis along `ahead`, belly down: rocking a little about it, or on the
        // move (a free swimmer) rolling slowly about it along a loose corkscrew
        private static Quaternion MicrobeFacing(Member m, Vector3 ahead, float t, bool moving, ref Vector3 pos)
        {
            var look = Quaternion.LookRotation(ahead);
            if (m.microbe != Microbe.Flagellate) return look;
            float roll = Mathf.Sin(t * 0.7f + m.phase) * Rock;
            if (moving && m.microbeRolls)
            {
                roll = t * RollRate + m.phase * Mathf.Rad2Deg;
                float r = roll * Mathf.Deg2Rad;
                pos += look * new Vector3(Mathf.Cos(r), Mathf.Sin(r), 0f) * (Corkscrew * m.span);
            }
            return look * Quaternion.Euler(Mathf.Sin(t * 0.9f + m.phase) * 5f, 0f, 0f)
                        * Quaternion.AngleAxis(roll, Vector3.forward)
                        * Upright(m.swimAxis);
        }

        // Turns the mesh so its swimming axis points ahead (+z) with its own top kept as near up as
        // can be, rather than the shortest turn, which tips a cell swimming the other way upside down
        private static Quaternion Upright(Vector3 axis)
        {
            if (axis.sqrMagnitude < 1e-6f) return Quaternion.identity;
            var up = Mathf.Abs(Vector3.Dot(axis.normalized, Vector3.up)) > 0.95f ? Vector3.back : Vector3.up;
            return Quaternion.Inverse(Quaternion.LookRotation(axis, up));
        }

        // 0..1, how hard it is pushing ahead now: a surge with each beat of the flagella (cilia
        // row nearly evenly), or each time an amoeba's leading pseudopod swells (in step with the
        // shader's first pseudopod)
        private static float Surge(Member m, float t)
        {
            if (m.microbe == Microbe.Amoeba)
            {
                float f = Mathf.Repeat(Time.timeSinceLevelLoad * OozeRate + m.phase, 1f);
                float s = Mathf.Sin(f * Mathf.PI);
                return 0.25f + 0.75f * s * s;
            }
            float beat = Mathf.Sin(Mathf.PI * 2f * m.lashRate * t + m.phase) * 0.5f + 0.5f;
            return m.lashRate >= FlagellaMeshes.CiliumBeats ? 0.8f + 0.2f * beat : 0.2f + 0.8f * beat * beat;
        }
    }
}
