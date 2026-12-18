"""
Procedural Caihong juji (Late Jurassic Tiaojishan Formation paravian, Hebei, about 161 million
years old) gliding, for map colonies.

A crow-sized feathered dinosaur, a close relative of Anchiornis, with a long low snout, a bony
crest over each eye (the lacrimal crests) and a long tail fringed with feathers along its whole
length. Its name means "rainbow with the big crest": its head, neck and chest feathers keep
flat, pancake-shaped melanosomes like those of hummingbirds, so they shimmered with iridescent
colour, while the body, wings and tail were dark. Here: iridescent emerald head and crests, a
magenta-violet throat and chest, a blue sheen down the nape onto the upper back, and a black body,
wings (their bases glossed blue-green) and tail. Built with nh_jur_flyer, gliding with arms and
legs spread like anchiornis_huxleyi.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/caihong_juji.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Caihong.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402

import nh_co_birds_kit as co  # noqa: E402
import nh_jur_flyer as fl  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_model as nh  # noqa: E402

GREEN = (0.12, 0.70, 0.30)
GREEN_BLUE = (0.05, 0.42, 0.50)
MAGENTA = (0.68, 0.10, 0.58)
VIOLET = (0.32, 0.10, 0.58)
BLUE = (0.10, 0.22, 0.72)
BLACK = (0.04, 0.04, 0.06)
GLOSS = (0.10, 0.12, 0.22)
SNOUT = (0.50, 0.40, 0.32)


def body_paint(co_, n):
    p, nn = Vector(co_), Vector(n)
    y = p.y
    under = nh.smoothstep(0.1, -0.5, nn.z)
    if abs(p.x) > 0.05:
        return nh.lerp(BLACK, GLOSS, 0.4)               # arms and legs: dark feathers
    if y < -0.335:
        return SNOUT                                    # the bare tip of the snout
    if y < -0.245:
        # head: shimmering emerald, a little bluer turned away from the light
        return co.shimmer(GREEN, GREEN_BLUE, co_, n, amount=0.8, grain=0.2, freq=90)
    if y < -0.12:
        # neck: magenta-violet throat below, the green running down into blue above
        top = co.shimmer(nh.lerp(GREEN, BLUE, nh.smoothstep(-0.24, -0.15, y)), VIOLET, co_, n, amount=0.6, grain=0.15)
        return nh.lerp(top, co.shimmer(MAGENTA, VIOLET, co_, n, amount=0.7, grain=0.15), under)
    if y < 0.02:
        # chest magenta fading to black below; upper back blue fading to black
        bot = nh.lerp(co.shimmer(MAGENTA, VIOLET, co_, n, amount=0.7, grain=0.15), BLACK, nh.smoothstep(-0.07, 0.0, y))
        top = nh.lerp(co.shimmer(BLUE, VIOLET, co_, n, amount=0.6, grain=0.15), BLACK, nh.smoothstep(-0.06, 0.02, y))
        return nh.lerp(top, bot, under)
    return nh.lerp(BLACK, GLOSS, 0.5 * max(0.0, noise.noise(p * 50)))


TRAIL = [(0.0, 0.03), (0.12, 0.08), (0.3, 0.1), (0.45, 0.07), (0.54, 0.0)]


def trail_y(x):
    for (x0, y0), (x1, y1) in zip(TRAIL, TRAIL[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return TRAIL[-1][1]


def wing_color(co_, n):
    """Black wings, their coverts near the body glossed blue-green; feather rows in the gloss."""
    x = abs(co_.x)
    if co_.y > 0.09 and x < 0.3:                        # hind (leg) wing
        return nh.lerp(BLACK, GLOSS, 0.4)
    col = BLACK
    cov = (1 - nh.smoothstep(0.12, 0.3, x)) * (1 - nh.smoothstep(-0.05, 0.0, co_.y - (-0.09 + 0.6 * (trail_y(x) + 0.08) * 0.5)))
    col = nh.lerp(col, nh.lerp(GREEN_BLUE, BLUE, 0.5), 0.55 * cov)
    if math.sin(x * 110.0) > 0.85:
        col = nh.lerp(col, GLOSS, 0.6)
    return col


def tail_color(co_, n):
    return nh.lerp(BLACK, GLOSS, 0.5 if math.sin(co_.y * 90) > 0.6 else 0.1)


def extras(spine):
    fused, crisp = [], []
    # feathered tail: a long frond fringing the tail along its length, widest past the middle
    outline = [(0.0, 0.06, 0.0), (0.035, 0.1, 0.0), (0.06, 0.22, 0.0), (0.07, 0.38, 0.0), (0.05, 0.47, 0.0),
               (0.0, 0.5, 0.0), (-0.05, 0.47, 0.0), (-0.07, 0.38, 0.0), (-0.06, 0.22, 0.0), (-0.035, 0.1, 0.0)]
    crisp.append((nh.flat_panel(outline, thickness=0.004), tail_color))
    # the lacrimal crests: a low bony ridge over each eye, feathered emerald
    for sx in (-1, 1):
        crisp.append((kit.blade([(-0.235, 0.05), (-0.26, 0.068), (-0.29, 0.062), (-0.305, 0.048)], 0.006, x=sx * 0.018),
                      GREEN))
    # small teeth along the jaw
    for sx in (-1, 1):
        for k in range(5):
            y = -0.3 - 0.008 * k
            crisp.append((kit.cone((sx * 0.009, y, 0.026), (sx * 0.009, y - 0.002, 0.018), 0.0025), (0.92, 0.90, 0.82)))
    return fused, crisp


SPEC = fl.Spec(
    name="Caihong",
    rows=[(0, 0.46, 0.0, 0, 0), (0, 0.34, 0.0, 0.009, 0.009), (0, 0.12, 0.0, 0.024, 0.024),
          (0, 0.02, 0.0, 0.048, 0.048), (0, -0.08, 0.008, 0.046, 0.046), (0, -0.15, 0.025, 0.027, 0.029),
          (0, -0.2, 0.038, 0.029, 0.031), (0, -0.25, 0.042, 0.028, 0.028), (0, -0.3, 0.034, 0.017, 0.016),
          (0, -0.345, 0.027, 0, 0)],
    paint=body_paint,
    wing=[(0.03, -0.08), (0.18, -0.1), (0.3, -0.1), (0.5, -0.06), (0.54, 0.0), (0.45, 0.07), (0.3, 0.1), (0.12, 0.08),
          (0.03, 0.03)],
    wing_color=wing_color,
    hind_wing=[(0.03, 0.05), (0.11, 0.1), (0.17, 0.16), (0.2, 0.23), (0.14, 0.26), (0.07, 0.2), (0.02, 0.11)],
    arm=[(0.02, -0.07, 0.0), (0.18, -0.095, 0.0), (0.3, -0.1, 0.0)], arm_r=[0.016, 0.01, 0.007],
    legs=[(0.03, 0.04, -0.01), (0.1, 0.12, -0.02), (0.15, 0.2, -0.02)], leg_r=[0.016, 0.009, 0.006],
    eye=(0.022, -0.265, 0.048), eye_r=0.009, eye_color=(0.55, 0.30, 0.08),
    extras=extras,
)

if __name__ == "__main__":
    nh.run(lambda: fl.build(SPEC), "Caihong", **fl.PREVIEW)
