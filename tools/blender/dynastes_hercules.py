"""
Procedural Dynastes hercules (Hercules beetle, male, rainforests of Central and South
America and the Lesser Antilles) walking, for map colonies.

One of the longest beetles, up to about 17 cm with the horns. The male's glossy black
pronotum sends forward a huge, slightly down-curved thoracic horn, fringed with reddish
hair underneath and with a tooth on each side; a second horn rises from the head and curves
up to meet it, a pincer used to lift and throw rival males. The broad, domed elytra are
olive-yellow scattered with black spots (they darken in humid air); legs long, black,
with hooked claws.
Faces -Y, pivot on the ground (feet at z = 0).

--female: the female (HerculesBeetleFemale.fbx, species.json femaleModel), drawn at the male's
scale beside him: much shorter (about 6-7 cm, no horns at all), a lower, rougher pronotum, and
dull dark brown-black elytra, finely pitted and set with short reddish-brown hairs.

Usage:
  blender --background --python tools/blender/dynastes_hercules.py -- [--female] [--render out.png]

Output: Assets/Resources/Models/Species/HerculesBeetle.fbx (HerculesBeetleFemale.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

BLACK = (0.035, 0.03, 0.028)
OLIVE = (0.62, 0.55, 0.22)
OLIVE_DARK = (0.44, 0.37, 0.12)
SPOT = (0.06, 0.05, 0.03)
HAIR = (0.50, 0.24, 0.10)
BASE = 0.08
HIP = BASE + 0.012
EL0, EL1 = -0.02, 0.50

FEMALE = "--female" in sys.argv
NAME = "HerculesBeetleFemale" if FEMALE else "HerculesBeetle"
FEMALE_SIZE = 0.8                       # her body against his (without his horns)
HEN_DARK = (0.09, 0.06, 0.045)          # her dull brown-black
HEN_HAIR = (0.30, 0.16, 0.08)


def gloss_black(co, n):
    return ik.shade(BLACK, gloss=0.75, under=0.3, power=14, hi_col=(0.7, 0.7, 0.72))(co, n)


def elytra_col(co, n):
    c = nh.lerp(OLIVE, OLIVE_DARK, 0.5 + 0.5 * noise.noise(Vector(co) * 9.0))
    # scattered black spots
    f = noise.noise(Vector((co.x * 40 if co.x > 0 else -co.x * 40, co.y * 40, 3.0)))
    if f > 0.42:
        c = SPOT
    if abs(co.x) < 0.006:
        c = SPOT                                   # the suture
    c = nh.lerp(c, nh.lerp(c, (0, 0, 0), 0.5), max(0.0, -n.z) * 0.5)
    return nh.lerp(c, (1, 1, 0.9), max(0.0, n.dot(ik.LIGHT_DIR)) ** 12 * 0.4)


def rough_col(co, n):
    """The female's dull, pitted, hairy brown-black: dark punctures and reddish hair tufts."""
    v = Vector(co)
    c = nh.lerp(HEN_DARK, HEN_HAIR, max(0.0, noise.noise(v * 40.0)) * 0.9)
    if noise.noise(v * 70.0 + Vector((5, 1, 2))) > 0.35:
        c = (0.03, 0.02, 0.015)                    # pits
    c = nh.lerp(c, nh.lerp(c, (0, 0, 0), 0.5), max(0.0, -n.z) * 0.5)
    return nh.lerp(c, (0.8, 0.7, 0.6), max(0.0, n.dot(ik.LIGHT_DIR)) ** 6 * 0.12)


