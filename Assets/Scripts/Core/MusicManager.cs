using System.Collections;
using UnityEngine;

namespace NaturalHistory.Core
{
    // Plays the era music (Resources/Music/NN_Era_Title, see docs/music-suno.md). Each period has
    // three tracks: Explore (the calm default), Flourish (fuller) and Tension (fights). In a period
    // it alternates Explore and Flourish with a short silence between tracks; a fight the human
    // player is in (Combat.Reported) brings in the Tension track, at most once per TensionCooldown.
    // A new period crossfades to its Explore track. Periods without music yet use the latest
    // earlier one that has it. Plays at UserSettings.MusicVolume; created on its own at start-up.
    // Like Civilization, the title screen has a theme (ThemeTrack, looping) that carries on through
    // the new-game setup and the loading screen (Title, set by GameMenus); only when the player goes
    // into the map does it give way, crossfading slowly into the period's music. Music always
    // fades in, never starts at full volume.
    public class MusicManager : MonoBehaviour
    {
        private const float FadeSeconds = 4f;
        private const float GapMin = 15f, GapMax = 40f;     // silence between tracks
        private const float TensionCooldown = 300f;         // seconds of real time
        private const float EnterFadeSeconds = 8f;          // title theme into the period's music

        // The title theme: for now the first period's calm track (a game starting in the
        // Ediacaran just plays on into it); a theme of its own can replace it (docs/music-suno.md)
        private const string ThemeTrack = "01_Ediacaran_QuietSeafloor";

        // The title screen, the new-game setup or the loading screen is up (GameMenus): the theme
        // plays and the period's music waits
        public static bool Title { get; set; } = true;

        // The opening cinematic is playing (IntroVideo): silent, the theme starts after it
        public static bool Hushed { get; set; }
        // Turned down to DuckedShare of its volume while the narrator speaks (Core/Narrator)
        private const float DuckedShare = 0.3f;

        private enum Role { Explore, Flourish, Tension }

        // Track names per period (GeologicalAge order), Explore / Flourish / Tension; null = none yet
        private static readonly string[][] Tracks =
        {
            new[] { "01_Ediacaran_QuietSeafloor", "01_Ediacaran_GardenOfFronds", "01_Ediacaran_FirstBurrows" },
            new[] { "02_Cambrian_ExplosionOfForms", "02_Cambrian_BurgessReef", "02_Cambrian_Anomalocaris" },
            new[] { "03_Ordovician_ShallowSeas", "03_Ordovician_NautiloidKingdom", "03_Ordovician_GreatGlaciation" },
            new[] { "04_Silurian_GreenShoreline", "04_Silurian_JawedFish", "04_Silurian_SeaScorpions" },
            new[] { "05_Devonian_AgeOfFishes", "05_Devonian_FirstForests", "05_Devonian_Dunkleosteus" },
            new[] { "06_Carboniferous_CoalSwamp", "06_Carboniferous_GiantDragonflies", "06_Carboniferous_RainforestCollapse" },
            new[] { "07_Permian_RedPangaea", "07_Permian_SynapsidDynasty", "07_Permian_TheGreatDying" },
            new[] { "08_Triassic_Recovery", "08_Triassic_RiseOfTheArchosaurs", "08_Triassic_RauisuchianStalk" },
            new[] { "09_Jurassic_FernPlains", "09_Jurassic_SauropodHerds", "09_Jurassic_Allosaurus" },
            new[] { "10_Cretaceous_FloweringWorld", "10_Cretaceous_TyrantKings", "10_Cretaceous_TheImpact" },
            new[] { "11_Paleogene_AfterTheFire", "11_Paleogene_GreenhouseJungle", "11_Paleogene_TerrorBirds" },
            new[] { "12_Neogene_OpenGrasslands", "12_Neogene_GreatMigrations", "12_Neogene_Sabretooth" },
            new[] { "13_Quaternary_IceAgeSteppe", "13_Quaternary_MammothSteppe", "13_Quaternary_LastGlacial" },
        };

        public static MusicManager Instance { get; private set; }

        private AudioSource a, b;          // b fades in while a fades out, then they swap
        private float fade = 1f;           // a's share of the volume during a crossfade (1 = a only)
        private int era = -1;              // the period whose music is playing (after the fallback)
        private Role role;
        private bool nextIsFlourish;
        private float lastTension = -TensionCooldown;
        private Coroutine gap;
        private bool subscribedAge;
        private bool theme;                // the title theme is playing
        private float fadeSeconds = FadeSeconds;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Create()
        {
            if (Instance != null) return;
            var go = new GameObject("MusicManager");
            DontDestroyOnLoad(go);
            go.AddComponent<MusicManager>();
        }

        private void Awake()
        {
            Instance = this;
            a = NewSource();
            b = NewSource();
        }

        private AudioSource NewSource()
        {
            var s = gameObject.AddComponent<AudioSource>();
            s.playOnAwake = false;
            s.loop = false;
            s.spatialBlend = 0f;
            s.volume = 0f;
            return s;
        }

