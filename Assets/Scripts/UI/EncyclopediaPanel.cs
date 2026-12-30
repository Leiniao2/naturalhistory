using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Players;
using NaturalHistory.Progression;
using NaturalHistory.World;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // The game's reference, from the main menu, the pause menu or the Evolution Tree. Tabs along
    // the top switch between what it covers: the animals (species.json), the Functions and
    // Behaviors items (morphology.json, ethology.json), the animals' passive abilities and special
    // actions (abilities.json, actions.json), the game's concepts (GameConcepts, and
    // the loading screen's tips), the geological periods (ages.json), the realms players
    // choose (factions.json: their abilities and iconic animals), the bioworks (bioworks.json),
    // the biological wonders (wonders.json: what each asks and gives),
    // the natural disasters (NaturalEvents), the ground (Grounds) and the plants (PlantCatalog).
    // Each is a list with a search box over names; where the entries belong to periods (animals,
    // plants) the periods run down the left (each with its entries, and All); the Functions and
    // Behaviors items, which belong to no period (a species can have one whenever its body plan
    // and way of life allow), have their categories there instead (Locomotion, Perception...), and
    // so do the abilities and actions (Passive abilities, Special actions).
    // The entry on the right shows its
    // picture if it has one, names, facts and description; an animal's also shows how it fights
    // and the species it evolves from and into (click one to go there), and buttons open the
    // trees from it. Names of other entries in an entry's text (a terrain in a realm's ability, a
    // period in an animal's description...) are links in another colour: click one to go to its
    // entry (Linked). It is static: nothing in it depends on the game being played.
    public class EncyclopediaPanel
    {
        private enum Tab { Animals, Functions, Behaviors, Abilities, Concepts, Periods, Realms, Bioworks, Wonders, Disasters, Terrain, Plants }

        private static readonly string[] TabNames =
            { "Animals", "Functions", "Behaviors", "Abilities and actions", "Game concepts", "Geological periods", "Realms", "Bioworks", "Biological wonders", "Natural disasters", "Terrain and biomes", "Vegetation" }; // plants, algae, fungi, lichens and microbial mats

        // One entry of a tab's list
        private sealed class Entry
        {
            public string name, sub, english;   // shown name, the line under it, and the untranslated name (searched too)
            public int first = -1, last = -1;   // the GeologicalAge span it belongs to; -1: no period
            public string category;             // the items' category (their tree branch), shown down the left instead of periods
            public SpeciesDefinition species;   // an animal's entry
            public Func<string> facts;          // the lines under the name
            public Func<List<SpeciesDefinition>> animals; // the animals that have it, listed under it as links to their entries (abilities, actions)
            public string description;          // already translated
            public Texture2D icon;              // a picture, if it has one (items)
            public Texture2D rowIcon;           // a picture for its row only (the periods' icons, the realms' emblems)
            public EncyclopediaPictures.Picture picture; // else a rendered model or a painting (plants, bioworks, ground, disasters)
            public Color? swatch;               // else a colour for its thumbnail (plants, ground)
        }

        private readonly VisualElement overlay, painting, relatives, tabBar, treeButtons;
        private readonly ScrollView periods;
        private Tab tab = Tab.Animals;
        private int period = -1; // GeologicalAge shown, -1 = all
        private string category; // the items' category shown, null = all (tabs with categories)
        private bool periodsCollapsed; // the period column folded to a thin strip, for a wider list
        private readonly ListView list;
        private readonly TextField search;
        private readonly Label count, nameLabel, scientificLabel, statsLabel, combatLabel, descriptionLabel;
        private readonly List<Entry> shown = new();
        private readonly Dictionary<Tab, List<Entry>> entries = new();
        private readonly Dictionary<Tab, Entry> picked = new(); // the entry last shown in each tab
        private Entry current;
        private List<(string text, Tab tab, Entry entry)> linkTargets; // what Linked links, longest names first

        private static ProgressionTree functions, behaviors; // own copies: no species' items ticked

        public event Action<string> OpenTree; // the Evolution Tree from this species
        public event Action<string, bool> OpenTraits; // its Functions (true) or Behaviors tree
        public Func<bool> InGame; // the tree buttons only once a game is loaded (before it they'd show nothing to do)

        public bool IsOpen => !overlay.ClassListContains("hidden");

        public EncyclopediaPanel(VisualElement root)
        {
            overlay          = root.Q("encyclopedia-overlay");
            painting         = root.Q("encyclopedia-painting");
            relatives        = root.Q("encyclopedia-relatives");
            tabBar           = root.Q("encyclopedia-tabs");
            periods          = root.Q<ScrollView>("encyclopedia-periods");
            list             = root.Q<ListView>("encyclopedia-list");
            search           = root.Q<TextField>("encyclopedia-search");
            count            = root.Q<Label>("encyclopedia-count");
            nameLabel        = root.Q<Label>("encyclopedia-name");
            scientificLabel  = root.Q<Label>("encyclopedia-scientific");
            statsLabel       = root.Q<Label>("encyclopedia-stats");
            combatLabel      = root.Q<Label>("encyclopedia-combat");
            descriptionLabel = root.Q<Label>("encyclopedia-description");
            treeButtons      = overlay.Q(className: "encyclopedia-tree-buttons");

            root.Q<Button>("encyclopedia-close-button").clicked += Close;
            root.Q<Button>("encyclopedia-tree-button").clicked += () => { if (current?.species != null) OpenTree?.Invoke(current.species.id); };
            root.Q<Button>("encyclopedia-functions-button").clicked += () => { if (current?.species != null) OpenTraits?.Invoke(current.species.id, true); };
            root.Q<Button>("encyclopedia-behaviors-button").clicked += () => { if (current?.species != null) OpenTraits?.Invoke(current.species.id, false); };
            // in the trees' colours, with their icons
            ThemedButtons.Apply(root.Q<Button>("encyclopedia-tree-button"), ThemedButtons.Theme.Evolution, null, UiIcons.Tree);
            ThemedButtons.Apply(root.Q<Button>("encyclopedia-functions-button"), ThemedButtons.Theme.Functions);
            ThemedButtons.Apply(root.Q<Button>("encyclopedia-behaviors-button"), ThemedButtons.Theme.Behaviors);

            list.fixedItemHeight = 76f;
            list.selectionType   = SelectionType.Single;
            list.itemsSource     = shown;
            list.makeItem        = MakeRow;
            list.bindItem        = BindRow;
            list.selectionChanged += chosen =>
            {
                var e = chosen.OfType<Entry>().FirstOrDefault();
                if (e != null && e != current) Show(e);
            };
            search.RegisterValueChangedCallback(e => Searched(e.previousValue));
            // Enter shows the first result (the modal panel already keeps the game's hotkeys off)
            search.RegisterCallback<KeyDownEvent>(e =>
            {
                if (e.keyCode is KeyCode.Return or KeyCode.KeypadEnter && shown.Count > 0) Select(shown[0]);
            }, TrickleDown.TrickleDown);
            foreach (var label in new[] { statsLabel, combatLabel, descriptionLabel })
                label.RegisterCallback<UnityEngine.UIElements.Experimental.PointerUpLinkTagEvent>(ev => FollowLink(ev.linkID));
            overlay.schedule.Execute(EncyclopediaPictures.Pump).Every(1); // the rows' pictures, a few a frame
            Loc.Changed += () =>
            {
                entries.Clear(); picked.Clear(); current = null; linkTargets = null;
                if (IsOpen) { BuildTabs(); Filter(); Select(shown.FirstOrDefault()); }
            };
        }

        // speciesId: the animal to show, else the entry last shown (or the first animal)
        public void Open(string speciesId = null)
        {
            search.textEdition.placeholder = Loc.T("Search");
            overlay.RemoveFromClassList("hidden");
            var e = speciesId != null ? Of(Tab.Animals).FirstOrDefault(x => x.species.id == speciesId) : null;
            if (e != null) tab = Tab.Animals;
            if (e != null && !InPeriod(e)) period = e.first;
            if (e != null && !InCategory(e)) category = null;
            if (e != null && !Matches(e)) search.SetValueWithoutNotify("");
            BuildTabs();
            Filter();
            Select(e ?? current ?? shown.FirstOrDefault());
        }

        public void Close() => overlay.AddToClassList("hidden");

        // ---------- Tabs ----------

        private void BuildTabs()
        {
            tabBar.Clear();
            foreach (Tab t in Enum.GetValues(typeof(Tab)))
            {
                var which = t;
                var button = new Button(() => SetTab(which)) { text = Loc.T(TabNames[(int)t]) }.WithClass("encyclopedia-tab");
                button.EnableInClassList("selected", t == tab);
                tabBar.Add(button);
            }
        }

        private void SetTab(Tab t)
        {
            if (t == tab) return;
            if (current != null) picked[tab] = current;
            tab = t;
            current = null;
            category = null;
            BuildTabs();
            Filter();
            Select(picked.TryGetValue(t, out var last) && shown.Contains(last) ? last : shown.FirstOrDefault());
        }

        // A tab's entries, built the first time they are wanted
        private List<Entry> Of(Tab t)
        {
            if (entries.TryGetValue(t, out var list)) return list;
            list = t switch
            {
                Tab.Animals   => Animals(),
                Tab.Functions => Items(functions ??= ProgressionTree.Load("Functions", "Data/morphology"), true),
                Tab.Behaviors => Items(behaviors ??= ProgressionTree.Load("Behaviors", "Data/ethology"), false),
                Tab.Abilities => AbilityEntries(),
                Tab.Concepts  => Concepts(),
                Tab.Periods   => Periods(),
                Tab.Realms    => Realms(),
                Tab.Bioworks  => BioworkEntries(),
                Tab.Wonders   => WonderEntries(),
                Tab.Disasters => Disasters(),
                Tab.Terrain   => Ground(),
                _             => Plants(),
            };
            entries[t] = list;
            return list;
        }

        private bool HasPeriods => Of(tab).Any(e => e.first >= 0);
        private bool HasCategories => Of(tab).Any(e => e.category != null);

        // ---------- The tabs' entries ----------

        private static int AgeIndex(string age) => Enum.TryParse(age, true, out GeologicalAge a) ? (int)a : 0;
        private static int LastAgeIndex(string age) => string.IsNullOrEmpty(age) ? (int)GeologicalAge.Quaternary : AgeIndex(age);

        private static string Span(string first, string last) =>
            string.IsNullOrEmpty(last) ? Loc.F("{0} – today", Loc.T(first))
            : first == last ? Loc.T(first) : $"{Loc.T(first)} – {Loc.T(last)}";

        private static List<Entry> Animals() => GameDataLoader.Species
            .Select(s => new Entry
            {
                species = s, name = Loc.T(s.commonName), english = s.commonName + " " + s.scientificName + " " + Loc.T(s.group ?? ""),
                sub = Span(s.firstAge, s.lastAge), first = AgeIndex(s.firstAge), last = LastAgeIndex(s.lastAge),
                description = Loc.T(s.description),
            })
            .OrderBy(e => e.first).ThenBy(e => e.name, StringComparer.CurrentCultureIgnoreCase).ToList();

        // Functions or Behaviors items, by category (their branch, in the tree's order), then by name
        private static List<Entry> Items(ProgressionTree tree, bool function)
        {
            var order = tree.Branches.Select(b => b.id).ToList();
            return tree.Nodes
                .Select(n => (n, entry: new Entry
                {
                    name = Loc.T(n.displayName), english = n.displayName,
                    sub = Loc.T(tree.BranchName(n.branch)), category = Loc.T(tree.BranchName(n.branch)),
                    icon = TraitIcons.Get(function, n.id), description = WithMore(n.description, n.lore),
                    facts = () => ItemFacts(tree, n),
                }))
                .OrderBy(x => order.IndexOf(x.n.branch) is int i && i >= 0 ? i : int.MaxValue)
                .ThenBy(x => x.entry.name, StringComparer.CurrentCultureIgnoreCase)
                .Select(x => x.entry).ToList();
        }

        private static string ItemFacts(ProgressionTree tree, TreeNodeDefinition n)
        {
            var lines = new List<string> { Loc.T(tree.BranchName(n.branch)) };
            if (n.prerequisites is { Count: > 0 })
                lines.Add(Loc.F("Needs: {0}", string.Join(", ", n.prerequisites.Select(id => Loc.T(tree.Get(id)?.displayName ?? id)))));
            if (n.cost <= 0 && (n.prerequisites == null || n.prerequisites.Count == 0)) lines.Add(Loc.T("Every species that can have it starts with it"));
            var does = TraitBonuses.EffectLines(n);
            if (n.bonus != null)
            {
                // before the period's factor, which raises every species' stats
                if (n.bonus.attack  != 0) does.Add(Loc.F("Attack +{0}", n.bonus.attack));
                if (n.bonus.defense != 0) does.Add(Loc.F("Defense +{0}", n.bonus.defense));
                if (n.bonus.hp      != 0) does.Add(Loc.F("HP +{0}", n.bonus.hp));
                if (n.bonus.moves   != 0) does.Add(Loc.F("Actions +{0}", n.bonus.moves));
            }
            if (does.Count > 0) lines.Add(Loc.F("Gives: {0}", string.Join("  ·  ", does)));
            return string.Join("\n", lines);
        }

        // What abilities and actions are, then the passive abilities (Abilities) and the special
        // actions (AnimalActions), each by name: what it does, its type, which animals have it
        private const string AbilitiesIntro =
            "Animals have passive abilities and special actions, as their real counterparts do. Passive abilities work by themselves: in a fight, when the animal is attacked, as it moves, heals or breeds. Special actions are used on your order, each from its own button on the unit panel: an action takes one of the group's actions, or its attack, and can be used once a turn. Wild animals and rival players use theirs too.";
        private const string AbilitiesUnlock =
            "Some abilities need a Function or Behavior: a player's animals use them only once their species has acquired it, and any species of theirs that acquires it has the ability too, even if its real counterpart doesn't. Wild animals always have their own.";

        private static List<Entry> AbilityEntries()
        {
            var list = new List<Entry>
            {
                new()
                {
                    name = Loc.T("Abilities and actions"), english = "Abilities and actions",
                    description = string.Join("\n\n", new[] { AbilitiesIntro, AbilitiesUnlock, CombatNote }.Select(Loc.T)),
                },
            };
            var passive = Loc.T("Passive abilities");
            list.AddRange(Abilities.All.Select(a => new Entry
            {
                name = Loc.T(a.name), english = a.name, sub = passive, category = passive,
                rowIcon = DamageTypes.Icon(TypeChips.AbilityIcon(a)), description = Loc.T(a.description),
                facts = () => AbilityFacts(a), animals = () => AnimalsWith(a),
            }).OrderBy(e => e.name, StringComparer.CurrentCultureIgnoreCase));
            var active = Loc.T("Special actions");
            list.AddRange(AnimalActions.All.Select(a => new Entry
            {
                name = Loc.T(a.name), english = a.name, sub = active, category = active,
                rowIcon = DamageTypes.Icon(TypeChips.ActionIcon(a)), description = Loc.T(a.description),
                facts = () => ActionFacts(a), animals = () => AnimalsWith(a),
            }).OrderBy(e => e.name, StringComparer.CurrentCultureIgnoreCase));
            return list;
        }

        // (GameConcepts' word on what abilities do in a fight)
        private static string CombatNote =>
            GameConcepts.Entries.SelectMany(c => c.text).FirstOrDefault(t => t.StartsWith("Abilities and special actions change no damage", StringComparison.Ordinal)) ?? "";

        // The type, then what it beats and what beats it (DamageTypes.Relations): "Attack type: Shearing",
        // "Resisted by: Hair, Chitin armour...", "Strong against: ..."
        private static List<string> TypeLines(string type)
        {
            var lines = new List<string>();
            if (string.IsNullOrEmpty(type) || DamageTypes.Get(type) == null) return lines;
            lines.Add(Loc.F(DamageTypes.IsAttack(type) ? "Attack type: {0}" : "Defense type: {0}", DamageTypes.Name(type)));
            lines.AddRange(DamageTypes.Relations(type));
            return lines;
        }

        private static string AbilityFacts(AbilityDefinition a)
        {
            var lines = new List<string> { Loc.T("Passive ability: it works by itself") };
            lines.AddRange(TypeLines(a.type));
            if (a.withFriend) lines.Add(Loc.T("Only with a group of its side next to it"));
            var items = a.unlockFunctions.Select(id => (functions ??= ProgressionTree.Load("Functions", "Data/morphology")).Get(id)?.displayName)
                         .Concat(a.unlockBehaviors.Select(id => (behaviors ??= ProgressionTree.Load("Behaviors", "Data/ethology")).Get(id)?.displayName))
                         .Where(n => n != null).Select(Loc.T).ToList();
            if (items.Count > 0) lines.Add(Loc.F("Needs: {0}", string.Join(", ", items)));
            return string.Join("\n", lines);
        }

        private static string ActionFacts(ActionDefinition a)
        {
            var lines = new List<string>
            {
                Loc.T(a.UsesAttack ? "Special action: takes the group's attack for the turn" : "Special action: takes one action"),
                a.target switch
                {
                    "area"   => Loc.T("Works on the tiles around it"),
                    "foe"    => Loc.T("On an animal next to it"),
                    "attack" => Loc.T("An attack on an animal next to it"),
                    "reach"  => a.range <= 1 ? Loc.T("On an animal next to it") : Loc.F("On an animal up to {0} tiles away", a.range),
                    "line"   => Loc.F("A dash of up to {0} tiles in a straight line", a.range),
                    _        => Loc.T("On itself"),
                },
            };
            lines.AddRange(TypeLines(a.type));
            if (!string.IsNullOrEmpty(a.ability) && Abilities.Get(a.ability) is AbilityDefinition with)
                lines.Add(Loc.F("Every animal with {0} has it", Loc.T(with.name)));
            if (!string.IsNullOrEmpty(a.realm)
                && GameDataLoader.Factions?.SelectMany(f => f.abilities ?? new()).FirstOrDefault(r => r.id == a.realm) is RealmAbilityDefinition realm)
                lines.Add(Loc.F("Every animal of a player with the realm ability {0} has it", Loc.T(realm.name)));
            if (a.id == AnimalActions.Tame) // (an item's signature effect, TraitEffects)
            {
                var items = new[] { functions ??= ProgressionTree.Load("Functions", "Data/morphology"), behaviors ??= ProgressionTree.Load("Behaviors", "Data/ethology") }
                            .SelectMany(t => t.Nodes).Where(n => n.effects != null && n.effects.tame).Select(n => Loc.T(n.displayName)).ToList();
                if (items.Count > 0) lines.Add(Loc.F("And every animal of a player's species with {0}", string.Join(", ", items)));
            }
            return string.Join("\n", lines);
        }

        // The animals with an ability (their own, or one that comes with an item they can acquire),
        // and with an action (theirs, their group's, or their ability's), oldest first
        private static List<SpeciesDefinition> AnimalsWith(AbilityDefinition a) =>
            GameDataLoader.Species.Where(d => d != null && Abilities.Of(d).Contains(a)).OrderBy(d => AgeIndex(d.firstAge)).ToList();

        private static List<SpeciesDefinition> AnimalsWith(ActionDefinition a) =>
            GameDataLoader.Species.Where(d => d != null && (a.species.Contains(d.id) || a.groups.Contains(d.group ?? "")
                                              || (!string.IsNullOrEmpty(a.ability) && Abilities.Of(d).Any(x => x.id == a.ability))))
                                  .OrderBy(d => AgeIndex(d.firstAge)).ToList();

        // How the game works (GameConcepts), by category, then the loading screen's tips together
        private static List<Entry> Concepts()
        {
            var list = GameConcepts.Entries
                .Select(c => new Entry
                {
                    name = Loc.T(c.title), english = c.title, sub = Loc.T(c.category), category = Loc.T(c.category),
                    description = string.Join("\n\n", c.text.Select(Loc.T)),
                })
                .ToList();
            list.Add(new Entry
            {
                name = Loc.T("Tips"), english = "Tips", sub = Loc.T("Tips"), category = Loc.T("Tips"),
                description = string.Join("\n\n", LoadingScreen.Tips.Select(t => "•  " + Loc.T(t))),
            });
            return list;
        }

        // The geological periods, oldest first: when, what the world was like, what happened
        private static List<Entry> Periods()
        {
            if (GameDataLoader.Ages == null) GameDataLoader.Initialize();
            return GameDataLoader.Ages
                .OrderBy(a => AgeIndex(a.id))
                .Select(a => new Entry
                {
                    name = Loc.T(a.displayName), english = a.displayName,
                    sub = Loc.F("{0} · {1:0.#}–{2:0.#} Ma", Loc.T(a.era), a.startMillionYearsAgo, a.endMillionYearsAgo),
                    rowIcon = PeriodIcons.Get(a.id), description = PeriodText(a),
                    facts = () => PeriodFacts(a),
                })
                .ToList();
        }

        private static string PeriodText(AgeDefinition a)
        {
            var text = Loc.T(a.description);
            if (a.keyEvents is { Count: > 0 })
                text += "\n\n" + Loc.T("Key events") + "\n" + string.Join("\n", a.keyEvents.Select(e => "•  " + Loc.T(e)));
            return text;
        }

        private static string PeriodFacts(AgeDefinition a)
        {
            var lines = new List<string>
            {
                Loc.F("{0} · {1:0.#}–{2:0.#} Ma", Loc.T(a.era), a.startMillionYearsAgo, a.endMillionYearsAgo),
            };
            var env = a.environmentalConditions;
            if (env != null)
            {
                lines.Add(Loc.F("Climate: {0}", Loc.T(env.globalTemp)));
                lines.Add(Loc.F("Sea level: {0}", Loc.T(env.seaLevel)));
                lines.Add(Loc.F("Oxygen: {0}", Loc.T(env.oxygenLevel)));
                lines.Add(Loc.F("Continents: {0}", Loc.T(env.landCoverage)));
            }
            if (!string.IsNullOrEmpty(a.vegetation)) lines.Add(Loc.F("Plants: {0}", Loc.T(a.vegetation)));
            int age = AgeIndex(a.id);
            int animals = GameDataLoader.Species.Count(d => d != null && AgeIndex(d.firstAge) <= age && age <= LastAgeIndex(d.lastAge));
            int plants = PlantCatalog.All.Count(p => (int)p.First <= age && age <= (int)p.Last);
            lines.Add(Loc.T("Animals") + ": " + Loc.F("{0} species", animals) + "  ·  " + Loc.T("Vegetation") + ": " + Loc.F("{0} species", plants));
            return string.Join("\n", lines);
        }

        // What a realm is, then every realm players can choose: its abilities and iconic animals
        private static List<Entry> Realms()
        {
            if (GameDataLoader.Factions == null) GameDataLoader.Initialize();
            var list = new List<Entry>
            {
                new() { name = Loc.T("What a realm is"), english = "What a realm is", description = Loc.T(RealmIntro),
                        picture = EncyclopediaPictures.Realm("modern") }, // today's realms, each in its colour
            };
            foreach (var f in GameDataLoader.Factions)
            {
                var faction = f;
                list.Add(new Entry
                {
                    name = Loc.T(f.displayName), english = f.displayName, sub = Loc.T(f.category ?? ""),
                    swatch = ColorUtility.TryParseHtmlString(f.primaryColor ?? "", out var c) ? c : null,
                    rowIcon = Emblems.Load(f.id),
                    picture = EncyclopediaPictures.Realm(f.id), // its range map, or the reconstruction of its age
                    description = RealmText(faction),
                    facts = () => Loc.T(faction.category ?? ""),
                });
            }
            return list;
        }

        private const string RealmIntro =
            "Before a game every player chooses a realm: one of the great biogeographic realms of today, a continent of the past or an ancient ocean. "
            + "It gives the player a name and colours, three abilities and its iconic animals.\n\n"
            + "The abilities come from the realm's geography and history. Most work where your animals stand: in the cold, in salt water, by rivers, "
            + "on coasts, on certain ground or in your own territory. Others bring EP or change a rule of the game. Only your own groups get them, "
            + "never wild animals, and they work in every period.\n\n"
            + "Each iconic animal belongs to a period: when that period begins, it brings you EP.";

        // A short description and, if there is one, the longer account after it (traits, realms, bioworks)
        private static string WithMore(string description, string lore) =>
            string.IsNullOrEmpty(lore) ? Loc.T(description) : Loc.T(description) + "\n\n" + Loc.T(lore);

        private static string RealmText(FactionDefinition f)
        {
            var text = WithMore(f.description ?? "", f.lore);
            if (f.abilities is { Count: > 0 })
                text += "\n\n" + Loc.T("Realm abilities:") + "\n"
                      + string.Join("\n", f.abilities.Select(a => $"•  {Loc.T(a.name)}: {Loc.T(a.description)}"));
            if (f.iconicAnimals is { Count: > 0 })
                text += "\n\n" + Loc.T("Iconic animals") + "\n"
                      + string.Join("\n", f.iconicAnimals.OrderBy(a => AgeIndex(a.age)).Select(a =>
                            $"•  {Loc.T(a.name)} ({a.scientificName}), {Loc.T(a.age)}"
                            + (a.bonusEvolutionPoints > 0 ? "  ·  " + Loc.F("+{0} EP", a.bonusEvolutionPoints) : "")));
            return text;
        }

        private static List<Entry> BioworkEntries() => Bioworks.All
            .Select(w => new Entry
            {
                name = Loc.T(w.name), english = w.name, description = WithMore(w.description, w.lore),
                sub = string.Join(", ", w.terrains.Select(Place)),
                facts = () => BioworkFacts(w), picture = EncyclopediaPictures.Biowork(w),
            })
            .OrderBy(e => e.name, StringComparer.CurrentCultureIgnoreCase).ToList();

        // The biological wonders (Progression/Victory): what each asks of a player, and gives
        private static List<Entry> WonderEntries() => Victory.AllWonders
            .Select(w => new Entry
            {
                name = Loc.T(w.name), english = w.name, description = Loc.T(w.description),
                sub = Victory.Goal(w), facts = () => WonderFacts(w), picture = EncyclopediaPictures.Wonder(w.id),
            })
            .OrderBy(e => e.name, StringComparer.CurrentCultureIgnoreCase).ToList();

        private static string WonderFacts(WonderDefinition w)
        {
            var lines = new List<string> { Loc.F("To bring it about: {0}", Victory.Goal(w)) };
            var gives = WonderRewards.Text(w);
            if (!string.IsNullOrEmpty(gives)) lines.Add(Loc.F("Gives: {0}", gives));
            lines.Add(Loc.F("Each one brought about counts toward Living Wonders: {0} win the game", Victory.WondersToWin));
            return string.Join("\n", lines);
        }

        private static string Place(string terrain) => terrain == "Land" ? Loc.T("Land") : AnimalPanel.HabitatName(terrain);

        private static string BioworkFacts(BioworkDefinition w)
        {
            var builders = w.groups.Select(Loc.T)
                .Concat(w.species.Select(GameDataLoader.GetSpecies).Where(d => d != null).Select(d => Loc.T(d.commonName)))
                .Concat(w.tags.Select(Loc.T)).ToList();
            var lines = new List<string>();
            if (builders.Count > 0) lines.Add(Loc.F("Built by: {0}", string.Join(", ", builders)));
            if (w.terrains.Count > 0) lines.Add(Loc.F("Stands on: {0}", string.Join(", ", w.terrains.Select(Place))));
            lines.Add(Bioworks.Effects(w));
            if (w.wreckable) lines.Add(Loc.T("Its builders' hunters can wreck it"));
            return string.Join("\n", lines);
        }

        private static List<Entry> Disasters()
        {
            var list = new List<Entry>();
            foreach (Phenomenon k in Enum.GetValues(typeof(Phenomenon)))
            {
                int i = (int)k;
                if (i >= NaturalEvents.Names.Length) continue;
                var kind = k;
                list.Add(new Entry
                {
                    name = Loc.T(NaturalEvents.Names[i]), english = NaturalEvents.Names[i],
                    description = i < NaturalEvents.Descriptions.Length ? Loc.T(NaturalEvents.Descriptions[i]) : "",
                    facts = () => DisasterFacts(kind), picture = EncyclopediaPictures.Disaster(kind),
                });
            }
            return list;
        }

        private static string DisasterFacts(Phenomenon k)
        {
            int Pct(float f) => Mathf.RoundToInt(f * 100f);
            bool slide = k is Phenomenon.Rockslide or Phenomenon.Avalanche;
            bool storm = k is Phenomenon.Blizzard or Phenomenon.Sandstorm;
            var lines = k == Phenomenon.Wildfire
                ? new List<string>
                {
                    Loc.F("Every group on the tiles it burns loses {0}% of its HP", Pct(DisasterEffects.Ring)),
                    Loc.F("It burns 1 to {0} tiles, as far as the plants around carry it", NaturalEvents.MaxFire),
                    Loc.T("The burnt land stays black for a while before the plants grow back"),
                }
                : storm
                ? new List<string>
                {
                    Loc.T("Every group on the tile it strikes loses all its HP"),
                    Loc.F("Every group on the other tiles it sweeps over loses {0}% of its HP", Pct(DisasterEffects.Ring)),
                    k == Phenomenon.Blizzard
                        ? Loc.F("It sweeps over {0} to {1} tiles, as far as the freezing land runs", NaturalEvents.MinStorm, NaturalEvents.MaxStorm)
                        : Loc.F("It sweeps over {0} to {1} tiles, as far as the desert runs", NaturalEvents.MinStorm, NaturalEvents.MaxStorm),
                    k == Phenomenon.Blizzard
                        ? Loc.F("Snow lies on the plants it swept over for {0} turns", StormTraces.Turns)
                        : Loc.F("Sand and dust coat the plants it swept over for {0} turns", StormTraces.Turns),
                }
                : new List<string>
                {
                    slide ? Loc.T("Every group on the tile below the slope loses all its HP") : Loc.T("Every group on the tile it strikes loses all its HP"),
                    Loc.F("Every group on the tiles around it loses {0}% of its HP", Pct(DisasterEffects.Ring)),
                };
            int harder = Pct(DisasterEffects.Harder);
            bool winds = false;
            switch (k)
            {
                case Phenomenon.Tornado: case Phenomenon.Sandstorm: case Phenomenon.Blizzard:
                    winds = true;
                    lines.Add(Loc.F("Fliers and animals in the sky lose {0}%", harder)); break;
                case Phenomenon.Tsunami:
                    lines.Add(Loc.F("Animals in the water lose {0}%", harder)); break;
                case Phenomenon.Earthquake:
                    lines.Add(Loc.F("Animals underground and in the soil lose {0}%", harder)); break;
            }
            if (winds) lines.Add(Loc.T("It doesn't reach animals underground or under the sea"));
            else if (k == Phenomenon.Wildfire) lines.Add(Loc.T("It doesn't reach animals underground or on the wing"));
            else if (k is not (Phenomenon.Meteor or Phenomenon.Eruption)) lines.Add(Loc.T("It doesn't reach animals on the wing"));
            lines.Add(Loc.F("Each of a player's groups that lives through it earns {0} EP (at most {1} for one disaster)",
                            DisasterEffects.SurvivorPoints, DisasterEffects.MaxPointsPerEvent));
            return string.Join("\n", lines);
        }

        // Every kind of ground, then the landforms on it and those of the sea floor. The two groups
        // the tab sorts into are EraFlora.TerrainGroup, shared with the tile panel (ClimateHud).
        private static List<Entry> Ground()
        {
            var types = Resources.LoadAll<TerrainType>("Terrains").GroupBy(t => t.kind) // (Plains has no colour of its own)
                .ToDictionary(g => g.Key, g => g.FirstOrDefault(t => t.name == g.Key.ToString()) ?? g.First());
            var list = new List<Entry>();
            foreach (TerrainKind k in Enum.GetValues(typeof(TerrainKind)))
            {
                types.TryGetValue(k, out var type);
                var kind = k;
                string sub = Loc.T(type != null && type.IsWater ? "Water" : "Land");
                list.Add(new Entry
                {
                    name = EraFlora.DisplayName(k), english = k.ToString() + (k == TerrainKind.Rainforest ? " Jungle" : ""), description = Loc.T(Grounds.Describe(k)),
                    sub = sub, category = EraFlora.TerrainGroup(k), swatch = type != null ? type.color : null, picture = EncyclopediaPictures.Ground(k),
                    facts = () => GroundFacts(kind, sub),
                });
            }
            // Jungle is folded into Rainforest's own entry above (the same dense tropical canopy,
            // under two different names): it keeps its place in Grounds.Features for the discovery
            // card a player gets on first finding one, just not a second, near-identical entry here.
            foreach (var f in Grounds.Features)
            {
                if (f.Key == TerrainFeature.Jungle) continue;
                list.Add(new Entry { name = Loc.T(f.Value.name), english = f.Value.name, description = Loc.T(f.Value.text), sub = EraFlora.TerrainGroup(f.Key), category = EraFlora.TerrainGroup(f.Key),
                                     picture = EncyclopediaPictures.Feature(f.Key) });
            }
            // under the surface: the ground itself is Terrain (a seabed, a cave, bedrock...), and so
            // is its one kind of feature, a volcano or a hydrothermal vent (Terrain's "volcano variant")
            var terrain = Loc.T("Terrain");
            foreach (var f in Grounds.UnderFeatures)
                list.Add(new Entry { name = Loc.T(f.Value.name), english = f.Value.name, description = Loc.T(f.Value.text), sub = terrain, category = terrain,
                                     picture = EncyclopediaPictures.Under(f.Key) });
            return list;
        }

        // Land or water, and the plants and animals that live on this kind of ground (their habitats)
        private static string GroundFacts(TerrainKind k, string sub)
        {
            var lines = new List<string> { sub };
            string id = k.ToString();
            var plants = PlantCatalog.All.Where(p => p.terrains != null && p.terrains.Contains(id)).ToList();
            var animals = GameDataLoader.Species.Where(d => d?.habitats != null && d.habitats.Contains(id)).ToList();
            if (plants.Count > 0)
            {
                lines.Add(Loc.F("Plants that grow here: {0} species", plants.Count));
                int first = plants.Min(p => (int)p.First);
                lines.Add(Loc.F("Its first plants: {0}", Loc.T(((GeologicalAge)first).ToString())));
            }
            if (animals.Count > 0)
                lines.Add(Loc.F("Animals that live here: {0} species, e.g. {1}", animals.Count,
                    string.Join(", ", animals.OrderBy(d => d.id.GetHashCode()).Take(4).Select(d => Loc.T(d.commonName)))));
            return string.Join("\n", lines);
        }

        private static List<Entry> Plants() => PlantCatalog.All
            .Select(p => new Entry
            {
                name = Loc.T(p.commonName), english = p.commonName + " " + p.scientificName + " " + Loc.T(p.group ?? ""),
                sub = Span(p.firstAge, p.lastAge), first = (int)p.First, last = (int)p.Last,
                swatch = p.Tint, picture = EncyclopediaPictures.Plant(p), description = Loc.T(p.description),
                facts = () => PlantFacts(p),
            })
            .OrderBy(e => e.first).ThenBy(e => e.name, StringComparer.CurrentCultureIgnoreCase).ToList();

        private static string PlantFacts(PlantDefinition p)
        {
            var lines = new List<string>();
            if (!string.IsNullOrEmpty(p.group)) lines.Add(Loc.T(p.group));
            lines.Add(Span(p.firstAge, p.lastAge));
            lines.Add(Loc.T(p.layer switch
            {
                "under"   => "Grows under water or underground",
                "canopy"  => "A tree of the canopy",
                "climber" => "A climber",
                _         => "Grows on the ground",
            }));
            if (p.terrains is { Count: > 0 }) lines.Add(Loc.F("Habitats: {0}", string.Join(", ", p.terrains.Select(AnimalPanel.HabitatName))));
            if (p.forests is { Count: > 0 })
                lines.Add(Loc.F(p.IsCanopy ? "Forms forests: {0}" : "Grows in forests: {0}",
                    string.Join(", ", p.forests.Select(f => Loc.T(f switch { "Broadleaf" => "Broadleaf forest", "Conifer" => "Conifer forest", _ => "Jungle" })))));
            // the animals that eat plants where it grows, in its time (FoodWeb: plant eaters find food where their habitat grows)
            var eaters = p.terrains is { Count: > 0 }
                ? GameDataLoader.Species.Count(d => d?.habitats != null && d.diet is "Herbivore" or "Omnivore" && d.habitats.Any(h => p.terrains.Contains(h))
                                                    && Enum.TryParse(d.firstAge, true, out GeologicalAge f) && f <= p.Last
                                                    && (!Enum.TryParse(d.lastAge, true, out GeologicalAge l) || l >= p.First))
                : 0;
            if (eaters > 0) lines.Add(Loc.F("Plant eaters that share its habitats: {0} species", eaters));
            if (p.lookBasis == "inferred") lines.Add(Loc.T("Its look on the map is inferred from its nearest relatives"));
            return string.Join("\n", lines);
        }

        // ---------- List ----------

        private string Query => search.value?.Trim() ?? "";

        private static bool Has(string text, string q) => !string.IsNullOrEmpty(text) && text.IndexOf(q, StringComparison.CurrentCultureIgnoreCase) >= 0;

        // Its names (shown, untranslated) or the line under them have the search in them
        private bool NameMatches(Entry e)
        {
            var q = Query;
            return q.Length == 0 || Has(e.name, q) || Has(e.english, q) || Has(e.sub, q);
        }

        // ...or its description does (listed after those whose names match)
        private bool Matches(Entry e) => NameMatches(e) || Has(e.description, Query);

        // Typing searches the whole tab: starting a search shows every period or category again
        // (the column's counts then say where the matches are, and clicking one narrows them down).
        // The entry on the right follows the first match once the one shown no longer matches.
        private void Searched(string before)
        {
            if (string.IsNullOrWhiteSpace(before) && Query.Length > 0) { period = -1; category = null; }
            Filter();
            if (shown.Count == 0) return;
            if (current == null || !shown.Contains(current)) Select(shown[0]);
            else list.ScrollToItem(shown.IndexOf(current));
        }

        // In the period shown: it belongs to it (or has no period)
        private static bool AliveIn(Entry e, int age) => e.first < 0 || (e.first <= age && age <= e.last);
        private bool InPeriod(Entry e) => period < 0 || !HasPeriods || AliveIn(e, period);
        private bool InCategory(Entry e) => category == null || !HasCategories || e.category == category;

        private void Filter()
        {
            shown.Clear();
            var found = Of(tab).Where(e => InPeriod(e) && InCategory(e) && Matches(e)).ToList();
            shown.AddRange(found.Where(NameMatches));
            if (Query.Length > 0) shown.AddRange(found.Where(e => !NameMatches(e)));
            count.text = Loc.F(tab == Tab.Animals ? "{0} species" : "{0} entries", shown.Count);
            BuildPeriods();
            list.RefreshItems();
            int i = current != null ? shown.IndexOf(current) : -1;
            if (i >= 0) list.SetSelectionWithoutNotify(new[] { i });
            else list.ClearSelection();
        }

        // A fold button, then All and one button per period (or, for the items, per category) with
        // how many of its entries match the search. Folded, only the button is left (the list keeps
        // what it shows). Not for tabs whose entries have neither.
        private void BuildPeriods()
        {
            periods.Clear();
            bool categories = HasCategories;
            periods.style.display = HasPeriods || categories ? DisplayStyle.Flex : DisplayStyle.None;
            if (!HasPeriods && !categories) return;
            periods.EnableInClassList("collapsed", periodsCollapsed);
            var fold = new Button(() => { periodsCollapsed = !periodsCollapsed; BuildPeriods(); })
                { text = periodsCollapsed ? "▶" : "◀", tooltip = Loc.T(categories ? "Categories" : "Periods") }.WithClass("encyclopedia-period-fold");
            periods.Add(fold);
            if (periodsCollapsed) return;
            var matching = Of(tab).Where(Matches).ToList();
            if (categories)
            {
                AddFacet(null, Loc.T("All categories"), matching.Count, category == null);
                foreach (var c in Of(tab).Select(e => e.category).Where(c => c != null).Distinct())
                    AddFacet(c, c, matching.Count(e => e.category == c), category == c);
                return;
            }
            AddPeriod(-1, Loc.T("All periods"), matching.Count);
            foreach (GeologicalAge age in Enum.GetValues(typeof(GeologicalAge)))
                AddPeriod((int)age, Loc.T(age.ToString()), matching.Count(e => AliveIn(e, (int)age)));
        }

        private void AddPeriod(int age, string label, int n)
        {
            var button = new Button(() => SetPeriod(age)).WithClass("encyclopedia-period");
            button.Add(new Label(label) { pickingMode = PickingMode.Ignore });
            button.Add(new Label(n.ToString()) { pickingMode = PickingMode.Ignore }.WithClass("encyclopedia-period-count"));
            button.EnableInClassList("selected", age == period);
            button.EnableInClassList("empty", n == 0);
            periods.Add(button);
        }

        private void AddFacet(string c, string label, int n, bool selected)
        {
            var button = new Button(() => SetCategory(c)).WithClass("encyclopedia-period");
            button.Add(new Label(label) { pickingMode = PickingMode.Ignore });
            button.Add(new Label(n.ToString()) { pickingMode = PickingMode.Ignore }.WithClass("encyclopedia-period-count"));
            button.EnableInClassList("selected", selected);
            button.EnableInClassList("empty", n == 0);
            periods.Add(button);
        }

        private void SetCategory(string c)
        {
            if (c == category) return;
            category = c;
            Filter();
            Select(current != null && shown.Contains(current) ? current : shown.FirstOrDefault());
        }

        private void SetPeriod(int age)
        {
            if (age == period) return;
            period = age;
            Filter();
            Select(current != null && shown.Contains(current) ? current : shown.FirstOrDefault());
        }

        private void Select(Entry e)
        {
            if (e == null) { Show(null); return; }
            if (!InPeriod(e)) { period = e.first; Filter(); }
            if (!InCategory(e)) { category = null; Filter(); }
            if (!shown.Contains(e)) { search.SetValueWithoutNotify(""); Filter(); }
            int i = shown.IndexOf(e);
            Show(e);
            list.SetSelectionWithoutNotify(new[] { i });
            list.ScrollToItem(i);
        }

        private static VisualElement MakeRow()
        {
            var row = new VisualElement().WithClass("encyclopedia-row");
            row.Add(new VisualElement { pickingMode = PickingMode.Ignore }.WithClass("encyclopedia-thumb"));
            var text = new VisualElement { pickingMode = PickingMode.Ignore }.WithClass("encyclopedia-row-text");
            text.Add(new Label { pickingMode = PickingMode.Ignore }.WithClass("encyclopedia-row-name"));
            text.Add(new Label { pickingMode = PickingMode.Ignore }.WithClass("encyclopedia-row-age"));
            row.Add(text);
            return row;
        }

        private void BindRow(VisualElement row, int index)
        {
            if (index < 0 || index >= shown.Count) return;
            var e = shown[index];
            var thumb = row.Q(className: "encyclopedia-thumb");
            var icon = e.icon != null ? e.icon : e.rowIcon;
            bool hasThumb = e.species != null || icon != null || e.picture != null || e.swatch != null;
            thumb.style.display = hasThumb ? DisplayStyle.Flex : DisplayStyle.None;
            thumb.userData = e;
            thumb.style.backgroundImage = e.species != null ? Picture(e.species)
                                        : icon != null ? new StyleBackground(icon) : new StyleBackground(StyleKeyword.None);
            thumb.style.backgroundColor = icon == null && e.picture == null && e.swatch is Color c ? new StyleColor(c) : new StyleColor(StyleKeyword.Null);
            thumb.EnableInClassList("icon", icon != null);
            if (e.species == null && icon == null && e.picture != null) Thumb(thumb, e);
            row.Q<Label>(className: "encyclopedia-row-name").text = e.name;
            var sub = row.Q<Label>(className: "encyclopedia-row-age");
            sub.text = e.sub ?? "";
            sub.style.display = string.IsNullOrEmpty(e.sub) ? DisplayStyle.None : DisplayStyle.Flex;
        }

        // The entry's picture once it is rendered (while its row still shows it); its swatch if none can be made
        private static void Thumb(VisualElement thumb, Entry e)
        {
            void Set(Texture tex)
            {
                if (thumb.userData != e) return;
                thumb.style.backgroundImage = ImageOf(tex);
                thumb.style.backgroundColor = tex == null && e.swatch is Color c ? new StyleColor(c) : new StyleColor(StyleKeyword.Null);
            }
            if (e.picture.Soon(Set, () => thumb.userData == e) is Texture now) Set(now);
        }

        private static StyleBackground ImageOf(Texture tex) => tex switch
        {
            RenderTexture rt => UnityEngine.UIElements.Background.FromRenderTexture(rt),
            Texture2D t      => UnityEngine.UIElements.Background.FromTexture2D(t),
            _                => new StyleBackground(StyleKeyword.None),
        };

        private static StyleBackground Picture(SpeciesDefinition def)
        {
            var tex = SpeciesPortraits.Painting(def);
            if (tex != null) return Background.FromTexture2D(tex);
            return SpeciesPortraits.Get(def) is RenderTexture rt ? Background.FromRenderTexture(rt) : new StyleBackground(StyleKeyword.None);
        }

        // ---------- Entry ----------

        private void Show(Entry e)
        {
            current = e;
            relatives.Clear();
            combatLabel.text = "";
            combatLabel.style.display = DisplayStyle.None;
            treeButtons.style.display = DisplayStyle.None;
            if (e == null)
            {
                nameLabel.text = scientificLabel.text = statsLabel.text = descriptionLabel.text = "";
                painting.style.display = DisplayStyle.None;
                return;
            }
            if (e.species != null) { ShowSpecies(e.species); return; }

            // an item's icon, a painting (filling the frame) or a rendered model
            var picture = e.icon != null ? e.icon : e.picture?.Now();
            painting.style.display = picture != null ? DisplayStyle.Flex : DisplayStyle.None;
            painting.style.backgroundImage = ImageOf(picture);
            painting.EnableInClassList("model-only", e.icon != null || e.picture is not { Painted: true });
            painting.EnableInClassList("icon", e.icon != null);
            painting.EnableInClassList("map", e.icon == null && e.picture is { Map: true });
            nameLabel.text = e.name;
            scientificLabel.text = "";
            var facts = e.facts?.Invoke() ?? e.sub ?? "";
            statsLabel.text = Linked(facts, e);
            statsLabel.style.display = string.IsNullOrEmpty(facts) ? DisplayStyle.None : DisplayStyle.Flex;
            descriptionLabel.text = Linked(e.description ?? "", e);
            // which animals have it, each a link to its entry, each rendered
            if (e.animals?.Invoke() is { Count: > 0 } have)
                AddRelatives(Loc.F("Animals with it ({0} species)", have.Count), have.Select(d => d.id));
        }

        private void ShowSpecies(SpeciesDefinition def)
        {
            painting.style.display = DisplayStyle.Flex;
            painting.style.backgroundImage = Picture(def);
            painting.EnableInClassList("model-only", SpeciesPortraits.Painting(def) == null);
            painting.EnableInClassList("icon", false);
            painting.EnableInClassList("map", false);
            nameLabel.text       = Loc.T(def.commonName);
            scientificLabel.text = def.scientificName ?? "";
            treeButtons.style.display = InGame == null || InGame() ? DisplayStyle.Flex : DisplayStyle.None;

            var lines = new List<string> { Loc.T(def.group), Span(def.firstAge, def.lastAge) };
            if (!string.IsNullOrEmpty(def.diet)) lines.Add(Loc.F("Diet: {0}", Loc.T(def.diet)));
            lines.Add(Diets.Describe(def, int.MaxValue));
            lines.AddRange(Diets.Enemies(def));
            if (Bioworks.For(def) is BioworkDefinition work)
                lines.Add(Loc.F("Builds: {0} ({1})", Loc.T(work.name), Bioworks.Effects(work)));
            var wrecks = Bioworks.All.Where(w => Bioworks.Wrecks(def, w)).Select(w => Loc.T(w.name)).ToList();
            if (wrecks.Count > 0) lines.Add(Loc.F("Wrecks: {0}", string.Join(", ", wrecks)));
            if (def.sizeCm > 0f) lines.Add(Loc.F("Size: {0}", AnimalPanel.SizeOf(def)));
            if (def.habitats is { Count: > 0 })
                lines.Add(Loc.F("Habitats: {0}", string.Join(", ", def.habitats.Select(AnimalPanel.HabitatName))));
            statsLabel.text = Linked(string.Join("\n", lines), null);
            statsLabel.style.display = DisplayStyle.Flex;
            // the fight in larger type
            var stats = CombatStats.Of(def);
            var combat = new List<string> { Loc.F("HP {0}  ·  Attack {1}  ·  Defense {2}  ·  Actions {3}", stats.hp, stats.attack, stats.defense, stats.moves) };
            var abilities = Abilities.Describe(def, false);
            if (abilities.Length > 0) combat.Add(abilities);
            combatLabel.text = Linked(string.Join("\n", combat), null);
            combatLabel.style.display = DisplayStyle.Flex;
            descriptionLabel.text = Linked(Loc.T(def.description), null);

            AddRelatives(Loc.T("Evolves from"), EvolutionData.To(def.id).Select(l => l.from));
            AddRelatives(Loc.T("Can evolve into"), EvolutionData.From(def.id).Select(l => l.to));
        }

        private void AddRelatives(string heading, IEnumerable<string> ids)
        {
            var defs = ids.Distinct().Select(GameDataLoader.GetSpecies).Where(d => d != null).ToList();
            if (defs.Count == 0) return;
            relatives.Add(new Label(heading).WithClass("age-section"));
            var row = new VisualElement().WithClass("encyclopedia-chips");
            foreach (var d in defs)
            {
                var target = Of(Tab.Animals).FirstOrDefault(x => x.species == d);
                if (target == null) continue;
                var chip = new Button(() => Open(Tab.Animals, target)).WithClass("encyclopedia-chip");
                chip.Add(new VisualElement { pickingMode = PickingMode.Ignore }.WithClass("encyclopedia-chip-thumb"));
                chip.Q(className: "encyclopedia-chip-thumb").style.backgroundImage = Picture(d);
                chip.Add(new Label(Loc.T(d.commonName)) { pickingMode = PickingMode.Ignore }.WithClass("encyclopedia-chip-name"));
                row.Add(chip);
            }
            relatives.Add(row);
        }

        // ---------- Links ----------

        private const string LinkColour = "#86C5EE"; // set off from the text's warm white, no underline

        // `text` with the names of other entries (the periods, realms, bioworks, natural disasters,
        // kinds of ground and landforms) made links to them: the first time each appears, not
        // `self`. Case doesn't matter; in scripts with spaces between words a name must be a
        // whole word (or a plural with -s/-es), in Chinese and Japanese it can stand anywhere.
        private string Linked(string text, Entry self)
        {
            if (string.IsNullOrEmpty(text)) return text;
            var targets = LinkTargets();
            var done = new HashSet<Entry>();
            var sb = new System.Text.StringBuilder(text.Length + 64);
            int i = 0;
            while (i < text.Length)
            {
                if (text[i] == '<') // a tag already there: copy it as it is
                {
                    int close = text.IndexOf('>', i);
                    if (close > i) { sb.Append(text, i, close - i + 1); i = close + 1; continue; }
                }
                int hit = -1, length = 0;
                if (i == 0 || !WordChar(text[i - 1]) || !WordChar(text[i]))
                    for (int t = 0; t < targets.Count; t++)
                    {
                        var (name, _, entry) = targets[t];
                        if (entry == self || done.Contains(entry) || name.Length > text.Length - i) continue;
                        if (string.Compare(text, i, name, 0, name.Length, StringComparison.OrdinalIgnoreCase) != 0) continue;
                        if (!WholeWord(text, i + name.Length, name)) continue;
                        hit = t; length = name.Length; break;
                    }
                if (hit < 0) { sb.Append(text[i]); i++; continue; }
                done.Add(targets[hit].entry);
                sb.Append("<link=\"").Append(hit).Append("\"><color=").Append(LinkColour).Append('>')
                  .Append(text, i, length).Append("</color></link>");
                i += length;
            }
            return sb.ToString();
        }

        // Letters of scripts that put spaces between words (not Chinese, Japanese or Korean, whose
        // words run on or take endings)
        private static bool WordChar(char c) => char.IsLetterOrDigit(c) && c < '\u2E80';

        private static bool WholeWord(string text, int end, string name)
        {
            if (!WordChar(name[name.Length - 1]) || end >= text.Length || !WordChar(text[end])) return true;
            // a plural: Deserts, Marshes
            int extra = text[end] is 's' or 'S' ? 1 : end + 1 < text.Length && text[end] is 'e' or 'E' && text[end + 1] is 's' or 'S' ? 2 : 0;
            return extra > 0 && (end + extra >= text.Length || !WordChar(text[end + extra]));
        }

        private List<(string text, Tab tab, Entry entry)> LinkTargets()
        {
            if (linkTargets != null) return linkTargets;
            linkTargets = new List<(string, Tab, Entry)>();
            foreach (var t in new[] { Tab.Periods, Tab.Realms, Tab.Bioworks, Tab.Disasters, Tab.Terrain })
                foreach (var e in Of(t))
                {
                    if (t == Tab.Realms && e.english == "What a realm is") continue;
                    foreach (var name in new[] { e.name, Loc.T(e.english ?? "") }.Distinct())
                        if (!string.IsNullOrWhiteSpace(name) && name.Trim().Length >= 2) linkTargets.Add((name.Trim(), t, e));
                }
            // the longest first, so Pink salt lake wins over Salt lake
            linkTargets = linkTargets.GroupBy(x => x.text, StringComparer.OrdinalIgnoreCase).Select(g => g.First())
                                     .OrderByDescending(x => x.text.Length).ToList();
            return linkTargets;
        }

        private void FollowLink(string id)
        {
            if (!int.TryParse(id, out int i) || linkTargets == null || i < 0 || i >= linkTargets.Count) return;
            var (_, t, entry) = linkTargets[i];
            Open(t, entry);
        }

        // `entry` of tab `t`, switching to that tab first if another is shown
        private void Open(Tab t, Entry entry)
        {
            if (t != tab)
            {
                if (current != null) picked[tab] = current;
                tab = t;
                current = null;
                BuildTabs();
                Filter();
            }
            Select(entry);
        }
    }
}
