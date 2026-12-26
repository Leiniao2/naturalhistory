"""
Procedural Herpetogaster collinsi (Burgess Shale stem-ambulacrarian, a few cm).

A soft-bodied animal whose tough, segmented body curls helically like a ram's horn, the
coiled tail anchoring it to the sea floor (or to shell debris) while the thicker head end,
bearing the mouth, rises slightly with a pair of branching, extensible tentacles reaching
out to snare food particles, much as living sea cucumbers do. Annulated body, dusky rose
with darker segment creases. Fixed: pivot on the seabed, faces -Y (looking out from the
open end of the coil).

Output: Assets/Resources/Models/Species/HerpetogasterCollinsi.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_edi_kit as kit  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

BODY = (0.70, 0.46, 0.46)
RING = (0.50, 0.30, 0.30)
BELLY = (0.82, 0.62, 0.60)
TENT = (0.64, 0.38, 0.40)
TENT_TIP = (0.78, 0.52, 0.52)
MOUTH = (0.34, 0.18, 0.18)

TURNS = 2.15
N = 140


def spiral_point(t):
    a = t * TURNS * math.tau
    r = 0.02 + 0.30 * t ** 0.92
    z = 0.05 + 0.02 * t
    return Vector((r * math.cos(a), r * math.sin(a), z)), a


def build():
    mb = nh.MeshBuilder()
    pts, radii, segs = [], [], []
    for i in range(N + 1):
        t = i / N
        p, a = spiral_point(t)
        pts.append(p)
        radii.append(0.012 + 0.05 * t ** 1.3)
        segs.append(a)
    mb.add(nh.tube(pts, radii, sides=14),
           lambda co, n, segs=segs: nh.lerp(
               nh.lerp(BODY, RING, 0.5 * (0.5 + 0.5 * math.cos(co.length * 10.0))),
               BELLY, nh.smoothstep(-0.5, 0.2, n.z) * 0.3))
    # head end: the body's thick open end, rotated to face -Y, with mouth and tentacles
    head, a_head = spiral_point(1.0)
    _, a_prev = spiral_point(0.985)
    fwd = Vector((math.cos(a_head + math.pi / 2), math.sin(a_head + math.pi / 2), 0)).normalized()
    if (a_head - a_prev) < 0:
        fwd = -fwd
    mouth = head + fwd * 0.03
    mb.add(nh.uv_ellipsoid(tuple(mouth), (0.028, 0.028, 0.02), segments=12, rings=6), MOUTH)
    up = Vector((0, 0, 1))
    side = fwd.cross(up).normalized()
    for s in (-1, 1):
        root = head + side * s * 0.03 + Vector((0, 0, 0.01))
        dirn = (fwd * 0.6 + side * s * 0.5 + up * 0.5).normalized()
        main = kit.tentacle(tuple(root), tuple(dirn), 0.22, 0.02, curl=(fwd.x * 0.3, fwd.y * 0.3, -0.1), n=7, sides=6)
        mb.add(main, lambda co, n: nh.lerp(TENT, TENT_TIP, nh.smoothstep(0.0, 0.2, (co - root).length)))
        # a couple of shorter branches off the main tentacle
        for frac, bend in ((0.45, 0.6), (0.7, -0.6)):
            branch_root = root.lerp(root + dirn * 0.22, frac)
            bdir = (dirn + side * s * bend + up * 0.3).normalized()
            br = kit.tentacle(tuple(branch_root), tuple(bdir), 0.1, 0.012, curl=(0, 0, 0.1), n=5, sides=5)
            mb.add(br, TENT)
    return ec.ground(mb.to_object("HerpetogasterCollinsi", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "HerpetogasterCollinsi", fixed=True)
