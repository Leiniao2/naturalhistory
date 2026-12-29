"""
Procedural Titanophoneus potens (Middle Permian anteosaurid dinocephalian) for map colonies.

The "titanic murderer" from the Isheevo locality (Tatarstan, Russia), a smaller, lighter
relative of Anteosaurus: a long, deep skull (adult ~50 cm) with a concave snout profile rising
to an upturned premaxilla, big interlocking incisors and long canines, a thickened
(pachyostotic) skull roof with low bosses over and behind the eyes, a small rounded jugal
swelling (not the great lateral boss of Anteosaurus) and a boss on the angle of the lower jaw.
The body is longer-legged and slimmer-chested than in Anteosaurus, with a long tail (~0.4 of
the length) drooping towards the ground.
Built on anteosaurus_magnificus.py (imported, not changed): its skull lofts, teeth, sculpt,
paint and details are reused; the torso, bosses, limbs and colours are replaced here.
Painted dull olive-brown with darker blotches over the back, paler underneath.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/titanophoneus_potens.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Titanophoneus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import anteosaurus_magnificus as base  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "Titanophoneus"
base.NAME = NAME

base.BACK = (0.27, 0.23, 0.15)      # dull olive-brown
base.FLANK = (0.50, 0.44, 0.31)
base.BELLY = (0.80, 0.75, 0.62)
base.BLOTCH = (0.16, 0.13, 0.09)
base.LEG = (0.40, 0.34, 0.24)
base.BOSS = (0.58, 0.54, 0.46)

P, R, oriented, tail_x = base.P, base.R, base.oriented, base.tail_x

def tail_sway(y):
    """Sideways swing of the relaxed tail (stronger than the Anteosaurus tail_x)."""
    s = max(0.0, (y - 0.40) / 1.27)
    return 0.20 * s * s


# slimmer chest and barrel than Anteosaurus, shoulders still high; long drooping tail
base.TORSO = [
    ((0.0, -0.70, 0.680), 0.120, 0.130),
    ((0.0, -0.60, 0.660), 0.172, 0.180),
    ((0.0, -0.45, 0.620), 0.222, 0.228),
    ((0.0, -0.26, 0.590), 0.235, 0.230),
    ((0.0, -0.06, 0.580), 0.232, 0.215),
    ((0.0, 0.14, 0.575), 0.212, 0.192),
    ((0.0, 0.30, 0.568), 0.175, 0.162),
    # the tail sags in a curve (steeper near the root, flattening out) and its last third rests on
    # the ground, swinging a little to the side
    ((tail_sway(0.45), 0.45, 0.520), 0.122, 0.118),
    ((tail_sway(0.62), 0.62, 0.430), 0.080, 0.080),
    ((tail_sway(0.82), 0.82, 0.315), 0.054, 0.054),
    ((tail_sway(1.02), 1.01, 0.210), 0.039, 0.039),
    ((tail_sway(1.22), 1.20, 0.125), 0.028, 0.028),
    ((tail_sway(1.42), 1.39, 0.068), 0.020, 0.020),
    ((tail_sway(1.60), 1.56, 0.040), 0.010, 0.010),
    ((tail_sway(1.67), 1.63, 0.034), 0.0, 0.0),
]

# pachyostotic skull roof: lower, flatter bosses than in Anteosaurus
base.BOSSES = []
for _sx in (1, -1):
    base.BOSSES += [
        (P(_sx * 0.078, -0.825, 0.800), R((0.050, 0.074, 0.026))),   # above the eye
        (P(_sx * 0.115, -0.765, 0.786), R((0.038, 0.046, 0.036))),   # postorbital
        (P(_sx * 0.036, -0.935, 0.742), R((0.026, 0.050, 0.012))),   # nasal / prefrontal
    ]


def jugal_boss(sx):
    """Only a small rounded swelling of the cheek below the eye, plus the angular boss on the
    lower jaw behind it (Wikipedia: 'an angular boss')."""
    return [oriented(P(sx * 0.118, -0.815, 0.640), R((0.040, 0.060, 0.040))),
            oriented(P(sx * 0.112, -0.720, 0.530), R((0.032, 0.060, 0.040)))]


def boss_weight(co):
    w = 0.0
    for c, r in base.BOSSES:
        d = sum(((co[i] - c[i]) / r[i]) ** 2 for i in range(3)) ** 0.5
        w = max(w, 1.0 - nh.smoothstep(0.75, 1.25, d))
    return w


def body(b):
    b.add(base.loft(base.densify(base.TORSO, 4), sides=26, power=2.15), base.FLANK)
    b.add(oriented((0, -0.36, 0.47), (0.15, 0.17, 0.13)), base.FLANK)               # brisket
    b.add(oriented((0, 0.26, 0.59), (0.16, 0.15, 0.15), pitch=-6), base.FLANK)      # hips
    b.add(oriented((0, -0.67, 0.565), (0.120, 0.10, 0.10)), base.FLANK)             # throat
    for sx in (1, -1):
        b.add(oriented((sx * 0.12, -0.42, 0.61), (0.10, 0.14, 0.16)), base.FLANK)   # shoulder
        b.add(oriented(P(sx * 0.100, -0.69, 0.74), R((0.060, 0.08, 0.070))), base.FLANK)


def limbs(b):
    """Longer, more slender legs than Anteosaurus: forelimb semi-sprawling with the elbow out,
    hind limb nearly upright under the hip (mounts in Moscow and Kazan, Bogdanov restorations)."""
    leg = base.leg
    for s in (-1, 1):
        leg(b, [Vector((s * 0.21, -0.42, 0.57)), Vector((s * 0.35, -0.37, 0.35)), Vector((s * 0.34, -0.44, 0.10))],
            [0.100, 0.074, 0.056], (s * 0.345, -0.485, 0.030), (0.060, 0.072, 0.030), s,
            (-38, -17, 2, 21, 42), (0.044, 0.056, 0.060, 0.054, 0.040), 0.017)
        b.add(oriented((s * 0.26, -0.41, 0.49), (0.095, 0.115, 0.145), roll=s * -30), base.LEG)  # upper arm
        b.add(oriented((s * 0.345, -0.39, 0.25), (0.064, 0.066, 0.10)), base.LEG)              # forearm
        leg(b, [Vector((s * 0.17, 0.26, 0.55)), Vector((s * 0.28, 0.15, 0.32)), Vector((s * 0.27, 0.30, 0.10))],
            [0.110, 0.078, 0.058], (s * 0.275, 0.255, 0.030), (0.062, 0.078, 0.030), s,
            (-32, -13, 4, 21, 38), (0.048, 0.060, 0.064, 0.058, 0.044), 0.018)
        b.add(oriented((s * 0.19, 0.24, 0.48), (0.11, 0.17, 0.16), pitch=25), base.LEG)       # thigh
        b.add(oriented((s * 0.275, 0.22, 0.22), (0.062, 0.076, 0.10), pitch=-25), base.LEG)  # calf


base.jugal_boss = jugal_boss
base.boss_weight = boss_weight
base.body = body
base.limbs = limbs

build = base.build

if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.46, 0.40, 0.28), views=((35, 22), (-90, 6), (25, 65)))
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render" in argv:
        base.render_head(argv[argv.index("--render") + 1])
