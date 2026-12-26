"""
Procedural Timorebestia koprii (Sirius Passet giant stem-chaetognath, Lower Cambrian, ~30 cm).

One of the largest and fiercest hunters of its ecosystem: a long, torpedo-shaped body with
a pair of long head antennae, lateral fins along the rear body, a broad tail fin, and a
jaw apparatus of short grasping spines round the mouth for seizing prey such as the small
arthropod Isoxys in open water. Translucent reddish-amber body with a darker gut line.
Swim style: pivot at the body centre, faces -Y.

Output: Assets/Resources/Models/Species/TimorebestiaKoprii.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_edi_kit as kit  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.70, 0.36, 0.28)
GUT = (0.46, 0.20, 0.16)
FIN = (0.78, 0.48, 0.38)
SPINE = (0.30, 0.16, 0.12)
SPINE_TIP = (0.16, 0.08, 0.06)
EYE = (0.05, 0.04, 0.03)
ANTENNA = (0.62, 0.32, 0.26)


def build():
    mb = nh.MeshBuilder()
    pts = [(0, -0.62 + 1.32 * i / 18, 0) for i in range(19)]
    radii = [0.05, 0.065, 0.085, 0.10, 0.112, 0.12, 0.123, 0.123, 0.12, 0.114,
             0.105, 0.093, 0.08, 0.066, 0.052, 0.038, 0.025, 0.013, 0.0]
    mb.add(nh.tube(pts, radii, sides=20, scale_xy=(1.0, 0.82)),
           lambda co, n: nh.lerp(GUT, BODY, nh.smoothstep(0.01, 0.04, abs(co.x)) * 0.6 + 0.4 * nh.smoothstep(-0.5, 0.5, n.z)))
    mb.add(nh.uv_ellipsoid((0, -0.64, 0.0), (0.09, 0.08, 0.075), segments=18, rings=10), BODY)
    # lateral fins on the rear trunk
    for s in (-1, 1):
        out = []
        for k in range(19):
            u = k / 18
            y = 0.15 + 0.4 * u
            r = 0.1 - 0.06 * u
            out.append((r * 0.7 + 0.1 * math.sin(math.pi * u) ** 0.8 * (1.1 - 0.35 * u), y, 0))
        for k in range(17, 0, -1):
            u = k / 18
            out.append((0.02, 0.15 + 0.4 * u, 0))
        f = nh.flat_panel(out, thickness=0.006)
        ec.mirror(f, s)
        mb.add(f, lambda co, n: nh.lerp(FIN, GUT, 0.2 * nh.smoothstep(0.08, 0.16, abs(co.x))))
    # broad tail fin
    tail = []
    for k in range(27):
        a = math.radians(-65 + 310 * k / 26)
        tail.append((0.1 * math.sin(a), 0.72 + 0.09 * math.cos(a) * (1 if math.cos(a) > 0 else 1.5), 0))
    mb.add(nh.flat_panel(tail, thickness=0.007), FIN)
    # long head antennae
    for s in (-1, 1):
        ten = [(s * 0.01, -0.62, 0.01), (s * 0.05, -0.75, 0.02), (s * 0.10, -0.86, 0.015), (s * 0.14, -0.94, 0.0)]
        mb.add(nh.tube(ten, [0.01, 0.008, 0.005, 0.0], sides=6), ANTENNA)
    # short jaw spines round the mouth
    for s in (-1, 1):
        for k in range(10):
            a = math.radians(-50 + 100 * k / 9)
            root = Vector((s * 0.045, -0.655, 0)) + Vector((0, 0, math.sin(a) * 0.045))
            out = Vector((s * math.cos(a) * 0.9, -0.35, math.sin(a) * 0.7)).normalized()
            ln = 0.05
            tip = root + out * ln
            mb.add(nh.tube([root, root.lerp(tip, 0.5), tip], [0.007, 0.004, 0.0], sides=4),
                   lambda co, n, r=root: nh.lerp(SPINE, SPINE_TIP, nh.smoothstep(0.0, 0.05, (co - r).length)), smooth=False)
        mb.add(nh.ellipsoid((s * 0.04, -0.58, 0.05), (0.013, 0.013, 0.011), subdivisions=1), EYE)
    return ec.centre(mb.to_object("TimorebestiaKoprii", roughness=0.35))


if __name__ == "__main__":
    ec.export(build, "TimorebestiaKoprii")
