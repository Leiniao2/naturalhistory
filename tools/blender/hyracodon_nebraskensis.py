"""
Procedural Hyracodon nebraskensis (North America, late Eocene to Oligocene, ~35-30 Ma) for map colonies. Built with nh_pal_quad.py.

A "running rhinoceros", hornless and pony-sized (about 1.5 m long): slim,
long legs with three-toed hooved feet built for speed on open plains, a fairly
long neck, a big, deep head, small ears and a short tail. Coat: tawny brown with
a darker back and pale belly (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hyracodon_nebraskensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HyracodonNebraskensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
import nh_pal_pillar as P  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="HyracodonNebraskensisRest" if REST else "HyracodonNebraskensis",
    rest=REST,
    length=0.74, shoulder=0.8, hip=0.83, width=0.17, depth=0.2, arch=0.01, belly=1.05,
    fore_r=0.054, hind_r=0.07, shin=0.5, foot="hoof", foot_r=0.03, hock=0.75, stride=0.12,
    neck_len=0.36, neck_angle=40, neck_r=0.095,
    head_len=0.32, head_w=0.34, head_h=0.42, snout=0.74, snout_r=(0.4, 0.22), snout_tilt=24, muzzle="carnivore", jaw=0.85, jaw_r=0.25,
    ear=0.28, ear_angle=14, eye=0.075, eye_pos=(0.3, -0.18, 0.13),
    tail_len=0.38, tail_r=0.028, tail_angle=-62, tail_tuft=0.022,
    coat=(0.60, 0.47, 0.32), back=(0.42, 0.32, 0.22), pale=(0.86, 0.79, 0.66), dark_legs=0.45,
    muzzle_col=(0.44, 0.35, 0.26), skin=0.3, voxel=0.011, max_tris=12000, ground=(0.50, 0.48, 0.32),
    # face rework 2026-12-14 (nh_pal_quad opt-in face params): horse-like face (Hyracodon skull, Knight /
    # Wikipedia restorations; horse as the face analogue): eyes high and far back under a brow, big
    # masseter jowls, a long straight face, slit nostrils on a soft muzzle with a fused upper lip,
    # short gape, cupped pointed ears
    eye_style="set", eye_fwd=0.1, eye_sink=0.45, lid=0.2, iris=(0.12, 0.08, 0.05), brow=0.5,
    nostrils=0.28, nostril_style="slit", nostril_spread=1.3, nostril_z=0.15, lip=0.012, lip_r=0.04, lip_corner=0.2,
    face_res=1, ear_cup=0.6, ear_shape="round", ear_w=0.42, ear_turn=30,
)


def extra(b, L):
    """A deeper neck base merging into the chest (the restorations show a thick, horse-like neck)."""
    s, c, h = L.s, L.s.coat, L.h
    d = s.depth
    p0 = L.sh + q.Vector((0, -d * 0.7, d * 0.1))
    p2 = q.Vector(h(0, 0.25, -0.3))
    p1 = p0 * 0.55 + p2 * 0.45
    b.add(q.nh.tube([tuple(p0), tuple(p1), tuple(p2)], [d * 0.55, s.neck_r * 0.85, s.neck_r * 0.6], sides=12), c)
    n0 = L.sh + q.Vector((0, -d * 0.2, d * 0.85))
    n2 = q.Vector(h(0, 0.3, 0.15))
    b.add(q.nh.tube([tuple(n0), tuple(n0 * 0.5 + n2 * 0.5), tuple(n2)],
                    [s.neck_r * 0.8, s.neck_r * 0.7, s.neck_r * 0.55], sides=12), c)
    P.brisket(b, L, drop=0.1, size=0.75)
    face(b, L)


def face(b, L):
    """Horse-like head: big rounded masseter jowls under and behind the eyes, a flat-sided face that
    narrows to a soft, deep, rounded muzzle (the lips) at the front."""
    c, h, k = L.s.coat, L.h, L.s.head_len
    E = q.nh.ellipsoid
    for sx in (-1, 1):
        b.add(E(h(sx * 0.19, -0.02, -0.28), (0.13 * k, 0.28 * k, 0.26 * k)), c)     # jowl / masseter
    b.add(E(h(0, -0.86, -0.38), (0.16 * k, 0.15 * k, 0.17 * k)), L.s.muzzle_col or c)   # soft muzzle


def surface(bm, L):
    """Light skin folds of a thin-skinned runner: behind the elbow, before the thigh, on the neck."""
    sy, hy = L.sh.y, L.hp.y
    k = L.s.shoulder
    big, w = 0.008, 0.012
    q.skin_fold(bm, [(sy + 0.07, k * 0.92), (sy + 0.08, k * 0.72), (sy + 0.04, k * 0.56)], big, w, x_min=0.04)
    q.skin_fold(bm, [(hy - 0.08, k * 0.9), (hy - 0.12, k * 0.7), (hy - 0.09, k * 0.56)], big, w, x_min=0.04)
    for i in range(3):
        f = 0.3 + i * 0.2
        p = L.neck0 + (q.Vector(L.h(0, 0.15, -0.05)) - L.neck0) * f
        q.skin_fold(bm, [(p.y - 0.03, p.z + 0.09), (p.y + 0.01, p.z - 0.1)], big * 0.5, w * 0.8, lip=0.3)


if __name__ == "__main__":
    q.main(SPEC, extra=extra, surface=surface)
