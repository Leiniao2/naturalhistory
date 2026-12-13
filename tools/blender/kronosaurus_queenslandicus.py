"""
Procedural Kronosaurus queenslandicus (Early Cretaceous pliosaur, Queensland, Australia).

A giant short-necked plesiosaur about 9-10 metres long with a skull over 2 metres long:
enormous jaws lined with big conical teeth, a short thick neck, a teardrop body driven by
four powerful flippers and a short tail. Stomach contents include turtles and other
plesiosaurs. Dark brown-grey above with darker blotches, a pale belly.
Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/kronosaurus_queenslandicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Kronosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_cre_marine as mr  # noqa: E402

BACK = (0.24, 0.22, 0.21)
FLANK = (0.38, 0.36, 0.33)
BELLY = (0.82, 0.80, 0.74)


def extra(co, n, c):
    return nh.lerp(c, (0.12, 0.11, 0.10), 0.5 * cc.spots(co, 8.0, 0.22) * nh.smoothstep(0.0, 0.5, n.z))


def make():
    # ~10 m (1 unit ~6.3 m after scaling), skull ~2.2 m = 0.22 of length (Holland 2018), broad at the
    # back on a very short thick neck; barrel trunk, short tail (Kronosaurus/pliosaurid skeletals)
    axis = [(0.80, 0.0, 0.0, 0.0), (0.74, 0.0, 0.02, 0.02), (0.60, 0.0, 0.07, 0.06),
            (0.40, 0.0, 0.16, 0.12), (0.15, 0.0, 0.20, 0.15), (-0.08, 0.0, 0.18, 0.14),
            (-0.25, 0.01, 0.135, 0.10), (-0.35, 0.02, 0.12, 0.092), (-0.42, 0.03, 0.13, 0.085),
            (-0.55, 0.03, 0.10, 0.066), (-0.67, 0.02, 0.066, 0.046), (-0.75, 0.01, 0.042, 0.032),
            (-0.79, 0.005, 0.022, 0.018), (-0.80, 0.0, 0.0, 0.0)]
    jaw = [(-0.40, -0.06, 0.12, 0.04), (-0.55, -0.05, 0.085, 0.03), (-0.68, -0.04, 0.052, 0.022),
           (-0.76, -0.032, 0.03, 0.015), (-0.79, -0.03, 0.0, 0.0)]
    s = tp.Spec(name="Kronosaurus", axis=axis, paint=mr.fish_paint(BACK, FLANK, BELLY, extra=extra, mottle=0.1),
                jaw=jaw, hinge=(-0.40, -0.03), jaw_open=14, pivot="centre",
                eye=(0.075, -0.47, 0.075, 0.016), eye_col=(0.8, 0.6, 0.15),
                disp=cc.scales_disp(0.0012, 45.0), voxel=0.011, max_tris=12000)
    # big wing-like paddles, hind a little larger, broadest at a third, swept back, rounded tips
    s.limbs = [mr.flipper([(0.14, -0.10, -0.06), (0.28, -0.065, -0.09), (0.41, 0.0, -0.105), (0.49, 0.06, -0.11),
                           (0.52, 0.10, -0.11)], [0.06, 0.078, 0.064, 0.038, 0.01], flat=0.16),
               mr.flipper([(0.13, 0.36, -0.05), (0.28, 0.40, -0.075), (0.42, 0.47, -0.09), (0.50, 0.53, -0.095),
                           (0.53, 0.57, -0.095)], [0.058, 0.08, 0.066, 0.04, 0.01], flat=0.16)]

    def crisp(mb, s):
        up = [(sx * 0.058, -0.52 - 0.034 * k, -0.025) for k in range(8) for sx in (1, -1)]
        cc.teeth_row(mb, up, 0.04, 0.011, down=True)
        lo = [(sx * 0.052, -0.53 - 0.033 * k, -0.03) for k in range(7) for sx in (1, -1)]
        cc.teeth_row(mb, lo, 0.035, 0.01, down=False, rot=s._jaw_rot)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    mr.run(make, "Kronosaurus")
