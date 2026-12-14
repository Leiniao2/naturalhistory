"""
Procedural Eocypselus rowei (early Eocene, ~51 Ma, Green River Formation, Wyoming), flying.
Built with nh_cre_flier.py and nh_birds_mesozoic_flier.py.

A tiny bird about 12 cm long, an early relative of both swifts and hummingbirds: a compact
body, a broad flat head with a very short bill, pointed wings shorter than a modern swift's
(built for agile flight among trees rather than fast flight or hovering) and a short,
slightly notched tail. Melanosomes preserved in its feathers show it was black, probably
with a faint glossy sheen.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/eocypselus_rowei.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EocypselusRowei.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_flier as fl  # noqa: E402
import nh_birds_mesozoic_flier as mf  # noqa: E402

BLACK = (0.06, 0.06, 0.07)
SHEEN = (0.10, 0.14, 0.17)
CHIN = (0.20, 0.19, 0.19)
BILL = (0.04, 0.04, 0.04)


def body_paint(co, n):
    if co.y < -0.205:
        return BILL
    c = cc.countershade(n, CHIN, BLACK, SHEEN, lo=-0.6, mid=-0.1, hi=0.7)
    return cc.mottle(c, co, 0.05)


def make():
    axis = [(0.13, 0.010, 0.0, 0.0), (0.115, 0.010, 0.022, 0.010), (0.07, 0.008, 0.044, 0.040),
            (0.0, 0.0, 0.060, 0.058), (-0.07, 0.008, 0.058, 0.055), (-0.115, 0.022, 0.048, 0.044),
            (-0.145, 0.030, 0.056, 0.046), (-0.18, 0.034, 0.054, 0.042), (-0.205, 0.028, 0.030, 0.024),
            (-0.22, 0.022, 0.0, 0.0)]
    f = fl.Flier(name="EocypselusRowei", axis=axis, paint=body_paint, eye=(0.046, -0.172, 0.046, 0.015),
                 eye_col=(0.04, 0.03, 0.03), disp=cc.fuzz_disp(0.0015, 80.0), voxel=0.006, max_tris=5000)
    # pointed, slightly swept wings: shorter than a swift's
    lead = [(0.04, -0.05, 0.02), (0.13, -0.075, 0.03), (0.25, -0.065, 0.04), (0.36, -0.015, 0.05),
            (0.46, 0.105, 0.05)]
    trail = [(0.04, 0.07, 0.015), (0.13, 0.09, 0.025), (0.25, 0.085, 0.035), (0.34, 0.07, 0.045),
             (0.46, 0.105, 0.05)]
    wing_col = mf.barred(SHEEN, BLACK, BLACK, tip_x=(0.3, 0.5))
    f.wings.append(fl.Wing(lead, mf.notch(trail, start=0.2, depth=0.01), wing_col, thickness=0.007, nv=6, n=56))

    def crisp(mb, f):
        # short tail with a shallow notch: the outer feathers a little longer
        mf.fan(mb, (0, 0.085, 0.008), 0.09, 40.0, 6, 0.03, BLACK, fork=0.25)
    f.crisp = crisp
    return f


if __name__ == "__main__":
    fl.run(make, "EocypselusRowei")
