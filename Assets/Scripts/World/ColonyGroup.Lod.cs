using UnityEngine;

namespace NaturalHistory.World
{
    // Level of detail: members of species with LOD meshes (SpeciesDetail.Lods) swap to lighter
    // copies as they get small on screen. One renderer per member, so the property block that
    // drives the legs, wings, jaw and fur keeps working whichever mesh is shown; all LODs share
    // the same bounds, so the shader's leg and body measures stay valid.
    public partial class ColonyGroup
    {
        // Fraction of the screen height the animal spans: below these it drops to LOD1 / LOD2.
        // A little hysteresis so animals near a threshold don't flicker between meshes.
        private const float Lod1Below   = 0.08f;
        private const float Lod2Below   = 0.03f;
        private const float LodHysteresis = 1.15f;
        private const float LodInterval = 0.2f; // seconds between checks

        private float nextLodCheck;

        private void UpdateLods(float t)
        {
            if (t < nextLodCheck) return;
            nextLodCheck = t + LodInterval * Random.Range(0.8f, 1.2f); // groups spread their checks
            var cam = Camera.main;
            if (cam == null) return;
            var camPos = cam.transform.position;
            float tanHalf = Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad);
            foreach (var m in members)
            {
                if (m.lodMeshes == null || m.renderer == null || m.filter == null || m.showingFlight) continue;
                var b = m.renderer.bounds;
                float frac = cam.orthographic
                    ? b.size.magnitude / (2f * cam.orthographicSize)
                    : b.size.magnitude / (2f * Mathf.Max(Vector3.Distance(camPos, b.center), 0.001f) * tanHalf);
                int level = LodLevel(frac, m.lodLevel, m.lodMeshes.Length - 1);
                if (level == m.lodLevel) continue;
                m.lodLevel = level;
                m.filter.sharedMesh = m.sitting ? m.sitMeshes[Mathf.Min(level, m.sitMeshes.Length - 1)] : m.lodMeshes[level];
            }
        }

        private static int LodLevel(float frac, int current, int max)
        {
            // stepping up to more detail needs a bit more size than stepping down
            float up = LodHysteresis;
            if (frac >= Lod1Below * (current >= 1 ? up : 1f)) return 0;
            if (max >= 2 && frac < Lod2Below / (current <= 1 ? up : 1f)) return 2;
            return 1;
        }
    }
}
