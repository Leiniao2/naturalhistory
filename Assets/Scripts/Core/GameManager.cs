using NaturalHistory.Data;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace NaturalHistory.Core
{
    public enum GameState { MainMenu, Setup, Playing, Paused, AgeTransition, GameOver }

    public class GameManager : MonoBehaviour
    {
        public static GameManager Instance { get; private set; }

        public GameState State { get; private set; }

        [SerializeField] private AgeManager ageManager;
        [SerializeField] private TurnManager turnManager;

        private void Awake()
        {
            if (Instance != null && Instance != this) { Destroy(gameObject); return; }
            Instance = this;
            DontDestroyOnLoad(gameObject);
        }

        private void Start()
        {
            GameDataLoader.Initialize();
            TransitionTo(GameState.MainMenu);

            // There is no main menu scene yet: when the game scene is opened directly, start
            // playing. Wait one frame so every Start() (listeners) has run.
            if (FindAnyObjectByType<World.HexGrid>() != null) StartCoroutine(BeginPlayNextFrame());
            else Started = true;
        }

        private System.Collections.IEnumerator BeginPlayNextFrame()
        {
            yield return null;
            BeginPlay();
            Started = true;
        }

        // The game opened straight into play has begun behind the title screen (the opening film waits for it)
        public bool Started { get; private set; }

        public void StartNewGame()
        {
            SceneManager.LoadScene("Game");
            TransitionTo(GameState.Setup);
        }

        public void BeginPlay()
        {
            ageManager.Initialize();
            turnManager.Initialize();
            TransitionTo(GameState.Playing);
        }

        public void TransitionTo(GameState next)
        {
            State = next;
            Debug.Log($"[GameManager] State → {next}");
        }

        public void PauseToggle()
        {
            if (State == GameState.Playing) TransitionTo(GameState.Paused);
            else if (State == GameState.Paused) TransitionTo(GameState.Playing);
        }

        public void QuitToMenu()
        {
            TransitionTo(GameState.MainMenu);
            SceneManager.LoadScene("MainMenu");
        }
    }
}
