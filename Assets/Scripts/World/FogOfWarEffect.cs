using UnityEngine;

namespace NaturalHistory.World
{
    // Marks the map camera for the fog of war (FogOfWar): while this is on, the renderer's
    // FogOfWarFeature draws it over that camera's image (each pixel's ground point from the depth
    // buffer, the tile under it, and that tile's state from the fog texture: cloud over unexplored
    // tiles, dimmed colours where nothing is in sight). One pass after water, clouds and overlays,
    // so every shader is covered without changes of its own. Other cameras (portraits, the Scene
    // view) don't get it.
    [RequireComponent(typeof(Camera))]
    public class FogOfWarEffect : MonoBehaviour
    {
        // Adds the marker to the map camera while the fog is on; it does nothing while it is off
        public static void Ensure(bool on)
        {
            var main = CameraController.Main != null ? CameraController.Main.GetComponent<Camera>() : Camera.main;
            if (main == null) return;
            var effect = main.GetComponent<FogOfWarEffect>();
            if (effect == null && on) effect = main.gameObject.AddComponent<FogOfWarEffect>();
            if (effect != null) effect.enabled = on;
        }

        // Whether FogOfWarFeature should draw the fog over this camera
        public static bool IsOn(Camera camera) =>
            camera != null && camera.TryGetComponent<FogOfWarEffect>(out var effect) && effect.isActiveAndEnabled;
    }
}
