"""
Procedural woolly mammoth (Mammuthus primigenius) for map colonies.

A bull mid-stride with the mammoth silhouette: a high domed skull, a dip behind
it, a tall fatty shoulder hump and a back that slopes steeply down to low
hindquarters; shorter hind legs than front legs, a compact barrel and a short
tail. Small furry ears sit close to the head, the trunk hangs straight with a
two-fingered tip, and the long tusks sweep out, up and inward in a spiral
until the tips nearly cross.

The body is fused from overlapping parts into one seamless surface, then the
coat is displaced into clumped, downward-flowing locks: short on the face and
trunk, long and shaggy on the flanks, the belly skirt and the upper legs,
which is extended by a lofted hair curtain hanging to about knee height
(long vertical locks with a ragged hem). The coat is painted dark
reddish brown with lighter golden tips and a darker underfur, the trunk tip
and foot soles are bare grey skin. Tusks, eyes and toenails are crisp details.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/mammuthus_primigenius.py -- [--render out.png]

Output: Assets/Resources/Models/Species/WoollyMammoth.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402

COAT = (0.24, 0.145, 0.08)        # dark reddish brown
COAT_TIP = (0.46, 0.30, 0.16)    # sun-bleached golden tips of the guard hairs
UNDERFUR = (0.09, 0.055, 0.035)    # dark gaps between the locks
SKIN = (0.30, 0.27, 0.25)        # bare grey skin at the trunk tip and soles
IVORY = (0.90, 0.84, 0.68)       # clean pale tusk tips
IVORY_BASE = (0.70, 0.57, 0.36)  # yellowed, worn ivory at the sockets
NAIL = (0.55, 0.50, 0.42)
EYE = (0.06, 0.04, 0.03)
EYE_RIM = (0.13, 0.10, 0.08)     # wet dark skin of the lid rims

VOXEL = 0.011
BODY_TRIS = 16500


# ---------------------------------------------------------------- helpers

def oriented(center, radii, pitch=0.0, yaw=0.0, roll=0.0, segments=20, rings=14, deform=None):
    """UV ellipsoid rotated about X (pitch), Y (roll) then Z (yaw), degrees, moved to center."""
    bm = nh.uv_ellipsoid((0, 0, 0), radii, segments=segments, rings=rings, deform=deform)
    rot = (Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(roll), 4, "Y")
           @ Matrix.Rotation(math.radians(pitch), 4, "X"))
    nh.transform(bm, rot)
    nh.transform(bm, Matrix.Translation(Vector(center)))
    return bm


def decimate(bm, max_tris, keep=None):
    """Collapse-decimate to about max_tris; keep(co) -> 0..1 spares those vertices (the face)."""
    mesh = bpy.data.meshes.new("_dec")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("_dec", mesh)
    bpy.context.scene.collection.objects.link(obj)
    n = sum(len(p.vertices) - 2 for p in mesh.polygons)
    mod = obj.modifiers.new("dec", "DECIMATE")
    mod.ratio = min(1.0, max_tris / max(n, 1))
    if keep is not None:
        g = obj.vertex_groups.new(name="keep")
        for v in mesh.vertices:  # the group says where to decimate: everywhere but the face
            g.add([v.index], 1.0 - 0.9 * keep(v.co), "REPLACE")
        mod.vertex_group = "keep"
        mod.vertex_group_factor = 1.0
    dg = bpy.context.evaluated_depsgraph_get()
    out = bmesh.new()
    out.from_mesh(obj.evaluated_get(dg).to_mesh())
    obj.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    return out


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


class Parts(nh.MeshBuilder):
    """Body builder: colours are repainted after fusing, so parts default to the coat."""

    def add(self, src, color=COAT, smooth=True):
        super().add(src, color, smooth)


# ---------------------------------------------------------------- anatomy

TRUNK = [(0, -0.975, 1.13), (0, -1.02, 0.98), (0, -1.04, 0.80), (0, -1.04, 0.62),
         (0, -1.035, 0.42), (0, -1.05, 0.26), (0, -1.09, 0.15), (0, -1.15, 0.10), (0, -1.20, 0.105)]
TRUNK_R = [0.135, 0.118, 0.103, 0.093, 0.085, 0.077, 0.07, 0.064, 0.058]

LEGS = {  # name: (x, y, stride, top z) — walking: left-front and right-hind forward
    "lf": (-0.24, -0.34, -0.09, 1.05), "rf": (0.24, -0.34, 0.06, 1.05),
    "lh": (-0.18, 0.40, 0.05, 0.84), "rh": (0.18, 0.40, -0.09, 0.84),
}


# body cross-sections, chest to rump: y, half width, back line z, belly line z, where the section
# is widest (0 belly .. 1 back). The tall hump over the front legs, the back sloping straight
# down to the low hips; below the belly line the hair hangs as a curtain to about knee height
# (SKIRT: y, half width at the hem, hem z), narrowing a little toward the hem.
BODY = [
    (-0.62, 0.20, 1.40, 0.98, 0.50),
    (-0.50, 0.31, 1.56, 0.76, 0.50),
    (-0.36, 0.38, 1.63, 0.68, 0.45),
    (-0.20, 0.40, 1.56, 0.64, 0.42),
    (0.00, 0.40, 1.42, 0.62, 0.42),
    (0.20, 0.37, 1.27, 0.64, 0.47),
    (0.34, 0.31, 1.15, 0.68, 0.50),
    (0.45, 0.25, 1.05, 0.70, 0.50),
    (0.54, 0.18, 0.95, 0.72, 0.50),
    (0.60, 0.10, 0.86, 0.74, 0.50),
    (0.63, 0.03, 0.80, 0.76, 0.50),
]
SKIRT = [
    (-0.52, 0.22, 0.62), (-0.40, 0.35, 0.40), (-0.20, 0.38, 0.33), (0.00, 0.39, 0.32),
    (0.20, 0.355, 0.33), (0.36, 0.28, 0.38), (0.46, 0.20, 0.48), (0.53, 0.12, 0.58), (0.57, 0.04, 0.64),
]


def loft(stations, sides=36, steps=4):
    """Closed body through elliptical cross-sections (y, half width, top z, bottom z, widest)."""
    rows = catmull(stations, steps)
    bm = bmesh.new()
    rings = []
    for y, w, zt, zb, wide in rows:
        zw = zb + (zt - zb) * wide
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            c, s = math.cos(a), math.sin(a)
            x = c * w  # true ellipse (a superellipse exponent < 1 squared off the flanks)
            x *= 1.0 - 0.30 * max(0.0, s) ** 1.6               # the back slopes off a spine ridge
            z = zw + (zt - zw) * s if s >= 0 else zw + (zw - zb) * s
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def torso(b):
    b.add(loft(BODY))
    for s in (-1, 1):
        b.add(oriented((s * 0.23, -0.36, 1.10), (0.15, 0.22, 0.32), pitch=-10))  # shoulder
        b.add(oriented((s * 0.14, 0.36, 0.84), (0.11, 0.16, 0.21), pitch=10))    # haunch


def skirt(b):
    """Long hair hanging below the flanks and belly: a curtain to about knee height."""
    # its top stays buried in the body: well under the back line, which drops steeply at the rump
    top = lambda y, z: max(z + 0.22, min(1.10, 1.10 - 2.2 * max(0.0, y - 0.30)))  # never inverted
    st = [(y, w * 0.98, top(y, z), z, 0.62) for y, w, z in SKIRT]
    b.add(loft(st, sides=28))


def leg(b, name):
    x, y, stride, top = LEGS[name]
    front = y < 0
    knee_z = 0.48 if front else 0.44
    r_top, r_knee, r_foot = (0.16, 0.135, 0.135) if front else (0.165, 0.13, 0.125)
    knee_y = y + stride * 0.5 + (0.0 if front else -0.03)
    pts = [(x * 0.95, y, top), (x, y + stride * 0.15, (top + knee_z) * 0.5), (x, knee_y, knee_z),
           (x, y + stride * 0.85, 0.25), (x, y + stride, 0.07), (x, y + stride, 0.0)]
    radii = [r_top, r_top * 0.9, r_knee, r_knee * 0.93, r_foot, r_foot * 1.05]
    b.add(smooth_tube(pts, radii, steps=3, sides=18))
    b.add(oriented((x, y + stride - 0.01, 0.05), (r_foot * 1.12, r_foot * 1.18, 0.055)))  # round foot


# Face (Royal BC Museum and Prague restorations, the Yuka and Lyuba carcasses, Asian elephant
# face photos): a tall head narrowing up to a single high peak, the highest point of the head,
# with a deep dip behind it to the neck; from the peak the forehead slopes straight down and
# forward into a WIDE trunk root with no step (the trunk is the lower half of the face, about
# half the head's width where the tusks leave); small, deep-set eyes low on the side of the head,
# just behind the face plane, level with the top of the tusk sheaths; small furry ears right behind
# and a little above them; the tusks leave fleshy sheaths beside the trunk root, under the lip; a
# short pointed lower lip under the trunk. The trunk tip has the long upper "finger" and the broad
# lower "mitten" seen on the frozen calves.
EYE_AT = (0.185, -0.865, 1.27)     # (half spacing, y, z) aimed for; snapped onto the fused skin
HOLLOW_AT = (0.19, -0.76, 1.38)    # temporal hollow above and behind the eye


def head(b):
    b.add(oriented((0, -0.75, 1.33), (0.255, 0.25, 0.28), pitch=-12, segments=28, rings=20))   # cranium
    b.add(oriented((0, -0.72, 1.52), (0.19, 0.19, 0.20), pitch=-28, segments=24, rings=16))    # rising crown
    b.add(oriented((0, -0.70, 1.635), (0.135, 0.12, 0.10), pitch=-30, segments=18, rings=12))   # the peak
    b.add(oriented((0, -0.87, 1.36), (0.205, 0.10, 0.24), pitch=-28, segments=24, rings=16))   # sloping forehead
    for s in (-1, 1):
        # broad temples and cheeks: from the front the head is about twice the trunk root's width
        # at eye level (Asian elephant face photos, Antón's restoration), not a narrow dome
        b.add(oriented((s * 0.16, -0.80, 1.27), (0.11, 0.14, 0.17), pitch=-15, segments=20, rings=14))
        b.add(oriented((s * 0.125, -0.86, 1.13), (0.09, 0.10, 0.13), pitch=-15))           # face side into the trunk root
        b.add(smooth_tube([(s * 0.11, -0.84, 1.13), (s * 0.13, -0.90, 1.01), (s * 0.145, -0.935, 0.94)],
                          [0.088, 0.084, 0.080], steps=2, sides=16))                     # tusk sheath, round the tusk
    b.add(oriented((0, -0.88, 0.95), (0.055, 0.07, 0.045), pitch=25))                    # pointed lower lip
    b.add(oriented((0, -0.78, 1.00), (0.15, 0.13, 0.09), pitch=10))                     # lower jaw into the throat
    b.add(smooth_tube([(0, -0.50, 1.24), (0, -0.66, 1.28)], [0.27, 0.25], steps=1, sides=18, scale_xy=(0.85, 1.0)))  # neck
    # trunk root: wide and flat-fronted, carrying the forehead line down into the trunk
    b.add(smooth_tube([(0, -0.82, 1.42), (0, -0.92, 1.27), (0, -0.975, 1.15), (0, -1.01, 1.04), (0, -1.03, 0.94)],
                      [0.10, 0.15, 0.145, 0.13, 0.115], steps=3, sides=20, scale_xy=(1.1, 0.8)))
    b.add(smooth_tube(TRUNK, TRUNK_R, steps=4, sides=16))
    # trunk tip: the long upper finger and the broad, flat lower mitten
    b.add(smooth_tube([(0, -1.205, 0.125), (0, -1.25, 0.15), (0, -1.285, 0.155)], [0.034, 0.026, 0.014], steps=2, sides=10))
    b.add(oriented((0, -1.215, 0.072), (0.072, 0.06, 0.026), pitch=-15, segments=16, rings=8))
    for s in (-1, 1):  # small, round, furry ears (cold adaptation), laid back against the head
        b.add(oriented((s * 0.255, -0.65, 1.33), (0.04, 0.085, 0.10), yaw=-s * 25, roll=s * 10))


def snap(tree, s, at, inward=0.5):
    """Point on the fused skin seen from the side at (s*x, y, z), and its normal."""
    x, y, z = at
    hit, n, _i, _d = tree.ray_cast(Vector((s * (x + inward), y, z)), Vector((-s, 0, 0)))
    return hit, n


def groove(x, sharp=0.8):
    """0..1 narrow groove once per period of sin(x)."""
    return nh.smoothstep(sharp, 0.99, 0.5 + 0.5 * math.sin(x))


def carve_face(bm):
    """Sinks the eye sockets and the temporal hollows into the furred head and rings the eyes
    with lid folds (geometry, so they shade at map size). Returns the two eye spots."""
    from mathutils.bvhtree import BVHTree
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    spots, dents = [], []
    for s in (-1, 1):
        e, en = snap(tree, s, EYE_AT)
        h, _hn = snap(tree, s, HOLLOW_AT)
        spots.append((e, en))
        dents += [(e, 0.036, 0.012), (h, 0.075, 0.026)]
        mouth = [snap(tree, s, (0.13, -0.85 + 0.03 * k, 0.955 + 0.008 * k), 0.4)[0] for k in range(5)]
        dents += [(m, 0.022, 0.010) for m in mouth if m is not None]     # mouth line back from the lip
    offs = []
    for v in bm.verts:
        if v.co.y > -0.55 or v.co.z < 0.9:
            continue
        d = 0.0
        for c, r, depth in dents:
            q = (v.co - c).length
            if q < 2.2 * r:
                d += depth * math.exp(-(q / r) ** 2)
        for e, _n in spots:
            rel = v.co - e
            q = math.sqrt(rel.y ** 2 + (rel.z * 1.6) ** 2 + rel.x ** 2)   # almond: wider than tall
            if q < 0.10:
                upper = nh.smoothstep(-0.005, 0.015, rel.z)                    # the upper lid hoods the eye
                d -= (0.006 + 0.008 * upper) * math.exp(-((q - 0.027 + 0.006 * upper) / 0.010) ** 2)
        if d:
            offs.append((v, -v.normal * d))
    for v, o in offs:
        v.co += o
    bm.normal_update()
    return spots


def eyes(mb, spots):
    """Small dark eyes deep in their sockets under a heavy upper lid."""
    for (e, n), s in zip(spots, (-1, 1)):
        n = Vector((n.x, n.y * 0.6, 0.0)).normalized()     # look sideways and a little forward
        yaw = math.degrees(math.atan2(-n.y, abs(n.x))) * s
        c = e - n * 0.012
        mb.add(oriented(c, (0.012, 0.021, 0.010), yaw=yaw, segments=14, rings=10), EYE_RIM)  # wet almond rim
        mb.add(oriented(c + n * 0.004 - Vector((0, 0, 0.002)), (0.010, 0.013, 0.009), yaw=yaw, segments=12, rings=8), EYE)


def face_zone(co):
    """1 on the face (forehead, eyes, trunk root, lips, trunk tip), half on the trunk."""
    face = nh.smoothstep(-0.62, -0.76, co.y) * nh.smoothstep(0.85, 0.98, co.z) * nh.smoothstep(1.12, 0.98, -co.y)
    if co.y < -0.95 and trunk_param(co)[0] < 0.2:
        face = max(face, 0.5 + 0.5 * nh.smoothstep(0.30, 0.18, co.z))
    return face


def tail(b):
    pts = [(0, 0.60, 0.84), (0, 0.65, 0.74), (0, 0.66, 0.62)]
    b.add(smooth_tube(pts, [0.04, 0.03, 0.025], steps=3, sides=8))


# ---------------------------------------------------------------- coat

FLOW = Vector((0, 0.25, -1.0)).normalized()  # the coat hangs down and a little back


def hair_length(p):
    """How long the coat is at p (model units)."""
    d, s = trunk_param(p)
    if d < 0.16 and p.y < -0.88:
        return 0.01 * (1.0 - nh.smoothstep(0.4, 0.8, s))  # short fuzz, bare toward the tip
    if p.z < 0.12:
        return 0.0                                       # bare feet
    head = nh.smoothstep(-0.75, -0.55, p.y) if p.z > 1.0 else 1.0
    low = nh.smoothstep(1.35, 0.75, p.z)                 # longest on the flanks and skirt
    legs = 0.35 + 0.65 * nh.smoothstep(0.15, 0.50, p.z)  # shorter on the lower legs
    hump = nh.smoothstep(1.35, 1.6, p.z) * 0.5           # shaggy hump and dome
    lips = nh.smoothstep(-0.80, -0.88, p.y) * nh.smoothstep(1.15, 1.04, p.z)  # tusk sheaths, lips: short
    return (0.010 + 0.035 * low * legs + 0.025 * hump) * (0.55 + 0.45 * head) * (1.0 - 0.8 * lips)  # shaggier dome and topknot


def lock_pattern(p, n):
    """0..1 long locks: ridges running along FLOW projected into the surface (straight down on the
    flanks), one every ~6 cm, a little wavy, with finer strands between them."""
    f = FLOW - n * FLOW.dot(n)
    if f.length < 1e-4:
        f = Vector((0, 1, 0)) - n * n.y
    f.normalize()
    across = f.cross(n)
    u = p.dot(across)
    w = p.dot(f)
    phase = u * 110.0 + 2.2 * noise.noise(Vector((u * 5.0, w * 1.2, 2.1)))
    clump = (0.5 + 0.5 * math.sin(phase)) ** 1.5
    fine = 0.5 + 0.5 * noise.noise(Vector((u * 260.0, w * 6.0, 7.7)))
    return clump * 0.75 + fine * 0.25, f


def displace(bm):
    bm.normal_update()
    moves = {}
    for v in bm.verts:
        p, n = v.co.copy(), v.normal.copy()
        amt = hair_length(p)
        if amt <= 0.0:
            moves[v] = Vector((0, 0, 0))
            continue
        td, ts = trunk_param(p)
        if td < 0.16 and p.y < -0.95 and p.z > 0.14:  # the ringed trunk: transverse folds, ~3.5 cm apart
            ring = nh.smoothstep(0.55, 0.95, 0.5 + 0.5 * math.sin(ts * 150.0 + noise.noise(p * 7.0) * 1.2))
            moves[v] = -n * 0.010 * ring * nh.smoothstep(0.03, 0.12, ts)
            continue
        pat, f = lock_pattern(p, n)
        d = n * amt * (0.3 + 0.7 * pat) + FLOW * amt * 0.25 * pat
        d += n * amt * 0.25 * noise.noise(p * 3.0)
        if p.z < 0.80 and n.z < -0.15:
            # the ragged hem: the lock tips hang down below the curtain
            tip = pat * pat * (0.55 + 0.45 * noise.noise(p * 9.0 + Vector((0, 0, 3.3))))
            d.z -= 0.10 * tip * nh.smoothstep(-0.15, -0.6, n.z)
        moves[v] = d
    for v, d in moves.items():
        v.co += d
    hair = [v for v in bm.verts if hair_length(v.co) > 0.02]
    bmesh.ops.smooth_vert(bm, verts=hair, factor=0.4, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()


def trunk_param(p):
    """(distance to trunk axis, arc position 0..1)."""
    best = (1e9, 0.0)
    total = len(TRUNK) - 1
    for i in range(total):
        a, c = Vector(TRUNK[i]), Vector(TRUNK[i + 1])
        ab = c - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
        d = (a + ab * t - p).length
        if d < best[0]:
            best = (d, (i + t) / total)
    return best


EYE_SPOTS = []


def coat_color(p, n):
    pat, _ = lock_pattern(p, n)
    c = nh.lerp(UNDERFUR, COAT, 0.4 + 0.6 * pat)
    c = nh.lerp(c, COAT_TIP, 0.45 * pat * pat * nh.smoothstep(0.0, 0.8, n.z + 0.3))
    c = nh.lerp(c, UNDERFUR, 0.3 * nh.smoothstep(-0.2, -0.8, n.z))
    c = nh.lerp(c, COAT_TIP, 0.15 * max(0.0, noise.noise(p * 4.0)))
    d, s = trunk_param(p)
    if d < 0.16 and p.y < -0.88:
        c = nh.lerp(c, SKIN, nh.smoothstep(0.5, 0.85, s))
    c = nh.lerp(c, SKIN, nh.smoothstep(0.14, 0.06, p.z))
    for e in EYE_SPOTS:  # bare dark skin round the eye
        c = nh.lerp(c, UNDERFUR, 0.7 * math.exp(-((p - e).length / 0.032) ** 2))
    return c


# ---------------------------------------------------------------- details

def tusks(mb):
    for s in (-1, 1):
        # out and down from the sockets, sweeping forward and up, then curling inward
        pts = [(s * 0.10, -0.83, 1.10), (s * 0.15, -0.95, 0.90), (s * 0.24, -1.08, 0.74),
               (s * 0.36, -1.24, 0.70), (s * 0.44, -1.40, 0.80), (s * 0.42, -1.54, 1.02),
               (s * 0.28, -1.60, 1.20), (s * 0.12, -1.54, 1.30), (s * 0.03, -1.44, 1.29)]
        rad = [0.072, 0.068, 0.062, 0.055, 0.047, 0.037, 0.026, 0.014, 0.0]
        # ivory, set well off the dark coat: yellowed root to a clean tip (the gradient runs out
        # to the forward-most bend; the inward curl beyond it stays clean)
        color = nh.horn_gradient(pts[0], pts[4], nh.contrast(IVORY_BASE, COAT, 0.3), IVORY, start=0.05)
        mb.add(smooth_tube(pts, rad, steps=5, sides=12), color, alpha=nh.IVORY_ALPHA)


def build():
    b = Parts()
    torso(b)
    skirt(b)
    for name in LEGS:
        leg(b, name)
    head(b)
    tail(b)
    fused = b.fuse(voxel=VOXEL, smooth=6, smooth_factor=0.5)
    displace(fused)
    spots = carve_face(fused)
    EYE_SPOTS[:] = [e for e, _n in spots]
    fused = decimate(fused, BODY_TRIS, keep=face_zone)

    mb = nh.MeshBuilder()
    mb.add(fused, coat_color)
    eyes(mb, spots)
    tusks(mb)
    for name, (x, y, stride, top) in LEGS.items():
        front = y < 0
        r = 0.135 if front else 0.125
        for k in range(4 if front else 3):
            a = math.radians((-45 + k * 30) if front else (-35 + k * 35))
            cx, cy = x + math.sin(a) * r * 1.08, y + stride - 0.01 - math.cos(a) * r * 1.12
            mb.add(oriented((cx, cy, 0.035), (0.032, 0.02, 0.025), yaw=math.degrees(a), segments=10, rings=6), NAIL)
    # tail tuft of long dark hair
    for k in range(7):
        a = k / 7 * math.tau
        base = Vector((0, 0.665, 0.64))
        mb.add(nh.tube([base, base + Vector((math.cos(a) * 0.03, 0.02 + math.sin(a) * 0.02, -0.14))],
                       [0.012, 0.0], sides=4), UNDERFUR)

    obj = mb.to_object("WoollyMammoth", roughness=0.9)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "WoollyMammoth", ground=(0.80, 0.82, 0.84), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
