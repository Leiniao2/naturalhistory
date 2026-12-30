using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Players;
using NaturalHistory.Territory;
using NaturalHistory.World;
using UnityEngine;

namespace NaturalHistory.Progression
{
    // A biological wonder (wonders.json): something life builds or becomes that the world would
    // remember, as the Great Barrier Reef. A player brings it about once (Victory.Wonders) and keeps
    // it, whatever becomes of what made it.
    //   works + cluster: that many of these bioworks of the player's, side by side (one connected patch)
    //   works + count:   that many of these bioworks of the player's anywhere at once
    //   species:         that many species of the player's at once
    //   groups:          that many groups of one species of the player's at once
    // and of the player's groups that match `who` (WonderWho):
    //   patch:           that many tiles side by side (one connected patch), each with such a group
    //                    (and with works: each also one of these bioworks of the player's)
    //   herd:            that many such groups at once, anywhere
    //   kinds:           that many species of such groups at once
    //   relict:          a species of the player's (of `who`) alive that many periods after it first appeared
    [Serializable]
    public class WonderDefinition
    {
        public string id, name, description;
        public List<string> works = new();
        public int cluster, count, species, groups;
        public int patch, herd, kinds, relict;
        public int perSpecies; // patch and cluster wonders: the most tiles one species counts for (0: no limit), so a reef takes several builders
        public WonderWho who = new();
    }

    // Which of a player's groups a wonder counts: every list given must match (any one entry of it)
    [Serializable]
    public class WonderWho
    {
        public string label;                         // what they are, for the goal text: "synchronous fireflies"
        public List<string> species = new();         // species ids
        public List<string> groups = new();          // species.json groups ("Penguin")
        public List<string> tags = new();            // clade tags (EvolutionData.TagsOf: "Fish")
        public List<string> abilities = new();       // abilities it can use now (Abilities.Has)
        public List<string> actions = new();         // actions it can take (AnimalActions.Of)
        public List<string> traits = new();          // Functions or Behaviors its species has acquired
        public string firstAge;                      // its species first appeared in this period
    }

    [Serializable] public class WondersFile { public List<WonderDefinition> wonders; }

    public enum VictoryKind { None, Wisdom, Dominion, Wonders, Panorama, TestOfTime }

    // How a game is won, checked at the start of every turn for every player:
    //   - Supreme Wisdom: the player has evolved Homo sapiens (IntelligenceSpecies);
    //   - Total Dominion: the player holds the cradle of every other player (TerritoryManager.CradleOf);
    //   - Living Wonders: the player has brought about WondersToWin biological wonders;
    //   - Whole Earth: every tile explored in every layer (FogOfWar: the human's fog, and what each
    //     computer player has explored), kept from one period to the next;
    //   - Test of Time: when the Quaternary ends (the present day) with nobody having won, the player
    //     with the most animals and territory together (Score).
    // The first to get there wins: the game says so once, and it can be played on.
    public class Victory : MonoBehaviour
    {
        public const string IntelligenceSpecies = "homo_sapiens";
        public const int WondersToWin = 10;

        public static Victory Instance { get; private set; }

        public static IReadOnlyList<WonderDefinition> AllWonders => all ??= Load();
        private static List<WonderDefinition> all;

        // A wonder brought about (the player, the wonder), a game won (the winner, how), for the human
        // player to hear about (GameMenus, the turn log)
        public static event Action<Player, WonderDefinition> WonderReached;
        public static event Action<Player, VictoryKind> Won;

        public Player Winner { get; private set; }
        public VictoryKind WonBy { get; private set; }

