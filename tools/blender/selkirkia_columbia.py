"""
Procedural Selkirkia columbia (Burgess Shale tube-dwelling priapulid worm, ~7 cm).

A long, slender, tapering organic tube (length ~8x its widest diameter, ~4x wider at
the mouth than at the narrow open foot), very finely annulated, standing upright in
the mud; from its wide upper end the worm thrusts out its trunk collar and the
partly everted, cylindrical proboscis: a pinkish column covered in dense rows of
small backward-pointing spinules that decrease in size towards the tip, a ring of
larger papillae at its base, and a crown of small teeth round the mouth (Commons
restoration, ROM 63131 fossil, Burgess Shale Fossil Gallery). Olive-brown tube, pink
proboscis, ivory spinules. Fixed style: pivot on the seabed (z = 0).

Usage:
  blender --background --python tools/blender/selkirkia_columbia.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Selkirkia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

TUBE = (0.44, 0.40, 0.30)
TUBE_DARK = (0.30, 0.27, 0.20)
TUBE_IN = (0.12, 0.10, 0.08)
WORM = (0.86, 0.58, 0.54)
COLLAR = (0.74, 0.48, 0.44)
HOOK = (0.95, 0.88, 0.76)
MOUTH = (0.30, 0.12, 0.12)

TUBE_H = 1.0
N = 60


def tube_axis(u):
    return Vector((0.03 * math.sin(u * 1.4), 0.0, -0.03 + (TUBE_H + 0.03) * u))


def tube_r(u):
    base = 0.022 + 0.066 * u ** 0.9
    return base * (1.0 - 0.025 * (0.5 + 0.5 * math.cos(u * N * math.pi)))   # fine annulation


def build():
    mb = nh.MeshBuilder()
    pts = [tube_axis(i / N) for i in range(N + 1)]
    rr = [tube_r(i / N) for i in range(N + 1)]
    mb.add(nh.tube(pts, rr, sides=20, cap_end=False),
           lambda co, n: nh.lerp(TUBE, TUBE_DARK, 0.5 + 0.5 * math.cos(co.z / (TUBE_H / N) * math.pi)))
    top = pts[-1]
    up = (pts[-1] - pts[-3]).normalized()
    # dark interior just below the rim
    mb.add(nh.ellipsoid(top - up * 0.03, (rr[-1] * 0.95, rr[-1] * 0.95, 0.008), subdivisions=2), TUBE_IN)

    # worm: smooth trunk collar, then the cylindrical spiny proboscis
    side = up.cross(Vector((0, 1, 0))).normalized()
    fwd = side.cross(up).normalized()
    c0 = top - up * 0.06
    lean = (up + side * 0.12).normalized()
    wp, wr = [], []
    for i in range(16):
        t = i / 15
        wp.append(c0 + lean * (0.33 * t) + side * 0.02 * t * t)
        if t < 0.25:
            wr.append(0.072)                                    # trunk collar
        else:
            wr.append(0.066 - 0.018 * (t - 0.25) / 0.75)        # proboscis, tapering slightly
    wr[-1] = 0.04
    mb.add(nh.tube(wp, wr, sides=18),
           lambda co, n: COLLAR if (co - c0).dot(lean) < 0.33 * 0.22 else WORM)

    def frame(i):
        d = (wp[min(i + 1, 15)] - wp[max(i - 1, 0)]).normalized()
        a = d.cross(Vector((0, 1, 0))).normalized()
        b = a.cross(d).normalized()
        return d, a, b

    # ring of papillae at the proboscis base
    d, a, b = frame(4)
    for k in range(14):
        ang = k / 14 * math.tau
        nrm = a * math.cos(ang) + b * math.sin(ang)
        p = wp[4] + nrm * wr[4] * 0.95
        mb.add(ec.spike(p, p + nrm * 0.03 - d * 0.012, r=0.007, sides=4), HOOK, smooth=False)
    # dense rows of small spinules, smaller towards the tip
    for i in range(5, 15):
        d, a, b = frame(i)
        sz = 1.0 - 0.55 * (i - 5) / 9
        for k in range(16):
            ang = (k + 0.5 * (i % 2)) / 16 * math.tau
            nrm = a * math.cos(ang) + b * math.sin(ang)
            p = wp[i] + nrm * wr[i] * 0.95
            mb.add(ec.spike(p, p + nrm * 0.016 * sz - d * 0.012 * sz, r=0.0045 * sz, sides=3), HOOK, smooth=False)
    # mouth with a crown of small teeth
    tip = wp[-1]
    d, a, b = frame(15)
    mb.add(nh.ellipsoid(tip + d * 0.004, (0.026, 0.026, 0.008), subdivisions=2), MOUTH)
    for k in range(12):
        ang = k / 12 * math.tau
        nrm = a * math.cos(ang) + b * math.sin(ang)
        p = tip + nrm * 0.032
        mb.add(ec.spike(p, p + d * 0.022 - nrm * 0.008, r=0.0055, sides=3), HOOK, smooth=False)
    return ec.ground(mb.to_object("Selkirkia", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Selkirkia", fixed=True)
