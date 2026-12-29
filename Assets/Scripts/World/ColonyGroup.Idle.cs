using UnityEngine;

namespace NaturalHistory.World
{
    // Life in a settled walker (Ground, with legs): instead of standing frozen with its legs as the
    // last step left them, now and then it does something, each member in its own time:
    //   graze    plant eaters lower the head to the ground and crop, with small bites
    //   sniff    hunters and the rest put the nose down a little and sweep it about
    //   swish    the tail sweeps slowly from side to side (the body wave at the tail tip, as the
    //            sprawlers' walking tail swing: Locomote)
    //   shuffle  a half step that shifts the weight, the legs back where they were by its end
    //   look     the head turns slowly one way, then the other
    // Poses only: the model is one static mesh, so the head goes down with the front of the body
    // (pitch about the middle), and the tail wave is the shader's. A member that walks, sits in
    // its resting model, is coiled or fixed in place does none of it.
    public partial class ColonyGroup
    {
        private enum Idle { None, Graze, Sniff, Swish, Shuffle, Look }

        private const float IdleBlend = 1.4f; // seconds to lower the head or lift it again

        // Picks what a resting member does next, or nothing
        private void PickIdle(Member m, float t)
        {
            bool eatsPlants = Definition != null && (Definition.diet == "Herbivore" || Definition.diet == "Omnivore");
            float r = Random.value;
            Idle kind = r < 0.30f ? (eatsPlants ? Idle.Graze : Idle.Sniff)
                      : r < 0.55f ? Idle.Swish
                      : r < 0.70f ? Idle.Shuffle
                      : r < 0.85f ? Idle.Look
                      : Idle.None;
            float length = kind switch
            {
                Idle.Graze   => Random.Range(4f, 9f),
                Idle.Sniff   => Random.Range(3f, 5f),
                Idle.Swish   => Random.Range(3f, 6f),
                Idle.Shuffle => 1.1f,
                Idle.Look    => Random.Range(4f, 7f),
                _            => 0f,
            };
            m.idleKind  = (int)kind;
            m.idleStart = t;
            m.idleEnd   = t + length;
            m.nextIdle  = t + length + Random.Range(2f, 7f);
        }

        // Whether the member is at rest in a way it can do these (not walking, travelling, sitting...)
        private bool CanIdle(Member m, float w) =>
            Style == ColonyStyle.Ground && w < 0.05f && !m.moving && !m.still && !m.coils && m.sitMeshes == null
            && swimK < 0.01f && Airborne < 0.01f && !Gliding && m.undulateAmplitude <= 0f && !m.jumps;

        // Advances the member's idle and writes its tail and legs; m.idlePitch/idleYaw/idleLift are
        // what IdleAction adds to the body. Called after Locomote.
        private void IdleLife(Member m, float t, float dt, float w)
        {
            if (m.strideAmplitude <= 0f && m.idleTail <= 0f) return;
            if (!CanIdle(m, w))
            {
                if (m.idleKind != 0 || m.idleBlend > 0f)
                {
                    m.idleKind = 0;
                    m.idleBlend = Mathf.MoveTowards(m.idleBlend, 0f, dt / IdleBlend);
                    if (m.idleTail > 0f) { m.block.SetFloat(UndulateId, 0f); m.renderer.SetPropertyBlock(m.block); }
                }
                m.idlePitch = m.idleYaw = m.idleLift = 0f;
                m.nextIdle = t + Random.Range(1f, 4f);
                return;
            }
            if (m.nextIdle <= 0f) m.nextIdle = t + Random.Range(0.5f, 5f) + m.phase; // each in its own time
            if (m.idleKind == 0 && t >= m.nextIdle) PickIdle(m, t);
            if (m.idleKind != 0 && t >= m.idleEnd) m.idleKind = 0;

            var kind = (Idle)m.idleKind;
            bool head = kind is Idle.Graze or Idle.Sniff or Idle.Look;
            m.idleBlend = Mathf.MoveTowards(m.idleBlend, head ? 1f : 0f, dt / IdleBlend);
            float b = Mathf.SmoothStep(0f, 1f, m.idleBlend);
            float u = m.idleKind != 0 ? t - m.idleStart : 0f;
            float big = Mathf.Clamp(0.4f + m.span, 0.6f, 1.2f); // big animals move more slowly

            float pitch = 0f, yaw = 0f;
            switch (kind)
            {
                case Idle.Graze: // head down to the ground, bites now and then
                    pitch = b * (13f + 3f * Mathf.Max(0f, Mathf.Sin(u * 5f / big)));
                    break;
                case Idle.Sniff:
                    pitch = b * 7f;
                    yaw = b * Mathf.Sin(u * 1.6f) * 14f;
                    break;
                case Idle.Look:
                    yaw = b * Mathf.Sin(u * 0.9f / big) * 28f;
                    pitch = -b * 3f;
                    break;
            }
            m.idlePitch = pitch;
            m.idleYaw   = yaw;
            m.idleLift  = Mathf.Sin(pitch * Mathf.Deg2Rad) * m.span * 0.22f; // the head goes down about the middle: keep the front off the ground

            // the tail (the wave at its tip) and the legs
            float tail = m.tailWag > 0f ? m.tailWag : m.idleTail;
            if (tail > 0f)
            {
                float swish = kind == Idle.Swish ? Mathf.Sin(Mathf.PI * Mathf.Clamp01(u / Mathf.Max(0.1f, m.idleEnd - m.idleStart))) : 0f;
                float amp = tail * (0.15f + 0.85f * swish);
                m.block.SetFloat(UndulateId, amp);
                m.block.SetFloat(UndulatePhaseId, t * 2.2f / big + m.phase);
            }
            if (kind == Idle.Shuffle && m.strideAmplitude > 0f)
            {
                // half a stride out and back: the legs end where they began
                float k = Mathf.Clamp01(u / (m.idleEnd - m.idleStart));
                m.block.SetFloat(StrideId, m.strideAmplitude * 0.35f * Mathf.Sin(k * Mathf.PI));
                m.block.SetFloat(StridePhaseId, k * Mathf.PI * 2f);
            }
            m.renderer.SetPropertyBlock(m.block);
        }

        // The head down, turned or lifted, over the pose the wander gave it
        private void IdleAction(Member m, ref Vector3 pos, ref Quaternion rot)
        {
            if (m.idlePitch == 0f && m.idleYaw == 0f) return;
            rot *= Quaternion.Euler(m.idlePitch, m.idleYaw, 0f);
            pos.y += m.idleLift;
        }
    }
}
