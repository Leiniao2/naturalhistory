"""
Procedural Kenostrychus clementsi (a Silurian bristle worm, about 2-3 cm long, preserved
in three dimensions in the Herefordshire Lagerstaette of England, about 430 million
years ago) for map colonies (Swim).

A slender, many-segmented polychaete: a small head with a pair of feelers (palps) and
short tentacles, then about forty segments, each with a pair of two-branched
parapodia - an upper and a lower lobe, each with a fan of fine bristles (chaetae) -
and a slim finger-like cirrus above. It crawled and swam through the sea floor,
rowing with its parapodia. Reddish-orange body with paler bristles.
Built like burgessochaeta_setigera.py (nh_edicam helpers). Faces -Y, pivot at the body
centre.

Usage:
  blender --background --python tools/blender/kenostrychus_clementsi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/KenostrychusClementsi.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "KenostrychusClementsi"
BODY = (0.80, 0.48, 0.38)
BODY_DARK = (0.58, 0.30, 0.22)
BELLY = (0.90, 0.64, 0.52)
PARA = (0.80, 0.44, 0.32)
CIRRUS = (0.92, 0.52, 0.40)
CHAETA = (0.96, 0.90, 0.70)

Y0, Y1, SEG = -0.55, 0.60, 40
R0 = 0.052


def wave_x(y):
    return 0.0  # straight at rest: the bend comes from the wriggle on the map (mapUndulate)


def build():
    mb = nh.MeshBuilder()
    pts, radii = [], []
    n = SEG * 2
    for i in range(n + 1):
        y = Y0 + (Y1 - Y0) * i / n
        t = i / n
        pts.append((wave_x(y), y, 0.0))
        radii.append(R0 * (1 - 0.6 * t ** 2.2) * (0.88 if i % 2 == 0 else 1.0))
    radii[-1] = 0.0
    mb.add(nh.tube(pts, radii, sides=14, scale_xy=(1.0, 0.55)),
           ec.banded(BODY, BODY_DARK, BELLY, Y0, (Y1 - Y0) / SEG, amount=0.6))
    # head: small prostomium with median and lateral antennae and short ventral palps
    hx = wave_x(Y0)
    mb.add(nh.uv_ellipsoid((hx, Y0 - 0.022, 0.0), (0.034, 0.034, 0.020), segments=12, rings=7), BODY)
    t = Vector((hx, Y0 - 0.04, 0.012))
    mb.add(nh.tube([t, t + Vector((0.0, -0.035, 0.012))], [0.004, 0.0], sides=4), CIRRUS)
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid((hx + s * 0.016, Y0 - 0.038, 0.012), (0.005, 0.005, 0.005), 6, 4), (0.05, 0.03, 0.03))
        b = Vector((hx + s * 0.012, Y0 - 0.048, -0.010))
        mb.add(nh.tube([b, b + Vector((s * 0.012, -0.028, -0.006))], [0.008, 0.0], sides=5), CIRRUS)
        t = Vector((hx + s * 0.022, Y0 - 0.04, 0.010))
        mb.add(nh.tube([t, t + Vector((s * 0.018, -0.03, 0.008))], [0.0035, 0.0], sides=4), CIRRUS)
    for i in range(SEG):
        t = (i + 0.5) / SEG
        y = Y0 + (Y1 - Y0) * t
        r = R0 * (1 - 0.6 * t ** 2.2)
        x0 = wave_x(y)
        sc = 1 - 0.45 * t ** 1.5
        for s in (-1, 1):
            for lvl, dz in ((1, 0.010), (-1, -0.010)):     # notopodium (upper) and neuropodium (lower)
                root = Vector((x0 + s * r * 0.85, y, dz * 0.5))
                tip = root + Vector((s * 0.040 * sc, 0.004, dz * 0.8))
                mb.add(nh.tube([root, tip], [0.012 * sc, 0.006 * sc], sides=6, scale_xy=(0.6, 1.0)), PARA)
                for k in range(3):
                    a = math.radians(-25 + 25 * k)
                    d = Vector((s * math.cos(a), math.sin(a) * 0.6, lvl * 0.3)).normalized()
                    mb.add(nh.tube([tip, tip + d * (0.040 * sc)], [0.0025, 0.0], sides=3, cap_start=False),
                           CHAETA, smooth=False)
            # curled cirriform branchia under the notopodium (nephtyid-like)
            c0 = Vector((x0 + s * (r * 0.85 + 0.022 * sc), y, 0.0))
            L = 0.03 * sc
            pts = [c0, c0 + Vector((s * L * 0.8, 0.0, 0.0)), c0 + Vector((s * L * 1.1, L * 0.5, 0.004)),
                   c0 + Vector((s * L * 0.8, L * 0.8, 0.006))]
            mb.add(nh.tube(pts, [0.005 * sc, 0.004 * sc, 0.003 * sc, 0.0], sides=4), CIRRUS)
            # dorsal cirrus
            c0 = Vector((x0 + s * r * 0.75, y, r * 0.35))
            mb.add(nh.tube([c0, c0 + Vector((s * 0.022, 0.006, 0.018)) * sc], [0.005, 0.0], sides=4), CIRRUS)
    return ec.centre(mb.to_object(NAME, roughness=0.45))


if __name__ == "__main__":
    ec.export(build, NAME)
