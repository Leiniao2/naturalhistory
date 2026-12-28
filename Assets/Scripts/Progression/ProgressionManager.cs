using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Territory;
using NaturalHistory.World;
using UnityEngine;

namespace NaturalHistory.Progression
{
    // Owns the Functions (morphology, tech) and Behaviors (ethology, civics) trees and the Evolution
    // Points. Each species has its own acquired items; the trees show those of the species bound
    // with BindSpecies (EvolutionManager binds the focused species). The items aren't bought: each
    // comes with a task its species carries out (TreeTasks). EP are spent on evolving and reproducing.
    //
    // The human player's EP:
    //  - each turn, what each of their habitat centers brings for the landforms in its range
    //    (HabitatCenter.Points), and what their bioworks bring (Bioworks)
    //  - KillReward for wiping out a foreign group (Combat), DiscoveryReward the first time a wild or
    //    other player's species comes into sight (FogOfWar; not in Safari Mode)
    //  - spent on evolving, at prices that grow with the periods (EpCosts), and on reproducing
    //    (EvolutionManager.ReproduceCostOf, by how strong the animal is)
    public class ProgressionManager : MonoBehaviour
    {
        public static ProgressionManager Instance { get; private set; }

        [SerializeField] private int startingPoints = 20;

        public const int KillReward      = 3; // EP for wiping out a foreign group of average Ediacaran strength (see KillRewardFor)
        public const int DiscoveryReward = 2;
        // Milestones, once a game, grown with the periods (EpCosts): meeting another player's
        // animals for the first time, each player once; the human player's first animals on land
        public const int ContactReward   = 25;
        public const int LandfallReward  = 50;

        public ProgressionTree Morphology { get; private set; } // "Functions" in the game
        public ProgressionTree Ethology   { get; private set; } // "Behaviors" in the game
        public SpeciesDefinition Species  { get; private set; } // whose items the trees show; null = none bound
        public int EvolutionPoints { get; private set; }
        public int StartingPoints => startingPoints;

        // EP the next turn brings: what each of the human player's habitat centers brings (TerritoryManager.Income),
        // scaled by the difficulty (GameOptions.IncomeShare) and grown with the periods like the
        // prices (EpCosts.Factor: ×1 in the Ediacaran, ×1.5 in the Cambrian, ×2 in the Ordovician... ×21 in the Quaternary)
        // EP for wiping out `loser`: KillReward for a group of about Ediacaran average strength
        // (attack + defense + HP ≈ 8), more the stronger it is (its numbers grow with its period,
        // CombatStats.Era) and a fifth more for each special ability it has
        public static int KillRewardFor(World.ColonyGroup loser)
        {
            if (loser == null || loser.Definition == null) return KillReward;
            var s = loser.Stats;
            float strength = (s.attack + s.defense + s.hp) / 8f;
            float abilities = 1f + 0.2f * World.Abilities.Of(loser.Definition).Count;
            return Mathf.Max(1, Mathf.RoundToInt(KillReward * strength * abilities));
        }

        public int Income
        {
            get
            {
                var territory = TerritoryManager.Instance;
                var human = Players.PlayerManager.Instance != null ? Players.PlayerManager.Instance.Human : null;
                return (territory != null ? territory.Income(human) : 0) // fewer on harder difficulties
                     + (EvolutionManager.Instance != null ? World.TraitBonuses.Income(-1, EvolutionManager.Instance.HumanSpecies) : 0) // items that earn EP
                     + World.RealmAbilities.Income(Players.PlayerManager.Instance != null ? Players.PlayerManager.Instance.Human : null) // and realm abilities
                     + World.Bioworks.Income(Players.PlayerManager.Instance != null ? Players.PlayerManager.Instance.Human : null); // and bioworks
            }
        }

        // EP the human player's groups cost each turn (Upkeep), and what the turn brings after it
        public int Upkeep => Progression.Upkeep.For(Players.PlayerManager.Instance != null ? Players.PlayerManager.Instance.Human : null);
        public int NetIncome => Income - Upkeep;

