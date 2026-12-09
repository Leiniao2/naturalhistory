using System.IO;
using NaturalHistory.Core;
using UnityEngine;
using UnityEngine.UIElements;
using UnityEngine.Video;

namespace NaturalHistory.UI
{
    // The opening cinematic (docs/intro-cinematic.md), played full screen over the title screen each
    // time the game starts. A click or any key skips straight to the title screen. The film is
    // StreamingAssets/Intro/intro.mp4 (made by tools/intro/make_intro.swift); without it the game
    // just opens on the title screen. The music waits until it is over (MusicManager.Hushed).
    public class IntroVideo
    {
        public const string FileName = "Intro/intro.mp4"; // under StreamingAssets
        private const float HintDelay = 1.5f;      // seconds before "click to skip" fades in
        private const float PrepareTimeout = 15f;  // a film that won't load is given up on (seconds of running frames)
        private const float FadeSeconds = 0.6f;    // into the title screen

        private readonly VisualElement screen;
        private readonly Label hint;
        private GameObject host;
        private VideoPlayer player;
        private RenderTexture frame;
        private float startedAt, closingAt = -1f;
        private float waited; // for the film to load, counting at most 0.1 s a frame: the map building behind it stalls the first frames for seconds

        public bool IsOpen => host != null;

        public event System.Action Finished;

        public IntroVideo(VisualElement root)
        {
            screen = new VisualElement { name = "intro-video", pickingMode = PickingMode.Position };
            var s = screen.style;
            s.position = Position.Absolute;
            s.left = s.top = s.right = s.bottom = 0;
            s.backgroundColor = Color.black;
            s.backgroundSize = new BackgroundSize(BackgroundSizeType.Contain);
            screen.RegisterCallback<PointerDownEvent>(e => { Skip(); e.StopPropagation(); });

            hint = new Label { pickingMode = PickingMode.Ignore };
            var h = hint.style;
            h.position = Position.Absolute;
            h.right = 36; h.bottom = 28;
            h.fontSize = 16;
            h.color = new Color(1f, 1f, 1f, 0.7f);
            h.opacity = 0f;
            screen.Add(hint);
            root.Add(screen); // last: over everything
            screen.style.display = DisplayStyle.None;
        }

        // Starts the film; false (and nothing shown) when there is none
        public bool Play()
        {
            string path = Path.Combine(Application.streamingAssetsPath, FileName);
            if (!File.Exists(path)) return false;

            host = new GameObject("IntroVideo");
            var audio = host.AddComponent<AudioSource>();
            audio.playOnAwake = false;
            player = host.AddComponent<VideoPlayer>();
            player.playOnAwake = false;
            player.source = VideoSource.Url;
            player.url = path;
            player.isLooping = false;
            player.skipOnDrop = true;
            player.renderMode = VideoRenderMode.RenderTexture;
            player.audioOutputMode = VideoAudioOutputMode.AudioSource; // through the listener, so at the master volume
            player.controlledAudioTrackCount = 1;
            player.EnableAudioTrack(0, true);
            player.SetTargetAudioSource(0, audio);
            player.prepareCompleted += OnPrepared;
            player.loopPointReached += _ => Skip();
            player.errorReceived += (_, message) => { Debug.LogWarning($"[IntroVideo] {message}"); Close(); };
            player.Prepare();

            hint.text = Loc.T("Click anywhere to skip");
            hint.style.opacity = 0f;
            screen.style.opacity = 1f;
            screen.style.backgroundImage = StyleKeyword.None;
            screen.style.display = DisplayStyle.Flex;
            screen.BringToFront();
            MusicManager.Hushed = true;
            startedAt = Time.unscaledTime;
            closingAt = -1f;
            waited = 0f;
            return true;
        }

        private void OnPrepared(VideoPlayer vp)
        {
            if (vp != player) return;
            frame = new RenderTexture((int)vp.width, (int)vp.height, 0) { name = "IntroVideoFrame" };
            vp.targetTexture = frame;
            screen.style.backgroundImage = Background.FromRenderTexture(frame);
            vp.Play();
            startedAt = Time.unscaledTime; // the skip hint counts from the first picture
        }

        // Called every frame by GameMenus while it is open
        public void Update()
        {
            if (!IsOpen) return;
            float t = Time.unscaledTime - startedAt;
            if (closingAt >= 0f)
            {
                float f = (Time.unscaledTime - closingAt) / FadeSeconds;
                screen.style.opacity = 1f - f;
                if (f >= 1f) Close();
                return;
            }
            if (Input.anyKeyDown) { Skip(); return; } // keys; the mouse is the PointerDown above
            if (!player.isPrepared && (waited += Mathf.Min(Time.unscaledDeltaTime, 0.1f)) > PrepareTimeout)
            { Debug.LogWarning($"[IntroVideo] The film didn't load: {player.url}"); Close(); return; }
            hint.style.opacity = Mathf.Clamp01((t - HintDelay) / 0.8f);
            screen.MarkDirtyRepaint(); // the render texture's new frame
        }

        // Fades out into the title screen
        public void Skip()
        {
            if (!IsOpen || closingAt >= 0f) return;
            closingAt = Time.unscaledTime;
            player.Pause();
            MusicManager.Hushed = false; // the theme fades in under the fade-out
        }

        private void Close()
        {
            if (!IsOpen) return;
            Object.Destroy(host);
            host = null;
            player = null;
            if (frame != null) { frame.Release(); Object.Destroy(frame); frame = null; }
            screen.style.backgroundImage = StyleKeyword.None;
            screen.style.display = DisplayStyle.None;
            MusicManager.Hushed = false;
            Finished?.Invoke();
        }
    }
}
