"""
Procedural low-poly Eoandromeda octobrachiata (Ediacaran octoradial, China and South Australia).

A low, round, umbrella-shaped body with a small domed polar knob at the top
and eight raised arms that spiral out from it in the same direction to the
margin, each arm crossed by fine ridges (like comb rows); a thin skirt between
the arms flares to the edge. Translucent bluish cream with rusty-orange arms.
Pivot on the seabed (Fixed; probably lived on the seafloor).

Output: Assets/Resources/Models/Species/Eoandromeda.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

SKIRT = (0.74, 0.70, 0.60)
SKIRT_EDGE = (0.60, 0.56, 0.48)
ARM = (0.66, 0.44, 0.26)
RIDGE = (0.40, 0.24, 0.14)
KNOB = (0.46, 0.30, 0.20)

R = 0.5
DOME = 0.12


def dome_z(r):
    return DOME * max(0.0, 1 - (r / R) ** 2) ** 0.8


def build():
    mb = nh.MeshBuilder()
    skirt = nh.uv_ellipsoid((0, 0, 0), (R, R, DOME), segments=48, rings=12,
                            deform=lambda n: 1.0 + 0.04 * math.cos(math.atan2(n.y, n.x) * 8) * (1 - abs(n.z)))
    for v in skirt.verts:
        if v.co.z < 0:
            v.co.z = 0.0
    mb.add(skirt, lambda co, n: nh.lerp(SKIRT, SKIRT_EDGE, nh.smoothstep(0.3, 0.5, math.hypot(co.x, co.y))))
    # small, dark central mouth disc (sunk, not a knob)
    mb.add(nh.ellipsoid((0, 0, DOME - 0.01), (0.06, 0.06, 0.018), subdivisions=2), KNOB)
    # eight broad, flattened spiral arms with closed, rounded ends; each sweeps ~115 degrees
    # and is crossed by transverse ridges (comb-row-like; Tang et al. 2011, Zhu et al. 2008)
    for k in range(8):
        a0 = k / 8 * math.tau
        pts, radii = [], []
        n = 40
        for i in range(n + 1):
            t = i / n
            r = 0.05 + (R - 0.10) * t
            a = a0 + 2.0 * t ** 0.85  # spiral
            w = 0.022 + 0.043 * t ** 0.8
            w *= 1.0 + 0.035 * (1 if i % 2 else -1) * nh.smoothstep(0.1, 0.25, t)  # ridges
            pts.append(Vector((r * math.cos(a), r * math.sin(a), dome_z(r) + 0.6 * w * 0.5)))
            radii.append(w)
        # closed, rounded tip
        radii[-1] *= 0.55
        radii[-2] *= 0.85

        def col(co, nrm, pts=pts):
            j = min(range(len(pts)), key=lambda i: (pts[i] - co).length_squared)
            return nh.lerp(ARM, RIDGE, 0.3 if j % 2 else 0.0)
        mb.add(nh.tube(pts, radii, sides=10, scale_xy=(1.0, 0.45)), col)
    return ec.ground(mb.to_object("Eoandromeda", roughness=0.4))


if __name__ == "__main__":
    ec.export(build, "Eoandromeda", fixed=True, views=((35, 35), (0, 80)))
