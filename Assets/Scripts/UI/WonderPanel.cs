using System.Collections.Generic;
using NaturalHistory.Core;
using NaturalHistory.Progression;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // The screen for a biological wonder the human brings about (Progression/Victory), in the
    // manner of a new period: the wonder's painting fills the screen and slowly draws closer, its
    // name, description, effect (World/WonderRewards) and progress toward Living Wonders rise
    // beneath it, and a narrator reads it out while the music sinks (MusicManager.Ducked).
    //   painting: Resources/UI/Wonders/<wonder id> (made in Google Flow)
    //   narration: Resources/Voice/Wonders/<language>/<wonder id>, else the English one, else none
    // Several at once come one after another; Continue (or Enter / Esc) moves on.
    public class WonderPanel
    {
        private const float PictureFade = 1.6f, TextDelay = 1.0f, TextFade = 1.2f, VoiceDelay = 0.8f;
        private const float DriftSeconds = 20f, DriftScale = 0.07f; // the slow push in on the painting

        private readonly VisualElement overlay, picture, band;
        private readonly Label kind, title, text, effect, progress;
        private readonly Queue<WonderDefinition> queue = new();
        private AudioSource voice;
        private float shownAt;
        private bool voiceStarted;
        private WonderDefinition current;

        public bool IsOpen => overlay.style.display == DisplayStyle.Flex;

        public WonderPanel(VisualElement root)
        {
            overlay = new VisualElement { name = "wonder-overlay", pickingMode = PickingMode.Position };
            overlay.style.position = Position.Absolute;
            overlay.style.left = overlay.style.right = overlay.style.top = overlay.style.bottom = 0;
            overlay.style.backgroundColor = Color.black;
            overlay.style.overflow = Overflow.Hidden;
            overlay.style.display = DisplayStyle.None;

            picture = new VisualElement { pickingMode = PickingMode.Ignore };
            picture.style.position = Position.Absolute;
            picture.style.left = picture.style.right = picture.style.top = picture.style.bottom = 0;
            picture.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Cover);
            overlay.Add(picture);

            // A dark band at the foot, so the words read over any painting
            band = new VisualElement { pickingMode = PickingMode.Ignore };
            band.style.position = Position.Absolute;
            band.style.left = band.style.right = band.style.bottom = 0;
            band.style.paddingTop = 36; band.style.paddingBottom = 36;
            band.style.paddingLeft = new Length(12, LengthUnit.Percent); band.style.paddingRight = new Length(12, LengthUnit.Percent);
            band.style.backgroundColor = new Color(0f, 0f, 0f, 0.72f);
            band.style.alignItems = Align.Center;
            overlay.Add(band);

            kind     = Line(band, 17, new Color(0.89f, 0.77f, 0.50f), 2f);
            title    = Line(band, 46, new Color(0.95f, 0.84f, 0.51f), 1f, bold: true);
            text     = Line(band, 19, new Color(0.92f, 0.90f, 0.85f));
            effect   = Line(band, 18, new Color(0.62f, 0.88f, 0.62f));
            progress = Line(band, 16, new Color(0.80f, 0.78f, 0.72f));
            text.style.marginTop = 10; effect.style.marginTop = 12; progress.style.marginTop = 8;

            var ok = new Button(Next) { text = Loc.T("Continue") };
            ok.AddToClassList("menu-button");
            ok.style.marginTop = 18;
            ok.style.minWidth = 180;
            band.Add(ok);
            Loc.Changed += () => ok.text = Loc.T("Continue");

            root.Add(overlay);
            Victory.WonderReached += OnWonder;
        }

        public void Dispose()
        {
            Victory.WonderReached -= OnWonder;
            StopVoice();
        }

        private static Label Line(VisualElement parent, int size, Color color, float spacing = 0f, bool bold = false)
        {
            var l = new Label { pickingMode = PickingMode.Ignore };
            l.style.fontSize = size;
            l.style.color = color;
            l.style.whiteSpace = WhiteSpace.Normal;
            l.style.unityTextAlign = TextAnchor.MiddleCenter;
            l.style.letterSpacing = spacing;
            l.style.maxWidth = 1100;
            if (bold) l.style.unityFontStyleAndWeight = FontStyle.Bold;
            parent.Add(l);
            return l;
        }

        private void OnWonder(Players.Player player, WonderDefinition w)
        {
            if (player == null || !player.IsHuman || TurnManager.Restoring) return;
            queue.Enqueue(w);
            if (!IsOpen) Next();
        }

        // The next wonder, or close when there are no more
        public void Next()
        {
            StopVoice();
            if (queue.Count == 0)
            {
                overlay.style.display = DisplayStyle.None;
                current = null;
                return;
            }
            current = queue.Dequeue();
            var human = Players.PlayerManager.Instance?.Human;
            var pic = Resources.Load<Texture2D>("UI/Wonders/" + current.id);
            picture.style.backgroundImage = pic != null ? Background.FromTexture2D(pic) : new StyleBackground(StyleKeyword.None);
            kind.text  = Loc.T("Biological wonder").ToUpperInvariant();
            title.text = Loc.T(current.name);
            text.text  = Loc.T(current.description);
            var gives  = World.WonderRewards.Text(current, human);
            effect.text = string.IsNullOrEmpty(gives) ? "" : Loc.F("Effect: {0}", gives);
            effect.style.display = string.IsNullOrEmpty(gives) ? DisplayStyle.None : DisplayStyle.Flex;
            int n = Victory.Instance != null && human != null ? Victory.Instance.WonderCount(human) : 0;
            progress.text = Loc.F("{0} of {1} for Living Wonders", n, Victory.WondersToWin);

            shownAt = Time.unscaledTime;
            voiceStarted = false;
            overlay.style.display = DisplayStyle.Flex;
            overlay.BringToFront();
            Animate();
        }

        // Each frame while open (GameMenus.Update): the fades, the drift, the voice, the keys
        public void Update()
        {
            if (!IsOpen || current == null) return;
            Animate();
            if (!voiceStarted && Time.unscaledTime - shownAt >= VoiceDelay) { voiceStarted = true; PlayVoice(current.id); }
            MusicManager.Ducked = voice != null && voice.isPlaying;
            if (Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.KeypadEnter) || Input.GetKeyDown(KeyCode.Escape)) Next();
        }

        private void Animate()
        {
            float t = Time.unscaledTime - shownAt;
            picture.style.opacity = Mathf.SmoothStep(0f, 1f, t / PictureFade);
            float s = 1f + DriftScale * Mathf.Clamp01(t / DriftSeconds);
            picture.style.scale = new Scale(new Vector3(s, s, 1f));
            band.style.opacity = Mathf.SmoothStep(0f, 1f, (t - TextDelay) / TextFade);
        }

        private void PlayVoice(string id)
        {
            var clip = Resources.Load<AudioClip>($"Voice/Wonders/{Loc.Current}/{id}") ?? Resources.Load<AudioClip>($"Voice/Wonders/en/{id}");
            if (clip == null) return;
            if (voice == null)
            {
                var go = new GameObject("WonderVoice");
                Object.DontDestroyOnLoad(go);
                voice = go.AddComponent<AudioSource>();
                voice.playOnAwake = false;
                voice.spatialBlend = 0f;
            }
            voice.clip = clip;
            voice.volume = UserSettings.EffectsVolume; // the master volume is the listener's (UserSettings)
            voice.Play();
        }

        private void StopVoice()
        {
            if (voice != null) voice.Stop();
            MusicManager.Ducked = false;
        }
    }
}
