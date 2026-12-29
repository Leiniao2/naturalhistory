"""
Procedural Didelphodon vorax (Late Cretaceous stagodontid metatherian, Hell Creek / Lance,
North America).

A badger-sized relative of the marsupials: a short, very broad and deep skull with bulging
jaw muscles, a blunt muzzle and big crushing canines, a long low body, short sturdy legs
with five-toed feet, and a thick, tapering otter-like tail for a life along streams. Dense
dark-brown fur with a grizzled back, a paler face mask and throat (colours conjectural).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/didelphodon_vorax.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Didelphodon.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_dino as dn  # noqa: E402
import nh_face_post as fp  # noqa: E402

FUR = (0.20, 0.14, 0.10)
FUR_LIGHT = (0.40, 0.31, 0.22)
CHEST = (0.70, 0.62, 0.50)
FACE = (0.60, 0.52, 0.42)
NOSE = (0.07, 0.05, 0.05)


def make():
    s = dn.DinoSpec(
        name="Didelphodon",
        paint=dn.make_paint(FUR, FUR_LIGHT, CHEST, mottle=0.25, head=FACE, head_y=None),
        hip_y=0.28, hip_z=0.28, body_len=0.58, torso_w=0.135, torso_h=0.13, belly=0.0, chest_dz=-0.035,
        tail_len=0.56, tail_r=0.34, tail_droop=-0.12, tail_flat=1.0,
        neck_len=0.06, neck_rise=0.03, neck_r=0.09, neck_s=0.0,
        head_rows=[(0.0, 0.0, 0.12, 0.09), (-0.06, -0.005, 0.12, 0.086), (-0.13, -0.022, 0.074, 0.064),
                   (-0.185, -0.036, 0.045, 0.044), (-0.215, -0.041, 0.0, 0.0)],
        head_len=0.20, head_h=0.09, head_w=0.11,
        jaw=False, jaw_open=0, jaw_h=0.35,
        leg_type="column", leg_r=0.05, leg_x=0.04, toes=5, toe_len=0.035, toe_r=0.010, claw=0.014, stride=0.05,
        fore="leg", fore_type="bent", arm_r=0.045, fore_toes=5, shoulder_dy=0.07,
        eye_r=0.012, eye_pos=(-0.12, 0.03, 0.75), eye_col=(0.05, 0.04, 0.03),
        fuzz=0.003, scales=0.0, voxel=0.009, max_tris=11000,
    )
    hb = s.head_base
    s.paint = dn.make_paint(FUR, FUR_LIGHT, CHEST, mottle=0.25, head=FACE, head_y=hb.y - 0.10)

    def crisp(mb, s):
        for sx in (1, -1):
            # (ears, eyes and nose: FACE_PASS below)
            # big blunt canines
            p = Vector((sx * 0.026, hb.y - 0.18, hb.z - 0.055))
            mb.add(cc.curved_cone(p, p + Vector((0, -0.004, -0.02)), p + Vector((0, 0.0, -0.035)), 0.008), cc.TOOTH)
    s.crisp = crisp
    return s


# Face (2026-12 face rework), model units after the build. Restorations show an opossum-like,
# short-snouted, robust face; closest living relative's face: the Virginia opossum (pointed
# pinkish nose pad with side nostrils, dark-ringed eyes set in the side under a low brow, thin
# rounded dark ears, a pale face, long whiskers). Old bead eyes are dropped.
FACE_PASS = dict(
    drop=[((0.058, -0.52, 0.298), 0.026)],
    eye=dict(at=(0.06, -0.52, 0.30), out=(1, -0.3, 0.4), r=0.0125, sink=0.45, lid=0.2, brow=0.4, bulge=0.15,
             iris=(0.05, 0.035, 0.03), skin=FACE, ring=(0.22, 0.16, 0.12), ring_r=2.6),
    sculpt=[((0.0, -0.603, 0.262), (0.032, 0.022, 0.026), 0.004),               # nose pad mound
            ((0.09, -0.45, 0.255), (0.03, 0.05, 0.035), 0.004, (1, 0, 0))],    # cheeks
    nostrils=dict(at=(0.017, -0.610, 0.264), out=(0.7, -1, 0.2), r=0.006, depth=0.8),
    lip=dict(path=[(-0.45, 0.214), (-0.5, 0.217), (-0.55, 0.223), (-0.595, 0.229), (-0.612, 0.233)], width=0.0035,
             depth=0.0025, x_min=0.012, col=(0.12, 0.08, 0.07)),
    paint=[((0.0, -0.609, 0.258), (0.022, 0.016, 0.02), (0.36, 0.24, 0.23))],
    whiskers=[dict(at=(0.035, -0.578, 0.245), n=5, length=0.055, r=0.0009, col=(0.12, 0.10, 0.09), fan=0.8, droop=0.12)],
    ears=[dict(base=(0.072, -0.385, 0.348), up=(0.6, 0.3, 1), open=(1, -0.5, 0.1), length=0.05, width=0.024,
               cup=0.5, shape="round", coat=(0.12, 0.10, 0.09), inner=(0.32, 0.22, 0.22))],
)
fp.hook(FACE_PASS)

if __name__ == "__main__":
    dn.run(make, "Didelphodon")
