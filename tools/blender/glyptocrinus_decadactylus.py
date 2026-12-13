"""
Procedural Glyptocrinus decadactylus (Late Ordovician camerate crinoid, Cincinnati region)
for map colonies (Fixed style).

A sea lily on a long, round stem: a rigid, cone-shaped cup of thick, star-ridged plates
and ten arms (two from each of the five rays, hence the name) that branch again as they
rise into a feathery feeding fan. Pale grey-violet. Built with nh_ord_echino.crinoid.
Pivot on the sea floor (z = 0), facing -Y.

Usage:
  blender --background --python tools/blender/glyptocrinus_decadactylus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GlyptocrinusDecadactylus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_echino as ec  # noqa: E402

from mathutils import Vector  # noqa: E402
import math  # noqa: E402

NAME = "GlyptocrinusDecadactylus"
BODY = (0.66, 0.62, 0.68)
DARK = (0.40, 0.36, 0.44)
RIDGE = (0.80, 0.77, 0.82)
ARM = (0.74, 0.70, 0.78)

STEM_H = 1.25
STEM_R = 0.028
CUP_H = 0.30
CUP_R = 0.165
ARM_LEN = 0.80


def _stem_col(co, n):
    k = 0.5 + 0.5 * math.sin(co.z * 190.0)
    return nh.lerp(BODY, DARK, 0.5 * nh.smoothstep(0.7, 1.0, k))


def _cup_col(base_z):
    def fn(co, n):
        a = math.atan2(co.y, co.x)
        h = (co.z - base_z) / CUP_H
        # plate circlets (horizontal sutures) and stellate ridges radiating along the 5 rays
        ring = 0.5 + 0.5 * math.cos(h * math.tau * 3.0)
        ray = abs(math.cos(a * 5 / 2.0))
        star = abs(math.cos(a * 15 / 2.0 + h * 2.0))
        c = nh.lerp(BODY, DARK, 0.45 * nh.smoothstep(0.85, 1.0, ring))
        c = nh.lerp(c, RIDGE, 0.55 * nh.smoothstep(0.9, 1.0, ray) + 0.25 * nh.smoothstep(0.92, 1.0, star))
        return c
    return fn


def _arm(mb, p, out, tang, length, r0, level, sg):
    """A slender pinnulate arm: outward then up, tips curling slightly inward; forks once
    (level 0) just above the cup rim: the rays branch twice on the calyx, so 20 free arms
    leave it in ten pairs (Ordovician Atlas, Glyptocrinus)."""
    steps = 2 if level == 0 else 11
    span = length * (0.12 if level == 0 else 0.88)
    apts = [p.copy()]
    q = p.copy()
    t0 = 0.0 if level == 0 else 0.12
    for i in range(steps):
        t = t0 + (i + 1) / steps * (span / length)
        d = (out * (0.55 - 0.7 * t) + Vector((0, 0, 1.0))).normalized()
        q = q + d * (span / steps)
        apts.append(q.copy())
    r1 = r0 * (0.8 if level == 0 else 0.0)
    rr = [r0 + (r1 - r0) * i / steps for i in range(steps + 1)]
    mb.add(nh.tube(apts, rr, sides=6), ARM)
    # pinnules: dense alternating side branches -> feathery arms
    for i in range(steps):
        dd = (apts[i + 1] - apts[i]).normalized()
        for j, half in enumerate((0.17, 0.5, 0.83)):
            b = apts[i].lerp(apts[i + 1], half)
            side = tang if (i * 3 + j) % 2 else -tang
            lt = t0 + (i + half) / steps * (span / length)
            tip = b + (side * 0.85 + dd * 0.8 + out * 0.2).normalized() * length * 0.12 * (1 - 0.55 * lt)
            mb.add(nh.tube([b, tip], [0.0065, 0.0], sides=3), ARM, smooth=False)
    if level == 0:
        for s2 in (-1, 1):
            o2 = (out + tang * s2 * 0.12).normalized()
            t2 = Vector((-o2.y, o2.x, 0))
            _arm(mb, apts[-1], o2, t2, length, r1, 1, sg)


def build():
    mb = nh.MeshBuilder()
    # holdfast: root-like radix branches
    for k in range(5):
        a = k / 5 * math.tau + 0.3
        mb.add(nh.tube([(0, 0, 0.03), (math.cos(a) * 0.12, math.sin(a) * 0.12, 0.02),
                        (math.cos(a + 0.3) * 0.22, math.sin(a + 0.3) * 0.22, 0.01)],
                       [0.03, 0.018, 0.0], sides=5), DARK)
    # round stem of disc-like columnals, gentle sway
    n = 18
    pts = [Vector((0.05 * math.sin(t * 2.2) * t, 0.0, 0.02 + STEM_H * t)) for t in [i / n for i in range(n + 1)]]
    mb.add(nh.tube(pts, [STEM_R * (1.15 - 0.25 * i / n) for i in range(n + 1)], sides=8), _stem_col)
    top = pts[-1]
    # calyx: obconical cup, a little convex, higher than wide
    rings = 8
    cpts, crad = [], []
    for i in range(rings + 1):
        h = i / rings
        cpts.append(top + Vector((0, 0, CUP_H * h)))
        crad.append(STEM_R * 1.1 + (CUP_R - STEM_R * 1.1) * (h ** 0.8))
    mb.add(nh.tube(cpts, crad, sides=20, cap_end=False), _cup_col(top.z))
    rim = top + Vector((0, 0, CUP_H))
    # five ray ridges up the cup (fixed brachials)
    for k in range(5):
        a = k / 5 * math.tau + math.pi / 2
        d = Vector((math.cos(a), math.sin(a), 0))
        rp = [top + Vector((0, 0, CUP_H * h)) + d * (crad[int(h * rings)] * 0.98) for h in (0.15, 0.5, 0.85, 1.0)]
        mb.add(nh.tube(rp, [0.010, 0.014, 0.016, 0.016], sides=5), RIDGE)
    # tegmen: low plated dome
    mb.add(nh.ellipsoid(tuple(rim), (CUP_R * 0.98, CUP_R * 0.98, CUP_H * 0.22), subdivisions=2), BODY)
    # ten arms: each ray forks once at the rim; long, slender, pinnulate, curving up into a crown
    for k in range(5):
        a0 = k / 5 * math.tau + math.pi / 2
        for sg in (-1, 1):
            a = a0 + sg * 0.21
            out = Vector((math.cos(a), math.sin(a), 0))
            p = rim + out * CUP_R * 0.92
            tang = Vector((-out.y, out.x, 0))
            _arm(mb, p, out, tang, ARM_LEN, 0.03, 0, sg)
    return ec._finish(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **ec.VIEWS)
