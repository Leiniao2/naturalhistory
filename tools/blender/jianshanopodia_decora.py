"""
Procedural Jianshanopodia decora (Chengjiang giant lobopodian, Lower Cambrian, ~20 cm).

One of the largest Cambrian lobopodians: a worm-like, armoured body with more than ten
pairs of legs, each tipped with a dense cluster of branching, tree-like outgrowths (once
read as feeding fronds, now thought more likely to have worked as gills). Reconstructed
as mainly crawling on the sea floor with a short snout and strong mouthparts sucking up
soft prey, with a fan-shaped tail giving short bursts of swimming. Mottled olive-brown
with paler frond clusters. Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/JianshanopodiaDecora.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_edi_kit as kit  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.46, 0.42, 0.28)
RING = (0.32, 0.28, 0.18)
BELLY = (0.62, 0.56, 0.40)
LEG = (0.40, 0.36, 0.24)
FROND = (0.70, 0.66, 0.50)
FROND_TIP = (0.82, 0.78, 0.62)
MOUTH = (0.26, 0.18, 0.14)
FAN = (0.56, 0.50, 0.36)

Y0, Y1 = -0.5, 0.5
N_LEGS = 11
LEG_Y = [Y0 + 0.08 + (Y1 - Y0 - 0.22) * i / (N_LEGS - 1) for i in range(N_LEGS)]


def body_r(y):
    t = (y - Y0) / (Y1 - Y0)
    end = min(1.0, t / 0.06) ** 0.5 * min(1.0, (1 - t) / 0.1) ** 0.5
    return 0.1 * (0.4 + 0.6 * end)


def build():
    mb = nh.MeshBuilder()
    n = 100
    pts, radii = [], []
    for i in range(n + 1):
        y = Y0 + (Y1 - Y0) * i / n
        pts.append((0, y, 0.09))
        radii.append(body_r(y) * (1.0 + 0.04 * math.cos((y - Y0) * math.tau / 0.03)))
    mb.add(nh.tube(pts, radii, sides=18),
           lambda co, n: nh.lerp(BODY, RING, 0.5 * (0.5 + 0.5 * math.cos((co.y - Y0) * math.tau / 0.03))) if n.z > -0.3
           else nh.lerp(BELLY, RING, 0.3))
    for ly in LEG_Y:
        r = body_r(ly)
        for s in (-1, 1):
            base = Vector((s * r * 0.85, ly, 0.09 - r * 0.3))
            foot = Vector((s * 0.17, ly, 0.0))
            mb.add(nh.tube([base, base.lerp(foot, 0.5) + Vector((0, 0, -0.01)), foot], [0.02, 0.016, 0.012], sides=8), LEG)
            kit.crown(mb, tuple(foot), 0.01, 7, 0.07, 0.01, FROND,
                     up=(s * 0.3, 0, -1), spread=60, droop=-0.2, jitter=0.25, seed=hash(ly) % 1000, sides=4)
            for k in range(3):
                mb.add(nh.ellipsoid(tuple(foot + Vector((s * 0.03, 0, -0.02 - 0.01 * k))), (0.012, 0.012, 0.01), subdivisions=1), FROND_TIP)
    # short blunt snout with mouth
    mb.add(nh.uv_ellipsoid((0, Y0 + 0.02, 0.09), (0.06, 0.05, 0.06), segments=12, rings=8), BODY)
    mb.add(nh.uv_ellipsoid((0, Y0 - 0.01, 0.07), (0.03, 0.02, 0.025), segments=10, rings=5), MOUTH)
    # fan-shaped tail
    for s in (-1, 1):
        tail = []
        for k in range(14):
            a = math.radians(5 + 70 * k / 13)
            tail.append((s * 0.1 * math.sin(a), Y1 - 0.02 + 0.09 * math.cos(a), 0.09))
        tail.append((0, Y1 - 0.02, 0.09))
        panel = nh.flat_panel(tail, thickness=0.006)
        mb.add(panel, FAN)
    return ec.centre(mb.to_object("JianshanopodiaDecora", roughness=0.55))


if __name__ == "__main__":
    ec.export(build, "JianshanopodiaDecora")
