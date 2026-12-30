using System.Collections.Generic;
using NaturalHistory.Data;
using UnityEngine;

namespace NaturalHistory.World
{
    // Where a selected group can go and what it can attack with the actions it has left this turn
    // (one action per tile, none onto ground its items let it cross free, ActionsFor; an attack
    // needs an action left on arrival). A
    // breadth-first search from its tile through tiles it can enter, not through a foe; a tile is a
    // destination if its niche there is free (with no food there the group goes hungry, Diets).
    // Ground it isn't made for costs HP (TerrainStress): of the shortest ways the one losing least
    // is taken, and none that would cost the group its life. A foe it can fight next to the start
    // or to a destination is a target, struck from the nearest such tile. Fixed colonies don't
    // move but strike their neighbours in place. Entering the territory of a player with the
    // wallace_line realm ability ends the moves for the turn (RealmAbilities.Halts): the way goes
    // no further than its first tile there. Shown by MovePathView; SpeciesColonies orders it.
    public sealed class MoveRange
    {
        public ColonyGroup Group { get; }
        public HashSet<HexCell> Destinations { get; } = new();
        public Dictionary<HexCell, HexCell> AttackFrom { get; } = new(); // foe's tile -> tile to strike from

        private readonly Dictionary<HexCell, int> steps = new();
        private readonly Dictionary<HexCell, HexCell> parent = new();
        private readonly Dictionary<HexCell, float> hurt = new();
        private readonly Dictionary<HexCell, float> passed = new(); // of that, on the way

        private MoveRange(ColonyGroup group) => Group = group;

        // TraitEffects.freeMove: at most this many tiles a turn for each action left
        public const int FreeTilesShare = 2;

        // The actions moving along `path` takes: one a tile, none onto ground the group's items let
        // it cross free (TraitEffects.freeMove)
        public static int ActionsFor(ColonyGroup group, IReadOnlyList<HexCell> path)
        {
            if (path == null) return 0;
            var e = TraitBonuses.Effects(group);
            bool away = Disengages(group, e);
            if ((e.freeMove == null || e.freeMove.Count == 0) && !e.centerFreeMove && !away) return path.Count;
            int n = 0;
            for (int i = 0; i < path.Count; i++) if (!(i == 0 && away) && !TraitBonuses.FreeStep(group, path[i], e)) n++;
            return n;
        }

        // TraitEffects.freeDisengage: next to a foe, its first step away takes no action
        private static bool Disengages(ColonyGroup group, TraitEffects e)
        {
            var grid = HexGrid.Instance;
            if (!e.freeDisengage || group?.Cell == null || grid == null) return false;
            foreach (var n in grid.GetNeighbors(group.Cell)) if (n != null && SpeciesColonies.Attackable(group, n) != null) return true;
            return false;
        }

        public bool Contains(HexCell cell) => cell != null && (Destinations.Contains(cell) || AttackFrom.ContainsKey(cell));
        public int StepsTo(HexCell cell) => cell != null && steps.TryGetValue(cell, out int s) ? s : -1;
        // HP the group loses going to `cell` on ground it isn't made for (TerrainStress): passing
        // through the tiles on the way, and at the end of the turn on `cell` itself
        public float HurtTo(HexCell cell) => cell != null && hurt.TryGetValue(cell, out float h) ? h : 0f;

        // The tiles from the group's (not included) to `cell`
        public List<HexCell> PathTo(HexCell cell)
        {
            var path = new List<HexCell>();
            if (cell == null || !steps.ContainsKey(cell)) return path;
            for (var c = cell; c != null && c != Group.Cell; c = parent.TryGetValue(c, out var p) ? p : null) path.Add(c);
            path.Reverse();
            return path;
        }

