"""
Procedural Bunodes lunula (Late Silurian synziphosurine, an early horseshoe-crab relative
of the Baltic region, a few centimetres long) for map colonies (Swim style).

A broad, vaulted, crescent-shaped head shield (lunula = "little moon") with radiating
hump-like ridges and tubercles and a small median eye mound; a wide opisthosoma of
free, tuberculate segments tapering into a narrow three-segmented postabdomen and a
spike-like telson. Low, shovel-like body for ploughing into soft mud. Greenish grey-
brown with pale tubercles. Built with nh_sil_eurypterid.py. Faces -Y, pivot at the
body centre.

Usage:
  blender --background --python tools/blender/bunodes_lunula.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BunodesLunula.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_sil_eurypterid as eu  # noqa: E402
import nh_sil_extra as ex  # noqa: E402

L = eu.LegSpec
SPEC = eu.Spec(
    name="BunodesLunula",
    y_front=-0.66, y_pro=-0.16, pro_wf=0.40, pro_wb=0.44, pro_round=0.95, pro_h=0.19,
    pre_len=0.62, pre_w=[0.38, 0.37, 0.33, 0.28, 0.22, 0.16], pre_h=0.15,
    post_len=0.30, post_w=[0.085, 0.07, 0.06], post_round=0.8,
    telson="spike", telson_len=0.40, telson_w=0.028,
    eye="tubercle", eye_y=0.30, eye_size=1.0, chelicera="small", tubercles=1.0,
    legs=[L(0.30, 0.12, -50, 1, 0.02, 0.012), L(0.45, 0.13, -30, 1, 0.02, 0.013),
          L(0.60, 0.14, -10, 1, 0.02, 0.013), L(0.75, 0.14, 15, 1, 0.02, 0.014),
          L(0.90, 0.14, 35, 1, 0.02, 0.014)],   # tucked under the carapace as in horseshoe crabs
    shell=(0.40, 0.40, 0.30), shell_dark=(0.22, 0.22, 0.16), rim=(0.70, 0.68, 0.54),
    under=(0.64, 0.60, 0.48), leg=(0.52, 0.48, 0.36), leg_dark=(0.32, 0.30, 0.22),
)


def ridges(mb):
    """Radiating hump-like ridges: four pairs fanning forward and outward from the raised
    centre-back of the vaulted carapace, plus a median hump (Lamsdell 2013)."""
    b = eu.Body(SPEC)
    cy = SPEC.y_pro - 0.10
    col = nh.lerp(SPEC.shell, SPEC.shell_dark, 0.45)
    for sg in (1, -1):
        for a_deg in (12, 42, 72, 102):
            a = math.radians(a_deg)
            pts = []
            for t in (0.30, 0.48, 0.66, 0.84, 0.96):
                x = sg * math.sin(a) * 0.42 * t
                y = cy - math.cos(a) * (cy - SPEC.y_front) * t
                if y < SPEC.y_front + 0.02 or abs(x) > b.pro_w(y) * 0.93:
                    break
                pts.append(Vector((x, y, b.pro_height(x, y) + 0.002)))
            if len(pts) >= 2:
                mb.add(nh.tube(pts, [0.030] * (len(pts) - 1) + [0.006], sides=8, scale_xy=(1.0, 0.55)), col)
    pts = [Vector((0.0, y, b.pro_height(0.0, y) + 0.002)) for y in (cy + 0.02, cy - 0.10, cy - 0.20)]
    mb.add(nh.tube(pts, [0.04, 0.035, 0.0], sides=8, scale_xy=(1.0, 0.5)), col)


if __name__ == "__main__":
    nh.run(lambda: ex.with_extras(lambda: eu.build(SPEC), ridges), SPEC.name, **eu.VIEWS)
