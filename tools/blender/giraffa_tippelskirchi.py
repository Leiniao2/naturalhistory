"""
Procedural Maasai giraffe (Giraffa tippelskirchi) bull for map colonies.

Pacing on long slender legs (both legs on one side swing together), with knobbly
knees, hocks and dark cloven hooves; a short, steeply sloping body with high
withers and a low croup; the very long neck carrying a short dark mane; a long
head with a tapering muzzle, a median forehead bump, two hair-tufted ossicones,
large sideways ears and dark eyes; and a thin tail ending in a black tassel.

The body is fused from overlapping parts into one seamless surface with a little
hair texture. The coat is painted per face (so the edges stay crisp and ragged)
from a domain-warped voronoi pattern: jagged, star- and vine-leaf-shaped dark
chocolate patches separated by irregular cream lines, the patches getting
smaller on the head and lower legs and fading out to cream just above the
hooves and on the belly. Ossicones, ears, eyes, hooves and the tail tassel are
crisp details.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/giraffa_tippelskirchi.py -- [--render out.png]
  (also renders out_head.png, a close-up of the head)

Output: Assets/Resources/Models/Species/MaasaiGiraffe.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402

CREAM = (0.89, 0.75, 0.53)
CREAM_PALE = (0.95, 0.91, 0.80)    # belly, inner legs, lower legs
PATCH = (0.34, 0.18, 0.08)         # dark chocolate
PATCH_DARK = (0.20, 0.10, 0.05)
PATCH_WARM = (0.52, 0.30, 0.13)    # some patches are more chestnut
MANE = (0.30, 0.17, 0.08)
HOOF = (0.10, 0.08, 0.07)
TUFT = (0.06, 0.05, 0.04)
OSSICONE = (0.76, 0.48, 0.24)      # hair-covered ossicones: orange-tan (face photos)
FACE_TAN = (0.82, 0.54, 0.27)      # plain orange-tan forehead and nasal bridge
NOSE_DARK = (0.38, 0.28, 0.22)     # dark skin round the nostrils
LIP = (0.86, 0.66, 0.42)           # orange-tan prehensile lips
EAR_DARK = (0.28, 0.22, 0.18)      # dark hair inside the ear cup
EYE = (0.03, 0.02, 0.02)
NOSE = (0.10, 0.07, 0.06)          # nostril openings

VOXEL = 0.0075
HEAD_VOXEL = 0.0045    # the head is fused finer, so the orbits, lips and nostril rims keep their shape
BODY_TRIS = 18000
HEAD_TRIS = 4600       # of BODY_TRIS


# ---------------------------------------------------------------- helpers

def oriented(center, radii, pitch=0.0, yaw=0.0, roll=0.0, segments=20, rings=14):
    bm = nh.uv_ellipsoid((0, 0, 0), radii, segments=segments, rings=rings)
    rot = (Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(roll), 4, "Y")
           @ Matrix.Rotation(math.radians(pitch), 4, "X"))
    nh.transform(bm, rot)
    nh.transform(bm, Matrix.Translation(Vector(center)))
    return bm


def catmull(points, steps):
    """Smooth Catmull-Rom resample of a polyline (any vector size)."""
    pts = [Vector(p) for p in points]
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for k in range(steps):
            t = k / steps
            out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
    out.append(pts[-1])
    return out


def smooth_tube(points, radii, steps=4, sides=14, **kw):
    pts = catmull([(*p, r) for p, r in zip(points, radii)], steps)
    return nh.tube([p.xyz for p in pts], [max(0.0, p.w) for p in pts], sides=sides, **kw)


def decimate(bm, max_tris, keep=None):
    """Collapse-decimate to about max_tris; keep(co) -> True marks vertices to spare (the head)."""
    mesh = bpy.data.meshes.new("_dec")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("_dec", mesh)
    bpy.context.scene.collection.objects.link(obj)
    n = sum(len(p.vertices) - 2 for p in mesh.polygons)
    mod = obj.modifiers.new("dec", "DECIMATE")
    mod.ratio = min(1.0, max_tris / max(n, 1))
    if keep is not None:
        vg = obj.vertex_groups.new(name="body")
        vg.add([v.index for v in mesh.vertices if not keep(v.co)], 1.0, "REPLACE")
        vg.add([v.index for v in mesh.vertices if keep(v.co)], 0.0, "REPLACE")
        mod.vertex_group = "body"
        mod.vertex_group_factor = 1000.0
    dg = bpy.context.evaluated_depsgraph_get()
    out = bmesh.new()
    out.from_mesh(obj.evaluated_get(dg).to_mesh())
    obj.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    return out


class Parts(nh.MeshBuilder):
    def add(self, src, color=CREAM, smooth=True):
        super().add(src, color, smooth)


# ---------------------------------------------------------------- anatomy

LEGS = {  # name: (x, y, stride) — pacing: both left legs forward, both right legs back
    "lf": (-0.085, -0.28, -0.09), "lh": (-0.085, 0.30, -0.07),
    "rf": (0.085, -0.28, 0.07), "rh": (0.085, 0.30, 0.08),
}
NECK = [(0, -0.25, 1.28), (0, -0.345, 1.48), (0, -0.43, 1.70), (0, -0.54, 1.90), (0, -0.61, 2.05)]
NECK_R = [0.15, 0.112, 0.083, 0.066, 0.052]   # the neck meets the head behind the jaw angle


def torso(b):
    b.add(oriented((0, 0.02, 1.20), (0.16, 0.40, 0.18), pitch=-13, segments=24, rings=16))  # barrel, sloping
    b.add(oriented((0, -0.21, 1.20), (0.17, 0.20, 0.21)))                 # deep chest
    b.add(oriented((0, -0.23, 1.40), (0.07, 0.15, 0.08), pitch=-25))      # high withers
    b.add(oriented((0, 0.31, 1.10), (0.135, 0.15, 0.13)))                 # low croup
    for s in (-1, 1):
        b.add(oriented((s * 0.085, -0.27, 1.18), (0.07, 0.11, 0.17), pitch=-15))  # shoulder
        b.add(oriented((s * 0.08, 0.27, 1.00), (0.07, 0.12, 0.17), pitch=8))    # haunch
    neck = smooth_tube(NECK, NECK_R, steps=4, sides=18)
    for v in neck.verts:   # the upper neck is deeper than wide, so the wider head stands out in front views
        v.co.x *= 1.0 - 0.2 * nh.smoothstep(1.7, 2.0, v.co.z)
    b.add(neck)
    # short upright mane along the back of the neck
    mane = [(0, -0.21, 1.42), (0, -0.305, 1.58), (0, -0.39, 1.78), (0, -0.50, 1.96), (0, -0.58, 2.08)]
    b.add(smooth_tube(mane, [0.022, 0.024, 0.022, 0.02, 0.015], steps=4, sides=10, scale_xy=(0.5, 1.0)), MANE)


def leg(b, name):
    x, y, stride = LEGS[name]
    front = y < 0
    if front:
        pts = [(x, y, 1.15), (x, y + 0.01, 0.92), (x, y + stride * 0.4, 0.60), (x, y + stride * 0.6, 0.48),
               (x, y + stride * 0.9, 0.14), (x, y + stride, 0.05)]
        radii = [0.065, 0.05, 0.034, 0.034, 0.026, 0.024]
        knee = Vector((x, y + stride * 0.5, 0.54))
    else:
        pts = [(x, y + 0.01, 1.07), (x, y - 0.025, 0.88), (x, y + 0.01 + stride * 0.2, 0.74),
               (x, y + 0.08 + stride * 0.4, 0.60),
               (x, y + 0.05 + stride * 0.7, 0.38), (x, y + stride * 0.9, 0.14), (x, y + stride, 0.05)]
        radii = [0.085, 0.072, 0.056, 0.038, 0.031, 0.025, 0.024]
        knee = Vector((x, y + 0.085 + stride * 0.4, 0.60))   # hock
    b.add(smooth_tube(pts, radii, steps=4, sides=14))
    b.add(oriented(knee, (0.036, 0.038, 0.042)))                           # knobbly knee / hock
    b.add(oriented((x, y + stride * 0.95, 0.09), (0.028, 0.03, 0.032)))  # fetlock


# ---------------------------------------------------------------- head
# The head is lofted from measured rows (side and head-on face photos, Amboseli + Cleveland Zoo):
# a long wedge, deepest at the cheeks/jaw angle under the eye (depth 0.45 of its length), the
# nasal bridge falling to a blunt, slightly bulbous nose (depth 0.22); widest at the protruding
# eyes (0.4 of its length), the muzzle half as wide. Big lateral eyes in a raised orbit, a third
# of the way down from the forehead; two thick ossicones close together on the poll, diverging,
# with black hair tufts; large cupped ears out-and-back below them.
HEAD_O = Vector((0, -0.635, 2.075))      # the poll (occiput), in the unshortened layout
HEAD_L = 0.26                            # poll to nose tip, ~0.135 of the standing height
_PITCH = math.radians(32)                # the face points ~32 deg below horizontal
HF = Vector((0, -math.cos(_PITCH), -math.sin(_PITCH)))   # along the face, towards the nose
HU = Vector((0, -math.sin(_PITCH), math.cos(_PITCH)))    # up, out of the forehead
# (station along the head, top above the axis, bottom below it, half-width), fractions of HEAD_L
HEAD_ROWS = [
    (-0.04, 0.0, 0.0, 0.0),
    (0.00, 0.10, 0.13, 0.13),
    (0.06, 0.165, 0.20, 0.17),
    (0.15, 0.195, 0.265, 0.192),
    (0.25, 0.21, 0.265, 0.192),
    (0.35, 0.20, 0.225, 0.172),
    (0.45, 0.178, 0.200, 0.140),
    (0.55, 0.155, 0.178, 0.116),
    (0.65, 0.145, 0.168, 0.104),
    (0.75, 0.142, 0.170, 0.106),
    (0.85, 0.148, 0.180, 0.114),
    (0.92, 0.146, 0.178, 0.116),
    (0.97, 0.125, 0.150, 0.104),
    (0.995, 0.08, 0.095, 0.068),
    (1.00, 0.0, 0.0, 0.0),
]
EYE_S, EYE_U = 0.36, 0.06                # eye station and height above the axis (fractions)


def hp(s, x=0.0, u=0.0):
    """A point in head coordinates: s along the head (0 poll, 1 nose), x sideways, u up (model units)."""
    return HEAD_O + HF * (s * HEAD_L) + Vector((x, 0, 0)) + HU * u


def head_local(p):
    d = p - HEAD_O
    return d.dot(HF) / HEAD_L, d.x, d.dot(HU)


def head_row(s):
    """(top, bottom, half-width) of the head at station s, in model units."""
    rows = HEAD_ROWS
    if s <= rows[0][0] or s >= rows[-1][0]:
        return 0.0, 0.0, 0.0
    for r0, r1 in zip(rows, rows[1:]):
        if r0[0] <= s <= r1[0]:
            t = nh.smoothstep(r0[0], r1[0], s)
            return tuple(HEAD_L * (r0[k] + (r1[k] - r0[k]) * t) for k in (1, 2, 3))
    return 0.0, 0.0, 0.0


def head_loft(sides=32, steps=5):
    rows = catmull([Vector(r) for r in HEAD_ROWS], steps)
    bm = bmesh.new()
    rings = []
    for r in rows:
        s, a, b, w = r[0], max(0.0, r[1]) * HEAD_L, max(0.0, r[2]) * HEAD_L, max(0.0, r[3]) * HEAD_L
        c = hp(s)
        if w < 1e-5:
            rings.append([bm.verts.new(c)])
            continue
        ring = []
        for k in range(sides):
            t = k / sides * math.tau
            cx, cy = math.cos(t), math.sin(t)
            ex = math.copysign(abs(cx) ** 0.82, cx)       # fuller, rounded-square-free sides
            ey = math.copysign(abs(cy) ** 0.92, cy)
            ring.append(bm.verts.new(c + Vector((w * ex, 0, 0)) + HU * ((a if cy > 0 else b) * ey)))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        if len(r0) == 1:
            for k in range(len(r1)):
                bm.faces.new((r0[0], r1[k], r1[(k + 1) % len(r1)]))
        elif len(r1) == 1:
            for k in range(len(r0)):
                bm.faces.new((r0[k], r0[(k + 1) % len(r0)], r1[0]))
        else:
            n = len(r0)
            for k in range(n):
                bm.faces.new((r0[k], r0[(k + 1) % n], r1[(k + 1) % n], r1[k]))
    return bm


def ossicone_axis(s):
    """Base and top of an ossicone: close together on the poll, diverging ~15 deg, upright."""
    a, _, _ = head_row(0.11)
    base = hp(0.11, s * 0.062 * HEAD_L, a * 0.6)
    d = Vector((s * 0.36, 0.10, 1.0)).normalized()
    return base, base + d * (0.25 * HEAD_L)   # ~0.28-0.3 of the head length (photos; was 0.40)


def head(b):
    L = HEAD_L
    b.add(head_loft())
    a, _, _ = head_row(0.30)
    b.add(oriented(hp(0.30, 0, a - 0.012), (0.08 * L, 0.14 * L, 0.05 * L), pitch=32))      # median boss
    for s in (-1, 1):
        b.add(oriented(hp(EYE_S, s * 0.15 * L, (EYE_U + 0.01) * L), (0.055 * L, 0.10 * L, 0.068 * L),
                       pitch=32))                                                                     # orbit
        b.add(oriented(hp(EYE_S - 0.005, s * 0.165 * L, (EYE_U + 0.042) * L), (0.045 * L, 0.085 * L, 0.03 * L),
                       pitch=32))                                                                     # upper lid
        b.add(oriented(hp(0.20, s * 0.10 * L, -0.13 * L), (0.075 * L, 0.14 * L, 0.12 * L), pitch=32))  # cheek, jaw
        b.add(oriented(hp(0.925, s * 0.05 * L, 0.06 * L), (0.05 * L, 0.065 * L, 0.042 * L), pitch=32))  # nostril rim
        base, top = ossicone_axis(s)
        b.add(smooth_tube([base - (top - base) * 0.25, base, base.lerp(top, 0.3), base.lerp(top, 0.65), top],
                          [0.13 * L, 0.115 * L, 0.085 * L, 0.068 * L, 0.07 * L], steps=3, sides=16))
        b.add(oriented(top, (0.078 * L, 0.078 * L, 0.055 * L), segments=14, rings=10))           # knob
    a, _, _ = head_row(0.11)
    b.add(oriented(hp(0.11, 0, a * 0.8), (0.13 * L, 0.09 * L, 0.10 * L), pitch=32))          # web between the ossicones
    b.add(oriented(hp(0.96, 0, -0.01 * L), (0.105 * L, 0.07 * L, 0.085 * L), pitch=32))     # prehensile upper lip
    b.add(oriented(hp(0.86, 0, -0.11 * L), (0.092 * L, 0.13 * L, 0.075 * L), pitch=32))     # lower lip / chin (deep, photos)
    b.add(oriented(hp(0.70, 0, -0.10 * L), (0.085 * L, 0.14 * L, 0.06 * L), pitch=32))      # straight lower jaw line


def tail(b):
    pts = [(0, 0.43, 1.15), (0, 0.47, 1.02), (0, 0.48, 0.85), (0, 0.48, 0.72)]
    b.add(smooth_tube(pts, [0.018, 0.012, 0.009, 0.008], steps=3, sides=8))


# ---------------------------------------------------------------- coat

def patch_field(p, mult=1.0):
    """(lineness 0..1, cell point) of the jagged patch pattern at p."""
    # patches are smaller on the head, neck top and lower legs
    scale = 13.5 * mult   # Maasai: ~9-10 patches along the trunk (photos; was 10.5, too few and blotchy)
    if p.z < 0.9:
        scale *= 1.0 + 0.9 * nh.smoothstep(0.9, 0.3, p.z)
    if p.z > 1.95:
        scale *= 1.5
    q = p * scale
    # domain warp: coarse lobes plus fine jagged teeth along the borders
    q = q + noise.noise_vector(q * 0.55) * 0.40 + noise.noise_vector(q * 2.6 + Vector((5, 1, 3))) * 0.09
    d, pts = noise.voronoi(q)
    gap = d[1] - d[0]
    width = 0.11 + 0.02 * noise.noise(q * 0.7 + Vector((2, 2, 2)))   # lines at least a triangle wide, so they stay connected
    return 1.0 - nh.smoothstep(width * 0.85, width * 1.15, gap), pts[0]


def coat_color(p, n):
    line, cell = patch_field(p)
    # per-patch shade and a darker core
    v = noise.noise(cell * 0.37 + Vector((0.3, 0.7, 0.1)))
    c = nh.lerp(PATCH, PATCH_WARM, 0.5 * nh.smoothstep(0.1, 0.6, v))
    c = nh.lerp(c, PATCH_DARK, 0.25 * nh.smoothstep(0.0, -0.5, v))
    ground = CREAM
    # belly, inner legs and the lower legs fade to pale cream
    pale = max(nh.smoothstep(-0.4, -0.85, n.z) * nh.smoothstep(1.35, 1.0, p.z),
               nh.smoothstep(0.30, 0.15, p.z))
    if p.z < 0.95:
        inner = 0.0
        for x, y, stride in LEGS.values():
            if abs(p.y - y - stride * 0.5) < 0.12 and abs(p.x - x) < 0.07:
                inner = max(inner, nh.smoothstep(0.2, 0.7, -n.x * math.copysign(1, x)))
        pale = max(pale, 0.7 * inner)
    ground = nh.lerp(ground, CREAM_PALE, pale * 0.8)
    patch = 1.0 - line
    hs, hx, hu = head_local(p)
    if p.z > 1.75 and (hs > -0.08 or hu > 0.12 * HEAD_L):   # the face, or up on the ossicones
        return head_color(p, n, hs, hx, hu, nh.lerp(ground, c, patch * (1.0 - pale)))
    c = nh.lerp(ground, c, patch * (1.0 - pale))
    return c


def _seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (p - (a + ab * t)).length, t


def head_color(p, n, hs, hx, hu, neck_col):
    """The face (photos): plain orange-tan forehead and nasal bridge, pale cheeks and eye rings with
    small brown spots behind and below the eyes, a pale plain muzzle, dark skin round the nostrils,
    orange-tan lips; orange-tan ossicones."""
    L = HEAD_L
    for s in (-1, 1):
        base, top = ossicone_axis(s)
        d, t = _seg_dist(p, base, top)
        if d < 0.13 * L and (p - base).dot(top - base) > -0.02 * L:
            return nh.lerp(OSSICONE, nh.lerp(OSSICONE, PATCH, 0.35), t)
    on_head = nh.smoothstep(-0.06, 0.06, hs)
    # small, sparse spots on the cheeks and behind the eyes
    line, cell = patch_field(p, 2.4)
    v = noise.noise(cell * 0.37 + Vector((0.3, 0.7, 0.1)))
    spot_col = nh.lerp(PATCH, PATCH_WARM, nh.smoothstep(-0.2, 0.5, v))
    spot = (1.0 - line) * nh.smoothstep(0.0, 0.2, noise.noise(cell * 1.3 + Vector((4, 1, 2))) + 0.25)
    c = nh.lerp(nh.lerp(CREAM, CREAM_PALE, 0.5), spot_col, 0.9 * spot * nh.smoothstep(0.6, 0.42, hs))
    up = n.dot(HU)
    # tan blaze over the forehead and nasal bridge, fading on the sides
    blaze = nh.smoothstep(0.05, 0.6, up) * nh.smoothstep(0.08, 0.2, hs) * nh.smoothstep(0.98, 0.86, hs)
    blaze = max(blaze, nh.smoothstep(0.55, 0.85, up) * nh.smoothstep(-0.02, 0.1, hs) * nh.smoothstep(0.98, 0.9, hs))
    c = nh.lerp(c, FACE_TAN, 0.9 * blaze)
    # pale ring round each eye
    for s in (-1, 1):
        de = (p - hp(EYE_S, s * 0.19 * L, EYE_U * L)).length
        c = nh.lerp(c, CREAM_PALE, 0.85 * nh.smoothstep(0.13 * L, 0.08 * L, de))
    # dark nose round the nostrils, orange-tan lips below
    nose = nh.smoothstep(0.88, 0.93, hs) * nh.smoothstep(0.01 * L, 0.04 * L, hu) * nh.smoothstep(0.10 * L, 0.05 * L, abs(hx))
    c = nh.lerp(c, NOSE_DARK, 0.6 * nose)
    lip = nh.smoothstep(0.86, 0.95, hs) * nh.smoothstep(0.0, -0.03 * L, hu)
    c = nh.lerp(c, LIP, 0.75 * lip)
    return nh.lerp(neck_col, c, on_head)


def paint_faces(bm):
    """Colour each face flat by its centre, so the patch borders stay crisp and ragged."""
    bm.normal_update()
    col = bm.loops.layers.color["Col"]
    for f in bm.faces:
        c = coat_color(f.calc_center_median(), f.normal)
        for l in f.loops:
            l[col] = (c[0], c[1], c[2], 1.0)
        f.smooth = True


def fur_displace(bm, amount=0.0018, freq=60.0):
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * noise.noise(v.co * freq) * amount


# ---------------------------------------------------------------- details

def ossicone_tuft(mb, s):
    """The black hair tuft on top of each (fused) ossicone: a bushy cap of short bristles."""
    L = HEAD_L
    base, top = ossicone_axis(s)
    d = (top - base).normalized()
    c = top + d * (0.01 * L)
    c = top + d * (0.035 * L)
    mb.add(oriented(c - d * (0.02 * L), (0.07 * L, 0.07 * L, 0.04 * L), roll=s * 15, segments=10, rings=7), (0.22, 0.16, 0.11))   # worn dark-brown knob


def ear_frame(s):
    L = HEAD_L
    base = hp(0.05, s * 0.10 * L, 0.10 * L)
    out = Vector((s * 0.80, 0.55, 0.25)).normalized()        # out, back and a little up
    n0 = Vector((s * 0.35, -1.0, 0.1))
    nrm = (n0 - out * n0.dot(out)).normalized()             # the cup opens forward and out
    wid = out.cross(nrm).normalized()
    return base, out, nrm, wid


def ear_half_width(u):
    half = 0.14 * HEAD_L
    u = min(max(u, 0.0), 1.0)
    return half * (0.85 * math.sin(math.pi * u ** 0.85) ** 0.7 + 0.35 * (1.0 - u) ** 3)


def ear(mb, s):
    """A large leaf-shaped ear, cupped forward, with a white rim and dark hair inside."""
    L = HEAD_L
    length = 0.37 * L
    base, out, nrm, wid = ear_frame(s)
    nu, nv = 11, 8
    bm = bmesh.new()
    sheets = []
    for side in (1, -1):
        grid = []
        for i in range(nu + 1):
            u = i / nu * 0.985
            hw = ear_half_width(u)
            th = 0.012 * L * (1.6 - u)
            row = []
            for j in range(nv):
                v = -1.0 + 2.0 * j / (nv - 1)
                cup = 0.5 * (1.0 - v * v) * hw * min(1.0, u * 3.0)
                pnt = base + out * (u * length) + wid * (v * hw) - nrm * cup + nrm * (side * th * 0.5)
                row.append(bm.verts.new(pnt))
            grid.append(row)
        sheets.append(grid)
    f, bk = sheets
    for i in range(nu):
        for j in range(nv - 1):
            bm.faces.new((f[i][j], f[i + 1][j], f[i + 1][j + 1], f[i][j + 1]))
            bm.faces.new((bk[i][j + 1], bk[i + 1][j + 1], bk[i + 1][j], bk[i][j]))
        for j in (0, nv - 1):
            q = (f[i][j], bk[i][j], bk[i + 1][j], f[i + 1][j])
            bm.faces.new(q if j == 0 else q[::-1])
    for i in (0, nu):
        for j in range(nv - 1):
            q = (f[i][j], f[i][j + 1], bk[i][j + 1], bk[i][j])
            bm.faces.new(q if i == 0 else q[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def color(co, n):
        d = co - base
        u = d.dot(out) / length
        v = d.dot(wid) / max(ear_half_width(u * 0.985), 1e-4)
        if n.dot(nrm) > 0.0:   # inside the cup
            dark = nh.smoothstep(0.75, 0.35, abs(v)) * nh.smoothstep(0.05, 0.2, u) * nh.smoothstep(0.8, 0.55, u)
            return nh.lerp((0.97, 0.95, 0.90), EAR_DARK, 0.85 * dark)
        # back of the ear: coat-coloured tan, a pale rim at the edge
        return nh.lerp(nh.lerp(FACE_TAN, CREAM, 0.45), CREAM_PALE, nh.smoothstep(0.7, 0.95, abs(v)))
    mb.add(bm, color)


SURF = {}   # build() puts a BVH of the fused body here, so the face details sit on its surface


def surface_hit(origin, direction):
    loc, nrm, _, _ = SURF["tree"].ray_cast(origin, direction)
    return loc, nrm


def aligned(center, radii, normal, forward, segments=12, rings=8):
    """An ellipsoid whose z radius lies along `normal` and y radius along `forward`."""
    z = normal.normalized()
    y = (forward - z * forward.dot(z)).normalized()
    x = y.cross(z)
    bm = nh.uv_ellipsoid((0, 0, 0), radii, segments=segments, rings=rings)
    m = Matrix((x, y, z)).transposed().to_4x4()
    nh.transform(bm, m)
    nh.transform(bm, Matrix.Translation(center))
    return bm


def eye(mb, s):
    """A big dark almond eye half-sunk under the hooded upper lid, with a dark lash line."""
    L = HEAD_L
    side = Vector((s, 0, 0))
    target = hp(EYE_S, 0, EYE_U * L)
    loc, nrm = surface_hit(target + side * 0.2, -side)
    rx = 0.032 * L
    ec = loc - side * (0.2 * rx)
    look = (side * 0.85 + HF * 0.53).normalized()        # sideways and a little forward
    mb.add(aligned(ec, (0.056 * L, 0.032 * L, rx), look, HU, segments=16, rings=10), EYE)
    lash = []
    for k in range(9):
        t = -1.0 + 2.0 * k / 8
        r = math.sqrt(max(0.0, 1.0 - t * t))
        q = ec + HF * (t * 0.060 * L) + HU * (0.029 * L * r + 0.004 * L)
        hit, _ = surface_hit(q + side * 0.2, -side)
        lash.append((hit if hit is not None else q) - side * (0.002 * L))
    mb.add(nh.tube(lash, [0.004 * L] + [0.009 * L] * 7 + [0.004 * L], sides=6), TUFT)


def nose_and_mouth(mb):
    L = HEAD_L
    for s in (-1, 1):   # big oval nostrils on the front-top of the nose, in dark skin
        q = hp(0.94, s * 0.058 * L, 0.06 * L)
        d = (HF * 0.75 + HU * 0.6 + Vector((s * 0.25, 0, 0))).normalized()
        loc, nrm = surface_hit(q + d * 0.2, -d)
        if loc is not None:
            mb.add(aligned(loc - nrm * (0.002 * L), (0.011 * L, 0.040 * L, 0.007 * L), nrm,
                           HU + Vector((-s * 0.55, 0, 0)), segments=12, rings=6), NOSE)
    # the mouth line under the overhanging upper lip, round the front
    pts = []
    for s_ in (-1, 1):
        side = []
        for st in (0.68, 0.76, 0.84, 0.91, 0.97):
            q = hp(st, 0, -0.085 * L)   # under the overhanging upper lip, above the deeper chin
            d = Vector((s_, 0, 0)) if st < 0.95 else (Vector((s_, 0, 0)) + HF).normalized()
            loc, nrm = surface_hit(q + d * 0.2, -d)
            if loc is not None:
                side.append(loc - nrm * (0.003 * L))
        pts += side if s_ < 0 else side[::-1]
        if s_ < 0:
            loc, nrm = surface_hit(hp(1.0, 0, -0.085 * L) + HF * 0.2, -HF)
            if loc is not None:
                pts.append(loc - nrm * (0.003 * L))
    mb.add(nh.tube(pts, [0.007 * L] * len(pts), sides=6), NOSE)


def details(mb):
    for s in (-1, 1):
        ossicone_tuft(mb, s)
        ear(mb, s)
        eye(mb, s)
    nose_and_mouth(mb)
    for name, (x, y, stride) in LEGS.items():
        hy = y + stride
        for half in (-1, 1):  # cloven hooves
            hx = x + half * 0.012
            mb.add(nh.tube([(hx, hy + 0.012, 0.05), (hx, hy + 0.002, 0.026), (hx, hy - 0.012, 0.006),
                            (hx + half * 0.002, hy - 0.026, 0.0)],
                           [0.013, 0.014, 0.0135, 0.005], sides=8, scale_xy=(1.0, 0.8)), HOOF)
    # black tassel at the end of the tail
    base = Vector((0, 0.48, 0.74))
    for k in range(8):
        a = k / 8 * math.tau
        mb.add(nh.tube([base, base + Vector((math.cos(a) * 0.018, math.sin(a) * 0.012, -0.10 - 0.02 * (k % 2)))],
                       [0.008, 0.0], sides=4), TUFT)


LEG_DROP = 0.28   # the parts are laid out with ~30% too long legs; pull the body down onto shorter legs
LEG_TOP = 0.95    # below this (legs), heights are compressed; above, everything moves down by LEG_DROP
LEG_FOOT = 0.08   # hooves and pasterns keep their height


def shorten_legs(z):
    """Belly clearance 0.46 -> ~0.37 of the height, withers ~0.63 (photos of adult bulls)."""
    if z >= LEG_TOP:
        return z - LEG_DROP
    if z <= LEG_FOOT:
        return z
    return LEG_FOOT + (z - LEG_FOOT) * (LEG_TOP - LEG_DROP - LEG_FOOT) / (LEG_TOP - LEG_FOOT)


def in_head(co):
    return co.z > 1.8 and head_local(co)[0] > -0.06


def build():
    b = Parts()
    torso(b)
    for name in LEGS:
        leg(b, name)
    head(b)
    tail(b)
    fused = b.fuse(voxel=HEAD_VOXEL, smooth=5, smooth_factor=0.5)
    fur_displace(fused)
    # decimate the head and the body each to its own share: the face gets ~1/4 of the budget
    def count(bm):
        head = sum(len(f.verts) - 2 for f in bm.faces if in_head(f.calc_center_median()))
        return head, sum(len(f.verts) - 2 for f in bm.faces) - head
    head_n, body_n = count(fused)
    fused = decimate(fused, body_n + HEAD_TRIS, keep=lambda co: not in_head(co))
    head_n, body_n = count(fused)
    fused = decimate(fused, head_n + BODY_TRIS - HEAD_TRIS, keep=in_head)
    print("HEAD_TRIS", *count(fused))
    # keep the dark mane (tagged before fusing), repaint the rest of the coat
    col = fused.loops.layers.color["Col"]
    mane = {f for f in fused.faces if sum(l[col][0] for l in f.loops) / len(f.loops) < 0.5}
    paint_faces(fused)
    for f in mane:
        for l in f.loops:
            l[col] = (*MANE, 1.0)

    from mathutils.bvhtree import BVHTree
    SURF["tree"] = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused)
    details(mb)
    obj = mb.to_object("MaasaiGiraffe", roughness=0.8)
    for v in obj.data.vertices:
        v.co.z = shorten_legs(v.co.z)
    nh.ground_to_zero(obj)
    return obj


def render_head(path):
    scene = bpy.context.scene
    cam = scene.camera
    target = hp(0.4) - Vector((0, 0, LEG_DROP))
    cam.location = target + Vector((0.45, -0.5, 0.15))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    out = Path(path)
    scene.render.filepath = str(out.with_name(f"{out.stem}_head.png"))
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    nh.run(build, "MaasaiGiraffe", ground=(0.55, 0.50, 0.30), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render" in argv:
        render_head(argv[argv.index("--render") + 1])
