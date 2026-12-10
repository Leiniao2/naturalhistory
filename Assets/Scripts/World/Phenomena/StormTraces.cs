using System.Collections;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    [System.Serializable]
    public class StormTraceSave { public int col, row, turns; public bool sand; }

    // What a blizzard or a sandstorm (NaturalEvents) leaves on the plants of the tiles it swept
    // over: snow lying white on their tops, or a coat of sand-coloured dust over them (HexGrid.SetCoat,
    // MapFeature _Coat). It settles as the storm passes each tile (Settle, from BlizzardFx and
    // SandstormFx), stays Turns turns, thinning in patches in the last two (the snow melts, the dust
    // blows off), and is gone after. Forgotten when the map is made again (another period); a save keeps it.
    public class StormTraces : MonoBehaviour
    {
        public const int Turns = 5;
        private const float ShowAfter = 20f; // seconds: by then the storm has passed every tile; settles any it hasn't

        // The coats: colour, how much reaches faces that don't face up, strongest cover
        private static readonly Color SnowColour = new(0.94f, 0.96f, 1f), DustColour = new(0.8f, 0.66f, 0.46f);
        private const float SnowSides = 0.12f, SnowCover = 1f, DustSides = 0.55f, DustCover = 0.72f;

        public static StormTraces Instance { get; private set; }

        private sealed class Trace { public bool sand; public int turns; public float settled; }
        private readonly Dictionary<HexCell, Trace> traces = new();
        private HexGrid grid;
        private NaturalEvents events;
        private bool turnsHooked;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<StormTraces>() != null) return;
            new GameObject("StormTraces").AddComponent<StormTraces>();
        }

        private void Awake() => Instance = this;

        private void Update()
        {
            if (grid == null && HexGrid.Instance != null) { grid = HexGrid.Instance; grid.Generated += OnGenerated; }
            if (events == null && NaturalEvents.Instance != null) { events = NaturalEvents.Instance; events.Struck += OnStruck; }
            if (!turnsHooked && TurnManager.Instance != null) { TurnManager.Instance.OnTurnEnd += OnTurnEnd; turnsHooked = true; }
        }

        private void OnDestroy()
        {
            if (grid != null) grid.Generated -= OnGenerated;
            if (events != null) events.Struck -= OnStruck;
            if (turnsHooked && TurnManager.Instance != null) TurnManager.Instance.OnTurnEnd -= OnTurnEnd;
            if (Instance == this) Instance = null;
        }

        private void OnStruck(Phenomenon kind, HexCell impact, IReadOnlyList<HexCell> area)
        {
            if (kind is not (Phenomenon.Blizzard or Phenomenon.Sandstorm) || area == null) return;
            var tiles = area.Where(c => c != null && PhenomenaUtil.IsLand(c)).ToList();
            foreach (var c in tiles)
            {
                // a fresh storm: what an older one left is buried under it
                if (traces.TryGetValue(c, out var old) && old.settled > 0f) Coat(c, null);
                traces[c] = new Trace { sand = kind == Phenomenon.Sandstorm, turns = Turns };
            }
            StartCoroutine(SettleLater(tiles));
        }

        private IEnumerator SettleLater(List<HexCell> tiles)
        {
            yield return new WaitForSeconds(ShowAfter);
            foreach (var c in tiles) Settle(c, 1f);
        }

        // The storm is passing over this tile (BlizzardFx, SandstormFx): `amount` (0..1) of its snow
        // or dust has settled by now. It only ever builds up.
        public void Settle(HexCell cell, float amount)
        {
            if (cell == null || !traces.TryGetValue(cell, out var t)) return;
            amount = Mathf.Clamp01(amount);
            // (in steps: each change walks the map's props)
            if (amount < 1f && amount - t.settled < 0.05f || amount <= t.settled) return;
            t.settled = amount;
            Coat(cell, t);
        }

        // The snow melts, the dust blows away
        private void OnTurnEnd(int turn)
        {
            foreach (var (cell, t) in traces.ToList())
                if (--t.turns <= 0) { traces.Remove(cell); Coat(cell, null); }
                else if (t.settled > 0f) Coat(cell, t);
        }

        // Another map, or this one made again for another period: the tiles and their plants are new
        private void OnGenerated() => traces.Clear();

        // All of it until the last two turns, then thinning
        private static float Left(int turns) => turns > 2 ? 1f : turns == 2 ? 0.6f : 0.3f;

        private void Coat(HexCell cell, Trace t)
        {
            if (grid == null) grid = HexGrid.Instance;
            if (grid == null) return;
            if (t == null) { grid.SetCoat(cell, Color.clear, 0f, 0f, 0f); return; }
            float amount = t.settled * Left(t.turns);
            if (t.sand) grid.SetCoat(cell, DustColour, amount, DustSides, DustCover);
            else        grid.SetCoat(cell, SnowColour, amount, SnowSides, SnowCover);
        }

        public List<StormTraceSave> Capture() =>
            traces.Select(kv => { var (col, row) = kv.Key.Coordinates.ToOffsetCoordinates(); return new StormTraceSave { col = col, row = row, turns = kv.Value.turns, sand = kv.Value.sand }; }).ToList();

        // After the map is made again (older saves have none)
        public void Restore(List<StormTraceSave> saved)
        {
            OnGenerated();
            if (grid == null) grid = HexGrid.Instance;
            foreach (var s in saved ?? new List<StormTraceSave>())
            {
                var cell = grid != null ? grid.GetCell(s.col, s.row) : null;
                if (cell == null || s.turns <= 0) continue;
                var t = new Trace { sand = s.sand, turns = s.turns, settled = 1f };
                traces[cell] = t;
                Coat(cell, t);
            }
        }
    }
}
