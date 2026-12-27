using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace NaturalHistory.Core
{
    // The player's settings, kept between sessions (PlayerPrefs) and set from the Settings panel
    // (UI/SettingsPanel). The language is kept by Loc itself.
    //  - Master volume scales everything heard (AudioListener.volume).
    //  - Music and sound effects volumes are for whatever plays music or effects: they should play
    //    at MusicVolume / EffectsVolume (the master volume is applied on top by the listener).
    //  - Fullscreen switches between borderless fullscreen and a window, at the chosen resolution
    //    (the screen's own until one is chosen). Neither applies in the Editor.
    //  - Graphics: the quality level (QualitySettings, which also sets the shadows), anti-aliasing
    //    and render scale (the URP asset's; in the Editor put back as Play mode ends, so the asset
    //    isn't changed for good),
    //    the frame rate limit (FrameRateLimiter) and vsync.
    public static class UserSettings
    {
        private const string MasterKey = "settings.masterVolume", MusicKey = "settings.musicVolume",
                             EffectsKey = "settings.effectsVolume", FullscreenKey = "settings.fullscreen",
                             WidthKey = "settings.width", HeightKey = "settings.height", QualityKey = "settings.quality",
                             MsaaKey = "settings.msaa", ScaleKey = "settings.renderScale", FpsKey = "settings.fps",
                             VSyncKey = "settings.vsync";

        public static event System.Action Changed;

        public static float MasterVolume  => PlayerPrefs.GetFloat(MasterKey, 1f);
        public static float MusicVolume   => PlayerPrefs.GetFloat(MusicKey, 0.7f);
        public static float EffectsVolume => PlayerPrefs.GetFloat(EffectsKey, 0.8f);
        public static bool  Fullscreen    => PlayerPrefs.GetInt(FullscreenKey, Screen.fullScreen ? 1 : 0) == 1;

        // ---- Graphics choices (the Settings panel's dropdowns list these) ----

        public static readonly int[]    MsaaSamples  = { 1, 2, 4, 8 };            // "Off", 2×, 4×, 8×
        public static readonly float[]  RenderScales = { 0.5f, 0.67f, 0.75f, 0.85f, 1f, 1.25f, 1.5f };
        public static readonly int[]    FrameRates   = { 30, 60, 120, -1 };        // -1: no limit

        public static Vector2Int Resolution => new(PlayerPrefs.GetInt(WidthKey, 0), PlayerPrefs.GetInt(HeightKey, 0)); // 0: the screen's own
        public static int   Quality     => Mathf.Clamp(PlayerPrefs.GetInt(QualityKey, QualitySettings.GetQualityLevel()), 0, QualitySettings.names.Length - 1);
        public static int   Msaa        => PlayerPrefs.GetInt(MsaaKey, Urp != null ? Urp.msaaSampleCount : 4);
        public static float RenderScale => PlayerPrefs.GetFloat(ScaleKey, Urp != null ? Urp.renderScale : 1f);
        public static int   FrameRate   => PlayerPrefs.GetInt(FpsKey, FrameRateLimiter.DefaultFps);
        public static bool  VSync       => PlayerPrefs.GetInt(VSyncKey, 0) == 1;

        // The screen sizes the display offers, biggest first, each once (refresh rates aside)
        public static List<Vector2Int> Resolutions()
        {
            var list = Screen.resolutions.Select(r => new Vector2Int(r.width, r.height)).Distinct()
                                         .OrderByDescending(r => r.x * r.y).ToList();
            var own = new Vector2Int(Display.main.systemWidth, Display.main.systemHeight);
            if (!list.Contains(own)) list.Insert(0, own);
            return list;
        }

        // The resolution in use: the chosen one, or the screen's own
        public static Vector2Int CurrentResolution
        {
            get
            {
                var r = Resolution;
                return r.x > 0 && r.y > 0 ? r : new Vector2Int(Display.main.systemWidth, Display.main.systemHeight);
            }
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        private static void ApplyOnStart()
        {
            AudioListener.volume = MasterVolume;
            if (PlayerPrefs.HasKey(FullscreenKey) || PlayerPrefs.HasKey(WidthKey)) ApplyScreen();
            if (PlayerPrefs.HasKey(QualityKey)) QualitySettings.SetQualityLevel(Quality, true);
            ApplyUrp();
            FrameRateLimiter.Apply(FrameRate, VSync); // after the quality level, which sets vsync its own way
        }

        public static void SetMasterVolume(float v)  { Save(MasterKey, v); AudioListener.volume = Mathf.Clamp01(v); }
        public static void SetMusicVolume(float v)   => Save(MusicKey, v);
        public static void SetEffectsVolume(float v) => Save(EffectsKey, v);

        public static void SetFullscreen(bool on)
        {
            PlayerPrefs.SetInt(FullscreenKey, on ? 1 : 0);
            Commit();
            ApplyScreen();
        }

        public static void SetResolution(Vector2Int size)
        {
            PlayerPrefs.SetInt(WidthKey, size.x);
            PlayerPrefs.SetInt(HeightKey, size.y);
            Commit();
            ApplyScreen();
        }

        public static void SetQuality(int level)
        {
            PlayerPrefs.SetInt(QualityKey, level);
            Commit();
            QualitySettings.SetQualityLevel(Quality, true);
            ApplyUrp(); // (a level could bring its own pipeline asset)
            FrameRateLimiter.Apply(FrameRate, VSync);
        }

        public static void SetMsaa(int samples)    { PlayerPrefs.SetInt(MsaaKey, samples); Commit(); ApplyUrp(); }
        public static void SetRenderScale(float s) { PlayerPrefs.SetFloat(ScaleKey, s); Commit(); ApplyUrp(); }
        public static void SetFrameRate(int fps)   { PlayerPrefs.SetInt(FpsKey, fps); Commit(); FrameRateLimiter.Apply(FrameRate, VSync); }
        public static void SetVSync(bool on)       { PlayerPrefs.SetInt(VSyncKey, on ? 1 : 0); Commit(); FrameRateLimiter.Apply(FrameRate, VSync); }

        private static void ApplyScreen()
        {
            if (Application.isEditor) return;
            var size = CurrentResolution;
            Screen.SetResolution(size.x, size.y, Fullscreen ? FullScreenMode.FullScreenWindow : FullScreenMode.Windowed);
        }

        // ---- URP: anti-aliasing and render scale ----

        private static UniversalRenderPipelineAsset Urp => (QualitySettings.renderPipeline ?? GraphicsSettings.defaultRenderPipeline) as UniversalRenderPipelineAsset;
        private static UniversalRenderPipelineAsset saved;
        private static int savedMsaa;
        private static float savedScale;
        private static float savedShadowDistance;
        private static int savedCascades, savedShadowMap;

        // Shadows by quality level: every level shares the one URP asset, which ignores the levels'
        // own shadow settings, so they are set here. Ultra is the asset as made (UrpSetup); the
        // lower levels draw fewer, coarser shadow maps, the biggest saving on a full late-game map.
        //                                                  Very Low  Low   Medium  High  Very High
        private static readonly float[] ShadowDistances = { 0f,       25f,  35f,    50f,  60f  };
        private static readonly int[]   ShadowCascades  = { 1,        1,    2,      2,    4    };
        private static readonly int[]   ShadowMaps      = { 1024,     1024, 2048,   2048, 4096 };

        private static void ApplyUrp()
        {
            var urp = Urp;
            if (urp == null) return;
            if (Application.isEditor && saved != urp)
            {
                // remember the asset's own values, to put back when Play mode ends
                if (saved == null) Application.quitting += RestoreUrp;
                else RestoreUrp();
                saved = urp; savedMsaa = urp.msaaSampleCount; savedScale = urp.renderScale;
                savedShadowDistance = urp.shadowDistance; savedCascades = urp.shadowCascadeCount; savedShadowMap = urp.mainLightShadowmapResolution;
            }
            if (!shadowsKept) { shadowsKept = true; ultraShadowDistance = urp.shadowDistance; ultraCascades = urp.shadowCascadeCount; ultraShadowMap = urp.mainLightShadowmapResolution; }
            urp.msaaSampleCount = Msaa;
            Shader.SetGlobalFloat("_NHMsaa", urp.msaaSampleCount); // wing membranes blend by coverage with MSAA (MapFeature.shader)
            urp.renderScale     = Mathf.Clamp(RenderScale, 0.1f, 2f);
            int level = QualitySettings.GetQualityLevel();
            bool lower = level < ShadowDistances.Length;
            urp.shadowDistance               = lower ? ShadowDistances[level] : ultraShadowDistance;
            urp.shadowCascadeCount           = lower ? ShadowCascades[level]  : ultraCascades;
            urp.mainLightShadowmapResolution = lower ? ShadowMaps[level]      : ultraShadowMap;
        }
        private static bool shadowsKept;
        private static float ultraShadowDistance;
        private static int ultraCascades, ultraShadowMap;

        private static void RestoreUrp()
        {
            if (saved == null) return;
            saved.msaaSampleCount = savedMsaa;
            saved.renderScale     = savedScale;
            saved.shadowDistance               = savedShadowDistance;
            saved.shadowCascadeCount           = savedCascades;
            saved.mainLightShadowmapResolution = savedShadowMap;
        }

        private static void Save(string key, float v)
        {
            PlayerPrefs.SetFloat(key, Mathf.Clamp01(v));
            Commit();
        }

        private static void Commit()
        {
            PlayerPrefs.Save();
            Changed?.Invoke();
        }
    }
}
