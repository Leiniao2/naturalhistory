using UnityEngine;

namespace NaturalHistory.Core
{
    // The narrator's voice: a biological wonder (UI/WonderPanel) and a new period (UI/AgePanel).
    // Clips are Resources/Voice/<folder>/<language>/<id> (tools/narration/make_voice.py), else the
    // English one, else none. One line at a time; the music sinks while it speaks (MusicManager).
    public static class Narrator
    {
        private static AudioSource voice;

        public static bool Speaking => voice != null && voice.isPlaying;

        public static void Play(string folder, string id)
        {
            var clip = Resources.Load<AudioClip>($"Voice/{folder}/{Loc.Current}/{id}") ?? Resources.Load<AudioClip>($"Voice/{folder}/en/{id}");
            if (clip == null) { Stop(); return; }
            if (voice == null)
            {
                var go = new GameObject("Narrator");
                Object.DontDestroyOnLoad(go);
                voice = go.AddComponent<AudioSource>();
                voice.playOnAwake = false;
                voice.spatialBlend = 0f;
            }
            voice.clip = clip;
            voice.volume = UserSettings.EffectsVolume; // the master volume is the listener's (UserSettings)
            voice.Play();
        }

        public static void Stop()
        {
            if (voice != null) voice.Stop();
        }
    }
}
