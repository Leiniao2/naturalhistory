"""
Procedural Lepas anatifera (pelagic goose barnacle): a bunch of barnacles hanging from a piece
of drifting timber - smooth, flexible purple-brown stalks and compressed heads of five
smooth blue-white plates edged in orange, with feathery cirri sweeping out of the opening.
Usage: blender --background --python tools/blender/lepas_anatifera.py -- [--render out.png]
Output: Assets/Resources/Models/Species/LepasAnatifera.fbx
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_barnacle as nb  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
from mathutils import Vector  # noqa: E402

WOOD = (0.36, 0.27, 0.18)


def build():
    mb = nh.MeshBuilder()
    log = nh.tube([(-0.95, 0.0, 0.0), (-0.3, 0.02, 0.02), (0.4, -0.01, 0.0), (0.95, 0.0, 0.02)],
                  [0.16, 0.19, 0.18, 0.15], sides=12)

    def wcol(co, n):
        import math
        return nh.lerp(WOOD, (0.22, 0.16, 0.10), 0.5 * (0.5 + 0.5 * math.sin(co.x * 40 + co.z * 9)))
    mb.add(log, wcol)
    for x, y, h, lean in [(-0.70, -0.04, 0.60, 0.05), (-0.42, 0.06, 0.78, -0.06), (-0.12, -0.05, 0.66, 0.04),
                          (0.18, 0.05, 0.85, -0.05), (0.46, -0.05, 0.62, 0.06), (0.72, 0.04, 0.50, -0.03)]:
        base = Vector((x, y, -0.12))
        tip = Vector((x + lean, y, -0.12 - h * 0.72))
        parts, cc, ax = nb.stalked(base, tip, 0.05, 0.06, h * 0.42, 0.13, 0.06,
                                   plate_col=(0.80, 0.86, 0.92), seam_col=(0.92, 0.50, 0.12),
                                   stalk_col=(0.48, 0.32, 0.36), curve=lean)
        for p, c in parts:
            mb.add(p, c)
    return nb.finish(mb, "LepasAnatifera", pivot="center", roughness=0.7)


if __name__ == "__main__":
    nh.run(build, "LepasAnatifera", background=(0.04, 0.12, 0.20), views=((35, 20), (-90, 5)))