        public static MoveRange For(ColonyGroup group, SpeciesColonies colonies)
        {
            var range = new MoveRange(group);
            var grid = HexGrid.Instance;
            if (group == null || group.Cell == null || grid == null || colonies == null || group.JustBorn) return range;

            int actions = group.ActionsLeft;
            int reach = group.CanMove && !group.Halted ? actions : 0;
            // an item's signature effect (TraitEffects.freeMove): moving onto some ground takes no action,
            // up to FreeTilesShare times the actions in tiles a turn
            var effects = TraitBonuses.Effects(group);
            bool away = reach > 0 && Disengages(group, effects);
            bool anyFree = reach > 0 && ((effects.freeMove != null && effects.freeMove.Count > 0) || effects.centerFreeMove || away);
            int maxTiles = anyFree ? reach * FreeTilesShare : reach;
            var tiles = new Dictionary<HexCell, int> { [group.Cell] = 0 };
            range.steps[group.Cell] = 0;
            range.hurt[group.Cell] = 0f;
            range.passed[group.Cell] = 0f;
            // a 0-1 breadth-first search: a free tile costs no action, so it goes to the front
            var frontier = new LinkedList<HexCell>();
            var expanded = new HashSet<HexCell>();
            frontier.AddLast(group.Cell);
            while (frontier.Count > 0)
            {
                var c = frontier.First.Value;
                frontier.RemoveFirst();
                if (!expanded.Add(c)) continue;
                int s = range.steps[c];
                if (s > reach || tiles[c] >= maxTiles) continue;
                foreach (var n in grid.GetNeighbors(c))
                {
                    if (n == null || expanded.Contains(n) || !group.CanEnter(c, n)) continue;
                    int w = (away && c == group.Cell) || (anyFree && TraitBonuses.FreeStep(group, n, effects)) ? 0 : 1;
                    if (s + w > reach) continue;
                    // through c on the way (not its own tile), then the turn's end on n (Combat.BeginTurn)
                    float p = range.passed[c] + (c == group.Cell ? 0f : TerrainStress.PassLossOf(group, c));
                    if (p >= group.Hp) continue; // a way that would kill it
                    float h = p + TerrainStress.LossOf(group, n);
                    if (range.steps.TryGetValue(n, out int known))
                    {
                        // reached another way: keep whichever takes fewer actions, then loses less HP
                        if (s + w < known || (s + w == known && p < range.passed[n]))
                        {
                            range.steps[n] = s + w; range.passed[n] = p; range.hurt[n] = h; range.parent[n] = c; tiles[n] = tiles[c] + 1;
                            if (!RealmAbilities.Halts(group, c, n)) { if (w == 0) frontier.AddFirst(n); else frontier.AddLast(n); }
                        }
                        continue;
                    }
                    if (SpeciesColonies.Attackable(group, n) != null) continue; // a foe's tile: a target, not a way through
                    if (!colonies.OpenTo(n, group)) continue; // another side holds its layer of the tile (one side a layer of a tile), unless it pushes them out
                    range.steps[n] = s + w;
                    range.parent[n] = c;
                    range.hurt[n] = h;
                    range.passed[n] = p;
                    tiles[n] = tiles[c] + 1;
                    if (!RealmAbilities.Halts(group, c, n)) { if (w == 0) frontier.AddFirst(n); else frontier.AddLast(n); } // (a halt: no further this turn)
                    if (colonies.NicheFreeFor(n, group)) range.Destinations.Add(n); // (with no food there it goes hungry, Diets)
                }
            }

            if (!group.CanStrike) return range;
            // strike from the start or a destination, with an action still left once there
            var from = new List<HexCell> { group.Cell };
            from.AddRange(range.Destinations);
            from.Sort((a, b) => range.steps[a].CompareTo(range.steps[b]));
            foreach (var c in from)
            {
                if (actions - range.steps[c] < 1) continue;
                foreach (var n in grid.GetNeighbors(c))
                {
                    if (n == null || range.AttackFrom.ContainsKey(n)) continue;
                    if (!(group.CanEnter(c, n) || !group.CanMove)) continue; // fixed colonies strike in place
                    var target = SpeciesColonies.Attackable(group, n);
                    if (target != null && FogOfWar.InSight(target)) range.AttackFrom[n] = c; // no striking at what can't be seen (fog of war, in the target's layer)
                }
            }
            return range;
        }

        // ---------- Beyond this turn (MoveOrders) ----------

