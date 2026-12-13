"""
Procedural Haootia quadriformis (Ediacaran stalked cnidarian, Newfoundland, ~560 Ma).

A square, four-cornered body held up on a short stalk from a ridged holdfast disc; each corner
runs out into an arm that forks twice into bunches of short tentacles, like a living stalked
jellyfish (staurozoan). Fine dark stripes run across the body and arms for the muscle fibre
bundles that make it famous. Pinkish red. Fixed style: pivot on the seabed (z = 0).

Usage:
  blender --background --python tools/blender/haootia_quadriformis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Haootia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.82, 0.46, 0.44)
MUSCLE = (0.52, 0.22, 0.22)     # bundles of parallel muscle fibres (Liu et al. 2014)
ARM = (0.80, 0.50, 0.46)
TUFT = (0.36, 0.14, 0.16)       # capitate tentacle clusters at the arm tips
KNOB = (0.94, 0.82, 0.70)       # small pale knobbed tentacles on the lateral branches
STALK = (0.62, 0.40, 0.36)
HOLD = (0.55, 0.42, 0.36)
Z_TOP = 0.48      # calyx rim
R_TOP = 0.22      # calyx radius at mid-side before the four corners are drawn out
STAR = 0.95       # the corners are drawn out into a four-pointed star (2024 reconstruction)


def corner(a):
    """1 at the four corners (45, 135, ...deg), -1 midway along the concave sides."""
    return math.cos(4.0 * (a - math.pi / 4))


def calyx_color(co, n):
    a = math.atan2(co.y, co.x)
    rr = math.hypot(co.x, co.y)
    # fibre bundles: fine stripes running from the stalk up into each corner arm
    fib = 0.5 + 0.5 * math.sin(a * 64.0)
    band = nh.smoothstep(0.3, 1.0, corner(a)) * nh.smoothstep(0.6, 1.0, fib)
    c = nh.lerp(BODY, MUSCLE, 0.75 * band)
    if co.z > Z_TOP - 0.005 and n.z > 0.5:          # oral face: dark fibre bands out to the corners
        c = nh.lerp(BODY, MUSCLE, 0.7 * nh.smoothstep(0.75, 0.97, corner(a)) * nh.smoothstep(0.05, 0.12, rr))
        c = nh.lerp(c, (0.92, 0.62, 0.58), 0.35 * nh.smoothstep(0.6, 1.0, -corner(a)))
    return c


def branch(mb, p, d, length, r0, r1, depth, spread, seed):
    """Dichotomous arm: a tapering, gently up-curving tube that forks `depth` more times;
    the final tips carry a dark ball-like cluster of short tentacles."""
    d = d.normalized()
    q = p + d * length
    mid = p.lerp(q, 0.5) + Vector((0, 0, 0.12 * length))
    mb.add(nh.tube([p - d * 0.01, mid, q + d * 0.004], [r0, (r0 + r1) / 2, r1], sides=10), ARM)
    if depth > 0:
        side = d.cross(Vector((0, 0, 1))).normalized()
        for sgn in (-1, 1):
            nd = (d * math.cos(spread) + side * sgn * math.sin(spread) + Vector((0, 0, 0.18))).normalized()
            branch(mb, q, nd, length * 0.78, r1, r1 * 0.72, depth - 1, spread * 0.85, seed * 2 + sgn)
    else:
        mb.add(nh.ellipsoid(q + d * 0.012, (0.022, 0.022, 0.022), subdivisions=1), TUFT)
        for k in range(9):
            g = k * 2.39996
            u = Vector((math.cos(g) * math.sqrt(1 - ((k + 0.5) / 9) ** 2),
                        math.sin(g) * math.sqrt(1 - ((k + 0.5) / 9) ** 2), (k + 0.5) / 9 * 2 - 1))
            u = (u + d * 0.9).normalized()
            b = q + d * 0.012 + u * 0.018
            mb.add(nh.tube([b, b + u * 0.032], [0.0055, 0.0], sides=3), TUFT)


def build():
    mb = nh.MeshBuilder()
    mb.add(ec.frond_disc(0.12, 0.035, rings=3), HOLD)
    # one surface from the annulated stalk up the flaring funnel of the calyx
    zs = [0.025, 0.06, 0.10, 0.14, 0.18, 0.24, 0.31, 0.38, 0.44, Z_TOP]
    rs = [0.030, 0.050, 0.060, 0.068, 0.078, 0.100, 0.130, 0.170, 0.205, R_TOP]
    body = nh.tube([Vector((0, 0, z)) for z in zs], rs, sides=48, cap_start=False)
    for v in body.verts:
        a = math.atan2(v.co.y, v.co.x)
        f = nh.smoothstep(0.20, Z_TOP, v.co.z) ** 1.3
        k = 1.0 + f * (STAR * max(0.0, corner(a)) ** 3 - 0.16 * max(0.0, -corner(a)))
        if v.co.z < 0.19:                         # short, conical, annulated stalk
            k *= 1.0 + 0.12 * max(0.0, math.cos(v.co.z / 0.04 * math.tau))
        v.co.x *= k
        v.co.y *= k
    mb.add(body, calyx_color)
    mb.add(nh.ellipsoid((0, 0, Z_TOP + 0.005), (0.05, 0.05, 0.018), subdivisions=2), MUSCLE)   # mouth
    rc = R_TOP * (1.0 + STAR)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        out = Vector((math.cos(a), math.sin(a), 0.0))
        root = Vector((0, 0, Z_TOP - 0.01)) + out * (rc - 0.04)
        branch(mb, root, out + Vector((0, 0, 0.55)), 0.13, 0.045, 0.032, 2, 0.45, k + 1)
        # small lateral branches along the concave sides, with pale knobbed tentacles
        for sgn in (-1, 1):
            b = a + sgn * math.radians(27)
            o2 = Vector((math.cos(b), math.sin(b), 0.0))
            r2 = R_TOP * (1.0 - 0.16 * max(0.0, -corner(b)) + STAR * max(0.0, corner(b)) ** 3) * 0.97
            p0 = Vector((0, 0, Z_TOP - 0.004)) + o2 * r2
            p1 = p0 + o2 * 0.07 + Vector((0, 0, 0.08))
            mb.add(nh.tube([p0, p1], [0.022, 0.014], sides=6), ARM)
            side = o2.cross(Vector((0, 0, 1)))
            for j in (-1.5, -0.5, 0.5, 1.5):
                e = p1 + side * 0.022 * j + o2 * 0.015 + Vector((0, 0, 0.036 - 0.008 * abs(j)))
                mb.add(nh.tube([p1, e], [0.008, 0.006], sides=4), KNOB)
                mb.add(nh.ellipsoid(e, (0.012, 0.012, 0.012), subdivisions=1), KNOB)
    return ec.ground(mb.to_object("Haootia", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Haootia", fixed=True)
