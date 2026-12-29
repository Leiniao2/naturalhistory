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
    // AI players play by the human's rules: they earn EP the same way (StartingPoints, what
    // each habitat center brings every turn for its landforms, KillReward for wiping out a foreign group), spend it on their
    // species' tree items (their own, EvolutionManager.TraitsOf), on evolving and on reproducing,
    // and their groups have the same actions. How they play comes from their faction's personality
    // (factions.json "personality"): aggression (attacking other players, then wild animals), expansion
    // (reproducing, spreading out), evolution (buying the items their next species needs, evolving)
    // and caution (how much a fight's risk puts them off). How well they play it is their AiStrategy
    // (Resources/Data/ai_strategy.json, tuned by the AI league: .claude/skills/ai-league). Each group,
    // in turn (AiStrategy.order):
    //  1. evolves if a link is ready, preferring the latest, strongest target
    //  2. attacks a neighbour (or one a few tiles off, moving there first) it can eat or beat
    //  3. walks onto a rival's habitat center it can reach, which takes it over (more often the more aggressive)
    //  4. settles down into a new habitat center once it has animals to spare: now and then, or surely where
    //     the land is good enough while it keeps an EP reserve (AiStrategy.foundReserve)
    //  5. reproduces onto a free neighbouring tile, only when it needs to (NeedsYoung: a wonder, or an item a
    //     wonder asks for that comes by breeding (BreedsForItem), its last
    //     groups, a center to settle)
    //  6. otherwise moves: one a wonder of groups or works side by side counts to its player's patch
    //     (TryGather: AiStrategy.wonderGather), a scout toward the nearest ground its player hasn't seen, a settler toward
    //     the site it picked for a new habitat center (TryScout, TrySettle: AiStrategy.scoutShare,
    //     settleReach); else toward a rival cradle it has seen, else to food if it is going hungry,
    //     else, now and then, outward to spread, looking only at a few tiles it can reach
    // Wild groups (no owner) do the same without evolving or EP: they strike back at whoever attacked
    // them, hunters go for their prey, now and then one drives off a weaker neighbour of a player's,
    // hungry groups move to food, they reproduce now and then when healthy (capped so the map doesn't
    // fill up), now and then one roams off; wild groups far from every player only rest, breed or step aside (so animals turn up round the players' land too, never on it: SpeciesColonies.WildBarred), and a group that sits a turn out heals as a stationed one does.
    // The turn's thinking is spread over frames (FrameBudgetMs), so a big map doesn't freeze.
    public class AiPlayers : MonoBehaviour
    {
        public static AiPlayers Instance { get; private set; }

        private const int WildPerSpecies = 6;    // wild groups of a species reproduce up to this many
        private const int WildTotal      = 220;  // and while the map has fewer wild groups than this
        private const float WildBreedChance = 0.2f;
        private const float WildHuntChance  = 0.6f;
        private const float WildBullyChance = 0.25f; // a wild group drives off a weak neighbour of a player's
        private const float WildWander      = 0.3f;  // TryMove's wander: a settled wild group roams off now and then
        // a wild group farther than this from every player's group plays a short turn: it rests, now and
        // then steps onto a neighbouring tile or breeds, and looks for nothing (nobody sees it)
        private const int WildActiveReach = 8;
        // the turn's thinking is spread over frames: each frame works at most this long, then lets the
        // map draw (it played everything in one frame, which froze the game on big maps)
        private const double FrameBudgetMs = 5.0;
        private const int SampledOptions = 6; // TryMove compares this many of the tiles it could go to
        private const int GoalSearch = 2500;  // tiles a scout's or settler's search looks through at most
        private const int ScoutsApart = 6;    // a player's scouts head for unknown ground at least this far apart
        private const int GatherReach = 12;   // a group walks this far at most to join its player's patch toward a wonder

        // Far goals, kept from turn to turn (not saved: a loaded game picks them afresh)
        private readonly Dictionary<ColonyGroup, HexCell> scoutGoals = new(), settleGoals = new();
        private readonly HashSet<int> settleLooked = new(); // players one of whose groups looked for a site this turn

        private readonly Dictionary<int, int> points = new();
        private readonly System.Diagnostics.Stopwatch frameTime = new();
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
        public void Spend(int player, int amount)     { points[player] = Mathf.Max(Mathf.Min(0, Points(player)), Points(player) - amount); Changed?.Invoke(); }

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
            // a redraw of the map within the period is waiting for its screen: play on the new map
            while (HexGrid.Instance != null && HexGrid.Instance.RedrawPending) yield return null;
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
                foreach (var p in players)
                {
                    AddPoints(p.Index, Income(p) - Upkeep.For(p)); // its groups' upkeep, as for the human
                    Upkeep.Settle(p, Points(p.Index), () => Income(p));
                }
            frameTime.Restart();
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
            var territory = TerritoryManager.Instance;
            var evolution = EvolutionManager.Instance;
            int items = evolution != null ? TraitBonuses.Income(p.Index, evolution.CopiesOf(p).Select(c => c.species)) : 0; // items that earn EP
            return (territory != null ? territory.Income(p) : 0) + items // its centers' landforms, grown with the periods, as for the human
                 + RealmAbilities.Income(p) // realm abilities that earn EP
                 + Bioworks.Income(p);      // and bioworks
        }

        private static FactionPersonality Personality(Player p) => p.Faction?.personality ?? new FactionPersonality();

        // This frame's share of the thinking is used up (FrameBudgetMs): the caller yields a frame
        private bool OverBudget => frameTime.Elapsed.TotalMilliseconds > FrameBudgetMs;

        // A group's reach this turn, worked out once and reused by every choice it makes (attack,
        // raid, march, move); worked out again once it has moved, spent actions or the frame changed
        private ColonyGroup rangeOf;
        private MoveRange rangeCache;
        private HexCell rangeCell;
        private int rangeActions, rangeFrame = -1;
        private MoveRange RangeOf(ColonyGroup g)
        {
            if (rangeCache == null || rangeOf != g || rangeCell != g.Cell || rangeActions != g.ActionsLeft || rangeFrame != Time.frameCount)
            {
                rangeCache = MoveRange.For(g, Colonies);
                rangeOf = g; rangeCell = g.Cell; rangeActions = g.ActionsLeft; rangeFrame = Time.frameCount;
            }
            return rangeCache;
        }

        // ---------- AI players ----------

        private IEnumerator PlayTurn(Player player)
        {
            if (Evolution == null) yield break;
            var strategy = AiStrategy.For(player);
            var mood = strategy.Mood(Personality(player));
            PickScouts(player, strategy);
            // (their species' items come by their tasks, as the human player's: Progression/TreeTasks)
            foreach (var copy in Evolution.CopiesOf(player).ToList())
            {
                if (OverBudget) { yield return null; frameTime.Restart(); }
                var g = copy.group;
                if (g == null || !Colonies.Groups.Contains(g) || g.JustBorn || g.IsBusy) continue;
                bool special = false, done = false;
                foreach (var step in strategy.order)
                {
                    if (step != "evolve" && !special)
                    {
                        special = true;
                        AnimalActions.TryAi(g, rng); // a special action first, if a foe is next to it (World/AnimalActions)
                    }
                    switch (step)
                    {
                        case "evolve":
                            done = TryEvolve(copy, mood, strategy);
                            break;
                        case "attack":
                        {
                            var attack = ChooseAttack(g, mood, strategy);
                            if (attack.foe == null) break;
                            bool onHuman = attack.foe.Owner != null && attack.foe.Owner.IsHuman;
                            if (onHuman) { var w = WaitForCamera(); while (w.MoveNext()) yield return w.Current; }
                            if (Colonies.Groups.Contains(g) && !g.IsBusy && Attack(g, attack.tile, attack.from, attack.range))
                            {
                                if (onHuman) { var w = Shown(g); while (w.MoveNext()) yield return w.Current; }
                                done = true;
                            }
                            break;
                        }
                        case "raid":
                        {
                            var raid = RaidTarget(g, mood, strategy);
                            if (raid.center == null) break;
                            bool onHuman = raid.center.Owner.IsHuman;
                            if (onHuman) { var w = WaitForCamera(); while (w.MoveNext()) yield return w.Current; }
                            if (Colonies.Groups.Contains(g) && !g.IsBusy && Colonies.Travel(g, raid.path))
                            {
                                if (onHuman) { var w = Shown(g); while (w.MoveNext()) yield return w.Current; }
                                done = true;
                            }
                            break;
                        }
                        case "build":     done = TryBuild(copy, mood, strategy); break;
                        case "found":     done = TryFound(copy, mood, strategy); break;
                        case "reproduce": done = TryReproduce(copy, mood, strategy); break;
                        case "move":      done = TryGather(copy, strategy) || TryScout(g) || TrySettle(copy, strategy) || TryMarch(g, mood, strategy)
                                                 || TryMove(g, mood.expansion * strategy.wanderScale * 2f, strategy.explorePull * mood.expansion); break;
                    }
                    if (done) break;
                }
            }
        }

        // The link worth working towards: its target alive by now, the latest and strongest first
        private static EvolutionLink BestLink(string species, GeologicalAge age, AiStrategy strategy) =>
            EvolutionData.From(species)
                .Select(l => (l, d: GameDataLoader.GetSpecies(l.to)))
                .Where(x => x.d != null && !string.IsNullOrEmpty(x.d.model) && (!Enum.TryParse(x.d.firstAge, true, out GeologicalAge a) || a <= age))
                .OrderByDescending(x => Strength(x.d, strategy) + (TowardWisdom(x.d.id) ? strategy.wisdomPull : 0f))
                .Select(x => x.l)
                .FirstOrDefault();

        // ---------- Aiming to win (Progression/Victory) ----------

        // Homo sapiens and every species that can evolve, link by link, into it
        private static HashSet<string> wisdomPath;
        private static bool TowardWisdom(string species)
        {
            if (wisdomPath == null)
            {
                wisdomPath = new HashSet<string>();
                var open = new Stack<string>();
                open.Push(Victory.IntelligenceSpecies);
                while (open.Count > 0)
                {
                    var s = open.Pop();
                    if (!wisdomPath.Add(s)) continue;
                    foreach (var l in EvolutionData.To(s)) open.Push(l.from);
                }
            }
            return wisdomPath.Contains(species);
        }

        // A rival's cradle, still in its founder's hands or another rival's (Victory.HasDominion)
        private static bool RivalCradle(HabitatCenter c, Player me) =>
            c?.Owner != null && c.Owner.Index != me.Index && TerritoryManager.Instance != null && TerritoryManager.Instance.CradleOf(c) != null;

        // A wonder still to come that asks for this biowork (Victory.AllWonders)
        private static WonderDefinition WonderFor(Player p, BioworkDefinition def) =>
            def == null || Victory.Instance == null ? null
            : Victory.AllWonders.FirstOrDefault(w => w.works.Contains(def.id) && Victory.Instance.Holder(w.id) == null); // (not one a rival already has)

        // One step of a march toward the nearest rival cradle it can stand near: the reachable tile
        // closest to it. The only far goal an AI group plans for, and only toward a center its player
        // has seen (otherwise every choice of where to go is short-sighted: TryMove)
        private bool TryMarch(ColonyGroup g, FactionPersonality mood, AiStrategy st)
        {
            var territory = TerritoryManager.Instance;
            if (territory == null || st.cradleMarch <= 0f || !g.CanMove || !g.HasActions() || !g.CanAttack) return false;
            if (rng.NextDouble() > st.cradleMarch * mood.aggression) return false;
            var target = territory.Centers.Where(c => c.Cell != null && RivalCradle(c, g.Owner) && FogOfWar.Explored(g.Owner, c.Cell, g.Layer))
                                          .OrderBy(c => territory.Distance(c.Cell, g.Cell)).FirstOrDefault();
            if (target == null) return false;
            var range = RangeOf(g);
            int now = territory.Distance(target.Cell, g.Cell);
            var to = range.Destinations.Where(c => c != g.Cell && g.CanLiveAt(c) && TerrainStress.Of(g, c) <= 0f && range.HurtTo(c) <= 0f)
                                       .OrderBy(c => territory.Distance(target.Cell, c)).FirstOrDefault();
            if (to == null || territory.Distance(target.Cell, to) >= now) return false;
            var path = range.PathTo(to);
            return path != null && path.Count > 0 && Colonies.Travel(g, path);
        }

        private static float Strength(SpeciesDefinition d, AiStrategy st)
        {
            var s = CombatStats.Of(d);
            return s.attack * st.strengthAttack + s.defense * st.strengthDefense + s.hp * st.strengthHp + s.moves * st.strengthMoves;
        }

        private bool TryEvolve(OwnedCopy copy, FactionPersonality mood, AiStrategy st)
        {
            float pull = st.wisdomPull * (0.5f + mood.evolution);
            var ready = EvolutionData.From(copy.species).Where(l => Evolution.CanEvolve(l, copy))
                .OrderByDescending(l => Strength(GameDataLoader.GetSpecies(l.to), st) + (TowardWisdom(l.to) ? pull : 0f)).FirstOrDefault();
            if (ready == null) return false;
            bool wisdom = st.wisdomPull > 0f && ready.to == Victory.IntelligenceSpecies; // the win itself: always
            if (!wisdom && rng.NextDouble() > st.evolveBase + st.evolveByMood * mood.evolution) return false;
            return Evolution.Evolve(ready, copy, out _);
        }

        // ---------- Habitat centers ----------

        // A rival's habitat center it can walk onto this turn (its tile free), now and then
        private (HabitatCenter center, List<HexCell> path) RaidTarget(ColonyGroup g, FactionPersonality mood, AiStrategy st)
        {
            var territory = TerritoryManager.Instance;
            if (territory == null || !g.CanMove || !g.HasActions()) return default;
            var range = RangeOf(g);
            // a rival's cradle first (Total Dominion), then the nearest
            var center = territory.Centers.Where(c => c.Owner != null && c.Owner.Index != g.Owner.Index && range.Destinations.Contains(c.Cell))
                                          .OrderByDescending(c => RivalCradle(c, g.Owner)).ThenBy(c => range.StepsTo(c.Cell)).FirstOrDefault();
            if (center == null) return default;
            float chance = st.raidBase + st.raidByAggression * mood.aggression + (RivalCradle(center, g.Owner) ? st.cradleRaid * (0.5f + mood.aggression) : 0f);
            if (rng.NextDouble() > chance) return default;
            var path = center != null ? range.PathTo(center.Cell) : null;
            return path != null && path.Count > 0 ? (center, path) : default;
        }

        // Settles a group down into a new habitat center once the player has animals to spare (two
        // more groups than twice its centers), more often the more expansive it is
        private bool TryFound(OwnedCopy copy, FactionPersonality mood, AiStrategy st)
        {
            var territory = TerritoryManager.Instance;
            var player = copy.group?.Owner;
            if (territory == null || player == null) return false;
            if (settleGoals.TryGetValue(copy.group, out var site) && site == copy.group.Cell) // a settler at the site it walked to
            {
                settleGoals.Remove(copy.group);
                if (territory.FoundBlocker(copy.group) == null && territory.Found(copy.group, out _)) return true;
            }
            if (!CanSpareSettler(player, st)) return false;
            int landforms = territory.Preview(copy.group.Cell, copy.group.HoldLayer, player).landforms.Count;
            // surely where the range is good enough and it keeps its reserve (a center is free unless the group keeps, foundKeeps)
            int cost = TerritoryManager.Keeps(copy.group) ? Evolution.FoundCost(copy.group) : 0;
            bool sure = st.foundReserve >= 0f && Points(player.Index) - cost >= st.foundReserve && landforms >= st.foundMinLandforms;
            if (!sure && rng.NextDouble() > st.foundBase + st.foundByExpansion * mood.expansion) return false;
            // rather where the land is varied: a center earns for each landform in its range
            if (!sure && rng.NextDouble() > landforms / Mathf.Max(0.1f, st.foundLandforms)) return false;
            return territory.FoundBlocker(copy.group) == null && territory.Found(copy.group, out _);
        }

        // Whether `player` has groups enough to spare one for a new habitat center
        private bool CanSpareSettler(Player player, AiStrategy st) =>
            Evolution.CopiesOf(player).Count(c => c.group != null) >= st.foundSpareBase + st.foundSparePerCenter * player.Centers.Count + st.foundGateShift;

        // ---------- Far goals: scouting and settling ----------

        // Its scouts this turn: those it had, while they still have somewhere to go, and more of its
        // groups that can move up to AiStrategy.scoutShare of them, the farthest-sighted and quickest first
        private void PickScouts(Player player, AiStrategy st)
        {
            settleLooked.Remove(player.Index);
            foreach (var gone in scoutGoals.Keys.Concat(settleGoals.Keys).Where(g => g == null || !Colonies.Groups.Contains(g)).ToList())
            {
                scoutGoals.Remove(gone);
                settleGoals.Remove(gone);
            }
            var gathered = st.wonderGather > 0f ? WonderPatches(player) : new HashSet<HexCell>(); // (those in a wonder's patch stay in it)
            var movers = Evolution.CopiesOf(player).Select(c => c.group).Where(g => g != null && g.CanMove && Colonies.Groups.Contains(g) && !gathered.Contains(g.Cell)).ToList();
            int want = st.scoutShare <= 0f || movers.Count < 2 ? 0 : Mathf.Clamp(Mathf.RoundToInt(movers.Count * st.scoutShare), 1, st.scoutMax);
            var mine = scoutGoals.Keys.Where(g => g.Owner == player).ToList();
            foreach (var extra in mine.Skip(want)) scoutGoals.Remove(extra);
            foreach (var g in movers.Where(g => !scoutGoals.ContainsKey(g) && !settleGoals.ContainsKey(g))
                                    .OrderByDescending(g => FogOfWar.Vision(g) * 2 + CombatStats.Of(g.Definition).moves)
                                    .Take(Mathf.Max(0, want - Mathf.Min(want, mine.Count))))
                scoutGoals[g] = null; // its goal is picked when it moves (TryScout)
        }

        // The patches toward wonders still to be had that `player` has begun (Victory.PatchOf)
        private static HashSet<HexCell> WonderPatches(Player player)
        {
            var cells = new HashSet<HexCell>();
            if (Victory.Instance == null) return cells;
            foreach (var w in Victory.AllWonders)
                if ((w.patch > 0 || w.cluster > 0) && Victory.Instance.Holder(w.id) == null)
                    cells.UnionWith(Victory.PatchOf(player, w));
            return cells;
        }

        // Living Wonders, for a wonder of groups or bioworks side by side (patch, cluster) still to be had
        // that this group counts toward or can build for (AiStrategy.wonderGather): in the patch its
        // player has begun, it stays (a builder of a cluster moves on); else, up to GatherReach tiles off, it walks to a free tile beside
        // the patch where it can live (and build, in one of its player's ranges, if the wonder asks for
        // works: TryBuild builds there)
        private bool TryGather(OwnedCopy copy, AiStrategy st)
        {
            var g = copy.group;
            var player = g?.Owner;
            var victory = Victory.Instance;
            var territory = TerritoryManager.Instance;
            if (st.wonderGather <= 0f || victory == null || player == null || !g.CanMove || !g.HasActions()) return false;
            if (scoutGoals.ContainsKey(g) || settleGoals.ContainsKey(g) || rng.NextDouble() > st.wonderGather) return false;
            var work = Bioworks.For(g.Definition);
            foreach (var w in Victory.AllWonders)
            {
                if ((w.patch <= 0 && w.cluster <= 0) || victory.Holder(w.id) != null || Victory.Reached(player, w)) continue;
                bool builds = work != null && w.works.Contains(work.id);
                if (w.cluster > 0 ? !builds : !Victory.Counts(w, copy, player) || (w.works.Count > 0 && !builds)) continue;
                var patch = Victory.PatchOf(player, w);
                if (patch.Count == 0) continue; // (none begun: TryBuild or breeding begins one)
                if (patch.Contains(g.Cell) && w.patch > 0) return true; // counted in it: it stays (a builder in a cluster moves on to build beside it)
                bool Beside(HexCell c) =>
                    !patch.Contains(c) && HexGrid.Instance.GetNeighbors(c).Any(patch.Contains) && g.CanLiveAt(c)
                    && (w.works.Count == 0 || Bioworks.Instance?.At(c) == null && territory != null && territory.RangeOf(c, player) != null);
                if (Beside(g.Cell)) return w.works.Count == 0; // there: it stays (to build next turn, TryBuild)
                var to = Reachable(g, GatherReach).Select(x => x.cell).FirstOrDefault(Beside);
                if (to != null && StepToward(g, to)) return true;
            }
            return false;
        }

        // A scout's move: a step toward the nearest ground its player hasn't seen in its layer (its goal
        // stays until it has been seen); with none in reach it is a scout no more
        private bool TryScout(ColonyGroup g)
        {
            if (!scoutGoals.TryGetValue(g, out var goal) || !g.CanMove || !g.HasActions()) return false;
            if (goal == null || FogOfWar.Explored(g.Owner, goal, g.Layer))
            {
                var others = scoutGoals.Where(x => x.Key != g && x.Key.Owner == g.Owner && x.Value != null).Select(x => x.Value).ToList();
                var territory = TerritoryManager.Instance;
                goal = Nearest(g, c => !FogOfWar.Explored(g.Owner, c, g.Layer)
                                       && (territory == null || others.All(o => territory.Distance(o, c) >= ScoutsApart)));
                if (goal == null) { scoutGoals.Remove(g); return false; }
                scoutGoals[g] = goal;
            }
            if (StepToward(g, goal)) return true;
            scoutGoals[g] = null; // (blocked this turn: another goal next time)
            return false;
        }

        // A settler's move: once its player can spare a group for a new habitat center and has no
        // settler on the way, the group picks the best site up to AiStrategy.settleReach tiles off, if it
        // is better than where it stands (more landforms in range), and walks there; TryFound founds it
        private bool TrySettle(OwnedCopy copy, AiStrategy st)
        {
            var g = copy.group;
            var territory = TerritoryManager.Instance;
            if (st.settleReach <= 0 || territory == null || g?.Owner == null || !g.CanMove || !g.HasActions()) return false;
            if (!settleGoals.TryGetValue(g, out var site))
            {
                if (settleGoals.Keys.Any(o => o.Owner == g.Owner) || scoutGoals.ContainsKey(g) || !CanSpareSettler(g.Owner, st)) return false;
                if (!settleLooked.Add(g.Owner.Index)) return false; // (one search a turn: it weighs every site in reach)
                if (TerritoryManager.Keeps(g) && Points(g.Owner.Index) < Evolution.FoundCost(g)) return false;
                int here = territory.FoundBlocker(g) == null ? territory.Preview(g.Cell, g.HoldLayer, g.Owner).landforms.Count : -1;
                site = BestSite(g, st.settleReach, out int landforms);
                if (site == null || landforms <= here) return false;
                settleGoals[g] = site;
            }
            if (!CanSettle(g, site)) { settleGoals.Remove(g); return false; } // taken or crowded meanwhile
            return site != g.Cell && StepToward(g, site);
        }

        // Whether a center of g's could go on `cell` (as TerritoryManager.FoundBlocker, but for there)
        private static bool CanSettle(ColonyGroup g, HexCell cell)
        {
            var territory = TerritoryManager.Instance;
            if (territory == null || cell == null || !g.CanLiveAt(cell) || TerrainStress.Of(g, cell) > 0f) return false;
            if (cell.IsMountain && !RealmAbilities.Has(g.Owner, RealmAbilities.MountainCenters)) return false;
            if (Bioworks.Instance?.At(cell) != null || territory.CenterAt(cell) != null) return false;
            return territory.CenterWithin(cell, TerritoryManager.MinCenterGap, Niches.HoldLayer(g.Layer, cell)) == null;
        }

        // The site up to `reach` tiles off with the most landforms in range, the nearest of those
        private HexCell BestSite(ColonyGroup g, int reach, out int landforms)
        {
            var territory = TerritoryManager.Instance;
            HexCell best = null;
            int bestForms = -1, bestSteps = int.MaxValue;
            foreach (var (cell, steps) in Reachable(g, reach))
            {
                if (!CanSettle(g, cell)) continue;
                int forms = territory.Preview(cell, Niches.HoldLayer(g.Layer, cell), g.Owner).landforms.Count;
                if (forms > bestForms || forms == bestForms && steps < bestSteps) { best = cell; bestForms = forms; bestSteps = steps; }
            }
            landforms = bestForms;
            return best;
        }

        // A step toward a far goal: the tile it can reach this turn whose way on to the goal is
        // shortest (over ground it can enter), on ground it is made for where it can
        private bool StepToward(ColonyGroup g, HexCell goal)
        {
            var toGoal = new Dictionary<HexCell, int>();
            foreach (var (cell, steps) in Reachable(g, int.MaxValue, goal)) toGoal[cell] = steps;
            if (!toGoal.TryGetValue(g.Cell, out int now)) return false; // cut off from it
            var range = RangeOf(g);
            var options = range.Destinations.Where(c => c != g.Cell && toGoal.ContainsKey(c) && toGoal[c] < now && g.CanLiveAt(c)).ToList();
            var suited = options.Where(c => TerrainStress.Of(g, c) <= 0f && range.HurtTo(c) <= 0f).ToList();
            if (suited.Count > 0) options = suited;
            var to = options.OrderBy(c => toGoal[c]).FirstOrDefault();
            if (to == null) return false;
            var path = range.PathTo(to);
            return path != null && path.Count > 0 && Colonies.Travel(g, path);
        }

        // The first tile, nearest first, over ground g can enter, that `wanted` takes
        private HexCell Nearest(ColonyGroup g, Func<HexCell, bool> wanted) =>
            Reachable(g, int.MaxValue).Select(x => x.cell).Skip(1).FirstOrDefault(wanted);

        // The tiles g could walk to over ground it can enter (any tile at the edge: the unknown counts),
        // nearest first, with the steps to each, up to `reach` steps and GoalSearch tiles; from `from`
        // (its own tile by default) outward
        private IEnumerable<(HexCell cell, int steps)> Reachable(ColonyGroup g, int reach, HexCell from = null)
        {
            var grid = HexGrid.Instance;
            var start = from ?? g.Cell;
            if (grid == null || start == null) yield break;
            var steps = new Dictionary<HexCell, int> { [start] = 0 };
            var open = new Queue<HexCell>();
            open.Enqueue(start);
            while (open.Count > 0 && steps.Count <= GoalSearch)
            {
                var c = open.Dequeue();
                int s = steps[c];
                yield return (c, s);
                if (s >= reach) continue;
                foreach (var n in grid.GetNeighbors(c))
                    if (n != null && !steps.ContainsKey(n) && (n == g.Cell || g.CanEnter(c, n)))
                    {
                        steps[n] = s + 1;
                        open.Enqueue(n);
                    }
            }
        }

        // Builds the group's biowork (Bioworks) where it stands, if that is in the range of one of
        // the player's habitat centers, once the player has animals to spare (three groups or more),
        // now and then: next to its own of the same kind if they
        // help each other (clusterIncome, clusterDefense), away from them if they don't
        private bool TryBuild(OwnedCopy copy, FactionPersonality mood, AiStrategy st)
        {
            var works = Bioworks.Instance;
            var g = copy.group;
            if (works == null || g?.Owner == null || Bioworks.For(g.Definition) == null || settleGoals.ContainsKey(g)) return false; // (a settler keeps its site free)
            if (Evolution.CopiesOf(g.Owner).Count(c => c.group != null) < st.buildMinGroups) return false;
            var def = Bioworks.For(g.Definition);
            var wonder = st.wonderBuild > 0f || st.wonderGather > 0f ? WonderFor(g.Owner, def) : null; // Living Wonders
            // next to its patch toward a wonder of works side by side (where TryGather brought it): surely
            if (st.wonderGather > 0f && wonder != null && Victory.PatchOf(g.Owner, wonder) is { Count: > 0 } patch && !patch.Contains(g.Cell)
                && HexGrid.Instance.GetNeighbors(g.Cell).Any(patch.Contains))
                return works.Blocker(g) == null && works.Build(g, out _);
            if (rng.NextDouble() > st.buildBase + st.buildByExpansion * mood.expansion + (wonder != null ? st.wonderBuild * (0.5f + mood.expansion) : 0f)) return false;
            int mates = HexGrid.Instance.GetNeighbors(g.Cell).Count(n => works.At(n) is Biowork w && w.Definition == def && w.Owner != null && w.Owner.Index == g.Owner.Index);
            float together = def.clusterIncome + def.clusterDefense * 10f;
            if (wonder != null && (wonder.cluster > 0 || wonder.patch > 0)) together = Mathf.Max(together, 1f); // the wonder wants them side by side
            if (mates > 0 && together < 0f) return false;
            if (mates == 0 && together > 0f && works.Of(g.Owner).Any(w => w.Definition == def) && rng.NextDouble() < 0.5) return false; // rather by the others
            return works.Blocker(g) == null && works.Build(g, out _);
        }

        private bool TryReproduce(OwnedCopy copy, FactionPersonality mood, AiStrategy st)
        {
            if (Evolution.TurnsUntilReproduce(copy) > 0 || !Evolution.CanAffordReproduce(copy)) return false;
            // it breeds only when it needs to (it used to breed whenever it had EP to spare, filling the map):
            if (!NeedsYoung(copy, mood, st)) return false;
            // ... and not when the young's upkeep would leave it earning nothing (Upkeep)
            var owner = PlayerManager.Instance?.Players.FirstOrDefault(p => p.Index == copy.player);
            //     (with upkeepHorizon: unless its EP in hand would pay the shortfall for that many turns)
            if (owner != null)
            {
                float left = Income(owner) - Upkeep.For(owner) - Upkeep.Exact(GameDataLoader.GetSpecies(copy.species), owner);
                if (st.upkeepHorizon > 0f) left += Mathf.Max(0, Points(owner.Index) - Evolution.ReproduceCostFor(copy)) / st.upkeepHorizon;
                if (left <= 0f) return false;
            }
            var cells = Evolution.ReproduceCells(copy);
            if (cells.Count == 0) return false;
            return Evolution.Reproduce(copy, out _, cells[0]);
        }

        // Why a computer player breeds: one more group of this species would bring it closer to a
        // wonder still to be had (Victory.WantsMoreOf); the species is down to its last group, or the
        // player to very few (so it doesn't die out); or it wants to settle a new habitat center and has
        // no animals to spare (TryFound), now and then, the more expansive the more often
        private bool NeedsYoung(OwnedCopy copy, FactionPersonality mood, AiStrategy st)
        {
            var player = copy.group?.Owner;
            if (player == null) return false;
            if (Victory.WantsMoreOf(player, copy)) return true;
            if (st.wonderGather > 0f && BreedsForItem(copy)) return true;
            var mine = Evolution.CopiesOf(player).Where(c => c.group != null).ToList();
            if (mine.Count(c => c.species == copy.species) <= 1 && mine.Count <= 3) return true;
            int spare = st.foundSpareBase + st.foundSparePerCenter * player.Centers.Count;
            return mine.Count < spare && rng.NextDouble() < st.reproduceBase + st.reproduceByExpansion * mood.expansion;
        }

        // Living Wonders: whether its species can come by breeding (the item's task, TreeTasks
        // "reproduce") to a Functions or Behaviors item it hasn't yet that a wonder still to be had asks
        // its groups to have (WonderWho.traits: mass spawning's synchronised spawning); a young comes
        // next to it, so the next birth is beside its own kind (the "crowd" the task may ask)
        private bool BreedsForItem(OwnedCopy copy)
        {
            var player = copy.group?.Owner;
            var def = copy.group?.Definition;
            var progression = ProgressionManager.Instance;
            var traits = player != null && def != null ? Evolution.TraitsOf(player.Index, def.id) : null;
            if (traits == null || progression == null || Victory.Instance == null) return false;
            foreach (var w in Victory.AllWonders)
            {
                if (w.who?.traits == null || w.who.traits.Count == 0 || Victory.Instance.Holder(w.id) != null) continue;
                foreach (var id in w.who.traits)
                {
                    if (traits.functions.Contains(id) || traits.behaviors.Contains(id)) continue;
                    var behavior = progression.Ethology?.Get(id);
                    var node = behavior ?? progression.Morphology?.Get(id);
                    if (node?.task?.kind == "reproduce" && EvolutionData.CanAcquire(def, node, behavior == null)) return true;
                }
            }
            return false;
        }

        // ---------- Fighting ----------

        // The most worthwhile foe it can reach this turn, if any is worth attacking
        private (ColonyGroup foe, HexCell tile, HexCell from, MoveRange range) ChooseAttack(ColonyGroup g, FactionPersonality mood, AiStrategy st)
        {
            if (!g.CanAttack || !g.CanStrike) return default;
            var range = RangeOf(g);
            ColonyGroup best = null;
            HexCell bestTile = null, bestFrom = null;
            float bestScore = 0f;
            foreach (var kv in range.AttackFrom)
            {
                var foe = Combat.Defender(g, kv.Key);
                if (foe == null || !Combat.CanFight(g, foe)) continue;
                float score = AttackScore(g, foe, mood, st);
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
        private static float AttackScore(ColonyGroup g, ColonyGroup foe, FactionPersonality mood, AiStrategy st)
        {
            if (Ink.CanEscape(foe, g)) return 0f; // it would only slip away
            bool predation = Combat.Swallows(g, foe);
            var forecast = Combat.Parasitizes(g, foe) ? Combat.Predict(g, foe, false) : default; // a share of its host's HP
            float dealt = forecast.canFight ? forecast.dealt : Combat.Damage(g, foe);
            bool kills = predation || dealt >= foe.Hp;
            float back = kills ? 0f : forecast.canFight ? forecast.back : Combat.BackDamage(foe, g);
            float risk = back / Mathf.Max(0.1f, g.Hp); // 1 = the counterattack would kill it
            if (risk >= st.maxRisk) return 0f;
            float gain = predation ? st.gainPredation : kills ? st.gainKill : dealt / Mathf.Max(1f, foe.MaxHp);
            float value = gain - risk * (st.riskBase + mood.caution);
            // whom it's keen to fight
            float keen = foe.Owner == null ? st.keenWildBase + st.keenWildByAggression * mood.aggression // wild animals
                       : foe.Owner.IsHuman ? mood.aggression * st.keenHuman                           // the human player
                       : mood.aggression * st.keenAi;                                                 // other AI players
            if (st.hungryAlwaysHunts && predation && Diets.Starving(g)) keen = Mathf.Max(keen, 1f);   // hungry: it hunts
            if (g.Owner != null && NearHome(g.Owner, foe.Cell, st.homeReach)) { value += st.homeGain; keen *= st.homeKeen; } // at home: drives it off
            return value * keen > st.attackThreshold ? value * keen : 0f;
        }

        // `cell` in one of the player's habitat centers' ranges, or within `reach` tiles of one
        private static bool NearHome(Player owner, HexCell cell, int reach)
        {
            var territory = TerritoryManager.Instance;
            if (territory == null || cell == null) return false;
            foreach (var c in territory.Centers)
                if (c.Owner != null && c.Owner.Index == owner.Index && c.Cell != null
                    && (c.InRange(cell) || c.Cell.Coordinates.DistanceTo(cell.Coordinates) <= reach)) return true;
            return false;
        }

        // ---------- Moving ----------

        // Hungry: to the nearest tile with food. Otherwise, with chance `wander`, outward: to a free
        // tile it can live on, away from its own kind
        private bool TryMove(ColonyGroup g, float wander, float explore = 0f)
        {
            if (!g.CanMove || !g.HasActions()) return false;
            bool hungry = Diets.Starving(g);
            if (!hungry && rng.NextDouble() > wander * 0.5) return false;
            var range = RangeOf(g);
            var options = range.Destinations.Where(c => c != g.Cell && g.CanLiveAt(c)).ToList();
            // ground it is made for, where there is any (other ground costs HP, TerrainStress)
            var suited = options.Where(c => TerrainStress.Of(g, c) <= 0f && range.HurtTo(c) <= 0f).ToList();
            if (suited.Count > 0) options = suited;
            if (options.Count == 0) return false;
            HexCell to;
            if (hungry) to = options.OrderBy(c => range.StepsTo(c)).First();
            else
            {
                // short-sighted: it compares only a handful of the tiles it can reach this turn, and only
                // what lies right round each (no search for a far goal: only TryMarch plans one)
                var sample = options.Count <= SampledOptions ? options
                           : options.OrderBy(_ => rng.Next()).Take(SampledOptions).ToList();
                if (g.Owner != null && explore > 0f && rng.NextDouble() < explore)
                {
                    // Whole Earth: toward the unexplored next to it
                    int Unknown(HexCell c) => HexGrid.Instance.GetNeighbors(c).Count(n => n != null && !FogOfWar.Explored(g.Owner, n, g.Layer))
                                              + (FogOfWar.Explored(g.Owner, c, g.Layer) ? 0 : 1);
                    int most = sample.Max(Unknown);
                    var fresh = most > 0 ? sample.Where(c => Unknown(c) == most).ToList() : sample;
                    to = fresh[rng.Next(fresh.Count)];
                }
                else
                {
                    // spread out: the tile with the fewest groups of the same owner around it
                    int Crowd(HexCell c) => HexGrid.Instance.GetNeighbors(c).Sum(n => Colonies.GroupsAt(n).Count(o => o != g && o.Owner == g.Owner));
                    int least = sample.Min(Crowd);
                    var spread = sample.Where(c => Crowd(c) == least).ToList();
                    to = spread[rng.Next(spread.Count)];
                }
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
            // the tiles near any player's group: wild groups there play a full turn, the rest a short one
            var near = new HashSet<HexCell>();
            foreach (var p in Colonies.Groups)
                if (p != null && p.Owner != null && p.Cell != null)
                    foreach (var c in HexGrid.Instance.GetCellsInRange(p.Cell, WildActiveReach)) near.Add(c);
            foreach (var g in wild)
            {
                if (OverBudget) { yield return null; frameTime.Restart(); }
                if (!Colonies.Groups.Contains(g) || g.IsBusy || g.JustBorn) continue;
                // sits the turn out unless it acts (any action ends it): then it heals, as a stationed group
                g.Stationed = true;

                // far from every player: it rests, now and then breeds or steps onto a neighbouring tile
                if (!near.Contains(g.Cell))
                {
                    if (total < WildTotal && perSpecies[g.Definition.id] < WildPerSpecies && g.Hp >= 0.6f * g.MaxHp
                        && rng.NextDouble() < WildBreedChance && Breed(g))
                    {
                        g.Stationed = false;
                        total++;
                        perSpecies[g.Definition.id]++;
                    }
                    else if (rng.NextDouble() < WildWander * 0.5f || Diets.Starving(g)) StepAside(g);
                    continue;
                }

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
                    continue;
                }
                TryMove(g, WildWander); // roams, toward the fewest of its kind, never onto a player's territory
            }
        }

        // A far-off wild group's whole move: onto a random free neighbouring tile it is made for, never
        // onto a player's territory (no search for where to go)
        private void StepAside(ColonyGroup g)
        {
            if (!g.CanMove || !g.HasActions()) return;
            var def = g.Definition;
            var steps = HexGrid.Instance.GetNeighbors(g.Cell)
                .Where(n => n != null && g.CanEnter(n) && g.CanLiveAt(n) && TerrainStress.Of(g, n) <= 0f
                            && !SpeciesColonies.WildBarred(n, Niches.HoldLayer(def, n)) && Colonies.GroupAt(n, Niches.Of(def, n)) == null)
                .ToList();
            if (steps.Count > 0 && Colonies.Travel(g, new List<HexCell> { steps[rng.Next(steps.Count)] })) g.Stationed = false;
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
                                           : ColonyGroup.CanPlace(def, c) && !SpeciesColonies.WildBarred(c, Niches.HoldLayer(def, c)) && Colonies.GroupAt(c, Niches.Of(def, c)) == null && !Colonies.HeldByOther(c, null, def) && FoodWeb.HasFood(def, c, Colonies, null))
                .ToList();
            if (cells.Count == 0) return false;
            var young = Colonies.SpawnColony(def, cells[rng.Next(cells.Count)], null, rng.Next());
            if (young == null) return false;
            young.BornTurn = TurnManager.Instance != null ? TurnManager.Instance.CurrentTurn : 0;
            return true;
        }
    }
}
