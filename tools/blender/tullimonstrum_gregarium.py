"""
Procedural Tullimonstrum gregarium, the "Tully monster" (Late Carboniferous of Mazon Creek,
Illinois, a soft-bodied swimming animal of uncertain affinity, up to about 35 cm long) for
map colonies (Swim style).

A segmented, torpedo-shaped soft body; in front a long, slender, flexible proboscis ending in
a small claw lined with tiny teeth; just behind the proboscis a stiff transverse bar sticking
out to both sides with an eye at each end; at the back a rhomboid tail fin spread
horizontally. Grey-brown with darker segment bands. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/tullimonstrum_gregarium.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Tullimonstrum.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_arthropod as ar  # noqa: E402
import nh_foil as nf  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "Tullimonstrum"
BODY = (0.44, 0.38, 0.32)
BAND = (0.30, 0.25, 0.21)
BELLY = (0.70, 0.64, 0.56)
BAR = (0.38, 0.33, 0.28)
FIN = (0.34, 0.29, 0.25)
EYE = (0.05, 0.05, 0.06)
TOOTH = (0.88, 0.85, 0.76)


def _trunk_r(y):
    """Spindle trunk (McCoy et al. 2016; Johnson & Richardson 1969 dorsal view): deepest about a
    third of the way back, a short neck-like front where the proboscis joins, a long taper into
    the tail. Returns the half-width."""
    t = (y - Y0) / (Y1 - Y0)
    r = 0.09 * math.sin(math.pi * min(max(t, 0.0), 1.0) ** 0.6) ** 0.9 + 0.004
    seg = 0.5 + 0.5 * math.cos((y - Y0) / SEG * math.tau)          # annulations
    return r * (1.0 - 0.035 * seg ** 6 * nh.smoothstep(0.08, 0.2, t) * (1 - nh.smoothstep(0.8, 0.95, t)))


Y0, Y1, SEG = -0.24, 0.60, 0.042     # trunk start/end along Y and segment spacing


def build():
    parts = []
    # trunk: egg-section spindle (wider than deep, belly a little fuller), 60 rings
    pts, radii = [], []
    for i in range(61):
        y = Y0 + (Y1 - Y0) * i / 60
        z = 0.012 * math.sin(math.pi * (y - Y0) / (Y1 - Y0)) - 0.02 * nh.smoothstep(0.3, 0.5, y)
        pts.append((0, y, z))
        radii.append(_trunk_r(y))
    parts.append((nh.tube(pts, radii, sides=28, scale_xy=(1.0, 0.82)), BODY))
    # proboscis: thick base, an elbow-like bend, slender distal part (about 0.3 of the length)
    prob = [(0, -0.20, 0.0), (0, -0.27, -0.004), (0, -0.34, -0.018), (0, -0.40, -0.04),
            (0, -0.46, -0.048), (0, -0.53, -0.04), (0, -0.58, -0.03)]
    parts.append((nh.tube(prob, [0.036, 0.02, 0.0135, 0.012, 0.011, 0.0115, 0.013], sides=12), BODY))
    # eye bar: a stiff thin rod across the back just behind the proboscis, tilted up at the ends
    by = -0.13
    bar = [(-0.17, by + 0.012, 0.085), (-0.09, by + 0.004, 0.068), (0, by, 0.06),
           (0.09, by + 0.004, 0.068), (0.17, by + 0.012, 0.085)]
    parts.append((nh.tube(bar, [0.0075, 0.009, 0.012, 0.009, 0.0075], sides=10), BAR))
    # tail: paired lateral fin lobes (diamond in dorsal view) and a leaf-shaped vertical caudal fin
    for sx in (-1, 1):
        parts.append((nf.foil((0, 0.14, -0.01), (0, 1, 0), (sx, 0, 0),
                              [(0.0, 0.0, 0.40), (0.05, 0.05, 0.37), (0.09, 0.12, 0.31),
                               (0.11, 0.18, 0.26), (0.118, 0.21, 0.235)], 0.014, rows=12), FIN))
    parts.append((nf.foil((0, 0.20, 0.0), (0, 1, 0), (0, 0, 1),
                          [(0.0, 0.0, 0.38), (0.04, 0.06, 0.36), (0.07, 0.14, 0.31), (0.082, 0.2, 0.26)],
                          0.01, rows=10), FIN))
    parts.append((nf.foil((0, 0.30, -0.02), (0, 1, 0), (0, 0, -1),
                          [(0.0, 0.0, 0.26), (0.03, 0.06, 0.25), (0.05, 0.13, 0.22)], 0.008, rows=6), FIN))
    fused = ar.fuse_parts(parts, voxel=0.0045, max_tris=9000)
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for l in f.loops:
            co = l.vert.co
            if Y0 < co.y < 0.56:
                r = _trunk_r(co.y)
                inside = abs(co.x) < r * 1.08
                if inside or co.y < 0.2:
                    seg = ((co.y - Y0) / SEG) % 1.0
                    c = BAND if (seg < 0.16 or seg > 0.92) and co.y > -0.17 else BODY
                    c = nh.lerp(c, BELLY, nh.smoothstep(-0.005, -0.05, co.z))
                    l[col] = (*c, 1.0)
                elif co.y > 0.12:   # fin rays
                    a = math.atan2(abs(co.x) + abs(co.z - 0.0), 0.62 - co.y)
                    c = BAND if (a * 22) % 1.0 < 0.25 else FIN
                    l[col] = (*c, 1.0)
            elif co.y >= 0.56:
                a = math.atan2(abs(co.x) + abs(co.z), 0.7 - co.y)
                c = BAND if (a * 22) % 1.0 < 0.25 else FIN
                l[col] = (*c, 1.0)
    details = []
    for sx in (-1, 1):
        # small eyes on the bar tips (Clements et al. 2016 / McCoy et al. 2016: pigmented eye spots)
        details.append(ar.eye((sx * 0.182, by + 0.014, 0.088), 0.017, (sx, -0.25, 0.25), iris=EYE,
                              pupil=(0.30, 0.26, 0.18)))
    # claw: upper and lower jaws (each ~0.07 long) at the proboscis tip, a little open, toothed
    base = Vector((0, -0.58, -0.03))
    for sz in (1, -1):
        j0 = base + Vector((0, 0.0, sz * 0.006))
        j1 = base + Vector((0, -0.05, sz * 0.026))
        j2 = base + Vector((0, -0.1, sz * 0.006))
        details.append((nh.tube([j0, j1, j2], [0.014, 0.01, 0.002], sides=8, scale_xy=(1.0, 0.7)), BAR))
        for k in range(7):
            u = 0.15 + 0.11 * k
            p = (j0.lerp(j1, u * 2) if u < 0.5 else j1.lerp(j2, (u - 0.5) * 2))
            for tx in (-0.004, 0.004):
                q = p + Vector((tx, 0, -sz * 0.004))
                details.append((nh.tube([q, q + Vector((0, -0.002, -sz * 0.009))], [0.0022, 0.0], sides=4), TOOTH))
    return ar.finish(fused, details, NAME, ground=False)


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.06, 0.18, 0.24), views=((35, 30), (-90, 8), (0, 80)))
