using UnityEngine;

namespace NaturalHistory.World
{
    // Resting models (species.json restModel, femaleRestModel): a member of a species with one is
    // drawn in it while its group is settled on its tile (a Neanderthal sitting knapping a stone),
    // and in its walking model while the group travels, strikes, defends, acts or flies. It sits
    // where it is instead of wandering about the tile (Wander). Its LODs and normal map go with it.
    public partial class ColonyGroup
    {
        private void RestModel(Member m, float travel)
        {
            if (m.sitMeshes == null || m.filter == null) return;
            bool sit = trip == null && travel < 0.01f && defenseWeight < 0.01f && actionWeight < 0.01f && Airborne < 0.01f;
            if (sit == m.sitting) return;
            m.sitting = sit;
            int lod = Mathf.Max(0, m.lodLevel);
            m.filter.sharedMesh = sit ? m.sitMeshes[Mathf.Min(lod, m.sitMeshes.Length - 1)]
                                : m.lodMeshes != null ? m.lodMeshes[Mathf.Min(lod, m.lodMeshes.Length - 1)] : m.walkMesh;
            if (m.block == null || m.renderer == null) return;
            m.block.SetVector(SpeciesColonies.CreatureId, SpeciesColonies.CreatureFlags(m.filter.sharedMesh));
            SpeciesDetail.ApplyNormalMap(m.block, Definition, SpeciesDetail.Strength(Definition), sit ? m.restPath : m.walkPath);
            m.renderer.SetPropertyBlock(m.block);
        }
    }
}
