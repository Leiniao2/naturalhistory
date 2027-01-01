"""
Procedural Dicerorhinus sumatrensis (Sumatran rhinoceros; living, Sumatra and Borneo) for map
colonies.

The smallest living rhino (SH 1.12-1.45 m, head and body 2.4-3.2 m, 500-1000 kg): a compact,
rounded body on relatively long legs, no nuchal hump, a deep skin fold encircling the body behind
the forelegs (it runs over the back) and a fainter one in front of the hind legs, folds round the
neck; a fairly long head with a pointed, prehensile browsing lip, two small horns (front ~15-25 cm,
rear a low knob), small eyes, rounded ears with a fringe of hair; reddish-brown skin with sparse,
coarse, dark hair (shaggier in the young), a tail with a hair tuft.

Built with build_rhino() from ceratotherium_simum.py (nh_rhino body + sculpted face).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/dicerorhinus_sumatrensis.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/DicerorhinusSumatrensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as _nh  # noqa: E402
import nh_rhino as r  # noqa: E402
from ceratotherium_simum import build_rhino  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

RHINO = r.Rhino(
    name="DicerorhinusSumatrensisRest" if REST else "DicerorhinusSumatrensis",
    rest=REST,
    # (y, belly z, back z, half-width): compact, round, no hump, a gently arched back
    body=[(0.80, 0.62, 0.70, 0.05), (0.74, 0.46, 0.88, 0.22), (0.58, 0.40, 0.95, 0.30),
          (0.35, 0.34, 0.95, 0.35), (0.05, 0.315, 0.965, 0.365), (-0.22, 0.385, 0.985, 0.33),
          (-0.40, 0.42, 1.0, 0.29), (-0.55, 0.46, 0.975, 0.25), (-0.68, 0.48, 0.90, 0.21),
          (-0.80, 0.475, 0.80, 0.18), (-0.88, 0.47, 0.74, 0.16)],
    low_full=0.45,
    head0=(0, -0.85, 0.76), head_pitch=36, head_len=0.47,
    head=[(-0.05, 0.125, 0.13, 0.12), (0.05, 0.145, 0.155, 0.15), (0.25, 0.15, 0.125, 0.17), (0.45, 0.13, 0.105, 0.135),
          (0.65, 0.105, 0.095, 0.105), (0.82, 0.095, 0.092, 0.088), (0.95, 0.09, 0.066, 0.07), (1.0, 0.075, 0.045, 0.05)],
    lip="pointed", ears=(0.105, 0.066, 0.04), eye_t=0.50, eye_u=0.0, eye_r=0.013,
    leg_y=(-0.35, 0.49), leg_x=0.20, leg_r=(0.115, 0.078, 0.088), stride=0.07,
    horns=[dict(t=0.88, u=0.075, len=0.15, base=0.05, width=0.036, dir=(-0.35, 0.94), bend=(1.2, 0.2),
                color=(0.30, 0.25, 0.20), tip_color=(0.16, 0.13, 0.11)),
           dict(t=0.60, u=0.085, len=0.05, base=0.035, width=0.03, dir=(-0.1, 1.0), bend=(0.3, 0.0),
                color=(0.30, 0.25, 0.20), tip_color=(0.18, 0.15, 0.12))],
    # the fold encircling the body behind the forelegs (over the back), a fainter one in front of
    # the thighs, the neck folds
    folds=[dict(a=(-0.25, 0.38), b=(-0.32, 1.02), w=0.045, depth=0.02, lip=0.8),
           dict(a=(0.36, 0.37), b=(0.42, 0.80), w=0.04, depth=0.012),
           dict(a=(-0.70, 0.48), b=(-0.67, 0.92), w=0.035, depth=0.016),
           dict(a=(-0.80, 0.47), b=(-0.79, 0.82), w=0.03, depth=0.012)],
    tail_len=0.24, shag=0.010, fringe=0.025, hump_hair=0.0,
    coat=(0.42, 0.30, 0.22), dark=(0.22, 0.15, 0.11), pale=(0.52, 0.40, 0.31), countershade=0.35,
    muzzle=(0.34, 0.24, 0.19), fold_dark=0.35,
    voxel=0.0075, max_tris=24000,
)

FACE = dict(
    BODY_TRIS=6200, HEAD_TRIS=3400, K=0.78,
    EYE=dict(t=0.48, u=0.012, r=0.022),
    NOSTRIL=dict(t=0.93, u=0.012),
    MOUTH_U=-0.038,
    HORN_RIMS=((0, 0.05, 0.010), (1, 0.035, 0.008)),
    HEAD_W=[(-0.05, 0.105, 0.12), (0.05, 0.12, 0.14), (0.22, 0.125, 0.165), (0.40, 0.112, 0.145),
            (0.55, 0.095, 0.12), (0.68, 0.085, 0.105), (0.80, 0.08, 0.098), (0.90, 0.078, 0.092),
            (0.96, 0.07, 0.082), (1.0, 0.058, 0.066)],
    square=0.0,
    point_lip=0.022,
    ear_shape=(0.9, 0.85),
    ear_fringe=0.016,
    coat_hair=True,
)


def build():
    return build_rhino(RHINO, FACE)


if __name__ == "__main__":
    _nh.run(build, RHINO.name, ground=(0.40, 0.38, 0.27), views=((35, 20), (-90, 5), (0, 10)))
