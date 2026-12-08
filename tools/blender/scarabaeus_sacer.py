"""
Procedural Scarabaeus sacer (sacred scarab, a dung beetle of the Mediterranean and North
Africa) walking, for map colonies.

A broad, flattened, matt black beetle 2-4 cm long: a half-moon head whose front edge is a
rake of six blunt teeth (for shaping dung), a wide rounded pronotum, short smooth elytra with
faint grooves, and heavy front legs whose tibiae carry four strong outer teeth for digging;
the middle and hind legs are long and slender (the hind pair push the dung ball). Elbowed
antennae end in a small lamellate club, tucked under the head.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/scarabaeus_sacer.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SacredScarab.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

BLACK = (0.045, 0.042, 0.040)
SHEEN = (0.42, 0.42, 0.45)
GROOVE = (0.02, 0.02, 0.02)
LEG = (0.06, 0.055, 0.05)
HAIR = (0.30, 0.18, 0.10)          # reddish fringe of hairs on the legs
BASE = 0.07
HIP = BASE + 0.012


def black(co, n):
    return ik.shade(BLACK, gloss=0.35, under=0.4, power=6, hi_col=SHEEN)(co, n)


def elytra_col(co, n):
    c = black(co, n)
    u = abs(co.x) / 0.26
    g = math.cos(u * 7 * math.pi) ** 16 if u < 0.9 else 0.0
    return nh.lerp(c, GROOVE, 0.6 * g)


def build():
    mb = nh.MeshBuilder()
    # elytra: a broad, low dome, rounded behind
    mb.add(ik.body([(0, 0.02, BASE + 0.05, 0.0, 0.0), (0, 0.04, BASE + 0.07, 0.20, 0.09),
                    (0, 0.16, BASE + 0.08, 0.26, 0.11), (0, 0.32, BASE + 0.07, 0.25, 0.10),
                    (0, 0.44, BASE + 0.05, 0.17, 0.07), (0, 0.49, BASE + 0.035, 0.0, 0.0)], sides=28, power=2.2),
           elytra_col)
    mb.add(nh.tube([(0, 0.05, BASE + 0.155), (0, 0.16, BASE + 0.188), (0, 0.32, BASE + 0.168), (0, 0.44, BASE + 0.118)],
                   [0.005] * 4, sides=4), GROOVE)  # suture
    # pronotum: wide, rounded at the sides
    mb.add(ik.body([(0, -0.24, BASE + 0.05, 0.0, 0.0), (0, -0.22, BASE + 0.06, 0.20, 0.07),
                    (0, -0.12, BASE + 0.075, 0.27, 0.10), (0, -0.02, BASE + 0.075, 0.25, 0.10),
                    (0, 0.03, BASE + 0.065, 0.0, 0.0)], sides=26, power=2.3), black)
    # head: a flat half-moon shovel with six teeth on the front edge
    mb.add(nh.uv_ellipsoid((0, -0.31, BASE + 0.045), (0.20, 0.11, 0.035), 22, 10), black)
    for k in range(6):
        a = math.radians(-62 + k * 24.8)
        base = Vector((math.sin(a) * 0.19, -0.31 - math.cos(a) * 0.10, BASE + 0.04))
        tip = base + Vector((math.sin(a) * 0.05, -math.cos(a) * 0.05, -0.005))
        mb.add(kit.cone(base, tip, 0.022, sides=5), black, smooth=False)
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.17, -0.25, BASE + 0.035), (0.03, 0.03, 0.022))
        # lamellate antennal club peeking out at the sides of the head
        ik.antenna(mb, [(s * 0.15, -0.30, BASE + 0.02), (s * 0.21, -0.33, BASE + 0.015), (s * 0.25, -0.33, BASE + 0.02)],
                   0.008, 0.007, (0.25, 0.16, 0.10), segs=5, club=2, club_r=0.017)
    # legs: front pair digging (toothed tibiae), mid and hind long and slender
    feet = []
    for s in (-1, 1):
        # front: short femur, flat tibia with four outer teeth reaching forward
        hip = Vector((s * 0.10, -0.15, HIP))
        knee = Vector((s * 0.26, -0.20, BASE + 0.04))
        ankle = Vector((s * 0.33, -0.36, 0.012))
        mb.add(nh.tube([hip, knee], [0.026, 0.03], sides=7), black)
        mb.add(nh.tube([knee, knee.lerp(ankle, 0.5), ankle], [0.028, 0.032, 0.026], sides=7, scale_xy=(1.4, 0.6)), black)
        for k in range(4):
            b = knee.lerp(ankle, 0.35 + k * 0.2)
            mb.add(kit.cone(b, b + Vector((s * 0.05, -0.015, 0.0)), 0.014, sides=4), black, smooth=False)
        feet.append((0, ankle))
        # middle: long, angled back
        hip = Vector((s * 0.10, 0.03, HIP))
        knee = Vector((s * 0.30, 0.02, BASE + 0.09))
        ankle = Vector((s * 0.40, 0.08, 0.02))
        foot = Vector((s * 0.45, 0.15, 0.0))
        ik.leg(mb, [hip, knee, ankle, foot], [0.022, 0.018, 0.012, 0.006], LEG, tarsi=4, spines=3)
        feet.append((1, foot))
        # hind: longest, curved tibiae reaching back
        hip = Vector((s * 0.09, 0.14, HIP))
        knee = Vector((s * 0.30, 0.20, BASE + 0.10))
        ankle = Vector((s * 0.34, 0.42, 0.02))
        foot = Vector((s * 0.33, 0.52, 0.0))
        ik.leg(mb, [hip, knee, ankle, foot], [0.022, 0.018, 0.012, 0.006], LEG, tarsi=4, spines=3)
        feet.append((2, foot))
        for t in (0.3, 0.6):  # reddish hair fringe on the hind tibia
            p = knee.lerp(ankle, t)
            mb.add(nh.uv_ellipsoid(p + Vector((-s * 0.01, 0, -0.012)), (0.012, 0.035, 0.008), 6, 4), HAIR)
    return ik.ground_finish(mb, "SacredScarab", HIP, roughness=0.6, feet=feet)


if __name__ == "__main__":
    nh.run(build, "SacredScarab", **ik.GROUND_VIEWS)
