"""
Procedural Euchambersia mirabilis (Late Permian therocephalian, ~45 cm) for map colonies.

A small, possibly venomous therocephalian from the Karoo (Wuchiapingian, ~256 Ma): a short,
deep, broad skull (type skull ~11.6 cm, snout about half its length) with a large, deep
maxillary fossa (pit) on each side of the snout between the canine and the eye, thought
to have housed a venom gland; very large, round, ridged upper canines; a long, low body on
semi-erect limbs and a medium-long tail (body unknown: proportions from other
therocephalians). Ochre-brown with dark spots and a paler belly (colour inferred, after
the Bogdanov and Euchambersia.png restorations). Built with the shared tetrapod recipe
(nh_tri_tetrapod.py); canines and the dark pits added in `post`.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/euchambersia_mirabilis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Euchambersia.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402

PIT = (0.10, 0.06, 0.04)
PIT_Y, PIT_Z = -0.890, 0.280


def sway(y):
    s = max(0.0, (y - 0.30) / 0.60)
    return 0.08 * s * s


# (y, z, half-width, half-height[, x]) snout -> tail tip: skull ~20%, trunk ~42%, tail ~35%.
AXIS = [
    (-1.00, 0.262, 0.030, 0.034),
    (-0.97, 0.272, 0.058, 0.064),
    (-0.91, 0.284, 0.074, 0.084),
    (-0.84, 0.294, 0.084, 0.092),
    (-0.76, 0.302, 0.100, 0.098),
    (-0.68, 0.296, 0.108, 0.096),
    (-0.61, 0.284, 0.086, 0.084),
    (-0.52, 0.278, 0.116, 0.110),
    (-0.38, 0.278, 0.150, 0.128),
    (-0.20, 0.278, 0.154, 0.130),
    (-0.02, 0.272, 0.140, 0.120),
    (0.12, 0.260, 0.110, 0.098),
    (0.24, 0.240, 0.066, 0.062),
    (0.40, 0.210, 0.044, 0.044, sway(0.40)),     # the tail sags toward the ground, not held out
    (0.58, 0.165, 0.030, 0.030, sway(0.58)),
    (0.76, 0.105, 0.016, 0.016, sway(0.76)),
    (0.885, 0.062, 0.004, 0.004, sway(0.885)),
]

FORE = tt.Limb(pts=[(0.12, -0.44, 0.225), (0.185, -0.40, 0.140), (0.185, -0.45, 0.038), (0.187, -0.47, 0.012)],
               radii=[0.046, 0.034, 0.025, 0.021], toes=5, toe_len=0.036, toe_r=0.0085, toe_spread=60,
               toe_yaw=12, stride=12, claw_len=0.014)
HIND = tt.Limb(pts=[(0.11, 0.10, 0.225), (0.175, 0.04, 0.145), (0.175, 0.13, 0.040), (0.177, 0.11, 0.012)],
               radii=[0.056, 0.038, 0.027, 0.022], toes=5, toe_len=0.040, toe_r=0.009, toe_spread=60,
               toe_yaw=12, stride=-12, claw_len=0.014)


def pit_paint(co, n, c, spec):
    """Darken the snout around the maxillary fossa so the pit reads at map size."""
    d = ((co.y - PIT_Y) / 0.050) ** 2 + ((co.z - PIT_Z) / 0.030) ** 2
    k = (1.0 - nh.smoothstep(0.5, 1.4, d)) * nh.smoothstep(0.3, 0.6, abs(n.x))
    return nh.lerp(c, (0.20, 0.12, 0.08), 0.6 * k)


def post(mb, surf, spec):
    for sx in (1, -1):
        loc, nrm = surf.hit((sx * 3.0, PIT_Y, PIT_Z), (-sx, 0, 0))
        if loc is not None:     # the deep pit: a dark hollow set into the snout side
            mb.add(tt.oriented(loc - nrm * 0.004, (0.008, 0.040, 0.014), yaw=sx * 12, pitch=-8), PIT)
        tt.tusk(mb, (sx * 0.050, -0.935, 0.250), (sx * 0.05, -0.12, -1.0), 0.085, 0.0115,
                bend=(0, 0.12, 0), against=spec.flank)


SPEC = tt.TetrapodSpec(
    name="Euchambersia",
    axis=AXIS,
    blobs=[((0.10, 0.10, 0.215), (0.055, 0.090, 0.072), 25),
           ((0.082, -0.69, 0.282), (0.034, 0.065, 0.044))],     # broad temporal arches
    limbs=[FORE, HIND],
    voxel=0.0085, max_tris=9500,
    scale_bump=0.0010, scale_freq=90.0,
    mouth=(-0.995, -0.73, 0.240, 0.262, 0.004),
    teeth=(3, 0.010, 0.0035, -0.99, -0.955),
    eyes=(-0.795, 0.342, 0.022, (0.45, 0.32, 0.10)),
    nostrils=(-0.99, 0.282),
    back=(0.40, 0.25, 0.12), flank=(0.62, 0.42, 0.22), belly=(0.88, 0.80, 0.64),
    pattern=("spots", (0.24, 0.14, 0.07), 16.0, 0.55),
    paint_extra=pit_paint, post=post,
)

if __name__ == "__main__":
    tt.run(SPEC)
