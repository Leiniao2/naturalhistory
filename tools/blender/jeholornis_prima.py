"""
Procedural Jeholornis prima (Early Cretaceous, ~120 Ma, Jiufotang Formation, Liaoning, China),
flying. Built with nh_cre_flier.py and nh_birds_mesozoic_flier.py.

One of the largest Jehol birds, about 75 cm long, most of it a long bony tail like
Archaeopteryx's, with a frond of paired feathers toward its tip and a second small fan of
feathers spreading at its base. A short, deep snout (only a few tiny teeth in the lower jaw:
it ate seeds), broad wings with clawed fingers at the wrist. Colours unknown: warm brown above
with dark flight-feather tips, buff below, the tail frond dark with pale tips.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/jeholornis_prima.py -- [--render out.png]

Output: Assets/Resources/Models/Species/JeholornisPrima.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_flier as fl  # noqa: E402
import nh_birds_mesozoic_flier as mf  # noqa: E402

BROWN = (0.46, 0.30, 0.17)
DARK = (0.16, 0.11, 0.08)
BUFF = (0.80, 0.68, 0.48)
BEAK = (0.30, 0.26, 0.22)
TAILF = (0.30, 0.20, 0.13)


def body_paint(co, n):
    if co.y < -0.315:
        return BEAK
    c = cc.countershade(n, BUFF, BROWN, nh.lerp(BROWN, DARK, 0.25))
    if co.y > 0.2:   # the bony tail: brown
        c = nh.lerp(BROWN, DARK, 0.3)
    return cc.mottle(c, co, 0.08)


def make():
    axis = [(0.76, 0.03, 0.0, 0.0), (0.72, 0.03, 0.007, 0.007), (0.50, 0.035, 0.011, 0.011),
            (0.30, 0.04, 0.016, 0.016), (0.18, 0.035, 0.03, 0.03), (0.09, 0.015, 0.065, 0.06),
            (-0.03, 0.0, 0.085, 0.078), (-0.12, 0.02, 0.065, 0.06), (-0.18, 0.05, 0.038, 0.038),
            (-0.235, 0.07, 0.045, 0.045), (-0.28, 0.068, 0.036, 0.037), (-0.315, 0.058, 0.022, 0.025),
            (-0.345, 0.048, 0.010, 0.012), (-0.36, 0.044, 0.0, 0.0)]
    f = fl.Flier(name="JeholornisPrima", axis=axis, paint=body_paint, eye=(0.033, -0.25, 0.083, 0.010),
                 eye_col=(0.25, 0.15, 0.06), disp=cc.fuzz_disp(0.003, 60.0), voxel=0.008, max_tris=9000)
    lead = [(0.05, -0.09, 0.03), (0.22, -0.125, 0.05), (0.42, -0.13, 0.06), (0.60, -0.07, 0.08),
            (0.66, -0.01, 0.085)]
    trail = [(0.05, 0.08, 0.02), (0.25, 0.17, 0.04), (0.45, 0.16, 0.06), (0.60, 0.09, 0.075),
             (0.66, 0.02, 0.085)]
    wing_col = mf.barred(BROWN, DARK, BUFF, tip_x=(0.42, 0.62), bars=0.12, bar_freq=45.0)
    f.wings.append(fl.Wing(lead, mf.notch(trail, start=0.3, depth=0.018), wing_col, thickness=0.009, nv=6, n=56))
    f.tubes += mf.tucked_legs((0.04, 0.04, -0.03), 0.12, 0.012)

    def crisp(mb, f):
        tail = [(0, 0.26 + 0.05 * k, 0.038 - 0.0007 * k) for k in range(11)]
        mf.frond(mb, tail, 0.12, 0.045, mf.barred(TAILF, DARK, TAILF, bars=0.0), angle=50.0, start=0.3, per_seg=2)
        # the proximal fan at the base of the tail, tilted up
        mf.fan(mb, (0, 0.15, 0.045), 0.085, 120.0, 7, 0.026, nh.lerp(BROWN, DARK, 0.4), z_tilt=0.35)
        mf.wrist_claws(mb, (0.24, -0.13, 0.05), n=2, length=0.028, r=0.005)
        for sx in (1, -1):
            mf.toes(mb, (0.035, 0.11, -0.10), 0.04, 0.006, (0.40, 0.33, 0.24), sx)
    f.crisp = crisp
    return f


if __name__ == "__main__":
    fl.run(make, "JeholornisPrima")
