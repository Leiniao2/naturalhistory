"""
Procedural Repenomamus giganticus (Early Cretaceous gobiconodontid mammal, Yixian Formation,
China).

A badger-sized mammal about 1 metre long and 12-14 kg, among the largest mammals of the age
of dinosaurs. A sister species was found with a baby Psittacosaurus in its stomach, and a
fossil locks a Repenomamus in a fight with an adult one, so it preyed on small dinosaurs.
Stocky sprawling-to-upright body on short strong legs, a broad head with stout jaws and
small ears, and a fairly long tail. Grizzled dark brown fur with a pale chest.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/repenomamus_giganticus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Repenomamus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_dino as dn  # noqa: E402
import nh_face_post as fp  # noqa: E402

FUR = (0.25, 0.18, 0.12)
FUR_LIGHT = (0.45, 0.36, 0.26)
CHEST = (0.78, 0.70, 0.56)
NOSE = (0.08, 0.06, 0.05)


def make():
    s = dn.DinoSpec(
        name="Repenomamus",
        paint=dn.make_paint(FUR, FUR_LIGHT, CHEST, mottle=0.25, head=(0.32, 0.25, 0.18), head_y=-0.5),
        hip_y=0.28, hip_z=0.25, body_len=0.60, torso_w=0.14, torso_h=0.15, belly=0.035, chest_dz=-0.01,
        tail_len=0.95, tail_r=0.36, tail_droop=-0.24,   # relaxed: sags so the end rests on the ground
        neck_len=0.08, neck_rise=0.03, neck_r=0.09, neck_s=0.0,
        head_rows=[(0.0, 0.0, 0.10, 0.09), (-0.07, -0.008, 0.102, 0.082), (-0.14, -0.022, 0.066, 0.058),
                   (-0.20, -0.036, 0.044, 0.038), (-0.245, -0.044, 0.026, 0.024), (-0.26, -0.045, 0.0, 0.0)],
        head_len=0.26, head_h=0.09, head_w=0.10,
        leg_type="column", leg_r=0.065, leg_x=0.085, toes=5, toe_len=0.04, toe_r=0.012, claw=0.02, stride=0.05,
        fore="leg", fore_type="bent", arm_r=0.05, fore_toes=5, shoulder_dy=0.08,
        eye_r=0.013, eye_pos=(-0.13, 0.03, 0.78), eye_col=(0.05, 0.04, 0.03),
        fuzz=0.003, scales=0.0, voxel=0.01, max_tris=8500,
    )
    # barrel-shaped ribcage: widest mid-trunk, narrowing to the shoulders and hips (not a box)
    s.blobs.append(((0, s.hip_y - s.body_len * 0.55, s.hip_z - 0.03), (0.175, 0.26, 0.15), False))
    hb = s.head_base

    def crisp(mb, s):
        return  # ears, eyes and nose: FACE_PASS below
    s.crisp = crisp
    return s


# Face (2026-12 face rework), model units after the build. Restorations show a stout, badger- or
# Tasmanian-devil-like face (closest look-alike, not a relative): a broad blunt muzzle with a
# dark nose pad and side nostrils, small dark eyes set in the side under a heavy brow, strong
# cheeks, a lip line above the chin, small rounded ears and whiskers. Old bead eyes are dropped.
FACE_PASS = dict(
    drop=[((0.0634, -0.57, 0.3025), 0.026)],
    eye=dict(at=(0.066, -0.57, 0.305), out=(1, -0.35, 0.4), r=0.013, sink=0.5, lid=0.22, brow=0.5, bulge=0.1,
             iris=(0.06, 0.04, 0.03), skin=(0.32, 0.25, 0.18)),
    sculpt=[((0.0, -0.684, 0.262), (0.028, 0.018, 0.024), 0.003),                # nose pad mound
            ((0.095, -0.5, 0.27), (0.03, 0.055, 0.035), 0.005, (1, 0, 0)),     # cheeks
            ((0.045, -0.64, 0.25), (0.02, 0.04, 0.02), 0.003, (1, 0, 0))],     # whisker pads
    nostrils=dict(at=(0.012, -0.694, 0.265), out=(0.6, -1, 0.2), r=0.0055, depth=0.8),
    lip=dict(path=[(-0.53, 0.222), (-0.58, 0.226), (-0.63, 0.232), (-0.67, 0.238), (-0.696, 0.243)], width=0.004,
             depth=0.003, x_min=0.01, col=(0.10, 0.07, 0.05)),
    paint=[((0.0, -0.69, 0.258), (0.036, 0.022, 0.03), NOSE),
           ((0.0, -0.6, 0.212), (0.05, 0.08, 0.015), (0.55, 0.46, 0.36), 0.8)],
    whiskers=[dict(at=(0.035, -0.66, 0.248), n=5, length=0.055, r=0.0009, col=(0.12, 0.10, 0.09), fan=0.8, droop=0.12)],
    ears=[dict(base=(0.07, -0.41, 0.368), up=(0.6, 0.3, 1), open=(1, -0.5, 0.1), length=0.042, width=0.021,
               cup=0.5, shape="round", coat=FUR, inner=(0.40, 0.30, 0.25))],
)
fp.hook(FACE_PASS)

if __name__ == "__main__":
    dn.run(make, "Repenomamus")