        // Species the human player has seen (a first sighting earns DiscoveryReward)
        private readonly HashSet<string> discovered = new();
        public IEnumerable<string> Discovered => discovered;
        private bool discoveryPending;

        // Raised whenever points or unlocks change, so UI can refresh
        public event Action Changed;
        // Points earned outside the turn's income, with what for (a toast)
        public event Action<string> Earned;
        public event Action<ProgressionTree, TreeNodeDefinition> NodeUnlocked;

        // Like PlayerBall: spawn in any scene with a map, so Game.unity doesn't need editing.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<ProgressionManager>() != null) return;
            new GameObject("ProgressionManager").AddComponent<ProgressionManager>();
        }

        private void Awake()
        {
            if (Instance != null && Instance != this) { Destroy(gameObject); return; }
            Instance = this;
            Morphology = ProgressionTree.Load("Functions", "Data/morphology");
            Ethology   = ProgressionTree.Load("Behaviors", "Data/ethology");
            EvolutionPoints = startingPoints;
        }

        private void Start()
        {
            if (TurnManager.Instance != null) TurnManager.Instance.OnTurnBegin += OnTurnBegin;
            FogOfWar.Changed += RequestDiscovery;
        }

        private void OnDestroy()
        {
            if (TurnManager.Instance != null) TurnManager.Instance.OnTurnBegin -= OnTurnBegin;
            FogOfWar.Changed -= RequestDiscovery;
            if (Instance == this) Instance = null;
        }

        private void OnTurnBegin(int turn)
        {
            RequestDiscovery(); // groups have moved
            if (turn <= 1) return;
            EvolutionPoints += NetIncome;
            Progression.Upkeep.Settle(Players.PlayerManager.Instance != null ? Players.PlayerManager.Instance.Human : null, EvolutionPoints, () => Income); // in debt and still falling: groups die out
            Changed?.Invoke();
        }

        // ---------- Discovering species ----------

        // Checked once the frame's work is done: a save being loaded restores the discovered species
        // after the turn and the map, in the same frame
        private void RequestDiscovery() => discoveryPending = true;

        private void LateUpdate()
        {
            if (!discoveryPending) return;
            discoveryPending = false;
            CheckDiscoveries();
        }

        // Every wild or other player's species in sight that the human player hasn't seen before,
        // and doesn't have themselves
        private void CheckDiscoveries()
        {
            var colonies = SpeciesColonies.Instance;
            var human = Players.PlayerManager.Instance != null ? Players.PlayerManager.Instance.Human : null;
            if (colonies == null || human == null || !FogOfWar.Active || SpeciesColonies.SafariMode) return;
            CheckMilestones(colonies, human);
            var evolution = EvolutionManager.Instance;
            var found = new List<SpeciesDefinition>();
            foreach (var g in colonies.Groups)
            {
                if (g == null || g.Definition == null || g.Cell == null || g.Owner == human) continue;
                if (discovered.Contains(g.Definition.id) || !FogOfWar.InSight(g)) continue; // in sight in its own layer
                if (evolution != null && evolution.HumanOwns(g.Definition.id)) continue;
                discovered.Add(g.Definition.id);
                found.Add(g.Definition);
            }
            if (found.Count == 0) return;
            if (Discoveries.Instance != null || TurnManager.Restoring) return; // a discovery card and its reward instead (Discoveries)
            int ep = found.Count * DiscoveryReward;
            EvolutionPoints += ep;
            Changed?.Invoke();
            Earned?.Invoke(found.Count == 1 ? Loc.F("Discovered the {0} (+{1} EP)", Loc.T(found[0].commonName), ep)
                                            : Loc.F("Discovered {0} new species (+{1} EP)", found.Count, ep));
        }

