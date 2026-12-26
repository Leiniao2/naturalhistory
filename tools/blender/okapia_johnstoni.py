"""
Procedural Okapia johnstoni (okapi; living, Ituri rainforest, DR Congo) for
map colonies.

Reuses the giraffid lofted head/face from samotherium_boissieri.py
(parametric via the Spec), but restores nh_neo_quad.py's default, un-elongated
legs: unlike its giraffid relatives the okapi's neck and legs are short,
suited to threading through dense forest. Zebra-striped hindquarters via a
simple leg-banding pattern. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/okapia_johnstoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OkapiaJohnstoni.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402
_default_leg_front, _default_leg_hind = q.leg_front, q.leg_hind
import samotherium_boissieri as sam  # noqa: E402 (giraffid head loft only)
q.leg_front, q.leg_hind = _default_leg_front, _default_leg_hind  # okapi legs are not elongated

EYE_T, EYE_U = sam.EYE_T, sam.EYE_U
HEAD_LEN, HEAD_R1 = 0.34, 0.075

SPEC = q.Spec(
    name="OkapiaJohnstoni",
    leg_f=0.66, leg_h=0.70, length=0.78, girth=(0.165, 0.19),
    leg_r=(0.05, 0.055), leg_taper=0.55, foot="hoof", stride=0.12,
    neck_len=0.34, neck_angle=34, neck_r=(0.115, 0.078),
    head_len=HEAD_LEN, head_r=(0.068, HEAD_R1), snout_r=(0.044, 0.048), head_pitch=28,
    eye_t=EYE_T, eye_u=EYE_U * HEAD_LEN / HEAD_R1, eye_r=0.018, ears="none",
    tail_len=0.26, tail_r=0.018, tail_tuft=0.026, tail_droop=0.85,
    # tiny skin-covered ossicones (males only in reality, shown here for silhouette interest)
    horns=[dict(material="bone", t=0.18, s=sx * 0.08, u=0.5, len=0.045, r=0.013, dir=(0, 0.3, 0.95),
                bend=(0, 0, 0), tip=0.009, color=(0.52, 0.34, 0.22),
                tip_color=(0.52, 0.34, 0.22)) for sx in (-1, 1)],
    coat=(0.33, 0.20, 0.13), dark=(0.18, 0.11, 0.07), pale=(0.80, 0.73, 0.58),
    pattern=q.leg_bands((0.86, 0.82, 0.76), freq=20.0, amount=0.85, z0=0.03, z1=0.75),
    countershade=0.3, voxel=0.011, max_tris=5200,
)

if __name__ == "__main__":
    q.main(SPEC)
