"""
Procedural Chelonibia testudinaria (turtle barnacle) for map colonies: a few broad, low,
volcano-shaped white barnacles with ribbed walls and wide openings, cemented to the olive
scute of a sea turtle's carapace.
Usage: blender --background --python tools/blender/chelonibia_testudinaria.py -- [--render out.png]
Output: Assets/Resources/Models/Species/ChelonibiaTestudinaria.fbx
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_barnacle as nb  # noqa: E402

SCUTE = (0.34, 0.30, 0.14)


def build():
    mb = nh.MeshBuilder()
    sc, _ = nb.lumpy_patch((0, 0, -0.07), (0.95, 0.80, 0.11), SCUTE, seed=0.4, amp=0.04)

    def scol(co, n):  # growth rings of the scute
        import math
        k = 0.5 + 0.5 * math.sin(math.hypot(co.x * 0.9, co.y) * 26)
        return nh.lerp(SCUTE, (0.22, 0.18, 0.08), 0.35 * k)
    mb.add(sc, scol)
    for i, (x, y, r, h) in enumerate([(0.05, 0.0, 0.42, 0.26), (-0.55, 0.28, 0.27, 0.17),
                                      (0.55, 0.30, 0.25, 0.16), (0.25, -0.50, 0.22, 0.14), (-0.40, -0.40, 0.18, 0.12)]):
        sh, col = nb.acorn((x, y, 0.0), r, h, top_ratio=0.80, open_ratio=0.62, suture=0.05, rot=i * 0.9,
                           wall=(0.93, 0.92, 0.86), dark=(0.55, 0.52, 0.45), ribs=0.07, rib_n=14,
                           oper=(0.36, 0.30, 0.24), bulge=0.04)
        mb.add(sh, col)
    return nb.finish(mb, "ChelonibiaTestudinaria", pivot="ground", roughness=0.8)


if __name__ == "__main__":
    nh.run(build, "ChelonibiaTestudinaria", background=(0.05, 0.14, 0.18), views=((35, 35), (-90, 10)))
