using System.Collections.Generic;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    // Ink cloud (Abilities.InkCloud): a group that is attacked squirts ink and slips away to a free
    // neighbouring tile instead of taking the blow (or being eaten), once a turn. The tile it left
    // is blacked out until the end of the next turn: nobody sees into it (FogOfWar) or attacks it
    // (Combat.Defender), except animals with ultrasound or electric sense, which also catch the
    // inking animal before it gets away (DamageTypes: immune to smoke and ink). With nowhere to go (hemmed in, held, fixed in place, ink already used this
    // turn) it is fought as usual.
    public static class Ink
    {
        private static readonly Dictionary<HexCell, int> blackout = new(); // tile -> last turn it stays dark
        private static readonly Dictionary<ColonyGroup, int> used = new();  // group -> turn it last inked

        private static int Turn => TurnManager.Instance != null ? TurnManager.Instance.CurrentTurn : 0;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void Reset() { blackout.Clear(); used.Clear(); }

        // Whether the tile is blacked out by ink now
        public static bool Hides(HexCell cell) =>
            cell != null && blackout.TryGetValue(cell, out int until) && Turn <= until;

        // Whether ink hides the tile from `g`: not from an animal that finds its way by echoes or
        // electric sense (immune to smoke and ink, DamageTypes)
        public static bool HidesFrom(HexCell cell, ColonyGroup g) => Hides(cell) && !SeesThrough(g);

        public static bool SeesThrough(ColonyGroup g) => g != null && DamageTypes.Against(g, "smoke") == DamageTypes.Stand.Immune;

        // Blacks a tile out until the end of turn `until` (the Ink jet action, AnimalActions)
        public static void Cloud(HexCell cell, int until)
        {
            if (cell == null) return;
            blackout[cell] = blackout.TryGetValue(cell, out int was) ? Mathf.Max(was, until) : until;
            FogOfWar.Instance?.Refresh();
        }

        // Whether `g` would slip away from `attacker` (the attack preview)
        public static bool CanEscape(ColonyGroup g, ColonyGroup attacker) => EscapeTile(g, attacker) != null;

        // Slips away from `attacker` if it can: true if it did
        public static bool Escape(ColonyGroup g, ColonyGroup attacker)
        {
            var to = EscapeTile(g, attacker);
            var colonies = SpeciesColonies.Instance;
            if (to == null || colonies == null) return false;
            var from = g.Cell;
            if (!colonies.Flee(g, to)) return false;
            used[g] = Turn;
            blackout[from] = Turn + 1;
            FogOfWar.Instance?.Refresh();
            return true;
        }

        // The free neighbouring tile it would flee to: one it can live on without harm if there is
        // one, else the least harmful, the farther from the attacker the better
        private static HexCell EscapeTile(ColonyGroup g, ColonyGroup attacker)
        {
            if (g == null || g.Cell == null || !(Abilities.Has(g, Abilities.InkCloud) || Abilities.Has(g, Abilities.SiltCloud)) || !g.CanMove || g.IsBusy) return null;
            if (used.TryGetValue(g, out int t) && t == Turn) return null;
            if (SeesThrough(attacker)) return null; // echoes and electric sense find it in the ink
            var colonies = SpeciesColonies.Instance;
            var grid = HexGrid.Instance;
            if (colonies == null || grid == null) return null;
            HexCell best = null;
            float bestScore = float.MaxValue;
            var away = attacker != null && attacker.Cell != null ? attacker.Cell.transform.position : g.Cell.transform.position;
            foreach (var n in grid.GetNeighbors(g.Cell))
            {
                if (n == null || (attacker != null && n == attacker.Cell) || Hides(n)) continue;
                if (!g.CanEnter(n) || !colonies.OpenTo(n, g) || !colonies.NicheFreeFor(n, g)) continue;
                float hurt = TerrainStress.LossOf(g, n);
                if (hurt >= g.Hp) continue;
                float score = hurt * 100f - Vector3.Distance(n.transform.position, away);
                if (score < bestScore) { bestScore = score; best = n; }
            }
            return best;
        }
    }
}
