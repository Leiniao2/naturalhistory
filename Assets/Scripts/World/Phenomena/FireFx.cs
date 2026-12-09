using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // ---- Wildfire: the fire catches on the first tile and runs on through the others in the order
    // it reaches them (NaturalEvents.FireArea); on each, a line of flames flickers, embers rise and a
    // column of dark smoke leans downwind, then the flames die and pale smoke drifts off the char.

    public class FireFx : PhenomenonFx
    {
        public List<HexCell> area = new();
        public Vector3 wind = Vector3.right;

        private const int FlamesPerTile = 14, SmokePerTile = 5, EmbersPerTile = 4;
        private Part[] flames, smoke, embers;
        private Vector3[] centres, flameAt;
        private float[] lit, burnFor; // when each tile catches (0..1 of the effect) and for how long it burns
        private Light glow;

        protected override void Build()
        {
            if (area == null || area.Count == 0) area = new List<HexCell> { cell };
            int n = area.Count;
            centres = new Vector3[n];
            lit = new float[n];
            burnFor = new float[n];
            for (int i = 0; i < n; i++)
            {
                centres[i] = Toward(area[i]);
                lit[i] = n == 1 ? 0f : 0.45f * i / (n - 1); // the last tile catches a little before halfway
                burnFor[i] = R(0.35f, 0.5f);
            }
            flames = AddGlow(n * FlamesPerTile, "Flame");
            smoke  = AddSmoke(n * SmokePerTile, "FireSmoke");
            embers = AddGlow(n * EmbersPerTile, "Ember");
            flameAt = new Vector3[flames.Length];
            for (int i = 0; i < flames.Length; i++)
            {
                float a = R(0f, Mathf.PI * 2f), r = Mathf.Sqrt(R(0f, 1f)) * 0.6f * s;
                var p = centres[i / FlamesPerTile] + new Vector3(Mathf.Cos(a) * r, 0f, Mathf.Sin(a) * r);
                flameAt[i] = OnGround(p);
            }
            glow = AddLight(new Color(1f, 0.5f, 0.18f), 3f + 0.4f * n);
        }

        // How strongly tile i burns at u: catches, blazes, dies down
        private float Burning(int i, float u) => Envelope(Mathf.InverseLerp(lit[i], lit[i] + burnFor[i], u), 0.15f, 0.45f)
                                               * (u >= lit[i] && u <= lit[i] + burnFor[i] ? 1f : 0f);

        protected override void Animate(float u, float t)
        {
            var downwind = new Vector3(wind.x, 0f, wind.z).normalized;
            float total = 0f;
            var centre = Vector3.zero;
            for (int i = 0; i < flames.Length; i++)
            {
                int tile = i / FlamesPerTile;
                float b = Burning(tile, u);
                if (b <= 0.01f) { Hide(flames[i]); continue; }
                float flicker = 0.75f + 0.25f * Mathf.Sin(t * 13f + i * 2.3f) + 0.1f * Mathf.Sin(t * 29f + i);
                float h = 0.24f * s * b * flicker;
                var p = flameAt[i] + Vector3.up * h * 0.5f + downwind * h * 0.25f;
                Show(flames[i], p, new Vector3(0.07f * s, h, 0.07f * s), i % 3 == 0 ? FxColors.WhiteHot : FxColors.Flame,
                     0.9f * b, Quaternion.FromToRotation(Vector3.up, (Vector3.up + downwind * 0.35f).normalized));
            }
            for (int i = 0; i < area.Count; i++)
            {
                float b = Burning(i, u);
                total += b;
                centre += centres[i] * b;
            }
            // smoke: dark over the flames, paler as a tile burns out, leaning downwind as it rises
            for (int i = 0; i < smoke.Length; i++)
            {
                int tile = i / SmokePerTile;
                float since = u - lit[tile];
                if (since < 0f) { Hide(smoke[i]); continue; }
                float b = Burning(tile, u);
                float after = Mathf.Clamp01(1f - (u - lit[tile] - burnFor[tile]) / 0.4f); // pale smoke drifting off after
                float strength = Mathf.Max(b, 0.5f * after);
                if (strength <= 0.01f) { Hide(smoke[i]); continue; }
                float k = Mathf.Repeat(t / 4f + i * 0.23f, 1f);
                var p = centres[tile] + Vector3.up * (area[tile].SurfaceHeight + (0.08f + 0.9f * k) * s) + downwind * k * 0.6f * s
                        + new Vector3(Mathf.Sin(i * 1.7f), 0f, Mathf.Cos(i * 2.3f)) * 0.15f * s;
                var color = Color.Lerp(FxColors.Smoke, FxColors.DarkSmoke, b);
                Show(smoke[i], p, (0.12f + 0.25f * k) * s, color * PuffBoost, 0.55f * strength * (1f - k * 0.7f));
            }
            for (int i = 0; i < embers.Length; i++)
            {
                int tile = i / EmbersPerTile;
                float b = Burning(tile, u);
                if (b <= 0.01f) { Hide(embers[i]); continue; }
                float k = Mathf.Repeat(t / 1.8f + i * 0.31f, 1f);
                var p = centres[tile] + Vector3.up * (area[tile].SurfaceHeight + 0.05f * s + 0.5f * k * s) + downwind * k * 0.3f * s
                        + new Vector3(Mathf.Sin(t * 3f + i), 0f, Mathf.Cos(t * 2.6f + i)) * 0.2f * s;
                Show(embers[i], p, 0.018f * s, FxColors.Ember * 2f, b * (1f - k));
            }
            if (total > 0.01f)
                SetLight(glow, centre / total + Vector3.up * (cell.SurfaceHeight + 0.15f * s), 2.5f * Mathf.Min(1f, total) * (0.85f + 0.15f * Mathf.Sin(t * 11f)));
            else SetLight(glow, Vector3.zero, 0f);
        }
    }
}
