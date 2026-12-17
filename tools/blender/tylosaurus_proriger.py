"""
Procedural Tylosaurus proriger (Late Cretaceous mosasaur, Western Interior Seaway, Kansas).

A huge, slender mosasaur about 13 metres long, recognisable by the long, toothless, bony
rostrum that projects ahead of its teeth like a battering ram. Long low skull, a slender body,
paddle limbs and a downturned tail fluke. Stomach contents show it ate fish, sharks, sea
birds, plesiosaurs and other mosasaurs. Blue-grey above with faint darker mottling, white
below. Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/tylosaurus_proriger.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Tylosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_cre_marine as mr  # noqa: E402
import nh_mosa_tail as mt  # noqa: E402

BACK = (0.22, 0.28, 0.36)
FLANK = (0.40, 0.46, 0.52)
BELLY = (0.90, 0.90, 0.88)


def extra(co, n, c):
    return nh.lerp(c, (0.14, 0.18, 0.24), 0.5 * cc.spots(co, 9.0, 0.2) * nh.smoothstep(0.0, 0.5, n.z))


HEAD_K = 0.62  # skull ~0.14 of total length (T. proriger skull up to ~1.7 m in ~13 m)


def H(y):
    """Shortens the head: y positions ahead of the neck (-0.47) are pulled back toward it."""
    return y if y >= -0.47 else -0.47 + (y + 0.47) * HEAD_K


def make():
    # tail bends down at ~0.86 into the lower lobe of the fluke (hypocercal, Lindgren et al. 2013)
    axis = [(1.15, -0.15, 0.0, 0.0), (1.06, -0.09, 0.009, 0.018), (0.94, -0.035, 0.016, 0.032), (0.80, -0.005, 0.026, 0.05),
            (0.50, 0.0, 0.055, 0.085), (0.20, 0.0, 0.09, 0.11), (-0.10, 0.0, 0.105, 0.12),
            (-0.35, 0.01, 0.085, 0.095), (-0.47, 0.02, 0.066, 0.068), (-0.57, 0.025, 0.06, 0.055),
            (-0.72, 0.02, 0.045, 0.042), (-0.86, 0.012, 0.03, 0.03), (-0.97, 0.005, 0.02, 0.02),
            (-1.02, 0.0, 0.0, 0.0)]
    axis = [(H(y), z, w, h) for y, z, w, h in axis]
    jaw = [(-0.51, -0.035, 0.055, 0.022), (-0.66, -0.035, 0.042, 0.018), (-0.82, -0.03, 0.028, 0.014),
           (-0.90, -0.028, 0.0, 0.0)]
    jaw = [(H(y), z, w, h) for y, z, w, h in jaw]
    s = tp.Spec(name="Tylosaurus", axis=axis, paint=mr.fish_paint(BACK, FLANK, BELLY, extra=extra, mottle=0.08),
                jaw=jaw, hinge=(H(-0.51), -0.015), jaw_open=9, pivot="centre",
                eye=(0.045, H(-0.64), 0.04, 0.012), eye_col=(0.8, 0.6, 0.2),
                disp=cc.scales_disp(0.0015, 50.0), voxel=0.01, max_tris=12000)
    # broad swept-back paddles: narrow at the wrist, widest past mid-length, rounded tip
    s.limbs = [mr.flipper([(0.06, -0.24, -0.04), (0.14, -0.21, -0.065), (0.22, -0.17, -0.08), (0.29, -0.12, -0.085)],
                          [0.03, 0.05, 0.046, 0.02]),
               mr.flipper([(0.05, 0.28, -0.04), (0.12, 0.32, -0.055), (0.19, 0.37, -0.065), (0.24, 0.42, -0.07)],
                          [0.025, 0.04, 0.036, 0.015])]

    def crisp(mb, s):
        # crescent fluke: large lower lobe along the downturned vertebrae, fleshy upper lobe
        mt.fluke(mb, (0.86, -0.012), (1.22, -0.28), (1.18, 0.16), 0.17, FLANK, th=0.032)
        up = [(sx * 0.04, H(-0.58 - 0.04 * k), -0.02) for k in range(7) for sx in (1, -1)]
        cc.teeth_row(mb, up, 0.022, 0.006, down=True)
        lo = [(sx * 0.035, H(-0.60 - 0.038 * k), -0.018) for k in range(6) for sx in (1, -1)]
        cc.teeth_row(mb, lo, 0.02, 0.006, down=False, rot=s._jaw_rot)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    mr.run(make, "Tylosaurus")
