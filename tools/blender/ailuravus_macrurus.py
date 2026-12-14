"""
Procedural Ailuravus macrurus (Messel, Germany, middle Eocene, ~47 Ma) for map colonies. Built with nh_pal_quad.py.

One of the largest early rodents, about 70 cm long of which more than half was a very long,
bushy tail. Squirrel-like build with clawed feet for climbing, a short rodent face with
small round ears and orange-faced, ever-growing gnawing incisors. It lived in the trees of
the Messel forest and ate leaves (leaf remains survive in its gut). Coat: warm red-brown
with a pale belly (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ailuravus_macrurus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AiluravusMacrurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_pal_quad as q  # noqa: E402
import nh_face_post as fp  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401
from mathutils import Vector  # noqa: E402,F401

SPEC = q.Spec(
    name="AiluravusMacrurus",
    length=0.38, shoulder=0.25, hip=0.28, width=0.095, depth=0.1, arch=0.03,
    fore_r=0.028, hind_r=0.04, shin=0.6, foot="paw", foot_r=0.025, toes=5, hock=0.4, stride=0.05,
    neck_len=0.08, neck_angle=30, neck_r=0.075,
    head_len=0.17, head_w=0.44, head_h=0.42, snout=0.36, snout_r=(0.3, 0.22), snout_tilt=25, jaw=0.6, jaw_r=0.16,
    ear=0.3, ear_shape="round", ear_angle=25, eye_pos=(0.32, -0.2, 0.14), nose_col=(0.15, 0.1, 0.09),
    tail_len=0.0,  # the bushy tail is drawn by bushy_tail() below
    horns=[Horn(base=(0.035, -0.54, -0.27), direction=(0, -0.2, -1), length=0.14, radius=0.035, flat=0.7,
                color=(0.85, 0.55, 0.20), tip_color=(0.92, 0.66, 0.34))],
    coat=(0.55, 0.36, 0.22), back=(0.40, 0.26, 0.16), pale=(0.85, 0.78, 0.62), pale_amt=0.85,
    voxel=0.006, max_tris=9000, ground=(0.32, 0.40, 0.24),
    # face rework 2026-12-14 (nh_pal_quad opt-in face params): squirrel face (Sciurus as the living
    # look-alike): big dark eyes set in high on the side under a soft brow, short blunt muzzle with a
    # small nose pad and side nostrils, a short lip line over the incisors, rounded cupped ears upright
    eye=0.12, eye_style="set", eye_fwd=0.3, eye_sink=0.4, lid=0.15, iris=(0.06, 0.045, 0.035), brow=0.35,
    nose_pad=0.7, nostrils=0.2, nostril_style="side", lip=0.006, lip_corner=0.0, face_res=1, cheek=0.1,
    ear_cup=0.6, ear_w=0.4, ear_turn=30,
)

L = q.Layout(SPEC)
k = SPEC.head_len
# squirrel face pattern: pale eye ring, pale lips and chin; long dark whiskers (nh_face_post)
FACE = dict(
    paint=[(L.h(0.31, -0.2, 0.14), (0.1 * k, 0.15 * k, 0.14 * k), (0.80, 0.66, 0.48), 0.55),     # pale eye ring
           (L.h(0.08, -0.52, -0.32), (0.12 * k, 0.16 * k, 0.1 * k), (0.88, 0.82, 0.68), 0.9)],       # pale lips / chin
    whiskers=[dict(at=L.h(0.12, -0.52, -0.18), n=5, length=0.55 * k, r=0.0008, col=(0.12, 0.1, 0.08),
                   fan=0.8, droop=0.1)],
)
fp.hook(FACE)

TAIL_LEN = 0.78
TAIL_COL = (0.48, 0.32, 0.20)


def bushy_tail(b, L):
    """A squirrel-like bushy tail: a slim root that widens quickly into a long plume, flattened
    side to side less than top to bottom (the hairs spread sideways, so it is wider than deep),
    held out behind and rising in a gentle S, the rounded tip curling back. The builder's
    tail_bush made a uniform round sausage, fattest at the tip."""
    import math
    s = L.s
    root = L.hp + Vector((0, s.depth * 0.8, s.depth * 0.3))
    pts, n = [root], 14
    for i in range(1, n + 1):
        t = i / n
        ang = math.radians(10 + 45 * math.sin(t * math.pi * 0.9) - 25 * t ** 3)
        pts.append(pts[-1] + Vector((0, math.cos(ang), math.sin(ang))) * TAIL_LEN / n)
    rr = []
    for i in range(n + 1):
        t = i / n
        rr.append(0.022 + 0.05 * math.sin(min(1.0, t * 1.6) * math.pi * 0.5) * (1.0 - 0.55 * max(0.0, t - 0.7) / 0.3))
    for a, b2, ra, rb in zip(pts, pts[1:], rr, rr[1:]):
        b.add(nh.tube([tuple(a), tuple(b2)], [ra, rb], sides=14, scale_xy=(1.35, 0.85)), TAIL_COL)
    b.add(nh.ellipsoid(tuple(pts[-1]), (rr[-1] * 1.2, rr[-1], rr[-1] * 0.85)), TAIL_COL)


if __name__ == "__main__":
    q.main(SPEC, extra=bushy_tail)
