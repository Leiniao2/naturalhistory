"""
Procedural Livyatan melvillei (Late Miocene, about 10-5 Ma; Pisco Formation of Peru, also
Chile, Argentina, South Africa, Australia, California) for map colonies: a macroraptorial
sperm whale about 13.5-17.5 m long (about 14.6 m on average).

A sperm-whale body (deep, round-sectioned trunk, a low dorsal hump with knuckles behind it,
short broad paddle flippers, broad thick triangular flukes, wrinkled skin), but a much shorter
head than the modern sperm whale (17-22 % of the length instead of 25-33 %), blunt and broad
over the deep, wide supracranial basin, and a robust lower jaw nearly as long as the snout
instead of a narrow underslung rod. Both jaws carry huge conical teeth (18 upper, 22 lower in
life; up to 36 cm), shown with the mouth slightly open. The lower jaw is marked
(nh_model.mark_jaw) so the game swings it wide on each bite.
Colour is inferred from Physeter: dark slate grey, paler belly, pale lips.

Reuses the cetacean loft from delphinus_delphis.py (as balaenoptera_musculus.py does) with
sperm-whale proportions; the lower jaw is its own loft, fused to the body at the gape's corner.
Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/livyatan_melvillei.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LivyatanMelvillei.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Matrix, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import delphinus_delphis as dd  # noqa: E402

BACK = (0.24, 0.26, 0.30)      # dark slate grey (inferred from Physeter)
FLANK = (0.34, 0.36, 0.40)
BELLY = (0.56, 0.57, 0.60)
LIP = (0.80, 0.80, 0.78)       # pale lips and chin, as in sperm whales
MOUTH = (0.62, 0.40, 0.40)
MOUTH_DEEP = (0.36, 0.20, 0.22)
TOOTH = (0.93, 0.89, 0.78)
EYE_SKIN = (0.16, 0.17, 0.19)

# 1.0 + 0.98 = about 2 units long. Head (snout tip to the gape's corner) about 0.38 = 19 % of length.
# 2026-12-28: rounder, bullet-nosed snout in top view (LivyatanJF), was a flat front wall
# (0.070/0.092/0.108 at y -0.995/-0.985/-0.965)
dd.HALF_W = [(-1.0, 0.020), (-0.99, 0.054), (-0.975, 0.077), (-0.95, 0.095), (-0.91, 0.110), (-0.86, 0.124),
             (-0.76, 0.135), (-0.64, 0.146), (-0.48, 0.158), (-0.28, 0.162), (-0.05, 0.150), (0.18, 0.122),
             (0.38, 0.090), (0.55, 0.060), (0.68, 0.040), (0.76, 0.029), (0.80, 0.025)]
# 2026-12-28: the head's top line slopes down to a blunt, rounded snout (LivyatanJF, Livyatan_melvillei.jpg
# restorations: dome highest over the eyes, not a level Physeter box); was 0.084/0.100/0.112/0.122/0.132 at
# y -0.985..-0.76
dd.HALF_H_TOP = [(-1.0, 0.012), (-0.99, 0.034), (-0.975, 0.050), (-0.95, 0.063), (-0.92, 0.075), (-0.86, 0.095),
                 (-0.76, 0.120), (-0.62, 0.148), (-0.45, 0.166), (-0.25, 0.172), (-0.02, 0.163), (0.18, 0.138),
                 (0.38, 0.108), (0.55, 0.084), (0.68, 0.060), (0.76, 0.042), (0.80, 0.032)]
# the head's underside is the palate (shallow); behind the gape's corner the throat and belly deepen
# (face rework: the palate / mouth line now runs level to slightly rising toward the gape's corner, as in
# the restorations, and the throat drops steeply right behind the corner so the deep lower jaw blends into it)
dd.HALF_H_BOT = [(-1.0, 0.018), (-0.99, 0.034), (-0.96, 0.044), (-0.86, 0.048), (-0.74, 0.040), (-0.66, 0.031),
                 (-0.635, 0.031), (-0.60, 0.105), (-0.56, 0.145), (-0.47, 0.162), (-0.30, 0.185), (-0.08, 0.180), (0.15, 0.148), (0.35, 0.100),
                 (0.52, 0.082), (0.66, 0.060), (0.76, 0.040), (0.80, 0.030)]
dd.CENTER_Z = [(-1.0, 0.030), (-0.80, 0.025), (-0.60, 0.010), (-0.30, 0.0), (0.80, -0.005)]
dd.Y_MELON = -2.0

# the gape: hinge (corner of the mouth) and the lower jaw's resting gape
HINGE_Y = -0.635
GAPE = math.radians(9.0)
JAW_TIP_Y = -0.982
UPPER_TEETH, LOWER_TEETH = 9, 11     # per side (18 and 22 in all)


def palate_z(y):
    return dd.zc(y) - dd.hb(y)


def head_lift(y):
    """How far the head's widest line sits above the body's centre line: the head is a rounded
    shield in front view (broad dome over the spermaceti basin, cheeks tapering a little down to
    the lips), not a dome over a flat ledge."""
    return 0.045 * nh.smoothstep(-0.50, -0.68, y)


def head_section(y, a):
    """Body section; over the head the equator is lifted by head_lift and the lower half is a
    boxy superellipse whose walls taper down to the lip (as wide as the lower jaw's rim)."""
    c, s = math.cos(a), math.sin(a)
    k = nh.smoothstep(-0.50, -0.66, y)   # 1 over the head
    lift = head_lift(y)
    zc, top, bot = dd.zc(y) + lift, dd.ht(y) - lift, dd.hb(y) + lift
    if s >= 0:
        x = dd.w(y) * math.copysign(abs(c) ** (2.0 / 2.1), c)
        return Vector((x, y, zc + top * abs(s) ** (2.0 / 2.1)))
    n = 2.1 + 2.6 * k
    lip = min(1.0, jaw_w(min(y, HINGE_Y)) / max(dd.w(min(y, HINGE_Y)), 1e-4) * 0.98)
    taper = 1.0 - k * (1.0 - lip) * abs(s) ** 1.6
    x = dd.w(y) * math.copysign(abs(c) ** (2.0 / n), c) * taper
    return Vector((x, y, zc - bot * abs(s) ** (2.0 / n)))


HINGE = Vector((0.0, HINGE_Y, palate_z(HINGE_Y) + 0.004))
EYE_Y, EYE_Z = -0.605, HINGE.z + 0.052   # just behind and above the gape's corner


def jaw_rot(p):
    """Swing a closed-jaw point down about the hinge by GAPE (the tip drops)."""
    f = p - HINGE
    c, s = math.cos(GAPE), math.sin(GAPE)
    # forward is -y: the tip (more negative y) goes down
    return HINGE + Vector((f.x, f.y * c - f.z * s, f.z * c + f.y * s))


# lower jaw, closed: top surface along the palate, a deep robust U in section
def jaw_w(y):
    u = (y - JAW_TIP_Y) / (HINGE_Y - JAW_TIP_Y)   # 0 tip .. 1 hinge
    return dd.w(y) * (0.92 + 0.12 * math.sqrt(max(0.0, min(1.0, u)))) * (0.80 + 0.20 * min(1.0, max(0.0, u * 8)))


def jaw_d(y):
    u = (y - JAW_TIP_Y) / (HINGE_Y - JAW_TIP_Y)
    return 0.050 + 0.058 * max(0.0, min(1.0, u)) ** 0.8


def jaw_point(y, a, n=2.3):
    c, s = math.cos(a), math.sin(a)
    x = jaw_w(y) * math.copysign(abs(c) ** (2.0 / (3.4 if s >= 0 else 3.0)), c)
    top = palate_z(y) - 0.002
    hz = 0.012 if s >= 0 else jaw_d(y)
    z = top + hz * math.copysign(abs(s) ** (2.0 / n), s)
    return jaw_rot(Vector((x, y, z)))


def lower_jaw():
    return dd.loft(JAW_TIP_Y, HINGE_Y + 0.06, 76, 52, jaw_point)


def mouth_fill():
    """The inside of the mouth (tongue, floor and the back of the gape) so the open mouth reads
    pink and closed at the corner instead of see-through."""
    y0, y1 = JAW_TIP_Y + 0.07, HINGE_Y + 0.012

    def pt(y, a):
        u = (y - y0) / (y1 - y0)
        c, s = math.cos(a), math.sin(a)
        lo = jaw_point(y, math.pi / 2).z - 0.012
        hi = nh.lerp((lo + 0.022,), (palate_z(y) + 0.008,), nh.smoothstep(0.02, 0.25, u))[0]
        x = jaw_w(y) * 0.78 * math.copysign(abs(c) ** (2.0 / 3.0), c)
        return Vector((x, y, (lo + hi) / 2 + (hi - lo) / 2 * math.copysign(abs(s) ** (2.0 / 2.6), s)))
    return dd.loft(y0, y1, 30, 28, pt)


def dorsal():
    """The low, rounded-triangular dorsal hump about two-thirds of the way back."""
    base_z = lambda y: dd.zc(y) + dd.ht(y) - 0.02  # noqa: E731
    front, back = (0.20, base_z(0.20)), (0.44, base_z(0.44))
    apex = (0.34, dd.zc(0.34) + dd.ht(0.34) + 0.030)
    pts = [front] + dd.curve(front, apex, 0.05, 8) + dd.curve(apex, back, 0.04, 6) + [back]
    pts += dd.curve(back, front, 0.0, 4)[1:]
    th = [0.05 for _p in pts]
    return dd.fin_slab(pts, th, lambda u, v: (Vector((0.0, u, v)), Vector((1.0, 0.0, 0.0))))


def flipper(sign):
    """Short, broad, spatulate pectoral flipper with a rounded tip, low on the flank."""
    droop, sweep = math.radians(35), 0.75
    def frame(u, v):
        x = sign * (dd.w(u) * 0.70 + v * math.cos(droop))
        z = dd.zc(u) - dd.hb(u) * 0.60 - v * math.sin(droop)
        return Vector((x, u + v * sweep, z)), Vector((sign * math.sin(droop), 0.0, math.cos(droop)))
    a, b = (-0.50, 0.0), (-0.40, 0.0)
    tip = (-0.45, 0.17)
    pts = [a] + dd.curve(a, tip, 0.26, 9) + dd.curve(tip, b, 0.30, 9) + [b]
    th = [0.034 - 0.018 * min(1.0, v / 0.17) for _u, v in pts]
    return dd.fin_slab(pts, th, frame)


def flukes():
    """Broad, thick, triangular flukes: a near-straight trailing edge with a median notch."""
    half = [(0.0, 0.74), (0.03, 0.775)] + dd.curve((0.03, 0.775), (0.29, 0.965), -0.06, 10) \
        + dd.curve((0.29, 0.965), (0.025, 0.925), -0.03, 9) + [(0.025, 0.925), (0.0, 0.905)]
    pts = half + [(-x, y) for x, y in reversed(half[1:-1])]
    th = [0.05 - 0.028 * min(1.0, abs(x) / 0.29) for x, _y in pts]
    return dd.fin_slab(pts, th, lambda u, v: (Vector((u, v, dd.zc(dd.Y_PED))), Vector((0.0, 0.0, 1.0))))


def in_mouth(p):
    """0..1: the point is on the palate or the lower jaw's upper face, inside the gape."""
    if p.y > HINGE_Y + 0.01 or p.y < JAW_TIP_Y - 0.01:
        return 0.0
    top = palate_z(p.y)
    low = jaw_point(p.y, math.pi / 2).z
    if not (low - 0.006 < p.z < top + 0.012):
        return 0.0
    edge = jaw_w(p.y) * 0.86
    return 1.0 - nh.smoothstep(edge * 0.98, edge * 1.04, abs(p.x))


def body_color(p, n):
    y = p.y
    m = in_mouth(p)
    yc = max(min(y, dd.Y_PED), dd.Y_TIP)
    if y > dd.Y_PED + 0.02:   # flukes: dark above, a little paler below
        return nh.lerp(BACK, FLANK, 0.6) if n.z < -0.3 else BACK
    r = dd.rel_z(p) if dd.outside(p) < 0.02 else (1.0 if p.z > dd.zc(yc) else -0.4)
    col = nh.lerp(FLANK, BACK, nh.smoothstep(-0.1, 0.6, r))
    col = nh.lerp(col, BELLY, nh.smoothstep(-0.45, -0.85, r) * nh.smoothstep(-0.55, -0.40, y) * 0.8)
    mott = noise.noise(p * 18.0)
    col = nh.lerp(col, nh.lerp(col, (0.0, 0.0, 0.0), 0.3), nh.smoothstep(0.2, 0.6, mott))
    # pale scars on the head (rivals' teeth), short streaks along the body axis
    if y < -0.55 and abs(y + 0.625) > 0.04:
        sc = noise.noise(Vector((p.x * 60.0, p.y * 7.0, p.z * 60.0)))
        col = nh.lerp(col, (0.55, 0.55, 0.55), 0.6 * nh.smoothstep(0.45, 0.6, sc) * nh.smoothstep(0.0, 0.5, r))
    # lower jaw: pale lips and chin
    if y < HINGE_Y + 0.03:
        jz = jaw_point(max(y, JAW_TIP_Y), -math.pi / 2).z
        lipline = palate_z(max(y, JAW_TIP_Y))
        if p.z < lipline - 0.004:
            pale = 1.0 - nh.smoothstep(0.012, 0.03, lipline - p.z - (lipline - jz) * 0.25)
            col = nh.lerp(col, LIP, 0.75 * max(pale, nh.smoothstep(-0.3, -0.8, n.z)))
        # a thin pale upper lip
        outer = nh.smoothstep(jaw_w(max(y, JAW_TIP_Y)) * 0.78, jaw_w(max(y, JAW_TIP_Y)) * 0.92, abs(p.x))
        col = nh.lerp(col, LIP, 0.6 * outer * (1.0 - nh.smoothstep(0.004, 0.012, abs(p.z - lipline - 0.004)))
                      * (n.z < 0.5))
    # the mouth: pink, darker toward the throat
    mouth = nh.lerp(MOUTH, MOUTH_DEEP, nh.smoothstep(-0.80, -0.66, y))
    return nh.lerp(col, mouth, m)


def sculpt(bm):
    """Geometry that shows at map size: the knuckles along the back behind the hump, the
    wrinkled ('prune') skin of the flanks behind the head, and a faint ripple elsewhere."""
    bm.normal_update()
    offs = []
    for v in bm.verts:
        p, n = v.co, v.normal
        d = noise.noise(p * 30.0) * 0.0007
        y = p.y
        if dd.Y_TIP < y < dd.Y_PED and dd.outside(p) < 0.01:
            r = dd.rel_z(p)
            # knuckles: 5 bumps on the ridge from the hump to the tail stock
            if 0.45 < y < 0.72 and r > 0.7:
                k = 0.5 + 0.5 * math.cos((y - 0.45) / 0.054 * math.tau)
                d += 0.006 * k * (1.0 - nh.smoothstep(0.0, 0.03, abs(p.x))) * nh.smoothstep(0.45, 0.5, y)
            # horizontal wrinkles on the flanks, wavy, strongest behind the head and on the belly side
            if -0.55 < y < 0.55 and abs(r) < 0.85:
                wav = math.sin(p.z * 260.0 + 6.0 * noise.noise(p * 9.0))
                fade = nh.smoothstep(-0.55, -0.40, y) * nh.smoothstep(0.55, 0.30, y) * (1.0 - abs(r))
                d += 0.0012 * wav * fade
        # a low mound round the eye with a brow fold over it, and a faint cheek swell below
        for sx in (-1, 1):
            if p.x * sx > 0.05:
                e = Vector((p.x, p.y - EYE_Y, p.z - EYE_Z))
                ry = e.y / 0.045
                d += 0.0045 * math.exp(-(ry * ry + (e.z / 0.035) ** 2))
                d += 0.0035 * math.exp(-(((e.y + 0.004) / 0.040) ** 2 + ((e.z - 0.020) / 0.010) ** 2))
        offs.append((v, n * d))
    for v, o in offs:
        v.co += o
    bm.normal_update()


def tooth(mb, root, down, length, radius, curl):
    """A thick, conical, slightly recurved tooth from root along `down`, curving by `curl`."""
    pts, rr = [], []
    d = down.normalized()
    p = root.copy()
    for i in range(5):
        t = i / 4
        pts.append(tuple(p))
        rr.append(radius * (1.0 - t) ** 0.9 + 0.0012)
        d = (d + curl * 0.25).normalized()
        p = p + d * length / 4
    t = nh.tube(pts, rr, sides=8)
    bmesh.ops.recalc_face_normals(t, faces=t.faces)
    mb.add(t, TOOTH)


def teeth(mb):
    up_ids, lo = [], []
    # upper: 9 a side along the lip, the middle ones the biggest, pointing down and a little out
    for i in range(UPPER_TEETH):
        t = i / (UPPER_TEETH - 1)
        y = JAW_TIP_Y + 0.018 + t * (HINGE_Y - JAW_TIP_Y - 0.075)
        size = 0.75 + 0.45 * math.sin(min(1.0, t * 1.25) * math.pi) - 0.25 * t
        for sx in (-1, 1):
            x = sx * jaw_w(y) * 0.80
            root = Vector((x, y, palate_z(y) + 0.010))
            up_ids.append((root, Vector((sx * 0.25, -0.15, -1.0)), 0.046 * size, 0.0105 * size,
                           Vector((-sx * 0.3, 0.6, 0.0))))
    # lower: 11 a side on the jaw's rim, between the upper ones
    for i in range(LOWER_TEETH):
        t = i / (LOWER_TEETH - 1)
        y = JAW_TIP_Y + 0.012 + t * (HINGE_Y - JAW_TIP_Y - 0.06)
        size = 0.80 + 0.35 * math.sin(min(1.0, t * 1.2) * math.pi) - 0.3 * t
        for sx in (-1, 1):
            x = sx * jaw_w(y) * 0.74
            root = jaw_rot(Vector((x, y, palate_z(y) - 0.010)))
            dirn = jaw_rot(Vector((x + sx * 0.2, y - 0.2, palate_z(y) + 1.0))) - jaw_rot(Vector((x, y, palate_z(y))))
            lo.append((root, dirn, 0.047 * size, 0.0108 * size, Vector((-sx * 0.3, 0.6, 0.0))))
    lower = []
    for a in lo:
        v0 = len(mb.bm.verts)
        tooth(mb, *a)
        lower.append((v0, len(mb.bm.verts)))
    start = len(mb.bm.verts)
    for a in up_ids:
        tooth(mb, *a)
    return start, lower


def details(mb, tree):
    # single S-shaped blowhole at the front of the head, offset to the left
    y = -0.955
    at = Vector((-0.035, y, dd.zc(y) + dd.ht(y) * 0.98))
    hit = tree.ray_cast(at + Vector((0, 0, 0.1)), Vector((0, 0, -1)), 0.3)
    if hit[0] is not None:
        at = hit[0]
    mb.add(nh.ellipsoid(tuple(at), (0.016, 0.006, 0.004), subdivisions=1,
                        rotation=Matrix.Rotation(math.radians(-25), 3, "Z")), (0.05, 0.05, 0.06))
    # small eyes just above and behind the corner of the mouth
    for sx in (-1, 1):
        y, z = EYE_Y, EYE_Z
        at = Vector((sx * dd.w(y) * 1.3, y, z))
        out = Vector((sx, -0.15, 0.10)).normalized()
        hit = tree.ray_cast(at, -out, 0.4)
        if hit[0] is not None:
            at = hit[0]
        nh.eye(mb, at, out, 0.0092, EYE_SKIN, iris=(0.10, 0.07, 0.05), forward=(0, -1, 0))


def build():
    import nh_cre_core as cc
    from mathutils.bvhtree import BVHTree
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)   # repainted after fusing
    parts.add(dd.loft(dd.Y_TIP, dd.Y_PED + 0.02, 170, 64, head_section), grey)
    parts.add(lower_jaw(), grey)
    parts.add(mouth_fill(), grey)
    parts.add(dorsal(), grey)
    parts.add(flukes(), grey)
    for sg in (-1, 1):
        parts.add(flipper(sg), grey)
    fused = parts.fuse(voxel=0.0065, smooth=6, smooth_factor=0.5)
    sculpt(fused)
    fused = cc.decimate(fused, 13000)
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused.copy(), body_color)
    details(mb, tree)
    fused.free()
    upper_start, lower = teeth(mb)
    n_up = len(mb.bm.verts)
    obj = mb.to_object("LivyatanMelvillei", roughness=0.5)
    # the lower jaw swings open in game; the gape line from the hinge to the open jaw's tip
    tip = jaw_point(JAW_TIP_Y + 0.005, math.pi / 2)
    nh.mark_jaw(obj, HINGE, tip, jaw_w(-0.8), depth=0.11, corner=0.15, reach=1.15)
    # the upper teeth hang below the gape line: keep them on the skull; each lower tooth moves
    # rigidly with the jaw (its tip rises above the gape line, so takes its root's weight)
    col = obj.data.color_attributes.get("Col")
    owner = {}
    for k, (a, b) in enumerate(lower):
        for vi in range(a, b):
            owner[vi] = k
    root_alpha = [1.0] * len(lower)
    for poly in obj.data.polygons:
        for li in poly.loop_indices:
            vi = obj.data.loops[li].vertex_index
            if vi in owner:
                root_alpha[owner[vi]] = min(root_alpha[owner[vi]], col.data[li].color[3])
    for poly in obj.data.polygons:
        for li in poly.loop_indices:
            vi = obj.data.loops[li].vertex_index
            r, g, b, _a = col.data[li].color
            if upper_start <= vi < n_up:
                col.data[li].color = (r, g, b, 1.0)
            elif vi in owner:
                col.data[li].color = (r, g, b, root_alpha[owner[vi]])
    return obj


if __name__ == "__main__":
    nh.run(build, "LivyatanMelvillei", background=(0.05, 0.18, 0.24), views=((35, 25), (-90, 4), (180, -40)))
