"""
Procedural Lucanus cervus (European stag beetle, male) walking, for map colonies.

Europe's largest beetle, males up to about 8 cm with their mandibles. A broad, flat,
dark brown-black head wider than the pronotum carries the famous "antlers": huge chestnut-
red mandibles, curving in toward each other, each with a tooth near the middle and a forked
tip. The pronotum is black and rounded; the glossy elytra are chestnut brown. Elbowed
antennae end in a comb-like club. Long black legs with spined tibiae.
Faces -Y, pivot on the ground (feet at z = 0).

--female: the female (StagBeetleFemale.fbx, species.json femaleModel), drawn at the male's scale
beside him: smaller (about 4 cm), with a narrow head no wider than the pronotum, short, stout,
ordinary black-brown mandibles, and darker, blacker elytra.

Usage:
  blender --background --python tools/blender/lucanus_cervus.py -- [--female] [--render out.png]

Output: Assets/Resources/Models/Species/StagBeetle.fbx (StagBeetleFemale.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

BLACK = (0.05, 0.035, 0.03)
CHESTNUT = (0.26, 0.075, 0.05)     # dark chestnut-maroon elytra (photos)
MANDIBLE = (0.34, 0.10, 0.05)
LEG = (0.06, 0.04, 0.035)
BASE = 0.07
HIP = BASE + 0.012

FEMALE = "--female" in sys.argv
NAME = "StagBeetleFemale" if FEMALE else "StagBeetle"
FEMALE_SIZE = 0.8                      # her body against his (without his mandibles)
CHESTNUT_F = (0.065, 0.032, 0.022)     # her elytra: dark brown-black
MANDIBLE_F = (0.10, 0.05, 0.03)


def build():
    mb = nh.MeshBuilder()
    el = ik.shade(CHESTNUT_F if FEMALE else CHESTNUT, gloss=0.6, under=0.4, power=12,
                  hi_col=(0.40, 0.33, 0.30) if FEMALE else (0.85, 0.55, 0.40))  # her gloss not chestnut
    blk = ik.shade(BLACK, gloss=0.5, under=0.3, power=10)
    # elytra: long, parallel-sided, flattish
    # square shoulders, parallel sides, rounded tip (dorsal photos)
    mb.add(ik.body([(0, 0.0, BASE + 0.06, 0.0, 0.0), (0, 0.005, BASE + 0.065, 0.12, 0.06),
                    (0, 0.03, BASE + 0.075, 0.165, 0.075), (0, 0.15, BASE + 0.08, 0.17, 0.085),
                    (0, 0.30, BASE + 0.078, 0.165, 0.082), (0, 0.42, BASE + 0.065, 0.13, 0.065),
                    (0, 0.49, BASE + 0.05, 0.07, 0.045), (0, 0.515, BASE + 0.04, 0.0, 0.0)], sides=36, power=2.6, steps=5),
           lambda co, n: (0.08, 0.03, 0.02) if abs(co.x) < 0.005 and co.z > BASE + 0.1 else el(co, n))
    # pronotum
    mb.add(ik.body([(0, -0.14, BASE + 0.06, 0.0, 0.0), (0, -0.13, BASE + 0.065, 0.13, 0.06),
                    (0, -0.06, BASE + 0.07, 0.16, 0.075), (0, 0.01, BASE + 0.065, 0.14, 0.065),
                    (0, 0.03, BASE + 0.06, 0.0, 0.0)], sides=32, power=2.6, steps=5), blk)
    if FEMALE:
        # her head: small and rounded, narrower than the pronotum, with short stout jaws
        mb.add(ik.body([(0, -0.26, BASE + 0.05, 0.0, 0.0), (0, -0.25, BASE + 0.055, 0.10, 0.04),
                        (0, -0.20, BASE + 0.06, 0.12, 0.05), (0, -0.15, BASE + 0.06, 0.11, 0.045),
                        (0, -0.13, BASE + 0.055, 0.0, 0.0)], sides=22, power=2.6), blk)
        mand = ik.shade(MANDIBLE_F, gloss=0.5, under=0.3, power=10)
        for s in (-1, 1):
            pts = [Vector((s * 0.05, -0.25, BASE + 0.045)), Vector((s * 0.065, -0.30, BASE + 0.045)),
                   Vector((s * 0.035, -0.335, BASE + 0.045))]
            mb.add(kit.limb(pts, [0.022, 0.016, 0.006], sides=7), mand)
            ik.compound_eye(mb, (s * 0.11, -0.23, BASE + 0.06), (0.016, 0.018, 0.015))
            a0 = Vector((s * 0.09, -0.25, BASE + 0.06))
            el_ = a0 + Vector((s * 0.05, -0.06, 0.02))
            ik.antenna(mb, [a0, a0.lerp(el_, 0.5), el_], 0.006, 0.006, LEG, segs=3)
            ik.antenna(mb, [el_, el_ + Vector((s * 0.025, -0.025, 0.0)), el_ + Vector((s * 0.05, -0.04, 0.0))], 0.005, 0.005,
                       (0.12, 0.06, 0.03), segs=6, club=4, club_r=0.01)
    else:
        # head: broad, flat, wider than the pronotum, with raised side keels
        mb.add(ik.body([(0, -0.31, BASE + 0.05, 0.0, 0.0), (0, -0.30, BASE + 0.055, 0.15, 0.04),
                        (0, -0.23, BASE + 0.06, 0.19, 0.05), (0, -0.16, BASE + 0.06, 0.15, 0.045),
                        (0, -0.13, BASE + 0.055, 0.0, 0.0)], sides=30, power=2.8, steps=5), blk)
    mand = ik.shade(MANDIBLE, gloss=0.6, under=0.3, power=12, hi_col=(0.95, 0.65, 0.5))
    for s in (-1, 1) if not FEMALE else ():
        # mandible: out, forward, then curving in, with a mid tooth and a forked tip
        pts = [Vector((s * 0.09, -0.30, BASE + 0.05)), Vector((s * 0.15, -0.40, BASE + 0.07)),
               Vector((s * 0.15, -0.52, BASE + 0.10)), Vector((s * 0.10, -0.62, BASE + 0.12)),
               Vector((s * 0.04, -0.67, BASE + 0.13))]
        mb.add(kit.limb(pts, [0.035, 0.03, 0.025, 0.018, 0.008], sides=12), mand)
        t = pts[2] + Vector((-s * 0.015, 0.0, 0.0))
        mb.add(kit.cone(t, t + Vector((-s * 0.06, -0.01, 0.01)), 0.014, sides=5), mand, smooth=False)
        f = pts[3]
        mb.add(kit.cone(f, f + Vector((-s * 0.02, -0.06, 0.035)), 0.012, sides=5), mand, smooth=False)
        ik.compound_eye(mb, (s * 0.175, -0.27, BASE + 0.06), (0.02, 0.022, 0.018))
        # elbowed antenna with a comb club
        a0 = Vector((s * 0.14, -0.30, BASE + 0.06))
        el_ = a0 + Vector((s * 0.06, -0.07, 0.02))
        ik.antenna(mb, [a0, a0.lerp(el_, 0.5), el_], 0.007, 0.007, LEG, segs=3)
        ik.antenna(mb, [el_, el_ + Vector((s * 0.03, -0.03, 0.0)), el_ + Vector((s * 0.06, -0.05, 0.0))], 0.006, 0.006,
                   (0.18, 0.08, 0.04), segs=6, club=4, club_r=0.012)
    feet = []
    legs = [(-0.10, (0.24, -0.16, 0.12), (0.34, -0.30), 0),
            (0.04, (0.26, 0.02, 0.12), (0.38, 0.04), 1),
            (0.13, (0.25, 0.22, 0.13), (0.30, 0.48), 2)]
    for s in (-1, 1):
        for y, (kx, ky, kz), (fx, fy), pair in legs:
            hip = Vector((s * 0.07, y, HIP))
            knee = Vector((s * kx, ky, BASE + kz))
            ankle = Vector((s * (fx - 0.025), fy - (0.05 if pair == 0 else -0.05 if pair == 2 else 0.0), 0.025))
            foot = Vector((s * fx, fy, 0.0))
            ik.leg(mb, [hip, knee, ankle, foot], [0.02, 0.017, 0.011, 0.005], LEG, tarsi=4, spines=3, sides=8)
            feet.append((pair, foot))
    if FEMALE:  # smaller all over, in the male's frame (feet stay on z = 0)
        nh.transform(mb.bm, Matrix.Scale(FEMALE_SIZE, 4))
        feet = [(pair, foot * FEMALE_SIZE) for pair, foot in feet]
        return ik.ground_finish(mb, NAME, HIP * FEMALE_SIZE, roughness=0.35, feet=feet)
    return ik.ground_finish(mb, NAME, HIP, roughness=0.35, feet=feet)


if __name__ == "__main__":
    nh.run(build, NAME, **ik.GROUND_VIEWS)
