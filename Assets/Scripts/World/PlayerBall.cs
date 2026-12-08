using UnityEngine;

namespace NaturalHistory.World
{
    // Where the human player's habitat center is: what the camera follows and saves store. It has
    // no look of its own; the center shows the same grove and emblem as every player's
    // (PlayerMarker, planted by PlayerManager). Without a PlayerManager it plants one itself.
    // It stays there; the player's animal groups are what move.
    public class PlayerBall : MonoBehaviour
    {
        [SerializeField] private float radius   = 0.35f; // height of the point the camera follows
        [SerializeField] private Color color    = new(0.9f, 0.2f, 0.15f);
        [SerializeField] private Color bandColor = new(0.95f, 0.9f, 0.8f);

        public HexCell Cell { get; private set; }

        private HexGrid grid;
        private Players.PlayerMarker marker; // only without a PlayerManager
        private string playerName;

        // Spawns a ball in any scene that has a HexGrid, so Game.unity doesn't need editing.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<PlayerBall>() != null) return;
            new GameObject("PlayerBall").AddComponent<PlayerBall>();
        }

        private void Start()
        {
            grid = HexGrid.Instance;
            if (grid == null) { Debug.LogWarning("[PlayerBall] No HexGrid in scene."); return; }

            grid.Generated += PlaceOnStartCell;
            if (grid.IsGenerated) PlaceOnStartCell();
        }

        private void OnDestroy()
        {
            if (grid != null) grid.Generated -= PlaceOnStartCell;
        }

        // The player's colours and name (set by PlayerManager; may arrive before Start)
        public void SetColors(Color primary, Color secondary, string displayName)
        {
            color      = primary;
            bandColor  = secondary;
            playerName = displayName;
        }

        // Start on the land cell closest to the map center (any cell if the map is all water).
        private void PlaceOnStartCell()
        {
            if (Players.PlayerManager.Instance != null) return; // it places the center on the human player's start cell
            HexCell best = null;
            float bestDist = float.MaxValue;
            var center = new Vector2((grid.Width - 1) * 0.5f, (grid.Height - 1) * 0.5f);
            for (int r = 0; r < grid.Height; r++)
            for (int q = 0; q < grid.Width; q++)
            {
                var cell = grid.GetCell(q, r);
                if (cell == null) continue;
                float d = Vector2.Distance(new Vector2(q, r), center);
                if (cell.Terrain != null && cell.Terrain.IsWater) d += 1000f; // prefer land
                if (cell.IsMountain) d += 2000f;                               // never start inside a peak
                if (d < bestDist) { bestDist = d; best = cell; }
            }
            if (best != null) PlaceAt(best);
        }

        // Hidden once the habitat center it marks is taken over or razed (TerritoryManager)
        private bool visible = true;
        public void SetVisible(bool show)
        {
            visible = show;
            foreach (var r in GetComponentsInChildren<Renderer>(true)) r.enabled = show;
        }

        // Moves the center onto a cell (start of game, loading a save).
        public void PlaceAt(HexCell cell)
        {
            if (grid == null) grid = HexGrid.Instance; // may be called before Start
            Cell = cell;
            transform.position = StandPosition(cell);
            if (Players.PlayerManager.Instance == null) // nobody else plants the center
            {
                if (marker != null) Destroy(marker.gameObject);
                marker = Players.PlayerMarker.Create(cell, playerName ?? "You", null, color, bandColor);
            }
            CameraController.Main?.Follow(transform, snap: true);
        }

        // Position is derived from the cell every frame, because map wrapping can move cells
        // (by a whole map width) at any time.
        private void LateUpdate()
        {
            if (Cell != null) transform.position = StandPosition(Cell);
        }

        private Vector3 StandPosition(HexCell cell) => cell.SurfacePosition + Vector3.up * radius;
    }
}