        // Whether the group may end a turn on `cell`: it can get there and its niche is free
        public static bool CanStop(ColonyGroup group, HexCell cell, SpeciesColonies colonies)
        {
            if (group == null || cell == null || colonies == null || !group.CanEnter(cell)) return false;
            return colonies.NicheFreeFor(cell, group) && colonies.OpenTo(cell, group);
        }

        // The shortest way over the whole map from the group's tile to `target` (not included its
        // own tile), through tiles it can enter and not through a foe, of those the one over the
        // least unsuited ground (TerrainStress); null if there is none or it can't stop there. A
        // breadth-first search: one action per tile, as MoveAlong spends.
        public static List<HexCell> FarPath(ColonyGroup group, HexCell target, SpeciesColonies colonies)
        {
            var grid = HexGrid.Instance;
            if (group == null || group.Cell == null || target == null || target == group.Cell || grid == null || !group.CanMove) return null;
            if (!CanStop(group, target, colonies)) return null;
            var parent = new Dictionary<HexCell, HexCell> { [group.Cell] = null };
            var depth = new Dictionary<HexCell, int> { [group.Cell] = 0 };
            var hurt = new Dictionary<HexCell, float> { [group.Cell] = 0f };
            var expanded = new HashSet<HexCell>();
            var frontier = new Queue<HexCell>();
            frontier.Enqueue(group.Cell);
            while (frontier.Count > 0)
            {
                var c = frontier.Dequeue();
                expanded.Add(c);
                if (c == target) break;
                foreach (var n in grid.GetNeighbors(c))
                {
                    if (n == null || expanded.Contains(n) || !group.CanEnter(c, n)) continue;
                    float h = hurt[c] + TerrainStress.Of(group, n);
                    if (parent.ContainsKey(n))
                    {
                        if (depth[n] == depth[c] + 1 && h < hurt[n]) { hurt[n] = h; parent[n] = c; }
                        continue;
                    }
                    if (SpeciesColonies.Attackable(group, n) != null) continue;
                    if (!colonies.OpenTo(n, group)) continue;
                    parent[n] = c;
                    depth[n] = depth[c] + 1;
                    hurt[n] = h;
                    frontier.Enqueue(n);
                }
            }
            if (!parent.ContainsKey(target)) return null;
            var path = new List<HexCell>();
            for (var c = target; c != null && c != group.Cell; c = parent[c]) path.Add(c);
            path.Reverse();
            return path;
        }

        // How many turns walking `path` takes, this one counting as the first: the actions left
        // now, then a full turn's moves (CombatStats.moves) each turn, every turn ending on a tile
        // it can stop on (CanStop), so a turn may fall short, and ending on the first tile of a
        // territory that halts it (RealmAbilities.Halts). `legs` gets the number of path tiles
        // covered by the end of each turn. -1 if it can't get there.
        public static int TurnsAlong(ColonyGroup group, List<HexCell> path, SpeciesColonies colonies, List<int> legs = null)
        {
            legs?.Clear();
            if (group == null || path == null || path.Count == 0) return path != null && path.Count == 0 ? 0 : -1;
            int perTurn = Mathf.Max(1, group.Stats.moves);
            int actions = group.JustBorn || group.Halted ? 0 : group.ActionsLeft;
            int at = 0, turn = 1;
            for (int guard = 0; guard < 200; guard++)
            {
                int to = Mathf.Min(path.Count, at + actions);
                for (int k = at; k < to; k++)
                    if (RealmAbilities.Halts(group, k == 0 ? group.Cell : path[k - 1], path[k])) { to = k + 1; break; }
                while (to > at && !CanStop(group, path[to - 1], colonies)) to--;
                if (to == at && actions >= perTurn) return -1; // a full turn can't reach a tile to stop on
                at = to;
                legs?.Add(at);
                if (at == path.Count) return turn;
                turn++;
                actions = perTurn;
            }
            return -1;
        }

        // The tiles to walk this turn along `path` (TurnsAlong's first leg)
        public static List<HexCell> FirstLeg(ColonyGroup group, List<HexCell> path, SpeciesColonies colonies)
        {
            var legs = new List<int>();
            if (TurnsAlong(group, path, colonies, legs) < 0 || legs.Count == 0) return new List<HexCell>();
            return path.GetRange(0, legs[0]);
        }
    }
}
