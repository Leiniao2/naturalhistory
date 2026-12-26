"""
Procedural Coronula diadema (whale barnacle) for map colonies: a big crown-shaped barnacle,
wide at the base with six deep ribbed plates, a wide ragged opening and a dark opercular
plug, embedded in the grey skin of a humpback with a ring of raised skin around it.
Usage: blender --background --python tools/blender/coronula_diadema.py -- [--render out.png]
Output: Assets/Resources/Models/Species/CoronulaDiadema.fbx
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_barnacle as nb  # noqa: E402

SKIN = (0.22, 0.24, 0.27)


def build():
    mb = nh.MeshBuilder()
    skin, _ = nb.lumpy_patch((0, 0, -0.10), (1.0, 0.9, 0.16), SKIN, seed=1.3, amp=0.05)

    def scol(co, n):
        import math
        w = max(0.0, math.sin(co.x * 5 + 1) * math.cos(co.y * 4)) 
        return nh.lerp(SKIN, (0.62, 0.62, 0.60), 0.5 * (w > 0.8))
    mb.add(skin, scol)
    sh, col = nb.acorn((0.0, 0.0, 0.0), 0.62, 0.58, top_ratio=0.72, open_ratio=0.66, suture=0.14,
                       wall=(0.90, 0.88, 0.80), dark=(0.50, 0.46, 0.38), ribs=0.10, rib_n=6,
                       oper=(0.30, 0.25, 0.22), bulge=0.08)
    mb.add(sh, col)
    for (x, y, r, h) in [(0.68, 0.32, 0.17, 0.13), (-0.62, -0.38, 0.16, 0.12)]:
        s2, c2 = nb.acorn((x, y, 0.0), r, h, top_ratio=0.7, ribs=0.08, rib_n=6, wall=(0.90, 0.88, 0.80),
                          dark=(0.5, 0.46, 0.38))
        mb.add(s2, c2)
    return nb.finish(mb, "CoronulaDiadema", pivot="ground", roughness=0.8)


if __name__ == "__main__":
    nh.run(build, "CoronulaDiadema", background=(0.04, 0.10, 0.16), views=((35, 35), (-90, 10)))
