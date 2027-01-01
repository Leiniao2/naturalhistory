"""
Procedural Ailuravus macrurus (Messel, Germany, middle Eocene, ~47 Ma) for map colonies. Built with nh_pal_quad.py.

One of the largest early rodents, about 70 cm long of which more than half was a very long,
bushy tail. Squirrel-like build with clawed feet for climbing, a short rodent face with
small round ears and orange-faced, ever-growing gnawing incisors. It lived in the trees of
the Messel forest and ate leaves (leaf remains survive in its gut). Coat: warm red-brown
with a pale belly (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ailuravus_macrurus.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/AiluravusMacrurus.fbx (--rest: AiluravusMacrurusRest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_pal_quad as q  # noqa: E402
import nh_face_post as fp  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401
from mathutils import Vector, Euler  # noqa: E402,F401

REST = "--rest" in sys.argv   # lying-down pose (AiluravusMacrurusRest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="AiluravusMacrurusRest" if REST else "AiluravusMacrurus",
    rest=REST,
    length=0.38, shoulder=0.24, hip=0.29, width=0.095, depth=0.1, arch=0.03,
    fore_r=0.028, hind_r=0.04, shin=0.6, foot="paw", foot_r=0.025, toes=5, hock=0.4, stride=0.05,
    neck_len=0.08, neck_angle=30, neck_r=0.075,
    # skull ~9 cm of a 40 cm head-body (grube-messel.de): head_len 0.17 -> 0.14; arched nasal bridge
    head_len=0.14, head_w=0.5, head_h=0.43, snout=0.31, snout_r=(0.36, 0.26), snout_flat=1.15, snout_tilt=28, jaw=0.6, jaw_r=0.17,
    ear=0.3, ear_shape="round", ear_angle=25, eye_pos=(0.32, -0.2, 0.14), nose_col=(0.30, 0.19, 0.16),
    tail_len=0.0,  # the bushy tail is drawn by bushy_tail() below
    horns=[Horn(base=(0.035, -0.54, -0.27), direction=(0, -0.2, -1), length=0.14, radius=0.035, flat=0.7,
                color=(0.85, 0.55, 0.20), tip_color=(0.92, 0.66, 0.34))],
    coat=(0.55, 0.36, 0.22), back=(0.40, 0.26, 0.16), pale=(0.85, 0.78, 0.62), pale_amt=0.85,
    voxel=0.006, max_tris=8000, ground=(0.32, 0.40, 0.24),
    # face rework 2026-12-14 (nh_pal_quad opt-in face params): squirrel face (Sciurus as the living
    # look-alike): big dark eyes set in high on the side under a soft brow, short blunt muzzle with a
    # small nose pad and side nostrils, a short lip line over the incisors, rounded cupped ears upright
    eye=0.14, eye_style="set", eye_fwd=0.3, eye_sink=0.4, lid=0.15, iris=(0.06, 0.045, 0.035), brow=0.35,
    nose_pad=0.7, nostrils=0.2, nostril_style="side", lip=0.006, lip_corner=0.0, face_res=1, cheek=0.2,
    ear_cup=0.6, ear_w=0.4, ear_turn=30,
)

# REST: built from the lowered rest_spec() copy, so the paint / whisker anchors (fixed at module
# load, before nh_face_post's hook runs on the finished model) settle down with the rest of the
# head instead of staying at the standing pose's height (the cached-Layout-at-import-time gotcha).
L = q.Layout(q.rest_spec(SPEC) if SPEC.rest else SPEC)
k = SPEC.head_len
# squirrel face pattern: pale eye ring, pale lips and chin; long dark whiskers (nh_face_post)
FACE = dict(
    paint=[(L.h(0.31, -0.2, 0.14), (0.1 * k, 0.15 * k, 0.14 * k), (0.80, 0.66, 0.48), 0.55),     # pale eye ring
           (L.h(0.08, -0.52, -0.32), (0.12 * k, 0.16 * k, 0.1 * k), (0.88, 0.82, 0.68), 0.9)],       # pale lips / chin
    whiskers=[dict(at=L.h(0.12, -0.52, -0.18), n=5, length=0.55 * k, r=0.0008, col=(0.12, 0.1, 0.08),
                   fan=0.8, droop=0.1)],
)
fp.hook(FACE)

TAIL_LEN = 1.08      # 60 cm tail on a 40 cm head-body (grube-messel.de): tail 1.5 x head-body
TAIL_COL = (0.46, 0.30, 0.19)
TAIL_TIP = (0.30, 0.20, 0.13)


def bushy_tail(b, L):
    """The long bushy tail (soft-tissue outline preserved at Messel): a slim furred root widening
    into a long plume, wider than deep (hairs spread sideways), carried out behind nearly level -
    raised a little at the root, sagging through the middle and lifting at the tip (balance organ
    of a slow climber, not a squirrel's upright flag). Hair locks along both edges and the top
    break the outline so it reads as fur, not a sausage."""
    import math
    s = L.s
    root = L.hp + Vector((0, s.depth * 0.8, s.depth * 0.25))
    pts, n = [root], 16
    rr = []
    for i in range(n + 1):
        t = i / n
        rr.append(0.02 + 0.042 * math.sin(min(1.0, t * 1.5) * math.pi * 0.5) * (1.0 - 0.5 * max(0.0, t - 0.75) / 0.25))
    # relaxed: a short lift at the root, then the heavy plume sags in a soft arc toward the
    # ground, swinging off to one side, the end lying along the ground with a slight upturn
    for i in range(1, n + 1):
        t = i / n
        ang = math.radians(22 * (1 - t) ** 2 - 34 * t ** 1.2 + 30 * max(0.0, t - 0.8) / 0.2 * t)
        yaw = math.radians(28) * t * t
        p = pts[-1] + Vector((math.sin(yaw) * math.cos(ang), math.cos(yaw) * math.cos(ang), math.sin(ang))) * TAIL_LEN / n
        p.z = max(p.z, rr[i] * 0.8)
        pts.append(p)
    cols = [tuple(TAIL_COL[c] + (TAIL_TIP[c] - TAIL_COL[c]) * max(0.0, i / n - 0.5) * 2 for c in range(3)) for i in range(n + 1)]
    for i, (a, b2, ra, rb) in enumerate(zip(pts, pts[1:], rr, rr[1:])):
        b.add(nh.tube([tuple(a), tuple(b2)], [ra, rb], sides=14, scale_xy=(1.4, 0.85)), cols[i])
    b.add(nh.ellipsoid(tuple(pts[-1]), (rr[-1] * 1.25, rr[-1] * 1.1, rr[-1] * 0.8)), cols[-1])
    # soft hair lobes: overlapping flattened ellipsoids staggered along both edges and the top,
    # laid back along the tail, give the plume a fluffy scalloped outline (not spines)
    for i in range(1, n):
        t = i / n
        p, d = pts[i], (pts[i + 1] - pts[i]).normalized()
        yaw = math.atan2(d.z, math.hypot(d.x, d.y))
        head = -math.atan2(d.x, d.y)
        for k, (sx, sz) in enumerate(((1, 0.1), (-1, 0.1), (0.5, 0.7), (-0.5, 0.7))):
            if k >= 2 and i % 2:
                continue
            j = math.sin(i * 2.3 + k * 1.7)
            c = p + Vector((sx * rr[i] * (0.95 + 0.1 * j), 0.012 * j, sz * rr[i] * 0.55))
            q = nh.ellipsoid(tuple(c), (rr[i] * 0.55, rr[i] * 1.5, rr[i] * 0.42), subdivisions=2,
                             rotation=Euler((yaw, 0.0, head - 0.35 * sx)).to_matrix())
            b.add(q, cols[i])
    # fill the crease where the neck tube meets the shoulders (a dark notch behind the head)
    s_ = L.s
    mid = (L.neck0 + L.head_c) * 0.5 + Vector((0, s_.depth * 0.25, s_.depth * 0.15))
    b.add(nh.ellipsoid(tuple(mid), (s_.width * 0.85, s_.neck_len * 1.1, s_.depth * 0.7)), s_.back)


if __name__ == "__main__":
    q.main(SPEC, extra=bushy_tail)
