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
    public class MusicManager : MonoBehaviour
    {
        private const float FadeSeconds = 4f;
        private const float GapMin = 15f, GapMax = 40f;     // silence between tracks
        private const float TensionCooldown = 300f;         // seconds of real time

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
            null, // Cretaceous   (not downloaded yet)
            null, // Paleogene
            null, // Neogene
            null, // Quaternary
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

            if (fade < 1f) fade = Mathf.MoveTowards(fade, 1f, Time.unscaledDeltaTime / FadeSeconds);
            float v = UserSettings.MusicVolume;
            a.volume = v * fade;
            b.volume = v * (1f - fade);
            if (fade >= 1f && b.isPlaying) b.Stop();

            // The track ended: a short silence, then the next one in this period
            if (era >= 0 && !a.isPlaying && !b.isPlaying && gap == null && Application.isFocused)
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
            Play(Role.Explore);
        }

        private void OnCombat(string message, World.HexCell cell)
        {
            if (era < 0 || role == Role.Tension) return;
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
        private void Play(Role r)
        {
            var clip = Resources.Load<AudioClip>("Music/" + Tracks[era][(int)r]);
            if (clip == null) { Debug.LogWarning($"[MusicManager] Missing Resources/Music/{Tracks[era][(int)r]}"); return; }
            if (gap != null) { StopCoroutine(gap); gap = null; }
            role = r;
            (a, b) = (b, a);              // the old track becomes b and fades out
            fade = b.isPlaying ? 0f : 1f; // nothing playing: start at full volume straight away
            a.clip = clip;
            a.Play();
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
