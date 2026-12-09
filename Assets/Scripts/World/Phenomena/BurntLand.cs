using System.Collections;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    [System.Serializable]
    public class BurntSave { public int col, row, turns; }

    // The land a wildfire (NaturalEvents: Phenomenon.Wildfire) has burnt: each tile it burnt loses its
    // plants (HexGrid.SetBurnt hides them) and shows a charred stand instead, one shared model for
    // grassland and open ground (MapFeatureMeshes.CreateBurntGrass) and one for forest tiles
    // (CreateBurntForest), until the plants grow back RegrowTurns turns later. A burnt tile doesn't
    // burn again before then. Forgotten when the map is made again (another period); a save keeps it.
    public class BurntLand : MonoBehaviour
    {
        public const int RegrowTurns = 8;
        private const float ShowAfter = 7f; // seconds: the black ground shows once the flames have passed

        public static BurntLand Instance { get; private set; }

        private sealed class Burnt { public int turns; public GameObject view; }
        private readonly Dictionary<HexCell, Burnt> burnt = new();
        private HexGrid grid;
        private NaturalEvents events;
        private bool turnsHooked;
        private static Mesh grassMesh, forestMesh;
        private static Material material;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<BurntLand>() != null) return;
            new GameObject("BurntLand").AddComponent<BurntLand>();
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStatics() { grassMesh = null; forestMesh = null; material = null; }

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
            foreach (var c in tiles) if (c != null && burnt.TryGetValue(c, out var b) && b.view == null) Show(c, b);
        }

        // The plants grow back
        private void OnTurnEnd(int turn)
        {
            foreach (var (cell, b) in burnt.ToList())
                if (--b.turns <= 0) Clear(cell);
        }

        // Another map, or this one made again for another period: the tiles and their plants are new
        private void OnGenerated()
        {
            foreach (var b in burnt.Values) if (b.view != null) Destroy(b.view);
            burnt.Clear();
        }

        private void Show(HexCell cell, Burnt b)
        {
            if (grid == null) return;
            material ??= Resources.Load<Material>("Materials/MapFeatures");
            if (material == null) return;
            bool forest = cell.Feature is TerrainFeature.BroadleafForest or TerrainFeature.ConiferForest or TerrainFeature.Jungle;
            var mesh = forest ? forestMesh ??= Keep(MapFeatureMeshes.CreateBurntForest(new System.Random(41), grid.CellSize))
                              : grassMesh ??= Keep(MapFeatureMeshes.CreateBurntGrass(new System.Random(43), grid.CellSize));
            var go = new GameObject(mesh.name);
            go.transform.SetParent(cell.transform, false);
            go.transform.localPosition = Vector3.up * cell.SurfaceHeight;
            go.transform.localRotation = Quaternion.Euler(0f, 60f * Random.Range(0, 6), 0f); // shared, so turned to vary
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            go.AddComponent<MeshRenderer>().sharedMaterial = material;
            b.view = go;
            grid.SetBurnt(cell, true);
        }

        private static Mesh Keep(Mesh m) { m.hideFlags = HideFlags.DontSave; return m; }

        private void Clear(HexCell cell)
        {
            if (!burnt.TryGetValue(cell, out var b)) return;
            if (b.view != null) Destroy(b.view);
            burnt.Remove(cell);
            grid?.SetBurnt(cell, false);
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
