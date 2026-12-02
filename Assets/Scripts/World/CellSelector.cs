using System;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    // Left-click selects a hex (the tile panel, ClimateHud, shows what it is)
    public class CellSelector : MonoBehaviour
    {
        public static HexCell Selected { get; private set; }

        // Fired on every left-click that lands on a hex
        public static event Action<HexCell> CellClicked;

        private Camera cam;

        private void Awake()
        {
            cam = GetComponent<Camera>() ?? Camera.main;
        }

        private void Update()
        {
            // Act on release so a left-drag that pans the camera doesn't also click a hex
            if (!Input.GetMouseButtonUp(0) || CameraController.DraggedThisPress) return;

            var cell = Pick(cam.ScreenPointToRay(Input.mousePosition));
            Select(cell);
            if (cell != null) CellClicked?.Invoke(cell);
        }

        // The tile under the pointer. In the sky view it is picked on the cloud deck, where the
        // fliers, their range and their moves are drawn (MovePathView), as the tile right below the
        // point the pointer is on there, not the ground far below, which in perspective lies
        // somewhere else.
        public static HexCell Pick(Ray ray)
        {
            if (UnderView.Layer == MapLayer.Sky && ray.direction.y < -1e-4f)
            {
                float t = (SkyLayer.DeckHeight - ray.origin.y) / ray.direction.y;
                if (t > 0f)
                {
                    var p = ray.GetPoint(t);
                    return Physics.Raycast(new Ray(new Vector3(p.x, p.y + 50f, p.z), Vector3.down), out var below, 500f)
                        ? below.collider.GetComponentInParent<HexCell>() : null;
                }
            }
            return Physics.Raycast(ray, out var hit) ? hit.collider.GetComponent<HexCell>() : null;
        }

        // Selects a tile from code, as a click would (UnitCycle picking your next animal), without the click event
        public static void SelectCell(HexCell cell) => Select(cell);

        private static void Select(HexCell cell)
        {
            if (Selected == cell) return;
            if (Selected != null) Selected.SetHighlight(false);
            Selected = cell;
            if (Selected != null) Selected.SetHighlight(true);
        }
    }
}
