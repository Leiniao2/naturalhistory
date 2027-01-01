"""
Procedural Darwinius masillae (Germany (Messel), middle Eocene, ~47 Ma) for map colonies. Built with nh_pal_quad.py.

A lemur-like adapiform primate known from "Ida", a superbly preserved
skeleton with fur outline and gut contents (fruit and leaves). About 58 cm long,
over half of it tail, it had grasping hands and feet with nails, forward-facing
eyes and a short snout, and climbed in the subtropical forest. Coat: grey-brown
with a pale belly and a dark face (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/darwinius_masillae.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/DarwiniusMasillae.fbx (--rest: DarwiniusMasillaeRest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401

REST = "--rest" in sys.argv   # lying-down pose (DarwiniusMasillaeRest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="DarwiniusMasillaeRest" if REST else "DarwiniusMasillae",
    rest=REST,
    # adapiform ("Ida", Messel, 47 Ma): 58 cm total with a tail ~1.4x head-body; lemur-like
    # long hind legs, short muzzle, big forward-facing eyes, grasping hands with nails
    length=0.42, shoulder=0.45, hip=0.51, width=0.1, depth=0.11,
    fore_r=0.034, hind_r=0.047, shin=0.62, foot="hand", foot_r=0.034, toes=5, hock=0.15, stride=0.06,
    neck_len=0.1, neck_angle=32, neck_r=0.062,
    head_len=0.17, head_w=0.48, head_h=0.42, snout=0.52, snout_r=(0.24, 0.12), snout_flat=0.95, snout_tilt=14, jaw=0.8, jaw_r=0.18,
    ear=0.17, ear_shape="round", ear_angle=30, eye=0.12, eye_pos=(0.2, -0.5, 0.1), nose_col=(0.08, 0.06, 0.06),
    tail_len=1.0, tail_r=0.05, tail_bush=0.6, tail_angle=12, tail_curl=-25,   # relaxed: rises off the rump then sags back down
    coat=(0.47, 0.41, 0.35), back=(0.36, 0.31, 0.26), pale=(0.82, 0.78, 0.70), pale_amt=0.9,
    muzzle_col=(0.10, 0.08, 0.07), face_col=(0.17, 0.14, 0.12),
    voxel=0.0085, max_tris=10000, ground=(0.32, 0.40, 0.24),
    # face rework 2026-12-13 (nh_pal_quad opt-in face params): lemur-like face, big forward eyes set in rimmed orbits, rhinarium
    face="primate", eye_style="set", eye_fwd=0.7, eye_sink=0.7, lid=0.2, iris=(0.5, 0.3, 0.06),
    orbit_rim=0.22, brow=0.2, brow_bar=True, nose_pad=0.8, nostrils=0.2, nostril_style="side",
    lip=0.006, lip_corner=0.1, face_res=1, ear_cup=0.5, ear_turn=35, ear_w=0.45, ear_pos=(0.38, 0.14, 0.26),
)


if __name__ == "__main__":
    q.main(SPEC)
