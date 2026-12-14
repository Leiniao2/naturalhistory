"""
Procedural Keichousaurus hui (Middle Triassic pachypleurosaur, ~25 cm) for map colonies.

A small, slender sauropterygian from Guizhou, China, one of the most common fossil
reptiles in the world: a small head with needle teeth on a long neck, a slim body, a long
tail and paddle-like limbs, the front pair broader than the hind. Some fossils hold
embryos, showing it bore live young. Built with nh_tri_tetrapod; painted dark grey-blue
above and pale below. Faces -Y, pivot at the body centre (swimmer).

Output: Assets/Resources/Models/Species/Keichousaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402
import nh_foil as nf  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.2) / 0.8)
    return 0.10 * s * s


AXIS = [
    # proportions from dorsal fossils (Wikipedia / NAMAL specimen): head ~8% L, neck ~20% L,
    # trunk ~30% L and fairly broad (width ~1/8 L), tail ~40% L
    (-1.00, 0.000, 0.008, 0.006),
    (-0.965, 0.000, 0.018, 0.013),
    (-0.91, 0.002, 0.026, 0.019),
    (-0.86, 0.003, 0.031, 0.023),
    (-0.82, 0.002, 0.028, 0.024),
    (-0.70, 0.000, 0.033, 0.030),
    (-0.56, 0.000, 0.042, 0.037),
    (-0.44, 0.000, 0.066, 0.055),
    (-0.30, 0.000, 0.100, 0.074),
    (-0.10, 0.000, 0.112, 0.080),
    (0.06, 0.000, 0.098, 0.070),
    (0.20, 0.000, 0.058, 0.050, sway(0.20)),
    (0.40, 0.000, 0.036, 0.034, sway(0.40)),
    (0.70, 0.000, 0.018, 0.019, sway(0.70)),
    (1.00, 0.000, 0.002, 0.002, sway(1.00)),
]

# Paddle-like limbs with five long, spread digits in a thin web (not true flippers): the
# forelimb long and broad (broad ulna, slight hyperphalangy), the hind pair smaller.
FORE = tt.Limb(pts=[(0.08, -0.34, -0.03), (0.16, -0.30, -0.045), (0.21, -0.26, -0.05)],
               radii=[0.026, 0.020, 0.015], toes=0, claws=False)
HIND = tt.Limb(pts=[(0.07, 0.10, -0.03), (0.13, 0.14, -0.04), (0.16, 0.18, -0.042)],
               radii=[0.022, 0.017, 0.013], toes=0, claws=False)

# web: (limb, hand yaw deg, span, root half chord, widest half chord, thickness, digit fan deg, digit r)
WEBS = [(FORE, 118, 0.125, 0.015, 0.040, 0.0050, 50, 0.0055),
        (HIND, 145, 0.095, 0.013, 0.032, 0.0045, 44, 0.0050)]
CLAW = (0.12, 0.10, 0.08)


def add_webs(mb, surf, spec):
    """Webbed hands and feet (same construction as nothosaurus_mirabilis.add_webs): a thin
    aerofoil web with five digits fanning through it, each with a small claw."""
    col = lambda co, n: tt.paint(co, n, spec)  # noqa: E731
    for limb, yaw, span, c0, c1, th, fan, r in WEBS:
        for side in (1, -1):
            wrist = tt.limb_chain(limb, side)[-1] + tt.Vector((0, 0, -0.002))
            a = tt.math.radians(yaw)
            sd = tt.Vector((side * tt.math.sin(a), -tt.math.cos(a), 0.0))
            cd = tt.Vector((0, 0, 1)).cross(sd)
            st = [(-0.01, -c0, c0), (0.25 * span, -0.62 * c1, 0.62 * c1), (0.6 * span, -0.95 * c1, 0.95 * c1),
                  (0.78 * span, -c1, c1), (0.88 * span, -0.72 * c1, 0.72 * c1), (0.93 * span, -0.25 * c1, 0.25 * c1)]
            mb.add(nf.foil(wrist, cd, sd, st, th, rows=14, nc=7), col)
            for k in range(5):
                t = k / 4.0
                ang = a + tt.math.radians((t - 0.5) * fan)
                d = tt.Vector((side * tt.math.sin(ang), -tt.math.cos(ang), 0.0))
                ln = span * (0.80 + 0.22 * tt.math.sin(tt.math.pi * (0.3 + 0.7 * t)))
                base = wrist + d * 0.008
                tip = wrist + d * ln
                mb.add(tt.nh.tube([base, base.lerp(tip, 0.5), tip], [r, r * 0.8, r * 0.5], sides=7), col)
                mb.add(tt.cone(tip - d * 0.002, tip + d * 0.010 + tt.Vector((0, 0, -0.002)), r * 0.45), CLAW)


SPEC = tt.TetrapodSpec(
    name="Keichousaurus",
    axis=AXIS,
    limbs=[FORE, HIND],
    voxel=0.0055, max_tris=9000,
    pivot="centre",
    mouth=(-1.0, -0.86, -0.002, 0.000, 0.003),
    teeth=(7, 0.008, 0.0022, -0.99, -0.88), lower_teeth=True,
    eyes=(-0.865, 0.014, 0.0085, (0.85, 0.70, 0.30), 0.016),
    back=(0.16, 0.19, 0.24), flank=(0.40, 0.44, 0.50), belly=(0.88, 0.88, 0.84),
    pattern=("spots", (0.10, 0.12, 0.16), 30.0, 0.5),
    post=add_webs,
)

if __name__ == "__main__":
    tt.run(SPEC)
