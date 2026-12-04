using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Progression;
using NaturalHistory.Territory;
using NaturalHistory.World;
using UnityEngine;

namespace NaturalHistory.Players
{
    // The computer players and the wild animals, each turn (after the turn's actions come back,
    // Combat.BeginTurn).
    //
    // AI players play by the human's rules: they earn EP the same way (StartingPoints, PointsPerCenter
    // for each habitat center every turn, KillReward for wiping out a foreign group), spend it on their
    // own species' tree items (EvolutionManager.TraitsOf(player, …)), on evolving and on reproducing,
    // and their groups have the same actions. How they play comes from their faction's personality
    // (factions.json "personality"): aggression (attacking other players, then wild animals), expansion
    // (reproducing, spreading out), evolution (buying the items their next species needs, evolving)
    // and caution (how much a fight's risk puts them off). Each group, in turn:
    //  1. evolves if a link is ready, preferring the latest, strongest target
    //  2. attacks a neighbour (or one a few tiles off, moving there first) it can eat or beat
    //  3. walks onto a rival's habitat center it can reach, which destroys it (more often the more aggressive)
    //  4. settles down into a new habitat center, now and then, once it has animals to spare
    //  5. reproduces onto a free neighbouring tile
    //  6. otherwise moves: to food if it is going hungry, else, now and then, outward to spread
    // Wild groups (no owner) do the same without evolving or EP: they strike back at whoever attacked
    // them, hunters go for their prey, now and then one drives off a weaker neighbour of a player's,
    // hungry groups move to food, they reproduce now and then when healthy (capped so the map doesn't
    // fill up), and a group that sits a turn out heals as a stationed one does.
    public class AiPlayers : MonoBehaviour
    {
        public static AiPlayers Instance { get; private set; }

        private const int WildPerSpecies = 6;    // wild groups of a species reproduce up to this many
        private const int WildTotal      = 220;  // and while the map has fewer wild groups than this
        private const float WildBreedChance = 0.2f;
        private const float WildHuntChance  = 0.6f;
        private const float WildBullyChance = 0.25f; // a wild group drives off a weak neighbour of a player's

        private readonly Dictionary<int, int> points = new();
        private System.Random rng = new();
        private bool hooked;

