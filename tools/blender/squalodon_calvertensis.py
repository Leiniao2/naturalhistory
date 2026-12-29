"""
Procedural Squalodon calvertensis (Middle Miocene, Calvert Formation of Maryland and
Virginia, about 17-14 Ma) for map colonies: a "shark-toothed dolphin" about 3 m long.

A dolphin-shaped early toothed whale with a very long, slender beak (the rostrum is about
60-65 % of the skull, the skull about 28 % of the body), a low, sloping forehead (a small melon),
a falcate dorsal fin a little behind mid-back, fairly broad, round-tipped flippers and broad
swept flukes. The jaws carry widely spaced teeth that show outside the lips: procumbent,
pointed incisors and canines at the tip, then triangular, serrated, laterally flattened cheek
teeth, the uppers and lowers interlocking. Colour is inferred (countershaded: dark slate back,
grey flanks, pale belly).

Reuses the cetacean loft from delphinus_delphis.py (as livyatan_melvillei.py does); the lower
jaw is its own loft fused to the body at the gape's corner and marked (nh_model.mark_jaw) so
the game swings it open on each bite. Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/squalodon_calvertensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SqualodonCalvertensis.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Matrix, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import delphinus_delphis as dd  # noqa: E402

BACK = (0.21, 0.23, 0.27)      # dark slate back (inferred)
FLANK = (0.36, 0.38, 0.42)
BELLY = (0.80, 0.80, 0.78)
MOUTH = (0.55, 0.36, 0.36)
TOOTH = (0.93, 0.90, 0.80)
FIN = (0.15, 0.17, 0.20)

# about 2 units long (1.0 + 0.8 + flukes). Beak 17 % of the length (tip to the forehead at
# y = -0.66), skull 28 % (to y = -0.44), the eye at 24 % (y = -0.53).
dd.HALF_W = [(-1.0, 0.012), (-0.99, 0.021), (-0.965, 0.025), (-0.92, 0.023), (-0.84, 0.024), (-0.74, 0.031),
             (-0.70, 0.035), (-0.665, 0.048), (-0.63, 0.064), (-0.59, 0.079), (-0.54, 0.093), (-0.46, 0.110), (-0.34, 0.128), (-0.18, 0.138),
             (0.0, 0.134), (0.18, 0.115), (0.36, 0.084), (0.54, 0.052), (0.68, 0.032), (0.80, 0.026)]
dd.HALF_H_TOP = [(-1.0, 0.008), (-0.99, 0.013), (-0.92, 0.015), (-0.82, 0.018), (-0.72, 0.024), (-0.69, 0.030),
                 (-0.665, 0.047), (-0.635, 0.070), (-0.60, 0.089), (-0.56, 0.103), (-0.52, 0.112), (-0.47, 0.122),
                 (-0.42, 0.130), (-0.30, 0.160), (-0.14, 0.173), (0.04, 0.168),
                 (0.22, 0.143), (0.40, 0.108), (0.56, 0.078), (0.68, 0.054), (0.80, 0.035)]
# the head's underside is the palate (shallow); behind the gape's corner the throat deepens
dd.HALF_H_BOT = [(-1.0, 0.006), (-0.99, 0.009), (-0.90, 0.010), (-0.76, 0.013), (-0.64, 0.018), (-0.58, 0.032),
                 (-0.52, 0.086), (-0.44, 0.122), (-0.32, 0.158), (-0.14, 0.181), (0.04, 0.175), (0.22, 0.146),
                 (0.40, 0.106), (0.56, 0.071), (0.68, 0.048), (0.80, 0.032)]
dd.CENTER_Z = [(-1.0, -0.040), (-0.70, -0.036), (-0.50, -0.015), (-0.30, 0.0), (0.80, 0.0)]
dd.Y_MELON = -2.0

HINGE_Y = -0.575              # corner of the mouth, just in front of and below the eye
GAPE = math.radians(2.0)   # nearly closed at rest: the teeth interlock (the game opens it)
JAW_TIP_Y = -0.992
UPPER_TEETH, LOWER_TEETH = 11, 10   # per side, shown (3.1.4.7 in the upper jaw in life)


def palate_z(y):
    return dd.zc(y) - dd.hb(y)


HINGE = Vector((0.0, HINGE_Y, palate_z(HINGE_Y) + 0.003))


def jaw_rot(p):
    """Swing a closed-jaw point down about the hinge by GAPE (the tip drops)."""
    f = p - HINGE
    c, s = math.cos(GAPE), math.sin(GAPE)
    return HINGE + Vector((f.x, f.y * c - f.z * s, f.z * c + f.y * s))


def _u(y):
    return max(0.0, min(1.0, (y - JAW_TIP_Y) / (HINGE_Y - JAW_TIP_Y)))   # 0 tip .. 1 hinge


def jaw_w(y):
    u = _u(y)
    return dd.w(y) * 0.86 * (0.75 + 0.25 * min(1.0, u * 10))


def jaw_d(y):
    """Depth of the lower jaw below the gape: a slim rod deepening toward the hinge."""
    return 0.017 + 0.030 * _u(y) ** 1.4


def jaw_point(y, a, n=2.2):
    c, s = math.cos(a), math.sin(a)
    x = jaw_w(y) * math.copysign(abs(c) ** (2.0 / n), c)
    top = palate_z(min(y, HINGE_Y)) - 0.002
    hz = 0.006 if s >= 0 else jaw_d(y)
    z = top + hz * math.copysign(abs(s) ** (2.0 / n), s)
    return jaw_rot(Vector((x, y, z)))


def lower_jaw():
    return dd.loft(JAW_TIP_Y, HINGE_Y + 0.06, 90, 40, jaw_point)


def fin_slab(outline, thick, frame):
    """dd.fin_slab, but triangulated on the flat 2D outline first (a non-planar ngon with
    varying thickness can ear-clip into slivers across a concave edge, e.g. tip to tip over
    the flukes' notch)."""
    from mathutils.geometry import tessellate_polygon
    tris = tessellate_polygon([[Vector((u, v, 0.0)) for u, v in outline]])
    bm = bmesh.new()
    top, bot = [], []
    for (u, v), t in zip(outline, thick):
        p, n = frame(u, v)
        top.append(bm.verts.new(p + n * t * 0.5))
        bot.append(bm.verts.new(p - n * t * 0.5))
    for a, b, c in tris:
        bm.faces.new([top[a], top[b], top[c]])
        bm.faces.new([bot[c], bot[b], bot[a]])
    m = len(outline)
    for i in range(m):
        j = (i + 1) % m
        bm.faces.new([top[i], bot[i], bot[j], top[j]])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def dorsal():
    """Falcate dorsal fin a little behind mid-back: convex leading edge, concave trailing edge."""
    base_z = lambda y: dd.zc(y) + dd.ht(y) - 0.03  # noqa: E731
    front, back = (-0.04, base_z(-0.04)), (0.22, base_z(0.22))
    apex = (0.22, dd.zc(0.10) + dd.ht(0.10) + 0.125)
    notch = (0.17, base_z(0.17) + 0.05)
    pts = dd.curve(front, apex, 0.09, 10) + dd.curve(apex, notch, -0.14, 8) + [notch, back]
    pts += dd.curve(back, front, 0.0, 4)[1:]
    top = dd.ht(0.10)
    th = [0.050 - 0.030 * min(1.0, max(0.0, (v - top) / 0.12)) for _u, v in pts]
    return fin_slab(pts, th, lambda u, v: (Vector((0.0, u, v)), Vector((1.0, 0.0, 0.0))))


def flipper(sign):
    """Fairly broad, swept-back pectoral flipper with a rounded tip, low on the flank."""
    droop, sweep = math.radians(36), 0.85
    def frame(u, v):
        x = sign * (dd.w(u) * 0.72 + v * math.cos(droop))
        z = dd.zc(u) - dd.hb(u) * 0.55 - v * math.sin(droop)
        return Vector((x, u + v * sweep, z)), Vector((sign * math.sin(droop), 0.0, math.cos(droop)))
    a, b = (-0.36, 0.0), (-0.23, 0.0)
    tip = (-0.28, 0.25)
    pts = dd.curve(a, tip, 0.20, 9) + dd.curve(tip, b, 0.26, 9) + [b]
    th = [0.040 - 0.024 * min(1.0, v / 0.25) for _u, v in pts]
    return fin_slab(pts, th, frame)


def flukes():
    """Broad flukes swept back to pointed tips, with a median notch."""
    half = [(0.0, 0.74)] + dd.curve((0.035, 0.775), (0.25, 1.01), -0.12, 10) \
        + dd.curve((0.25, 1.01), (0.03, 0.925), 0.12, 9) + [(0.03, 0.925), (0.0, 0.905)]
    pts = half + [(-x, y) for x, y in reversed(half[1:-1])]
    th = [0.045 - 0.025 * min(1.0, abs(x) / 0.26) for x, _y in pts]
    return fin_slab(pts, th, lambda u, v: (Vector((u, v, dd.zc(dd.Y_PED))), Vector((0.0, 0.0, 1.0))))


def in_mouth(p):
    if p.y > HINGE_Y + 0.01 or p.y < JAW_TIP_Y - 0.01:
        return 0.0
    top = palate_z(p.y)
    low = jaw_point(p.y, math.pi / 2).z
    if not (low - 0.004 < p.z < top + 0.004):
        return 0.0
    edge = jaw_w(p.y) * 0.9
    return 1.0 - nh.smoothstep(edge * 0.8, edge, abs(p.x))


def body_color(p, n):
    y = p.y
    yc = max(min(y, dd.Y_PED), dd.Y_TIP)
    if y > dd.Y_PED + 0.02:   # flukes
        return FIN if n.z > -0.3 else nh.lerp(FIN, FLANK, 0.5)
    out = dd.outside(p)
    if out > 0.015 and p.z > dd.zc(yc) + dd.ht(yc) * 0.8:   # dorsal fin
        return FIN
    if out > 0.012 and -0.40 < y < -0.10:                   # flippers: dark, a little paler below
        return FIN if n.z > -0.2 else nh.lerp(FIN, FLANK, 0.25)
    r = dd.rel_z(p) if out < 0.02 else (1.0 if p.z > dd.zc(yc) else -0.4)
    wob = 0.08 * noise.noise(Vector((y * 3.0, 0.0, 1.3)))
    col = nh.lerp(FLANK, BACK, nh.smoothstep(0.05 + wob, 0.45 + wob, r))
    col = nh.lerp(col, BELLY, nh.smoothstep(-0.30 + wob, -0.65 + wob, r) * nh.smoothstep(0.62, 0.40, y))
    col = nh.lerp(col, nh.lerp(col, (0.0, 0.0, 0.0), 0.25), nh.smoothstep(0.25, 0.6, noise.noise(p * 16.0)) * 0.3)
    # the lower jaw: grey sides, pale underside
    if y < HINGE_Y + 0.04 and p.z < palate_z(min(max(y, JAW_TIP_Y), HINGE_Y)) + 0.001:
        col = nh.lerp(nh.lerp(FLANK, BACK, 0.3), nh.lerp(FLANK, BELLY, 0.6), nh.smoothstep(-0.5, -0.9, n.z))
    # no pink on the forward-facing jaw tips (head-on they read as a pink knob)
    return nh.lerp(col, MOUTH, in_mouth(p) * (1.0 - nh.smoothstep(0.35, 0.7, -n.y)))


def sculpt(bm):
    """A faint ripple so the big smooth flanks don't look like plastic (none on the head: the
    melon and beak are smooth and taut in life)."""
    bm.normal_update()
    for v in bm.verts:
        k = nh.smoothstep(-0.52, -0.36, v.co.y)
        v.co = v.co + v.normal * noise.noise(v.co * 30.0) * 0.0007 * k
    bm.normal_update()


def tooth(mb, root, down, length, radius, curl, blade):
    """A tooth from root along `down`: conical (blade 1) or a laterally flattened triangle."""
    pts, rr = [], []
    d = down.normalized()
    p = root.copy()
    for i in range(4):
        t = i / 3
        pts.append(tuple(p))
        rr.append(radius * (1.0 - t) ** (1.0 if blade < 1 else 0.8) + 0.0008)
        d = (d + curl * 0.2).normalized()
        p = p + d * length / 3
    t = nh.tube(pts, rr, sides=6, scale_xy=(1.0, blade))
    bmesh.ops.recalc_face_normals(t, faces=t.faces)
    mb.add(t, TOOTH)


def teeth(mb):
    up, lo = [], []
    span = HINGE_Y - JAW_TIP_Y - 0.06
    # upper: procumbent incisors and canine at the tip, then triangular cheek teeth, widely spaced
    for i in range(UPPER_TEETH):
        t = i / (UPPER_TEETH - 1)
        y = JAW_TIP_Y + 0.010 + span * t ** 0.92
        front = i < 4
        for sx in (-1, 1):
            x = sx * dd.w(y) * 0.80
            root = Vector((x, y, palate_z(y) + 0.006))
            if front:
                L, r = 0.030 - 0.003 * i, 0.0045
                dirn = Vector((sx * 0.12, -1.0 + 0.22 * i, -0.55 - 0.15 * i))
                up.append((root, dirn, L, r, Vector((0, 0.3, -0.2)), 1.0))
            else:
                L = 0.016 + 0.005 * math.sin(min(1.0, (t - 0.25) / 0.6) * math.pi)
                up.append((root, Vector((sx * 0.30, 0.05, -1.0)), L, 0.0078, Vector((0, 0.15, 0)), 0.45))
    # lower: the same pattern on the jaw's rim, staggered half a tooth back
    for i in range(LOWER_TEETH):
        t = (i + 0.5) / (LOWER_TEETH - 0.5)
        y = JAW_TIP_Y + 0.004 + span * min(1.0, t) ** 0.92 * 0.97
        front = i < 4
        for sx in (-1, 1):
            x = sx * jaw_w(y) * 0.86
            base = Vector((x, y, palate_z(y) - 0.006))
            root = jaw_rot(base)
            if front:
                L, r = 0.028 - 0.003 * i, 0.0043
                tipd = Vector((sx * 0.12, -1.0 + 0.22 * i, 0.55 + 0.15 * i))
                lo.append((root, jaw_rot(base + tipd) - root, L, r, Vector((0, 0.3, 0.2)), 1.0))
            else:
                L = 0.014 + 0.004 * math.sin(min(1.0, (t - 0.25) / 0.6) * math.pi)
                tipd = Vector((sx * 0.30, 0.05, 1.0))
                lo.append((root, jaw_rot(base + tipd) - root, L, 0.0072, Vector((0, 0.15, 0)), 0.45))
    lower = []
    for a in lo:
        v0 = len(mb.bm.verts)
        tooth(mb, *a)
        lower.append((v0, len(mb.bm.verts)))
    start = len(mb.bm.verts)
    for a in up:
        tooth(mb, *a)
    return start, lower


def details(mb, tree):
    # single crescent blowhole on top of the head, behind the eyes
    y = -0.43
    at = Vector((0.0, y, dd.zc(y) + dd.ht(y) + 0.1))
    hit = tree.ray_cast(at, Vector((0, 0, -1)), 0.4)
    if hit[0] is not None:
        at = hit[0]
    mb.add(nh.ellipsoid(tuple(at), (0.016, 0.005, 0.004), subdivisions=1), (0.05, 0.05, 0.06))
    # small eyes just above and behind the corner of the mouth
    for sx in (-1, 1):
        y = -0.535
        z = palate_z(HINGE_Y) + 0.050
        at = Vector((sx * dd.w(y) * 1.5, y, z))
        out = Vector((sx, 0.0, 0.08)).normalized()
        hit = tree.ray_cast(at, -out, 0.4)
        if hit[0] is not None:
            at, out = hit[0], hit[1]
        at = at - out * 0.004    # set into the head under a soft lid, not a bead on the skin
        # a dolphin's eye is ~2.5 cm across on a 2.5-3 m body: radius ~0.5 % of the length
        nh.eye(mb, at, out, 0.0095, FLANK, iris=(0.12, 0.08, 0.05), forward=(0, -1, 0),
               socket=nh.lerp(BACK, (0.0, 0.0, 0.0), 0.35))


def build():
    import nh_cre_core as cc
    from mathutils.bvhtree import BVHTree
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)   # repainted after fusing
    parts.add(dd.loft(dd.Y_TIP, dd.Y_PED + 0.02, 170, 56, lambda y, a: dd.section(y, a, 2.15)), grey)
    parts.add(lower_jaw(), grey)
    parts.add(dorsal(), grey)
    parts.add(flukes(), grey)
    for sg in (-1, 1):
        parts.add(flipper(sg), grey)
    fused = parts.fuse(voxel=0.0055, smooth=6, smooth_factor=0.5)
    sculpt(fused)
    fused = cc.decimate(fused, 12500)
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused.copy(), body_color)
    details(mb, tree)
    fused.free()
    upper_start, lower = teeth(mb)
    n_up = len(mb.bm.verts)
    obj = mb.to_object("SqualodonCalvertensis", roughness=0.4)
    tip = jaw_point(JAW_TIP_Y + 0.005, math.pi / 2)
    nh.mark_jaw(obj, HINGE, tip, jaw_w(-0.8) * 1.6, depth=0.06, corner=0.15, reach=1.1)
    # upper teeth stay on the skull; each lower tooth moves rigidly with the jaw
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
    kw = dict(background=(0.05, 0.18, 0.24), views=((35, 25), (-90, 4), (180, -40)))
    if "--facecam" in sys.argv:   # a head close-up (beak tip to behind the eye) for face checks
        kw["focus"] = ((0.0, -0.73, -0.03), 0.30)
    nh.run(build, "SqualodonCalvertensis", **kw)
