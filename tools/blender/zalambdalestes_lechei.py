"""
Procedural Zalambdalestes lechei (Late Cretaceous eutherian, Djadokhta Formation, Mongolia).

A small, 20-centimetre, shrew-like early eutherian: a long, narrow, tapering snout with a
mobile nose tip, big eyes and rounded ears, short forelegs, long hind legs built for
hopping (like an elephant shrew), a hunched back and a long, thin tail. Sandy fawn fur
with a darker back stripe, white belly and eye ring (colours conjectural).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/zalambdalestes_lechei.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Zalambdalestes.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_dino as dn  # noqa: E402
import nh_face_post as fp  # noqa: E402

FUR = (0.46, 0.34, 0.22)
FUR_LIGHT = (0.70, 0.56, 0.38)
BELLY = (0.94, 0.90, 0.82)
NOSE = (0.30, 0.18, 0.16)
EAR = (0.58, 0.40, 0.32)


def make():
    s = dn.DinoSpec(
        name="Zalambdalestes",
        paint=dn.make_paint(FUR, FUR_LIGHT, BELLY, mottle=0.15),
        hip_y=0.20, hip_z=0.31, body_len=0.40, torso_w=0.12, torso_h=0.115, belly=0.0, chest_dz=-0.13,
        tail_len=0.78, tail_r=0.24, tail_droop=-0.22,
        neck_len=0.05, neck_rise=0.02, neck_r=0.07, neck_s=0.0,
        head_rows=[(0.0, 0.0, 0.065, 0.062), (-0.06, -0.008, 0.058, 0.052), (-0.12, -0.025, 0.032, 0.028),
                   (-0.19, -0.04, 0.018, 0.016), (-0.24, -0.05, 0.010, 0.010), (-0.26, -0.054, 0.0, 0.0)],
        head_len=0.26, head_h=0.062, head_w=0.065,
        leg_r=0.05, knee_fwd=0.12, ankle_back=0.11, toes=5, toe_len=0.085, toe_r=0.008, claw=0.008, stride=0.03,
        fore="leg", fore_type="bent", arm_r=0.022, fore_toes=5, shoulder_dy=0.04, fore_len_ratio=0.62,
        eye_r=0.013, eye_pos=(-0.05, 0.02, 0.8), eye_col=(0.04, 0.03, 0.03),
        fuzz=0.004, scales=0.0, voxel=0.007, max_tris=10000,
    )
    hb = s.head_base

    def crisp(mb, s):
        return  # ears, eyes and nose: FACE_PASS below
    s.crisp = crisp
    return s


# Face (2026-12 face rework), model units after the build. Restorations show a sengi-like face
# (elephant shrews are the closest look-alike): a long narrow snout ending in a small mobile
# nose with side nostrils, big dark eyes in a pale eye ring set in the side, large rounded
# cupped ears, a lip line under the snout and long whiskers. Old bead eyes are dropped.
FACE_PASS = dict(
    drop=[((0.047, -0.34, 0.216), 0.024)],
    eye=dict(at=(0.05, -0.336, 0.222), out=(1, -0.15, 0.3), r=0.0125, sink=0.45, lid=0.18, brow=0.3, bulge=0.2,
             iris=(0.04, 0.03, 0.03), skin=FUR, ring=(0.86, 0.79, 0.66), ring_r=1.75),
    sculpt=[((0.0, -0.537, 0.158), (0.012, 0.012, 0.012), 0.002)],               # nose tip bulb
    nostrils=dict(at=(0.004, -0.542, 0.159), out=(0.5, -1, 0.2), r=0.0026, depth=0.8),
    lip=dict(path=[(-0.40, 0.151), (-0.45, 0.150), (-0.50, 0.149), (-0.535, 0.151)], width=0.002, depth=0.0015,
             col=(0.25, 0.17, 0.13)),
    paint=[((0.0, -0.538, 0.157), (0.013, 0.012, 0.013), NOSE)],
    whiskers=[dict(at=(0.012, -0.47, 0.158), n=5, length=0.05, r=0.0006, col=(0.15, 0.12, 0.10), fan=0.8, droop=0.1)],
    ears=[dict(base=(0.05, -0.252, 0.262), up=(0.55, 0.35, 1), open=(1, -0.4, 0.1), length=0.05, width=0.022,
               cup=0.55, shape="round", coat=EAR, inner=(0.75, 0.55, 0.50))],
)
fp.hook(FACE_PASS)

if __name__ == "__main__":
    dn.run(make, "Zalambdalestes")
