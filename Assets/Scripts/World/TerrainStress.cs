using System.Collections.Generic;
using NaturalHistory.Data;

namespace NaturalHistory.World
{
    // How badly an animal fares on ground it isn't made for: the share of its maximum HP it loses
    // on entering such a tile (ColonyGroup.MoveAlong) and each turn it begins there (Combat.BeginTurn).
    // 0 on a tile its habitats list (the terrain or the present-day biome) and for fliers up in the
    // sky, which pass over any ground. Otherwise by how hostile the tile is to it: ice, desert and
    // tundra worst, then any other ground or water it doesn't list. What an animal can't reach at
    // all stays out of reach (ColonyGroup.CanEnter): mountains for all but mountain species, water
    // for walkers, land for swimmers, solid rock below.
    public static class TerrainStress
    {
        public const float Harsh  = 0.20f; // ice, desert or tundra it doesn't live in
        public const float Water  = 0.15f; // salt water for a freshwater animal, or the other way round
        public const float Other  = 0.10f; // any other ground it doesn't list

        private static readonly HashSet<TerrainKind> harsh = new() { TerrainKind.IceSheet, TerrainKind.Desert, TerrainKind.Tundra };

        // (none on its own player's habitat center: any animal of theirs gets by there, ColonyGroup.CanSettleOnCenter)
        public static float Of(ColonyGroup group, HexCell cell) =>
            group == null ? 0f
            : group.Owner != null && Territory.TerritoryManager.Instance != null && Territory.TerritoryManager.Instance.IsOwnCenter(cell, group.Owner) ? 0f
            : Of(group.Definition, cell, group.Layer);

        public static float Of(SpeciesDefinition def, HexCell cell, MapLayer layer)
        {
            if (def?.habitats == null || cell?.Terrain == null) return 0f;
            if (layer == MapLayer.Sky) return 0f; // aloft, the ground below doesn't matter
            if (cell.IsMountain) return 0f; // only mountain species get there (ColonyGroup.CanEnter)
            var kind = cell.Terrain.kind;
            if (def.habitats.Contains(kind.ToString()) || def.habitats.Contains(cell.Biome.ToString())) return 0f;
            if (cell.Terrain.IsWater) return Water;
            return harsh.Contains(kind) ? Harsh : Other;
        }

        // The HP a group loses on `cell` (whole points, as all damage is)
        public static float LossOf(ColonyGroup group, HexCell cell)
        {
            float share = Of(group, cell);
            return share > 0f ? Combat.Whole(group.MaxHp * share) : 0f;
        }

        public static string Describe(float share) =>
            Core.Loc.F("Unsuited ground: loses {0}% HP on entering and each turn here", UnityEngine.Mathf.RoundToInt(share * 100f));
    }
}
