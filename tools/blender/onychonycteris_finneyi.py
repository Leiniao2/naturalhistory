"""
Procedural Onychonycteris finneyi (early Eocene, ~52.5 Ma, Green River Formation, Wyoming) in
flight, wings spread, for map colonies.

The most primitive bat known (Simmons et al. 2008): ~30 cm wingspan, ~40 g. Unlike every other
bat it kept a hooked claw on all five fingers of each wing, its wings were proportionally short
and broad (an undulating flight of fast flutters and glides), its hind limbs long, and it had a
long tail inside a tail membrane; its inner ear was small, so it probably could not (or barely)
echolocate. Fur colour unknown: brown, paler below (N. Tamura restoration; inferred).

Built with the bat builder in pteropus_vampyrus.py (BatSpec / build_bat: body, a small mouse-like
face with a short muzzle and rounded ears, membranes on arm and finger bones from
rhinolophus_ferrumequinum.wing, thumb claws) plus claws on digits II-V and the tail membrane.
Replaces the old nh_pal_bat + nh_face_post version (flat slab wings). Faces -Y, pivot at the body
centre (Swarm).

Usage:
  blender --background --python tools/blender/onychonycteris_finneyi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OnychonycterisFinneyi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import pteropus_vampyrus as pv  # noqa: E402

SPEC = pv.BatSpec(
    name="OnychonycterisFinneyi",
    body=(0.36, 0.27, 0.18), belly=(0.55, 0.46, 0.35), mantle=(0.40, 0.30, 0.20), mantle_amt=0.0,
    head=(0.38, 0.28, 0.19), membrane=(0.22, 0.17, 0.14), bone=(0.18, 0.13, 0.10), nose=(0.17, 0.12, 0.10),
    ear_col=(0.24, 0.18, 0.14), iris=(0.06, 0.04, 0.03),
    # a small, mouse-like head with a short muzzle; small eyes; rounded ears of moderate size
    head_c=(0.0, -0.150, 0.012), head_r=(0.034, 0.036, 0.030),
    muzzle_len=0.036, muzzle_r=(0.017, 0.0065), muzzle_drop=0.008, lip_pads=0.0, cheeks=0.55,
    eye_r=0.0060, eye_at=(0.022, -0.024, 0.010), eye_out=(0.70, -0.62, 0.30),
    ear_len=0.040, ear_w=0.018, ear_at=(0.024, 0.002, 0.022), ear_lean=(0.45, 0.25, 1.0), ear_round=1.0,
    chest=(0.058, 0.090, 0.050), rump=(0.048, 0.088, 0.042),
    # short, broad wings (span/head-body ~4.5 vs ~5 in the flying fox), wide chord, plagiopatagium to the
    # ankle of the long hind legs
    edges=((0.085, -0.085), (0.27, -0.030), (0.43, -0.130), (0.84, -0.02), (0.70, 0.23), (0.50, 0.33), (0.13, 0.20)),
    tail=0.2, tail_membrane=True, finger_claws=4,
)

if __name__ == "__main__":
    nh.run(lambda: pv.build_bat(SPEC), SPEC.name, background=(0.10, 0.14, 0.20), views=((0, 70), (35, 25), (180, 40)))
