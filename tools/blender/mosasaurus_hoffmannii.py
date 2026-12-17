"""
Procedural Mosasaurus hoffmannii (Late Cretaceous mosasaur, Maastricht and worldwide seas).

The largest mosasaur, a marine lizard up to about 12-17 metres long: a massive, deep skull
with a slightly open mouth of thick conical teeth, a long barrel body, four paddle limbs and
a tail ending in a shark-like downturned fluke. Dark charcoal-green above, pale below.
Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/mosasaurus_hoffmannii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Mosasaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_cre_core as cc  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_cre_marine as mr  # noqa: E402
import nh_mosa_tail as mt  # noqa: E402

BACK = (0.13, 0.16, 0.14)
FLANK = (0.30, 0.34, 0.30)
BELLY = (0.85, 0.84, 0.78)


HEAD_K = 0.68  # skull ~0.14 of total length


def H(y):
    """Shortens the head: y positions ahead of the neck (-0.45) are pulled back toward it."""
    return y if y >= -0.45 else -0.45 + (y - (-0.45)) * HEAD_K


def make():
    # tail bends down at ~0.80 into the lower lobe of the fluke (hypocercal, Lindgren et al. 2013)
    axis = [(1.08, -0.20, 0.0, 0.0), (1.00, -0.11, 0.010, 0.020), (0.90, -0.03, 0.018, 0.038), (0.75, -0.005, 0.03, 0.06),
            (0.45, 0.0, 0.06, 0.09), (0.15, 0.0, 0.11, 0.12), (-0.15, 0.0, 0.13, 0.13),
            (-0.40, 0.01, 0.10, 0.10), (-0.52, 0.02, 0.085, 0.085), (-0.62, 0.03, 0.08, 0.075),
            (-0.75, 0.025, 0.065, 0.06), (-0.88, 0.015, 0.045, 0.045), (-0.97, 0.005, 0.025, 0.028),
            (-1.00, 0.0, 0.0, 0.0)]
    # skeletal (Commons "Mosasaurus hoffmanni.png", side + top): tail ~0.5 of length, trunk depth
    # ~0.11 and width ~0.10 of length -> tail behind the hind paddles stretched 1.2x, trunk slimmer
    axis = [(y if y <= 0.30 else 0.30 + (y - 0.30) * 1.2, z,
             w * (0.80 if -0.45 < y < 0.5 else 1.0), h * (0.90 if -0.45 < y < 0.5 else 1.0)) for y, z, w, h in axis]
    axis = [(H(y), z, w, h) for y, z, w, h in axis]
    jaw = [(-0.56, -0.04, 0.07, 0.03), (-0.70, -0.04, 0.055, 0.025), (-0.85, -0.035, 0.04, 0.02),
           (-0.95, -0.03, 0.02, 0.012), (-0.98, -0.03, 0.0, 0.0)]
    jaw = [(H(y), z, w, h) for y, z, w, h in jaw]
    s = tp.Spec(name="Mosasaurus", axis=axis, paint=mr.fish_paint(BACK, FLANK, BELLY, mottle=0.1),
                jaw=jaw, hinge=(H(-0.56), -0.02), jaw_open=10, pivot="centre",
                eye=(0.055, H(-0.70), 0.05, 0.014), eye_col=(0.75, 0.55, 0.15),
                disp=cc.scales_disp(0.0015, 50.0), voxel=0.011, max_tris=12000)
    # broad swept-back paddles: narrow at the wrist, widest past mid-length, rounded tip
    s.limbs = [mr.flipper([(0.07, -0.28, -0.05), (0.16, -0.25, -0.075), (0.25, -0.20, -0.09), (0.33, -0.14, -0.095)],
                          [0.035, 0.058, 0.052, 0.022]),
               mr.flipper([(0.06, 0.30, -0.05), (0.14, 0.34, -0.065), (0.21, 0.39, -0.075), (0.27, 0.44, -0.08)],
                          [0.03, 0.046, 0.04, 0.017])]

    def crisp(mb, s):
        # crescent fluke: large lower lobe along the downturned vertebrae, fleshy upper lobe
        mt.fluke(mb, (0.90, -0.012), (1.34, -0.30), (1.26, 0.17), 0.18, FLANK, th=0.036)
        up = [(sx * 0.055, H(-0.62 - 0.045 * k), -0.025) for k in range(8) for sx in (1, -1)]
        cc.teeth_row(mb, up, 0.03, 0.008, down=True)
        lo = [(sx * 0.045, H(-0.64 - 0.04 * k), -0.02) for k in range(7) for sx in (1, -1)]
        cc.teeth_row(mb, lo, 0.025, 0.007, down=False, rot=s._jaw_rot)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    mr.run(make, "Mosasaurus")
