"""
Procedural Rhinoceros unicornis (Indian or greater one-horned rhinoceros; living, northern India
and Nepal) for map colonies.

A big, single-horned rhino (bulls SH 1.75-2.0 m, head-body 3.1-3.8 m, ~2.2 t) whose thick grey
hide is divided by deep folds into "armour plates": a fold curving down behind the shoulder, one
in front of the thigh, one across the rump above the tail and heavy folds round the neck (a bib
under the throat); the plates are studded with round, wart-like tubercles on the shoulders, flanks
and upper legs. A fairly short head with a pointed, semi-prehensile upper lip, one stout horn
(20-60 cm, often worn short), tall, pointed, mobile ears, small eyes; a short tail.

Built with build_rhino() from ceratotherium_simum.py (nh_rhino body + sculpted face), plus the
tubercles. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/rhinoceros_unicornis.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/RhinocerosUnicornis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as _nh  # noqa: E402
import nh_rhino as r  # noqa: E402
from ceratotherium_simum import build_rhino  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

RHINO = r.Rhino(
    name="RhinocerosUnicornisRest" if REST else "RhinocerosUnicornis",
    rest=REST,
    body=[(y * 0.9, zb, zt, w) for y, zb, zt, w in (
        (0.92, 0.66, 0.78, 0.06), (0.86, 0.48, 0.99, 0.27), (0.70, 0.40, 1.08, 0.38),
        (0.40, 0.36, 1.07, 0.445), (0.05, 0.355, 1.08, 0.455), (-0.25, 0.385, 1.11, 0.43),
        (-0.45, 0.43, 1.15, 0.38), (-0.62, 0.48, 1.12, 0.32), (-0.78, 0.50, 1.02, 0.28),
        (-0.92, 0.48, 0.92, 0.25), (-1.0, 0.47, 0.86, 0.23))],
    low_full=0.42,
    head0=(0, -0.88, 0.87), head_pitch=29, head_len=0.60,
    head=[(-0.05, 0.165, 0.165, 0.145), (0.05, 0.19, 0.20, 0.19), (0.25, 0.19, 0.16, 0.22), (0.45, 0.165, 0.13, 0.17),
          (0.65, 0.135, 0.115, 0.125), (0.82, 0.125, 0.11, 0.105), (0.95, 0.115, 0.085, 0.09), (1.0, 0.095, 0.055, 0.06)],
    lip="pointed", ears=(0.16, 0.05, 0.04), eye_t=0.50, eye_u=0.0, eye_r=0.016,
    leg_y=(-0.42, 0.54), leg_x=0.26, leg_r=(0.15, 0.10, 0.115), stride=0.08,
    horns=[dict(t=0.89, u=0.085, len=0.21, base=0.10, width=0.075, dir=(-0.3, 0.95), bend=(2.0, 0.2), taper=1.1,
                color=(0.30, 0.27, 0.22), tip_color=(0.17, 0.15, 0.13))],
    # the armour-plate folds: behind the shoulder (curving down and back), in front of the thigh,
    # across the rump, and the heavy neck folds; each with an overhanging lip
    folds=[dict(a=(-0.23, 0.42), b=(-0.36, 1.12), w=0.07, depth=0.032, lip=0.9),
           dict(a=(0.36, 0.40), b=(0.45, 1.04), w=0.07, depth=0.03, lip=0.9),
           dict(a=(0.72, 0.55), b=(0.59, 1.07), w=0.05, depth=0.022, lip=0.7),
           dict(a=(-0.68, 0.50), b=(-0.65, 1.04), w=0.05, depth=0.026, lip=0.8),
           dict(a=(-0.79, 0.48), b=(-0.78, 0.95), w=0.045, depth=0.022, lip=0.7)],
    tail_len=0.26,
    coat=(0.43, 0.42, 0.40), dark=(0.27, 0.26, 0.25), pale=(0.57, 0.54, 0.51), countershade=0.35,
    muzzle=(0.40, 0.38, 0.36), fold_dark=0.45,
    voxel=0.0085, max_tris=24000,
)

FACE = dict(
    BODY_TRIS=8800, HEAD_TRIS=4000, K=0.95,
    EYE=dict(t=0.50, u=0.005, r=0.018),
    NOSTRIL=dict(t=0.93, u=0.015),
    MOUTH_U=-0.042,
    HORN_RIMS=((0, 0.085, 0.02),),
    HEAD_W=[(-0.05, 0.145, 0.165), (0.05, 0.165, 0.19), (0.22, 0.168, 0.225), (0.40, 0.15, 0.19),
            (0.55, 0.122, 0.155), (0.68, 0.11, 0.138), (0.80, 0.105, 0.126), (0.90, 0.104, 0.12),
            (0.96, 0.098, 0.11), (1.0, 0.082, 0.093)],
    square=0.0,
    point_lip=0.022,
    ear_shape=(0.6, 1.0),
    tubercles=0.0,       # geometry tubercles decimate into shards: left to the hide normal map
    tubercle_zone=(-0.60, 0.80, 0.42),
)


def build():
    return build_rhino(RHINO, FACE)


if __name__ == "__main__":
    _nh.run(build, RHINO.name, ground=(0.40, 0.42, 0.28), views=((35, 20), (-90, 5), (0, 10)))
