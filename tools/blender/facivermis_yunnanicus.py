"""
Procedural Facivermis yunnanicus (early Cambrian luolishaniid lobopodian, Chengjiang,
up to ~9 cm).

A very slender, finely annulated worm rising out of a tall, slightly curved tube on the
seabed (its pear-shaped, hooked rear end is anchored inside, Huang et al. 2020). The
body has three sections: a short front section carrying five close-set pairs of
slender arms, each fringed with two rows of long setae so the arms read as small
feathery combs spread up and out into a feeding basket; a long, smooth middle section
(five times the front); and the hidden rear bulb. A small tapering head sticks up
between the arms. Pink-red body, deeper red arms with pale setae, dark olive-grey tube
with a ragged rim (after the Commons restorations by Jun @ni075 and the 2020 paper).
Fixed style: pivot on the seabed (z = 0).

Usage:
  blender --background --python tools/blender/facivermis_yunnanicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Facivermis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_edi_kit as kit  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.86, 0.48, 0.46)
DARK = (0.66, 0.30, 0.30)
ARM = (0.70, 0.20, 0.24)
SETA = (0.96, 0.78, 0.70)
TUBE = (0.30, 0.33, 0.26)
TUBE_IN = (0.12, 0.12, 0.10)

TUBE_H = 0.36
N = 70


def axis(t):
    """t 0 (inside the tube) .. 1 (head). Rises from the tube with a gentle S-lean."""
    z = 0.10 + 1.05 * t
    x = 0.05 * math.sin(t * math.pi * 1.3) * nh.smoothstep(0.25, 0.6, t)
    y = -0.07 * nh.smoothstep(0.35, 1.0, t) ** 1.5
    return Vector((x, y, z))


def radius(t):
    r = 0.030 - 0.006 * t
    if t > 0.86:                                     # front section slightly thicker
        r += 0.004
    return r


def build():
    mb = nh.MeshBuilder()
    ts = [i / N for i in range(N + 1)]
    pts = [axis(t) for t in ts]
    rr = [radius(t) * (0.9 if i % 2 else 1.0) for i, t in enumerate(ts)]
    rr[-1] = 0.0
    # tapering head cone
    pts[-1] = pts[-1] + Vector((0, -0.01, 0.04))
    mb.add(nh.tube(pts, rr, sides=12), kit.ringed(BODY, DARK, period=0.016, sharp=0.25))

    # five close-set pairs of feathery arms near the front, spreading up and out
    for k in range(5):
        t = 0.955 - k * 0.022
        b = axis(t)
        d = (axis(t + 0.01) - axis(t - 0.01)).normalized()
        for s in (-1, 1):
            az = math.radians(s * (90 - 14 * (k - 2)) + 15 * math.sin(k * 1.7))   # pairs fan round the body
            out = Vector((math.sin(az), -math.cos(az), 0.0))
            L = 0.34 - 0.015 * abs(k - 2)
            rise = 0.55 - 0.05 * k
            tip = b + (out * 0.75 + d * (rise + 0.25)).normalized() * L
            arm = kit.curve(b, b + out * L * 0.6 + d * L * 0.05, tip, 9)
            mb.add(nh.tube(arm, [0.012, 0.011, 0.010, 0.009, 0.008, 0.007, 0.006, 0.005, 0.003, 0.0], sides=6), ARM)
            for q in range(1, 9):
                p = arm[q]
                fwd = (arm[q + 1] - arm[q - 1]).normalized()
                side = fwd.cross(Vector((0, 0, 1)))
                if side.length < 1e-3:
                    side = Vector((1, 0, 0))
                side.normalize()
                ln = 0.068 * (1 - 0.55 * q / 9)
                for h in (0.0, 0.5):                      # two setae per side per step: dense combs
                    pp = p.lerp(arm[q + 1], h)
                    for sd in (-1, 1):
                        tipv = pp + (side * sd * 0.8 + fwd * 0.45).normalized() * ln
                        mb.add(ec.spike(pp, tipv, r=0.0032, sides=3), SETA, smooth=False)

    # tall, slightly curved tube with a ragged rim and a dark opening
    tp, tr = [], []
    for i in range(9):
        u = i / 8
        tp.append(Vector((0.015 * math.sin(u * 2.2), 0.01 * u, -0.02 + (TUBE_H + 0.02) * u)))
        tr.append(0.060 + 0.008 * u)
    tube = nh.tube(tp, tr, sides=18, cap_end=False)
    for v in tube.verts:
        if v.co.z > TUBE_H - 0.02:
            a = math.atan2(v.co.y, v.co.x)
            v.co.z += 0.018 * math.sin(a * 3) + 0.01 * math.sin(a * 7 + 1)
    mb.add(tube, kit.mottled(TUBE, 0.25, 22))
    top = tp[-1]
    mb.add(nh.ellipsoid(top + Vector((0, 0, -0.03)), (0.062, 0.062, 0.01), subdivisions=2), TUBE_IN)
    return ec.ground(mb.to_object("Facivermis", roughness=0.55))


if __name__ == "__main__":
    ec.export(build, "Facivermis", fixed=True)
