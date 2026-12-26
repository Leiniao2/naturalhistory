"""
Procedural Plotosaurus bennisoni (latest Cretaceous open-ocean mosasaur, ~7 m) for the map (Swim style).

The most fish-like of the mosasaurs: a smooth, torpedo-shaped body, narrow flippers, a stiffened tail and a large upright crescent fluke.
Built with the shared Cretaceous marine-reptile recipe (nh_cre_tetrapod / nh_cre_marine / nh_mosa_tail,
as in tylosaurus_proriger.py). Colours are speculative. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/plotosaurus_bennisoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Plotosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_cre_marine as mr  # noqa: E402
import nh_mosa_tail as mt  # noqa: E402

BACK = (0.12, 0.18, 0.28)
FLANK = (0.32, 0.42, 0.52)
BELLY = (0.90, 0.91, 0.90)
HEAD_K = 0.62   # skull length scale
WF, HF = 0.9, 0.88  # trunk width / depth scale
TAIL_K = 0.9   # tail length scale


def extra(co, n, c):
    return nh.lerp(c, (0.08, 0.12, 0.20), 0.5 * cc.spots(co, 9.0, 0.2) * nh.smoothstep(0.0, 0.5, n.z))


def H(y):
    return y if y >= -0.47 else -0.47 + (y + 0.47) * HEAD_K


def make():
    axis = [(1.15, -0.15, 0.0, 0.0), (1.06, -0.09, 0.009, 0.018), (0.94, -0.035, 0.016, 0.032), (0.80, -0.005, 0.026, 0.05),
            (0.50, 0.0, 0.055, 0.085), (0.20, 0.0, 0.09, 0.11), (-0.10, 0.0, 0.105, 0.12),
            (-0.35, 0.01, 0.085, 0.095), (-0.47, 0.02, 0.066, 0.068), (-0.57, 0.025, 0.06, 0.055),
            (-0.72, 0.02, 0.045, 0.042), (-0.86, 0.012, 0.03, 0.03), (-0.97, 0.005, 0.02, 0.02),
            (-1.02, 0.0, 0.0, 0.0)]
    # tail behind the hind paddles scaled by TAIL_K, trunk scaled by WF/HF
    axis = [(y if y <= 0.30 else 0.30 + (y - 0.30) * TAIL_K, z,
             w * (WF if -0.40 < y < 0.5 else 1.0), h * (HF if -0.40 < y < 0.5 else 1.0)) for y, z, w, h in axis]
    axis = [(H(y), z, w, h) for y, z, w, h in axis]
    jaw = [(-0.51, -0.035, 0.055, 0.022), (-0.66, -0.035, 0.042, 0.018), (-0.82, -0.03, 0.028, 0.014),
           (-0.90, -0.028, 0.0, 0.0)]
    jaw = [(H(y), z, w * 1.0, h * 1.0) for y, z, w, h in jaw]
    s = tp.Spec(name="Plotosaurus", axis=axis, paint=mr.fish_paint(BACK, FLANK, BELLY, extra=extra, mottle=0.08),
                jaw=jaw, hinge=(H(-0.51), -0.015), jaw_open=9, pivot="centre",
                eye=(0.045, H(-0.64), 0.04, 0.016), eye_col=(0.8, 0.6, 0.2),
                disp=cc.scales_disp(0.0015, 50.0), voxel=0.01, max_tris=12000)
    fs, fw = 0.85, 0.6
    s.limbs = [mr.flipper([(0.06, -0.24, -0.04), (0.06 + 0.08 * fs, -0.24 + 0.03 * fs, -0.04 - 0.025 * fs),
                           (0.06 + 0.16 * fs, -0.24 + 0.07 * fs, -0.04 - 0.04 * fs), (0.06 + 0.23 * fs, -0.24 + 0.12 * fs, -0.04 - 0.045 * fs)],
                          [0.03 * fw, 0.05 * fw, 0.046 * fw, 0.02 * fw]),
               mr.flipper([(0.05, 0.28, -0.04), (0.05 + 0.07 * fs, 0.28 + 0.04 * fs, -0.04 - 0.015 * fs),
                           (0.05 + 0.14 * fs, 0.28 + 0.09 * fs, -0.04 - 0.025 * fs), (0.05 + 0.19 * fs, 0.28 + 0.14 * fs, -0.04 - 0.03 * fs)],
                          [0.025 * fw, 0.04 * fw, 0.036 * fw, 0.015 * fw])]

    def crisp(mb, s):
        # tail: crescent fluke on the downturned vertebrae
        by = 0.30 + (0.86 - 0.30) * TAIL_K
        mt.fluke(mb, (by, -0.012), (1.18 * 1.0 + (TAIL_K - 1) * 0.5, -0.34), (1.14 + (TAIL_K - 1) * 0.5, 0.28), 0.18, FLANK, th=0.032)
        up = [(sx * 0.04, H(-0.58 - 0.036 * k), -0.02) for k in range(8) for sx in (1, -1)]
        cc.teeth_row(mb, up, 0.02, 0.0055, down=True)
        lo = [(sx * 0.04 * 0.9, H(-0.60 - 0.036 * k), -0.018) for k in range(8 - 1) for sx in (1, -1)]
        cc.teeth_row(mb, lo, 0.02 * 0.9, 0.0055, down=False, rot=s._jaw_rot)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    mr.run(make, "Plotosaurus")
