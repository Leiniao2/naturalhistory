"""
Procedural Eophalangium sheari for the map: the oldest known harvestman (Opiliones), from
the Early Devonian Rhynie chert of Scotland, about 410 million years ago; a body only about
half a centimetre long.

Already a typical harvestman: a compact, oval body in which the front (prosoma) and back
(opisthosoma) are broadly joined without a waist, a pair of eyes on a small central
tubercle, short pincer-like chelicerae, small leg-like pedipalps, and four pairs of very
long, thin, many-jointed legs held in high arches above the body.

Built with nh_dev_arthro. Colours are unknown: a mottled brown body with pale banded legs.

Usage:
  blender --background --python tools/blender/eophalangium_sheari.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Eophalangium.fbx (Ground: pivot on the ground,
facing -Y).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_dev_arthro as ar  # noqa: E402

NAME = "Eophalangium"

BODY = (0.42, 0.27, 0.14)
DARK = (0.14, 0.09, 0.05)
SADDLE = (0.22, 0.14, 0.08)
LEG = (0.40, 0.30, 0.18)
BAND = (0.74, 0.64, 0.46)
EYE = (0.05, 0.04, 0.03)

BASE = 0.20


def body_color(co, n):
    c = ar.glossy(BODY)(co, n)
    # dark saddle on the back and faint segment lines on the rear half
    saddle = nh.smoothstep(0.10, 0.02, abs(co.x) - 0.06 * (1 - abs(co.y + 0.02) * 2)) * nh.smoothstep(0.0, 0.5, n.z)
    c = nh.lerp(c, SADDLE, 0.6 * saddle)
    if co.y > -0.02 and n.z > 0.2:
        ph = (co.y + 0.02) / 0.05
        c = nh.lerp(c, DARK, 0.35 * (1 - nh.smoothstep(0.05, 0.15, abs(ph - round(ph)))))
    return c


def long_leg(mb, s, hip, foot, knee_h, r):
    """Harvestman leg: coxa/trochanter out from the body, femur steeply up to a high knee,
    then patella-tibia, metatarsus and a flexible tarsus arching down to the foot."""
    h = Vector((s * hip[0], hip[1], hip[2]))
    f = Vector((s * foot[0], foot[1], 0.0))
    troch = h + (Vector((f.x, f.y, h.z)) - h).normalized() * 0.035
    knee = h.lerp(f, 0.30)
    knee.z = knee_h
    tib = h.lerp(f, 0.58)
    tib.z = knee_h * 0.80
    meta = h.lerp(f, 0.84)
    meta.z = knee_h * 0.38
    tars = h.lerp(f, 0.95)
    tars.z = knee_h * 0.10
    pts = [h, troch, knee, tib, meta, tars, f]
    radii = [r * 1.5, r * 1.25, r * 1.0, r * 0.85, r * 0.65, r * 0.42, r * 0.25]
    for i in range(len(pts) - 1):
        mb.add(nh.tube([pts[i], pts[i + 1]], [radii[i], radii[i + 1]], sides=6), ar.glossy(LEG))
    for p, rr in ((troch, r * 1.35), (knee, r * 1.15), (tib, r * 0.95), (meta, r * 0.72)):
        mb.add(nh.ellipsoid(p, (rr,) * 3, 1), BAND)


def build():
    mb = nh.MeshBuilder()
    # one compact oval body (no waist): prosoma and opisthosoma broadly joined
    c = Vector((0, 0.01, BASE))
    br = (0.13, 0.21, 0.085)
    mb.add(nh.uv_ellipsoid(c, br, 20, 12,
                           deform=lambda n: (0.72 if n.z < 0 else 1.0) * (1.0 - 0.10 * max(0.0, -n.y))),
           body_color)
    # carapace shield over the front third and tergite ridges over the opisthosoma
    ar.plate(mb, c + Vector((0, -0.10, 0.030)), (0.115, 0.085, 0.055), ar.glossy(BODY), 16, 7)
    for k in range(6):
        y = c.y - 0.01 + k * 0.034
        w = br[0] * math.sqrt(max(0.05, 1.0 - ((y - c.y) / br[1]) ** 2)) * 0.86
        z = c.z + br[2] * math.sqrt(max(0.0, 1.0 - ((y - c.y) / br[1]) ** 2)) * 0.80
        ar.plate(mb, (0, y, z - 0.012), (w, 0.022, 0.018), ar.glossy(nh.lerp(SADDLE, BODY, 0.35 * (k % 2))),
                 14, 5)
    # ocularium: a raised median eye tubercle near the front, eyes facing sideways
    t = c + Vector((0, -0.12, 0.085))
    mb.add(nh.uv_ellipsoid(t, (0.030, 0.026, 0.034), 10, 6), ar.glossy(BODY))
    for s in (-1, 1):
        mb.add(nh.ellipsoid(t + Vector((s * 0.024, -0.004, 0.012)), (0.011,) * 3, 1), EYE)
        # small lateral eyes at the carapace edge (Tetrophthalmi; inferred)
        mb.add(nh.ellipsoid(c + Vector((s * 0.085, -0.16, 0.030)), (0.007,) * 3, 1), EYE)
    # chelicerae and short pedipalps
    for s in (-1, 1):
        root = Vector((s * 0.03, -0.19, BASE - 0.01))
        ar.jointed(mb, [root, root + Vector((0, -0.045, 0.01)), root + Vector((s * -0.008, -0.065, -0.05))],
                   [0.020, 0.016, 0.006], ar.glossy(BODY))
        root = Vector((s * 0.06, -0.17, BASE - 0.03))
        ar.jointed(mb, [root, root + Vector((s * 0.04, -0.07, 0.05)), root + Vector((s * 0.035, -0.13, 0.0)),
                        root + Vector((s * 0.025, -0.16, -0.10))], [0.015, 0.013, 0.011, 0.007],
                   ar.glossy(LEG), BAND)
    # four pairs of very long legs; the second pair longest, the first shortest
    legs = [((0.07, -0.12, BASE - 0.03), (0.58, -0.66), 0.58, 0.011),
            ((0.08, -0.07, BASE - 0.03), (0.90, -0.26), 0.66, 0.012),
            ((0.08, -0.02, BASE - 0.03), (0.74, 0.30), 0.58, 0.011),
            ((0.07, 0.03, BASE - 0.03), (0.62, 0.74), 0.60, 0.011)]
    for s in (-1, 1):
        for hip, foot, kh, r in legs:
            long_leg(mb, s, hip, foot, kh, r)
    return ar.finish_ground(mb, NAME, BASE)


if __name__ == "__main__":
    nh.run(build, NAME, **ar.GROUND_VIEWS)
