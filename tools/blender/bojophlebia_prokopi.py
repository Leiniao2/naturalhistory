"""
Procedural Bojophlebia prokopi (Late Carboniferous of the Czech Republic, a giant mayfly-like
palaeopteran insect with a wingspan of about 45 cm) for map colonies (Soar style).

In level flight with both pairs of wings held straight out (it could not fold them back):
broad forewings and nearly as large, rounded hindwings: a see-through smoky brown membrane
(nh_model.WING_ALPHA) with a dense, irregular net of dark veins (many forking longitudinal
veins, uneven crossveins and small cells, nh_venation) and a few dark clouds; a slender dark body with a small
head, big eyes and short antennae (no beak, unlike the palaeodictyopterans), a stout thorax
with the legs tucked under, a long ringed abdomen and three long, thin tail filaments in
the mayfly manner. Wing helpers from nh_car_palaeodicty. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/bojophlebia_prokopi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Bojophlebia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_palaeodicty as pd  # noqa: E402
import nh_b3_insects_fossil_kit as fk  # noqa: E402
import nh_foil as nf  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

NAME = "Bojophlebia"
BODY = (0.16, 0.12, 0.09)
BODY_MARK = (0.42, 0.30, 0.18)
EYE = (0.05, 0.05, 0.06)
WING = (0.56, 0.50, 0.42)        # smoky, see-through
WING_ROOT = (0.36, 0.26, 0.17)
VEIN = (0.14, 0.10, 0.07)
SPOT = (0.24, 0.17, 0.11)
VENATION = dict(preset="net", n_long=12, forks=0.7, cross=0.024, open_cells=2.6, depth=2)

R = 0.04
NU, NV = 22, 8
L = 0.62
Y_HEAD = -0.30


def wing_col(hind):
    def c(u, v):
        col = nh.lerp(WING_ROOT, WING, nh.smoothstep(0.0, 0.25, u))
        # dark spots / clouds (the veins are real ribbons: VENATION)
        for (su, sv) in ((0.55, 0.35), (0.8, 0.6), (0.35, 0.7)):
            m = math.exp(-(((u - su) / 0.08) ** 2 + ((v - sv) / 0.18) ** 2))
            col = nh.lerp(col, SPOT, 0.4 * m)
        return col
    return c


# Wing outlines (u root -> tip, leading / trailing edge y relative to the root), after the holotype
# (Sroka, Staniczek & Bechly 2014, Table 1 and figs 1, 5, 6): forewing oval, ~185 mm long and
# 71 mm wide (aspect ~2.6), basally narrower than the hind wing; hind wing about as long, 76 mm
# wide, its base broadened by a large anal fan. 1 model unit ~ 200 mm (span ~40 cm).
FORE = [(0.0, -0.010, 0.150), (0.10, -0.028, 0.240), (0.30, -0.038, 0.318), (0.50, -0.030, 0.340),
        (0.70, -0.004, 0.318), (0.85, 0.036, 0.262), (0.95, 0.086, 0.190), (1.0, 0.122, 0.150)]
HIND = [(0.0, -0.010, 0.300), (0.10, -0.026, 0.385), (0.25, -0.030, 0.400), (0.50, -0.012, 0.350),
        (0.70, 0.016, 0.292), (0.85, 0.056, 0.222), (0.95, 0.098, 0.158), (1.0, 0.126, 0.132)]


def oval_wing(root, span, stations, colour, seed, yaw=0.0, nu=NU, nv=NV, th=0.004):
    """A see-through veined membrane (as nh_car_palaeodicty.wing_grid) with an oval outline given by
    the stations, slightly arched upward toward the tip."""
    def pos(u, v):
        lead = nf._interp(stations, u, 1)
        trail = nf._interp(stations, u, 2)
        dx, dy = span * u, lead + (trail - lead) * v
        ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        return Vector((root[0] + dx * ca - dy * sa, root[1] + dx * sa + dy * ca,
                       root[2] + 0.025 * span * u * u))
    bm = fk.membrane(pos, nu, nv, colour, th, clear=True)
    return fk.add_veins(bm, pos, VENATION, seed, VEIN, 0.0015, th)


def leg(sx, y, fem, tib, tar, fwd):
    """Long, thin segmented leg held out and down from the thorax (fore legs reaching forward)."""
    hip = Vector((sx * R * 0.9, y, -R * 0.55))
    knee = hip + Vector((sx * fem * 0.70, -fwd * fem * 0.60, -fem * 0.20))
    ank = knee + Vector((sx * tib * 0.15, -fwd * tib * 0.80, -tib * 0.45))
    tip = ank + Vector((sx * tar * 0.10, -fwd * tar * 0.90, -tar * 0.30))
    return [nh.tube([hip, knee], [R * 0.20, R * 0.15], sides=6), nh.tube([knee, ank], [R * 0.14, R * 0.10], sides=6),
            nh.tube([ank, tip], [R * 0.09, R * 0.04], sides=5)]


def build():
    mb = nh.MeshBuilder()
    body = nh.MeshBuilder()
    # head ~15 mm long, 18 mm wide (wider than long), prognathous
    body.add(nh.ellipsoid((0, Y_HEAD, 0.0), (R * 1.10, R * 0.95, R * 0.85), 2), BODY)
    # thorax ~52 mm long, ~20 mm wide: pro-, meso-, metathorax
    body.add(nh.uv_ellipsoid((0, Y_HEAD + L * 0.115, 0.0), (R * 0.85, L * 0.055, R * 0.80), 12, 8), BODY)
    body.add(nh.uv_ellipsoid((0, Y_HEAD + L * 0.23, 0.004), (R * 1.25, L * 0.10, R * 1.15), 14, 10), BODY)
    n = 10
    for i in range(n):
        t = i / (n - 1)
        y = Y_HEAD + L * 0.36 + t * L * 0.62
        r = R * (0.90 - 0.45 * t)
        body.add(nh.ellipsoid((0, y, 0.01 * t), (r, L * 0.056, r * 0.9), 2), BODY_MARK if i % 2 else BODY)
    for sx in (-1, 1):
        for k, (fem, tib, tar, fwd) in enumerate(((0.105, 0.160, 0.060, 1.0), (0.110, 0.080, 0.055, 0.5),
                                                   (0.130, 0.115, 0.060, -0.6))):
            for part in leg(sx, Y_HEAD + L * (0.12 + 0.10 * k), fem, tib, tar, fwd):
                body.add(part, BODY)
    mb.add(body.fuse(voxel=R * 0.12, smooth=3, max_tris=2600))
    y_end = Y_HEAD + L * 1.0 + L * 0.04
    for sx in (-1, 1):
        # compound eyes (not preserved; inferred, moderate)
        mb.add(nh.ellipsoid((sx * R * 0.92, Y_HEAD - R * 0.20, R * 0.30), (R * 0.42, R * 0.48, R * 0.45), 2), EYE)
        # short antennae (not preserved; inferred)
        mb.add(nh.tube([(sx * R * 0.3, Y_HEAD - R * 0.8, R * 0.4), (sx * R * 0.9, Y_HEAD - R * 2.2, R * 0.9)],
                       [R * 0.08, R * 0.03], sides=4), BODY)
    # tail filaments (not preserved; two cerci and a paracercus as in the hydropalaeopteran ground plan)
    for sx in (-1, 0, 1):
        p0 = Vector((0, y_end - 0.02, 0.01))
        pts = [p0, p0 + Vector((sx * 0.03, 0.14, 0.012)), p0 + Vector((sx * 0.06, 0.28, 0.022)),
               p0 + Vector((sx * 0.09, 0.40, 0.03))]
        mb.add(nh.tube(pts, [R * 0.13, R * 0.10, R * 0.06, 0.0], sides=4), BODY)

    x0 = R * 0.9
    for sx in (-1, 1):
        for root_y, span, st, hind, dz, yaw in ((Y_HEAD + L * 0.17, 0.93, FORE, False, R * 0.45, -7.0),
                                           (Y_HEAD + L * 0.29, 0.90, HIND, True, R * 0.30, 14.0)):
            w = oval_wing((x0, root_y, dz), span, st, wing_col(hind), seed=1 + hind + 2 * (sx > 0), yaw=yaw)
            mb.add(pd.mirror(w) if sx < 0 else w, smooth=False)

    obj = mb.to_object(NAME, roughness=0.5)
    vs = obj.data.vertices
    mn = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    mx = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (mn + mx) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.20, 0.28, 0.18), views=((35, 30), (0, 80), (-90, 8)))
