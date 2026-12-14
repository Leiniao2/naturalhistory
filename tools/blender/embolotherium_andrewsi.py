"""
Procedural Embolotherium andrewsi (Mongolia, late Eocene, ~40-35 Ma) for map colonies. Built with nh_pal_quad.py.

A huge brontothere about 2.5 m at the shoulder. Instead of a forked horn its nasal
bones rose into one tall, broad, upturned bony shield above the snout, like a
battering ram, in front of a long skull; a hump over the shoulders, a barrel body
and pillar legs on broad feet. Skin: slate grey-brown, nearly hairless (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/embolotherium_andrewsi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EmbolotheriumAndrewsi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import math  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_pal_quad as q  # noqa: E402
import nh_pal_pillar as P  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

SHIELD = (0.46, 0.41, 0.36)       # skin-covered bone: the same hide as the face, a little darker

SPEC = q.Spec(
    name="EmbolotheriumAndrewsi",
    # shoulder ~2.5 m (Wikipedia); proportions after the Megacerops skeletal (Abel 1919) and AMNH
    # Embolotherium restorations: long legs (belly ~0.4 of height), deep broad trunk, withers hump,
    # long low skull carried low
    length=1.08, shoulder=1.24, hip=1.03, width=0.3, depth=0.31, hump=0.12, belly=1.05,
    fore_r=0.115, hind_r=0.13, shin=0.8, foot="pad", foot_r=0.1, hock=0.0, stride=0.08,
    neck_len=0.32, neck_angle=-30, neck_r=0.19,
    head_len=0.56, head_w=0.36, head_h=0.3, snout=0.8, snout_r=(0.24, 0.17), snout_flat=1.1, snout_tilt=8, head_tilt=-8,
    jaw=0.85, jaw_r=0.19, ear=0.11, ear_angle=35, eye=0.045, eye_pos=(0.3, -0.24, 0.04),
    tail_len=0.3, tail_r=0.04, tail_angle=-72, tail_tuft=0.03,
    coat=(0.50, 0.45, 0.40), back=(0.38, 0.34, 0.30), pale=(0.64, 0.59, 0.52), pale_amt=0.55, skin=0.7, fur=0.3,
    voxel=0.014, max_tris=16000, ground=(0.52, 0.48, 0.34),
    # face pass 2026-12-14 (nh_pal_quad opt-in face params; AMNH restoration, Osborn 1929 skull,
    # brontothere face as in Megacerops): small eyes set in under a brow, nostrils in a notch under
    # the shield root, a broad rhino-like upper lip, wide cheekbones, cupped pointed ears
    eye_style="set", eye_sink=0.5, lid=0.25, iris=(0.12, 0.08, 0.05), brow=0.6, cheek=0.13,
    nostrils=0.3, nostril_style="side", nostril_spread=1.7, nostril_z=0.5, nostril_back=0.1,
    lip=0.015, lip_r=0.05, lip_corner=0.1, face_res=1, ear_cup=0.5, ear_shape="point", ear_turn=30,
    ear_pos=(0.24, 0.1, 0.27),
)


def shield(b, L):
    """The nasal ram: the co-ossified nasals rise from the snout into one tall, broad, nearly
    vertical shield whose top stands above the eyes (E. andrewsi), skin-covered like the face,
    with a thick rounded rim and a notch in the top. Plus columnar legs, deep chest, toes."""
    k = L.s.head_len
    col = SHIELD
    # the plate: a flattened tube rising from the nasals, nearly as wide as the skull, thick at the
    # root and thinning to a rounded upper rim (scale_xy: thin front-to-back, wide side-to-side)
    # (Osborn 1929 skull, front view: narrow stem widening to a broad, U-topped paddle with a
    # median groove; height ~0.6-0.7 of skull length, rising from the front of the snout)
    pts = [L.h(0, -0.9, 0.05), L.h(0, -1.0, 0.44), L.h(0, -1.13, 0.82), L.h(0, -1.24, 1.06)]
    b.add(nh.tube(pts, [0.22 * k, 0.25 * k, 0.3 * k, 0.3 * k], sides=16, scale_xy=(0.62, 1.0)), col)
    for sx in (-1, 1):                                                                      # rounded upper corners
        b.add(nh.ellipsoid(L.h(sx * 0.14, -1.24, 1.06), (0.17 * k, 0.11 * k, 0.12 * k)), col)
    b.add(nh.ellipsoid(L.h(0, -0.9, 0.06), (0.25 * k, 0.25 * k, 0.2 * k)), col)           # thick base on the nasals
    b.add(nh.ellipsoid(L.h(0, -0.66, 0.12), (0.2 * k, 0.32 * k, 0.14 * k)), col)          # slope to the forehead
    # face: flaring cheekbones, a broad upper lip in front of the shield root, the lower lip set back
    c, E = L.s.coat, nh.ellipsoid
    for sx in (-1, 1):
        b.add(E(L.h(sx * 0.27, -0.3, -0.1), (0.1 * k, 0.26 * k, 0.12 * k)), c)
    b.add(E(L.h(0, -1.08, -0.3), (0.17 * k, 0.12 * k, 0.14 * k)), c)
    b.add(E(L.h(0, -1.15, -0.36), (0.07 * k, 0.07 * k, 0.08 * k)), c)
    b.add(E(L.h(0, -0.95, -0.36), (0.1 * k, 0.11 * k, 0.06 * k)), c)
    P.brisket(b, L, drop=0.22)
    P.neck_fill(b, L)
    P.pillar_legs(b, L)
    P.toes(b, L, 3, 3)

def surface(bm, L):
    """The nasal notch under the shield root, round the nostril."""
    q.sculpt(bm, L, (0.17, -0.96, -0.1), (0.08, 0.14, 0.07), -0.05, axis=(1, 0, 0), res=1)


if __name__ == "__main__":
    q.main(SPEC, extra=shield, surface=surface)