def build():
    if FEMALE:
        return build_female()
    mb = nh.MeshBuilder()
    # elytra: broad high dome
    mb.add(ik.body([(0, EL0, BASE + 0.07, 0.0, 0.0), (0, EL0 + 0.02, BASE + 0.09, 0.18, 0.10),
                    (0, 0.12, BASE + 0.10, 0.22, 0.14), (0, 0.32, BASE + 0.09, 0.21, 0.13),
                    (0, 0.46, BASE + 0.06, 0.13, 0.08), (0, EL1, BASE + 0.04, 0.0, 0.0)], sides=56, power=2.2, steps=8),
           elytra_col)
    # pronotum: glossy black, rounded, with the great horn
    mb.add(ik.body([(0, -0.20, BASE + 0.07, 0.0, 0.0), (0, -0.18, BASE + 0.08, 0.13, 0.08),
                    (0, -0.09, BASE + 0.10, 0.19, 0.12), (0, 0.0, BASE + 0.09, 0.18, 0.11),
                    (0, 0.03, BASE + 0.08, 0.0, 0.0)], sides=24, power=2.1), gloss_black)
    horn = [Vector(p) for p in ((0, -0.08, BASE + 0.18), (0, -0.24, BASE + 0.23), (0, -0.45, BASE + 0.225),
                                (0, -0.64, BASE + 0.17), (0, -0.76, BASE + 0.11))]
    mb.add(kit.limb(horn, [0.06, 0.04, 0.032, 0.025, 0.0], sides=10), gloss_black)
    # dense reddish-brown hair brush along the underside of the horn (one continuous pad)
    brush = [horn[1].lerp(horn[3], f) + Vector((0, 0, -0.022 - 0.006 * math.sin(f * math.pi))) for f in
             (0.0, 0.25, 0.5, 0.75, 1.0)]
    mb.add(kit.limb(brush, [0.012, 0.022, 0.022, 0.018, 0.0], sides=10), HAIR)
    for s in (-1, 1):  # side teeth of the thoracic horn
        b = horn[2].lerp(horn[3], 0.3)
        mb.add(kit.cone(b, b + Vector((s * 0.04, -0.01, -0.015)), 0.013, sides=4), gloss_black, smooth=False)
    # head and the up-curved cephalic horn
    mb.add(nh.uv_ellipsoid((0, -0.25, BASE + 0.05), (0.075, 0.07, 0.05), 16, 10), gloss_black)
    lower = [Vector(p) for p in ((0, -0.29, BASE + 0.05), (0, -0.42, BASE + 0.05), (0, -0.57, BASE + 0.07),
                                 (0, -0.67, BASE + 0.10), (0, -0.70, BASE + 0.135))]
    mb.add(kit.limb(lower, [0.035, 0.028, 0.022, 0.016, 0.0], sides=8), gloss_black)
    for t in (0.35, 0.6):  # teeth on top of the head horn
        b = lower[1].lerp(lower[3], t) + Vector((0, 0, 0.015))
        mb.add(kit.cone(b, b + Vector((0, -0.005, 0.03)), 0.012, sides=4), gloss_black, smooth=False)
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.065, -0.26, BASE + 0.06), (0.018, 0.02, 0.016))
        ik.antenna(mb, [(s * 0.06, -0.30, BASE + 0.035), (s * 0.10, -0.34, BASE + 0.03), (s * 0.12, -0.35, BASE + 0.04)],
                   0.006, 0.006, (0.25, 0.12, 0.06), segs=5, club=2, club_r=0.013)
    feet = []
    add_legs(mb, feet, BLACK)
    return ik.ground_finish(mb, NAME, HIP, roughness=0.3, feet=feet)


def add_legs(mb, feet, col):
    legs = [(-0.15, (0.24, -0.20, 0.14), (0.32, -0.30), 0),
            (0.03, (0.27, -0.02, 0.13), (0.38, 0.02), 1),
            (0.14, (0.26, 0.22, 0.14), (0.32, 0.46), 2)]
    for s in (-1, 1):
        for y, (kx, ky, kz), (fx, fy), pair in legs:
            hip = Vector((s * 0.08, y, HIP))
            knee = Vector((s * kx, ky, BASE + kz))
            ankle = Vector((s * (fx - 0.03), fy - (0.06 if pair == 0 else -0.04 if pair == 2 else 0.0), 0.03))
            foot = Vector((s * fx, fy, 0.0))
            ik.leg(mb, [hip, knee, ankle, foot], [0.024, 0.02, 0.013, 0.006], col, tarsi=4, spines=2)
            feet.append((pair, foot))


def build_female():
    """No horns: the same broad, domed body, lower in front, dull and hairy; the head a plain
    rounded shield with a tiny bump."""
    mb = nh.MeshBuilder()
    mb.add(ik.body([(0, EL0, BASE + 0.07, 0.0, 0.0), (0, EL0 + 0.02, BASE + 0.09, 0.18, 0.10),
                    (0, 0.12, BASE + 0.10, 0.22, 0.13), (0, 0.32, BASE + 0.09, 0.21, 0.12),
                    (0, 0.46, BASE + 0.06, 0.13, 0.08), (0, EL1, BASE + 0.04, 0.0, 0.0)], sides=28, power=2.2),
           lambda co, n: (0.02, 0.015, 0.01) if abs(co.x) < 0.006 and co.z > BASE + 0.15 else rough_col(co, n))
    mb.add(ik.body([(0, -0.19, BASE + 0.06, 0.0, 0.0), (0, -0.17, BASE + 0.07, 0.13, 0.07),
                    (0, -0.09, BASE + 0.085, 0.18, 0.10), (0, 0.0, BASE + 0.085, 0.18, 0.10),
                    (0, 0.03, BASE + 0.08, 0.0, 0.0)], sides=24, power=2.1), rough_col)
    mb.add(nh.uv_ellipsoid((0, -0.235, BASE + 0.05), (0.07, 0.06, 0.045), 16, 10), rough_col)
    mb.add(nh.uv_ellipsoid((0, -0.255, BASE + 0.085), (0.015, 0.015, 0.012), 8, 6), rough_col)  # the small head tubercle
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.06, -0.245, BASE + 0.055), (0.017, 0.019, 0.015))
        ik.antenna(mb, [(s * 0.055, -0.28, BASE + 0.035), (s * 0.09, -0.32, BASE + 0.03), (s * 0.11, -0.33, BASE + 0.04)],
                   0.006, 0.006, (0.25, 0.12, 0.06), segs=5, club=2, club_r=0.012)
    feet = []
    add_legs(mb, feet, HEN_DARK)
    # smaller all over, in the male's frame (feet stay on z = 0)
    nh.transform(mb.bm, Matrix.Scale(FEMALE_SIZE, 4))
    feet = [(pair, foot * FEMALE_SIZE) for pair, foot in feet]
    return ik.ground_finish(mb, NAME, HIP * FEMALE_SIZE, roughness=0.6, feet=feet)


if __name__ == "__main__":
    nh.run(build, NAME, **ik.GROUND_VIEWS)
