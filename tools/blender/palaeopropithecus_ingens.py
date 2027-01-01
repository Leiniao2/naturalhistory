"""
Procedural Palaeopropithecus ingens (sloth lemur) (Madagascar, Holocene (subfossil)) for map colonies. Built with nh_primate.py (nh_pal_quad).

A sloth lemur of ~45-55 kg: very long arms and hook-shaped hands and feet for hanging upside
down beneath branches, short legs, a vestigial tail and a leaf-eating dentition, moving
slowly through the dry forests of western Madagascar.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/palaeopropithecus_ingens.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PalaeopropithecusIngens.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (PalaeopropithecusIngensRest.fbx), opt-in: default behaviour unchanged

SPEC = P.make(
    "Strep", "PalaeopropithecusIngensRest" if REST else "PalaeopropithecusIngens", 1.7,
    rest=REST,
    # rebuilt 2026-12-28 (model-iterate): the sloth lemur walking on the ground: forelimbs ~1.4x
    # the hind limbs (intermembral index ~140), so the shoulders stand high; long slender arms with
    # curled hook-like hands, short bowed hind legs, vestigial tail; an indriid head with a long,
    # tapering, slightly down-turned muzzle (projecting nasals), small forward orbits ringed by bony
    # tubes, small ears; grey coat with paler arms and chest and a dark face (Wikimedia
    # "Palaeopropithecus ingens" restoration; skulls of P. maximus; sifakas for soft tissue)
    length=0.44, shoulder=0.72, hip=0.48, width=0.13, depth=0.15, belly=1.02,
    fore_r=0.04, hind_r=0.05, shin=0.72, foot="hand", foot_r=0.04, toes=4, hock=0.1, stride=0.07,
    neck_len=0.1, neck_angle=8, neck_r=0.075,
    head_len=0.19, head_w=0.46, head_h=0.42,
    snout=0.6, snout_r=(0.22, 0.11), snout_flat=0.9, snout_tilt=22, jaw=0.85, jaw_r=0.22,
    eye=0.08, eye_pos=(0.19, -0.5, 0.1), eye_fwd=0.75, eye_sink=0.55, lid=0.2,
    iris=(0.55, 0.32, 0.08), orbit_rim=0.35, brow=0.45, brow_bar=True,
    ear=0.12, ear_shape="round", ear_cup=0.5, ear_turn=30,
    nose_pad=0.85, nostrils=0.22, nostril_style="side",
    tail_len=0.05, tail_r=0.03, tail_bush=0.0,
    coat=(0.57, 0.53, 0.47), back=(0.47, 0.44, 0.39), pale=(0.76, 0.73, 0.67), pale_amt=0.75,
    face_col=(0.42, 0.40, 0.37), muzzle_col=(0.14, 0.13, 0.12), nose_col=(0.06, 0.05, 0.05),
    voxel=0.0085, max_tris=12000,
)


def muzzle(b, L):
    """The long indriid muzzle as one tapering tube (the primate face's short-muzzle ellipsoids leave
    a waist on a muzzle this long), a deep jaw, and the curled hook hands on the forefeet."""
    s, h, k = L.s, L.h, L.s.head_len
    sr0, sr1 = s.snout_r
    pts = [h(*L.snout_pt(f)) for f in (-0.1, 0.35, 0.75, 1.0)]
    rr = [sr0 * k, (sr0 * 0.6 + sr1 * 0.4) * k, (sr0 * 0.25 + sr1 * 0.75) * k, sr1 * k]
    b.add(P.nh.tube(pts, rr, sides=14, scale_xy=(s.snout_flat, 1.0)), s.coat)
    j0 = P.Vector(L.snout_pt(0.05)) + P.Vector((0, 0.05, -sr0 * 0.7))
    j1 = P.Vector(L.snout_pt(0.85)) + P.Vector((0, 0, -sr1 * 0.7))
    b.add(P.nh.tube([h(*j0), h(*j1)], [s.jaw_r * 0.85 * k, sr1 * 0.7 * k], sides=12), s.coat)


if __name__ == "__main__":
    P.run(SPEC, extra=muzzle)
