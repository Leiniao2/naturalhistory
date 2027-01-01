"""
Procedural Protoceras celer (South Dakota and Nebraska, early Oligocene, ~33-30 Ma) for map colonies. Built with nh_pal_quad.py.

A protoceratid, a deer-sized (about 1 m long) even-toed hoofed mammal related to camels.
Males carried three pairs of skin-covered bony knobs: a pair of tall plates on the tip of the
snout, a pair above the eyes and a pair at the back of the skull, plus short tusk-like
upper canines; females were hornless. Slender legs with two-toed hooves. Coat: fawn with a
pale belly (unknown). This model is a male.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/protoceras_celer.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProtocerasCeler.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_pal_quad as q  # noqa: E402
import nh_pal_pillar as P  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401
from mathutils import Vector  # noqa: E402,F401

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

BONE = (0.56, 0.44, 0.31)       # skin-covered (ossicone-like) knobs: coat-coloured root, worn paler tips
BONE_TIP = (0.78, 0.70, 0.58)
SKINHORN = (0.52, 0.40, 0.27)  # skin-covered maxillary plates: coat-coloured (Knight 1898)

SPEC = q.Spec(
    name="ProtocerasCelerRest" if REST else "ProtocerasCeler",
    rest=REST,
    length=0.6, shoulder=0.6, hip=0.64, width=0.14, depth=0.17,
    fore_r=0.042, hind_r=0.056, shin=0.5, foot="hoof", foot_r=0.025, hock=0.75, stride=0.08,
    neck_len=0.25, neck_angle=38, neck_r=0.08,
    head_len=0.25, head_w=0.34, head_h=0.36, snout=0.85, snout_r=(0.26, 0.15), snout_tilt=25, jaw=0.85, jaw_r=0.15,
    ear=0.26, ear_angle=35, eye=0.085, eye_pos=(0.3, -0.14, 0.07), nose_col=(0.12, 0.09, 0.08),
    tail_len=0.18, tail_r=0.03, tail_angle=-50,
    horns=[
        # snout-tip plates
        # (male skull, Wikipedia File:Protoceras_celer.jpg): tall, flat maxillary plates rising
        # from the snout in front of the eyes, splayed a little outward, broad blunt tops
        # (the maxillary plates themselves are built in plates() below: thin flat blades flaring at the top)
        # brow knobs
        Horn(base=(0.22, -0.22, 0.2), direction=(0.6, 0.1, 1), length=0.16, radius=0.065, tip=0.8, fuse=True,
             color=BONE, tip_color=BONE_TIP),
        # rear-skull horns
        # upright parietal knobs at the back of the skull
        Horn(base=(0.14, 0.2, 0.32), direction=(0.3, 0.25, 1), length=0.46, radius=0.08, tip=0.75, fuse=True,
             color=BONE, tip_color=BONE_TIP),
        # tusk-like canines
        Horn(base=(0.11, -0.72, -0.4), direction=(0.05, -0.15, -1), length=0.15, radius=0.03, color=(0.9, 0.86, 0.75)),
    ],
    coat=(0.62, 0.48, 0.32), back=(0.48, 0.36, 0.24), pale=(0.88, 0.82, 0.70), pale_amt=0.85, dark_legs=0.3,
    voxel=0.009, max_tris=12000, ground=(0.45, 0.45, 0.32),
    # face rework 2026-12-14 (nh_pal_quad opt-in face params): deer-like face (Protoceras skull, Knight
    # and Wikipedia restorations; muntjac / roe deer as the face analogue): big dark eyes set in high
    # under a brow, a small dark nose pad with side nostrils, a short lip line far forward, large
    # pointed cupped ears; the bony knobs stay in horns
    eye_style="set", eye_fwd=0.1, eye_sink=0.45, lid=0.2, iris=(0.07, 0.05, 0.04), brow=0.45,
    nose_pad=0.7, nostrils=0.28, nostril_style="side", nostril_spread=1.2, lip=0.01, lip_r=0.03, lip_corner=0.2,
    face_res=1, ear_cup=0.6, ear_shape="point", ear_w=0.34, ear_turn=30,
)

def extra(b, L):
    """A fuller chest and smooth, slender-but-solid legs (the stock legs read as sticks)."""
    P.brisket(b, L, drop=0.1, size=0.6)
    P.pillar_legs(b, L, thick=0.8)


def plates(mb, L, surf):
    """The male's maxillary plates (Protoceras skull, AMNH / Wikipedia File:Protoceras_celer.jpg): two thin,
    flat, skin-covered blades rising from the middle of the snout in front of the eyes, about as tall as
    the snout is deep, splayed a little outward, widening to a broad rounded top. Built as crisp
    blades (a fused voxel surface loses anything this thin)."""
    import math as _m
    from mathutils import Matrix as _M
    k = L.s.head_len
    H, W, T = 0.46 * k, 0.085 * k, 0.022 * k
    for sx in (-1, 1):
        bm = nh.uv_ellipsoid((0, 0, 0), (T, W, H / 2), segments=18, rings=14)
        for v in bm.verts:
            t = (v.co.z / (H / 2) + 1.0) / 2.0                  # 0 root .. 1 top
            v.co.y *= 0.6 + 0.9 * _m.sin(min(t, 0.85) / 0.85 * _m.pi / 2)  # flaring blade, rounded top
            v.co.x *= 1.0 - 0.45 * t                              # thinner toward the edge
            v.co.z += H / 2
        up = L.hv(sx * 0.32, 0.08, 1.0)
        rot = up.to_track_quat("Z", "Y").to_matrix().to_4x4()
        nh.transform(bm, rot)
        base = Vector(L.h(sx * 0.10, -0.60, 0.02)) - up * 0.10 * k
        nh.transform(bm, _M.Translation(base))
        top = base + up * H

        def col(co, n, base=base, top=top):
            f = max(0.0, min(1.0, (Vector(co) - base).dot(top - base) / (top - base).length_squared))
            return nh.lerp(SKINHORN, BONE_TIP, nh.smoothstep(0.55, 1.0, f) * 0.6)
        mb.add(bm, col)


if __name__ == "__main__":
    q.main(SPEC, extra=extra, more=plates)
