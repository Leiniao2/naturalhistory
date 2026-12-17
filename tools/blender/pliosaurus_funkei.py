"""
Procedural Pliosaurus funkei (Late Jurassic pliosaurid, Svalbard, Norway; "Predator X")
for the map (Swim style).

One of the largest pliosaurs, perhaps 10-12 m long: a huge, broad-backed triangular skull
about 2 m long tapering to a narrower snout, jaws lined with big, ridged conical teeth
(the longest at the front), a short, thick neck, a heavy teardrop body, four very large
hydrofoil flippers (the fore pair unusually long in this species) and a short tail. Dark blue-grey back
with pale speckles, grey flanks and a pale belly (colour unknown). Built with
nh_cre_tetrapod / nh_cre_marine like Kronosaurus. Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/pliosaurus_funkei.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Pliosaurus.fbx
"""

import sys

from mathutils import Vector, noise
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_cre_marine as mr  # noqa: E402

BACK = (0.15, 0.19, 0.24)
FLANK = (0.32, 0.36, 0.40)
BELLY = (0.84, 0.83, 0.78)
SPECK = (0.62, 0.66, 0.68)


def extra(co, n, c):
    # small round pale speckles on the back (cell noise gave blocky squares)
    d = noise.voronoi(Vector(co) * 26.0)[0]
    spot = 1.0 - nh.smoothstep(0.10, 0.18, d[0])
    return nh.lerp(c, SPECK, 0.45 * spot * nh.smoothstep(0.1, 0.6, n.z))


def make():
    # skull ~0.22 of length (2 m in ~10-11 m), short thick neck, trunk deepest just behind
    # the front flippers, short tail
    axis = [(0.80, 0.0, 0.0, 0.0), (0.72, 0.0, 0.025, 0.022), (0.55, 0.0, 0.075, 0.068),
            (0.36, 0.0, 0.165, 0.135), (0.12, 0.0, 0.235, 0.178), (-0.12, 0.0, 0.24, 0.178),
            (-0.34, 0.01, 0.205, 0.152), (-0.50, 0.02, 0.165, 0.122), (-0.62, 0.03, 0.15, 0.105),
            (-0.74, 0.03, 0.13, 0.085), (-0.86, 0.02, 0.092, 0.062), (-0.98, 0.01, 0.056, 0.042),
            (-1.06, 0.005, 0.03, 0.025), (-1.09, 0.0, 0.0, 0.0)]
    jaw = [(-0.64, -0.07, 0.14, 0.05), (-0.78, -0.06, 0.115, 0.04), (-0.92, -0.05, 0.075, 0.03),
           (-1.03, -0.04, 0.04, 0.02), (-1.08, -0.035, 0.0, 0.0)]
    s = tp.Spec(name="Pliosaurus", axis=axis, paint=mr.fish_paint(BACK, FLANK, BELLY, extra=extra, mottle=0.05),
                jaw=jaw, hinge=(-0.64, -0.03), jaw_open=16, pivot="centre",
                eye=(0.072, -0.74, 0.085, 0.018), eye_col=(0.85, 0.65, 0.2),
                disp=cc.scales_disp(0.0012, 45.0), voxel=0.011, max_tris=13000)
    # big hydrofoil flippers broadest a third of the way out; P. funkei has unusually long
    # forelimbs (up to ~3 m in a ~10 m animal, Knutsen et al. 2012), longer than the hind pair
    # swept back ~40 deg and tapering over the outer half to a rounded point (hydrofoil),
    # not a parallel-sided paddle
    s.limbs = [mr.flipper([(0.17, -0.36, -0.06), (0.35, -0.28, -0.10), (0.51, -0.17, -0.12), (0.63, -0.06, -0.12),
                           (0.70, 0.02, -0.12)],
                          [0.08, 0.10, 0.078, 0.042, 0.010], flat=0.2),
               mr.flipper([(0.17, 0.22, -0.05), (0.34, 0.29, -0.09), (0.48, 0.39, -0.11), (0.58, 0.48, -0.11),
                           (0.63, 0.55, -0.11)],
                          [0.08, 0.095, 0.074, 0.038, 0.010], flat=0.2)]

    def crisp(mb, s):
        up = [(sx * (0.095 - 0.06 * k / 9), -0.70 - 0.038 * k, -0.035) for k in range(10) for sx in (1, -1)]
        cc.teeth_row(mb, up, 0.045, 0.012, down=True)
        lo = [(sx * (0.09 - 0.055 * k / 8), -0.72 - 0.040 * k, -0.03) for k in range(9) for sx in (1, -1)]
        cc.teeth_row(mb, lo, 0.04, 0.011, down=False, rot=s._jaw_rot)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    mr.run(make, "Pliosaurus")
