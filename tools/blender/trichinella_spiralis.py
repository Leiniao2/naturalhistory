"""
Trichinella spiralis in its nurse cell: the tiny larva lies coiled like a spring inside a
pale, lemon-shaped capsule within a host's striated muscle. Shown as a bundle of red muscle
fibres with one capsule split open along its top, so the spiral larva is seen inside the
glassy cream wall. Drift style: pivot at the centre, faces -Y.

Output: Assets/Resources/Models/Species/TrichinellaCyst.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b3_nematodes_minor_worm as wm  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

MUSCLE = (0.66, 0.20, 0.20)
MUSCLE_L = (0.80, 0.34, 0.32)
WALL = (0.93, 0.88, 0.74)
WALL_IN = (0.80, 0.70, 0.52)
LARVA = (0.96, 0.93, 0.84)


def build():
    mb = nh.MeshBuilder()
    # muscle fibres along Y, striated
    fib = [(x * 0.13 - 0.52, -0.22 - 0.02 * (x % 2)) for x in range(9)] + [(x * 0.13 - 0.45, -0.32) for x in range(8)]
    for i, (x, z) in enumerate(fib):
        pts = [Vector((x + 0.02 * math.sin(k * 0.7 + i), -1.0 + k * 0.2, z)) for k in range(11)]
        mb.add(nh.tube(pts, [0.07] * 11, sides=8),
               lambda co, n: nh.lerp(MUSCLE, MUSCLE_L, 0.5 + 0.5 * math.cos(co.y * 140)))
    # the capsule: lemon-shaped open cup (the lower 3/4 of a pointed ellipsoid)
    L, W = 0.52, 0.25
    bm = nh.uv_ellipsoid((0, 0, 0), (W, L, W), segments=20, rings=14)
    for v in bm.verts:
        u = v.co.y / L
        v.co.x *= 1 - 0.25 * u * u
        v.co.z *= 1 - 0.25 * u * u
    import bmesh
    cut = [f for f in bm.faces if all(v.co.z > W * 0.45 for v in f.verts)]
    bmesh.ops.delete(bm, geom=cut, context="FACES")
    mb.add(bm, lambda co, n: WALL if n.z < 0.2 or co.z < 0 else WALL_IN)
    # inner wall shell (so the open cup has thickness)
    bm = nh.uv_ellipsoid((0, 0, 0.0), (W * 0.9, L * 0.9, W * 0.9), segments=20, rings=14)
    cut = [f for f in bm.faces if all(v.co.z > W * 0.4 for v in f.verts)]
    bmesh.ops.delete(bm, geom=cut, context="FACES")
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    mb.add(bm, WALL_IN)
    # coiled larva: a helix of ~2.5 turns along the capsule's axis
    ctrl = []
    for k in range(26):
        a = k / 25 * math.tau * 2.6
        ctrl.append(Vector((math.cos(a) * 0.13, -0.30 + k / 25 * 0.60, math.sin(a) * 0.10 + 0.01)))
    wm.worm(mb, ctrl, lambda t: 0.034 * wm.taper(t, 0.05, 0.15, 0.6, 0.2),
            lambda t, co, n, k: wm.annuli(LARVA, k, 3, 0.92), rings=160, sides=8)
    return ec.centre(mb.to_object("TrichinellaCyst", roughness=0.3))


if __name__ == "__main__":
    nh.run(build, "TrichinellaCyst", background=(0.12, 0.08, 0.08), views=((35, 50), (-90, 10), (0, 85)))
