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

SPEC = q.Spec(
    name="SimbakubwaKutokaafrika",
    # Anton's size figure (Borths & Stevens 2019): back ~1.2 m, head-body ~2.7 m, belly clearance ~0.42 of
    # the back height, trunk depth ~0.57 of it, head ~0.25 of head-body; the back is nearly level.
    length=0.76, shoulder=0.84, hip=0.78, width=0.18, depth=0.215, belly=1.0, arch=0.025,
    fore_r=0.085, hind_r=0.096, shin=0.62, foot="paw", foot_r=0.068, toes=5, hock=0.3, stride=0.1,
    neck_len=0.24, neck_angle=40, neck_r=0.15,
    # deep, broad hyainailourine skull (Megistotherium: 66 cm long, 47 cm across the zygomatic arches),
    # blunt deep muzzle, heavy lower jaw
    head_len=0.37, head_w=0.42, head_h=0.42, snout=0.58, snout_r=(0.33, 0.23), snout_flat=0.78, snout_tilt=10,
    jaw=0.88, jaw_r=0.2,
    ear=0.15, ear_shape="round", ear_angle=30, eye=0.05, eye_pos=(0.34, -0.36, 0.14), nose_col=None,
    tail_len=0.74, tail_r=0.07, tail_angle=-55, tail_curl=45,
    # laterally compressed upper canines (~20 cm long in life)
    horns=[Horn(base=(0.12, -0.7, -0.25), direction=(0.03, -0.1, -1), length=0.15, radius=0.038, flat=0.6,
                color=(0.9, 0.86, 0.75))],
    coat=(0.50, 0.41, 0.31), back=(0.30, 0.24, 0.18), pale=(0.72, 0.65, 0.54), pale_amt=0.65, dark_legs=0.45,
    stripes=7, stripe_col=(0.24, 0.19, 0.14), stripe_amt=0.2,
    voxel=0.013, max_tris=16000, ground=(0.50, 0.48, 0.32),
)


def extra(b, L):
    """Sagittal crest along the top of the cranium (big temporalis muscles) and heavy zygomatic cheeks."""
    s, h, k = L.s, L.h, L.s.head_len
    b.add(nh.tube([h(0, 0.38, 0.2), h(0, 0.05, 0.38), h(0, -0.3, 0.3)], [0.1 * k, 0.12 * k, 0.06 * k], sides=10,
                  scale_xy=(0.7, 1.0)), s.coat)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(sx * 0.3, 0.02, -0.1), (0.16 * k, 0.26 * k, 0.15 * k)), s.coat)


def more(mb, L, surf):
    """A modest dark nose pad on the blunt muzzle tip (the builder's nose_col pad reads as a ball here)."""
    s, k = L.s, L.s.head_len
    tip = Vector(L.h(*(L.snout_pt(1.0) + Vector(L.snout_dir()) * 1.0 + Vector((0, 0, 0.06)))))
    p, n = surf.hit(tip, Vector(L.h(*(L.snout_pt(0.6) + Vector((0, 0, 0.06))))) - tip)
    r = 0.13 * k
    mb.add(nh.ellipsoid(tuple(p - n * r * 0.15), (r * 0.8, r * 0.3, r * 0.5), subdivisions=2), (0.07, 0.055, 0.05))


if __name__ == "__main__":
    q.main(SPEC, extra=extra, more=more)