        // Milestones are kept with the discovered species, as "#met:<player>" and "#land", so a save
        // keeps them; realm abilities may make them worth more (RealmAbilities.ContactShare), and with
        // burgess_shale the first meeting of each rival in every later period brings it again ("#met:<player>@<period>")
        private void CheckMilestones(SpeciesColonies colonies, Players.Player human)
        {
            foreach (var g in colonies.Groups)
            {
                if (g == null || g.Cell == null) continue;
                if (g.Owner == human)
                {
                    if (!g.Cell.Terrain.IsWater && discovered.Add("#land"))
                        Reward(LandfallReward, "Your animals set foot on land (+{0} EP)");
                }
                else if (g.Owner != null && FogOfWar.InSight(g))
                {
                    bool first = discovered.Add("#met:" + g.Owner.Index);
                    bool inPeriod = discovered.Add($"#met:{g.Owner.Index}@{EpCosts.Period}");
                    if (first)
                        Reward(Mathf.RoundToInt(ContactReward * World.RealmAbilities.ContactShare(human)), "Met {1} (+{0} EP)", Loc.T(g.Owner.Name));
                    else if (inPeriod && World.RealmAbilities.Has(human, World.RealmAbilities.BurgessShale))
                        Reward(Mathf.RoundToInt(ContactReward * World.RealmAbilities.ContactShare(human)), "Met {1} again in a new period (+{0} EP)", Loc.T(g.Owner.Name));
                }
            }
        }

        // A milestone of another kind (the AI players', World/RealmAbilities), kept the same way:
        // true the first time `key` comes
        public bool FirstTime(string key) => discovered.Add(key);

        private void Reward(int baseEp, string message, string who = null)
        {
            if (TurnManager.Restoring) return; // a save being put back: what is seen then was seen already (older saves: known from now)
            int ep = EpCosts.Of(baseEp);
            EvolutionPoints += ep;
            Changed?.Invoke();
            Earned?.Invoke(Loc.F(message, ep, who));
        }

        // Show and edit `species`' items: functions / behaviors are its sets (used directly).
        public void BindSpecies(SpeciesDefinition species, HashSet<string> functions, HashSet<string> behaviors)
        {
            Species = species;
            Morphology.Bind(functions);
            Ethology.Bind(behaviors);
            Changed?.Invoke();
        }

        // Whether the bound species can ever acquire the item (body plan, see EvolutionData)
        public bool CanAcquire(ProgressionTree tree, TreeNodeDefinition node) =>
            EvolutionData.CanAcquire(Species, node, tree == Morphology);

        // Whether the item is in the bound species' trees at all: its major group can have it
        // (EvolutionData.InClade); the trees show only these
        public bool InTree(ProgressionTree tree, TreeNodeDefinition node) =>
            EvolutionData.InClade(Species, node, tree == Morphology);

        // Whether the player has switched the item off for the bound species (EvolutionManager.SetOff)
        public bool IsOff(ProgressionTree tree, TreeNodeDefinition node) =>
            Species != null && node != null && EvolutionManager.Instance != null && EvolutionManager.Instance.IsOff(Species.id, node.id, tree == Morphology);

        // Whether the item is one the bound species can't do without (EvolutionManager.IsEssential):
        // its body plan, senses, movement, reproduction, life history... it can't be switched off
        public bool IsEssential(ProgressionTree tree, TreeNodeDefinition node) =>
            Species != null && node != null && EvolutionManager.IsEssential(Species.id, node.id, tree == Morphology);

        public NodeState GetState(ProgressionTree tree, TreeNodeDefinition node)
        {
            if (IsOff(tree, node)) return NodeState.Off;
            if (tree.IsUnlocked(node.id)) return NodeState.Unlocked;
            if (!CanAcquire(tree, node)) return NodeState.Unavailable;
            return PrerequisitesMet(tree, node) ? NodeState.Available : NodeState.Locked;
        }

