"""
Procedural Sapeornis chaoyangensis (Early Cretaceous, ~120 Ma, Jiufotang Formation, Liaoning,
China), soaring. Built with nh_cre_flier.py and nh_birds_mesozoic_flier.py.

A large early bird (about 35 cm long) with very long, broad wings, its arms about half as long
again as its legs, and a short tail ending in a pygostyle with a small rounded fan. The skull
is short and blunt with a few teeth in the upper jaw; stomach contents show it ate seeds.
Shown soaring with the outer primaries splayed like a hawk's. Colours unknown: dusky
grey-brown above with dark flight feathers, paler grey below.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/sapeornis_chaoyangensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SapeornisChaoyangensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_flier as fl  # noqa: E402
import nh_birds_mesozoic_flier as mf  # noqa: E402

DUSK = (0.36, 0.31, 0.27)
DARK = (0.12, 0.10, 0.09)
PALE = (0.70, 0.67, 0.62)
HEAD = (0.48, 0.42, 0.36)
BEAK = (0.28, 0.25, 0.22)


def body_paint(co, n):
    if co.y < -0.275:
        return BEAK
    c = cc.countershade(n, PALE, DUSK, nh.lerp(DUSK, DARK, 0.3))
    if co.y < -0.17:
        c = nh.lerp(c, HEAD, 0.5)
    return cc.mottle(c, co, 0.07)


def make():
    axis = [(0.17, 0.02, 0.0, 0.0), (0.15, 0.022, 0.025, 0.012), (0.10, 0.02, 0.05, 0.04),
            (0.02, 0.0, 0.08, 0.075), (-0.08, 0.01, 0.075, 0.068), (-0.15, 0.04, 0.045, 0.045),
            (-0.20, 0.06, 0.05, 0.05), (-0.245, 0.058, 0.042, 0.042), (-0.275, 0.05, 0.026, 0.03),
            (-0.30, 0.04, 0.012, 0.016), (-0.315, 0.034, 0.0, 0.0)]
    f = fl.Flier(name="SapeornisChaoyangensis", axis=axis, paint=body_paint, eye=(0.036, -0.215, 0.073, 0.010),
                 eye_col=(0.35, 0.20, 0.06), disp=cc.fuzz_disp(0.003, 60.0), voxel=0.008, max_tris=8000)
    # long, broad soaring wings; the tip is left square for the splayed primaries
    lead = [(0.05, -0.09, 0.03), (0.25, -0.13, 0.06), (0.50, -0.14, 0.08), (0.78, -0.12, 0.10),
            (0.86, -0.09, 0.11)]
    trail = [(0.05, 0.08, 0.02), (0.28, 0.18, 0.05), (0.55, 0.18, 0.08), (0.78, 0.13, 0.10),
             (0.86, 0.10, 0.11)]
    wing_col = mf.barred(DUSK, DARK, PALE, tip_x=(0.45, 0.80), bars=0.12, bar_freq=50.0)
    f.wings.append(fl.Wing(lead, mf.notch(trail, start=0.25, depth=0.02), wing_col, thickness=0.01, nv=6, n=56))
    f.tubes += mf.tucked_legs((0.04, 0.03, -0.03), 0.11, 0.012)

    def crisp(mb, f):
        for sx in (1, -1):
            mf.primaries(mb, (0.84, 0.0, 0.11), 5, 0.17, 0.04, DARK, spread=50.0, sx=sx, base_angle=-2.0)
            mf.toes(mb, (0.032, 0.09, -0.09), 0.035, 0.006, (0.35, 0.30, 0.25), sx)
        mf.fan(mb, (0, 0.12, 0.02), 0.13, 70.0, 7, 0.04, nh.lerp(DUSK, DARK, 0.5), z_tilt=0.02)
        mf.wrist_claws(mb, (0.27, -0.13, 0.06), n=1, length=0.025, r=0.005)
        # a few small teeth in the upper jaw
        cc.teeth_row(mb, [(sx * 0.010, -0.29 + 0.012 * k, 0.03) for k in range(3) for sx in (1, -1)],
                     0.007, 0.0025, down=True)
    f.crisp = crisp
    return f


if __name__ == "__main__":
    fl.run(make, "SapeornisChaoyangensis")
