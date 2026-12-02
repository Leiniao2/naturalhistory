using UnityEngine;
using UnityEngine.Rendering;

namespace NaturalHistory.World
{
    // Mouths that open: models built with a marked lower jaw (tools/blender nh_model.mark_jaw; they
    // carry a UV map, which no other animal model has) get it swung open by the shader (ApplyJaw,
    // _Jaw in radians). It opens wide and snaps shut on each bite of an attack, gapes at an attacker
    // (hunters), and now and then, while the group is settled, the animal chews (plant eaters) or
    // opens its mouth to call or yawn.
    public partial class ColonyGroup
    {
        private static readonly int JawId       = Shader.PropertyToID("_Jaw");
        private static readonly int JawBoundsId = Shader.PropertyToID("_JawBounds");

        private const float JawGape = 0.55f; // radians, wide open

        // Whether a member's mesh has a marked jaw, and the bounds the shader finds its hinge in
        public static bool HasJaw(Mesh mesh) =>
            mesh != null && mesh.HasVertexAttribute(VertexAttribute.TexCoord0) && !FlagellaMeshes.Beats(mesh);

        public static Vector4 JawBounds(Mesh mesh)
        {
            var b = mesh.bounds;
            return new Vector4(b.min.y, b.size.y, b.min.z, b.size.z);
        }

        private enum JawCue { None, Chew, Call }

        // Called per member each frame after it is posed; w = travel weight
        private void Jaw(Member m, float t, float dt, float w)
        {
            float open = 0f;
            if (strikeP >= 0f && AttackKind is AttackStyle.Bite or AttackStyle.Pounce or AttackStyle.Strike or AttackStyle.Dive or AttackStyle.Ram)
            {
                // wide open between bites, snapped shut on each (StrikePose: three jabs for Bite)
                float p = strikeP;
                open = AttackKind == AttackStyle.Bite ? 1f - Mathf.Max(0f, Mathf.Sin(p * Mathf.PI * 3f))
                                                      : Mathf.Sin(Mathf.Clamp01(p * 1.3f) * Mathf.PI);
                open *= Mathf.SmoothStep(0f, 1f, p / 0.12f);
            }
            else if (defenseWeight > 0f && Predator)
                open = 0.8f * defenseWeight; // gaping at the attacker
            else if (w < 0.2f)
                open = IdleJaw(m, t);

            float target = open * JawGape;
            float rate = strikeP >= 0f ? 30f : 8f; // bites snap; idle movements ease
            float was = m.jawOpen;
            m.jawOpen = Mathf.Lerp(m.jawOpen, target, 1f - Mathf.Exp(-dt * rate));
            if (m.jawOpen < 0.002f && target == 0f) m.jawOpen = 0f;
            if (m.jawOpen == was) return;
            m.block.SetFloat(JawId, m.jawOpen);
            m.renderer.SetPropertyBlock(m.block);
        }

        // Every few seconds a settled animal chews (plant eaters: a few small bites) or opens its
        // mouth to call or yawn (once, slowly)
        private float IdleJaw(Member m, float t)
        {
            if (m.jawCue == 0 && t >= m.nextJawCue)
            {
                if (m.nextJawCue > 0f)
                {
                    m.jawCue = Predator || Random.value < 0.3f ? (int)JawCue.Call : (int)JawCue.Chew;
                    m.jawCueStart = t;
                }
                m.nextJawCue = t + Random.Range(5f, 14f);
            }
            if (m.jawCue == 0) return 0f;
            float k = t - m.jawCueStart;
            if (m.jawCue == (int)JawCue.Chew)
            {
                const float chew = 1.8f;
                if (k > chew) { m.jawCue = 0; return 0f; }
                return 0.3f * Mathf.Max(0f, Mathf.Sin(k / chew * Mathf.PI * 4f)); // four chews
            }
            const float call = 1.6f;
            if (k > call) { m.jawCue = 0; return 0f; }
            return Mathf.Sin(k / call * Mathf.PI) * 0.85f;
        }
    }
}
