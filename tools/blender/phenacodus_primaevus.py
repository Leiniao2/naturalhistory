"""
Procedural Phenacodus primaevus (a condylarth, North America, late Paleocene to early
Eocene, ~57-50 Ma) for map colonies. Built with nh_pal_quad.py.

Phenacodus is one of the best-known early hoofed mammals and stands near the ancestry of
the later ungulates: sheep-sized, about 1.5 m long, with a long low body, a long heavy
tail, fairly short legs ending in five toes tipped with small hooves (the middle one the
biggest), a short neck and a smallish head with a short face. Coat: olive brown with a
darker back and a pale belly (the real colour is unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/phenacodus_primaevus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PhenacodusPrimaevus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
import nh_pal_pillar as P  # noqa: E402

SPEC = q.Spec(
    name="PhenacodusPrimaevus",
    # ~1.5 m, up to 56 kg (Wikipedia); Cope / Osborn mount and Harder, Horsfall restorations:
    # a long, deep, arched trunk on fairly short legs, short thick neck, a moderately long head
    # with a blunt muzzle, five-toed hoofed feet and a long, heavy, tapering tail
    length=0.86, shoulder=0.6, hip=0.67, width=0.18, depth=0.21, belly=1.06, arch=0.06,
    fore_r=0.06, hind_r=0.078, shin=0.6, foot="hoof", foot_r=0.04, toes=5, hock=0.5, stride=0.08,
    neck_len=0.18, neck_angle=22, neck_r=0.1,
    head_len=0.3, head_w=0.34, head_h=0.38, snout=0.62, snout_r=(0.33, 0.2), snout_tilt=16, muzzle="carnivore",
    jaw=0.85, jaw_r=0.21,
    ear=0.26, ear_shape="point", ear_angle=18, eye=0.08, eye_pos=(0.3, -0.25, 0.15), nose_col=(0.14, 0.1, 0.08),
    tail_len=0.85, tail_r=0.08, tail_angle=-24, tail_curl=-12,
    coat=(0.45, 0.39, 0.27), back=(0.30, 0.25, 0.17), pale=(0.76, 0.70, 0.55), pale_amt=0.8,
    voxel=0.011, max_tris=12000, ground=(0.40, 0.44, 0.28),
    # face rework 2026-12-14 (nh_pal_quad opt-in face fields + face()/surface() below): generalised
    # ungulate face (Harder / Horsfall restorations, skull; pig / tapir-like muzzle as the analogue)
    eye_style="set", eye_fwd=0.1, eye_sink=0.45, lid=0.2, iris=(0.12, 0.08, 0.05), brow=0.55, cheek=0.1,
    nose_pad=0.6, nostrils=0.34, nostril_style="slit", nostril_spread=1.1, lip=0.006, lip_r=0.04, lip_corner=0.15, lip_col=(0.34, 0.29, 0.2),
    face_res=1, ear_cup=0.55, ear_turn=30,
)


def face(b, L):
    """Blunt, deep ungulate muzzle: rounded jowls / masseters under the eye, a deep upper lip
    hanging over the lower jaw toward the blunt nose, a lower jaw tucked under them."""
    c, h, k = L.s.coat, L.h, L.s.head_len
    E = q.nh.ellipsoid
    tip = q.Vector(L.snout_pt(1.0))
    for sx in (-1, 1):
        b.add(E(h(sx * 0.2, -0.22, -0.28), (0.12 * k, 0.26 * k, 0.22 * k)), c)        # jowl
        b.add(E(h(sx * 0.09, tip.y + 0.16, tip.z - 0.1), (0.08 * k, 0.2 * k, 0.09 * k)), c)  # upper-lip flews


def surface(bm, L):
    """A shallow stop between the eyes and flat muzzle sides."""
    q.sculpt(bm, L, (0, -0.42, 0.24), (0.15, 0.14, 0.1), -0.03, axis=(0, 0, 1), res=1)
    q.sculpt(bm, L, (0.22, -0.6, -0.12), (0.1, 0.22, 0.14), -0.04, axis=(1, 0, 0))


def extra(b, L):
    """Fuller chest and neck base (the trunk read too narrow); the face."""
    face(b, L)
    P.brisket(b, L, drop=0.15, size=0.85)
    P.neck_fill(b, L)


if __name__ == "__main__":
    q.main(SPEC, extra=extra, surface=surface)