        private readonly Dictionary<int, Dictionary<string, int>> wonders = new(); // player index -> wonder id -> turn reached

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<Victory>() != null) return;
            new GameObject("Victory").AddComponent<Victory>();
        }

        private void Awake()
        {
            if (Instance != null && Instance != this) { Destroy(gameObject); return; }
            Instance = this;
        }

        private void Start()
        {
            if (TurnManager.Instance != null) TurnManager.Instance.OnTurnBegin += OnTurnBegin;
            if (PlayerManager.Instance != null) PlayerManager.Instance.PlayersChanged += OnPlayersChanged;
        }

        private void OnDestroy()
        {
            if (TurnManager.Instance != null) TurnManager.Instance.OnTurnBegin -= OnTurnBegin;
            if (PlayerManager.Instance != null) PlayerManager.Instance.PlayersChanged -= OnPlayersChanged;
            if (Instance == this) Instance = null;
        }

        private static List<WonderDefinition> Load()
        {
            var text = Resources.Load<TextAsset>("Data/wonders");
            return text != null ? JsonUtility.FromJson<WondersFile>(text.text)?.wonders ?? new List<WonderDefinition>() : new List<WonderDefinition>();
        }

        // A new game (not a load: Restore follows it): nothing reached, nobody has won
        private void OnPlayersChanged()
        {
            if (TurnManager.Restoring) return;
            wonders.Clear();
            Winner = null;
            WonBy = VictoryKind.None;
        }

        private void OnTurnBegin(int turn)
        {
            if (TurnManager.Restoring) return;
            Check(turn);
        }

        // ---------- Checks ----------

        public void Check(int turn)
        {
            var players = PlayerManager.Instance?.Players;
            if (players == null) return;
            FogOfWar.Instance?.ExploreRivals(); // what the computer players see now counts as explored
            // each wonder is one player's alone: once someone has brought it about, nobody else can
            // (on the same turn, the human first)
            foreach (var p in players.OrderByDescending(p => p.IsHuman))
                foreach (var w in AllWonders)
                    if (Holder(w.id) == null && Reached(p, w))
                    {
                        Of(p.Index)[w.id] = turn;
                        WonderRewards.Reached(p, w); // what it gives (World/WonderRewards)
                        WonderReached?.Invoke(p, w);
                    }
            if (Winner != null) return;
            foreach (var p in players.OrderByDescending(p => p.IsHuman)) // on the same turn, the human first
            {
                var kind = Achieved(p);
                if (kind == VictoryKind.None) continue;
                Winner = p;
                WonBy = kind;
                Won?.Invoke(p, kind);
                return;
            }
            // the end of the Quaternary: the fullest world takes it (ties: the human)
            if (AgeManager.Instance != null && turn > AgeManager.Instance.TotalTurns)
            {
                var best = players.OrderByDescending(Score).ThenByDescending(p => p.IsHuman).FirstOrDefault();
                if (best == null) return;
                Winner = best;
                WonBy = VictoryKind.TestOfTime;
                Won?.Invoke(best, VictoryKind.TestOfTime);
            }
        }

        // Animals alive and tiles held (every layer of a tile counts), added together: the Test of Time score
        public static int Animals(Player p) =>
            p == null || SpeciesColonies.Instance == null ? 0
            : SpeciesColonies.Instance.Groups.Where(g => g != null && g.Owner != null && g.Owner.Index == p.Index).Sum(g => g.Members.Count);
        public static int TilesHeld(Player p) => TerritoryManager.Instance != null ? TerritoryManager.Instance.AreaOf(p) : 0;
        public static int Score(Player p) => Animals(p) + TilesHeld(p);

        public VictoryKind Achieved(Player p)
        {
            if (p == null) return VictoryKind.None;
            if (HasWisdom(p)) return VictoryKind.Wisdom;
            if (HasDominion(p)) return VictoryKind.Dominion;
            if (WonderCount(p) >= WondersToWin) return VictoryKind.Wonders;
            if (ExploredShare(p) >= 1f) return VictoryKind.Panorama;
            return VictoryKind.None;
        }

        // Homo sapiens evolved by the player (a group captured, brought back or chosen at the start doesn't count)
        public static bool HasWisdom(Player p) =>
            p != null && EvolutionManager.Instance != null && EvolutionData.To(IntelligenceSpecies).Any(l => EvolutionManager.Instance.HasEvolved(l, p.Index));

        // The way to Supreme Wisdom, protist to human: twelve animals along the line to Homo sapiens,
        // each an ancestor of the next in the evolution tree
        public static readonly string[] WisdomSteps =
        {
            "choanoflagellate", "pikaia", "haikouichthys", "entelognathus_primordialis", "tiktaalik_roseae", "ichthyostega",
            "archaeothyris_florensis", "procynosuchus_delaharpeae", "morganucodon_watsoni", "purgatorius_unio",
            "australopithecus_afarensis", IntelligenceSpecies,
        };

        // How many of the steps `p` has reached: the furthest step any of its animals is, or descends
        // from, and every step before it with it (an animal past a step stands on all the earlier ones)
        public static int WisdomStepsReached(Player p)
        {
            if (p == null) return 0;
            if (HasWisdom(p)) return WisdomSteps.Length;
            var evolution = EvolutionManager.Instance;
            if (evolution == null) return 0;
            var species = evolution.CopiesOf(p).Select(c => c.species).Where(s => s != null).ToHashSet();
            for (int i = WisdomSteps.Length - 1; i >= 0; i--)
                if (species.Contains(WisdomSteps[i]) || species.Overlaps(StarterChoices.DescendantsOf(WisdomSteps[i]))) return i + 1;
            return 0;
        }

        // Every other player's cradle in p's hands (and there is someone else)
        public static bool HasDominion(Player p)
        {
            var others = Rivals(p);
            return others.Count > 0 && others.All(o => CradleHolder(o) == p);
        }

        public static List<Player> Rivals(Player p) =>
            PlayerManager.Instance?.Players.Where(o => o != p && o.StartCell != null).ToList() ?? new List<Player>();

        // Who holds a player's cradle now (themselves, a rival, or nobody)
        public static Player CradleHolder(Player p) =>
            TerritoryManager.Instance?.Centers.FirstOrDefault(c => p.StartCell != null && c.Site.Equals(p.StartSite))?.Owner;

        // The share of all tiles the human has explored, over the surface and sky (one sight) and the
        // layer under sea level (the other)
        public static float ExploredShare(Player p) => FogOfWar.ExploredShare(p);

        public bool HasWonder(Player p, string id) => p != null && wonders.TryGetValue(p.Index, out var m) && m.ContainsKey(id);
        public int WonderCount(Player p) => p != null && wonders.TryGetValue(p.Index, out var m) ? m.Count : 0;

        // The player who brought the wonder about, or null while it is still to be had (wonders are exclusive)
        public Player Holder(string id)
        {
            foreach (var (player, m) in wonders)
                if (m.ContainsKey(id)) return PlayerManager.Instance?.Players.FirstOrDefault(p => p.Index == player);
            return null;
        }

        private Dictionary<string, int> Of(int player)
        {
            if (!wonders.TryGetValue(player, out var m)) wonders[player] = m = new Dictionary<string, int>();
            return m;
        }

        // Whether `p` meets the wonder now
        public static bool Reached(Player p, WonderDefinition w) => Progress(p, w) >= Need(w, p);

        // How many works, species or groups the wonder asks of `p` (fewer with nama_reefs: RealmAbilities.WonderEaseFor)
        public static int Need(WonderDefinition w, Player p = null) =>
            Mathf.Max(1, Size(w) - RealmAbilities.WonderEaseFor(p));

        private static int Size(WonderDefinition w) =>
            w.cluster > 0 ? w.cluster : w.count > 0 ? w.count : w.species > 0 ? w.species : w.groups > 0 ? w.groups
            : w.patch > 0 ? w.patch : w.herd > 0 ? w.herd : w.kinds > 0 ? w.kinds : w.relict;

        // How far `p` has come toward the wonder (of Need)
        public static int Progress(Player p, WonderDefinition w)
        {
            var evolution = EvolutionManager.Instance;
            if (p == null) return 0;
            if (w.species > 0)
                return evolution == null ? 0 : evolution.SpeciesCount(p.Index);
            if (w.groups > 0)
                return evolution == null ? 0 : evolution.CopiesOf(p).Where(c => c.group != null).GroupBy(c => c.species).Select(g => g.Count()).DefaultIfEmpty(0).Max();
            if (w.relict > 0)
                return evolution == null || AgeManager.Instance == null ? 0
                    : evolution.CopiesOf(p).Where(c => c.group != null && Matches(w.who, c, p)).Select(c => GameDataLoader.GetSpecies(c.species)).Where(d => d != null)
                        .Select(d => (int)AgeManager.Instance.CurrentAge - FirstAge(d)).DefaultIfEmpty(0).Max();
            if (w.herd > 0 || w.kinds > 0)
            {
                if (evolution == null) return 0;
                var who = evolution.CopiesOf(p).Where(c => c.group != null && Matches(w.who, c, p)).ToList();
                return w.herd > 0 ? who.Count : who.Select(c => c.species).Distinct().Count();
            }
            if (w.patch > 0 || w.cluster > 0)
            {
                var cells = PatchCells(p, w, out var by);
                return Score(LargestPatch(cells, by, w.perSpecies), by, w.perSpecies);
            }
            var bioworks = Bioworks.Instance;
            if (bioworks == null || w.works.Count == 0) return 0;
            return bioworks.Of(p).Count(b => w.works.Contains(b.Definition.id));
        }

        // The tiles a patch or cluster wonder counts for `p`: those of its groups that match (patch),
        // each also with one of the wonder's bioworks of the player's if it asks for works; or those of
        // its bioworks of the wonder (cluster)
        // (`by`: the species each tile counts for, its biowork's builder or its group's: for perSpecies)
        private static List<HexCell> PatchCells(Player p, WonderDefinition w, out Dictionary<HexCell, string> by)
        {
            var evolution = EvolutionManager.Instance;
            by = new Dictionary<HexCell, string>();
            var works = Bioworks.Instance?.Of(p).Where(b => w.works.Contains(b.Definition.id) && b.Cell != null).ToList() ?? new List<Biowork>();
            var built = works.Select(b => b.Cell).ToHashSet();
            if (w.cluster > 0)
            {
                foreach (var b in works) by[b.Cell] = b.Builder?.id;
                return built.ToList();
            }
            if (evolution == null) return new List<HexCell>();
            var copies = evolution.CopiesOf(p).Where(c => c.group != null && c.group.Cell != null && Matches(w.who, c, p)).ToList();
            foreach (var c in copies) if (!by.ContainsKey(c.group.Cell)) by[c.group.Cell] = c.species;
            var cells = copies.Select(c => c.group.Cell).Distinct();
            return (w.works.Count > 0 ? cells.Where(built.Contains) : cells).ToList(); // (a reef with its own coral group)
        }

        // `p`'s largest patch toward a patch or cluster wonder: the tiles side by side it counts (empty
        // for other wonders); the computer players gather round it (Players/AiPlayers.TryGather)
        public static HashSet<HexCell> PatchOf(Player p, WonderDefinition w) =>
            p == null || w == null || w.patch <= 0 && w.cluster <= 0 ? new HashSet<HexCell>()
            : LargestPatch(PatchCells(p, w, out var by), by, w.perSpecies);

        // Whether the group (copy `c`, `p`'s) is one a patch, herd or kinds wonder counts
        public static bool Counts(WonderDefinition w, OwnedCopy c, Player p) => w != null && c?.group != null && p != null && Matches(w.who, c, p);

        // Whether one more group of copy `c`'s species would bring `p` closer to a wonder still to be had:
        // one asking for many groups of one species (its most numerous), a herd or a patch of such
        // groups (the computer players breed for this, Players/AiPlayers)
        public static bool WantsMoreOf(Player p, OwnedCopy c)
        {
            var victory = Instance;
            var evolution = EvolutionManager.Instance;
            if (victory == null || evolution == null || p == null || c?.group == null) return false;
            foreach (var w in AllWonders)
            {
                if (victory.Holder(w.id) != null || Progress(p, w) >= Need(w, p)) continue;
                if (w.groups > 0)
                {
                    var counts = evolution.CopiesOf(p).Where(x => x.group != null).GroupBy(x => x.species).ToDictionary(x => x.Key, x => x.Count());
                    if (counts.TryGetValue(c.species, out int mine) && mine >= counts.Values.Max()) return true;
                }
                else if ((w.herd > 0 || w.patch > 0) && Matches(w.who, c, p)) return true;
            }
            return false;
        }

        // Whether the group (`c`, `p`'s) is one the wonder counts (WonderWho)
        private static bool Matches(WonderWho who, OwnedCopy c, Player p)
        {
            if (who == null) return true;
            var def = c.group.Definition ?? GameDataLoader.GetSpecies(c.species);
            if (def == null) return false;
            if (who.species.Count > 0 && !who.species.Contains(def.id)) return false;
            if (who.groups.Count > 0 && !who.groups.Contains(def.group ?? "")) return false;
            if (who.tags.Count > 0)
            {
                var tags = EvolutionData.TagsOf(def);
                if (!who.tags.Any(t => tags.Contains(t))) return false;
            }
            if (who.abilities.Count > 0 && !who.abilities.Any(a => Abilities.Has(c.group, a))) return false;
            if (who.actions.Count > 0)
            {
                var actions = AnimalActions.Of(c.group);
                if (!who.actions.Any(a => actions.Any(x => x.id == a))) return false;
            }
            if (who.traits.Count > 0)
            {
                var t = EvolutionManager.Instance?.TraitsOf(p.Index, def.id);
                if (t == null || !who.traits.Any(x => t.functions.Contains(x) || t.behaviors.Contains(x))) return false;
            }
            if (!string.IsNullOrEmpty(who.firstAge) && !string.Equals(who.firstAge, def.firstAge, StringComparison.OrdinalIgnoreCase)) return false;
            return true;
        }

        private static int FirstAge(SpeciesDefinition d) =>
            Enum.TryParse(d.firstAge, true, out GeologicalAge a) ? (int)a : 0;

        // What a patch counts for: its tiles, but no species for more than `cap` of them (0: no limit)
        private static int Score(HashSet<HexCell> patch, Dictionary<HexCell, string> by, int cap)
        {
            if (cap <= 0 || by == null) return patch.Count;
            int n = 0, own = 0;
            foreach (var g in patch.GroupBy(c => by.TryGetValue(c, out var s) ? s : null))
                if (g.Key == null) own += g.Count(); // (a work with no known builder counts for itself)
                else n += Mathf.Min(cap, g.Count());
            return n + own;
        }

        // The largest connected patch of `cells`, side by side (by what it counts for, with perSpecies)
        private static HashSet<HexCell> LargestPatch(List<HexCell> cells, Dictionary<HexCell, string> by = null, int cap = 0)
        {
            var grid = HexGrid.Instance;
            var best = new HashSet<HexCell>();
            if (grid == null || cells.Count == 0) return best;
            var at = cells.ToHashSet();
            var seen = new HashSet<HexCell>();
            foreach (var start in at)
            {
                if (!seen.Add(start)) continue;
                var patch = new HashSet<HexCell>();
                var open = new Stack<HexCell>();
                open.Push(start);
                while (open.Count > 0)
                {
                    var c = open.Pop();
                    patch.Add(c);
                    foreach (var nb in grid.GetNeighbors(c))
                        if (nb != null && at.Contains(nb) && seen.Add(nb)) open.Push(nb);
                }
                if (Score(patch, by, cap) > Score(best, by, cap) || (patch.Count > best.Count && Score(patch, by, cap) == Score(best, by, cap))) best = patch;
            }
            return best;
        }

        // What a wonder asks, in the current language
        // (for `p`: what it asks of that player, Need)
        public static string Goal(WonderDefinition w, Player p = null)
        {
            int n = Need(w, p);
            if (w.species > 0) return Loc.F("{0} species of yours at once", n);
            if (w.groups > 0) return Loc.F("{0} groups of one species of yours at once", n);
            var who = Loc.T(w.who?.label ?? "");
            if (w.patch > 0 && w.works.Count > 0)
            {
                var side = Loc.F("{0} of your {1} side by side, each with a group of your {2}", n,
                                 string.Join(Loc.T(" or "), w.works.Select(id => Loc.T(Bioworks.Get(id)?.name ?? id))), who);
                return Limit(side, w);
            }
            if (w.patch > 0) return Loc.F("{0} groups of your {1} on tiles side by side", n, who);
            if (w.herd > 0) return Loc.F("{0} groups of your {1} at once", n, who);
            if (w.kinds > 0) return Loc.F("{0} species of your {1} at once", n, who);
            if (w.relict > 0) return Loc.F("One of your {1} still alive {0} periods after its species first appeared", n, who);
            var names = string.Join(Loc.T(" or "), w.works.Select(id => Loc.T(Bioworks.Get(id)?.name ?? id)));
            var goal = w.cluster > 0 ? Loc.F("{0} of your {1} side by side", n, names)
                                     : Loc.F("{0} of your {1} at once", n, names);
            return Limit(goal, w);
        }

        // The goal with what perSpecies adds: every one by a different species, or no species for more than so many
        private static string Limit(string goal, WonderDefinition w) =>
            w.perSpecies <= 0 ? goal
            : w.perSpecies == 1 ? Loc.F("{0}, each by a different species", goal)
            : Loc.F("{0}, at most {1} by one species", goal, w.perSpecies);

        public static string Name(VictoryKind kind) => kind switch
        {
            VictoryKind.Wisdom   => Loc.T("Supreme Wisdom"),
            VictoryKind.Dominion => Loc.T("Total Dominion"),
            VictoryKind.Wonders  => Loc.T("Living Wonders"),
            VictoryKind.Panorama => Loc.T("Whole Earth"),
            VictoryKind.TestOfTime => Loc.T("Test of Time"),
            _ => "",
        };

        // Where `p` stands toward each way of winning, a line each (the Players panel)
        public List<string> Standing(Player p)
        {
            var lines = new List<string>();
            if (p == null) return lines;
            int steps = WisdomStepsReached(p);
            lines.Add(Loc.F("{0}: evolve Homo sapiens", Name(VictoryKind.Wisdom)) + (HasWisdom(p) ? " · " + Loc.T("done") : $" ({steps}/{WisdomSteps.Length})"));
            // the twelve steps, ✓ those reached, six to a line
            var marks = WisdomSteps.Select((id, i) => (i < steps ? "✓ " : "○ ") + Loc.T(GameDataLoader.GetSpecies(id)?.commonName ?? id)).ToList();
            lines.Add("    " + string.Join(" › ", marks.Take(6)));
            lines.Add("    " + string.Join(" › ", marks.Skip(6)));
            var rivals = Rivals(p);
            lines.Add(Loc.F("{0}: hold every rival's cradle ({1} of {2})", Name(VictoryKind.Dominion), rivals.Count(o => CradleHolder(o) == p), rivals.Count));
            lines.Add(Loc.F("{0}: bring about {1} biological wonders ({2} so far)", Name(VictoryKind.Wonders), WondersToWin, WonderCount(p)));
            lines.Add(Loc.F("{0}: explore every tile in every layer ({1}% so far)", Name(VictoryKind.Panorama), Mathf.FloorToInt(ExploredShare(p) * 100f)));
            lines.Add(Loc.F("{0}: the most animals and territory when the Quaternary ends ({1} animals + {2} tiles = {3})", Name(VictoryKind.TestOfTime), Animals(p), TilesHeld(p), Score(p)));
            // layer by layer
            int Pct(MapLayer layer) => Mathf.FloorToInt(FogOfWar.ExploredShare(p, layer) * 100f);
            lines.Add($"    {Loc.T("Surface")} {Pct(MapLayer.Surface)}% · {Loc.T("Underground")} / {Loc.T("Seabed")} {Pct(MapLayer.Under)}% · {Loc.T("Sky")} {Pct(MapLayer.Sky)}%");
            return lines;
        }

        // ---------- Save / load: "player:wonder:turn", and "player:kind" for the winner ----------

        public List<string> Capture() =>
            wonders.SelectMany(kv => kv.Value.Select(w => $"{kv.Key}:{w.Key}:{w.Value}")).ToList();

        public string CaptureWinner() => Winner != null ? $"{Winner.Index}:{WonBy}" : null;

        public void Restore(List<string> saved, string winner)
        {
            wonders.Clear();
            Winner = null;
            WonBy = VictoryKind.None;
            foreach (var s in saved ?? new List<string>())
            {
                var parts = s.Split(':');
                if (parts.Length == 3 && int.TryParse(parts[0], out int p) && int.TryParse(parts[2], out int t)) Of(p)[parts[1]] = t;
            }
            if (!string.IsNullOrEmpty(winner))
            {
                var parts = winner.Split(':');
                if (parts.Length == 2 && int.TryParse(parts[0], out int p) && Enum.TryParse(parts[1], out VictoryKind k))
                {
                    Winner = PlayerManager.Instance?.Players.FirstOrDefault(x => x.Index == p);
                    WonBy = Winner != null ? k : VictoryKind.None;
                }
            }
        }
    }
}
