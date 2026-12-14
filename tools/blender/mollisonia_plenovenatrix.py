"""
Procedural Mollisonia plenovenatrix (Burgess Shale early chelicerate, a few cm).

A compact, pill-bug-like arthropod (Aria & Caron 2019, Nature 573:586; Jun/ni075
reconstruction): a high-domed head shield about a third of the length, a strongly arched
trunk of seven broad, overlapping tergites, each with a pair of short dorsal spines on its rear
margin and blunt pleural tips, ending in a short pointed tail shield. Under the front of the
head shield a pair of big eyes and small pincers (the chelicerae); five pairs of long,
jointed head legs reach forward and out; orange lamellate exopods fringe the trunk.
Brown-ochre, colour inferred. Faces -Y, pivot
at the body centre (Swim).

Output: Assets/Resources/Models/Species/Mollisonia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

SHELL = (0.52, 0.42, 0.26)
EDGE = (0.68, 0.58, 0.40)
LEG = (0.50, 0.36, 0.24)
CLAW = (0.30, 0.20, 0.14)
GILL = (0.86, 0.56, 0.20)
EYE = (0.16, 0.08, 0.04)
EYE_RIM = (0.80, 0.50, 0.20)


def shade(co, n):
    return nh.lerp(SHELL, EDGE, nh.smoothstep(0.55, 0.0, n.z) * 0.6)


def shell(c, r, under=0.25, seg=20, rings=12, slab=False):
    """Dome: an ellipsoid whose underside is squashed nearly flat. slab=True keeps the
    full arch along most of its length (a tergite band with rounded rims, not a lens)."""
    bm = nh.uv_ellipsoid((0, 0, 0), r, segments=seg, rings=rings)
    for v in bm.verts:
        if slab:
            fy = min(0.999, abs(v.co.y) / r[1])
            k = math.sqrt((1 - fy ** 8) / (1 - fy ** 2))
            v.co.x *= k
            v.co.z *= k
        if v.co.z < 0:
            v.co.z *= under
        v.co += Vector(c)
    return bm


# trunk tergites: (y centre, half width, half length, height) - arched, tapering backwards
N_TERG = 7


def build():
    mb = nh.MeshBuilder()
    # high-domed head shield
    mb.add(shell((0, -0.29, 0.0), (0.31, 0.22, 0.32)), shade)
    # seven arched tergites, overlapping like a pill bug's, each with paired dorsal spines
    for i in range(N_TERG):
        t = i / (N_TERG - 1)
        y = -0.14 + 0.078 * i
        w = 0.31 - 0.08 * t ** 1.6
        h = 0.33 - 0.10 * t ** 1.6
        mb.add(shell((0, y, 0.0), (w, 0.058, h), seg=18, rings=12, slab=True), shade)
        for sx in (-1, 1):
            b = Vector((sx * w * 0.22, y + 0.035, h * 0.93))
            mb.add(ec.spike(b, b + Vector((sx * 0.01, 0.06, 0.035)), r=0.016, sides=5), EDGE)
        # pleural tip
        for sx in (-1, 1):
            b = Vector((sx * w * 0.96, y + 0.02, -0.01))
            mb.add(ec.spike(b, b + Vector((sx * 0.02, 0.05, -0.03)), r=0.02, sides=5), SHELL)
            # orange lamellate exopod showing under the pleura
            mb.add(nh.uv_ellipsoid((sx * w * 0.82, y + 0.015, -0.06), (0.065, 0.034, 0.05), segments=8, rings=5), GILL)
    # short pointed tail shield
    tail = nh.uv_ellipsoid((0, 0.0, 0.0), (0.2, 0.11, 0.2), segments=14, rings=8)
    for v in tail.verts:
        if v.co.z < 0:
            v.co.z *= 0.3
        k = max(0.0, v.co.y) / 0.11
        v.co.x *= 1 - 0.6 * k
        v.co.z *= 1 - 0.55 * k
        v.co.y *= 1 + 0.4 * k
        v.co += Vector((0, 0.42, 0.0))
    mb.add(tail, shade)
    # big eyes under the front of the head shield
    for sx in (-1, 1):
        mb.add(nh.uv_ellipsoid((sx * 0.13, -0.47, -0.005), (0.055, 0.05, 0.05), segments=12, rings=8),
               lambda co, n: EYE if n.y < -0.4 else EYE_RIM)
    # small chelicerae (pincers) between the eyes
    for s in (-1, 1):
        b = Vector((s * 0.04, -0.46, -0.05))
        tip = b + Vector((s * 0.005, -0.08, -0.01))
        mb.add(nh.tube([b, tip], [0.018, 0.014], sides=6), CLAW)
        mb.add(ec.spike(tip, tip + Vector((-s * 0.015, -0.045, 0.0)), r=0.01, sides=4), CLAW)
        mb.add(ec.spike(tip, tip + Vector((s * 0.01, -0.04, -0.012)), r=0.008, sides=4), CLAW)
    # five pairs of long jointed head legs, front ones reaching forward
    for i in range(5):
        y = -0.42 + 0.06 * i
        fwd = 0.22 - 0.09 * i
        for s in (-1, 1):
            root = Vector((s * 0.12, y, -0.06))
            pts = [root, root + Vector((s * 0.16, -fwd * 0.6, 0.05)), root + Vector((s * 0.30, -fwd, -0.06)),
                   root + Vector((s * 0.37, -fwd * 1.15, -0.11))]
            mb.add(ec.jointed_leg(pts, 0.017, 0.007, sides=5), LEG)
    return ec.centre(mb.to_object("Mollisonia", roughness=0.45))

if __name__ == "__main__":
    ec.export(build, "Mollisonia")
