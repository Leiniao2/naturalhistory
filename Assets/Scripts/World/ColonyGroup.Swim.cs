using UnityEngine;

namespace NaturalHistory.World
{
    // Land animals swimming (the Behaviors item Swimming, TraitEffects.swim): a Ground group on a
    // water tile floats at the surface with its legs below the waterline and moves by its own
    // stroke rather than its walk or hop (the legs are hidden by the opaque tile under the water):
    //   frogs and other hoppers  breaststroke: the legs fold and kick together, one kick each
    //                            stroke, and the body surges forward on each and glides between
    //   snakes and worms         the body wave runs on whatever the speed, as in water (undulate)
    //   walkers (bears, rodents, dinosaurs, lizards...) a dog paddle: the legs cycle steadily at
    //                            their own rate whether it travels or treads water, head held up,
    //                            body rolling a little with the strokes; lizards swing the tail too
    // The blend (swimK) eases in and out over the shore, half way along a trip into or out of the water.
    public partial class ColonyGroup
    {
        private float swimK;                       // 0 on land .. 1 afloat
        private const float SwimBlendRate = 3.5f;  // per second
        private const float SwimMovingSpeed = 0.15f; // cells per second that count as travelling, not treading water

        private void UpdateSwim(float dt)
        {
            bool afloat = Style == ColonyStyle.Ground && Layer == MapLayer.Surface && OverWater();
            swimK = Mathf.MoveTowards(swimK, afloat ? 1f : 0f, dt * SwimBlendRate);
        }

        // Whether the group is over water: its tile, or on a trip the one it is going to from half way
        private bool OverWater()
        {
            bool here = rootCell != null && rootCell.IsWater;
            if (trip == null || trip.arrived || trip.destination == null) return here;
            bool past = Time.time - trip.started > trip.marchEnd * 0.5f;
            return past ? trip.destination.IsWater : here;
        }

        // Where the body sits and how it moves in the water, over the pose the walk or the hop gave it
        private void SwimPose(Member m, Quaternion hq, float w, ref Vector3 pos, ref Quaternion rot)
        {
            float k = swimK;
            if (k < 0.001f) return;
            pos.y -= (m.legLength > 0f ? m.legLength * 0.85f : m.span * 0.1f) * k; // the waterline: legs under, back out
            float moving = Mathf.Clamp01(m.gaitSpeed / SwimMovingSpeed);
            float s = Mathf.Sin(m.swimPhase);
            if (m.undulateAmplitude > 0f)
                rot *= Quaternion.Euler(0f, 0f, s * 2f * k);
            else if (m.jumps)
            {
                // surges on the kick (the first half of the stroke), glides on in between
                float kick = Mathf.Max(0f, s);
                pos += hq * Vector3.forward * (kick * kick * 0.07f * m.span * k * (0.3f + 0.7f * moving));
                rot *= Quaternion.Euler(-5f * kick * k, 0f, 0f);
            }
            else
            {
                // head up, rolling a little with the paddling
                pos.y += Mathf.Abs(Mathf.Sin(m.swimPhase * 2f)) * 0.004f * k;
                rot *= Quaternion.Euler(-6f * k, s * 2f * k, s * 3f * k);
            }
        }

        // The limbs and body wave in the water, over what Locomote set from the ground covered
        private void SwimLimbs(Member m, float dt)
        {
            float k = swimK;
            if (k < 0.001f) return;
            float moving = Mathf.Clamp01(m.gaitSpeed / SwimMovingSpeed);
            // strokes a second: a frog's slow kick, a paddler's quicker (slower for the big ones)
            float rate = m.jumps ? Mathf.Lerp(0.4f, 0.9f, moving)
                       : Mathf.Lerp(0.8f, 2.2f, moving) / Mathf.Clamp(Mathf.Sqrt(Mathf.Max(m.span, 0.05f) * 4f), 1f, 2f);
            m.swimPhase = Mathf.Repeat(m.swimPhase + dt * rate * Mathf.PI * 2f, Mathf.PI * 2f);

            if (m.undulateAmplitude > 0f)
            {
                // the wave runs on in the water, faster than the ground covered
                m.undulatePhase += dt * Mathf.PI * 2f * Mathf.Lerp(0.5f, 1.4f, moving) * k;
                float amp = Mathf.Lerp(m.block.GetFloat(UndulateId), m.undulateAmplitude * Mathf.Lerp(0.7f, 1.1f, moving), k);
                m.block.SetFloat(UndulateId, amp);
                m.block.SetFloat(UndulatePhaseId, m.undulatePhase);
            }
            else if (m.tailWag > 0f)
            {
                // a swimming lizard sweeps its tail from side to side with the strokes
                m.block.SetFloat(UndulateId, Mathf.Lerp(m.block.GetFloat(UndulateId), m.tailWag, k));
                if (k > 0.5f) m.block.SetFloat(UndulatePhaseId, m.swimPhase);
            }

            if (m.strideAmplitude > 0f)
            {
                float was = m.block.GetFloat(StrideId);
                if (m.jumps)
                {
                    // both legs sweep out and back together, once a stroke (the pose the jump's legs trail in)
                    float stroke = Mathf.Sin(Mathf.PI * (m.swimPhase / (Mathf.PI * 2f)));
                    m.block.SetFloat(StrideId, Mathf.Lerp(was, m.strideAmplitude * stroke, k));
                    m.block.SetFloat(StridePhaseId, -Mathf.PI * 0.5f);
                }
                else
                {
                    // paddling: short steady strokes, fuller as it gets under way
                    m.block.SetFloat(StrideId, Mathf.Lerp(was, m.strideAmplitude * Mathf.Lerp(0.55f, 0.85f, moving), k));
                    if (k > 0.5f) m.block.SetFloat(StridePhaseId, m.swimPhase);
                }
            }
            m.renderer.SetPropertyBlock(m.block);
        }
    }
}
