"""
Procedural Eucalyptocrinites crassus (a large camerate crinoid - a sea lily - from the
Silurian reefs of North America)
for map colonies (Fixed).

A heavy, armoured sea lily: a long, round stem of disc-like columnals anchored by roots;
a big, bowl-shaped cup (calyx) of thick, rigid, knobbly plates; and ten arms which,
when closed, packed upright into ten slots round a tall, stout central column (the
anal tube) to form a tight, ribbed, bud-like crown with the tube's tip poking out at
the top. When feeding, the arms opened out, their fine side branches (pinnules)
forming a filter. Pinkish-grey stem and cup, paler arms.
Fixed style: pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/eucalyptocrinites_crassus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EucalyptocrinitesCrassus.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_ord_echino as ec  # noqa: E402

NAME = "EucalyptocrinitesCrassus"
STEM = (0.64, 0.56, 0.54)
STEM_DARK = (0.40, 0.33, 0.32)
CUP = (0.58, 0.48, 0.46)
CUP_DARK = (0.36, 0.28, 0.27)
ARM = (0.80, 0.70, 0.64)
ARM_DARK = (0.50, 0.40, 0.38)
TUBE = (0.52, 0.42, 0.40)

STEM_H = 0.85
CAL_H = 0.24      # conical calyx
PACK_H = 0.52     # arm pack above the calyx
R_TOP = 0.17      # crown radius at the calyx rim


def lathe(rows, sides, radial, color):
    """Closed surface of revolution: rows = [(z, r)], radial(a, t) -> radius multiplier."""
    bm = bmesh.new()
    rings = []
    n = len(rows)
    for i, (z, r) in enumerate(rows):
        t = i / (n - 1)
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            rr = r * radial(a, t)
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)))
        rings.append(ring)
    for ra, rb in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([ra[k], ra[j], rb[j], rb[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def build():
    mb = nh.MeshBuilder()
    rng = random.Random(5)

    # holdfast: a spreading, dendritic root system lying on the sea floor (the famous
    # E. crassus holdfast slabs of Indiana: roots branching out ~3-4 stem lengths... here ~0.4)
    def root(p, d, L, r, level):
        q = p + d * L
        q.z = 0.008 + r * 0.4
        mb.add(nh.tube([p, p.lerp(q, 0.5) + Vector((0, 0, 0.004)), q], [r, r * 0.85, r * 0.7 if level < 3 else 0.0],
                       sides=5), STEM_DARK)
        if level < 3:
            for sg in (-1, 1):
                a = math.atan2(d.y, d.x) + sg * rng.uniform(0.35, 0.65)
                arm_d = Vector((math.cos(a), math.sin(a), 0))
                root(q, arm_d, L * 0.68, r * 0.62, level + 1)
    for k in range(5):
        a = k / 5 * math.tau + 0.4
        root(Vector((0, 0, 0.03)), Vector((math.cos(a), math.sin(a), 0)), 0.15, 0.028, 0)
    mb.add(nh.uv_ellipsoid((0, 0, 0.03), (0.06, 0.06, 0.04), 12, 6), STEM_DARK)

    # stem: round, of disc columnals, slightly flexed
    pts = [Vector((0.04 * math.sin(t * 2.0), 0.02 * math.sin(t * 1.4), 0.03 + (STEM_H - 0.03) * t))
           for t in [i / 14 for i in range(15)]]
    mb.add(nh.tube(pts, [0.04] * 15, sides=12),
           lambda co, n: STEM_DARK if math.cos(co.z * 150.0) > 0.55 else STEM)
    top = pts[-1]

    # calyx: an inverted cone of thick, knobbly plates (lower third of the crown)
    def cup_col(co, n):
        d = noise.voronoi(co * 55.0, distance_metric="DISTANCE", exponent=2.5)[0]
        return nh.lerp(CUP_DARK, CUP, nh.smoothstep(0.0, 0.22, d[1] - d[0]))
    zc = top.z - 0.01
    cal_rows = [(zc + CAL_H * t, 0.042 + (R_TOP * 0.95 - 0.042) * (t ** 0.8)) for t in [i / 8 for i in range(9)]]

    def cal_r(a, t):
        return 1.0 + 0.04 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, t * 4)))
    cal = lathe(cal_rows, 40, cal_r, None)
    for v in cal.verts:
        v.co.x += top.x
        v.co.y += top.y
    mb.add(cal, cup_col)

    # closed arm pack: ten arms, each a pair of biserial rows, packed round the anal tube into a
    # ribbed spindle that tapers to a blunt tip (Massey Shale crowns, refs: ~20 ribs)
    z0 = zc + CAL_H - 0.03
    prof = []
    for i in range(14):
        t = i / 13
        r = R_TOP * (1.0 + 0.08 * math.sin(math.pi * t * 0.8)) * (1.0 - t ** 2.2) ** 0.55
        prof.append((z0 + PACK_H * t, max(r, 0.012)))

    def ribs(a, t):
        rib = abs(math.cos(a * 10.0))             # 20 ribs, deep groove between each pair of arms
        pair = 0.5 + 0.5 * math.cos(a * 10.0 * 2.0)
        fade = min(1.0, t / 0.12)
        return 1.0 - fade * (0.07 * (1.0 - rib ** 0.5) + 0.02 * (1.0 - pair) * (1 - t))

    def arm_col(co, n):
        a = math.atan2(co.y - top.y, co.x - top.x)
        rib = abs(math.cos(a * 10.0))
        c = nh.lerp(ARM_DARK, ARM, rib ** 0.6)
        return nh.lerp(c, ARM_DARK, 0.35 * nh.smoothstep(0.75, 1.0, math.cos((co.z - z0) * 220.0)))
    pack = lathe(prof, 80, ribs, None)
    for v in pack.verts:
        v.co.x += top.x
        v.co.y += top.y
    mb.add(pack, arm_col)
    # tip of the anal tube poking out of the top
    tip = Vector((top.x, top.y, z0 + PACK_H - 0.02))
    mb.add(nh.tube([tip, tip + Vector((0, 0, 0.05))], [0.028, 0.018], sides=10), TUBE)

    obj = mb.to_object(NAME, roughness=0.6)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.40, 0.39, 0.35), background=(0.05, 0.14, 0.18), views=((30, 25), (0, 70), (-90, 5)))