        private void OnEnable()  => World.Combat.Reported += OnCombat;

        private void OnDisable()
        {
            World.Combat.Reported -= OnCombat;
            if (subscribedAge && AgeManager.Instance != null) AgeManager.Instance.TimeChanged -= OnTimeChanged;
            subscribedAge = false;
        }

        private void OnDestroy() { if (Instance == this) Instance = null; }

        private void Update()
        {
            // AgeManager lives in the game scene: hook it whenever one appears (new game, reload)
            if (!subscribedAge && AgeManager.Instance != null)
            {
                AgeManager.Instance.TimeChanged += OnTimeChanged;
                subscribedAge = true;
                OnTimeChanged();
            }
            else if (subscribedAge && AgeManager.Instance == null) { subscribedAge = false; }

            if (Hushed && theme) { a.Stop(); b.Stop(); theme = false; } // started before the film: again, faded in, after it
            if (Title && !theme && !Hushed) PlayTheme();
            else if (!Title && theme) EnterGame();

            if (fade < 1f) fade = Mathf.MoveTowards(fade, 1f, Time.unscaledDeltaTime / fadeSeconds);
            float v = Hushed ? 0f : UserSettings.MusicVolume * (Narrator.Speaking ? DuckedShare : 1f);
            a.volume = v * fade;
            b.volume = v * (1f - fade);
            if (fade >= 1f && b.isPlaying) b.Stop();

            // The track ended: a short silence, then the next one in this period
            if (!theme && era >= 0 && !a.isPlaying && !b.isPlaying && gap == null && Application.isFocused)
                gap = StartCoroutine(NextAfterGap());
        }

        private void OnTimeChanged()
        {
            var ages = AgeManager.Instance;
            if (ages == null || ages.CurrentTurn <= 0) return;
            int e = WithMusic((int)ages.CurrentAge);
            if (e < 0 || e == era) return;
            era = e;
            nextIsFlourish = true;
            if (!theme) Play(Role.Explore); // under the title theme it waits for the map (EnterGame)
        }

        private void PlayTheme()
        {
            theme = true; // even when the track is missing, so it isn't looked for every frame
            var clip = Resources.Load<AudioClip>("Music/" + ThemeTrack);
            if (clip == null) { Debug.LogWarning($"[MusicManager] Missing Resources/Music/{ThemeTrack}"); return; }
            if (gap != null) { StopCoroutine(gap); gap = null; }
            if (a.isPlaying && a.clip == clip) { a.loop = true; return; } // already on (back to the title from a game in the Ediacaran)
            Crossfade(clip, FadeSeconds);
            a.loop = true;
        }

        // Into the map: the theme gives way to the period's Explore track, slowly; a game in the
        // period whose track the theme is just plays on into it
        private void EnterGame()
        {
            theme = false;
            a.loop = false;
            if (era < 0) { if (a.isPlaying) Crossfade(null, EnterFadeSeconds); return; }
            role = Role.Explore;
            if (a.isPlaying && a.clip != null && a.clip.name == Tracks[era][(int)Role.Explore]) return;
            Play(Role.Explore, EnterFadeSeconds);
        }

        private void OnCombat(string message, World.HexCell cell)
        {
            if (era < 0 || theme || role == Role.Tension) return;
            if (Time.unscaledTime - lastTension < TensionCooldown) return;
            lastTension = Time.unscaledTime;
            Play(Role.Tension);
        }

        private IEnumerator NextAfterGap()
        {
            yield return new WaitForSecondsRealtime(Random.Range(GapMin, GapMax));
            gap = null;
            if (a.isPlaying || b.isPlaying) yield break;   // something else started meanwhile
            Play(nextIsFlourish ? Role.Flourish : Role.Explore);
            nextIsFlourish = !nextIsFlourish;
        }

        // Crossfades from whatever is playing to this period's track for the role
        private void Play(Role r, float seconds = FadeSeconds)
        {
            var clip = Resources.Load<AudioClip>("Music/" + Tracks[era][(int)r]);
            if (clip == null) { Debug.LogWarning($"[MusicManager] Missing Resources/Music/{Tracks[era][(int)r]}"); return; }
            if (gap != null) { StopCoroutine(gap); gap = null; }
            role = r;
            Crossfade(clip, seconds);
        }

        // The old track becomes b and fades out while the new one (none: silence) fades in from nothing
        private void Crossfade(AudioClip clip, float seconds)
        {
            (a, b) = (b, a);
            b.loop = false;
            fade = 0f;
            fadeSeconds = seconds;
            a.Stop();
            a.clip = clip;
            a.loop = false;
            a.volume = 0f;
            if (clip != null) a.Play();
        }

        // The period itself if it has music, otherwise the latest earlier one that does
        private static int WithMusic(int age)
        {
            for (int i = Mathf.Min(age, Tracks.Length - 1); i >= 0; i--)
                if (Tracks[i] != null) return i;
            return -1;
        }
    }
}
