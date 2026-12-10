using System.Collections;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    [System.Serializable]
    public class BurntSave { public int col, row, turns; }

    // The land a wildfire (NaturalEvents: Phenomenon.Wildfire) has burnt: each tile it burnt gets a
    // skin of char and ash over its ground (HexCell.SetCharred with TerrainSurfaces/Charred, blending
    // into the neighbours like any ground texture, so a burnt stretch runs on unbroken and fades
    // into the green round it) and its own plants stand charred on it (HexGrid.SetBurnt: black
    // trunks, most leaves gone, the rest brown). The ground's embers and the plants' glow on the turn
    // it burnt, fading over the next; the plants green up a little in the last turns, and the tile
    // is back to its own ground RegrowTurns turns later. A burnt tile doesn't burn again before then.
    // The fire (FireFx) scorches each tile as its flames pass (Scorch). Forgotten when the map is made
    // again (another period); a save keeps it.
    public class BurntLand : MonoBehaviour
    {
        public const int RegrowTurns = 8;
        private const float ShowAfter = 16f; // seconds: by then the fire (FireFx) has passed every tile; scorches any it hasn't

        public static BurntLand Instance { get; private set; }

        private sealed class Burnt { public int turns; public bool shown; }
        private readonly Dictionary<HexCell, Burnt> burnt = new();
        private HexGrid grid;
        private NaturalEvents events;
        private bool turnsHooked;
        private static Texture2D charred;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<BurntLand>() != null) return;
            new GameObject("BurntLand").AddComponent<BurntLand>();
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStatics() => charred = null;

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

        public bool IsBurnt(HexCell cell) => cell != null && burnt.ContainsKey(cell);

        private void OnStruck(Phenomenon kind, HexCell impact, IReadOnlyList<HexCell> area)
        {
            if (kind != Phenomenon.Wildfire || area == null) return;
            var tiles = area.Where(c => c != null).ToList();
            foreach (var c in tiles) burnt[c] = new Burnt { turns = RegrowTurns }; // marked now (no second fire), shown once burnt
            StartCoroutine(ShowLater(tiles));
        }

        private IEnumerator ShowLater(List<HexCell> tiles)
        {
            yield return new WaitForSeconds(ShowAfter);
            foreach (var c in tiles) Scorch(c);
        }

        // The flames have passed this tile (FireFx): it turns black now if the fire marked it
        public void Scorch(HexCell cell)
        {
            if (cell != null && burnt.TryGetValue(cell, out var b) && !b.shown) Show(cell, b);
        }

        // The plants grow back
        private void OnTurnEnd(int turn)
        {
            foreach (var (cell, b) in burnt.ToList())
                if (--b.turns <= 0) Clear(cell);
                else if (b.shown) Show(cell, b); // the embers die down, the plants green up
        }

        // Another map, or this one made again for another period: the tiles and their plants are new
        private void OnGenerated()
        {
            burnt.Clear(); // (the new tiles have their own ground and plants)
        }

        // Embers glow on the turn it burnt and a little on the next; the plants stay black until the
        // last two turns, when some leaves are back
        private static float Embers(int turns) => turns >= RegrowTurns ? 1f : turns == RegrowTurns - 1 ? 0.3f : 0f;
        private static float Charring(int turns) => turns > 2 ? 1f : 0.55f;

        private void Show(HexCell cell, Burnt b)
        {
            if (grid == null) grid = HexGrid.Instance;
            if (grid == null) return;
            charred ??= Resources.Load<Texture2D>("TerrainSurfaces/Charred");
            b.shown = true;
            bool fresh = !cell.Charred;
            cell.SetCharred(charred, Embers(b.turns));
            if (fresh) grid.RefreshEdgeBlends(cell);
            grid.SetBurnt(cell, Charring(b.turns), Embers(b.turns));
        }

        private void Clear(HexCell cell)
        {
            if (!burnt.TryGetValue(cell, out var b)) return;
            burnt.Remove(cell);
            if (!b.shown || grid == null) return;
            cell.SetCharred(null, 0f);
            grid.RefreshEdgeBlends(cell);
            grid.SetBurnt(cell, 0f, 0f);
        }

        public List<BurntSave> Capture() =>
            burnt.Select(kv => { var (col, row) = kv.Key.Coordinates.ToOffsetCoordinates(); return new BurntSave { col = col, row = row, turns = kv.Value.turns }; }).ToList();

        // After the map is made again (older saves have none)
        public void Restore(List<BurntSave> saved)
        {
            OnGenerated();
            if (grid == null) grid = HexGrid.Instance;
            foreach (var s in saved ?? new List<BurntSave>())
            {
                var cell = grid != null ? grid.GetCell(s.col, s.row) : null;
                if (cell == null || s.turns <= 0) continue;
                var b = new Burnt { turns = s.turns };
                burnt[cell] = b;
                Show(cell, b);
            }
        }
    }
}
