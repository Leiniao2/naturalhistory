"""
Procedural Simbakubwa kutokaafrika (Early Miocene of Kenya, about 22 million
years ago) for map colonies: one of the largest hyaenodont predators, bigger
than a polar bear (perhaps 1,000-1,500 kg).

A heavy, low-slung creodont-style hunter: a long, deep body on short, thick,
semi-plantigrade legs with broad clawed paws, a thick neck and a huge, long,
narrow-snouted skull with a high sagittal crest and long slicing teeth
(Simbakubwa means 'big lion' in Swahili, but it was no cat), small rounded
ears and a long, heavy tail. Dark grey-brown with a paler belly.
Built with nh_pal_quad.py (like Hyaenodon). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/simbakubwa_kutokaafrika.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SimbakubwaKutokaafrika.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402,F401
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="SimbakubwaKutokaafrikaRest" if REST else "SimbakubwaKutokaafrika",
    rest=REST,
    # Anton's size figure (Borths & Stevens 2019): back ~1.2 m, head-body ~2.7 m, belly clearance ~0.42 of
    # the back height, trunk depth ~0.57 of it, head ~0.25 of head-body; the back is nearly level.
    length=0.76, shoulder=0.80, hip=0.75, width=0.21, depth=0.225, belly=1.0, arch=0.025,
    fore_r=0.095, hind_r=0.106, shin=0.62, foot="paw", foot_r=0.068, toes=5, hock=0.3, stride=0.1,
    neck_len=0.24, neck_angle=40, neck_r=0.15,
    # deep, broad hyainailourine skull (Megistotherium: 66 cm long, 47 cm across the zygomatic arches),
    # long deep muzzle with a straight top line ending in a blunt nose, heavy lower jaw
    head_len=0.38, head_w=0.42, head_h=0.46, snout=0.62, snout_r=(0.35, 0.2), snout_flat=0.68, snout_tilt=8,
    muzzle="carnivore", jaw=0.92, jaw_r=0.24,
    ear=0.17, ear_shape="round", ear_angle=38, ear_pos=(0.27, 0.1, 0.27), eye=0.075, eye_pos=(0.29, -0.37, 0.06),
    nose_col=(0.06, 0.05, 0.05),
    tail_len=0.74, tail_r=0.09, tail_bush=0.25, tail_angle=-55, tail_curl=45,
    # laterally compressed upper canines (~20 cm long in life)
    horns=[Horn(base=(0.12, -0.78, -0.28), direction=(0.03, -0.12, -1), length=0.11, radius=0.04, flat=0.6,
                color=(0.9, 0.86, 0.75))],
    coat=(0.50, 0.41, 0.31), back=(0.30, 0.24, 0.18), pale=(0.72, 0.65, 0.54), pale_amt=0.65, dark_legs=0.45,
    muzzle_col=(0.30, 0.24, 0.19), stripes=7, stripe_col=(0.24, 0.19, 0.14), stripe_amt=0.2,
    voxel=0.013, max_tris=16000, ground=(0.50, 0.48, 0.32),
    # face rework 2026-12-14 (nh_pal_quad opt-in face params; Simbakubwa skull, Bogdanov's Megistotherium
    # and Hyaenodon restorations, spotted hyena / wolf faces as analogues): eyes set in under a brow, small
    # nose leather with side nostrils, long dark lip line back under the eye, cupped rounded ears
    eye_style="set", eye_fwd=0.35, eye_sink=0.5, lid=0.2, iris=(0.3, 0.2, 0.07), brow=0.85,
    nose_pad=0.55, nostrils=0.22, nostril_style="side", lip=0.01, lip_r=0.035, lip_corner=-0.3, lip_col=(0.12, 0.09, 0.07),
    face_res=1, cheek=0.16,
    ear_cup=0.6, ear_turn=70,
)


def extra(b, L):
    """Sagittal crest along the top of the cranium (big temporalis muscles) and heavy zygomatic cheeks."""
    s, h, k = L.s, L.h, L.s.head_len
    b.add(nh.tube([h(0, 0.38, 0.2), h(0, 0.05, 0.38), h(0, -0.3, 0.3)], [0.1 * k, 0.12 * k, 0.06 * k], sides=10,
                  scale_xy=(0.7, 1.0)), s.coat)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(sx * 0.32, -0.08, -0.08), (0.17 * k, 0.28 * k, 0.15 * k)), s.coat)
        # masseter mass over the angle of the deep lower jaw (hyainailourine jaws are very deep)
        b.add(nh.ellipsoid(h(sx * 0.27, 0.02, -0.3), (0.15 * k, 0.3 * k, 0.2 * k)), s.coat)


if __name__ == "__main__":
    q.main(SPEC, extra=extra)
