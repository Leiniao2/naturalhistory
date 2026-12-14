"""
Procedural Aquilonifer spinosus (a small Silurian arthropod, about 1 cm long, from the
Herefordshire Lagerstaette of England, about 430 million years ago, described in 2016)
for map colonies (Swim).

The "kite-runner": a slim, segmented arthropod with a rounded head shield, a very long
pair of antennae, about ten body segments each drawn out into a long, curved spine at
either side, and short legs. Hovering above its back on long, fine threads are ten
tiny, flat capsules - most likely its own young - towed along like kites, a unique way
of caring for offspring. Pale yellow-brown body, translucent paler kites.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/aquilonifer_spinosus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AquiloniferSpinosus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402

NAME = "AquiloniferSpinosus"
BODY = (0.78, 0.62, 0.38)
BODY_DARK = (0.52, 0.38, 0.20)
SPINE = (0.88, 0.74, 0.50)
LEG = (0.70, 0.54, 0.32)
THREAD = (0.92, 0.88, 0.78)
KITE = (0.96, 0.86, 0.62)
KITE_DARK = (0.70, 0.56, 0.36)
EYE = (0.06, 0.05, 0.05)

SEGS = 11
Y_HEAD, Y0, Y1 = -0.42, -0.35, 0.38


def tw(t):
    """Trunk half-width: an elongate oval, broadest about a third back."""
    return 0.055 + 0.105 * math.sin(math.pi * (0.25 + 0.75 * t)) ** 0.9 * (1 - 0.3 * t)


def shade(co, n):
    return nh.lerp(BODY_DARK, BODY, nh.smoothstep(-0.2, 0.8, n.z))


def build():
    mb = nh.MeshBuilder()
    seg = (Y1 - Y0) / SEGS
    # small head shield
    mb.add(ec.plate(Y_HEAD, 0.105, 0.065, 0.055, segments=16, rings=7, edge_droop=0.8), shade)
    for s in (1, -1):
        mb.add(nh.uv_ellipsoid((s * 0.035, -0.47, 0.035), (0.016, 0.016, 0.013), 8, 5), EYE)
        # long spiny antennae: out to the side and a little forward, curving back
        pts, rad = [], []
        for i in range(13):
            t = i / 12
            pts.append(Vector((s * (0.04 + 0.30 * t ** 0.85 + 0.30 * t ** 3),
                               -0.47 - 0.48 * t ** 1.05, 0.02 + 0.06 * t)))
            rad.append(0.013 * (1 - 0.75 * t) + 0.002)
        mb.add(nh.tube(pts, rad, sides=5), LEG)
        for i in range(3, 12, 2):
            p0 = pts[i]
            d = (pts[i + 1] - pts[i - 1]).normalized()
            mb.add(ec.spike(p0, p0 + Vector((-d.y * s * 0.0 + d.x * 0.3, d.y * 0.3 + 0.03, 0.0)) * 0.12 +
                            Vector((0, 0.025, 0)), r=0.004, sides=3), SPINE, smooth=False)
    # trunk: 11 overlapping tergites, each with fine lateral spines and short legs below
    for i in range(SEGS):
        t = i / (SEGS - 1)
        y = Y0 + (i + 0.5) * seg
        w = tw(t)
        mb.add(ec.plate(y, w, seg * 0.85, 0.050 * (1 - 0.3 * t), segments=14, rings=6, edge_droop=1.2), shade)
        for s in (1, -1):
            if i < SEGS - 1:
                for k, dy in enumerate((-0.25, 0.25)):
                    r0 = Vector((s * w * 0.9, y + dy * seg, -0.005))
                    L = 0.13 * (1 - 0.3 * t)
                    mb.add(ec.spike(r0, r0 + Vector((s * L, L * 0.35, -0.01)), r=0.006, sides=4), SPINE,
                           smooth=False)
                r = Vector((s * w * 0.5, y, -0.02))
                mb.add(nh.tube([r, r + Vector((s * 0.05, 0.0, -0.035)), r + Vector((s * 0.08, 0.02, -0.06))],
                               [0.008, 0.006, 0.0], sides=4), LEG)
            else:
                r0 = Vector((s * w * 0.8, y, 0.0))
                mb.add(ec.spike(r0, r0 + Vector((s * 0.03, 0.09, 0.0)), r=0.008, sides=4), SPINE, smooth=False)
    # long slender tail spine
    mb.add(nh.tube([(0, Y1 - 0.02, 0.0), (0, Y1 + 0.25, 0.01), (0, Y1 + 0.55, 0.0), (0.02, Y1 + 0.70, -0.01)],
                   [0.012, 0.007, 0.004, 0.0], sides=5), SPINE)
    # ten capsules ("kites", probably its brood) on long fine threads from the back
    kites = [(-0.30, 0.05, -0.20), (0.32, 0.08, -0.15), (-0.36, 0.12, 0.00), (0.38, 0.06, 0.05),
             (-0.33, 0.10, 0.18), (0.34, 0.14, 0.22), (-0.26, 0.06, 0.36), (0.27, 0.10, 0.40),
             (-0.15, 0.16, 0.55), (0.16, 0.13, 0.58)]
    for k, (kx, kz, ky) in enumerate(kites):
        anchor = Vector((0.03 * (1 if kx > 0 else -1), -0.25 + 0.06 * k, 0.04))
        kite = Vector((kx, ky, kz))
        mid = anchor.lerp(kite, 0.5) + Vector((0, 0.03, 0.05))
        mb.add(nh.tube([anchor, mid, kite], [0.0025, 0.0025, 0.0025], sides=3), THREAD, smooth=False)
        d = (kite - mid).normalized()
        c = kite + d * 0.045
        caps = nh.uv_ellipsoid((0, 0, 0), (0.026, 0.050, 0.022), 10, 6)
        rot = Vector((0, 1, 0)).rotation_difference(d).to_matrix().to_4x4()
        from mathutils import Matrix
        nh.transform(caps, Matrix.Translation(c) @ rot)
        mb.add(caps, lambda co, n, c=c: nh.lerp(KITE, KITE_DARK, nh.smoothstep(0.02, 0.05, (co - c).length)))
    return ec.centre(mb.to_object(NAME, roughness=0.45))


if __name__ == "__main__":
    ec.export(build, NAME)
