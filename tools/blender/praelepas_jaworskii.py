"""
Procedural Praelepas jaworskii (Carboniferous stalked barnacle): a few small, dark brown
stalked barnacles on a shell fragment. The heads are made of a handful of plates of calcium
phosphate rather than calcite, on a short stalk covered in tiny scales.
Usage: blender --background --python tools/blender/praelepas_jaworskii.py -- [--render out.png]
Output: Assets/Resources/Models/Species/PraelepasJaworskii.fbx
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_barnacle as nb  # noqa: E402
from mathutils import Vector  # noqa: E402

SHELL = (0.45, 0.46, 0.40)


def build():
    mb = nh.MeshBuilder()
    sh, _ = nb.lumpy_patch((0, 0, -0.07), (0.75, 0.6, 0.10), SHELL, seed=5.0, amp=0.05)

    def scol(co, n):
        import math
        return nh.lerp(SHELL, (0.30, 0.31, 0.26), 0.6 * (0.5 + 0.5 * math.sin(co.x * 28)))
    mb.add(sh, scol)
    for x, y, h, lean in [(0.0, 0.0, 0.75, 0.04), (0.33, 0.12, 0.58, -0.05), (-0.32, 0.10, 0.62, 0.05),
                          (0.1, -0.30, 0.45, 0.03)]:
        base = Vector((x, y, 0.0))
        tip = Vector((x + lean, y, h * 0.62))
        parts, cc, ax = nb.stalked(base, tip, 0.075, 0.06, h * 0.40, 0.11, 0.065,
                                   plate_col=(0.40, 0.30, 0.20), seam_col=(0.12, 0.08, 0.05),
                                   stalk_col=(0.36, 0.28, 0.20), scales=True, cirri=False, curve=lean)
        for p, c in parts:
            mb.add(p, c)
    return nb.finish(mb, "PraelepasJaworskii", pivot="ground", roughness=0.85)


if __name__ == "__main__":
    nh.run(build, "PraelepasJaworskii", background=(0.06, 0.12, 0.12), views=((35, 25), (-90, 5)))
