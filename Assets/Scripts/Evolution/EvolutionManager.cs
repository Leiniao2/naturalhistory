using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Players;
using NaturalHistory.Progression;
using NaturalHistory.Territory;
using NaturalHistory.World;
using UnityEngine;

namespace NaturalHistory.Evolution
{
    // The Function (morphology) and Behavior (ethology) items one species has acquired.
    public class SpeciesTraits
    {
        public readonly HashSet<string> functions = new();
        public readonly HashSet<string> behaviors = new();
        // Items the player has switched off (EvolutionManager.SetOff, the trees' details strip): out
        // of the sets above, so they give nothing and cost no upkeep (Progression.Upkeep), and their
        // tasks never acquire them (TreeTasks) until switched back on. `shelved`: those of them the
        // species had, which come back at once when switched on
        public readonly HashSet<string> offFunctions = new();
        public readonly HashSet<string> offBehaviors = new();
        public readonly HashSet<string> shelvedFunctions = new();
        public readonly HashSet<string> shelvedBehaviors = new();
        // Abilities (World/Abilities) the species has taken in from what it engulfed (AnimalActions'
        // engulf), as early cells kept the bacteria that became their mitochondria (Abilities.Gained)
        public readonly HashSet<string> absorbed = new();
        // Species whose poison no longer takes hold of it (TraitEffects.poisonMemory: ColonyGroup.Poison)
        public readonly HashSet<string> immuneTo = new();
        // It has attacked an animal in warning colours and learnt: an AI or wild species then leaves
        // warning colours and their mimics alone (Combat.Shunned, Combat.Teach)
        public bool wary;
        // Special actions (World/AnimalActions) the species has learnt from another kind by mimicking
        // its sounds or taking on its colours (World/Imitation)
        public readonly HashSet<string> learnt = new();

        public HashSet<string> Items(bool isFunction)   => isFunction ? functions : behaviors;
        public HashSet<string> Off(bool isFunction)     => isFunction ? offFunctions : offBehaviors;
        public HashSet<string> Shelved(bool isFunction) => isFunction ? shelvedFunctions : shelvedBehaviors;
        public int Count => functions.Count + behaviors.Count; // what the upkeep counts

        // Items switched off that came into the sets anyway (given at birth, inherited, granted by
        // evolving): taken out again and shelved
        public void KeepOff()
        {
            foreach (bool isFunction in new[] { true, false })
                foreach (var id in Off(isFunction))
                    if (Items(isFunction).Remove(id)) Shelved(isFunction).Add(id);
        }
    }

    // One of a player's animal groups on the map (a "copy" of its species).
    public class OwnedCopy
    {
        public int player;              // Player.Index
        public string species;          // species.json id
        public ColonyGroup group;       // null (or destroyed) while the map's groups are being re-placed
        public HexCell cell;            // where it was last
        public int lastBred = -999;     // turn it last reproduced
        public int bornTurn = -1;       // turn it was born or evolved: no actions until the next (ColonyGroup.JustBorn)
        public int evolvedTurn = -1;    // turn it last evolved: once a turn, even when evolving takes no action (TraitEffects.freeEvolve)
        public CombatState combat;      // its group's HP and the turn's actions left while the group is re-spawned or saved (ColonyGroup.Stats)
        public bool JustBorn => group != null ? group.JustBorn : bornTurn >= 0 && bornTurn == (TurnManager.Instance != null ? TurnManager.Instance.CurrentTurn : 0);
    }

    // One line of the evolution requirements shown in the Evolution Tree panel
    public struct Requirement
    {
        public string text;
        public bool met;
        public Requirement(string text, bool met) { this.text = text; this.met = met; }
    }

    // Players' copies and what each species has evolved.
    //
    //  - Every species has its own Function and Behavior trees (SpeciesTraits); the trees on screen
    //    show the focused species (ProgressionManager.BindSpecies). Evolution Points are shared.
    //  - A copy evolves along a link in evolution.json once its species has acquired every item the
    //    link requires (items of the ORIGIN species' trees), the target's period has begun and the
    //    copy stands on or next to a tile the target can live on. Only that copy changes, for good;
    //    the new species inherits all the origin's items plus the link's granted ones, and what it
    //    acquires later doesn't flow back to the origin.
    //  - Once a player has evolved some copy from A into B, their other A copies can't become B (they
    //    can still evolve into other species). This is each player's own: what one player has evolved
    //    never stops another from evolving the same species, so no one can cut the others off from a
    //    branch of the tree by taking its key species first.
    //  - A copy can reproduce onto a free neighbouring tile once every ReproduceCooldown turns; that
    //    takes one of its actions for the turn (ColonyGroup.Stats) and EP by how strong the animal
    //    is (ReproduceCostOf).
    //  - The young, and a copy that has just evolved, can't act (move, attack, reproduce, evolve)
    //    until the next turn.
    //
    // TerritoryManager founds each player's first copy and asks this to re-place the copies whenever
    // SpeciesColonies rebuilds the map's groups (another period is shown).
    public class EvolutionManager : MonoBehaviour
    {
        public const int ReproduceCooldown = 3; // turns
        public const float ReproduceShare  = 1f / 3f; // Ediacaran EP per point of attack + defense + HP + moves (an Ediacaran protist's ≈ 9: 3 EP)

        public static EvolutionManager Instance { get; private set; }

        // Copies, items or focus changed
        public event Action Changed;
        public static event Action<Player, SpeciesDefinition, SpeciesDefinition, HexCell> Evolved; // any player's: owner, from, into, where (the turn log)

        public string FocusSpecies { get; private set; } // whose trees the Functions / Behaviors panels show
        public IReadOnlyList<OwnedCopy> Copies => copies;

