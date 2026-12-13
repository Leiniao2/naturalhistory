"""
Procedural Rhizodus hibberti (Early Carboniferous of Scotland, the largest rhizodont
lobe-finned fish, perhaps about 7 m long) for map colonies (Swim style).

A huge, long-bodied lobe-finned predator: a broad, slightly flattened head with a wide
mouth armed with enormous fangs, big fleshy lobed pectoral and pelvic fins fringed with
fin rays, the second dorsal and anal fins set far back, and a symmetrical diamond-shaped
tail. Olive-brown back with darker mottling over big rounded scales, pale belly.
Built with nh_car_fish. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/rhizodus_hibberti.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Rhizodus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_fish as cf  # noqa: E402
import nh_foil as nf  # noqa: E402
from mathutils import Vector  # noqa: E402

FANG = (0.95, 0.93, 0.85)

# Proportions from the DiBgd restoration (Rhizodus.jpg, 1 m scale bar) checked against the
# rhizodont body plan (Gooloogongia, Strepsodus): long, deep-bellied trunk (max depth ~0.21 L),
# big blunt head (~0.26 L) with a wide gape, large scaly paddle pectorals, small pelvics at
# ~0.6 L, reduced second dorsal and anal fins set right before a lanceolate diphycercal tail.
cf.body = nf.egg_body(egg=-0.06)


def lobes(sp):
    out = []
    for sx in (-1, 1):
        root = Vector((sx * 0.075, -0.33, -0.075))
        out.append(nh.tube([root + Vector((-sx * 0.02, -0.005, 0.01)), root + Vector((sx * 0.03, 0.03, -0.045)),
                            root + Vector((sx * 0.06, 0.06, -0.08))], [0.034, 0.026, 0.012], sides=12))
    return out


def fin_shells(sp, tree):
    return [(bm, fin_paint) for bm in fins(sp)]


def fin_paint(co, n):
    from mathutils import noise
    k = 0.9 + 0.2 * (0.5 + 0.5 * noise.noise(co * 60.0))
    c = (0.26, 0.25, 0.17)
    return (c[0] * k, c[1] * k, c[2] * k)


def fins(sp):
    out = []
    for sx in (-1, 1):
        # pectoral: long scaly paddle hanging back, down and out from low behind the head
        root = Vector((sx * 0.075, -0.33, -0.075))
        out.append(nf.foil(root, (0, 1, 0.25), (sx * 0.42, 0.5, -0.76),
                           [(0.0, -0.025, 0.03), (0.05, -0.03, 0.042), (0.11, -0.026, 0.04),
                            (0.17, -0.014, 0.028), (0.205, -0.002, 0.012), (0.215, 0.003, 0.006)],
                           0.03, rows=14, th_min=0.009))
        # pelvic: small rounded paddle at ~0.6 L
        proot = Vector((sx * 0.05, 0.13, -0.085))
        out.append(nf.foil(proot, (0, 1, 0.1), (sx * 0.4, 0.35, -0.85),
                           [(0.0, -0.02, 0.03), (0.04, -0.018, 0.03), (0.07, -0.005, 0.02), (0.085, 0.003, 0.008)],
                           0.022, th_min=0.008))
    # first (reduced) dorsal, then the second dorsal and anal fins merging into the tail
    out.append(nf.foil((0, 0.20, 0.07), (0, 1, 0), (0, -0.25, 1),
                       [(0.0, -0.01, 0.08), (0.03, 0.0, 0.07), (0.055, 0.03, 0.06), (0.065, 0.045, 0.052)],
                       0.02, th_min=0.007))
    out.append(nf.foil((0, 0.31, 0.04), (0, 1, 0), (0, -0.2, 1),
                       [(0.0, 0.0, 0.09), (0.03, 0.01, 0.085), (0.055, 0.04, 0.075), (0.068, 0.058, 0.066)],
                       0.018, th_min=0.007))
    out.append(nf.foil((0, 0.30, -0.04), (0, 1, 0), (0, -0.2, -1),
                       [(0.0, 0.0, 0.10), (0.03, 0.012, 0.095), (0.055, 0.045, 0.085), (0.066, 0.065, 0.074)],
                       0.018, th_min=0.007))
    # lanceolate diphycercal tail: one leaf, deepest at its middle, drawn out to a point
    out.append(nf.foil((0, 0.38, -0.085), (0, 1, 0), (0, 0, 1),
                       [(0.0, 0.12, 0.14), (0.03, 0.06, 0.19), (0.06, 0.03, 0.235), (0.082, 0.02, 0.28),
                        (0.088, 0.02, 0.30), (0.094, 0.02, 0.28), (0.116, 0.03, 0.235), (0.146, 0.06, 0.19),
                        (0.176, 0.12, 0.14)],
                       0.016, rows=24, th_min=0.004))
    return out


def fangs(sp, tree):
    out = []
    for sx in (-1, 1):
        for y, L in ((-0.582, 0.034), (-0.558, 0.024), (-0.50, 0.022), (-0.45, 0.016)):
            loc, nrm, _i, _d = tree.ray_cast(Vector((sx * 1.0, y, sp.mouth_z + 0.004)), Vector((-sx, 0, 0)))
            if loc is not None:
                b = loc + Vector((-sx * 0.012, 0, 0.008))
                out.append((nh.tube([b, b + Vector((sx * 0.002, -0.004, -L))], [0.0065, 0.0], sides=6), FANG))
        # the long gape: a dark lip groove from the snout to behind the eye
        pts = []
        for k in range(12):
            y = -0.598 + k * 0.02
            z = sp.mouth_z + 0.004 + 0.02 * (k / 11) ** 1.5
            loc, nrm, _i, _d = tree.ray_cast(Vector((sx * 1.0, y, z)), Vector((-sx, 0, 0)))
            if loc is not None:
                pts.append(loc + nrm * 0.0005)
        if len(pts) > 2:
            out.append((nh.tube(pts, [0.0035] * (len(pts) - 1) + [0.001], sides=5), (0.10, 0.07, 0.05)))
        # rear edge of the gill cover (operculum): a curved groove from the skull roof to the throat
        pts = []
        for k in range(9):
            t = k / 8
            y = -0.335 - 0.05 * math.sin(t * math.pi) + 0.01 * t
            z = 0.085 - 0.19 * t
            loc, nrm, _i, _d = tree.ray_cast(Vector((sx * 1.0, y, z)), Vector((-sx, 0, 0)))
            if loc is not None:
                pts.append(loc + nrm * 0.0005)
        if len(pts) > 2:
            out.append((nh.tube(pts, [0.003] * len(pts), sides=5), (0.16, 0.14, 0.08)))
    return out


SPEC = cf.Spec(
    name="Rhizodus",
    mid=[(-0.6, -0.01), (-0.45, 0.0), (0.2, 0.0), (0.6, 0.012)],
    height=[(-0.6, 0.0), (-0.595, 0.03), (-0.57, 0.055), (-0.48, 0.095), (-0.3, 0.12), (-0.12, 0.126),
            (0.06, 0.112), (0.24, 0.075), (0.36, 0.045), (0.48, 0.022), (0.6, 0.0)],
    width=[(-0.6, 0.0), (-0.595, 0.035), (-0.57, 0.058), (-0.48, 0.088), (-0.3, 0.098), (-0.12, 0.094),
           (0.06, 0.078), (0.24, 0.05), (0.36, 0.03), (0.48, 0.014), (0.6, 0.0)],
    fins=[],
    fused_extra=[lobes],
    back=(0.22, 0.24, 0.17), flank=(0.46, 0.46, 0.26), belly=(0.80, 0.78, 0.50),
    fin_col=(0.28, 0.27, 0.18), pattern="mottle", pattern_col=(0.13, 0.13, 0.08),
    eye=(-0.50, 0.04, 0.0135), iris=(0.80, 0.66, 0.25), gills=0,
    teeth=10, tooth_len=0.011, mouth_y=(-0.585, -0.40), mouth_z=-0.03,
    voxel=0.005, max_tris=12000,
    extra=[fin_shells, fangs],
)

if __name__ == "__main__":
    cf.run(SPEC)
