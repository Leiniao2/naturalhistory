"""
Procedural Tapirus indicus (Malayan tapir; living, Sumatra, Malaysia,
Thailand) for map colonies.

A short, flexible trunk-like snout (nh_neo_quad.py's Spec.trunk_len) and the
species' unmistakable black-front/white-saddle/black-rear disruptive colour
pattern, painted as a simple three-band split along the body length. Faces
-Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/tapirus_indicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TapirusIndicus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

WHITE = (0.88, 0.86, 0.82)
BLACK = (0.07, 0.065, 0.06)


def saddle(co, n, c, s):
    L = q.Layout(s)
    t = (co[1] - L.ys) / (L.yh - L.ys)  # 0 at shoulder, 1 at hip
    k = nh.smoothstep(0.30, 0.42, t) * nh.smoothstep(0.86, 0.74, t)
    return nh.lerp(c, WHITE, k)


SPEC = q.Spec(
    name="TapirusIndicus",
    leg_f=0.56, leg_h=0.60, length=0.92, girth=(0.225, 0.26), belly=1.1,
    leg_r=(0.07, 0.075), leg_taper=0.6, foot="pillar", foot_r=0.9, stride=0.09,
    neck_len=0.20, neck_angle=8, neck_r=(0.165, 0.125),
    head_len=0.30, head_r=(0.082, 0.078), snout_r=(0.040, 0.044), head_pitch=42, jaw=1.1,
    trunk_len=0.14, trunk_r=0.035, trunk_curl=0.25,
    eye_t=0.32, eye_u=0.26, eye_r=0.015, ears="round", ear_size=0.065,
    tail_len=0.06, tail_r=0.018, tail_tuft=0.0, tail_droop=0.5,
    coat=BLACK, dark=(0.03, 0.03, 0.03), pale=(0.30, 0.27, 0.24),
    hoof_col=(0.08, 0.07, 0.06), countershade=0.15, pattern=saddle,
    voxel=0.017, max_tris=6200,
)

if __name__ == "__main__":
    q.main(SPEC)
