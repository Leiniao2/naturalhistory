"""
Procedural Anax imperator (emperor dragonfly, male) in flight, for the map.

One of Europe's largest hawker dragonflies, about 8 cm long with a wingspan of about 10 cm.
Huge blue-green compound eyes meet on top of the head; the thorax is bright apple green;
the long slender abdomen of the male is sky blue with a black line down the back, held
straight (it often droops a little in flight). Four long, clear, finely veined wings with a
yellowish-brown pterostigma near each tip are held out flat, the hindwings broader at the base;
each with a nodus part-way along the leading edge, and an arculus and triangle near the root.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/anax_imperator.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EmperorDragonfly.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

GREEN = (0.35, 0.68, 0.18)
BLUE = (0.20, 0.55, 0.92)
BLACK = (0.04, 0.04, 0.05)
EYE = (0.12, 0.45, 0.50)
MEMBRANE = (0.80, 0.82, 0.78)    # clear, faintly grey (see-through: nh_model.WING_ALPHA)
VEIN = (0.20, 0.18, 0.14)
STIGMA = (0.55, 0.38, 0.12)


def body_col(co, n):
    if co.y < -0.08:
        c = GREEN
        if abs(co.x) > 0.03 and (co.y * 25) % 1.0 < 0.25:
            c = (0.20, 0.30, 0.10)              # dark sutures on the thorax sides
    else:
        c = BLUE
        if abs(co.x) < 0.012 and n.z > 0.3:
            c = BLACK                           # dorsal stripe
        if (co.y * 14.5) % 1.0 < 0.12:
            c = nh.lerp(c, BLACK, 0.7)          # segment rings
    c = nh.lerp(c, ik.darker(c, 0.6), max(0.0, -n.z) * 0.5)
    return nh.lerp(c, (1, 1, 1), max(0.0, n.dot(ik.LIGHT_DIR)) ** 10 * 0.35)


def wing_col(u, v):
    if stigma(u, v):
        return STIGMA
    return nh.lerp(MEMBRANE, (0.85, 0.80, 0.62), (1 - u) * 0.15)


def stigma(u, v):
    return 0.85 < u < 0.92 and v < 0.13  # on the membrane grid's faces and corners


# clear membranes (see-through) under a dense irregular net of fine dark veins
FORE_VEINS = dict(preset="odonata", cross=0.036, max_cross=600)
HIND_VEINS = dict(preset="odonata", n_long=11, cross=0.037, max_cross=600)
# the landmarks of a dragonfly wing, laid by hand over the net in the wing's (u, v): the subcosta
# ending at the nodus, the stout crossvein at the kink of the leading edge part-way out; the
# arculus near the root and, just beyond it, the triangle (discoidal cell) - long along the span
# in the forewing, short and across the chord in the hindwing
FORE_MARKS = [
    [(0.0, 0.10), (0.25, 0.055), (0.47, 0.0)],                      # Sc, to the nodus
    [(0.47, 0.0), (0.47, 0.09), (0.475, 0.18)],                      # nodus
    [(0.17, 0.12), (0.17, 0.27), (0.17, 0.42)],                      # arculus
    [(0.20, 0.40), (0.33, 0.46), (0.21, 0.60), (0.20, 0.40)],        # triangle
]
HIND_MARKS = [
    [(0.0, 0.08), (0.20, 0.050), (0.40, 0.0)],                      # Sc, to the nodus
    [(0.40, 0.0), (0.40, 0.07), (0.405, 0.14)],                      # nodus
    [(0.15, 0.10), (0.15, 0.20), (0.15, 0.30)],                      # arculus
    [(0.17, 0.30), (0.24, 0.33), (0.19, 0.50), (0.17, 0.30)],        # triangle
]


def build():
    mb = nh.MeshBuilder()
    # head (mostly eyes), thorax, long abdomen
    # robust sloping thorax; abdomen swollen at S1-2, pinched at S3, then slender, drooping a little
    mb.add(ik.body([(0, -0.32, 0.0, 0.0, 0.0), (0, -0.30, 0.0, 0.055, 0.055), (0, -0.24, 0.012, 0.078, 0.088),
                    (0, -0.15, 0.002, 0.076, 0.085), (0, -0.09, -0.008, 0.046, 0.044), (0, -0.04, -0.012, 0.034, 0.032),
                    (0, 0.02, -0.014, 0.020, 0.021), (0, 0.10, -0.016, 0.022, 0.022),
                    (0, 0.32, -0.025, 0.023, 0.023), (0, 0.52, -0.045, 0.022, 0.021), (0, 0.59, -0.055, 0.013, 0.013),
                    (0, 0.60, -0.056, 0.0, 0.0)], sides=16, power=2.0), body_col)
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.042, -0.33, 0.03), (0.062, 0.056, 0.058), EYE, (0.6, 0.9, 0.9))
        mb.add(nh.tube([(s * 0.004, 0.595, -0.056), (s * 0.015, 0.645, -0.06)], [0.004, 0.002], sides=4), BLACK)  # appendages
        # in flight the legs are folded up forward under the thorax, a basket for catching prey
        for y, d in ((-0.25, -0.05), (-0.21, -0.03), (-0.17, -0.01)):
            h = Vector((s * 0.03, y, -0.06))
            k = h + Vector((s * 0.035, d - 0.01, -0.02))
            a = k + Vector((-s * 0.01, -0.035, -0.012))
            ik.leg(mb, [h, k, a, a + Vector((0, -0.02, -0.01))], [0.007, 0.006, 0.005, 0.003], BLACK, tarsi=2, claw=False)
    mb.add(nh.uv_ellipsoid((0, -0.355, -0.01), (0.04, 0.02, 0.03), 8, 6), (0.75, 0.80, 0.30))  # pale face
    ik.place_wing(mb, lambda: ik.wing(0.66, ik.ellipse_chord(0.13, offset=0.2, tip_round=0.2, root=0.5), wing_col,
                                      nu=36, nv=8, vein_col=VEIN, vein_w=0.0016, clear=True, solid=stigma,
                                      venation=FORE_VEINS, veins=FORE_MARKS, seed=11),
                  hinge=(0.035, -0.19, 0.05), sweep=-6, lift=4)
    ik.place_wing(mb, lambda: ik.wing(0.64, ik.ellipse_chord(0.17, offset=0.15, tip_round=0.2, root=0.9), wing_col,
                                      nu=36, nv=8, vein_col=VEIN, vein_w=0.0016, clear=True, solid=stigma,
                                      venation=HIND_VEINS, veins=HIND_MARKS, seed=12),
                  hinge=(0.035, -0.11, 0.045), sweep=6, lift=3)
    return ik.flier_finish(mb, "EmperorDragonfly", roughness=0.4)


if __name__ == "__main__":
    nh.run(build, "EmperorDragonfly", **ik.FLIER_VIEWS)