        // Null when the node can be unlocked now, otherwise a player-facing reason.
        public string UnlockBlocker(ProgressionTree tree, TreeNodeDefinition node)
        {
            if (Species == null)           return Loc.T("None of your species is selected");
            if (IsOff(tree, node))         return Loc.T("Switched off");
            if (tree.IsUnlocked(node.id))  return Loc.T("Already acquired");
            if (!CanAcquire(tree, node))
            {
                var why = EvolutionData.WhyNot(Species, node, tree == Morphology); // how it would need to live, if that's the reason
                return why == "" ? Loc.T("Not applicable to this species") : Loc.F("Not applicable to this species: {0}", why);
            }
            if (!PrerequisitesMet(tree, node)) return Loc.F("Requires: {0}", string.Join(", ", MissingPrerequisites(tree, node)));
            if (!TreeTasks.Done(node, Species, HumanIndex)) return Loc.F("Task: {0}", TreeTasks.Goal(node, Species, HumanIndex));
            return null;
        }

        // The human player's index, whose species the trees show
        public static int HumanIndex => Players.PlayerManager.Instance != null && Players.PlayerManager.Instance.Human != null ? Players.PlayerManager.Instance.Human.Index : -1;

        // Items acquired by finishing their tasks (TreeTasks): the trees and bonuses refresh
        public void ItemsAcquired() => Changed?.Invoke();

        // Acquires an item whose task is done (TreeTasks does this by itself as tasks finish); no EP
        public bool TryUnlock(ProgressionTree tree, TreeNodeDefinition node)
        {
            if (UnlockBlocker(tree, node) != null) return false;
            tree.MarkUnlocked(node.id);
            Debug.Log($"[Progression] {Species?.commonName}: acquired {node.displayName} ({tree.DisplayName})");
            NodeUnlocked?.Invoke(tree, node);
            Changed?.Invoke();
            return true;
        }

        // Points spent outside the trees (evolving a copy, EvolutionManager.EvolveCostOf)
        public void SpendPoints(int amount)
        {
            if (amount <= 0) return;
            EvolutionPoints = Mathf.Max(Mathf.Min(0, EvolutionPoints), EvolutionPoints - amount); // not below 0 (nor lifting a debt to 0)
            Changed?.Invoke();
        }

        // Bonus points from outside the trees (e.g. a faction's iconic animal activating)
        public void AddPoints(int amount)
        {
            if (amount == 0) return;
            EvolutionPoints += amount;
            Changed?.Invoke();
        }

        // Points earned with a toast saying what for (a realm ability, World/RealmAbilities)
        public void Grant(int amount, string message)
        {
            if (amount <= 0) return;
            AddPoints(amount);
            Earned?.Invoke(message);
        }

        // A toast with no points (the same as Grant's: a realm ability, World/RealmAbilities)
        public void Notify(string message) => Earned?.Invoke(message);

        // discovered: the species seen so far (null: none, a new game or an older save)
        public void Restore(int points, IEnumerable<string> morphology, IEnumerable<string> ethology, IEnumerable<string> discovered = null)
        {
            EvolutionPoints = points;
            this.discovered.Clear();
            if (discovered != null) this.discovered.UnionWith(discovered);
            Morphology.Restore(morphology);
            Ethology.Restore(ethology);
            Changed?.Invoke();
        }

        // The bound species has every prerequisite it can have (EvolutionData.Blocks)
        private bool PrerequisitesMet(ProgressionTree tree, TreeNodeDefinition node) => !MissingPrerequisites(tree, node).Any();

        public IEnumerable<string> MissingPrerequisites(ProgressionTree tree, TreeNodeDefinition node)
        {
            foreach (var id in node.prerequisites)
            {
                if (tree.IsUnlocked(id) || !EvolutionData.Blocks(Species, tree.Get(id), tree == Morphology)) continue;
                var pre = tree.Get(id);
                if (pre == null) yield return id;
                else yield return pre.branch == node.branch ? Loc.T(pre.displayName) : $"{Loc.T(pre.displayName)} ({Loc.T(tree.BranchName(pre.branch))})";
            }
        }

    }
}
