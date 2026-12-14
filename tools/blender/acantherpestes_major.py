"""
Procedural Acantherpestes major (Late Carboniferous of Mazon Creek, Illinois, a giant spiny
euphoberiid millipede up to about 30 cm long) for map colonies (Ground style).

A long, cylindrical millipede of 22 rounded body rings on a gently snaking line: every ring
carries a pair of long spines rising up and outwards, each forking near the tip into two
prongs (the very spiky silhouette of the euphoberiids), with smaller spines lower on the
sides; two pairs of short legs per ring underneath, a rounded head with short, clubbed
antennae and dark eye patches, and a blunt tail ring. Dark brown rings with paler hind
margins and pale spine tips. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/acantherpestes_major.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Acantherpestes.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "Acantherpestes"
RING = (0.24, 0.15, 0.09)
RING_EDGE = (0.50, 0.36, 0.22)
SPINE = (0.30, 0.20, 0.12)
SPINE_TIP = (0.80, 0.68, 0.48)
LEG = (0.46, 0.34, 0.22)
HEAD = (0.20, 0.13, 0.08)
EYE = (0.04, 0.03, 0.03)

N = 22
L = 1.7
R = 0.065
Z = 0.125


def centre(t):
    """Body centre line, t = 0 head .. 1 tail: a gentle S in plan view."""
    y = -L / 2 + t * L
    x = 0.07 * math.sin(t * math.pi * 1.6 + 0.4)
    return Vector((x, y, Z))


def _taper(t):
    return (1.0 - 0.35 * max(0.0, (t - 0.78) / 0.22)) * (0.82 + 0.18 * nh.smoothstep(0.0, 0.12, t))


def build():
    """Euphoberiid build after Hannibal & Feldmann / Burke: a flat-backed, wider-than-deep trunk of
    rings joined by narrower waists; on each metazonite a pair of long, stout lateral spines
    (directed out, a little up, curved back, forked at the tip) and a pair of short simple
    subdorsal spines beside the midline; two pairs of slender legs per ring holding the body clear."""
    mb = nh.MeshBuilder()
    seg = L / (N + 1)
    # trunk: one continuous lofted tube, egg/ellipse sections (1 : 0.78), waisted between rings
    pts, radii = [], []
    steps = N * 8
    for k in range(steps + 1):
        t = (0.5 + N * k / steps) / (N + 1)
        ph = ((t * (N + 1)) - 0.5) % 1.0               # 0 at a ring joint
        waist = 1.0 - 0.16 * math.exp(-((min(ph, 1 - ph)) / 0.12) ** 2)
        pts.append(centre(t))
        radii.append(R * _taper(t) * waist)
    radii[0] *= 0.6
    radii[-1] = R * 0.25

    def trunk_col(co, n):
        best = min(range(N), key=lambda i: (centre((i + 1.0) / (N + 1)) - co).length)
        c = centre((best + 1.0) / (N + 1))
        fwd = (centre(min(1, (best + 1.0) / (N + 1) + 0.01)) - c).normalized()
        d = (co - c).dot(fwd)
        col = RING_EDGE if d > seg * 0.30 else RING
        return nh.lerp(col, LEG, 0.4 * nh.smoothstep(-0.2, -0.8, n.z))
    mb.add(nh.tube(pts, radii, sides=22, scale_xy=(1.0, 0.78)), trunk_col)
    for i in range(N):
        t = (i + 1.0) / (N + 1)
        c = centre(t)
        fwd = (centre(min(1, t + 0.01)) - centre(max(0, t - 0.01))).normalized()
        side = Vector((-fwd.y, fwd.x, 0)).normalized()
        r = R * _taper(t)
        rz = r * 0.78
        # legs: two slender pairs per ring, out and down so the body stands clear of the ground
        for sx in (-1, 1):
            for k in (-0.22, 0.22):
                root = c + side * sx * r * 0.45 + fwd * seg * k + Vector((0, 0, -rz * 0.85))
                knee = root + side * sx * r * 0.8 + Vector((0, 0, rz * 0.05)) + fwd * (seg * 0.1 * sx)
                foot = Vector((knee.x, knee.y, 0.004)) + side * sx * r * 0.35 - fwd * seg * 0.15
                mb.add(nh.tube([root, knee, foot], [0.0085, 0.0065, 0.0035], sides=5), LEG)
        if i < 1:
            continue
        sp = 1.0 if i < N - 2 else 0.6
        mid = c + fwd * seg * 0.12                      # spines on the metazonite (hind half)

        def sc(co, n, b=mid, Ls=0.16):
            return nh.lerp(SPINE, SPINE_TIP, min(1.0, ((co - b).length / Ls) ** 1.6))
        for sx in (-1, 1):
            # long lateral spine: out, ~20 deg up, sweeping back along its length, Y-fork at the tip
            base = mid + side * sx * r * 0.85 + Vector((0, 0, rz * 0.25))
            Ls = 0.19 * sp * _taper(t)
            d0 = (side * sx + Vector((0, 0, 0.38))).normalized()
            p1 = base + d0 * Ls * 0.4
            p2 = p1 + (d0 + fwd * 0.30).normalized() * Ls * 0.35
            mb.add(nh.tube([base - d0 * 0.012, p1, p2], [0.017 * sp, 0.011 * sp, 0.0075 * sp], sides=6), sc)
            dt = (d0 + fwd * 0.55).normalized()
            for prong in (-1, 1):
                pd = (dt + fwd * 0.42 * prong + Vector((0, 0, 0.12))).normalized()
                mb.add(nh.tube([p2, p2 + pd * Ls * 0.36], [0.0065 * sp, 0.0], sides=5), sc)
            # short simple subdorsal spine beside the midline
            b2 = mid + side * sx * r * 0.32 + Vector((0, 0, rz * 0.9))
            d2 = (Vector((0, 0, 1.0)) + side * sx * 0.35 + fwd * 0.35).normalized()
            mb.add(nh.tube([b2 - d2 * 0.006, b2 + d2 * 0.04 * sp], [0.008, 0.0], sides=5), SPINE)

    # head
    h = centre(0.0) + Vector((0, 0.03, -0.01))
    mb.add(nh.uv_ellipsoid(tuple(h), (R * 0.78, seg * 0.8, R * 0.62), 14, 10), HEAD)
    for sx in (-1, 1):
        mb.add(nh.ellipsoid(tuple(h + Vector((sx * R * 0.55, -seg * 0.25, R * 0.25))), (0.014, 0.018, 0.012), 1), EYE)
        a0 = h + Vector((sx * R * 0.35, -seg * 0.6, R * 0.1))
        pts = [a0, a0 + Vector((sx * 0.04, -0.06, 0.03)), a0 + Vector((sx * 0.09, -0.11, 0.02))]
        mb.add(nh.tube(pts, [0.008, 0.007, 0.006], sides=5), LEG)
        mb.add(nh.ellipsoid(tuple(pts[-1]), (0.011, 0.011, 0.011), 1), LEG)

    obj = mb.to_object(NAME, roughness=0.5)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.24, 0.22, 0.14), background=(0.20, 0.28, 0.18),
           views=((35, 30), (0, 75), (-90, 10)))
