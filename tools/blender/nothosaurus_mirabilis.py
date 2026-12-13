"""
Procedural Nothosaurus mirabilis (Middle Triassic nothosaur, ~3.5 m) for map colonies
(Swim style).

A long-necked marine reptile of the Muschelkalk sea of Germany, about 240 million years
ago, and a forerunner of the plesiosaurs. A long, flat, narrow skull with a mouth full
of long, outward-pointing fangs that interlocked like a fish trap, eyes set high on the
head, a long neck, a slim body, a long tail, and webbed, paddle-like limbs (the front
pair larger) that it rowed with while also undulating its body. It probably hunted fish
and could haul out on shore like a seal. Built with the shared Triassic tetrapod recipe
(nh_tri_tetrapod.py). Painted dark slate above, grey flanks and a pale belly
(speculative). Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/nothosaurus_mirabilis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Nothosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402
import nh_foil as nf  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.25) / 0.75)
    return 0.10 * s * s


AXIS = [
    # skull 0.12 L (Rieppel's N. mirabilis skull ~33 cm for ~3 m), neck 0.23 L
    (-1.000, 0.000, 0.010, 0.006),
    (-0.962, 0.000, 0.022, 0.013),
    (-0.893, 0.000, 0.026, 0.018),
    (-0.831, 0.002, 0.034, 0.024),
    (-0.786, 0.004, 0.039, 0.028),
    (-0.752, 0.002, 0.030, 0.026),
    (-0.66, 0.000, 0.030, 0.029),
    (-0.50, 0.000, 0.034, 0.034),
    (-0.38, 0.000, 0.052, 0.050),
    (-0.26, 0.000, 0.098, 0.078),
    (-0.10, 0.000, 0.128, 0.094),
    (0.04, 0.000, 0.130, 0.094),
    (0.18, 0.000, 0.098, 0.072),
    (0.32, 0.000, 0.055, 0.046, sway(0.32)),
    (0.55, 0.000, 0.034, 0.034, sway(0.55)),
    (0.80, 0.000, 0.018, 0.022, sway(0.80)),
    (1.02, 0.000, 0.003, 0.004, sway(1.02)),
]

# Webbed paddle limbs with five long fingers / toes (not true flippers): the digits fan out
# inside a thin web whose edge is scalloped between the toe tips. Front pair larger.
FORE = tt.Limb(pts=[(0.08, -0.28, -0.03), (0.17, -0.24, -0.05), (0.22, -0.20, -0.055)],
               radii=[0.034, 0.027, 0.021], toes=0, claws=False)
HIND = tt.Limb(pts=[(0.07, 0.15, -0.03), (0.14, 0.20, -0.04), (0.17, 0.25, -0.045)],
               radii=[0.030, 0.022, 0.017], toes=0, claws=False)

# web: (limb, hand yaw deg, span, root half chord, widest half chord, thickness, digit fan deg, digit r)
WEBS = [(FORE, 118, 0.130, 0.020, 0.050, 0.0055, 48, 0.0065),
        (HIND, 145, 0.105, 0.016, 0.040, 0.0050, 44, 0.0055)]
CLAW = (0.12, 0.10, 0.08)


def add_webs(mb, surf, spec):
    """Webbed hands and feet: a thin aerofoil web with five digits fanning through it, the
    digit tips standing proud of the scalloped web edge, each with a small claw."""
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
                mb.add(tt.cone(tip - d * 0.002, tip + d * 0.012 + tt.Vector((0, 0, -0.003)), r * 0.45), CLAW)


SPEC = tt.TetrapodSpec(
    name="Nothosaurus",
    axis=AXIS,
    limbs=[FORE, HIND],
    voxel=0.0075, max_tris=10000,
    pivot="centre",
    mouth=(-1.0, -0.80, -0.003, 0.000, 0.004),
    teeth=(11, 0.020, 0.0040, -0.99, -0.84), lower_teeth=True,
    eyes=(-0.81, 0.024, 0.0095, (0.80, 0.65, 0.20), 0.022),
    post=add_webs,
    back=(0.17, 0.20, 0.24), flank=(0.42, 0.45, 0.48), belly=(0.86, 0.85, 0.80),
    pattern=("mottle", (0.12, 0.14, 0.17), 10.0, 0.4),
)

if __name__ == "__main__":
    tt.run(SPEC)