        private readonly Dictionary<(int player, string species), SpeciesTraits> traits = new(); // each player's own, and the wild's
        private readonly List<OwnedCopy> copies = new();                    // every player's
        private readonly Dictionary<int, HashSet<string>> evolved = new();  // link keys each player (index) has used
        private int mapSeed;
        private SpeciesTraits legacyTraits; // tree items from a save made before species had their own trees

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<EvolutionManager>() != null) return;
            new GameObject("EvolutionManager").AddComponent<EvolutionManager>();
        }

        private void Awake()
        {
            if (Instance != null && Instance != this) { Destroy(gameObject); return; }
            Instance = this;
        }

        private void Start()
        {
            if (GameDataLoader.Species == null) GameDataLoader.Initialize();
            if (HexGrid.Instance != null) HexGrid.Instance.Generated += OnMapGenerated;
            if (PlayerManager.Instance != null) PlayerManager.Instance.PlayersChanged += ResetGame;
        }

        private void OnDestroy()
        {
            if (HexGrid.Instance != null) HexGrid.Instance.Generated -= OnMapGenerated;
            if (PlayerManager.Instance != null) PlayerManager.Instance.PlayersChanged -= ResetGame;
            if (Instance == this) Instance = null;
        }

        // A different map is a different game (loading a save restores everything right after)
        private void OnMapGenerated()
        {
            if (HexGrid.Instance.WorldSeed == mapSeed) return;
            mapSeed = HexGrid.Instance.WorldSeed;
            ResetGame();
        }

        private void ResetGame()
        {
            traits.Clear();
            copies.Clear();
            evolved.Clear();
            everOwned.Clear();
            legacyTraits = null;
            FocusSpecies = null;
            ProgressionManager.Instance?.BindSpecies(null, new HashSet<string>(), new HashSet<string>());
            Changed?.Invoke();
        }

        private static Player Human => PlayerManager.Instance != null ? PlayerManager.Instance.Human : null;
        private static int CurrentTurn => TurnManager.Instance != null ? TurnManager.Instance.CurrentTurn : 0;

        // Evolving costs the human player EP (the trees' points, ProgressionManager), so EP set the pace of
        // evolution. The price is the size of the step: a close relative in the same group is cheap
        // (SmallStep), a new group dearer (NewGroup), and each item the step grants dearer still
        // (PerGrant): a game starts with 20 EP and earns 5 a turn from turn 2, so the first steps
        // (12–20 EP) come within a few turns. Prices grow with the periods (EpCosts).
        public const int SmallStep = 6, NewGroup = 12, PerGrant = 4; // EP in the Ediacaran
        public static int EvolveCostOf(EvolutionLink link)
        {
            var from = GameDataLoader.GetSpecies(link.from);
            var to   = GameDataLoader.GetSpecies(link.to);
            int cost = from != null && to != null && from.group == to.group ? SmallStep : NewGroup;
            cost += PerGrant * ((link.grantFunctions?.Count ?? 0) + (link.grantBehaviors?.Count ?? 0));
            return EpCosts.Of(cost);
        }
        // What evolving a copy along `link` costs its player: less with the species' items
        // (TraitEffects.evolveDiscount) and, for a copy on the map, its player's realm abilities where it stands
        public static int EvolveCostFor(OwnedCopy copy, EvolutionLink link)
        {
            if (copy != null && RealmAbilities.FreeEvolving(copy.player)) return 0; // putorana_plateau: the turn after a disaster
            if (copy != null && RealmAbilities.FreeRadiation(copy.player, link.from)) return 0; // rhynie_chert: its species evolved already this turn
            if (copy?.group != null && RealmAbilities.IslandEvolving(copy.group)) return 0; // island_radiation: on a small island
            if (copy?.group != null && RealmAbilities.FragmentEvolving(copy.group)) return 0; // fragment_of_gondwana: no rival within 5 tiles
            if (copy?.group != null && RealmAbilities.RingFireEvolving(copy.group)) return 0; // ring_of_fire: by a volcano or vent
            int cost = EvolveCostBefore(copy, link);
            var effects = copy?.group != null && copy.species == link.from ? TraitBonuses.Effects(copy.group)
                        : TraitBonuses.Effects(GameDataLoader.GetSpecies(link.from), copy != null ? copy.player : -1);
            return effects.evolveHalf ? Mathf.Max(1, Mathf.CeilToInt(cost * 0.5f)) : cost; // an item's signature effect
        }

        private static int EvolveCostBefore(OwnedCopy copy, EvolutionLink link) =>
            copy?.group != null && copy.species == link.from
                ? TraitBonuses.Discounted(EvolveCostOf(link), TraitBonuses.Effects(copy.group).evolveDiscount)
                : TraitBonuses.Discounted(EvolveCostOf(link), GameDataLoader.GetSpecies(link.from), copy != null ? copy.player : -1);
        // Only the human player has EP; other players' copies evolve without paying
        private static bool PaysEP(OwnedCopy copy) => copy == null || (Human != null && copy.player == Human.Index);

        // The EP a copy's player has: the human's (ProgressionManager), an AI player's (AiPlayers)
        private static bool IsAi(OwnedCopy copy) => copy != null && !PaysEP(copy) && AiPlayers.Instance != null;
        private static int PointsFor(OwnedCopy copy) =>
            IsAi(copy) ? AiPlayers.Instance.Points(copy.player) : ProgressionManager.Instance != null ? ProgressionManager.Instance.EvolutionPoints : 0;
        private static void Spend(OwnedCopy copy, int amount)
        {
            if (IsAi(copy)) AiPlayers.Instance.Spend(copy.player, amount);
            else if (PaysEP(copy)) ProgressionManager.Instance?.SpendPoints(amount);
        }

        // ---------- Species items ----------

        // Each player has their own items for each species: what one player's species acquires (the
        // human, an AI player) is theirs alone, their groups of it have it and no one else's do. The
        // wild (WildPlayer) has a set of its own, the items its species are born with: it doesn't
        // acquire items itself.
        public const int WildPlayer = -2;
        // The wild as one player for what it learns (World/Imitation): one set for all its species,
        // TraitsOf(WildPlayer, WildShared), saved with the players' (the wild's per-species sets
        // are only what each is born with, and aren't)
        public const string WildShared = "wild";

        // `player`: the player's index; -1 the human's, WildPlayer the wild's
        public SpeciesTraits TraitsOf(int player, string speciesId)
        {
            if (string.IsNullOrEmpty(speciesId)) return null;
            var key = (Whose(player), speciesId);
            if (traits.TryGetValue(key, out var t)) return Innate(t, speciesId);
            t = NewTraits(speciesId);
            traits[key] = t;
            return t;
        }
        private static int Whose(int player) => player == -1 ? (Human != null ? Human.Index : 0) : player;

        private SpeciesTraits TraitsFor(OwnedCopy copy, string speciesId) => TraitsOf(copy?.player ?? -1, speciesId);

        // The human player's items of the species, starting with the free root items it can have.
        public SpeciesTraits TraitsOf(string speciesId) => TraitsOf(-1, speciesId);

        private static SpeciesTraits NewTraits(string speciesId)
        {
            var t = new SpeciesTraits();
            var def = GameDataLoader.GetSpecies(speciesId);
            var progression = ProgressionManager.Instance;
            if (progression != null)
            {
                foreach (var n in progression.Morphology.StartingNodes)
                    if (EvolutionData.CanAcquire(def, n, true)) t.functions.Add(n.id);
                foreach (var n in progression.Ethology.StartingNodes)
                    if (EvolutionData.CanAcquire(def, n, false)) t.behaviors.Add(n.id);
            }
            return Innate(t, speciesId);
        }

        // ---------- Innate items ----------

        // Items a species has from the start, as its real counterpart does (EvolutionData.Innate:
        // hair and milk for a mammal, feathers and incubation for a bird, a silk trap for an orb
        // weaver...), plus the items that unlock its abilities (World/Abilities) and the foraging
        // of its diet: each with every prerequisite it can have, if its period has begun by the
        // species' first period. Given once to each set of items, so a starting animal, an evolved
        // one and the species of a loaded game all have them; what is bought later adds to them.
        private static readonly HashSet<SpeciesTraits> innateGiven = new();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetInnate() => innateGiven.Clear();

        private static SpeciesTraits Innate(SpeciesTraits t, string speciesId)
        {
            if (t == null || innateGiven.Contains(t)) return t;
            var def = GameDataLoader.GetSpecies(speciesId);
            var progression = ProgressionManager.Instance;
            if (def == null || progression == null) return t; // trees not loaded yet: try again later
            innateGiven.Add(t);
            var (functions, behaviors) = InnateItems(def, progression);
            foreach (var id in functions) Have(progression.Morphology, def, id, true, t.functions);
            foreach (var id in behaviors) Have(progression.Ethology, def, id, false, t.behaviors);
            ClearEssentialOff(t, speciesId);
            t.KeepOff(); // (a loaded game's species: what the player switched off stays off)
            return t;
        }

        // The items the species is born with, before their prerequisites: its clade's and genes'
        // (EvolutionData.Innate), the ones its abilities need and the foraging of its diet
        private static (List<string> functions, List<string> behaviors) InnateItems(SpeciesDefinition def, ProgressionManager progression)
        {
            var (functions, behaviors) = EvolutionData.Innate(def);
            foreach (var ability in Abilities.Of(def))
            {
                var unlock = ability.unlockFunctions.FirstOrDefault(id => Have(progression.Morphology, def, id, true, null));
                if (unlock != null) functions.Add(unlock);
                else if (ability.unlockBehaviors.FirstOrDefault(id => Have(progression.Ethology, def, id, false, null)) is string b) behaviors.Add(b);
            }
            switch (def.diet)
            {
                case "Carnivore":     behaviors.Add("active_predation"); break;
                case "Herbivore":     behaviors.Add("plant_feeding"); break;
                case "Omnivore":      behaviors.Add("omnivory_node"); break;
                case "Scavenger":
                case "Detritivore":   behaviors.Add("scavenging"); break;
                case "Filter feeder": functions.Add("filter_apparatus"); break;
            }
            return (functions, behaviors);
        }

        // ---------- Essential items ----------

        // The items that make the species what it is, which the player can't switch off (SetOff): its
        // body plan (the free root items it can have), what real members of its clade are known for and
        // its genes give it, what its abilities need and the foraging of its diet (InnateItems). Shown
        // in its trees like any other, the switch disabled. What it acquires later by tasks can go.
        private static readonly Dictionary<string, (HashSet<string> f, HashSet<string> b)> essential = new();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetEssential() => essential.Clear();

        public static bool IsEssential(string speciesId, string id, bool isFunction)
        {
            if (string.IsNullOrEmpty(speciesId) || string.IsNullOrEmpty(id)) return false;
            if (!essential.TryGetValue(speciesId, out var e))
            {
                var def = GameDataLoader.GetSpecies(speciesId);
                var progression = ProgressionManager.Instance;
                if (def == null || progression == null) return false; // trees not loaded yet: ask again later
                e = (new HashSet<string>(), new HashSet<string>());
                foreach (var n in progression.Morphology.StartingNodes) if (EvolutionData.CanAcquire(def, n, true)) e.f.Add(n.id);
                foreach (var n in progression.Ethology.StartingNodes)   if (EvolutionData.CanAcquire(def, n, false)) e.b.Add(n.id);
                var (functions, behaviors) = InnateItems(def, progression);
                foreach (var f in functions) if (Have(progression.Morphology, def, f, true, null)) e.f.Add(f);
                foreach (var b in behaviors) if (Have(progression.Ethology, def, b, false, null)) e.b.Add(b);
                essential[speciesId] = e;
            }
            return (isFunction ? e.f : e.b).Contains(id);
        }

        // Essential items switched off before they were (older saves) or inherited switched off: back on
        private static void ClearEssentialOff(SpeciesTraits t, string speciesId)
        {
            foreach (bool isFunction in new[] { true, false })
                foreach (var id in t.Off(isFunction).Where(id => IsEssential(speciesId, id, isFunction)).ToList())
                {
                    t.Off(isFunction).Remove(id);
                    if (t.Shelved(isFunction).Remove(id)) t.Items(isFunction).Add(id);
                }
        }

        // Whether the species can have item `id` with its prerequisites (items belong to no period:
        // what decides is the species, EvolutionData.CanAcquire); adds them all to
        // `into` (null: only checks). A prerequisite its body plan can never have doesn't hold it
        // back (EvolutionData.Blocks).
        private static bool Have(ProgressionTree tree, SpeciesDefinition def, string id, bool isFunction, HashSet<string> into, int depth = 0)
        {
            var node = tree.Get(id);
            if (node == null || depth > 30 || !EvolutionData.CanAcquire(def, node, isFunction)) return false;
            if (into != null && into.Contains(id)) return true;
            foreach (var pre in node.prerequisites)
            {
                var p = tree.Get(pre);
                if (p != null && EvolutionData.Blocks(def, p, isFunction) && !Have(tree, def, pre, isFunction, into, depth + 1)) return false;
            }
            into?.Add(id);
            return true;
        }

        // Show this species in the Functions / Behaviors trees
        public void Focus(string speciesId)
        {
            if (string.IsNullOrEmpty(speciesId) || speciesId == FocusSpecies) return;
            var def = GameDataLoader.GetSpecies(speciesId);
            if (def == null) return;
            FocusSpecies = speciesId;
            var t = TraitsOf(speciesId);
            ProgressionManager.Instance?.BindSpecies(def, t.functions, t.behaviors);
            Changed?.Invoke();
        }

        // Switches one of the species' items off or back on (the trees' details strip). Off, it leaves
        // the species' items, so it gives nothing and costs no upkeep (Progression.Upkeep), and its
        // task never acquires it; it is drawn black. On, it comes back at once if the species had it,
        // otherwise its task may acquire it again. The human's items: for their groups of it.
        public void SetOff(string speciesId, string id, bool isFunction, bool off)
        {
            var t = TraitsOf(speciesId);
            if (t == null || string.IsNullOrEmpty(id)) return;
            if (off && IsEssential(speciesId, id, isFunction)) return; // what makes the species what it is stays
            if (off)
            {
                if (!t.Off(isFunction).Add(id)) return;
                if (t.Items(isFunction).Remove(id))
                {
                    t.Shelved(isFunction).Add(id);
                    RealmAbilities.SwitchedOff(Human, speciesId, id, isFunction); // long_isolation: one of the same kind instead
                }
            }
            else
            {
                if (!t.Off(isFunction).Remove(id)) return;
                if (t.Shelved(isFunction).Remove(id)) t.Items(isFunction).Add(id);
                TreeTasks.Recheck(Human != null ? Human.Index : -1, speciesId); // a task already done acquires it
            }
            Debug.Log($"[Evolution] {speciesId}: {id} switched {(off ? "off" : "on")}");
            ProgressionManager.Instance?.ItemsAcquired(); // the trees, bonuses and upkeep refresh
            Changed?.Invoke();
        }

        public bool IsOff(string speciesId, string id, bool isFunction) =>
            !string.IsNullOrEmpty(speciesId) && traits.TryGetValue((Whose(-1), speciesId), out var t) && t.Off(isFunction).Contains(id);

        // ---------- Copies ----------

        public IEnumerable<OwnedCopy> CopiesOf(Player player) => player == null ? Enumerable.Empty<OwnedCopy>() : copies.Where(c => c.player == player.Index);
        public bool HasCopies(Player player) => player != null && copies.Any(c => c.player == player.Index);
        public OwnedCopy CopyOf(ColonyGroup group) => group == null ? null : copies.FirstOrDefault(c => c.group == group);
        public bool HumanOwns(string speciesId) => CopiesOf(Human).Any(c => c.species == speciesId);
        public IEnumerable<string> HumanSpecies => CopiesOf(Human).Select(c => c.species).Distinct();

        // A player holds at most this many species at once in the Ediacaran, and one more for each
        // period after it (24 in the Quaternary), whichever period the game began in; with
        // garden_of_species more again (RealmAbilities.ExtraSpecies), and more for some biological
        // wonders (WonderRewards)
        public const int BaseSpecies = 12;
        public static int SpeciesCap(int player) =>
            BaseSpecies + EpCosts.Period + RealmAbilities.ExtraSpecies(player) + WonderRewards.SpeciesCap(player);
        public int SpeciesCount(int player) => copies.Where(c => c.player == player).Select(c => c.species).Distinct().Count();
        // Whether `player` can take on `speciesId` without going over MaxSpecies (`leaving`: a species
        // one of its groups turns away from, gone if that was its last group)
        // ... for a group coming over to `player` (taken over, tamed, joining): always for the wild (null)
        public bool HasRoomFor(Player player, ColonyGroup incoming) =>
            player == null || incoming?.Definition == null || HasRoomFor(player.Index, incoming.Definition.id);
        public bool HasRoomFor(int player, string speciesId, OwnedCopy leaving = null)
        {
            if (copies.Any(c => c.player == player && c.species == speciesId)) return true;
            int count = SpeciesCount(player);
            if (leaving != null && !copies.Any(c => c != leaving && c.player == player && c.species == leaving.species)) count--;
            return count < SpeciesCap(player);
        }

        // A copy wiped out in combat (World/Combat): it's gone for good; what its species evolved stays
        public void RemoveCopy(ColonyGroup group)
        {
            if (group == null || copies.RemoveAll(c => c.group == group) == 0) return;
            if (FocusSpecies != null && !CopiesOf(Human).Any(c => c.species == FocusSpecies))
            {
                FocusSpecies = null; // the trees move on to another species of yours, if any
                var next = HumanSpecies.FirstOrDefault();
                if (next != null) Focus(next);
            }
            Changed?.Invoke();
        }

        // A group going over to another side (a much bigger animal took its tile: SpeciesColonies.TakeOver):
        // no longer its old player's copy, and a new copy of its new player's (none for the wild)
        public void ChangeOwner(ColonyGroup group, Player to)
        {
            if (group == null) return;
            RemoveCopy(group);
            group.Owner = to;
            group.Stationed = false;
            if (to != null) RegisterFounder(to, group);
        }

        // A player's first copy, founded by TerritoryManager (`announce` false: placed by the game
        // itself, so its endless_forms items come without a message)
        public void RegisterFounder(Player player, ColonyGroup group, bool announce = true)
        {
            if (player == null || group == null || group.Definition == null) return;
            var copy = new OwnedCopy { player = player.Index, species = group.Definition.id, group = group, cell = group.Cell };
            copies.Add(copy);
            Track(copy);
            NoteOwned(copy);
            if (player.IsHuman && legacyTraits != null)
            {
                var t = TraitsOf(copy.species);
                t.functions.UnionWith(legacyTraits.functions);
                t.behaviors.UnionWith(legacyTraits.behaviors);
                legacyTraits = null;
            }
            if (player.IsHuman && FocusSpecies == null) Focus(copy.species);
            RealmAbilities.NewIndividual(player, copy.species, announce);
            Changed?.Invoke();
        }

        // Puts back every copy of the player whose group is gone (the map's groups were rebuilt, as
        // when another period begins): a new period keeps the players' animals and territory, only
        // the land and the wild animals change. Each copy goes back on its last tile if that is free
        // and fits, else the nearest such tile (the coast may have moved), else one of `fallback`.
        // A player's species lives on even past the period it died out in. Returns the groups spawned.
        public List<ColonyGroup> Respawn(Player player, IReadOnlyList<HexCell> fallback)
        {
            var spawned = new List<ColonyGroup>();
            var colonies = SpeciesColonies.Instance;
            if (player == null || colonies == null) return spawned;
            int i = 0;
            foreach (var copy in copies.Where(c => c.player == player.Index).ToList())
            {
                i++;
                // a group the map has just cleared away is only destroyed at the end of the frame
                if (copy.group != null && colonies.Groups.Contains(copy.group)) { copy.group.Owner = player; continue; }
                copy.group = null;
                var def = GameDataLoader.GetSpecies(copy.species);
                if (def == null) continue;
                // Not yet evolved in the period the map shows (the admin bar jumped back in time): keep
                // the copy, but only put it back on the map once its period comes round again
                if (!HasAppeared(def, RealmAbilities.PeriodsAhead(player, def))) continue;
                var cell = FreeCellNear(def, copy.cell, RespawnReach, player) ?? fallback?.FirstOrDefault(c => IsFree(def, c, player));
                if (cell == null) { Debug.Log($"[Evolution] No room to put back {player.Name}'s {def.commonName}."); continue; }
                var group = colonies.SpawnColony(def, cell, player, Seed(player.Index, i));
                if (group == null) continue;
                copy.group = group;
                copy.cell  = cell;
                group.BornTurn = copy.bornTurn;
                group.RestoreCombat(copy.combat); // the same HP and actions left as before the map was rebuilt
                Track(copy);
                spawned.Add(group);
            }
            if (spawned.Count > 0) Changed?.Invoke();
            return spawned;
        }

        private void Track(OwnedCopy copy)
        {
            if (copy.group == null) return;
            copy.group.Arrived += g =>
            {
                if (copy.group == g) copy.cell = g.Cell;
            };
        }

        private int Seed(int player, int index) => (HexGrid.Instance != null ? HexGrid.Instance.WorldSeed : 0) ^ (player * 7919) ^ (index * 104729);

        // where it can move, its niche there free, and no other side's group in the layer of the tile it would live in (one side a layer of a tile)
        private static bool IsFree(SpeciesDefinition def, HexCell cell, Player owner) =>
            cell != null && ColonyGroup.CanPlace(def, cell, owner) && SpeciesColonies.Instance.GroupAt(cell, Niches.Of(def, cell)) == null
            && !SpeciesColonies.Instance.HeldByOther(cell, owner, def);

        // Nearest free habitat tile within `radius` steps of `from` (including `from`)
        private const int RespawnReach = 8; // tiles: how far a copy may be moved if its tile no longer suits it

        private static bool HasAppeared(SpeciesDefinition def, int ahead = 0) =>
            HexGrid.Instance == null || !Enum.TryParse(def.firstAge, true, out GeologicalAge first) || (int)HexGrid.Instance.DisplayedAge + ahead >= (int)first;

        private static HexCell FreeCellNear(SpeciesDefinition def, HexCell from, int radius, Player owner)
        {
            var grid = HexGrid.Instance;
            if (from == null || grid == null) return null;
            for (int r = 0; r <= radius; r++)
                foreach (var c in grid.GetCellsInRange(from, r))
                    if (c.Coordinates.DistanceTo(from.Coordinates) == r && IsFree(def, c, owner)) return c;
            return null;
        }

        // ---------- Reappear ----------
        //
        // The human player can bring a species back (Reappear) when they have none of it now, its
        // period has begun, and either they once had it, or it is one of the tree's key species
        // (EvolutionData.KeySpecies: the first of each major group, the landmarks, and the first species
        // of each of the Evolution Tree's group tiles) or one of the
        // tree's three roots (EvolutionData.IsRoot), so a branch the
        // game has moved past isn't closed to them for good. It comes back as one group on or near one
        // of their habitat centers, with its own period's numbers (weaker than later animals). A
        // species once had costs the sum of its combat stats (attack + defense + HP + moves, as they
        // stand in its period: CombatStats); a key species or root never had costs ReappearBase EP and
        // ReappearPerBranch more for each species that comes straight from it, in the period's EP (EpCosts).

        public const int ReappearBase = 24, ReappearPerBranch = 4; // EP in the Ediacaran

        private readonly HashSet<string> everOwned = new(); // species the human player has ever had

        private void NoteOwned(OwnedCopy copy)
        {
            if (copy != null && Human != null && copy.player == Human.Index && !string.IsNullOrEmpty(copy.species)) everOwned.Add(copy.species);
        }

        public bool EverOwned(string speciesId) => speciesId != null && everOwned.Contains(speciesId);

        // Died out before the period the game is in (or before the present day)
        public static bool IsExtinct(SpeciesDefinition def)
        {
            if (def == null || !Enum.TryParse(def.lastAge, true, out GeologicalAge last)) return false;
            var ages = AgeManager.Instance;
            return ages != null && (ages.IsPresentDay || ages.CurrentAge > last);
        }

        private int BaseReappearCost(string speciesId)
        {
            if (EverOwned(speciesId))
            {
                var s = CombatStats.Of(GameDataLoader.GetSpecies(speciesId));
                return s.attack + s.defense + s.hp + s.moves;
            }
            return EpCosts.Of(ReappearBase + ReappearPerBranch * EvolutionData.From(speciesId).Count());
        }
        // baltic_amber brings species back for twice the EP
        // ... and lazarus_taxa once each period for nothing
        public int ReappearCost(string speciesId) =>
            RealmAbilities.FreeReappear(Human) ? 0 : BaseReappearCost(speciesId) * (RealmAbilities.Has(Human, RealmAbilities.AmberPast) ? 2 : 1);

        // None of it now, its period has come, and once had, or a (playable) key species or root of
        // the tree whose first period is over (one that has only just appeared can't be called back
        // yet: it isn't gone), or one of an earlier period another player or the wild has (uralian_seaway);
        // with relict_ark none of an earlier period
        public bool CanReappear(string speciesId) =>
            GameDataLoader.GetSpecies(speciesId) is { } def && HasAppeared(def, RealmAbilities.PeriodsAhead(Human, def)) && !HumanOwns(speciesId)
            && !(RealmAbilities.Has(Human, RealmAbilities.RelictArk) && HasAppeared(def, -1))
            && (EverOwned(speciesId) || ((KeyOfPast(def) || OthersHave(speciesId) || AmberOld(def)) && def.playable && SpeciesColonies.HasModel(def)));

        // baltic_amber: any species that first appeared three periods or more before the one the game is in
        private bool AmberOld(SpeciesDefinition def) =>
            Human != null && RealmAbilities.Has(Human, RealmAbilities.AmberPast) && HasAppeared(def, -3);

        // A key species or root of the tree, in a later period than its first (HasAppeared a period back)
        private static bool KeyOfPast(SpeciesDefinition def) =>
            (EvolutionData.IsKeySpecies(def.id) || EvolutionData.IsRoot(def.id)) && HasAppeared(def, -1);

        // uralian_seaway: a species another player or the wild has on the map now, if it first
        // appeared before the period the game is in (not one of this period's newcomers)
        private bool OthersHave(string speciesId) =>
            Human != null && RealmAbilities.Has(Human, RealmAbilities.OthersReappear)
            && GameDataLoader.GetSpecies(speciesId) is { } def && HasAppeared(def, -1)
            && SpeciesColonies.Instance != null
            && SpeciesColonies.Instance.Groups.Any(g => g != null && g.Owner != Human && g.Definition?.id == speciesId);

        // Where it would come back: on one of the human's habitat centers, whatever its habitat and
        // food (the center keeps it: ColonyGroup.CanSettleOnCenter), as long as it can be there at all
        // (water for swimmers, land for walkers) and nothing of its niche is there; else on a free
        // tile around one (2 tiles) that suits it and has its food
        // (`player`: another player's, for BringBack; the human's if null)
        public HexCell ReappearCell(string speciesId, Player player = null)
        {
            var def = GameDataLoader.GetSpecies(speciesId);
            var territory = TerritoryManager.Instance;
            var grid = HexGrid.Instance;
            player ??= Human;
            if (def == null || territory == null || grid == null || player == null) return null;
            var centers = territory.Centers.Where(c => c.Owner == player && c.Cell != null).ToList();
            foreach (var center in centers)
                if (ColonyGroup.CanSettleOnCenter(def, center.Cell) && SpeciesColonies.Instance.GroupAt(center.Cell, Niches.Of(def, center.Cell)) == null
                    && !SpeciesColonies.Instance.HeldByOther(center.Cell, player, def))
                    return center.Cell;
            foreach (var center in centers)
                for (int r = 0; r <= 2; r++)
                    foreach (var cell in grid.GetCellsInRange(center.Cell, r))
                        if (cell.Coordinates.DistanceTo(center.Cell.Coordinates) == r && IsFree(def, cell, player) && FoodWeb.HasFood(def, cell, SpeciesColonies.Instance, null))
                            return cell;
            return null;
        }

        // extinction_survivors (RealmAbilities): a group of `def` joins `player` for nothing, where
        // Reappear would put it; false if they have no room for another species or it has no tile
        public bool BringBack(Player player, SpeciesDefinition def)
        {
            if (player == null || def == null || SpeciesColonies.Instance == null || !HasRoomFor(player.Index, def.id)) return false;
            var cell = ReappearCell(def.id, player);
            if (cell == null) return false;
            var group = SpeciesColonies.Instance.SpawnColony(def, cell, player, Seed(player.Index, copies.Count + 11) ^ CurrentTurn);
            if (group == null) return false;
            group.BornTurn = CurrentTurn;
            RegisterFounder(player, group);
            TerritoryManager.Instance?.Refresh();
            return true;
        }

        public bool Reappear(string speciesId, out string message)
        {
            message = null;
            var def = GameDataLoader.GetSpecies(speciesId);
            if (def == null || !CanReappear(speciesId)) { message = Loc.T("Nothing to bring back"); return false; }
            if (!HasRoomFor(Human.Index, speciesId)) { message = Loc.F("At most {0} species at once", SpeciesCap(Human.Index)); return false; }
            int cost = ReappearCost(speciesId), ep = PointsFor(null);
            if (ep < cost) { message = Loc.F("Needs {0} EP (you have {1})", cost, ep); return false; }
            var cell = ReappearCell(speciesId);
            if (cell == null) { message = Loc.F("No free {0} on or near your habitat centers", HabitatText(def)); return false; }
            var group = SpeciesColonies.Instance.SpawnColony(def, cell, Human, Seed(Human.Index, copies.Count + 7) ^ CurrentTurn);
            if (group == null) { message = Loc.T("Couldn't place it"); return false; }
            Spend(null, cost);
            RealmAbilities.Reappeared(Human); // lazarus_taxa: the period's free one used
            group.BornTurn = CurrentTurn;
            RegisterFounder(Human, group);
            TerritoryManager.Instance?.Refresh();
            message = Loc.F("The {0} reappears (−{1} EP)", Loc.T(def.commonName), cost);
            Changed?.Invoke();
            return true;
        }

        // ---------- Reproduce ----------

        public int TurnsUntilReproduce(OwnedCopy copy) =>
            copy == null ? 0
            : Calving(copy) ? (copy.JustBorn || BredThisTurn(copy) ? 1 : 0) // calving_season: no cooldown, one birth a turn
            : BreedEffects(copy).breedEveryTurn ? (copy.JustBorn || copy.lastBred == CurrentTurn ? 1 : 0) // an item: no cooldown, each group once a turn
            : Mathf.Max(copy.JustBorn ? 1 : 0, copy.lastBred + Abilities.ReproduceCooldown(copy.group, ReproduceCooldown) - CurrentTurn);

        // calving_season (RealmAbilities.CalvingSeason): the turn each player last had a young the
        // ordinary way (Reproduce); not saved, a loaded game starts the turn afresh
        private readonly Dictionary<int, int> birthTurn = new();
        private static bool Calving(OwnedCopy copy) => copy?.group?.Owner != null && RealmAbilities.Has(copy.group.Owner, RealmAbilities.CalvingSeason);
        private bool BredThisTurn(OwnedCopy copy) => birthTurn.TryGetValue(copy.player, out int t) && t == CurrentTurn;

        // The free neighbouring tiles the species can live on, the player's own territory first; with
        // the rafting realm ability (RealmAbilities.AcrossWater) also those across a water tile, after them
        public List<HexCell> ReproduceCells(OwnedCopy copy)
        {
            if (copy?.group == null || copy.group.Cell == null) return new List<HexCell>();
            var def = GameDataLoader.GetSpecies(copy.species);
            var territory = TerritoryManager.Instance;
            var cells = HexGrid.Instance.GetNeighbors(copy.group.Cell)
                .Where(c => IsFree(def, c, copy.group.Owner))
                .OrderByDescending(c => territory != null && territory.OwnerOf(c, Niches.HoldLayer(def, c))?.Index == copy.player)
                .ToList();
            if (RealmAbilities.Share(copy.group.Owner, RealmAbilities.Rafting) > 0f)
                cells.AddRange(RealmAbilities.AcrossWater(copy.group.Cell).Where(c => IsFree(def, c, copy.group.Owner)));
            // an item's (TraitEffects.breedRange: drifting larvae, swarms): also two tiles away, after them
            if (BreedEffects(copy).breedRange)
                cells.AddRange(HexGrid.Instance.GetNeighbors(copy.group.Cell).Where(n => n != null)
                    .SelectMany(n => HexGrid.Instance.GetNeighbors(n)).Where(c => c != null && c != copy.group.Cell && IsFree(def, c, copy.group.Owner)));
            // holarctic: also on or next to any of the player's habitat centers
            cells.AddRange(RealmAbilities.AtCenters(copy.group.Owner).Where(c => !cells.Contains(c) && IsFree(def, c, copy.group.Owner)));
            return cells.Distinct().ToList();
        }

        public HexCell ReproduceCell(OwnedCopy copy) => ReproduceCells(copy).FirstOrDefault();

        public bool CanAffordReproduce(OwnedCopy copy) =>
            !(PaysEP(copy) || IsAi(copy)) || PointsFor(copy) >= ReproduceCostFor(copy);

        // The species' items can make births cheaper (TraitEffects.breedDiscount), and so can its
        // player's realm abilities where the copy stands: the share saved builds up over the births,
        // so at 25% off every fourth one is free
        private readonly Dictionary<(int player, string species), float> breedSaved = new();
        private static TraitEffects BreedEffects(OwnedCopy copy) =>
            copy == null ? new TraitEffects()
            : copy.group != null ? TraitBonuses.Effects(copy.group)
            : TraitBonuses.Effects(GameDataLoader.GetSpecies(copy.species), copy.player);

        // Whether reproducing takes the copy no action (TraitEffects.freeBreed)
        public bool BreedsFree(OwnedCopy copy) => BreedEffects(copy).freeBreed;

        // A birth's price before discounts: ReproduceShare EP for each point of the animal's attack,
        // defense, HP and moves, its items' bonuses included. Its numbers grow with their period
        // (CombatStats.Era) and EP with the current one (EpCosts), so the sum is taken as the period's
        // own (over CombatStats.EraAt) and priced in its EP: a strong animal costs more than a weak
        // one of the same period, and a birth costs about the same share of the income in any period.
        public static float ReproduceCostOf(CombatStats s)
        {
            int period = EpCosts.Period;
            float points = (s.attack + s.defense + s.hp) / CombatStats.EraAt(period) + s.moves;
            return Mathf.Max(1f, ReproduceShare * points * EpCosts.Factor);
        }

        private float BaseReproduceCost(OwnedCopy copy)
        {
            if (copy.group != null) return ReproduceCostOf(copy.group.Stats);
            var def = GameDataLoader.GetSpecies(copy.species);
            var owner = PlayerManager.Instance != null ? PlayerManager.Instance.Players.FirstOrDefault(p => p.Index == copy.player) : null;
            var s = CombatStats.Of(def);
            var b = TraitBonuses.For(def, owner);
            return ReproduceCostOf(new CombatStats { attack = s.attack + b.attack, defense = s.defense + b.defense, hp = s.hp + b.hp, moves = s.moves + b.moves });
        }

        public int ReproduceCostFor(OwnedCopy copy)
        {
            if (copy == null) return 1;
            float full = BaseReproduceCost(copy);
            float off = BreedEffects(copy).breedDiscount;
            if (off <= 0f) return Mathf.Max(1, Mathf.RoundToInt(full));
            breedSaved.TryGetValue((copy.player, copy.species), out float saved);
            return Mathf.Max(0, Mathf.CeilToInt(full * (1f - off) - saved - 0.0001f));
        }

        private void PayForBirth(OwnedCopy copy)
        {
            int cost = ReproduceCostFor(copy);
            float off = BreedEffects(copy).breedDiscount;
            if (off > 0f)
            {
                var key = (copy.player, copy.species);
                breedSaved.TryGetValue(key, out float saved);
                breedSaved[key] = saved + cost - BaseReproduceCost(copy) * (1f - off);
            }
            Spend(copy, cost);
        }

        // kinBreedRefund (an item's signature effect): a birth next to another of the player's groups of
        // its species gives its EP back, so it needs the EP but keeps it
        public bool FreeBirth(OwnedCopy copy) => FreeBirthWhy(copy) != null;

        // Why a birth costs no EP (items' signature effects), or null: kin next to it (kinBreedRefund),
        // the rain (rainBreedFree), a river or waterfall (riverBreedFree)
        private string FreeBirthWhy(OwnedCopy copy)
        {
            var g = copy?.group;
            if (g?.Cell == null) return null;
            var e = BreedEffects(copy);
            if (e.kinBreedRefund && Combat.KinNear(g) > 0) return "{0} reproduced, helped by its kin: no EP spent";
            if (e.rainBreedFree && SkyLayer.Raining(g.Cell)) return "{0} reproduced in the rain: no EP spent";
            if (e.riverBreedFree && (g.Cell.HasRiver || g.Cell.Floodplain)) return "{0} reproduced on the river: no EP spent";
            if (Bioworks.Nesting(g)) return "{0} reproduced at a nesting ground: no EP spent";
            return null;
        }

        // foundKeeps (an item's signature effect): settling a habitat center costs what the group's
        // birth would, and the group stays
        public int FoundCost(ColonyGroup g) => Copy(g) is OwnedCopy copy ? ReproduceCostFor(copy) : 0;
        public bool CanPay(ColonyGroup g, int ep) => Copy(g) is not OwnedCopy copy || !(PaysEP(copy) || IsAi(copy)) || PointsFor(copy) >= ep;
        public int PointsOf(ColonyGroup g) => Copy(g) is OwnedCopy copy ? PointsFor(copy) : 0;
        public void Pay(ColonyGroup g, int ep) { if (Copy(g) is OwnedCopy copy) Spend(copy, ep); }
        private OwnedCopy Copy(ColonyGroup g) => g == null ? null : copies.FirstOrDefault(c => c.group == g);

        // Why the copy can't reproduce now (the unit panel greys the button and says this), or null
        public string ReproduceBlocker(OwnedCopy copy)
        {
            if (copy?.group == null) return Loc.T("Nothing selected");
            if (copy.JustBorn) return Loc.T("New this turn: it can act from the next turn");
            if (Calving(copy) && BredThisTurn(copy)) return Loc.T("One birth a turn: your animals have already had young this turn");
            int wait = TurnsUntilReproduce(copy);
            if (wait > 0) return Loc.F(wait == 1 ? "Can reproduce again in {0} turn" : "Can reproduce again in {0} turns", wait);
            if (!BreedEffects(copy).freeBreed && !copy.group.HasActions()) return Loc.T("No actions left this turn");
            if (!CanAffordReproduce(copy)) return Loc.F("Needs {0} EP (you have {1})", ReproduceCostFor(copy), PointsFor(copy));
            if (ReproduceCell(copy) == null) return Loc.F("No free {0} next to it", HabitatText(GameDataLoader.GetSpecies(copy.species)));
            return null;
        }

        // ---------- Cull ----------

        // Doing away with a group of your own (the unit panel's Cull, once the player has confirmed):
        // it is gone, and its player gets back what reproducing it would cost (CullRefund)
        public int CullRefund(OwnedCopy copy) => copy == null ? 0 : ReproduceCostFor(copy);

        public bool Cull(OwnedCopy copy, out string message)
        {
            message = null;
            if (copy?.group == null) return false;
            var def = GameDataLoader.GetSpecies(copy.species);
            int ep = CullRefund(copy);
            var group = copy.group;
            RemoveCopy(group);
            SpeciesColonies.Instance?.DespawnColony(group);
            TerritoryManager.Instance?.Refresh();
            if (IsAi(copy)) AiPlayers.Instance.AddPoints(copy.player, ep);
            else if (PaysEP(copy)) ProgressionManager.Instance?.AddPoints(ep);
            message = Loc.F("The {0} group is gone (+{1} EP)", Loc.T(def != null ? def.commonName : copy.species), ep);
            return true;
        }

        // at: the tile the player chose for the young (one of ReproduceCells), or null for the first
        public bool Reproduce(OwnedCopy copy, out string message, HexCell at = null)
        {
            message = null;
            if (copy?.group == null) { message = Loc.T("Nothing selected"); return false; }
            if (Calving(copy) && BredThisTurn(copy)) { message = Loc.T("One birth a turn: your animals have already had young this turn"); return false; }
            int wait = TurnsUntilReproduce(copy);
            if (wait > 0) { message = Loc.F(wait == 1 ? "Can reproduce again in {0} turn" : "Can reproduce again in {0} turns", wait); return false; }
            bool freeBreed = BreedEffects(copy).freeBreed; // the species' items: reproducing takes no action
            if (!freeBreed && !copy.group.HasActions()) { message = Loc.T("No actions left this turn"); return false; }
            if (!CanAffordReproduce(copy))
            {
                message = Loc.F("Needs {0} EP (you have {1})", ReproduceCostFor(copy), PointsFor(copy));
                return false;
            }
            var def  = GameDataLoader.GetSpecies(copy.species);
            var cell = at != null && ReproduceCells(copy).Contains(at) ? at : ReproduceCell(copy);
            if (cell == null) { message = Loc.F("No free {0} next to it", HabitatText(def)); return false; }

            var owner = copy.group.Owner;
            string free = FreeBirthWhy(copy); // (before the young is there to count as its kin)
            var group = SpeciesColonies.Instance.SpawnColony(def, cell, owner, Seed(copy.player, copies.Count + 1) ^ CurrentTurn);
            if (group == null) { message = Loc.T("Couldn't place the young"); return false; }
            copy.lastBred = CurrentTurn;
            TreeTasks.Count(copy.group, "reproduce"); // for its species' item tasks
            copy.group.SpendActions(freeBreed ? 0 : 1);
            if (free == null) PayForBirth(copy);
            group.BornTurn = CurrentTurn;
            var young = new OwnedCopy { player = copy.player, species = copy.species, group = group, cell = cell, lastBred = CurrentTurn, bornTurn = CurrentTurn };
            copies.Add(young);
            Track(young);
            NoteOwned(young);
            if (owner != null) birthTurn[owner.Index] = CurrentTurn;
            RealmAbilities.NewIndividual(owner, young.species);
            TerritoryManager.Instance?.Refresh();
            message = Loc.F(free ?? "{0} reproduced", Loc.T(def.commonName));
            Changed?.Invoke();
            return true;
        }

        // ---------- Evolve ----------

        public bool HasEvolved(EvolutionLink link) => HasEvolved(link, Human != null ? Human.Index : 0);
        public bool HasEvolved(EvolutionLink link, int player) =>
            link != null && evolved.TryGetValue(player, out var keys) && keys.Contains(link.Key);

        private HashSet<string> EvolvedBy(int player)
        {
            if (!evolved.TryGetValue(player, out var keys)) evolved[player] = keys = new HashSet<string>();
            return keys;
        }

        // Everything `link` needs, ticked off for `copy` (null: judged for the human's copies in general).
        public List<Requirement> Requirements(EvolutionLink link, OwnedCopy copy)
        {
            var list = new List<Requirement>();
            var origin = GameDataLoader.GetSpecies(link.from);
            var target = GameDataLoader.GetSpecies(link.to);
            var progression = ProgressionManager.Instance;
            if (origin == null || target == null || progression == null) return list;
            var t = TraitsFor(copy, link.from);
            var originCopies = copy != null ? new List<OwnedCopy> { copy } : CopiesOf(Human).Where(c => c.species == link.from).ToList();

            list.Add(new Requirement(Loc.F(copy != null ? "A {0}" : "You have a {0}", Loc.T(origin.commonName)), originCopies.Count > 0 && (copy == null || copy.species == link.from)));
            foreach (var id in link.functions)
                list.Add(new Requirement(Loc.F("Function: {0}", Loc.T(progression.Morphology.Get(id)?.displayName ?? id)), t.functions.Contains(id)));
            foreach (var id in link.behaviors)
                list.Add(new Requirement(Loc.F("Behavior: {0}", Loc.T(progression.Ethology.Get(id)?.displayName ?? id)), t.behaviors.Contains(id)));

            // chengjiang (RealmAbilities.PeriodsAhead): a species of the next period too
            int ahead = RealmAbilities.PeriodsAhead(copy?.group != null ? copy.group.Owner : Human, target);
            bool periodMet = !Enum.TryParse(target.firstAge, true, out GeologicalAge first) || AgeManager.Instance == null || (int)AgeManager.Instance.CurrentAge + ahead >= (int)first;
            list.Add(new Requirement(Loc.F("The {0} has begun", Loc.T(target.firstAge)), periodMet));
            list.Add(new Requirement(Loc.F("On or next to {0}", HabitatText(target)), originCopies.Any(c => EvolveCell(c, target) != null)));
            if (PaysEP(copy) || IsAi(copy))
            {
                int ep = PointsFor(copy);
                int cost = EvolveCostFor(copy, link);
                list.Add(new Requirement(Loc.F("Needs {0} EP (you have {1})", cost, ep), ep >= cost));
            }
            if (copy != null && copy.JustBorn)
                list.Add(new Requirement(Loc.T("New this turn: it can act from the next turn"), false));
            else if (copy != null && copy.evolvedTurn == CurrentTurn)
                list.Add(new Requirement(Loc.T("Evolved this turn: it can evolve again from the next turn"), false));
            int seat = copy != null ? copy.player : Human != null ? Human.Index : 0;
            if (!HasRoomFor(seat, link.to, copy))
                list.Add(new Requirement(Loc.F("At most {0} species at once", SpeciesCap(seat)), false));
            if (copy != null ? HasEvolved(link, copy.player) : HasEvolved(link))
                list.Add(new Requirement(Loc.F("A {0} has already become a {1}; evolve another copy into a different species", Loc.T(origin.commonName), Loc.T(target.commonName)), false));
            return list;
        }

        public bool CanEvolve(EvolutionLink link, OwnedCopy copy) =>
            copy != null && copy.group != null && Requirements(link, copy).All(r => r.met);

        // The copy's tile if the target can live there, else a free neighbour it can live on
        public HexCell EvolveCell(OwnedCopy copy, SpeciesDefinition target)
        {
            var cell = copy?.group != null ? copy.group.Cell : null;
            if (cell == null || target == null) return null;
            if (ColonyGroup.CanPlace(target, cell, copy.group.Owner)) return cell; // where the new species can move
            return HexGrid.Instance.GetNeighbors(cell).FirstOrDefault(c => IsFree(target, c, copy.group.Owner));
        }

        public bool Evolve(EvolutionLink link, OwnedCopy copy, out string message)
        {
            message = null;
            if (!CanEvolve(link, copy)) { message = Loc.T("Not ready to evolve yet"); return false; }
            var origin = GameDataLoader.GetSpecies(link.from);
            var target = GameDataLoader.GetSpecies(link.to);
            var cell   = EvolveCell(copy, target);
            var owner  = copy.group.Owner;
            // evolving takes no action (TraitEffects.freeEvolve, where it stands): the new species keeps the turn's actions left
            var before = TraitBonuses.Effects(copy.group).freeEvolve ? copy.group.CombatNow : null;
            int bornBefore = copy.group.BornTurn;

            SpeciesColonies.Instance.DespawnColony(copy.group);
            var group = SpeciesColonies.Instance.SpawnColony(target, cell, owner, Seed(copy.player, copies.IndexOf(copy)) ^ CurrentTurn);
            if (group == null)
            {
                // Shouldn't happen (targets have models), but don't lose the copy
                copy.group = SpeciesColonies.Instance.SpawnColony(origin, copy.cell, owner, Seed(copy.player, 1));
                Track(copy);
                message = Loc.F("Couldn't place a {0}", Loc.T(target.commonName));
                return false;
            }

            // The new species inherits what the origin had that it can have itself (EvolutionData.Keeps:
            // a reptile keeps no flame cells from its worm ancestors, a whale no sweat glands), plus
            // what evolving grants; the rest is left behind, and the message names it
            var from = TraitsFor(copy, link.from);
            bool fresh = !traits.ContainsKey((Whose(copy.player), link.to));
            var to   = TraitsFor(copy, link.to);
            var leftF = from.functions.Where(id => !EvolutionData.Keeps(target, id, true) && !to.functions.Contains(id)).ToList();
            var leftB = from.behaviors.Where(id => !EvolutionData.Keeps(target, id, false) && !to.behaviors.Contains(id)).ToList();
            // what the player switched off in the origin stays off in the new species (SetOff), unless
            // the species was already theirs and has it on
            foreach (bool isFunction in new[] { true, false })
            {
                var had = to.Items(isFunction);
                foreach (var id in from.Off(isFunction))
                    if (EvolutionData.Keeps(target, id, isFunction) && (fresh || !had.Contains(id))) to.Off(isFunction).Add(id);
                foreach (var id in from.Shelved(isFunction))
                    if (to.Off(isFunction).Contains(id)) to.Shelved(isFunction).Add(id);
            }
            to.functions.UnionWith(from.functions.Where(id => EvolutionData.Keeps(target, id, true)));
            to.behaviors.UnionWith(from.behaviors.Where(id => EvolutionData.Keeps(target, id, false)));
            to.functions.UnionWith(link.grantFunctions);
            to.behaviors.UnionWith(link.grantBehaviors);
            ClearEssentialOff(to, link.to); // the new species' own essentials stay on
            to.KeepOff();

            Spend(copy, EvolveCostFor(copy, link));
            RealmAbilities.Evolved(owner, link.from); // rhynie_chert: its further evolutions this turn free
            EvolvedBy(copy.player).Add(link.Key);
            copy.species  = link.to;
            copy.group    = group;
            copy.cell     = cell;
            copy.bornTurn = group.BornTurn = before != null ? bornBefore : CurrentTurn;
            copy.evolvedTurn = CurrentTurn;
            if (before != null)
            {
                var now = group.CombatNow;
                now.actionsLeft = before.actionsLeft; now.attacksLeft = before.attacksLeft; now.turn = before.turn; now.acted = before.acted;
                group.RestoreCombat(now);
            }
            Track(copy);
            NoteOwned(copy);
            RealmAbilities.NewIndividual(owner, copy.species);
            FocusSpecies = null; // force a rebind: the target's set may have just been created
            Focus(link.to);
            TerritoryManager.Instance?.Refresh();
            Debug.Log($"[Evolution] {owner?.Name}: a {origin.commonName} evolved into a {target.commonName}");
            Evolved?.Invoke(owner, origin, target, cell);
            message = Loc.F("Your {0} evolved into a {1}", Loc.T(origin.commonName), Loc.T(target.commonName));
            var left = leftF.Select(id => ItemName(true, id)).Concat(leftB.Select(id => ItemName(false, id))).ToList();
            if (left.Count > 0)
                message += " " + Loc.F("(left behind: {0})", left.Count <= 4 ? string.Join(", ", left)
                                                              : Loc.F("{0} and {1} more", string.Join(", ", left.Take(3)), left.Count - 3));
            Changed?.Invoke();
            return true;
        }

        private static string ItemName(bool function, string id)
        {
            var p = ProgressionManager.Instance;
            var tree = p == null ? null : function ? p.Morphology : p.Ethology;
            return Loc.T(tree?.Get(id)?.displayName ?? id);
        }

        private static string HabitatText(SpeciesDefinition def)
        {
            if (def?.habitats == null || def.habitats.Count == 0) return Loc.T("a suitable tile");
            // German capitalises nouns; the other languages read better in lower case mid-sentence
            string Lower(string text) => Loc.Current == "de" ? text : text.ToLowerInvariant();
            var names = def.habitats.Select(h => Lower(Loc.T(Enum.TryParse(h, out TerrainKind k) ? EraFlora.DisplayName(k) : h))).ToList();
            return names.Count == 1 ? names[0] : Loc.F("{0} or {1}", string.Join(", ", names.Take(names.Count - 1)), names[^1]);
        }

        // ---------- Save / load ----------

        public void Capture(Save.SaveData data)
        {
            data.focusSpecies = FocusSpecies;
            data.everOwned = everOwned.ToList();
            data.speciesTraits = traits.Where(kv => kv.Key.player != WildPlayer || kv.Key.species == WildShared).Select(kv => new SpeciesTraitsSave
            {
                player = kv.Key.player, species = kv.Key.species, functions = kv.Value.functions.ToList(), behaviors = kv.Value.behaviors.ToList(),
                offFunctions = kv.Value.offFunctions.ToList(), offBehaviors = kv.Value.offBehaviors.ToList(),
                shelvedFunctions = kv.Value.shelvedFunctions.ToList(), shelvedBehaviors = kv.Value.shelvedBehaviors.ToList(),
                absorbed = kv.Value.absorbed.ToList(), immuneTo = kv.Value.immuneTo.ToList(), wary = kv.Value.wary, learnt = kv.Value.learnt.ToList(),
            }).ToList();
            data.copies = copies.Select(c =>
            {
                var cell = c.group != null && c.group.Cell != null ? c.group.Cell : c.cell;
                var (col, row) = cell != null ? cell.Coordinates.ToOffsetCoordinates() : (-1, -1);
                var combat = c.group != null ? c.group.CombatNow : c.combat;
                return new CopySave { player = c.player, species = c.species, col = col, row = row, lastBred = c.lastBred, bornTurn = c.group != null ? c.group.BornTurn : c.bornTurn,
                                      hp = combat?.hp ?? -1f, actionsLeft = combat?.actionsLeft ?? -1, attacksLeft = combat?.attacksLeft ?? -1, combatTurn = combat?.turn ?? -1, acted = combat?.acted ?? false, stationed = combat?.stationed ?? false, layer = combat?.layer };
            }).ToList();
            // "player:from>to"
            data.evolved = evolved.SelectMany(kv => kv.Value.Select(key => $"{kv.Key}:{key}")).ToList();
        }

        // Called after the map has been regenerated; the copies are put back when TerritoryManager
        // next rebuilds (end of this frame). Saves from before evolution existed have no copies: the
        // first copy is founded as in a new game and its species gets the saved tree items.
        // Behaviors that are now Functions (body-based items live only in the Functions tree): the
        // same id moved, or folded into the Function that covers it. Applied to older saves.
        private static readonly Dictionary<string, string> BehaviorsNowFunctions = new()
        {
            { "echolocation_hunting", "echolocating_ears" }, { "venom_hunting", "venom_glands" },
            { "seasonal_dormancy", "hibernation_node" }, { "nursing", "mammary_glands" },
            { "ink_cloud", "ink_cloud" }, { "chemical_spray", "chemical_spray" }, { "tail_weapons", "tail_weapons" },
            { "countershading", "countershading" }, { "warning_colours", "warning_colours" }, { "mimicry", "mimicry" },
            { "gliding", "gliding" }, { "hermaphroditism", "hermaphroditism" }, { "diapause", "diapause" },
            { "colonial_living", "colonial_living" },
        };

        // Behaviors folded into another Behavior that covers the same thing
        private static readonly Dictionary<string, string> MergedBehaviors = new()
        {
            { "skin_shedding", "moulting_behaviour" },
            { "claw_duels", "ritualised_fighting" }, // the arthropods' duels were male combat's double
        };

        private static void MigrateItems(SpeciesTraits t)
        {
            foreach (var b in t.behaviors.Where(BehaviorsNowFunctions.ContainsKey).ToList())
            {
                t.behaviors.Remove(b);
                t.functions.Add(BehaviorsNowFunctions[b]);
            }
            foreach (var b in t.behaviors.Where(MergedBehaviors.ContainsKey).ToList())
            {
                t.behaviors.Remove(b);
                t.behaviors.Add(MergedBehaviors[b]);
            }
        }

        public void Restore(Save.SaveData data)
        {
            traits.Clear();
            copies.Clear();
            evolved.Clear();
            FocusSpecies = null;
            mapSeed = HexGrid.Instance != null ? HexGrid.Instance.WorldSeed : 0;
            var shared = new List<(string species, SpeciesTraits t)>();
            foreach (var s in data.speciesTraits ?? new List<SpeciesTraitsSave>())
            {
                var t = new SpeciesTraits();
                t.functions.UnionWith(s.functions ?? new List<string>());
                t.behaviors.UnionWith(s.behaviors ?? new List<string>());
                t.offFunctions.UnionWith(s.offFunctions ?? new List<string>());
                t.offBehaviors.UnionWith(s.offBehaviors ?? new List<string>());
                t.shelvedFunctions.UnionWith(s.shelvedFunctions ?? new List<string>());
                t.shelvedBehaviors.UnionWith(s.shelvedBehaviors ?? new List<string>());
                t.absorbed.UnionWith(s.absorbed ?? new List<string>());
                t.immuneTo.UnionWith(s.immuneTo ?? new List<string>());
                t.wary |= s.wary;
                t.learnt.UnionWith(s.learnt ?? new List<string>());
                MigrateItems(t);
                // items saved before the body plans were narrowed (a reptile's flame cells) go
                var def = GameDataLoader.GetSpecies(s.species);
                if (def != null)
                {
                    t.functions.RemoveWhere(id => !EvolutionData.Keeps(def, id, true));
                    t.behaviors.RemoveWhere(id => !EvolutionData.Keeps(def, id, false));
                }
                ClearEssentialOff(t, s.species);
                t.KeepOff();
                if (s.player >= 0 || (s.player == WildPlayer && s.species == WildShared)) traits[(s.player, s.species)] = t;
                else shared.Add((s.species, t)); // saved while a species' items were everyone's: below
            }
            foreach (var c in data.copies ?? new List<CopySave>())
                copies.Add(new OwnedCopy { player = c.player, species = c.species, cell = HexGrid.Instance?.GetCell(c.col, c.row), lastBred = c.lastBred, bornTurn = c.bornTurn,
                                           combat = c.hp >= 0f ? new CombatState { hp = c.hp, actionsLeft = c.actionsLeft, attacksLeft = c.attacksLeft, turn = c.combatTurn, acted = c.acted, stationed = c.stationed, layer = c.layer } : null });
            // saves made while a species' items were everyone's: each player that has the species gets
            // a copy of them (the human always, for the trees), the switched-off ones the human's alone
            foreach (var (species, t) in shared)
            {
                var players = copies.Where(c => c.species == species).Select(c => c.player).Append(Whose(-1)).Distinct();
                foreach (int p in players)
                {
                    if (traits.ContainsKey((p, species))) continue;
                    var own = p == Whose(-1) ? t : new SpeciesTraits();
                    if (own != t) { own.functions.UnionWith(t.functions); own.behaviors.UnionWith(t.behaviors); }
                    traits[(p, species)] = own;
                }
            }
            // saves from before players had their own: the human's
            foreach (var e in data.evolved ?? new List<string>())
            {
                int colon = e.IndexOf(':');
                if (colon > 0 && int.TryParse(e.Substring(0, colon), out int player)) EvolvedBy(player).Add(e.Substring(colon + 1));
                else EvolvedBy(Human != null ? Human.Index : 0).Add(e);
            }
            legacyTraits = null;
            if (copies.Count == 0 && traits.Count == 0) // older save: its items go to the first species founded
            {
                legacyTraits = new SpeciesTraits();
                legacyTraits.functions.UnionWith(data.morphology ?? new List<string>());
                legacyTraits.behaviors.UnionWith(data.ethology ?? new List<string>());
            }

            // Remove the groups left over from before loading; TerritoryManager puts the copies back
            if (copies.Count > 0 && SpeciesColonies.Instance != null)
                foreach (var g in SpeciesColonies.Instance.Groups.Where(g => g != null && g.Owner != null).ToList())
                    SpeciesColonies.Instance.DespawnColony(g);

            everOwned.Clear();
            if (data.everOwned != null) everOwned.UnionWith(data.everOwned);
            foreach (var c in copies) NoteOwned(c); // older saves: at least what is owned now

            var focus = data.focusSpecies;
            if (string.IsNullOrEmpty(focus)) focus = copies.FirstOrDefault(c => c.player == Human?.Index)?.species;
            if (!string.IsNullOrEmpty(focus)) Focus(focus);
            Changed?.Invoke();
        }
    }

    [Serializable]
    public class SpeciesTraitsSave
    {
        public int player = -1; // whose (EvolutionManager.TraitsOf); -1: saved while a species' items were everyone's
        public string species;
        public List<string> functions = new();
        public List<string> behaviors = new();
        public List<string> offFunctions = new();     // switched off by the player (SpeciesTraits); empty in older saves
        public List<string> offBehaviors = new();
        public List<string> shelvedFunctions = new(); // ... of those, the ones the species had
        public List<string> shelvedBehaviors = new();
        public List<string> absorbed = new();         // abilities taken in by engulfing (SpeciesTraits); empty in older saves
        public List<string> immuneTo = new();         // species whose poison no longer takes (SpeciesTraits); empty in older saves
        public bool wary;                             // learnt to leave warning colours alone (SpeciesTraits)
        public List<string> learnt = new();           // special actions learnt from another kind (SpeciesTraits); empty in older saves
    }

    [Serializable]
    public class CopySave
    {
        public int player;
        public string species;
        public int col = -1;
        public int row = -1;
        public int lastBred = -999;
        public int bornTurn = -1;
        public float hp = -1f;          // -1: full (saves from before combat)
        public int actionsLeft = -1;
        public int attacksLeft = -1;
        public int combatTurn = -1;     // the turn actionsLeft / attacksLeft are for
        public bool acted;              // it moved, attacked or reproduced in that turn: no healing at the next
        public bool stationed;          // staying put until ordered (heals)
        public string layer;            // the layer it had risen or sunk to (empty: its niche's own)
    }
}
