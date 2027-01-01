"""
Procedural Pezosiren portelli (middle Eocene, ~50 Ma, Jamaica) for map colonies.
Built with nh_pal_quad.py.

The 'walking sea cow': an early sirenian about 2.1 m long that still had four short,
sturdy legs able to carry it on land, with a heavy barrel body of dense bone like a
small hippo, a thick tail and the down-turned, fleshy snout of a manatee for grazing
sea grass in shallow coastal water. Skin: grey-brown, wrinkled (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/pezosiren_portelli.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/PezosirenPortelli.fbx (--rest: PezosirenPortelliRest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
import nh_pal_pillar as P  # noqa: E402
import nh_face_post as fp  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (PezosirenPortelliRest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="PezosirenPortelliRest" if REST else "PezosirenPortelli",
    rest=REST,
    # ~2.1 m long (Domning 2001): a long, deep, heavy-ribbed barrel on short stout legs (hippo- or
    # pig-like), the belly low; a sirenian head with a down-turned, fleshy, bristly snout; a long,
    # thick, tapering tail without a fluke
    length=1.0, shoulder=0.76, hip=0.82, width=0.29, depth=0.27, belly=1.1,
    fore_r=0.08, hind_r=0.09, shin=0.82, foot="pad", foot_r=0.07, hock=0.0, stride=0.08,
    neck_len=0.14, neck_angle=0, neck_r=0.19,
    head_len=0.48, head_w=0.44, head_h=0.42, snout=0.6, snout_r=(0.36, 0.29), snout_flat=1.05, snout_tilt=45,
    head_tilt=8, jaw=0.5, jaw_r=0.2,
    ear=0.0, eye=0.05, eye_pos=(0.36, -0.20, 0.04), nose_col=(0.30, 0.28, 0.26),
    tail_len=0.72, tail_r=0.13, tail_angle=-30, tail_curl=-16, tail_bush=0.0,
    coat=(0.42, 0.40, 0.37), back=(0.32, 0.31, 0.29), pale=(0.58, 0.55, 0.50), pale_amt=0.6,
    skin=0.8, fur=0.2, voxel=0.014, max_tris=11000, ground=(0.55, 0.52, 0.40),
    # face rework 2026-12-14 (nh_pal_quad opt-in face params): sirenian face (Pezosiren skull; manatee
    # / dugong as the living face analogue): tiny deep-set eyes, small nostrils high on top of the
    # downturned snout, a fleshy upper-lip pad (oral disc) with bristles, no external ears
    eye_style="set", eye_sink=0.5, lid=0.3, iris=(0.07, 0.05, 0.04), brow=0.3,
    nostrils=0.16, nostril_style="slit", nostril_z=0.8, nostril_spread=0.8, lip=0.012, lip_r=0.06,
    lip_corner=0.35, face_res=1,
)

# REST: built from the lowered rest_spec() copy, so the whisker / paint anchors (fixed at module
# load, before nh_face_post's hook runs on the finished model) settle down with the rest of the
# head instead of staying at the standing pose's height (the cached-Layout-at-import-time gotcha,
# same as taeniolabis_taoensis.py).
L = q.Layout(q.rest_spec(SPEC) if SPEC.rest else SPEC)
k = SPEC.head_len
# stiff bristles (vibrissae) over the lip pad, short and dense (nh_face_post)
FACE = dict(
    whiskers=[dict(at=L.h(0.22, -0.86, -0.66), n=7, length=0.16 * k, r=0.003, col=(0.86, 0.83, 0.76), out=1.4,
                   fan=1.2, droop=0.3, row=0.06 * k),
              dict(at=L.h(0.10, -0.92, -0.74), n=6, length=0.14 * k, r=0.003, col=(0.86, 0.83, 0.76), out=0.6,
                   fan=1.0, droop=0.4, row=0.05 * k)],
    paint=[(L.h(0.0, -0.80, -0.66), (0.26 * k, 0.16 * k, 0.16 * k), (0.50, 0.47, 0.43), 0.7)],     # paler lip pad
)
fp.hook(FACE)


def extra(b, L):
    """A full barrel (no waist between shoulder and haunch), columnar legs, short toes.

    REST: both barrel-fill shells below are sized in units of Spec.depth (which rest_spec()
    never shrinks, unlike shoulder/hip) and are wider/deeper than the generic torso()'s own
    chest/mid/rump shells that rest_spec()'s drop was solved against, so once the body has
    settled low on folded legs they too need P.floor_z()'s clamp to keep their underside from
    punching through the ground (the same gotcha nh_pal_pillar.brisket() already guards against)."""
    s = L.s
    mid = L.sh.lerp(L.hp, 0.5)
    cz, rz = P.floor_z(mid.z - s.depth * 0.3, s.depth * 0.78, L)
    b.add(q.nh.ellipsoid((0, mid.y, cz), (s.width * 1.0, s.length * 0.45, rz)), s.coat)
    # the thick tail root runs on from the haunches (no collar)
    tz, trz = P.floor_z(L.hp.z - s.depth * 0.35, s.depth * 0.6, L)
    b.add(q.nh.ellipsoid((L.hp.x, L.hp.y + s.length * 0.22, tz), (s.width * 0.62, s.length * 0.25, trz)), s.coat)
    P.brisket(b, L, drop=0.15)
    P.neck_fill(b, L)
    P.pillar_legs(b, L, thick=0.95)
    P.toes(b, L, 4, 4, spread=0.8)
    lip_pad(b, L)


def lip_pad(b, L):
    """Sirenian face fused into one fleshy head: a rounded cranium running smoothly into the neck,
    full jowls, and the big bristly upper-lip pad of a manatee - two fleshy lobes split by a shallow
    cleft that wrap the downturned snout tip - over a small chin (lower lip)."""
    h, k, c = L.h, L.s.head_len, L.s.coat
    E = q.nh.ellipsoid
    b.add(E(h(0, 0.08, 0.02), (0.42 * k, 0.45 * k, 0.40 * k)), L.s.back)       # cranium
    b.add(E(h(0, 0.42, -0.04), (0.47 * k, 0.62 * k, 0.45 * k)), L.s.back)      # back of skull -> neck, no collar
    for sx in (-1, 1):
        b.add(E(h(sx * 0.22, -0.30, -0.26), (0.2 * k, 0.32 * k, 0.24 * k)), c)  # jowls
        b.add(E(h(sx * 0.16, -0.75, -0.60), (0.2 * k, 0.17 * k, 0.22 * k)), c)   # upper-lip lobes
    b.add(E(h(0, -0.52, -0.66), (0.16 * k, 0.2 * k, 0.11 * k)), c)             # chin / lower lip
    b.add(E(h(0, -0.36, 0.04), (0.24 * k, 0.36 * k, 0.24 * k)), c)             # nasal bridge (no stop)
    # thick sirenian neck: no collar between the big head and the chest
    s = L.s
    mid = (L.neck0 + L.head_c) * 0.5
    b.add(E(tuple(mid + q.Vector((0, s.depth * 0.1, 0))), (s.width * 0.78, s.neck_len * 1.6, s.depth * 0.78)), c)

if __name__ == "__main__":
    q.main(SPEC, extra=extra)
