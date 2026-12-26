"""
Procedural Peytoia nathorsti (Burgess Shale radiodont, ~20 cm; junior synonym Laggania
cambria for the whole-body fossils, now united with the isolated oral cone Peytoia).

A radiodont distinguished by its wide, ring-shaped oral cone of four large plates (instead
of three as in Anomalocaris), each with a fringe of short inward-pointing spines: an
opening too soft-edged to crush armoured prey, suggesting a scavenger or soft-prey feeder
rather than an active hunter of trilobites. A short, deep, segmented trunk with swimming
flaps and a small tail fan, short blunt frontal appendages and simple stalked eyes.
Mottled grey-brown. Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/PeytoiaNathorsti.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b2_cambrian_kit as ck  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

BODY = (0.52, 0.42, 0.36)
DARK = (0.30, 0.22, 0.18)
BELLY = (0.72, 0.60, 0.52)
FLAP = (0.58, 0.46, 0.40)
LIMB = (0.46, 0.36, 0.30)
PLATE = (0.66, 0.54, 0.44)
PLATE_EDGE = (0.40, 0.28, 0.22)
SPINE = (0.82, 0.72, 0.60)
EYE = (0.04, 0.03, 0.03)

Y0, Y1, SEG = -0.02, 0.5, 7


def oral_cone(mb, centre, r_out, r_in, depth):
    """Four large plates around a ring, each with a short fringe of inward spines."""
    c = Vector(centre)
    for k in range(4):
        a0 = k / 4 * math.tau
        a1 = (k + 1) / 4 * math.tau - 0.08
        pts = []
        for j in range(9):
            a = a0 + (a1 - a0) * j / 8
            pts.append((r_out * math.cos(a), r_out * math.sin(a), 0.0))
        for j in range(9):
            a = a1 - (a1 - a0) * j / 8
            pts.append((r_in * math.cos(a), r_in * math.sin(a), depth))
        panel = nh.flat_panel(pts, thickness=0.01)
        nh.transform(panel, Matrix.Rotation(math.radians(90), 4, "X"))
        nh.transform(panel, Matrix.Translation(c))
        mb.add(panel, lambda co, n, k=k: nh.lerp(PLATE, PLATE_EDGE, 0.5 * nh.smoothstep(0.0, 0.15, abs((co - c).z))))
        # inward spines along the inner rim of each plate
        for j in range(4):
            a = a0 + (a1 - a0) * (j + 0.5) / 4
            rim = c + Vector((r_in * math.cos(a), r_in * math.sin(a), depth))
            tip = rim + Vector((0, 0, depth * 0.9))
            mb.add(nh.tube([rim, tip], [0.01, 0.0], sides=4), SPINE, smooth=False)


def build():
    mb = nh.MeshBuilder()
    ck.radiodont_trunk(mb, Y0, Y1, SEG, 0.12, BODY, DARK, BELLY, FLAP,
                       flap_len=0.13, fan=3, fan_len=0.12, flat=0.85)
    mb.add(nh.uv_ellipsoid((0, -0.1, -0.02), (0.13, 0.2, 0.12), segments=16, rings=10), BELLY)
    for s in (-1, 1):
        ck.frontal_limb(mb, s, base=(s * 0.07, -0.16, -0.08), reach=0.2, drop=0.1, r=0.03,
                        limb=LIMB, spine=SPINE, n=6, spine_len=0.045, comb=2, hook=0.05, curl=0.1)
        ck.stalked_eye(mb, (s * 0.12, -0.05, 0.09), (s * 0.18, -0.03, 0.11), 0.015, LIMB, eye=EYE)
    oral_cone(mb, (0, -0.21, -0.12), r_out=0.085, r_in=0.03, depth=0.1)
    return ec.centre(mb.to_object("PeytoiaNathorsti", roughness=0.48))


if __name__ == "__main__":
    ec.export(build, "PeytoiaNathorsti")
