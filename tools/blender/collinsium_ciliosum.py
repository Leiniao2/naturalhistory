"""
Procedural Collinsium ciliosum (early Cambrian luolishaniid lobopodian, Xiaoshiba, Yunnan).

A soft, annulated worm-like body ~8.5 cm long, its back bristling with 72 sharp spines in
transverse rows of up to five per segment (the middle ones longest). Six pairs of long,
slender front legs fringed with fine setae are raised up and forward like a feeding basket;
nine pairs of stout, clawed hind legs grip the seabed. Dark purplish-grey body, amber
spines with pale tips. Swim style: pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/collinsium_ciliosum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Collinsium.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_edi_kit as kit  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.40, 0.32, 0.40)
DARK = (0.24, 0.18, 0.24)
BELLY = (0.62, 0.52, 0.56)
SPINE = (0.80, 0.70, 0.52)
SPINE_TIP = (0.22, 0.16, 0.12)
LEG = (0.56, 0.46, 0.52)
SETA = (0.86, 0.80, 0.76)
CLAW = (0.20, 0.14, 0.10)


# Proportions after the Yang et al. 2015 PNAS reconstruction (fig. 3) and the Commons
# restoration: body diameter ~0.13 of length, 15 leg pairs (6 setose front pairs curling
# down-forward in a feeding basket, 9 slender clawed hind pairs ~1.4x body depth), and up
# to five spines per segment (a long median one up to ~2x body depth mid-body, plus
# shorter dorsolateral and lateral pairs; 72 in all).
Y0, Y1, R = -0.70, 0.70, 0.088


def zline(y):
    # front raised a little (filter-feeding posture), rear on the bottom
    return 0.10 * nh.smoothstep(-0.05, -0.7, y)


def build():
    mb = nh.MeshBuilder()
    pts, radii = [], []
    n = 60
    for i in range(n + 1):
        y = Y0 + (Y1 - Y0) * i / n
        t = i / n
        pts.append((0, y, zline(y)))
        end = min(1.0, t / 0.06) ** 0.5 * min(1.0, (1 - t) / 0.08) ** 0.5
        radii.append(R * (0.96 if i % 4 == 0 else 1.0) * (1 - 0.25 * max(0.0, t - 0.75) / 0.25) * max(end, 0.2))
    radii[0], radii[-1] = R * 0.45, R * 0.25
    mb.add(nh.tube(pts, radii, sides=16, scale_xy=(1.0, 0.95)),
           ec.banded(BODY, DARK, BELLY, Y0, (Y1 - Y0) / 30, amount=0.35))
    # small rounded head with a pair of short antennae
    hy = Y0 - 0.02
    mb.add(nh.uv_ellipsoid((0, hy, zline(hy) - 0.005), (0.045, 0.05, 0.04), segments=14, rings=8), BODY)
    for sd in (-1, 1):
        a0 = Vector((sd * 0.02, hy - 0.03, zline(hy) + 0.015))
        mb.add(nh.tube(kit.curve(a0, a0 + Vector((sd * 0.03, -0.04, 0.03)), a0 + Vector((sd * 0.06, -0.06, 0.02)), 3),
                       [0.007, 0.005, 0.003, 0.0], sides=4), DARK)
    seg = (Y1 - 0.08 - (Y0 + 0.06)) / 15
    # 6 setose front pairs: curl down and forward, a comb of long setae on the hind face
    for i in range(6):
        y = Y0 + 0.08 + i * seg
        z = zline(y)
        for sd in (-1, 1):
            b = Vector((sd * 0.05, y, z - R * 0.6))
            mid = b + Vector((sd * 0.045, -0.07 - 0.005 * i, -0.11))
            tip = b + Vector((sd * 0.04, -0.03, -0.21))
            leg = kit.curve(b, mid, tip, 8)
            mb.add(nh.tube(leg, [0.021, 0.02, 0.018, 0.016, 0.014, 0.012, 0.01, 0.007, 0.0], sides=6), LEG)
            for q in range(1, 8):
                p = leg[q]
                d = (leg[q + 1] - leg[q - 1]).normalized()
                back = Vector((0, 1, 0)) - d * d.y
                back = back.normalized() if back.length > 1e-4 else Vector((0, 1, 0))
                for sx in (-0.4, 0.0, 0.4):
                    sv = (back + Vector((sd * sx, 0, 0))).normalized()
                    mb.add(ec.spike(p, p + sv * 0.07, r=0.003, sides=3), SETA, smooth=False)
    # 9 slender clawed hind pairs, the last ones angled back
    for i in range(6, 15):
        y = Y0 + 0.08 + i * seg
        z = zline(y)
        back = 0.15 + 0.6 * max(0, i - 11) / 3
        for sd in (-1, 1):
            kit.lobopod(mb, (sd * 0.05, y, z - R * 0.6), (sd * 0.25, back, -1), 0.2, 0.022, LEG, claw=CLAW, rings=5)
    # dorsal armour: median + dorsolateral spines on every segment, lateral pairs mid-body (72)
    count = 0
    for i in range(15):
        y = Y0 + 0.08 + i * seg
        z = zline(y)
        t = i / 14
        big = 0.07 + 0.12 * math.sin(math.pi * min(1.0, 0.1 + t * 0.95)) ** 1.5
        spines = [(0.0, 1.0, big)] + [(sd * 0.6, 0.75, big * 0.55) for sd in (-1, 1)]
        if 3 <= i <= 11:
            spines += [(sd * 1.0, 0.1, big * 0.35) for sd in (-1, 1)]
        for ox, oz, ln in spines:
            if count >= 72:
                break
            a = math.atan2(oz, ox) if ox else math.pi / 2
            base = Vector((math.cos(a) * R * 0.85 if ox else 0.0, y, z + math.sin(a) * R * 0.85))
            d = Vector((math.cos(a) * 0.8 if ox else 0.0, 0.25, math.sin(a))).normalized()
            mb.add(ec.spike(base, base + d * ln, r=0.012 if ln > 0.1 else 0.008, sides=6),
                   lambda co, n, b=base, ln=ln: nh.lerp(SPINE, SPINE_TIP, nh.smoothstep(0.4, 1.0, (co - b).length / ln)),
                   smooth=False)
            count += 1
    return ec.centre(mb.to_object("Collinsium", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Collinsium")