        public event Action Changed; // points changed

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<AiPlayers>() != null) return;
            new GameObject("AiPlayers").AddComponent<AiPlayers>();
        }

        private void Awake() => Instance = this;

        private void Start()
        {
            Hook();
            if (PlayerManager.Instance != null) PlayerManager.Instance.PlayersChanged += ResetPoints;
        }

        private void Hook()
        {
            if (hooked || TurnManager.Instance == null) return;
            TurnManager.Instance.OnTurnBegin += OnTurnBegin;
            hooked = true;
        }

        private void Update() { if (!hooked) Hook(); }

        private void OnDestroy()
        {
            if (hooked && TurnManager.Instance != null) TurnManager.Instance.OnTurnBegin -= OnTurnBegin;
            if (PlayerManager.Instance != null) PlayerManager.Instance.PlayersChanged -= ResetPoints;
            if (Instance == this) Instance = null;
        }

        // ---------- EP ----------

        public int Points(int player)
        {
            if (!points.TryGetValue(player, out int p)) points[player] = p = ProgressionManager.Instance != null ? ProgressionManager.Instance.StartingPoints : 20;
            return p;
        }

        public void AddPoints(int player, int amount) { points[player] = Points(player) + amount; Changed?.Invoke(); }
        public void Spend(int player, int amount)     { points[player] = Mathf.Max(0, Points(player) - amount); Changed?.Invoke(); }

        private void ResetPoints() => points.Clear();

        public List<int> Capture()
        {
            var players = PlayerManager.Instance != null ? PlayerManager.Instance.Players : null;
            return players == null ? new List<int>() : players.Select(p => p.IsHuman ? 0 : Points(p.Index)).ToList();
        }

        public void Restore(List<int> saved)
        {
            points.Clear();
            if (saved == null) return;
            for (int i = 0; i < saved.Count; i++) points[i] = saved[i];
        }

        // ---------- Turns ----------

        private static EvolutionManager Evolution => EvolutionManager.Instance;
        private static SpeciesColonies Colonies => SpeciesColonies.Instance;

        // A couple of frames on: a new period rebuilds the map's groups as the turn begins, and the
        // players' copies are only put back at the end of that frame
        // True from the start of a turn until the AI players and wild animals have acted (UI/TurnWait)
        public bool Thinking { get; private set; }

        private void OnTurnBegin(int turn)
        {
            Thinking = true;
            StartCoroutine(PlayLater(turn));
        }

        private System.Collections.IEnumerator PlayLater(int turn)
        {
            yield return null;
            yield return null;
            var play = Play(turn);
            while (true)
            {
                bool more;
                try { more = play.MoveNext(); }
                catch (Exception e) { Debug.LogException(e); more = false; }
                if (!more) break;
                yield return play.Current;
            }
            Thinking = false;
        }

        // Set by World/AttackCamera: true while the camera is showing an attack on one of the human's
        // groups; the next such attack waits for it, so each is seen
        public static Func<bool> HoldForCamera;
        private static bool Holding => HoldForCamera != null && HoldForCamera();

        // Before an attack on the human's group: wait for the camera to be free; after it, for the
        // attacker to arrive and strike (it may move there first) and the camera to show it
        private static IEnumerator WaitForCamera()
        {
            while (Holding) yield return null;
        }

        private IEnumerator Shown(ColonyGroup attacker)
        {
            yield return null; // the camera picks the attack up
            while (attacker != null && Colonies.Groups.Contains(attacker) && attacker.IsBusy) yield return null;
            while (Holding) yield return null;
        }

        private IEnumerator Play(int turn)
        {
            if (Colonies == null || GameManager.Instance != null && GameManager.Instance.State != GameState.Playing) yield break;
            rng = new System.Random((HexGrid.Instance != null ? HexGrid.Instance.WorldSeed : 0) ^ (turn * 7919));
            var players = PlayerManager.Instance != null ? PlayerManager.Instance.Players.Where(p => !p.IsHuman).ToList() : new List<Player>();
            if (turn > 1)
                foreach (var p in players) AddPoints(p.Index, Income(p));
            foreach (var p in players)
            {
                var turnOf = PlayTurn(p);
                while (turnOf.MoveNext()) yield return turnOf.Current;
            }
            if (!SpeciesColonies.SafariMode)
            {
                var wild = PlayWild();
                while (wild.MoveNext()) yield return wild.Current;
            }
        }

        private static int Income(Player p)
        {
            var progression = ProgressionManager.Instance;
            var territory = TerritoryManager.Instance;
            int centers = territory == null ? 1 : territory.Centers.Count(c => c.Owner == p);
            var evolution = EvolutionManager.Instance;
            int items = evolution != null ? TraitBonuses.Income(p.Index, evolution.CopiesOf(p).Select(c => c.species)) : 0; // items that earn EP
            return Mathf.RoundToInt((progression != null ? progression.PointsPerCenter : 5) * centers * EpCosts.Factor) + items // grows with the periods, as for the human
                 + RealmAbilities.Income(p) // realm abilities that earn EP
                 + Bioworks.Income(p);      // and bioworks
        }

        private static FactionPersonality Personality(Player p) => p.Faction?.personality ?? new FactionPersonality();

        // ---------- AI players ----------

        private IEnumerator PlayTurn(Player player)
        {
            if (Evolution == null) yield break;
            var mood = Personality(player);
            BuyItems(player, mood);
            foreach (var copy in Evolution.CopiesOf(player).ToList())
            {
                var g = copy.group;
                if (g == null || !Colonies.Groups.Contains(g) || g.JustBorn || g.IsBusy) continue;
                if (TryEvolve(copy, mood)) continue;
                AnimalActions.TryAi(g, rng); // a special action first, if a foe is next to it (World/AnimalActions)
                var attack = ChooseAttack(g, mood);
                if (attack.foe != null)
                {
                    bool onHuman = attack.foe.Owner != null && attack.foe.Owner.IsHuman;
                    if (onHuman) { var w = WaitForCamera(); while (w.MoveNext()) yield return w.Current; }
                    if (Colonies.Groups.Contains(g) && !g.IsBusy && Attack(g, attack.tile, attack.from, attack.range))
                    {
                        if (onHuman) { var w = Shown(g); while (w.MoveNext()) yield return w.Current; }
                        continue;
                    }
                }
                var raid = RaidTarget(g, mood);
                if (raid.center != null)
                {
                    bool onHuman = raid.center.Owner.IsHuman;
                    if (onHuman) { var w = WaitForCamera(); while (w.MoveNext()) yield return w.Current; }
                    if (Colonies.Groups.Contains(g) && !g.IsBusy && Colonies.Travel(g, raid.path))
                    {
                        if (onHuman) { var w = Shown(g); while (w.MoveNext()) yield return w.Current; }
                        continue;
                    }
                }
                if (TryBuild(copy, mood)) continue;
                if (TryFound(copy, mood)) continue;
                if (TryReproduce(copy, mood)) continue;
                TryMove(g, mood.expansion);
            }
        }

        // Buys the items the player's species need for their next evolution, cheapest first,
        // keeping back enough to evolve once everything else is in place
        private void BuyItems(Player player, FactionPersonality mood)
        {
            var progression = ProgressionManager.Instance;
            if (progression == null) return;
            if (rng.NextDouble() > 0.35 + 0.65 * mood.evolution) return; // some turns it saves instead
            var age = AgeManager.Instance != null ? AgeManager.Instance.CurrentAge : GeologicalAge.Ediacaran;
            foreach (var species in Evolution.CopiesOf(player).Select(c => c.species).Distinct().ToList())
            {
                var def = GameDataLoader.GetSpecies(species);
                var traits = Evolution.TraitsOf(player.Index, species);
                if (def == null || traits == null) continue;
                var link = BestLink(species, age);
                if (link == null) continue;
                var wanted = link.functions.Select(id => (progression.Morphology, id, true))
                    .Concat(link.behaviors.Select(id => (progression.Ethology, id, false)))
                    .Where(w => !(w.Item3 ? traits.functions : traits.behaviors).Contains(w.id))
                    .ToList();
                // items whose prerequisites are missing: buy those prerequisites first
                foreach (var (tree, id, isFunction) in wanted)
                    BuyWithPrerequisites(player, def, traits, tree, tree.Get(id), isFunction, age, 0);
            }
        }

        private bool BuyWithPrerequisites(Player player, SpeciesDefinition def, SpeciesTraits traits, ProgressionTree tree,
                                          TreeNodeDefinition node, bool isFunction, GeologicalAge age, int depth)
        {
            if (node == null || depth > 6) return false;
            var owned = isFunction ? traits.functions : traits.behaviors;
            if (owned.Contains(node.id)) return true;
            if (!EvolutionData.CanAcquire(def, node, isFunction)) return false;
            if (Enum.TryParse(node.age, true, out GeologicalAge from) && from > age) return false;
            foreach (var pre in node.prerequisites ?? new List<string>())
                if (EvolutionData.Blocks(def, tree.Get(pre), isFunction) && !BuyWithPrerequisites(player, def, traits, tree, tree.Get(pre), isFunction, age, depth + 1)) return false;
            int cost = TraitBonuses.Discounted(EpCosts.Of(node.cost), def, player.Index); // grows with the periods, as for the human
            if (Points(player.Index) < cost) return false;
            Spend(player.Index, cost);
            owned.Add(node.id);
            return true;
        }

        // The link worth working towards: its target alive by now, the latest and strongest first
        private static EvolutionLink BestLink(string species, GeologicalAge age) =>
            EvolutionData.From(species)
                .Select(l => (l, d: GameDataLoader.GetSpecies(l.to)))
                .Where(x => x.d != null && !string.IsNullOrEmpty(x.d.model) && (!Enum.TryParse(x.d.firstAge, true, out GeologicalAge a) || a <= age))
                .OrderByDescending(x => Strength(x.d))
                .Select(x => x.l)
                .FirstOrDefault();

        private static float Strength(SpeciesDefinition d)
        {
            var s = CombatStats.Of(d);
            return s.attack + s.defense + s.hp * 0.5f + s.moves * 2f;
        }

        private bool TryEvolve(OwnedCopy copy, FactionPersonality mood)
        {
            var ready = EvolutionData.From(copy.species).Where(l => Evolution.CanEvolve(l, copy))
                .OrderByDescending(l => Strength(GameDataLoader.GetSpecies(l.to))).FirstOrDefault();
            if (ready == null || rng.NextDouble() > 0.4 + 0.6 * mood.evolution) return false;
            return Evolution.Evolve(ready, copy, out _);
        }

        // ---------- Habitat centers ----------

        // A rival's habitat center it can walk onto this turn (its tile free), now and then
        private (HabitatCenter center, List<HexCell> path) RaidTarget(ColonyGroup g, FactionPersonality mood)
        {
            var territory = TerritoryManager.Instance;
            if (territory == null || !g.CanMove || !g.HasActions() || rng.NextDouble() > 0.3 + 0.6 * mood.aggression) return default;
            var range = MoveRange.For(g, Colonies);
            var center = territory.Centers.Where(c => c.Owner != null && c.Owner.Index != g.Owner.Index && range.Destinations.Contains(c.Cell))
                                          .OrderBy(c => range.StepsTo(c.Cell)).FirstOrDefault();
            var path = center != null ? range.PathTo(center.Cell) : null;
            return path != null && path.Count > 0 ? (center, path) : default;
        }

        // Settles a group down into a new habitat center once the player has animals to spare (two
        // more groups than twice its centers), more often the more expansive it is
        private bool TryFound(OwnedCopy copy, FactionPersonality mood)
        {
            var territory = TerritoryManager.Instance;
            var player = copy.group?.Owner;
            if (territory == null || player == null) return false;
            if (Evolution.CopiesOf(player).Count(c => c.group != null) < 2 + 2 * player.Centers.Count) return false;
            if (rng.NextDouble() > 0.1 + 0.3 * mood.expansion) return false;
            return territory.FoundBlocker(copy.group) == null && territory.Found(copy.group, out _);
        }

        // Builds the group's biowork (Bioworks) where it stands once the player has animals to
        // spare (three groups or more), now and then: next to its own of the same kind if they
        // help each other (clusterIncome, clusterDefense), away from them if they don't
        private bool TryBuild(OwnedCopy copy, FactionPersonality mood)
        {
            var works = Bioworks.Instance;
            var g = copy.group;
            if (works == null || g?.Owner == null || Bioworks.For(g.Definition) == null) return false;
            if (Evolution.CopiesOf(g.Owner).Count(c => c.group != null) < 3) return false;
            if (rng.NextDouble() > 0.08 + 0.2 * mood.expansion) return false;
            var def = Bioworks.For(g.Definition);
            int mates = HexGrid.Instance.GetNeighbors(g.Cell).Count(n => works.At(n) is Biowork w && w.Definition == def && w.Owner != null && w.Owner.Index == g.Owner.Index);
            float together = def.clusterIncome + def.clusterDefense * 10f;
            if (mates > 0 && together < 0f) return false;
            if (mates == 0 && together > 0f && works.Of(g.Owner).Any(w => w.Definition == def) && rng.NextDouble() < 0.5) return false; // rather by the others
            return works.Blocker(g) == null && works.Build(g, out _);
        }

        private bool TryReproduce(OwnedCopy copy, FactionPersonality mood)
        {
            if (Evolution.TurnsUntilReproduce(copy) > 0 || !Evolution.CanAffordReproduce(copy)) return false;
            if (rng.NextDouble() > 0.2 + 0.7 * mood.expansion) return false;
            var cells = Evolution.ReproduceCells(copy);
            if (cells.Count == 0) return false;
            return Evolution.Reproduce(copy, out _, cells[0]);
        }

        // ---------- Fighting ----------

        // The most worthwhile foe it can reach this turn, if any is worth attacking
        private (ColonyGroup foe, HexCell tile, HexCell from, MoveRange range) ChooseAttack(ColonyGroup g, FactionPersonality mood)
        {
            if (!g.CanAttack || !g.CanStrike) return default;
            var range = MoveRange.For(g, Colonies);
            ColonyGroup best = null;
            HexCell bestTile = null, bestFrom = null;
            float bestScore = 0f;
            foreach (var kv in range.AttackFrom)
            {
                var foe = Combat.Defender(g, kv.Key);
                if (foe == null || !Combat.CanFight(g, foe)) continue;
                float score = AttackScore(g, foe, mood);
                if (score > bestScore) { bestScore = score; best = foe; bestTile = kv.Key; bestFrom = kv.Value; }
            }
            return best == null ? default : (best, bestTile, bestFrom, range);
        }

        // Strikes the foe's tile, moving next to it first if it is a few tiles off
        private bool Attack(ColonyGroup g, HexCell bestTile, HexCell bestFrom, MoveRange range)
        {
            if (bestFrom == null || bestFrom == g.Cell) return g.Attack(bestTile);
            var path = range.PathTo(bestFrom);
            if (path == null || path.Count == 0 || !Colonies.Travel(g, path)) return false;
            void Strike(ColonyGroup arrived)
            {
                arrived.Arrived -= Strike;
                if (arrived != null && Colonies.Groups.Contains(arrived)) arrived.Attack(bestTile);
            }
            g.Arrived += Strike;
            return true;
        }

        // How good an attack looks, 0 = not worth it: eating prey is always good; a fight is judged
        // by the damage dealt against the counterattack to come, weighed by the personality
        private static float AttackScore(ColonyGroup g, ColonyGroup foe, FactionPersonality mood)
        {
            if (Ink.CanEscape(foe, g)) return 0f; // it would only slip away
            bool predation = Combat.Swallows(g, foe);
            var forecast = Combat.Parasitizes(g, foe) ? Combat.Predict(g, foe, false) : default; // a share of its host's HP
            float dealt = forecast.canFight ? forecast.dealt : Combat.Damage(g, foe);
            bool kills = predation || dealt >= foe.Hp;
            float back = kills ? 0f : forecast.canFight ? forecast.back : Combat.BackDamage(foe, g);
            float risk = back / Mathf.Max(0.1f, g.Hp); // 1 = the counterattack would kill it
            if (risk >= 1f) return 0f;
            float gain = predation ? 1.5f : kills ? 1.2f : dealt / Mathf.Max(1f, foe.MaxHp);
            float value = gain - risk * (0.5f + mood.caution);
            // whom it's keen to fight
            float keen = foe.Owner == null ? 0.4f + 0.6f * mood.aggression   // wild animals
                       : foe.Owner.IsHuman ? mood.aggression * 1.1f         // the human player
                       : mood.aggression;                                   // other AI players
            if (predation && Diets.Starving(g)) keen = 1f;                  // hungry: it hunts
            return value * keen > 0.15f ? value * keen : 0f;
        }

        // ---------- Moving ----------

        // Hungry: to the nearest tile with food. Otherwise, with chance `wander`, outward: to a free
        // tile it can live on, away from its own kind
        private bool TryMove(ColonyGroup g, float wander)
        {
            if (!g.CanMove || !g.HasActions()) return false;
            bool hungry = Diets.Starving(g);
            if (!hungry && rng.NextDouble() > wander * 0.5) return false;
            var range = MoveRange.For(g, Colonies);
            var options = range.Destinations.Where(c => c != g.Cell && g.CanLiveAt(c)).ToList();
            // ground it is made for, where there is any (other ground costs HP, TerrainStress)
            var suited = options.Where(c => TerrainStress.Of(g, c) <= 0f && range.HurtTo(c) <= 0f).ToList();
            if (suited.Count > 0) options = suited;
            if (options.Count == 0) return false;
            HexCell to;
            if (hungry) to = options.OrderBy(c => range.StepsTo(c)).First();
            else
            {
                // spread out: the tile with the fewest groups of the same owner around it
                int Crowd(HexCell c) => HexGrid.Instance.GetNeighbors(c).Sum(n => Colonies.GroupsAt(n).Count(o => o != g && o.Owner == g.Owner));
                int least = options.Min(Crowd);
                var spread = options.Where(c => Crowd(c) == least).ToList();
                to = spread[rng.Next(spread.Count)];
            }
            var path = range.PathTo(to);
            return path != null && path.Count > 0 && Colonies.Travel(g, path);
        }

        // ---------- Wild animals ----------

        private IEnumerator PlayWild()
        {
            var wild = Colonies.Groups.Where(g => g != null && g.Owner == null && g.Definition != null && g.Cell != null).ToList();
            int total = wild.Count;
            var perSpecies = wild.GroupBy(g => g.Definition.id).ToDictionary(x => x.Key, x => x.Count());
            int turn = TurnManager.Instance != null ? TurnManager.Instance.CurrentTurn : 0;
            foreach (var g in wild)
            {
                if (!Colonies.Groups.Contains(g) || g.IsBusy || g.JustBorn) continue;
                // sits the turn out unless it acts (any action ends it): then it heals, as a stationed group
                g.Stationed = true;

                // 1. strikes back at whoever attacked it last turn or this one, if that is still next to it
                //    and the fight doesn't look like suicide; 2. a hunter goes for its prey; 3. now and then
                //    it drives off a weaker neighbour of a player's that it can beat cheaply
                AnimalActions.TryAi(g, rng); // a special action, if a foe is next to it
                var (foe, tile) = ChooseRevenge(g, turn);
                if (foe == null && IsHunter(g) && rng.NextDouble() < WildHuntChance) (foe, tile) = ChooseHunt(g);
                if (foe == null && rng.NextDouble() < WildBullyChance) (foe, tile) = ChooseBully(g);
                if (foe != null)
                {
                    bool onHuman = foe.Owner != null && foe.Owner.IsHuman;
                    if (onHuman) { var w = WaitForCamera(); while (w.MoveNext()) yield return w.Current; }
                    if (Colonies.Groups.Contains(g) && !g.IsBusy && g.Attack(tile))
                    {
                        if (onHuman) { var w = Shown(g); while (w.MoveNext()) yield return w.Current; }
                        continue;
                    }
                }
                if (Diets.Starving(g) && TryMove(g, 0f)) continue;
                // young only when in good health
                if (total < WildTotal && perSpecies[g.Definition.id] < WildPerSpecies && g.Hp >= 0.6f * g.MaxHp
                    && rng.NextDouble() < WildBreedChance && Breed(g))
                {
                    g.Stationed = false;
                    total++;
                    perSpecies[g.Definition.id]++;
                }
            }
        }

        // A neighbouring foe the wild group could strike now (a fixed colony strikes in place)
        private static HexCell StrikeTile(ColonyGroup g, ColonyGroup foe)
        {
            if (!g.CanAttack || foe == null || foe.Cell == null || !Colonies.Groups.Contains(foe)) return null;
            if (!HexGrid.Instance.GetNeighbors(g.Cell).Contains(foe.Cell)) return null;
            if (g.CanMove && !g.CanEnter(foe.Cell)) return null;
            return Combat.Defender(g, foe.Cell) == foe && Combat.CanFight(g, foe) ? foe.Cell : null;
        }

        // Its last attacker, if that was this turn or the last and it is still in reach, unless the
        // counterattack would kill it without killing the foe
        private static (ColonyGroup, HexCell) ChooseRevenge(ColonyGroup g, int turn)
        {
            var foe = g.LastAttacker;
            if (foe == null || g.LastAttackedTurn < turn - 1) return default;
            var tile = StrikeTile(g, foe);
            if (tile == null) return default;
            var f = Combat.Predict(g, foe, false);
            return f.back >= g.Hp && !f.Kills(foe) ? default : (foe, tile);
        }

        // A player's group next to it that it would beat cheaply: it deals at least twice what it takes
        private static (ColonyGroup, HexCell) ChooseBully(ColonyGroup g)
        {
            if (!g.CanAttack) return default;
            foreach (var n in HexGrid.Instance.GetNeighbors(g.Cell))
            {
                var foe = Combat.Defender(g, n);
                if (foe == null || foe.Owner == null || StrikeTile(g, foe) == null) continue;
                var f = Combat.Predict(g, foe, false);
                if (f.Kills(foe) || (f.dealt >= 2f * f.back && f.back < 0.5f * g.Hp)) return (foe, n);
            }
            return default;
        }

        private static bool IsHunter(ColonyGroup g) =>
            FoodWeb.SourceOf(g.Definition) is FoodWeb.FoodSource.Prey or FoodWeb.FoodSource.ForageOrPrey;

        // A wild hunter only goes for what it can eat: a neighbouring group of its prey
        private static (ColonyGroup prey, HexCell tile) ChooseHunt(ColonyGroup g)
        {
            if (!g.CanAttack) return default;
            foreach (var n in HexGrid.Instance.GetNeighbors(g.Cell))
            {
                var foe = Combat.Defender(g, n);
                if (foe == null || !Combat.Swallows(g, foe) || Ink.CanEscape(foe, g)) continue;
                if (g.CanMove && !g.CanEnter(n)) continue;
                return (foe, n);
            }
            return default;
        }

        // A wild group's young on a free neighbouring tile it can live on
        private bool Breed(ColonyGroup g)
        {
            var def = g.Definition;
            var births = WildBirths.Instance;
            var cells = HexGrid.Instance.GetNeighbors(g.Cell)
                .Where(c => births != null ? births.CanBeBornAt(def, c)
                                           : ColonyGroup.CanPlace(def, c) && Colonies.GroupAt(c, Niches.Of(def, c)) == null && !Colonies.HeldByOther(c, null) && FoodWeb.HasFood(def, c, Colonies, null))
                .ToList();
            if (cells.Count == 0) return false;
            var young = Colonies.SpawnColony(def, cells[rng.Next(cells.Count)], null, rng.Next());
            if (young == null) return false;
            young.BornTurn = TurnManager.Instance != null ? TurnManager.Instance.CurrentTurn : 0;
            return true;
        }
    }
}
