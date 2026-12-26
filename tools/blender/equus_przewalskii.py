"""
Procedural Equus ferus przewalskii (Przewalski's horse; living, Mongolia and
China) for map colonies.

The only truly wild horse: stocky, dun-coloured, with a short, stiff, upright
mane and no forelock. Built on nh_neo_quad.py's generic quadruped. Faces -Y,
pivot on the ground.

Usage:
  blender --background --python tools/blender/equus_przewalskii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EquusPrzewalskii.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


def dun_markings(co, n, c, s):
    L = q.Layout(s)
    # dorsal eel stripe
    if L.ys - 0.05 < co[1] < L.yh + s.girth[0] and abs(co[0]) < 0.022 and n[2] > 0.5:
        c = nh.lerp(c, s.dark, 0.6 * (1 - abs(co[0]) / 0.022))
    # faint dark barring on the lower legs
    zmax = min(s.leg_f, s.leg_h) * 0.55
    if 0.05 < co[2] < zmax:
        import math
        band = 0.5 + 0.5 * math.sin(co[2] * 26.0)
        c = nh.lerp(c, s.dark, 0.25 * nh.smoothstep(0.6, 0.85, band))
    return c


SPEC = q.Spec(
    name="EquusPrzewalskii",
    leg_f=0.66, leg_h=0.68, length=0.84, girth=(0.20, 0.245), belly=1.08,
    leg_r=(0.062, 0.066), leg_taper=0.46, foot="hoof", foot_r=1.1, stride=0.15,
    neck_len=0.52, neck_angle=44, neck_r=(0.19, 0.115),
    head_len=0.42, head_r=(0.08, 0.08), snout_r=(0.05, 0.05), head_pitch=46, jaw=1.1,
    eye_t=0.30, eye_u=0.30, eye_r=0.020, ears="point", ear_size=0.085,
    tail_len=0.40, tail_r=0.03, tail_tuft=0.05, tail_droop=0.9,
    mane=0.06, mane_col=(0.17, 0.13, 0.09),
    coat=(0.66, 0.52, 0.34), dark=(0.40, 0.29, 0.18), pale=(0.87, 0.80, 0.66),
    hoof_col=(0.18, 0.15, 0.12), countershade=0.55, pattern=dun_markings,
    voxel=0.016, max_tris=5600,
)

if __name__ == "__main__":
    q.main(SPEC)
