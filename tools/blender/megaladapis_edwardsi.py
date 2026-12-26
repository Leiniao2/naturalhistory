"""
Procedural Megaladapis edwardsi (koala lemur) (Madagascar, Holocene (subfossil)) for map colonies. Built with nh_primate.py (nh_pal_quad).

The koala lemur: a ~1.4 m, 50-85 kg leaf-eater that clung to tree trunks like a koala, with
long grasping arms and legs, a huge elongated skull with a broad rhino-like muzzle, small
side-facing eyes and powerful jaws for cropping tough leaves.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/megaladapis_edwardsi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MegaladapisEdwardsi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402

SPEC = P.make(
    "Strep", "MegaladapisEdwardsi", 1.9,
    face='default',
    eye_style='bead',
    eye_fwd=0.0,
    eye_sink=0.0,
    lid=0.0,
    orbit_rim=0.0,
    brow=0.0,
    brow_bar=False,
    nostrils=0.0,
    lip=0.0,
    lip_r=0.0,
    ear_cup=0.0,
    ear_turn=0.0,
    ear_pos=None,
    face_res=0,
    nostril_style='front',
    nostril_z=0.0,
    nostril_spread=1.0,
    face_col=None,
    length=0.48,
    shoulder=0.58,
    hip=0.5,
    width=0.13,
    depth=0.17,
    fore_r=0.05,
    hind_r=0.056,
    shin=0.7,
    head_len=0.3,
    head_w=0.4,
    head_h=0.4,
    snout=0.95,
    snout_flat=1.35,
    snout_r=(0.3, 0.22),
    snout_tilt=10,
    jaw=0.9,
    jaw_r=0.2,
    ear=0.08,
    eye=0.08,
    eye_pos=(0.34, -0.3, 0.12),
    tail_len=0.1,
    tail_r=0.035,
    tail_bush=0.0,
    nose_col=(0.12, 0.09, 0.08),
    muzzle_col=(0.2, 0.14, 0.1),
    coat=(0.4, 0.27, 0.19),
    back=(0.3, 0.19, 0.13),
    pale=(0.58, 0.45, 0.35),
    pale_amt=0.5,
    nose_pad=0.0,
)


if __name__ == "__main__":
    P.run(SPEC)
