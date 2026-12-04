using UnityEngine;

namespace NaturalHistory.World
{
    // Off-screen groups pose their members only a couple of times a second. Posing (idle wander,
    // legs, wings, body wave, jaw, LOD) is only for the eye, and every group runs it every frame,
    // so on a big map most of that work was for animals nobody could see. The group's game logic
    // (moving along a path, Arrived/Travelled, defense, ink, taking off) still runs every frame in
    // Update, so AI moves and fights off screen finish on time.
    //
    // Off screen the poses keep being refreshed at a low rate, so the wandering, rest timers and
    // gait phases stay about right and a group scrolled back into view doesn't start up all at
    // once. Its first frame back uses a normal frame's time step, not the whole gap, so nothing
    // snaps; and the speed-based gait and hop state start over instead of reading the gap as a
    // burst of speed.
    public partial class ColonyGroup
    {
        private const float OffscreenPoseInterval = 0.5f; // seconds between poses while off screen
        private const float MaxOffscreenPoseDt    = 1f;   // longest step one off-screen pose takes

        private int   lastPoseFrame = -1;
        private float lastPoseTime;
        private float nextOffscreenPose;

        // Visible to any camera last frame (the main view, the attack close-up, a shadow falling
        // into view, the Scene view in the Editor). Hidden renderers (fog of war) count as unseen.
        private bool OnScreen()
        {
            foreach (var m in members)
                if (m.renderer != null && m.renderer.isVisible) return true;
            return false;
        }

        // Whether to pose the members this frame, and the time step to pose them with
        private bool ShouldPoseMembers(float t, float dt, out float poseDt)
        {
            poseDt = dt;
            bool visible = OnScreen();
            bool first   = lastPoseFrame < 0;
            bool skipped = !first && lastPoseFrame != Time.frameCount - 1;
            if (!visible && !first && t < nextOffscreenPose) return false;

            if (!visible)
            {
                if (skipped) poseDt = Mathf.Min(t - lastPoseTime, MaxOffscreenPoseDt);
                nextOffscreenPose = t + OffscreenPoseInterval * Random.Range(0.8f, 1.2f); // groups spread out
            }
            else if (skipped)
            {
                // back on screen: a normal step, fresh speed and hop readings, and the right LOD now
                foreach (var m in members)
                {
                    m.hasLastPosition = false;
                    m.hopInit = false;
                }
                nextLodCheck = 0f;
            }
            lastPoseFrame = Time.frameCount;
            lastPoseTime  = t;
            return true;
        }
    }
}
