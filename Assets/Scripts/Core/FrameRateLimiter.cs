using UnityEngine;

namespace NaturalHistory.Core
{
    // Caps the frame rate. The map's animations (walking animals, swaying plants, drifting smoke,
    // waves) are slow, so 30 frames a second looks the same as an uncapped rate while the GPU and
    // CPU do a fraction of the work: laptops stay cool and quiet. The player can choose another
    // limit, none, or vsync (Settings, UserSettings), which Unity follows instead of the limit.
    // In the Editor this applies to the Game view in Play mode.
    public static class FrameRateLimiter
    {
        public const int DefaultFps = 30;

        // fps: the limit (-1: none); vsync: keep to the display's refresh instead
        public static void Apply(int fps, bool vsync)
        {
            QualitySettings.vSyncCount  = vsync ? 1 : 0;
            Application.targetFrameRate = vsync ? -1 : fps;
        }
    }
}
