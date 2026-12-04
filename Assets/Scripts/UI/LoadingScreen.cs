using System;
using System.Collections;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // Shown while a new world is made or a saved game is loaded (both take a few seconds): one of
    // the title screen's murals behind a dark veil, what is happening, and a species to read about
    // meanwhile (its painting, name, period and the start of its description). Run puts it up, lets
    // it be drawn, then does the work in steps that give the frame back now and then (so the window
    // stays responsive), then waits for Continue so the player can finish reading, and takes it down.
    // Below the species, a tip on how the game works (Tips), a new one every TipSeconds.
    // Keys: Enter or Space continues.
    public class LoadingScreen
    {
        // How the game works, a sentence each (translated in Localization/*.json)
        private static readonly string[] Tips =
        {
            "Only stationed animals heal: press Station and let it sit a turn out to recover part of its HP.",
            "Point at a foe you can attack to see the damage both sides can expect, and how the fight should end, before you strike.",
            "Animals more than ten times apart in size can't fight. When the bigger one comes onto the smaller one's tile, it takes the tile and the smaller animals there join its side.",
            "Groups of different sides never share a tile: to take a tile from a foe of your size, you have to fight for it.",
            "Reproducing needs an action, EP and a free tile next to the animal that suits it. Point at a greyed-out button to see what is missing.",
            "Each step in the Evolution Tree lists the Functions and Behaviors it needs. Get them for the species, then evolve where the new species can live.",
            "Moving into new tiles brings discoveries: each new kind of ground, plant or animal comes with a reward.",
            "Wild animals strike back at whoever attacked them, hunters go after their prey, and a strong wild animal may drive off a weak neighbour of yours.",
            "Hunters swallow their prey whole and heal by the HP it had left, unless spines, a shell or ink stop them.",
            "The climate keeps changing: rising seas, spreading deserts and ice can force your animals to move to another tile.",
            "Press U to see under the sea or the ground, and K for the sky.",
            "Enter takes you to the next animal awaiting orders, or ends the turn when none is left; Shift+Enter ends the turn at once. Tab picks the next animal on a tile.",
            "A species you have lost every group of can be revived from the Evolution Tree for EP.",
            "New wild animals only appear out of your sight, and fewer of them in the later periods.",
        };
        private const float TipSeconds = 8f;
        private int tipIndex = -1;
        private float tipShownAt;

        private readonly VisualElement overlay, art, portrait;
        private readonly Label title, speciesName, speciesMeta, speciesText, tipHead, tip;
        private readonly MonoBehaviour host;
        private readonly Button continueButton;
        private bool running, waiting;

        public bool IsOpen => !overlay.ClassListContains("hidden");
        public event Action Closed; // the map is on show again (messages held back meanwhile can go out)

        public LoadingScreen(VisualElement root, MonoBehaviour host)
        {
            this.host   = host;
            overlay     = root.Q("loading-overlay");
            art         = root.Q("loading-art");
            portrait    = root.Q("loading-portrait");
            title       = root.Q<Label>("loading-title");
            speciesName = root.Q<Label>("loading-species-name");
            speciesMeta = root.Q<Label>("loading-species-meta");
            speciesText = root.Q<Label>("loading-species-text");
            continueButton = root.Q<Button>("loading-continue");
            tipHead     = root.Q<Label>("loading-tip-head");
            tip         = root.Q<Label>("loading-tip");
            continueButton.clicked += () => waiting = false;
        }

        // Keys while it is up (GameMenus.Update has no other use for them then)
        public void HandleKeys()
        {
            if (!IsOpen) return;
            if (Time.unscaledTime - tipShownAt > TipSeconds) NextTip();
            if (!waiting) return;
            if ((Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.KeypadEnter) || Input.GetKeyDown(KeyCode.Space)))
                waiting = false;
        }

        // titleKey: e.g. "Creating the world…"; work runs once the screen is on display
        public void Run(string titleKey, Action work) => Run(titleKey, () => Once(work));

        // work in steps: each yield gives the frame back
        public void Run(string titleKey, Func<IEnumerator> work)
        {
            if (running) return;
            host.StartCoroutine(Show(titleKey, work));
        }

        private static IEnumerator Once(Action work) { work(); yield break; }

        private IEnumerator Show(string titleKey, Func<IEnumerator> work)
        {
            running = true;
            title.text = Loc.T(titleKey);
            var rng = new System.Random();
            var tex = MenuArt.Next()?.Load(); // dealt from the same deck as the title screen's
            art.style.backgroundImage = tex != null ? new StyleBackground(tex) : new StyleBackground(StyleKeyword.None);
            var shown = GameDataLoader.Species?.Where(s => !string.IsNullOrEmpty(s.model)).ToList();
            ShowSpecies(shown != null && shown.Count > 0 ? shown[rng.Next(shown.Count)] : null);
            tipIndex = rng.Next(Tips.Length) - 1;
            NextTip();
            continueButton.AddToClassList("hidden");
            overlay.RemoveFromClassList("hidden");
            overlay.BringToFront();
            // two frames, so the screen is really on display before the main thread is busy
            yield return null;
            yield return new WaitForEndOfFrame();
            yield return null;
            IEnumerator steps = null;
            while (true)
            {
                try
                {
                    steps ??= work();
                    if (!steps.MoveNext()) break;
                }
                catch (Exception e) { Debug.LogException(e); break; }
                yield return null;
            }
            yield return null; // the map's groups and territory settle in the frame after
            // ready: the player can read on, and goes in with Continue
            title.text = Loc.T("Ready");
            continueButton.RemoveFromClassList("hidden");
            waiting = true;
            while (waiting) yield return null;
            overlay.AddToClassList("hidden");
            Closed?.Invoke();
            running = false;
        }

        private void NextTip()
        {
            if (tip == null) return;
            tipIndex = (tipIndex + 1) % Tips.Length;
            if (tipHead != null) tipHead.text = Loc.T("Tip");
            tip.text = Loc.T(Tips[tipIndex]);
            tipShownAt = Time.unscaledTime;
        }

        private void ShowSpecies(SpeciesDefinition def)
        {
            if (def == null) { portrait.style.backgroundImage = new StyleBackground(StyleKeyword.None); return; }
            var painting = SpeciesPortraits.Painting(def);
            portrait.style.backgroundImage = painting != null ? Background.FromTexture2D(painting) : new StyleBackground(StyleKeyword.None);
            speciesName.text = Loc.T(def.commonName);
            var span = string.IsNullOrEmpty(def.lastAge) ? Loc.F("{0} – today", Loc.T(def.firstAge))
                     : def.firstAge == def.lastAge ? Loc.T(def.firstAge) : $"{Loc.T(def.firstAge)} – {Loc.T(def.lastAge)}";
            speciesMeta.text = $"{def.scientificName}  ·  {span}";
            var text = Loc.T(def.description ?? "");
            speciesText.text = text.Length > 320 ? text.Substring(0, 320).TrimEnd() + "…" : text;
        }
    }
}
