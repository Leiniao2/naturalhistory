"""
Procedural dire wolf (Aenocyon dirus, Pleistocene of the Americas) for map
colonies.

A wolf-like dog about as long as a large grey wolf but heavier (60-70 kg), with
a broader head, bigger teeth and stouter legs; DNA shows it was a separate
lineage from true wolves. Thick reddish-tawny coat (the ancient DNA points to a
warm-coloured coat), paler below, with pointed ears and a bushy tail.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/aenocyon_dirus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AenocyonDirus.fbx
"""

import math  # noqa: F401
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


def nose(mb, L, surf, size=0.022, col=(0.05, 0.04, 0.04)):
    """Dark nose pad at the tip of the muzzle."""
    p, _n = surf.hit(L.h(0.8, 0, 0.02), L.F)
    mb.add(nh.ellipsoid(tuple(p), (size, size * 0.72, size * 0.72), subdivisions=2), col)


SPEC = q.Spec(
    name="AenocyonDirus",
    leg_f=0.48, leg_h=0.50, length=0.66, girth=(0.15, 0.21), belly=0.9,
    hump=0.14, hump_y=-0.40,
    leg_r=(0.055, 0.058), leg_taper=0.62, foot="paw", stride=0.14,
    neck_len=0.17, neck_angle=26, neck_r=(0.15, 0.14),
    head_len=0.32, head_r=(0.12, 0.105), snout_r=(0.046, 0.054), head_pitch=10, cranium=1.15, jaw=1.25,   # big deep muzzle
    eye_t=0.40, eye_u=0.40,
    ears="point", ear_size=0.10, mane=0.05,
    tail_len=0.40, tail_r=0.08, tail_tuft=0.085, tail_droop=0.55,
    # reddish brown (inferred from its separate, warm-climate lineage: Perri et al. 2021), linear values
    coat=(0.44, 0.25, 0.12), dark=(0.24, 0.13, 0.06), pale=(0.66, 0.52, 0.36),
    mane_col=(0.22, 0.12, 0.06),
    pattern=q.combine(q.lower_legs((0.14, 0.09, 0.05), z1=0.40, amount=0.6),
                      q.face((0.58, 0.42, 0.28), t0=0.6, amount=0.45)),
    extra_details=nose,
    shag=0.009, voxel=0.014,
)

if __name__ == "__main__":
    q.main(SPEC)
