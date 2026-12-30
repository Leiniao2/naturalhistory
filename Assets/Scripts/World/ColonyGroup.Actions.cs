using UnityEngine;

namespace NaturalHistory.World
{
    // How the members move when the group takes one of its special actions (AnimalActions): a short
    // move as it is used (rear up to roar or call, lunge to spray or slap, flicker for a discharge,
    // spin for a death roll), and a pose held while the action lasts (swollen while puffed up, on its
    // back while playing dead). The effects around it are AnimalActionFx.
    public partial class ColonyGroup
    {
        private const float ActionTime = 1.6f; // seconds the move lasts

        private string actionId;          // the action under way, or null
        private float actionStart = -1f;
        private Vector3 actionDir;        // horizontal, toward the target (or its heading)
        private float actionWeight;       // 0..1 into the move
        private float puffWeight, feignWeight, hideWeight; // 0..1 into the held poses, eased in and out
        private static readonly Color HideTint = new(0.42f, 0.46f, 0.36f); // drab, the colour of the ground
        private static readonly Color FireflyGlow = new(1.3f, 1.6f, 0.5f);  // a firefly's lantern, lit

        // An action that is its attack for the turn (a tail sweep, a stoop, a kick...); `movesAfter`:
        // ink_and_lightning, a free use of it doesn't end the move either (SpendAttack)
        public void SpendActionAttack(bool movesAfter = false) => SpendAttack(movesAfter);

        // Rid of poison (a mud wallow)
        public void CurePoison() { PoisonTurns = 0; PoisonPerTurn = 0f; }

        // Plays the move of action `a` (aimed at `target`, if it has one)
        public void PlayAction(ActionDefinition a, HexCell target)
        {
            if (a == null) return;
            actionId = a.id;
            actionStart = Time.time;
            var d = target != null && Cell != null ? target.transform.position - Cell.transform.position : Quaternion.Euler(0f, heading, 0f) * Vector3.forward;
            d.y = 0f;
            var grid = HexGrid.Instance;
            if (grid != null) d.x -= Mathf.Round(d.x / grid.WrapWidth) * grid.WrapWidth;
            actionDir = d.sqrMagnitude > 1e-6f ? d.normalized : Vector3.forward;
        }

        // Called once per frame before the members are posed
        private void UpdateAction(float t, float dt)
        {
            actionWeight = 0f;
            if (actionStart >= 0f)
            {
                float tau = t - actionStart;
                if (tau > ActionTime)
                {
                    if (actionId == AnimalActions.ElectricDischarge) foreach (var m in members) Flash(m, 0f);
                    if (actionId == AnimalActions.SynchronousFlash) foreach (var m in members) Tint(m, FireflyGlow, 0f);
                    actionStart = -1f;
                    actionId = null;
                }
                else actionWeight = Mathf.SmoothStep(0f, 1f, tau / 0.25f) * (1f - Mathf.SmoothStep(0f, 1f, (tau - (ActionTime - 0.5f)) / 0.5f));
            }
            float k = Mathf.Clamp01(dt * 4f);
            puffWeight  = Mathf.Lerp(puffWeight,  AnimalActions.IsPuffed(this) ? 1f : 0f, k);
            feignWeight = Mathf.Lerp(feignWeight, AnimalActions.IsFeigning(this) ? 1f : 0f, k);
            float hideBefore = hideWeight;
            hideWeight  = Mathf.Lerp(hideWeight,  AnimalActions.Hidden(this) ? 1f : 0f, k);
            if (hideWeight < 0.001f) hideWeight = 0f;
            if (hideWeight > 0f || hideBefore > 0f) // fades into the ground's colour, a little see-through shimmer on top
                foreach (var m in members) Tint(m, HideTint, hideWeight * (0.85f + 0.1f * Mathf.Sin(t * 2.3f + m.phase)));
            if (puffWeight < 0.001f) puffWeight = 0f;
            if (feignWeight < 0.001f) feignWeight = 0f;
        }

        // Blends the member's colour toward `to`; 0 = its own colour
        private static void Tint(Member m, Color to, float amount)
        {
            if (m.renderer == null || m.block == null) return;
            if (!m.tintInit) { m.baseTint = m.block.GetColor(ColorId); m.tintInit = true; }
            m.block.SetColor(ColorId, Color.Lerp(m.baseTint, to, Mathf.Clamp01(amount)));
            m.renderer.SetPropertyBlock(m.block);
        }

