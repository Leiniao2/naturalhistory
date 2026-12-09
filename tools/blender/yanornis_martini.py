"""
Procedural Yanornis martini (Early Cretaceous, ~120 Ma, Jiufotang Formation, Liaoning, China),
flying. Built with nh_cre_flier.py and nh_birds_mesozoic_flier.py.

An early ornithuromorph (the branch leading to modern birds), chicken-sized with a long, low
snout lined with many small teeth in both jaws, a fairly long neck, a modern-looking
fan of tail feathers on a short pygostyle and long wings. Specimens with fish in the stomach
show it fished along the Jehol lakes. Colours unknown: brownish grey above with dark
flight-feather tips, a dark brown head, white below.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/yanornis_martini.py -- [--render out.png]

Output: Assets/Resources/Models/Species/YanornisMartini.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_flier as fl  # noqa: E402
import nh_birds_mesozoic_flier as mf  # noqa: E402

BACK = (0.48, 0.44, 0.38)
DARK = (0.13, 0.11, 0.10)
WHITE = (0.92, 0.91, 0.88)
HEAD = (0.30, 0.22, 0.16)
SNOUT = (0.36, 0.30, 0.24)


def body_paint(co, n):
    if co.y < -0.33:
        return SNOUT
    c = cc.countershade(n, WHITE, nh.lerp(BACK, WHITE, 0.4), BACK, lo=-0.5, mid=0.0, hi=0.6)
    if co.y < -0.22:   # dark head, white chin
        c = nh.lerp(c, HEAD, nh.smoothstep(-0.22, -0.26, co.y) * nh.smoothstep(-0.4, 0.1, n.z))
    return cc.mottle(c, co, 0.05)


def make():
    axis = [(0.16, 0.02, 0.0, 0.0), (0.14, 0.02, 0.02, 0.012), (0.09, 0.015, 0.05, 0.045),
            (0.0, 0.0, 0.072, 0.068), (-0.09, 0.01, 0.062, 0.058), (-0.16, 0.04, 0.035, 0.036),
            (-0.23, 0.06, 0.032, 0.033), (-0.28, 0.07, 0.040, 0.040), (-0.32, 0.066, 0.030, 0.030),
            (-0.36, 0.058, 0.017, 0.019), (-0.42, 0.048, 0.010, 0.011), (-0.46, 0.043, 0.0, 0.0)]
    f = fl.Flier(name="YanornisMartini", axis=axis, paint=body_paint, eye=(0.032, -0.295, 0.083, 0.010),
                 eye_col=(0.20, 0.12, 0.05), disp=cc.fuzz_disp(0.002, 60.0), voxel=0.007, max_tris=8000)
    lead = [(0.04, -0.075, 0.03), (0.24, -0.11, 0.06), (0.44, -0.10, 0.07), (0.70, 0.0, 0.10),
            (0.76, 0.04, 0.105)]
    trail = [(0.04, 0.075, 0.02), (0.24, 0.13, 0.04), (0.46, 0.12, 0.06), (0.68, 0.07, 0.09),
             (0.76, 0.045, 0.105)]
    wing_col = mf.barred(BACK, DARK, WHITE, tip_x=(0.50, 0.68))
    f.wings.append(fl.Wing(lead, mf.notch(trail, start=0.3, depth=0.015), wing_col, thickness=0.008, nv=6, n=56))
    f.tubes += mf.tucked_legs((0.035, 0.03, -0.03), 0.12, 0.010)

    def crisp(mb, f):
        mf.fan(mb, (0, 0.12, 0.02), 0.12, 75.0, 8, 0.035, nh.lerp(BACK, DARK, 0.3))
        for sx in (1, -1):
            mf.toes(mb, (0.028, 0.10, -0.096), 0.035, 0.005, (0.45, 0.38, 0.28), sx)
        # many small teeth along both jaws
        cc.teeth_row(mb, [(sx * 0.010, -0.45 + 0.014 * k, 0.040 + 0.002 * k) for k in range(7) for sx in (1, -1)],
                     0.007, 0.0022, down=True, color=(0.95, 0.92, 0.84))
        cc.teeth_row(mb, [(sx * 0.009, -0.44 + 0.014 * k, 0.046 + 0.002 * k) for k in range(6) for sx in (1, -1)],
                     0.006, 0.002, down=False, color=(0.95, 0.92, 0.84))
    f.crisp = crisp
    return f


if __name__ == "__main__":
    fl.run(make, "YanornisMartini")
