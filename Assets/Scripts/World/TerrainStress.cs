using System.Collections.Generic;
using NaturalHistory.Data;

namespace NaturalHistory.World
{
    // How badly an animal fares on ground it isn't made for: the share of its maximum HP it loses
    // each turn it ends there (Combat.BeginTurn), and PassFactor of that on each such tile it only
    // passes through on the way (ColonyGroup.MoveAlong).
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
        public const float PassFactor = 0.5f; // passing through instead of ending the turn there

        private static readonly HashSet<TerrainKind> harsh = new() { TerrainKind.IceSheet, TerrainKind.Desert, TerrainKind.Tundra };

        // (none on a habitat center's tile, anyone's: every animal gets by there, wild ones too; ColonyGroup.CanSettleOnCenter)
        public static float Of(ColonyGroup group, HexCell cell) =>
            group == null ? 0f
            : Territory.TerritoryManager.Instance?.CenterAt(cell) != null ? 0f
            : Bioworks.Climatized(group, cell) ? 0f // a termite mound of its owner's, for a small animal
            : Adapted(group, cell) ? 0f
            : Of(group.Definition, cell, group.Layer);

        // Items' signature effects (TraitEffects): deserts, or tundra, ice and mountains, are no hardship;
        // mountainClimb (items, himalaya): mountains and mountain country; stone_forest: underground, under land
        private static bool Adapted(ColonyGroup group, HexCell cell)
        {
            if (cell?.Terrain == null) return false;
            if (group.Layer == MapLayer.Under && !cell.IsWater && RealmAbilities.Has(group.Owner, RealmAbilities.StoneForest)) return true;
            var e = TraitBonuses.Effects(group);
            var kind = cell.Terrain.kind;
            return (e.desertAdapted && kind == TerrainKind.Desert)
                || (e.coldAdapted && (kind is TerrainKind.Tundra or TerrainKind.IceSheet or TerrainKind.Mountain || cell.IsMountain))
                || (e.mountainClimb && (kind == TerrainKind.Mountain || cell.IsMountain || cell.Biome == TerrainKind.Mountain))
                || (e.shallowSea && Niches.ShallowSea(cell));
        }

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

        // The HP a group loses passing through `cell` on its way elsewhere
        public static float PassLossOf(ColonyGroup group, HexCell cell)
        {
            if (RealmAbilities.Has(group?.Owner, RealmAbilities.FreePassage)) return 0f; // open_continent: only where it stops counts
            float share = Of(group, cell) * PassFactor;
            return share > 0f ? Combat.Whole(group.MaxHp * share) : 0f;
        }

        // The HP lost passing through all but the last of `path` (the last is where it stops)
        public static float PassLossAlong(ColonyGroup group, IReadOnlyList<HexCell> path)
        {
            float hurt = 0f;
            for (int i = 0; i < path.Count - 1; i++) hurt += PassLossOf(group, path[i]);
            return hurt;
        }

        public static string Describe(float share) =>
            Core.Loc.F("Unsuited ground: loses {0}% HP each turn it ends here, {1}% passing through",
                       UnityEngine.Mathf.RoundToInt(share * 100f), UnityEngine.Mathf.RoundToInt(share * PassFactor * 100f));
    }
}