        // The action's pose on top of everything else
        private void ActionPose(Member m, float t, ref Vector3 pos, ref Quaternion rot, ref Vector3 scale)
        {
            float s = Mathf.Max(m.span, 0.3f);
            if (puffWeight > 0f) scale *= 1f + 0.45f * puffWeight;
            if (feignWeight > 0f)
            {
                // rolled onto its back, legs up, a little twitch now and then
                var fwd = rot * Vector3.forward;
                rot = Quaternion.AngleAxis(170f * feignWeight + 4f * Mathf.Sin(t * 1.3f + m.phase) * feignWeight, fwd) * rot;
                pos += Vector3.up * 0.25f * m.span * feignWeight;
            }
            float w = actionWeight;
            if (w <= 0f || actionId == null) return;
            float tau = t - actionStart;
            var face = Quaternion.LookRotation(actionDir);
            switch (actionId)
            {
                case AnimalActions.ThreatDisplay:
                case AnimalActions.AlarmCall:
                    // rears up facing out, with a shake of the head
                    rot = Quaternion.Slerp(rot, face * Quaternion.Euler(-24f + 6f * Mathf.Sin(tau * 18f), 0f, 0f), w);
                    scale *= 1f + 0.08f * w;
                    break;
                case AnimalActions.Howl:
                    // head up, calling out
                    rot = Quaternion.Slerp(rot, rot * Quaternion.Euler(-30f, 0f, 0f), w);
                    break;
                case AnimalActions.TailSweep:
                    // swings round on the spot, half a turn and back
                    rot = Quaternion.AngleAxis(160f * Mathf.Sin(Mathf.Clamp01(tau / ActionTime) * Mathf.PI) * w, Vector3.up) * rot;
                    break;
                case AnimalActions.Wallow:
                    // rolls on its side in the mud
                    rot = Quaternion.AngleAxis(70f * Mathf.Sin(tau * 4f) * w, rot * Vector3.forward) * rot;
                    pos += Vector3.down * 0.05f * s * w;
                    break;
                case AnimalActions.Stoop:
                    // drops at the target and climbs back
                    pos += actionDir * 0.3f * s * Mathf.Sin(Mathf.Clamp01(tau / 1.2f) * Mathf.PI) + Vector3.down * 0.25f * s * Mathf.Sin(Mathf.Clamp01(tau / 1.2f) * Mathf.PI);
                    rot  = Quaternion.Slerp(rot, face * Quaternion.Euler(40f, 0f, 0f), w);
                    break;
                case AnimalActions.NoxiousSpray:
                case AnimalActions.TailSlap:
                case AnimalActions.Kick:
                case AnimalActions.GlueSquirt:
                case AnimalActions.HeatBall:
                case AnimalActions.VenomSpit:
                case AnimalActions.Cavitation:
                case AnimalActions.WaterJet:
                case AnimalActions.BoilingSpray:
                case AnimalActions.LungeFeed:
                case AnimalActions.BubbleNet:
                case AnimalActions.InsulinCloud:
                case AnimalActions.BeachCharge:
                case AnimalActions.ShellSmash:
                case AnimalActions.ArmyRaid:
                case AnimalActions.CuvierianThreads:
                case AnimalActions.QuillCharge:
                {
                    // turns to the target and jabs at it once
                    float jab = Mathf.Max(0f, Mathf.Sin(Mathf.Clamp01(tau / 0.6f) * Mathf.PI));
                    bool backward = actionId is AnimalActions.TailSlap or AnimalActions.Kick or AnimalActions.BoilingSpray
                                    or AnimalActions.CuvierianThreads or AnimalActions.QuillCharge; // tail end toward it
                    rot = Quaternion.Slerp(rot, backward ? face * Quaternion.Euler(0f, 180f, 0f) : face, w);
                    pos += actionDir * 0.06f * s * jab;
                    if (actionId == AnimalActions.TailSlap) pos += Vector3.up * 0.08f * s * jab;
                    if (actionId is AnimalActions.LungeFeed or AnimalActions.BubbleNet) { pos += actionDir * 0.15f * s * jab + Vector3.up * 0.1f * s * jab; scale *= 1f + 0.15f * jab; }
                    if (actionId is AnimalActions.BeachCharge or AnimalActions.QuillCharge) pos += actionDir * 0.2f * s * jab; // all the way in
                    if (actionId == AnimalActions.QuillCharge) scale *= 1f + 0.12f * w; // quills up
                    break;
                }
                case AnimalActions.SynchronousFlash:
                    // its lanterns blink with the others'
                    Tint(m, FireflyGlow, w * Mathf.Pow(Mathf.Max(0f, Mathf.Sin(t * 6f)), 6f));
                    break;
                case AnimalActions.SelfDestruct:
                    // swells and bursts
                    scale *= 1f + 0.35f * Mathf.Clamp01(tau / 0.4f) * w;
                    break;
                case AnimalActions.ElectricDischarge:
                    Flash(m, w * (0.5f + 0.5f * Mathf.Sin(t * 47f + m.phase * 3f)));
                    scale *= 1f + 0.05f * w * Mathf.Sin(t * 31f);
                    break;
                case AnimalActions.InkJet:
                    // jets off backwards, facing where it was
                    pos -= actionDir * 0.25f * w;
                    rot  = Quaternion.Slerp(rot, face, w);
                    break;
                case AnimalActions.DeathRoll:
                {
                    // spins around its long axis while it grips
                    var fwd = rot * Vector3.forward;
                    rot = Quaternion.AngleAxis(720f * Mathf.Clamp01(tau / ActionTime) * w, fwd) * rot;
                    break;
                }
            }
        }
    }
}
