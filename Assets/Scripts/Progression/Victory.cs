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
    [Serializable]
    public class WonderDefinition
    {
        public string id, name, description;
        public List<string> works = new();
        public int cluster, count, species, groups;
    }

    [Serializable] public class WondersFile { public List<WonderDefinition> wonders; }

    public enum VictoryKind { None, Wisdom, Dominion, Wonders, Panorama }

    // How a game is won, checked at the start of every turn for every player:
    //   - Supreme Wisdom: the player has evolved Homo sapiens (IntelligenceSpecies);
    //   - Total Dominion: the player holds the cradle of every other player (TerritoryManager.CradleOf);
    //   - Living Wonders: the player has brought about WondersToWin biological wonders;
    //   - Whole Earth: every tile explored in every layer (FogOfWar: the human's fog, and what each
    //     computer player has explored); a new period puts all out of sight back under the cloud.
    // The first to get there wins: the game says so once, and it can be played on.
    public class Victory : MonoBehaviour
    {
        public const string IntelligenceSpecies = "homo_sapiens";
        public const int WondersToWin = 10;
        // EP a wonder brings the player who brings it about (Ediacaran EP, grown with the periods
        // like every reward: EpCosts); twice as many with nama_reefs (RealmAbilities.WonderRewardFactor)
        public const int WonderReward = 50;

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
            foreach (var p in players)
                foreach (var w in AllWonders)
                    if (!HasWonder(p, w.id) && Reached(p, w))
                    {
                        Of(p.Index)[w.id] = turn;
                        Reward(p, w);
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
        }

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

        private Dictionary<string, int> Of(int player)
        {
            if (!wonders.TryGetValue(player, out var m)) wonders[player] = m = new Dictionary<string, int>();
            return m;
        }

        // The wonder's EP for `p`, with a toast for the human
        private static void Reward(Player p, WonderDefinition w)
        {
            int ep = EpCosts.Of(Mathf.RoundToInt(WonderReward * RealmAbilities.WonderRewardFactor(p)));
            if (p.IsHuman) ProgressionManager.Instance?.Grant(ep, Loc.F("{0}: +{1} EP", Loc.T(w.name), ep));
            else AiPlayers.Instance?.AddPoints(p.Index, ep);
        }

        // Whether `p` meets the wonder now
        public static bool Reached(Player p, WonderDefinition w) => Progress(p, w) >= Need(w, p);

        // How many works, species or groups the wonder asks of `p` (fewer with nama_reefs: RealmAbilities.WonderEaseFor)
        public static int Need(WonderDefinition w, Player p = null) =>
            Mathf.Max(1, (w.cluster > 0 ? w.cluster : w.count > 0 ? w.count : w.species > 0 ? w.species : w.groups) - RealmAbilities.WonderEaseFor(p));

        // How far `p` has come toward the wonder (of Need)
        public static int Progress(Player p, WonderDefinition w)
        {
            var evolution = EvolutionManager.Instance;
            if (p == null) return 0;
            if (w.species > 0)
                return evolution == null ? 0 : evolution.SpeciesCount(p.Index);
            if (w.groups > 0)
                return evolution == null ? 0 : evolution.CopiesOf(p).Where(c => c.group != null).GroupBy(c => c.species).Select(g => g.Count()).DefaultIfEmpty(0).Max();
            var bioworks = Bioworks.Instance;
            if (bioworks == null || w.works.Count == 0) return 0;
            var mine = bioworks.Of(p).Where(b => w.works.Contains(b.Definition.id)).ToList();
            if (w.cluster <= 0) return mine.Count;
            return LargestPatch(mine);
        }

        // The most of `works` side by side in one connected patch
        private static int LargestPatch(List<Biowork> works)
        {
            var grid = HexGrid.Instance;
            if (grid == null || works.Count == 0) return 0;
            var at = works.Where(w => w.Cell != null).GroupBy(w => w.Cell).ToDictionary(g => g.Key, g => g.First());
            var seen = new HashSet<HexCell>();
            int best = 0;
            foreach (var start in at.Keys)
            {
                if (!seen.Add(start)) continue;
                int n = 0;
                var open = new Stack<HexCell>();
                open.Push(start);
                while (open.Count > 0)
                {
                    var c = open.Pop();
                    n++;
                    foreach (var nb in grid.GetNeighbors(c))
                        if (nb != null && at.ContainsKey(nb) && seen.Add(nb)) open.Push(nb);
                }
                best = Mathf.Max(best, n);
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
            var names = string.Join(Loc.T(" or "), w.works.Select(id => Loc.T(Bioworks.Get(id)?.name ?? id)));
            return w.cluster > 0 ? Loc.F("{0} of your {1} side by side", n, names)
                                 : Loc.F("{0} of your {1} at once", n, names);
        }

        public static string Name(VictoryKind kind) => kind switch
        {
            VictoryKind.Wisdom   => Loc.T("Supreme Wisdom"),
            VictoryKind.Dominion => Loc.T("Total Dominion"),
            VictoryKind.Wonders  => Loc.T("Living Wonders"),
            VictoryKind.Panorama => Loc.T("Whole Earth"),
            _ => "",
        };

        // Where `p` stands toward each way of winning, a line each (the Players panel)
        public List<string> Standing(Player p)
        {
            var lines = new List<string>();
            if (p == null) return lines;
            lines.Add(Loc.F("{0}: evolve Homo sapiens", Name(VictoryKind.Wisdom)) + (HasWisdom(p) ? " · " + Loc.T("done") : ""));
            var rivals = Rivals(p);
            lines.Add(Loc.F("{0}: hold every rival's cradle ({1} of {2})", Name(VictoryKind.Dominion), rivals.Count(o => CradleHolder(o) == p), rivals.Count));
            lines.Add(Loc.F("{0}: bring about {1} biological wonders ({2} so far)", Name(VictoryKind.Wonders), WondersToWin, WonderCount(p)));
            lines.Add(Loc.F("{0}: explore every tile in every layer ({1}% so far)", Name(VictoryKind.Panorama), Mathf.FloorToInt(ExploredShare(p) * 100f)));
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
