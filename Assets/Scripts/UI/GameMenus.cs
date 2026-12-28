using NaturalHistory.Climate;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Players;
using NaturalHistory.Progression;
using NaturalHistory.Save;
using NaturalHistory.World;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // In-game UI Toolkit menus: HUD buttons, pause menu (Esc), save/load slots and the
    // Functions / Behaviors tree panels, the selected animal's card, the Evolution Tree (ZoologyPanel) and the Encyclopedia. Layout: Resources/UI/GameMenus.uxml, styles: GameMenusStyle.uss.
    public class GameMenus : MonoBehaviour
    {
        private UIDocument document;
        private VisualElement root, pauseOverlay, slotsOverlay, slotList;
        private Label epLabel, slotsTitle, toastText;
        private VisualElement toast;
        private VisualElement slotNew;   // saving: a name for a new save, and its Save button
        private TextField slotNewName;
        private Button slotNewSave;
        private TreePanel treePanel;
        private AgePanel agePanel;
        private ClimateHud climateHud;
        private PlayersPanel playersPanel;
        private AdminPanel adminPanel;
        private UnitPanel unitPanel;
        private AttackPreview attackPreview;
        private ClimateNotice climateNotice;
        private UnitCycle unitCycle;
        private AnimalPanel animalPanel;
        private NewGameOptions newGameOptions;
        private ZoologyPanel zoologyPanel;
        private EncyclopediaPanel encyclopedia;
        private LoadingScreen loading;
        private DiscoveryPanel discoveryPanel;
        private WonderPanel wonderPanel;
        private VictoryPanel victoryPanel;
        private SettingsPanel settings;
        private bool settingsFromPause; // reopen the pause menu when Settings closes
        private MiniMap miniMap;
        private MainMenu mainMenu;
        private IntroVideo intro;
        private TurnLogPanel turnLog;
        private bool slotsAreForSaving;
        private bool turnEnded;          // the turn just begun follows End Turn, not a load
        private int autosaveFrame = -1;  // frame to autosave on, once the new turn has settled
        // The messages on show (each until its time is up), newest last: a new one joins them rather
        // than replacing them, so one from an order isn't lost under the next turn's (ShowToast)
        private readonly System.Collections.Generic.List<(string text, float until)> toasts = new();
        private const int MaxToasts = 4;

        private CellSelector cellSelector;
        private CameraController cameraController;

        private static ProgressionManager Progression => ProgressionManager.Instance;

        // Like PlayerBall: spawn in any scene with a map, so Game.unity doesn't need editing.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<GameMenus>() != null) return;

            // Panel settings come from an asset made in the editor (Editor/PanelSettingsAsset), copied so
            // the fonts set below don't change it: only that carries the ICU data text shaping needs,
            // and without it a build draws no text at all. The object starts inactive so the
            // UIDocument is fully configured before it enables.
            var asset = Resources.Load<PanelSettings>("UI/NHPanelSettings");
            if (asset == null) Debug.LogError("[GameMenus] Missing Resources/UI/NHPanelSettings: menu text won't show in builds");
            var panelSettings = asset != null ? Instantiate(asset) : ScriptableObject.CreateInstance<PanelSettings>();
            panelSettings.themeStyleSheet     = Resources.Load<ThemeStyleSheet>("UI/NHRuntimeTheme");
            panelSettings.scaleMode           = PanelScaleMode.ScaleWithScreenSize;
            panelSettings.referenceResolution = new Vector2Int(1920, 1080);
            panelSettings.match               = 0.5f;
            LocalizedUI.ApplyFonts(panelSettings);

            var go = new GameObject("GameMenus");
            go.SetActive(false);
            var doc = go.AddComponent<UIDocument>();
            doc.panelSettings   = panelSettings;
            doc.visualTreeAsset = Resources.Load<VisualTreeAsset>("UI/GameMenus");
            go.AddComponent<GameMenus>();
            go.SetActive(true);
        }

        private void Awake() => document = GetComponent<UIDocument>();

        private void Start()
        {
            // GameManager normally does this, but it isn't in Game.unity yet
            if (GameDataLoader.Genes == null) GameDataLoader.Initialize();

            root = document.rootVisualElement;
            root.styleSheets.Add(Resources.Load<StyleSheet>("UI/GameMenusStyle"));
            // Form controls (Controls.uss): on the panel's top element too, where Unity puts a
            // dropdown's open list, outside this root
            var controls = Resources.Load<StyleSheet>("UI/Controls");
            if (controls != null)
            {
                root.styleSheets.Add(controls);
                if (root.panel != null) root.panel.visualTree.styleSheets.Add(controls);
                else root.RegisterCallback<AttachToPanelEvent>(e => e.destinationPanel.visualTree.styleSheets.Add(controls));
            }
            root.pickingMode = PickingMode.Ignore;
            gameObject.AddComponent<PinyinInput>().Init(root); // Chinese in the text boxes (the system's input methods give the Mac player no keys)
            gameObject.AddComponent<TextFit>().Init(root); // no text spills out of its box: it wraps and the box grows
            LocalizedUI.Register(root); // before the panels fill in their own text

            epLabel      = root.Q<Label>("ep-label");
            pauseOverlay = root.Q("pause-overlay");
            slotsOverlay = root.Q("slots-overlay");
            slotList     = root.Q("slot-list");
            slotsTitle   = root.Q<Label>("slots-title");
            slotNew      = root.Q("slot-new");
            slotNewName  = root.Q<TextField>("slot-new-name");
            slotNewSave  = root.Q<Button>("slot-new-save");
            toast        = root.Q("toast");
            toastText    = root.Q<Label>("toast-text");
            var toastOk  = root.Q<Button>("toast-ok");
            toastOk.text = Loc.T("OK");
            toastOk.clicked += () => { toasts.Clear(); RefreshToast(); }; // dismisses them all at once
            treePanel    = new TreePanel(root);
            agePanel     = new AgePanel(root);
            climateHud   = new ClimateHud(root);
            playersPanel = new PlayersPanel(root);
            turnLog      = new TurnLogPanel(root, () => mainMenu != null && mainMenu.InGame,
                                            cell => { if (cameraController != null && cell != null) cameraController.CenterOn(cell.transform.position); });
            adminPanel   = new AdminPanel(root);
            unitPanel    = new UnitPanel(root);
            attackPreview = new AttackPreview(root);
            // over a redraw within a period the notice goes on the screen covering it, else in a toast
            climateNotice = new ClimateNotice(m =>
                                              {
                                                  turnLog.Note(string.IsNullOrEmpty(climateNotice.Picture) ? null : Resources.Load<Texture2D>("UI/Changes/" + climateNotice.Picture));
                                                  if (loading.Covering) { turnLog.Add(m); loading.Describe(m, climateNotice.Picture); } else Notify(m, 8f);
                                              },
                                              () => loading != null && loading.IsOpen && !loading.Covering);
            unitCycle    = new UnitCycle(root);
            animalPanel  = new AnimalPanel(root);
            newGameOptions = new NewGameOptions(root);
            zoologyPanel = new ZoologyPanel(root);
            loading      = new LoadingScreen(root, this);
            loading.Closed += () => { foreach (var m in heldToasts) ShowToast(m); heldToasts.Clear(); };
            // the stall of a redraw within a period happens under the loading screen (never while a
            // game loads or is made, or behind the title screen: the map is then redrawn at once)
            HexGrid.CoverRedraw = work => mainMenu != null && mainMenu.InGame && !mainMenu.IsOpen && !loading.IsOpen &&
                                          loading.Cover("The land is changing…", work);
            // a new period: its redraw over many frames behind the loading screen, under the period's
            // title, while the narrator speaks it (AgePanel, behind the screen)
            HexGrid.NewPeriodScreen = (age, steps) => mainMenu != null && mainMenu.InGame && !mainMenu.IsOpen && !loading.IsOpen &&
                loading.RunPeriod(age, Loc.F("A new period begins: the {0}", Loc.T(GameDataLoader.GetAge(age.ToString())?.displayName ?? age.ToString())), steps);
            discoveryPanel = new DiscoveryPanel(root);
            wonderPanel = new WonderPanel(root);
            // after a load or a new world, no card before the map is up and built
            discoveryPanel.Hold = wonderPanel.Hold = () => loading.IsOpen || (intro != null && intro.IsOpen) || mainMenu.IsOpen
                                                         || HexGrid.Instance == null || !HexGrid.Instance.IsGenerated;
            victoryPanel = new VictoryPanel(root);
            root.Q<Button>("victory-button").clicked += () => { bool open = victoryPanel.IsOpen; CloseSidePanels(); if (!open) victoryPanel.Open(); };
            TurnWait.Init(root, this);
            encyclopedia = new EncyclopediaPanel(root);
            miniMap      = new MiniMap(root);
            mainMenu     = new MainMenu(root);
            settings     = new SettingsPanel(root);
            settings.Closed += () => { if (settingsFromPause) pauseOverlay.RemoveFromClassList("hidden"); settingsFromPause = false; };
            CameraController.IsPointerOverUI = PointerOverUI;
            MovePathView.MapCovered = () => AnyModalOpen() || PointerOverUI(); // no map hover tips through the panels
            unitPanel.OpenTree   += tree => { CloseSidePanels(); treePanel.Open(tree); };
            unitPanel.OpenEvolve += copy => { CloseSidePanels(); zoologyPanel.Open(copy); };
            unitPanel.Message    += Notify;
            zoologyPanel.Message += Notify;
            zoologyPanel.OpenEncyclopedia += id => { CloseSidePanels(); encyclopedia.Open(id); };
            encyclopedia.InGame          = () => mainMenu.InGame;
            encyclopedia.OpenTree         += id => { CloseSidePanels(); zoologyPanel.Open(start: id); };
            encyclopedia.OpenTraits       += (id, functions) =>
            {
                EvolutionManager.Instance?.Focus(id); // the trees show this species
                ToggleTree(functions ? Progression?.Morphology : Progression?.Ethology);
            };
            NaturalEvents.Announced += OnPhenomenon;
            Combat.Reported += OnPhenomenon;
            Territory.TerritoryManager.Reported += OnPhenomenon;
            World.Bioworks.Reported += OnPhenomenon;
            NaturalHistory.Progression.Victory.WonderReached += OnWonder;
            NaturalHistory.Progression.Victory.Won += OnWon;
            // the title screen goes first, so the new period's panel can show over the new game
            playersPanel.Loading = work => { ClearHeld(); loading.Run("Creating the world…", work); }; // (the last game's held messages and cards aren't this one's)
            playersPanel.NewGameStarting += () => { mainMenu.InGame = true; mainMenu.Hide(); };
            playersPanel.NewGameStarted += () => { RequestAutosave(); SetPauseOpen(false); ShowToast(Loc.T("New game started")); };
            playersPanel.SetupClosed    += BackToMenu;
            newGameOptions.Changed      += playersPanel.OnOptionsChanged;

            root.Q<Button>("morphology-button").clicked += () => ToggleTree(Progression?.Morphology);
            root.Q<Button>("ethology-button").clicked   += () => ToggleTree(Progression?.Ethology);
            // the three trees' buttons in their colours, glowing while there is something to do there
            ThemedButtons.Apply(root.Q<Button>("morphology-button"), ThemedButtons.Theme.Functions, () => ThemedButtons.TraitsReady(Progression?.Morphology));
            ThemedButtons.Apply(root.Q<Button>("ethology-button"), ThemedButtons.Theme.Behaviors, () => ThemedButtons.TraitsReady(Progression?.Ethology));
            ThemedButtons.Apply(root.Q<Button>("zoology-button"), ThemedButtons.Theme.Evolution, () => ThemedButtons.EvolutionReady(ThemedButtons.HumanCopies), UiIcons.Tree);
            root.Q<Button>("zoology-button").clicked    += ToggleZoology;
            layerButtons = new[]
            {
                (root.Q<Button>("sky-button"),     MapLayer.Sky),
                (root.Q<Button>("surface-button"), MapLayer.Surface),
                (root.Q<Button>("under-button"),   MapLayer.Under),
            };
            foreach (var (button, layer) in layerButtons) button.clicked += () => UnderView.Set(layer);
            UnderView.Changed   += OnUnderViewChanged;
            OnUnderViewChanged();
            root.Q<Button>("menu-button").clicked       += () => SetPauseOpen(true);
            root.Q<Button>("resume-button").clicked     += () => SetPauseOpen(false);
            root.Q<Button>("encyclopedia-button").clicked += () => { SetPauseOpen(false); encyclopedia.Open(); };
            root.Q<Button>("new-game-button").clicked   += OpenNewGame;
            root.Q<Button>("save-button").clicked       += () => OpenSlots(saving: true);
            root.Q<Button>("load-button").clicked       += () => OpenSlots(saving: false);
            root.Q<Button>("quit-button").clicked       += Quit;
            root.Q<Button>("settings-button").clicked   += () => { settingsFromPause = true; pauseOverlay.AddToClassList("hidden"); settings.Open(); };
            root.Q<Button>("main-menu-button").clicked  += () => { SetPauseOpen(false); mainMenu.Show(); };
            // The title screen: the same choices as the pause menu
            // Continue: back to the game being played (left for the title screen from the pause menu), else the latest save
            mainMenu.Continue.clicked     += () => { if (mainMenu.InGame) mainMenu.Hide(); else if (SaveSystem.Latest() is { } latest) LoadFrom(latest); };
            mainMenu.NewGame.clicked      += () => playersPanel.OpenSetup();
            mainMenu.LoadGame.clicked     += () => OpenSlots(saving: false);
            mainMenu.Encyclopedia.clicked += () => encyclopedia.Open();
            mainMenu.Quit.clicked         += Quit;
            mainMenu.Settings.clicked     += () => { settingsFromPause = false; settings.Open(); };
            root.Q<Button>("slots-back-button").clicked += CloseSlots;
            root.Q<Button>("slots-folder-button").clicked += SaveSystem.OpenFolder;
            slotNewSave.clicked += () => SaveTo(slotNewName.value);
            slotNewName.RegisterValueChangedCallback(_ => RefreshNewSave());
            slotNewName.RegisterCallback<KeyDownEvent>(e =>
            {
                if (e.keyCode is KeyCode.Return or KeyCode.KeypadEnter) SaveTo(slotNewName.value);
            }, TrickleDown.TrickleDown);
            root.Q<Button>("age-button").clicked        += ToggleAges;
            Loc.Changed += OnLanguageChanged;

            cellSelector     = FindAnyObjectByType<CellSelector>();
            cameraController = FindAnyObjectByType<CameraController>();

            if (Progression != null) Progression.Changed += OnProgressionChanged;
            if (Progression != null) Progression.Earned += Notify;
            if (EvolutionManager.Instance != null) EvolutionManager.Instance.Changed += OnProgressionChanged;
            if (ClimateSystem.Instance != null) ClimateSystem.Instance.Updated += OnClimateUpdated;
            if (AgeManager.Instance != null) AgeManager.Instance.OnAgeTransition += OnAgeTransition;
            if (TurnManager.Instance != null)
            {
                TurnManager.Instance.OnTurnEnd   += OnTurnEnd;
                TurnManager.Instance.OnTurnBegin += OnTurnBegin;
            }
            if (PlayerManager.Instance != null)
            {
                PlayerManager.Instance.PlayersChanged  += playersPanel.RefreshBar;
                PlayerManager.Instance.AnimalActivated += OnAnimalActivated;
            }
            playersPanel.RefreshBar();
            OnProgressionChanged();
            OnClimateUpdated();
            mainMenu.Show(); // the game opens on the title screen
            intro = new IntroVideo(root) { Ready = () => GameManager.Instance == null || GameManager.Instance.Started };
            intro.Play();    // the opening cinematic over it, skipped with a click or a key (it waits for the game behind it to begin)
        }

        // ---------- Autosave ----------

        // The game is saved to the autosave at the start of every turn and of a new game. Loading a
        // save restarts its turn too, but isn't saved over the autosave (it may be older).
        private void OnTurnEnd(int turn) => turnEnded = true;

        private void OnTurnBegin(int turn)
        {
            if (turnEnded) RequestAutosave();
            turnEnded = false;
        }

        // A couple of frames later, once everything reacting to the new turn (territory, births,
        // the clock) has run; never for the game set up behind the title screen at launch
        private void RequestAutosave() => autosaveFrame = Time.frameCount + 2;

        private void UpdateAutosave()
        {
            if (autosaveFrame < 0 || Time.frameCount < autosaveFrame) return;
            autosaveFrame = -1;
            if (!mainMenu.InGame || mainMenu.IsOpen) return;
            if (!SaveSystem.Autosave()) ShowToast(Loc.T("Autosave failed (see Console)"));
        }

        // Back out of New Game or Load Game: to the title screen if it is up, else the pause menu
        private void BackToMenu()
        {
            if (!mainMenu.IsOpen) pauseOverlay.RemoveFromClassList("hidden");
        }

        private void OnPhenomenon(string message, HexCell cell) => Notify(message);

        // A biological wonder brought about (Progression/Victory): yours, or a rival's
        private void OnWonder(NaturalHistory.Players.Player player, NaturalHistory.Progression.WonderDefinition wonder)
        {
            int n = NaturalHistory.Progression.Victory.Instance != null ? NaturalHistory.Progression.Victory.Instance.WonderCount(player) : 0;
            if (player.IsHuman) return; // its own screen (WonderPanel)
            Notify(Loc.F("{0} has brought about a biological wonder: {1} ({2} of {3})", Loc.T(player.Name), Loc.T(wonder.name), n, NaturalHistory.Progression.Victory.WondersToWin), 6f);
        }

        // Someone has won: said once; the game can go on
        private void OnWon(NaturalHistory.Players.Player player, NaturalHistory.Progression.VictoryKind kind)
        {
            var how = NaturalHistory.Progression.Victory.Name(kind);
            Notify(player.IsHuman ? Loc.F("Victory! You have won by {0}. You can play on.", how)
                                  : Loc.F("{0} has won by {1}. You can play on.", Loc.T(player.Name), how), 15f);
        }

        // The layer switch over the minimap: sky, surface, underground; the one shown is lit
        private (Button button, MapLayer layer)[] layerButtons;
        private void OnUnderViewChanged()
        {
            foreach (var (button, layer) in layerButtons)
            {
                button.text = Loc.T(layer switch { MapLayer.Sky => "Sky", MapLayer.Under => "Underground", _ => "Surface" });
                button.EnableInClassList("selected", layer == UnderView.Layer);
                button.SetEnabled(layer == MapLayer.Under || (layer == MapLayer.Surface ? UnderView.SurfaceViewOpen : UnderView.SkyViewOpen)); // under only before the Silurian, no sky before the Triassic (a period sooner with borrowdale_tracks / kupferschiefer)
            }
        }

        // ---------- Language ----------

        // Everything showing text is filled in again in the new language
        private void OnLanguageChanged()
        {
            LocalizedUI.ApplyFonts(document.panelSettings);
            LocalizedUI.Apply();
            settings.Refresh();
            playersPanel.OnOptionsChanged(); // the New Game screen, if open
            newGameOptions.Refresh();
            OnUnderViewChanged();
            playersPanel.RefreshBar();
            turnLog.Refresh();
            OnProgressionChanged();
            OnClimateUpdated();
            if (IsOpen(slotsOverlay)) OpenSlots(slotsAreForSaving);
        }

        private void OnDestroy()
        {
            discoveryPanel?.Dispose();
            wonderPanel?.Dispose();
            victoryPanel?.Dispose();
            UnderView.Changed -= OnUnderViewChanged;
            Loc.Changed -= OnLanguageChanged;
            miniMap?.Dispose();
            mainMenu?.Dispose();
            CameraController.IsPointerOverUI = null;
            MovePathView.MapCovered = null;
            HexGrid.CoverRedraw = null;
            NaturalEvents.Announced -= OnPhenomenon;
            Combat.Reported -= OnPhenomenon;
            Territory.TerritoryManager.Reported -= OnPhenomenon;
            World.Bioworks.Reported -= OnPhenomenon;
            NaturalHistory.Progression.Victory.WonderReached -= OnWonder;
            NaturalHistory.Progression.Victory.Won -= OnWon;
            if (Progression != null) Progression.Changed -= OnProgressionChanged;
            if (Progression != null) Progression.Earned -= Notify;
            turnLog?.Dispose();
            if (EvolutionManager.Instance != null) EvolutionManager.Instance.Changed -= OnProgressionChanged;
            if (ClimateSystem.Instance != null) ClimateSystem.Instance.Updated -= OnClimateUpdated;
            if (AgeManager.Instance != null) AgeManager.Instance.OnAgeTransition -= OnAgeTransition;
            if (TurnManager.Instance != null)
            {
                TurnManager.Instance.OnTurnEnd   -= OnTurnEnd;
                TurnManager.Instance.OnTurnBegin -= OnTurnBegin;
            }
            if (PlayerManager.Instance != null)
            {
                PlayerManager.Instance.PlayersChanged  -= playersPanel.RefreshBar;
                PlayerManager.Instance.AnimalActivated -= OnAnimalActivated;
            }
        }

        private void OnAnimalActivated(Player player, IconicAnimalDefinition animal)
        {
            if (!player.IsHuman) return;
            turnLog.NoteIconic(player, animal);
            var bonus = animal.bonusEvolutionPoints > 0 ? Loc.F(" (+{0} EP)", animal.bonusEvolutionPoints) : "";
            Notify(Loc.F("{0}: {1} appears{2}", Loc.T(player.Name), Loc.T(animal.name), bonus));
        }

        // Fires after every turn (date → climate) and after loading
        private void OnClimateUpdated()
        {
            climateHud.Refresh();
            adminPanel.Refresh();
            if (agePanel.IsOpen) agePanel.Refresh();
        }

        private void OnAgeTransition(GeologicalAge from, GeologicalAge to)
        {
            if (mainMenu.IsOpen) return; // the game behind the title screen setting itself up
            treePanel.Close();
            zoologyPanel.Close();
            encyclopedia.Close();
            playersPanel.CloseFaction();
            victoryPanel?.Close();
            agePanel.Open(newAge: true);
        }

        private void ToggleAges()
        {
            if (agePanel.IsOpen) { agePanel.Close(); return; }
            treePanel.Close();
            zoologyPanel.Close();
            encyclopedia.Close();
            playersPanel.CloseFaction();
            victoryPanel?.Close();
            agePanel.Open();
        }

        // A text box (a search, a save name) has the keyboard
        private bool Typing() =>
            root.panel?.focusController?.focusedElement is VisualElement v && (v is TextField || v.GetFirstAncestorOfType<TextField>() != null);

        private void Update()
        {
            if (root == null) return;

            // the title theme until the player is on the map (MusicManager)
            MusicManager.Title = (loading.IsOpen && !loading.Covering) || !mainMenu.InGame;
            if (intro != null && intro.IsOpen) { intro.Update(); mainMenu.Update(); UpdateMapInput(); return; }
            if (loading.IsOpen) { loading.HandleKeys(); if (loading.Covering) climateNotice.Update(); return; } // browsing species / Continue while it is up
            wonderPanel.Release();    // cards held back while the map was loading
            discoveryPanel.Release();
            if (wonderPanel.IsOpen) { wonderPanel.Update(); UpdateMapInput(); return; } // a wonder's screen has the keys
            if (Input.GetKeyDown(KeyCode.Escape) && !PinyinInput.TookEscape) HandleEscape(); // (not when it dropped a pinyin spelling)
            if (Input.GetKeyDown(KeyCode.BackQuote) && !Typing()) adminPanel.Toggle();
            if (Input.GetKeyDown(KeyCode.U) && !AnyModalOpen()) UnderView.Toggle();    // the layer under sea level
            if (Input.GetKeyDown(KeyCode.K) && !AnyModalOpen()) UnderView.ToggleSky(); // the sky layer
            if (Input.GetKeyDown(KeyCode.Tab) && !AnyModalOpen()) SpeciesColonies.Instance?.CycleFocus(); // the selected tile's next animal
            if ((Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.KeypadEnter)) && !AnyModalOpen())
                ClimateHud.EndTurn(Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift));
            climateHud.RefreshTile();
            unitPanel.Update();
            attackPreview.Update();
            climateNotice.Update();
            HookTakeovers();
            turnLog.Hook();
            unitCycle.Update(AnyModalOpen());
            animalPanel.Update();
            miniMap.Update();
            TurnWait.Update();
            if (discoveryPanel.IsOpen && (Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.KeypadEnter))) discoveryPanel.Next();
            mainMenu.Update();
            UpdateAutosave();
            if (toasts.RemoveAll(t => Time.unscaledTime > t.until) > 0) RefreshToast();
            UpdateMapInput();
        }

        // Esc closes the top-most panel, or opens the pause menu if nothing is open
        private void HandleEscape()
        {
            if (unitPanel != null && unitPanel.CullOpen) { unitPanel.CloseCull(); return; }
            if (discoveryPanel != null && discoveryPanel.IsOpen) discoveryPanel.Next();
            else if (settings.IsOpen) settings.Close();
            else if (IsOpen(slotsOverlay))  CloseSlots();
            else if (playersPanel.SetupOpen) { playersPanel.CloseSetup(); BackToMenu(); }
            else if (playersPanel.FactionOpen) playersPanel.CloseFaction();
            else if (victoryPanel.IsOpen) victoryPanel.Close();
            else if (encyclopedia.IsOpen) encyclopedia.Close();
            else if (zoologyPanel.IsOpen) zoologyPanel.Close();
            else if (treePanel.IsOpen) treePanel.Close();
            else if (agePanel.IsOpen)  agePanel.Close();
            else if (mainMenu.IsOpen) { } // the title screen stays until a game is started or loaded
            else SetPauseOpen(!IsOpen(pauseOverlay));
        }

        // Keep map clicks / camera input from happening through the UI. Only switched while no
        // mouse button is held so an in-progress camera drag isn't cut off.
        private void UpdateMapInput()
        {
            if (Input.GetMouseButton(0) || Input.GetMouseButton(1) || Input.GetMouseButton(2)) return;

            bool modal = AnyModalOpen();
            bool mapInput = !modal && !PointerOverUI() && !TurnWait.Busy; // nothing to pick while the others play
            if (cellSelector != null)     cellSelector.enabled     = mapInput;
            if (cameraController != null) cameraController.enabled = !modal; // keep edge/WASD panning near the HUD
        }

        private bool AnyModalOpen() => (intro != null && intro.IsOpen) || (loading != null && loading.IsOpen) || (unitPanel != null && unitPanel.CullOpen) || (discoveryPanel != null && discoveryPanel.IsOpen) || (wonderPanel != null && wonderPanel.IsOpen) || mainMenu.IsOpen || settings.IsOpen || IsOpen(pauseOverlay) || IsOpen(slotsOverlay) || treePanel.IsOpen || agePanel.IsOpen || zoologyPanel.IsOpen || encyclopedia.IsOpen
                                       || playersPanel.FactionOpen || playersPanel.SetupOpen || (victoryPanel != null && victoryPanel.IsOpen);

        private bool PointerOverUI()
        {
            var panel = root.panel;
            if (panel == null) return false;
            var mouse = Input.mousePosition;
            var panelPos = RuntimePanelUtils.ScreenToPanel(panel, new Vector2(mouse.x, Screen.height - mouse.y));
            return panel.Pick(panelPos) != null;
        }

        private void OnProgressionChanged()
        {
            if (epLabel != null && Progression != null) // what the next turn brings after the animals' upkeep
                epLabel.text = Loc.F("EP {0} ({1})", Progression.EvolutionPoints, Progression.NetIncome >= 0 ? "+" + Progression.NetIncome : "−" + -Progression.NetIncome);
            if (treePanel != null && treePanel.IsOpen) treePanel.Refresh();
            if (zoologyPanel != null && zoologyPanel.IsOpen) zoologyPanel.Refresh();
        }

        // ---------- Trees ----------

        // Panels that replace each other in the middle of the screen
        private void CloseSidePanels()
        {
            treePanel.Close();
            agePanel.Close();
            zoologyPanel.Close();
            encyclopedia.Close();
            playersPanel.CloseFaction();
            victoryPanel?.Close();
        }

        private void ToggleZoology()
        {
            if (zoologyPanel.IsOpen) { zoologyPanel.Close(); return; }
            CloseSidePanels();
            zoologyPanel.Open();
        }

        private void ToggleTree(ProgressionTree tree)
        {
            if (tree == null) return;
            zoologyPanel.Close();
            encyclopedia.Close();
            agePanel.Close();
            playersPanel.CloseFaction();
            victoryPanel?.Close();
            if (treePanel.IsOpen && treePanel.CurrentTree == tree) treePanel.Close();
            else treePanel.Open(tree);
        }

        // ---------- Pause menu ----------

        private void SetPauseOpen(bool open)
        {
            if (open) CloseSidePanels();
            pauseOverlay.EnableInClassList("hidden", !open);
            if (!open) { slotsOverlay.AddToClassList("hidden"); playersPanel.CloseSetup(); }
        }

        private void OpenNewGame()
        {
            pauseOverlay.AddToClassList("hidden");
            playersPanel.OpenSetup();
        }

        private void Quit()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }

        // ---------- Save / load ----------

        private void OpenSlots(bool saving)
        {
            slotsAreForSaving = saving;
            slotsTitle.text = Loc.T(saving ? "Save Game" : "Load Game");
            slotNew.EnableInClassList("hidden", !saving);
            if (saving) slotNewName.SetValueWithoutNotify(SaveSystem.SuggestedName());
            RebuildSlots();
            pauseOverlay.AddToClassList("hidden");
            slotsOverlay.RemoveFromClassList("hidden");
            if (saving) slotNewName.schedule.Execute(() => { slotNewName.Focus(); slotNewName.SelectAll(); });
        }

        private void CloseSlots()
        {
            if (!IsOpen(slotsOverlay)) return;
            slotsOverlay.AddToClassList("hidden");
            BackToMenu();
        }

        // The Save button says Overwrite when a save of that name is already there
        private void RefreshNewSave()
        {
            var name = slotNewName.value;
            bool taken = SaveSystem.Exists(SaveSystem.Clean(name));
            slotNewSave.text = Loc.T(taken ? "Overwrite" : "Save");
            slotNewSave.SetEnabled(!string.IsNullOrWhiteSpace(name));
            foreach (var row in slotList.Children())
                row.EnableInClassList("current", taken && row.userData as string == SaveSystem.Clean(name));
        }

        // Every save in the Saves folder, newest first. Saving: click one to take its name, or
        // Overwrite it; the game's own autosaves can't be saved over by hand
        private void RebuildSlots()
        {
            slotList.Clear();
            var saves = SaveSystem.List();
            foreach (var entry in saves)
            {
                if (slotsAreForSaving && entry.IsAuto) continue;
                var row  = new VisualElement { userData = entry.File }.WithClass("slot-row");

                var info = new VisualElement().WithClass("slot-info");
                info.Add(new Label(entry.IsAuto ? Loc.T("Autosave") + (entry.Data is { turn: > 0 } ? "  ·  " + Loc.F("Turn {0}", entry.Data.turn) : "") : DisplayName(entry.File))
                    .WithClass("slot-name"));
                // the second line is only when it was saved; why it can't be loaded, if so, on hover
                info.Add(new Label(entry.SavedAt.ToString("yyyy-MM-dd HH:mm")) { tooltip = Problem(entry) }.WithClass("slot-detail"));
                row.Add(info);

                var file = entry.File;
                if (slotsAreForSaving)
                {
                    row.RegisterCallback<ClickEvent>(_ => { slotNewName.value = file; });
                    row.Add(new Button(() => SaveTo(file)) { text = Loc.T("Overwrite") }.WithClass("slot-button"));
                }
                else if (entry.Data != null && SaveSystem.MissingPacks(entry.Data).Count == 0)
                    row.Add(new Button(() => LoadFrom(file)) { text = Loc.T("Load") }.WithClass("slot-button"));
                row.Add(new Button(() => { SaveSystem.Delete(file); RebuildSlots(); }) { text = Loc.T("Delete") }
                    .WithClass("slot-button").WithClass("danger"));
                slotList.Add(row);
            }
            if (slotList.childCount == 0)
                slotList.Add(new Label(Loc.T(slotsAreForSaving ? "No saved games yet" : "No saved games")).WithClass("slot-detail"));
            if (slotsAreForSaving) RefreshNewSave();
        }

        // Why a save can't be loaded ("" if it can): unreadable, or played with a DLC this game doesn't have
        private static string Problem(SaveEntry entry)
        {
            if (entry.Data == null) return Loc.T("Unreadable");
            var missing = SaveSystem.MissingPacks(entry.Data);
            return missing.Count > 0 ? Loc.F("Needs DLC: {0}", string.Join(", ", missing.ConvertAll(id => Loc.T(ContentPacks.NameOf(id))))) : "";
        }

        // A save's name as shown: each " - " part of a suggested name ("Gondwana Realm - Ediacaran -
        // Turn 12", made in whatever language was set then) in the current language where it is a
        // known English text, such as a faction's name; names the player typed are left as they are
        private static string DisplayName(string file) =>
            string.Join(" - ", System.Array.ConvertAll(file.Split(new[] { " - " }, System.StringSplitOptions.None), Loc.T));

        private void SaveTo(string name)
        {
            if (string.IsNullOrWhiteSpace(name)) return;
            var file = SaveSystem.Save(name);
            ShowToast(file != null ? Loc.F("Saved \"{0}\"", file) : Loc.T("Save failed (see Console)"));
            if (file != null) SetPauseOpen(false);
            else RebuildSlots();
        }

        private void LoadFrom(string file)
        {
            ClearHeld(); // the game being left's held messages and cards aren't the loaded one's
            loading.Run("Loading the game…", () => LoadNow(file));
        }

        // Forgets the messages, discovery and item cards and wonders still waiting to be shown
        private void ClearHeld()
        {
            heldToasts.Clear();
            discoveryPanel?.Clear();
            wonderPanel?.Clear();
        }

        private System.Collections.IEnumerator LoadNow(string file)
        {
            bool fromTitle = mainMenu.IsOpen;
            mainMenu.Hide(); // first, like a new game
            bool ok = false;
            var steps = SaveSystem.LoadSteps(file, r => ok = r);
            while (steps.MoveNext()) yield return steps.Current;
            if (ok) ClearHeld(); // and whatever the left game queued while the save was put back
            if (!ok && fromTitle) mainMenu.Show();
            ShowToast(!ok ? Loc.T("Load failed (see Console)") : Loc.F("Loaded \"{0}\"", file));
            if (ok) { mainMenu.InGame = true; SetPauseOpen(false); }
        }

        // Messages that came while the loading screen was up, shown once it closes
        private readonly System.Collections.Generic.List<string> heldToasts = new();

        // A much bigger animal took a tile and the small ones there went over to its side (SpeciesColonies.TakeOver)
        private SpeciesColonies takeoverSource;
        private void HookTakeovers()
        {
            var colonies = SpeciesColonies.Instance;
            if (colonies == null || colonies == takeoverSource) return;
            if (takeoverSource != null) takeoverSource.TakenOver -= OnTakenOver;
            takeoverSource = colonies;
            colonies.TakenOver += OnTakenOver;
        }

        private void OnTakenOver(ColonyGroup big, ColonyGroup small, Player was)
        {
            string B = Loc.T(big.Definition.commonName), S = Loc.T(small.Definition.commonName);
            if (big.Owner != null && big.Owner.IsHuman)
            {
                turnLog.Note(small.Definition, big.Cell);
                Notify(Loc.F("Your {0} took the tile: the {1} there are yours now", B, S));
            }
            else if (was != null && was.IsHuman)
            {
                turnLog.Note(big.Definition, big.Cell);
                Notify(Loc.F("A {0} took the tile of your {1}: they are no longer yours", B, S));
            }
        }

        // A hint about the game: on the toast, and kept in the turn log (with the picture noted for it, TurnLogPanel.Note)
        private void Notify(string message) => Notify(message, 2.5f);

        private void Notify(string message, float seconds)
        {
            turnLog.Add(message);
            ShowToast(message, seconds);
        }

        private void ShowToast(string message) => ShowToast(message, 2.5f);

        private void ShowToast(string message, float seconds)
        {
            if (loading != null && loading.IsOpen) { heldToasts.Add(message); return; } // not over the loading screen

            if (string.IsNullOrEmpty(message)) return;
            // long ones stay up long enough to read
            if (message.Length > 70 || message.Contains('\n')) seconds = Mathf.Max(seconds, Mathf.Min(12f, 2.5f + message.Length * 0.05f));
            toasts.Add((message, Time.unscaledTime + seconds));
            while (toasts.Count > MaxToasts) toasts.RemoveAt(0);
            RefreshToast();
        }

        // The messages on show, one under another, with OK to dismiss them; several or long ones in
        // a wider box, as tall as they need, still above the selected animal's panel
        private void RefreshToast()
        {
            if (toasts.Count == 0) { toast.AddToClassList("hidden"); return; }
            toastText.text = string.Join("\n", System.Linq.Enumerable.Select(toasts, t => t.text));
            toast.EnableInClassList("toast-long", toastText.text.Length > 70 || toasts.Count > 1 || toastText.text.Contains('\n'));
            toast.RemoveFromClassList("hidden");
        }

        private static bool IsOpen(VisualElement overlay) => !overlay.ClassListContains("hidden");
    }
}
