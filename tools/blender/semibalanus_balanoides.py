"""
Procedural Semibalanus balanoides (northern acorn barnacle) for map colonies: a crowded
cluster of grey-white, steep-sided cones with diamond-shaped, black-edged openings on a rock.
Usage: blender --background --python tools/blender/semibalanus_balanoides.py -- [--render out.png]
Output: Assets/Resources/Models/Species/SemibalanusBalanoides.fbx
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_barnacle as nb  # noqa: E402

ROCK = (0.30, 0.31, 0.33)


def build():
    mb = nh.MeshBuilder()
    rock, rc = nb.lumpy_patch((0, 0, -0.06), (0.95, 0.85, 0.12), ROCK, seed=2.0, amp=0.10)
    mb.add(rock, ROCK)
    spots = [(0, 0, 0.30, 0.30), (0.42, 0.12, 0.25, 0.26), (-0.40, 0.05, 0.26, 0.25), (0.15, 0.45, 0.2, 0.2),
             (-0.2, -0.45, 0.22, 0.22), (0.35, -0.38, 0.2, 0.2), (-0.62, -0.30, 0.15, 0.14),
             (0.68, -0.22, 0.14, 0.14), (-0.12, 0.30, 0.13, 0.12), (0.6, 0.45, 0.14, 0.13), (-0.55, 0.50, 0.15, 0.14)]
    for i, (x, y, r, h) in enumerate(spots):
        sh, col = nb.acorn((x, y, 0.0), r, h * 1.15, top_ratio=0.66, suture=0.07, rot=i * 0.7,
                           wall=(0.80, 0.79, 0.75), dark=(0.40, 0.40, 0.40), ribs=0.015, rib_n=6)
        mb.add(sh, col)
    return nb.finish(mb, "SemibalanusBalanoides", pivot="ground", roughness=0.85)


if __name__ == "__main__":
    nh.run(build, "SemibalanusBalanoides", background=(0.05, 0.12, 0.16), views=((35, 35), (-90, 10)))
