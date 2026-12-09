using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // The Settings panel, opened from the title screen and the pause menu: the language, the master,
    // music and sound effects volumes, and the display and graphics: fullscreen, resolution,
    // graphics quality, anti-aliasing, render scale, frame rate limit and vsync (UserSettings).
    // Back (or Esc) returns to the menu it was opened from.
    public class SettingsPanel
    {
        private readonly VisualElement overlay;
        private readonly DropdownField language, resolution, quality, msaa, renderScale, fps;
        private readonly Slider master, music, effects;
        private readonly Toggle fullscreen, vsync;
        private List<Vector2Int> resolutions = new();

        public event Action Closed;

        public bool IsOpen => !overlay.ClassListContains("hidden");

        public SettingsPanel(VisualElement root)
        {
            overlay     = root.Q("settings-overlay");
            language    = root.Q<DropdownField>("language-dropdown");
            master      = root.Q<Slider>("master-volume");
            music       = root.Q<Slider>("music-volume");
            effects     = root.Q<Slider>("effects-volume");
            fullscreen  = root.Q<Toggle>("fullscreen-toggle");
            resolution  = root.Q<DropdownField>("resolution-dropdown");
            quality     = root.Q<DropdownField>("quality-dropdown");
            msaa        = root.Q<DropdownField>("msaa-dropdown");
            renderScale = root.Q<DropdownField>("render-scale-dropdown");
            fps         = root.Q<DropdownField>("fps-dropdown");
            vsync       = root.Q<Toggle>("vsync-toggle");

            language.choices = new List<string>();
            foreach (var (_, name) in Loc.Languages) language.choices.Add(name);
            language.RegisterValueChangedCallback(_ =>
            {
                if (language.index >= 0) Loc.SetLanguage(Loc.Languages[language.index].code);
                Refresh(); // the graphics choices' words in the new language
            });
            master.RegisterValueChangedCallback(e => UserSettings.SetMasterVolume(e.newValue));
            music.RegisterValueChangedCallback(e => UserSettings.SetMusicVolume(e.newValue));
            effects.RegisterValueChangedCallback(e => UserSettings.SetEffectsVolume(e.newValue));
            fullscreen.RegisterValueChangedCallback(e => UserSettings.SetFullscreen(e.newValue));
            resolution.RegisterValueChangedCallback(_ => { if (resolution.index >= 0 && resolution.index < resolutions.Count) UserSettings.SetResolution(resolutions[resolution.index]); });
            quality.RegisterValueChangedCallback(_ => { if (quality.index >= 0) UserSettings.SetQuality(quality.index); });
            msaa.RegisterValueChangedCallback(_ => { if (msaa.index >= 0) UserSettings.SetMsaa(UserSettings.MsaaSamples[msaa.index]); });
            renderScale.RegisterValueChangedCallback(_ => { if (renderScale.index >= 0) UserSettings.SetRenderScale(UserSettings.RenderScales[renderScale.index]); });
            fps.RegisterValueChangedCallback(_ => { if (fps.index >= 0) UserSettings.SetFrameRate(UserSettings.FrameRates[fps.index]); });
            vsync.RegisterValueChangedCallback(e => { UserSettings.SetVSync(e.newValue); Refresh(); });
            root.Q<Button>("settings-back-button").clicked += Close;
            Refresh();
        }

        public void Open()
        {
            Refresh();
            overlay.RemoveFromClassList("hidden");
        }

        public void Close()
        {
            if (!IsOpen) return;
            overlay.AddToClassList("hidden");
            Closed?.Invoke();
        }

        // The controls show the current settings (and the language's name after it changes)
        public void Refresh()
        {
            int i = Array.FindIndex(Loc.Languages, l => l.code == Loc.Current);
            if (i >= 0) language.SetValueWithoutNotify(language.choices[i]);
            master.SetValueWithoutNotify(UserSettings.MasterVolume);
            music.SetValueWithoutNotify(UserSettings.MusicVolume);
            effects.SetValueWithoutNotify(UserSettings.EffectsVolume);
            fullscreen.SetValueWithoutNotify(UserSettings.Fullscreen);
            vsync.SetValueWithoutNotify(UserSettings.VSync);

            resolutions = UserSettings.Resolutions();
            var own = UserSettings.CurrentResolution;
            if (!resolutions.Contains(own)) resolutions.Insert(0, own);
            Fill(resolution, resolutions.Select(r => $"{r.x} × {r.y}"), resolutions.IndexOf(own));

            Fill(quality, QualitySettings.names.Select(Loc.T), UserSettings.Quality);
            Fill(msaa, UserSettings.MsaaSamples.Select(s => s <= 1 ? Loc.T("Off") : $"{s}×"),
                 Array.IndexOf(UserSettings.MsaaSamples, UserSettings.Msaa));
            Fill(renderScale, UserSettings.RenderScales.Select(s => $"{Mathf.RoundToInt(s * 100f)}%"),
                 Nearest(UserSettings.RenderScales, UserSettings.RenderScale));
            Fill(fps, UserSettings.FrameRates.Select(f => f < 0 ? Loc.T("Unlimited") : Loc.F("{0} fps", f)),
                 Array.IndexOf(UserSettings.FrameRates, UserSettings.FrameRate));
            fps.SetEnabled(!UserSettings.VSync); // vsync keeps to the display instead
        }

        private static void Fill(DropdownField field, IEnumerable<string> names, int index)
        {
            field.choices = names.ToList();
            if (field.choices.Count > 0) field.SetValueWithoutNotify(field.choices[Mathf.Clamp(index, 0, field.choices.Count - 1)]);
        }

        private static int Nearest(float[] values, float v)
        {
            int best = 0;
            for (int i = 1; i < values.Length; i++) if (Mathf.Abs(values[i] - v) < Mathf.Abs(values[best] - v)) best = i;
            return best;
        }
    }
}
