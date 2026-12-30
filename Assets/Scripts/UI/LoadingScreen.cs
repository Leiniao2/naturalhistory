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
    // Cover: the same screen over a redraw of the map within a period (HexGrid.CoverRedraw), with
    // what changed under the title (ClimateNotice), fading out by itself once it has been read.
    // A new period (RunPeriod): the narrator's line for it in full under the title, as it is spoken
    // (Resources/Data/period_narration.json, from tools/narration/make_period_text.py).
    public class LoadingScreen
    {
        // How the game works, a sentence each (translated in Localization/*.json). Keep these in step
        // with the rules: when a rule a tip states changes, change the tip (and its translations) too.
        internal static readonly string[] Tips =
        {
            "Animals heal by resting: press Station and let the animal sit a turn out to recover part of its HP.",
            "Point at a foe you can attack to see the damage both sides can expect, and how the fight should end, before you strike.",
            "Animals more than ten times apart in size can't fight, unless the smaller is prey the bigger can swallow, or the attacker is a swarm, blood feeder or parasite. When the bigger one comes into the smaller one's layer of a tile, it takes it and the smaller animals there join its side.",
            "Groups of different sides never share a layer of a tile: to take one from a foe of your size, you have to fight for it. Below or above them is another matter.",
            "Reproducing needs an action, EP and a free tile next to the animal that suits it, and then it can't reproduce again for three turns. Point at a greyed-out button to see what is missing.",
            "Each species in the Evolution Tree lists what it needs: Functions and Behaviors of the species it comes from, its period, EP, and a tile on or next to your animal where it can live.",
            "Moving your animals brings discoveries: a new kind of ground, a notable plant or animal, or a rival that comes into their sight brings a reward.",
            "Wild animals strike back at whoever attacked them, hunters go after their prey, and a strong wild animal may drive off a weak neighbour of yours.",
            "Hunters swallow prey they can take whole and heal by the HP it had left, unless a shell or rolling up stops them; prey too big for them is fought like any other animal.",
            "An animal with an ink cloud slips away to a free neighbouring tile when attacked, once a turn, and the tile it left goes dark until the end of the next turn.",
            "Parasites never eat their hosts: they take a share of the host's HP, and the host can't strike back at them.",
            "The climate keeps changing: rising seas, spreading deserts and ice can force your animals to move to another tile.",
            "Press U to see under the sea or the ground, and K for the sky.",
            "Enter takes you to the next animal awaiting orders, or ends the turn when none is left; Shift+Enter ends the turn at once. Tab picks the next animal on a tile.",
            "A species you have lost every group of, or a key species of the tree whose first period is over, can be brought back from the Evolution Tree with Reappear, for EP, on or near one of your habitat centers.",
            "The buttons with gold lettering in the unit panel are the animal's own actions: each can be used once a turn, for an action or, for some, its attack. Point at one to see what it does.",
            "Some animals can build a reef, mound, nest, web, pond or other biowork in the range of one of your habitat centers, and the group is used up in it. Most works bring you EP, hold territory and shelter or heal your animals on them.",
            "Fliers, burrowers and air-breathers are in one layer at a time: Rise and Sink switch it, for an action, and only into a layer of the tile no foe holds.",
            "New wild animals turn up out of your sight and off every player's territory, and each new period brings a burst of them.",
            "A group heals a tenth of its HP a turn when stationed, more in the range of one of your habitat centers (the more plant species grow there, the more), and faster on one of your bioworks.",
            "A group with no food on its tile or next to it loses a quarter of its HP each turn instead of healing, and can starve to death.",
            "Grazers and other plant eaters find food where their habitat grows; hunters need their prey on the tile or next to it.",
            "Omnivores get by on either plants of their habitat or their listed prey, so they go hungry less often than pure hunters.",
            "Scavengers need other animals on their tile or next to it: they live off what the others leave.",
            "A hunter only eats what its prey list names: open its card in the Encyclopedia to see the whole food web.",
            "A hunter only takes prey it can manage: fish up to half its length, mammals up to one and a half times, most other prey up to its own. Pack hunting, venom and webs reach further, and corals and other animals fixed in place are grazed whatever their size.",
            "Parasites need a host on their tile or next to it, or they go hungry.",
            "Groups with no food within reach come up first when the turn begins, so you can move them to food.",
            "Ground an animal isn't made for costs it HP at the end of each turn it ends there, and half as much for each such tile it only passes through.",
            "Ice, desert and tundra are the harshest ground for animals that don't live there.",
            "Freshwater animals suffer in the sea, and sea animals in fresh water.",
            "Fliers up in the sky pass over any ground without harm.",
            "Mountains are out of reach for all but mountain animals and fliers up in the sky; walkers can't enter water, and swimmers can't go on land.",
            "Each tile has niches, and a niche holds one group: herbivores, carnivores, scavengers and microbes can share a land tile.",
            "In the sea, plankton, filter feeders, predators and seabed animals each have their own niche on a tile.",
            "From the Cretaceous, where flowering plants grow, land tiles gain a niche for pollinators.",
            "From the Jurassic, where large seaweeds grow, sea tiles gain a niche for grazers.",
            "Animals that live on mountains stay on the slopes, in the surface layer: only fliers rise into the sky.",
            "Each tile you move costs an action. An attack needs an action left when you arrive next to the foe.",
            "A group attacks at most once a turn, and attacking uses up the rest of its actions.",
            "Click a tile beyond this turn's reach to give a longer order: the group goes as far as it can now and carries on along the way at the start of each turn.",
            "A gold marker on a long path shows where each turn's move will end.",
            "A group under a long order doesn't come up for orders; give it a new order to change its course.",
            "Sessile and drifting life mostly acts once a turn, walkers and swimmers twice, soaring fliers three times; fast animals get one more and slow ones one fewer. The unit panel shows how many actions an animal has.",
            "Damage grows with the attacker's attack over the defender's defense, and with the attacker's size over the defender's.",
            "A defender that survives strikes back, by its own defense over your attack and its size over yours.",
            "The biggest foreign group in the attacker's layer of a tile defends first; the next only once it is wiped out.",
            "Wiping out a foreign group earns EP, more for a stronger one.",
            "A group at 0 HP is wiped out.",
            "Species of later periods are stronger: attack, defense and HP grow by a fifth for each period after the Ediacaran.",
            "An evolved species is always at least a tenth stronger than the one it evolved from, so evolving never weakens you.",
            "Venom poisons what it hits: when the turn ends the victim loses a fifth of its maximum HP, once. Poisoned again before then, it is still the one loss.",
            "Insulin, a blood feeder's bite and foul defences such as a bombardier beetle's spray or a blister beetle's blood keep an animal from healing next turn.",
            "A stunned or held group has only half its actions next turn.",
            "Special actions have attack types and animals have defense types: hover over their icons on the unit panel to see what works against what.",
            "Acid eats lime shells, a blow shatters glassy armour, heat cooks chitin, and echoes and electric sense find prey in ink.",
            "Shelled, rolled-up and puffed-up animals can't be swallowed whole; a crushing bite swallows them all the same. Spines and a shark's placoid scales double an animal's counterattacks.",
            "Orb-weavers, anglerfish and antlions wait for their food: prey that walks onto their tile or next to it is eaten there.",
            "Three kinds of mimicry: masquerade hides an animal as a twig or a stone; a Batesian mimic only looks poisonous, yet hunters that have learnt warning colours leave it alone; Müllerian mimics share one warning pattern, so hunters learn it faster.",
            "Teeth, talons, tusks and clubs give an animal's attacks a type: a shearing bite does half against chitin or a shell, a blow of blunt force half again against shells and glass.",
            "Herds and schools with a friend next to them can't be singled out and swallowed whole.",
            "An ambusher that hasn't yet moved or acted this turn strikes for 25% more damage, unless the target is vigilant; a camouflaged animal ambushes too.",
            "Animals that can regenerate heal twice as fast.",
            "An animal that can shed a limb survives one killing blow with 1 HP.",
            "Echolocation and electroreception see a tile further and find camouflaged animals; a burrow gives no protection against electroreception.",
            "Camouflage hides an animal from its enemies in its own habitats; a burrower dives into its burrow and the attack misses, once a turn.",
            "Dormancy and blubber help an animal through hunger: it loses less HP, or none, with no food.",
            "Prolific breeders can reproduce every two turns.",
            "Swarms and blood feeders can attack animals of any bigger size.",
            "Special actions don't kill: they leave a foe at 1 HP at least. The lunge feed and the bubble net are the exceptions, swallowing small prey whole.",
            "Wild animals and computer players use special actions too, when the moment suits them.",
            "Functions and Behaviors aren't bought: a species gains each one by living through the moment it is for, such as gills from getting away in water or armour from living through a bigger animal's attack.",
            "Point at a Function or Behavior to see its task and how far your species has got with it.",
            "A moment a species can't have, such as prey for a grazer, gives way to another, and a place it never reaches is dropped.",
            "A newly evolved species starts its tasks from nothing, and keeps its ancestor's Functions and Behaviors, except any its new body can't have.",
            "Each Function and Behavior helps your groups of that species: healing, less damage, cheaper breeding, cheaper evolving, more EP and more.",
            "Wild animals have their species' Functions and Behaviors too: an item any player acquires for a species goes to every group of it on the map, though the wild never acquires items itself.",
            "Some abilities need a Function or Behavior before your groups can use them; wild animals always have theirs.",
            "Each species has its own Functions and Behaviors trees, but Evolution Points are shared by all your species.",
            "To evolve, a group must stand on or next to a tile the new species can live on, and the new species' period must have begun.",
            "Evolving changes only that one group, for good; your other groups of the species stay as they are.",
            "Once one of your groups has evolved into a species, your other groups of its ancestor can't take the same step, but they can evolve into others.",
            "What one player evolves never stops another from evolving the same species.",
            "The young and a group that has just evolved can't act until the next turn.",
            "Evolving costs EP, and prices grow with the periods; reproducing costs EP by how strong the animal is, at about the same share of your income in every period.",
            "The Evolution Tree's first tab has a tile for each major group of the classification: click one to open the tree at its first species, then click a species to open its branch.",
            "The Back button at the top left of the Evolution Tree takes you to the page you were on before.",
            "The first species of each major group, and a few landmark animals such as Dickinsonia and Hallucigenia, are key species: once their first period is over, you can bring them back with Reappear even if you never had them.",
            "The Encyclopedia, in the pause menu and the Evolution Tree, has every species of the game, with its period, diet, size, habitats and food web.",
            "Each habitat center earns EP every turn, more for every different landform in its range (sea, deep sea, lake, plain, hills, rivers, caves, reefs, volcanoes...), and holds its tile and the six around it in its own layer only.",
            "Pick where to found a habitat center: varied land earns it more EP, and many plant species heal your animals faster in its range.",
            "Bioworks can only be built in the range of one of your habitat centers, and the tiles they hold join that center's range, with their landforms and plants. Wild animals don't build.",
            "No animal goes hungry or suffers from unsuited ground on a habitat center's tile, whoever's it is, though swimmers still need water and walkers land.",
            "Found center settles a group down into a new habitat center: the group is gone, and the center earns EP every turn.",
            "A new habitat center must be more than three tiles from every other one in the same layer, anyone's; a burrow's center can lie right under a surface one.",
            "Your last animal can't settle down into a habitat center.",
            "A rival's animal that reaches one of your habitat centers in the center's own layer takes it over, and may raze it that turn instead, unless it is a cradle. Guard them.",
            "Your first habitat center is your cradle: a rival who holds it has conquered you until you take it back.",
            "Four ways to win: evolve Homo sapiens, hold every rival's cradle, bring about ten biological wonders, or explore every tile in every layer.",
            "Eight coral reefs of yours side by side, each with a coral group of yours on it, make the Great Barrier Reef, one of the biological wonders.",
            "Five groups of fireflies that flash in sync, on tiles side by side, make the Great Smoky Mountains Fireflies; ten biological wonders win the game.",
            "Each biological wonder also gives its own reward for the rest of the game; the list of players shows what each one gives.",
            "What you have explored stays explored from one period to the next.",
            "A player can hold 12 species at once in the Ediacaran, and one more for each period after it: 24 in the Quaternary.",
            "At your species limit, a group you would take over scatters instead of joining you.",
            "The computer players race you to every way of winning.",
            "Click one of your habitat centers to see the EP it brings and where they come from.",
            "Each layer has a territory of its own: a group claims only its own tile, in the layer it lives in. Habitat centers hold the tiles around them in their own layer, bioworks you build their tile and the six around it in their builder's layer; wild animals keep out of your territory, rivals don't.",
            "Territory follows your animals: tiles that no animal, center or biowork of yours holds any more fall back to unclaimed.",
            "Cull removes a group for good and gives back the EP reproducing it would cost.",
            "Discoveries only come from moving: what is already in sight when a game begins brings nothing.",
            "A discovery may bring EP, a free Function or Behavior, healing, a new group, young raised for free, an extra action for every group, or the chance to reproduce again at once.",
            "The first wild group you ever meet brings a first-encounter card and a reward; so do the first animal of each rival player and each of their habitat centers you find.",
            "Each of your groups sees its tile and two rings round it, more for big animals and fliers, and all your territory is in sight. The surface and the sky share one sight, the layer under sea level has its own.",
            "Tiles you have seen but can't see now are dimmed, and their animals are hidden.",
            "Keen eyes, echolocation and electroreception let an animal see a tile further.",
            "Now and then a natural event strikes: tornadoes, sandstorms, blizzards, floods, eruptions, tsunamis, earthquakes.",
            "A natural event wipes out every group on the tile it strikes hardest, and takes half the maximum HP of the others it hits, three quarters in the layer it hits hardest.",
            "Storms hit fliers in the sky hardest, tsunamis what lives in the water, earthquakes what lives underground.",
            "Each of your groups that lives through a natural event earns EP: hard times drive evolution.",
            "Each period lasts a number of turns, and the date moves on smoothly through it.",
            "When a new period begins, the map, the climate and the wild animals change; your animals and territory carry on.",
            "When the climate moves the sea, the ice or the deserts, a notice tells you which of your animals had to move.",
            "The Geologic Time panel opens when a new period begins: see what is coming next.",
            "Wild animals don't evolve, and each species reproduces only up to a few groups.",
            "Many new wild animals are the players' species or their close relatives, cousins that compete with you for food and space; the rest are other animals of the period.",
            "In the Ediacaran and Cambrian, new wild animals appear only on the sea floor.",
            "Computer players play by your rules, each in its own style: some attack, some spread, some evolve fast, some play safe.",
            "A rival player's animal on one of your bioworks takes it over, and a hunter of its builders can wreck a reef, a nest or a web.",
            "Bioworks of the same kind and owner side by side change each other's EP and shelter: reefs grow into barrier reefs, but ant nests, termite mounds and webs compete.",
            "A spider web holds any other animal that enters its tile there for the rest of the turn, wild ones too.",
            "Any diet a biowork feeds finds food on its tile and next to it, for anyone's animals.",
            "Bioworks die off when the climate leaves their range: corals bleach in seas too hot.",
            "Wild animals don't build, but a wild biowork from an older game still draws wild animals, and any of your animals on it claims it.",
            "Most realm abilities work where your animals stand: in the cold, in salt water, by rivers, on coasts or in your own territory. Others bring EP or change a rule of the game.",
            "Each realm has iconic animals, each bringing EP when its period begins; see them in the Encyclopedia's realms, or click a player in the faction list.",
            "Every game starts with three animals; in the Ediacaran they are the three founding protists.",
            "Starting in a later period offers the animals nearest the root of the tree for that period.",
            "From the Cambrian on, only animals that feed themselves off their habitat, such as grazers, filter feeders and detritivores, are offered as starters: hunters would need prey nearby.",
            "Drag the map with any mouse button, or pan with WASD, the arrow keys or the screen edges; the scroll wheel zooms.",
            "Space brings the camera back to the selected animal.",
            "The map wraps east to west: keep going and you come round again.",
            "Click or drag on the minimap to move the camera there.",
            "Press Escape for the pause menu, where you can save, load and change settings.",
            "Save as many games as you like, each under its own name; the last ten start-of-turn autosaves are kept too.",
        };
        private const float TipSeconds = 8f;
        // Tips go in a shuffled order kept for the session, so every one shows before any repeats
        private static int[] tipOrder;
        private static int tipPos;
        private float tipShownAt;

        private readonly VisualElement overlay, art, portrait;
        private readonly Label title, speciesName, speciesMeta, speciesText, tipHead, tip, change;
        private readonly MonoBehaviour host;
        private readonly Button continueButton;
        private bool running, waiting;
        private string changeText; // Cover: what changed, once known (Describe)
        private string changePicture; // and a painting of it (Resources/UI/Changes), if any

        public bool IsOpen => !overlay.ClassListContains("hidden");
        public bool Covering { get; private set; } // up over a redraw of the map (Cover), not a load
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
            // what changed, under the title (Cover)
            change = new Label { pickingMode = PickingMode.Ignore };
            change.AddToClassList("loading-change");
            change.AddToClassList("hidden");
            title.parent.Insert(title.parent.IndexOf(title) + 1, change);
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

        // A new period: its title over the redraw of the map (HexGrid.NewPeriodScreen), a species of
        // the period on show, then Continue as after a load. False if the screen is busy.
        public bool RunPeriod(GeologicalAge age, string titleText, IEnumerator steps)
        {
            if (running) return false;
            host.StartCoroutine(Show(null, () => steps, titleText: titleText, of: age));
            return true;
        }

        // Over a redraw of the map within a period: up, drawn, then the work, then what changed
        // (Describe) for a while, then it fades out. False if the screen is busy.
        public bool Cover(string titleKey, Action work)
        {
            if (running) return false;
            host.StartCoroutine(CoverSteps(titleKey, work));
            return true;
        }

        // What changed (ClimateNotice), shown while the screen covers a redraw
        public void Describe(string text, string picture = null)
        {
            changeText = text;
            changePicture = picture;
        }

        private const int DescribeFrames = 8;    // ClimateNotice reports a few frames after the change
        private const float FadeSeconds = 0.6f;

        private IEnumerator CoverSteps(string titleKey, Action work)
        {
            Covering = true;
            changeText = null;
            changePicture = null;
            var show = Show(titleKey, () => Once(work), covered: true);
            while (show.MoveNext()) yield return show.Current;
        }

        private IEnumerator Show(string titleKey, Func<IEnumerator> work, bool covered = false, string titleText = null, GeologicalAge? of = null)
        {
            running = true;
            overlay.style.opacity = 1f;
            change.AddToClassList("hidden");
            change.RemoveFromClassList("loading-narration");
            title.text = titleText ?? Loc.T(titleKey);
            if (of != null && Narration(of.Value.ToString()) is { Length: > 0 } line)
            {
                change.text = line;
                change.AddToClassList("loading-narration");
                change.RemoveFromClassList("hidden");
            }
            var rng = new System.Random();
            var tex = MenuArt.Next()?.Load(); // dealt from the same deck as the title screen's
            art.style.backgroundImage = tex != null ? new StyleBackground(tex) : new StyleBackground(StyleKeyword.None);
            var shown = GameDataLoader.Species?.Where(s => !string.IsNullOrEmpty(s.model)).ToList();
            if (of != null && shown != null && shown.Where(s => s.firstAge == of.ToString()).ToList() is { Count: > 0 } newcomers) shown = newcomers; // one of the new period's
            ShowSpecies(shown != null && shown.Count > 0 ? shown[rng.Next(shown.Count)] : null);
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
            if (covered) { var after = AfterCover(); while (after.MoveNext()) yield return after.Current; yield break; }
            // ready: the player can read on, and goes in with Continue
            title.text = Loc.T("Ready");
            continueButton.RemoveFromClassList("hidden");
            waiting = true;
            while (waiting) yield return null;
            overlay.AddToClassList("hidden");
            Closed?.Invoke();
            running = false;
        }

        // The narrator's line for a period (Core/Narrator speaks it, AgePanel), in the player's
        // language, else English; null if there is none
        [Serializable] private class NarrationFile { public System.Collections.Generic.List<NarrationLang> languages; }
        [Serializable] private class NarrationLang { public string lang; public System.Collections.Generic.List<NarrationLine> lines; }
        [Serializable] private class NarrationLine { public string id, text; }
        private static NarrationFile narration;

        private static string Narration(string periodId)
        {
            if (narration == null)
            {
                var asset = Resources.Load<TextAsset>("Data/period_narration");
                narration = asset != null ? JsonUtility.FromJson<NarrationFile>(asset.text) : new NarrationFile();
            }
            string In(string lang) => narration.languages?.Find(l => l.lang == lang)?.lines?.Find(x => x.id == periodId)?.text;
            return In(Loc.Current) ?? In("en");
        }

        // The redraw is done: what changed, Continue (or Enter / Space) or a reading time, then a fade
        private IEnumerator AfterCover()
        {
            for (int i = 0; i < DescribeFrames && changeText == null; i++) yield return null;
            title.text = Loc.T("The land has changed");
            // the painting of the biggest change, in place of the title-screen art
            if (!string.IsNullOrEmpty(changePicture) && Resources.Load<Texture2D>("UI/Changes/" + changePicture) is Texture2D pic)
                art.style.backgroundImage = new StyleBackground(pic);
            if (!string.IsNullOrEmpty(changeText))
            {
                change.text = changeText;
                change.RemoveFromClassList("hidden");
            }
            continueButton.RemoveFromClassList("hidden");
            waiting = true;
            float until = Time.unscaledTime + Mathf.Clamp(2.5f + (changeText?.Length ?? 0) * 0.04f, 3f, 9f);
            while (waiting && Time.unscaledTime < until) yield return null;
            waiting = false;
            continueButton.AddToClassList("hidden");
            for (float t = 0f; t < FadeSeconds; t += Time.unscaledDeltaTime)
            {
                overlay.style.opacity = 1f - t / FadeSeconds;
                yield return null;
            }
            overlay.AddToClassList("hidden");
            overlay.style.opacity = 1f;
            change.AddToClassList("hidden");
            changeText = null;
            changePicture = null;
            Covering = false;
            running = false;
            Closed?.Invoke();
        }

        private void NextTip()
        {
            if (tip == null) return;
            if (tipOrder == null || tipPos >= tipOrder.Length)
            {
                var rng = new System.Random();
                tipOrder = Enumerable.Range(0, Tips.Length).OrderBy(_ => rng.Next()).ToArray();
                tipPos = 0;
            }
            if (tipHead != null) tipHead.text = Loc.T("Tip");
            tip.text = Loc.T(Tips[tipOrder[tipPos++]]);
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
