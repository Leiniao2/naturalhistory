"""
Procedural Latzelia primordialis (Late Carboniferous of Mazon Creek, Illinois, a scutigeromorph
centipede about 4 cm long) for map colonies (Ground style).

Built like a modern house centipede: a short, slightly flattened body under eight broad
dorsal plates (tan with dark hind bands), a rounded head with dark compound eyes, a pair
of forcipules (poison claws) curving in under the head, very long whip-like antennae,
and fifteen pairs of very long, thin, many-jointed legs that arch high above the body and
reach the ground far out to the sides, getting longer toward the back; the last pair trails
straight behind like a second set of antennae. Legs banded light and dark.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/latzelia_primordialis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Latzelia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "Latzelia"
PLATE = (0.66, 0.54, 0.38)
BAND = (0.22, 0.16, 0.12)
UNDER = (0.74, 0.66, 0.52)
LEG_A = (0.78, 0.68, 0.52)
LEG_B = (0.30, 0.22, 0.16)
HEAD = (0.58, 0.46, 0.32)
EYE = (0.05, 0.04, 0.04)
FANG = (0.30, 0.16, 0.08)

BODY_L = 0.62
Y0 = -0.28
Z = 0.13
W = 0.075


def banded(base, length, n=5):
    def col(co, nn):
        t = (co - base).length / max(length, 1e-6)
        return LEG_B if (t * n) % 1.0 < 0.3 else LEG_A
    return col


def curve(ctrl, n=10):
    """Smooth Catmull-Rom path through the control points."""
    c = [ctrl[0] * 2 - ctrl[1]] + list(ctrl) + [ctrl[-1] * 2 - ctrl[-2]]
    out = []
    for i in range(1, len(c) - 2):
        p0, p1, p2, p3 = c[i - 1], c[i], c[i + 1], c[i + 2]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
    out.append(ctrl[-1])
    return out


def taper(n, r0, r1):
    return [r0 + (r1 - r0) * (k / (n - 1)) for k in range(n - 1)] + [0.0]


def build():
    mb = nh.MeshBuilder()
    # body: a long, slightly flattened oval trunk under 7 broad overlapping tergites
    # (scutigeromorph: 15 leg-bearing segments, but 7 large dorsal plates; Mundel 1979)
    mb.add(nh.uv_ellipsoid((0, Y0 + BODY_L / 2, Z - 0.008), (W * 0.82, BODY_L / 2 * 1.02, 0.032), 24, 12), UNDER)
    NT = 7
    for i in range(NT):
        t = (i + 0.5) / NT
        y = Y0 + 0.02 + t * (BODY_L - 0.03)
        w = W * (0.88 + 0.18 * math.sin(math.pi * min(1.0, t * 1.15)))
        L = BODY_L / NT * 0.64

        def pc(co, n, y=y, L=L):
            d = co.y - y
            if d > L * 0.55:
                return BAND
            return PLATE if abs(co.x) > 0.012 else BAND
        mb.add(nh.uv_ellipsoid((0, y, Z + 0.014 + 0.002 * i / NT), (w, L, 0.026), 20, 10), pc)
        # spiracle slit on the hind margin (scutigeromorph stoma)
        mb.add(nh.ellipsoid((0, y + L * 0.62, Z + 0.036), (0.006, 0.010, 0.003), 1), BAND)
    # head: small, rounded, a little narrower than the trunk
    hy = Y0 - 0.03
    mb.add(nh.uv_ellipsoid((0, hy, Z + 0.006), (W * 0.74, 0.048, 0.034), 18, 10), HEAD)
    for sx in (-1, 1):
        # large compound eyes on the head sides
        mb.add(nh.uv_ellipsoid((sx * W * 0.62, hy - 0.004, Z + 0.018), (0.018, 0.024, 0.018), 10, 6), EYE)
        # antennae: very long whips, rising forward then curving out and down
        a0 = Vector((sx * 0.018, hy - 0.044, Z + 0.016))
        ctrl = [a0, a0 + Vector((sx * 0.06, -0.18, 0.09)), a0 + Vector((sx * 0.20, -0.48, 0.10)),
                a0 + Vector((sx * 0.36, -0.80, 0.02))]
        pts = curve(ctrl, 8)
        mb.add(nh.tube(pts, taper(len(pts), 0.0055, 0.0015), sides=5), banded(a0, 0.9, 12))
        # forcipules curving in under the head
        f0 = Vector((sx * 0.028, hy + 0.01, Z - 0.026))
        pts = curve([f0, f0 + Vector((sx * 0.03, -0.04, -0.004)), f0 + Vector((sx * 0.004, -0.072, -0.004))], 4)
        mb.add(nh.tube(pts, taper(len(pts), 0.010, 0.003), sides=6), FANG)
    # 15 leg pairs radiating like a fan: front pairs reach forward, hind pairs sweep back
    # and get much longer; each leg arches its knee above the back and ends in a long,
    # curved, many-jointed tarsus touching the ground far out
    for i in range(15):
        t = i / 14
        y = Y0 + 0.025 + t * (BODY_L - 0.05)
        for sx in (-1, 1):
            root = Vector((sx * W * 0.78, y, Z - 0.012))
            if i == 14:
                # last pair: very long, trailing straight back, held just off the ground
                ctrl = [root, root + Vector((sx * 0.05, 0.12, 0.03)), root + Vector((sx * 0.13, 0.45, 0.03)),
                        root + Vector((sx * 0.20, 0.86, -0.06))]
                pts = curve(ctrl, 8)
                mb.add(nh.tube(pts, taper(len(pts), 0.011, 0.0025), sides=6), banded(root, 0.9, 9))
                continue
            phi = math.radians(-46 + 112 * t ** 1.15)
            Lg = 0.38 + 0.46 * t
            out = Vector((sx * math.cos(phi), math.sin(phi), 0))
            knee = root + out * Lg * 0.26 + Vector((0, 0, 0.11 + 0.03 * t))
            mid = root + out * Lg * 0.55 + Vector((0, 0, 0.06))
            ank = root + out * Lg * 0.80 + Vector((0, 0, -Z * 0.45))
            foot = root + out * Lg + Vector((0, 0, -Z + 0.003))
            pts = curve([root, knee, mid, ank, foot], 4)
            mb.add(nh.tube(pts, taper(len(pts), 0.0095, 0.0022), sides=6), banded(root, Lg, 6))

    obj = mb.to_object(NAME, roughness=0.5)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.24, 0.22, 0.14), background=(0.20, 0.28, 0.18),
           views=((35, 35), (0, 80), (-90, 10)))
