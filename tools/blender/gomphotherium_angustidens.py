"""
Procedural Gomphotherium angustidens (Middle Miocene of Europe) for map colonies.

The classic "four-tusker" gomphothere, a bull mid-stride: smaller and longer
than an elephant, with a long barrel body, a nearly level back, and
pillar legs ending in round feet with pale toenails. The head is held
low and is long and flat-browed (no tall elephant dome). Its long lower jaw
angles down and forward like a spout and carries a pair of short, straight lower
tusks at its tip; the trunk lies along the top of that jaw, runs out past the
lower tusks and then droops down, curling forward at the tip. A long pair of
upper tusks leaves the face beside the jaw, curves down and then sweeps
forward and up, reaching well past the lower ones. Rounded, moderately sized
ears lie back against the neck, and a thin tail ends in a tuft of black hair.

The body, legs, head, jaw and trunk are built from overlapping parts and fused
into one seamless surface; the skin is sculpted with a network of wrinkles
(rings across the trunk, folds at the knees, on the neck and the jaw) and
painted grey with darker creases. Ears, tusks, eyes, toenails and the tail
tuft are crisp details on top.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/gomphotherium_angustidens.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/GomphotheriumAngustidens.fbx
  (--quality: also _LOD1, _LOD2, _Hero and the _N normal map, see nh_quality.py)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402

SKIN = (0.44, 0.42, 0.39)        # warm mid grey
SKIN_DARK = (0.27, 0.26, 0.25)   # creases, the underside
SKIN_DUST = (0.53, 0.48, 0.41)   # dried mud on the back and legs
EAR_INNER = (0.47, 0.40, 0.39)   # pinkish-grey inside with veins
VEIN = (0.35, 0.28, 0.28)
IVORY = (0.95, 0.92, 0.84)       # clean pale tusk tips
IVORY_BASE = (0.78, 0.67, 0.47)  # yellowed ivory at the sockets
NAIL = (0.70, 0.66, 0.58)
EYE = (0.10, 0.06, 0.04)
HAIR = (0.06, 0.05, 0.05)

VOXEL = 0.012
BODY_TRIS = 13500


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
    """Smooth resample of a polyline (and per-point radii packed as the 4th value)."""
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


def seg_param(path, p):
    """(distance to the polyline, arc position 0..1)."""
    best = (1e9, 0.0)
    total = len(path) - 1
    for i in range(total):
        a, c = Vector(path[i]), Vector(path[i + 1])
        ab = c - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
        d = (a + ab * t - p).length
        if d < best[0]:
            best = (d, (i + t) / total)
    return best


# ---------------------------------------------------------------- anatomy

FLOOR = -0.24     # the legs reach down to here (the body was first drawn on legs this much shorter)
JAW_HINGE = (-0.72, 0.80)
JAW_DIP = math.radians(20)  # the long lower jaw angles this much further down than first drawn


def dip(pt, w=1.0):
    """pt turned down about the jaw hinge by JAW_DIP (times w)."""
    x, y, z = pt
    f, dz = JAW_HINGE[0] - y, z - JAW_HINGE[1]
    c, s = math.cos(JAW_DIP * w), math.sin(JAW_DIP * w)
    return (x, JAW_HINGE[0] - (f * c + dz * s), JAW_HINGE[1] + dz * c - f * s)


def dip_trunk(pt):
    f = JAW_HINGE[0] - pt[1]
    return dip(pt, max(0.0, min(1.0, (f - 0.24) / 0.22)))


# the trunk leaves the face, lies along the top of the long lower jaw, runs out past the
# lower tusks and droops down in front of them, the tip curling forward
# (long-jawed gomphotheres: the trunk reached not much past the lower tusk tips, so they show)
TRUNK = [(0, -1.00, 0.96), (0, -1.08, 0.895), (0, -1.18, 0.86), (0, -1.34, 0.835),
         (0, -1.50, 0.815), (0, -1.62, 0.80), (0, -1.72, 0.77), (0, -1.79, 0.72),
         (0, -1.83, 0.66), (0, -1.85, 0.615)]
TRUNK = [dip_trunk(q) for q in TRUNK]
TRUNK_R = [0.125, 0.105, 0.088, 0.077, 0.069, 0.063, 0.058, 0.053, 0.048, 0.043]

# the long lower jaw (mandibular symphysis): a deep jaw angle under the cheeks narrowing
# into a forward spout that holds the lower tusks
JAW = [(0, -0.72, 0.80), (0, -0.90, 0.74), (0, -1.08, 0.69), (0, -1.24, 0.665), (0, -1.38, 0.655),
       (0, -1.46, 0.652)]
JAW = [dip(q) for q in JAW]
JAW_R = [0.16, 0.14, 0.12, 0.105, 0.09, 0.05]

LEGS = {  # name: (x, y, stride) -- walking: left-front and right-hind forward
    "lf": (-0.23, -0.38, -0.10), "rf": (0.23, -0.38, 0.06),
    "lh": (-0.235, 0.58, 0.05), "rh": (0.235, 0.58, -0.10),
}


def torso(b):
    def barrel(n):
        return 1.0 + 0.06 * max(0.0, -n.z)              # sagging belly
    b.add(oriented((0, 0.06, 0.86), (0.43, 0.76, 0.38), pitch=3, segments=32, rings=22, deform=barrel))   # widest mid-body
    b.add(oriented((0, -0.34, 0.92), (0.38, 0.34, 0.39)))           # deep chest
    b.add(oriented((0, -0.30, 1.16), (0.17, 0.26, 0.10)))           # withers
    b.add(oriented((0, 0.14, 1.12), (0.18, 0.40, 0.08)))            # level back
    b.add(oriented((0, 0.54, 0.88), (0.30, 0.30, 0.32)))            # rump, rounding off behind (egg-shaped from above)
    b.add(oriented((0, 0.56, 1.10), (0.15, 0.17, 0.09)))            # hip bones
    b.add(oriented((0, 0.10, 0.58), (0.35, 0.56, 0.16)))            # belly
    for s in (-1, 1):
        b.add(oriented((s * 0.23, -0.40, 0.88), (0.16, 0.24, 0.30), pitch=-10))  # shoulder
        b.add(oriented((s * 0.215, 0.56, 0.85), (0.15, 0.25, 0.29), pitch=10))    # haunch


def lz(z, top):
    """Height on a leg first drawn from z=0 up to top, stretched down to the real ground FLOOR."""
    return FLOOR + z * (top - FLOOR) / top


def leg(b, name):
    x, y, stride = LEGS[name]
    front = y < 0
    top = 0.82 if front else 0.80
    knee_z = 0.42 if front else 0.44
    r_top, r_knee, r_foot = (0.205, 0.152, 0.158) if front else (0.215, 0.147, 0.148)
    knee_y = y + stride * 0.5 + (0.0 if front else -0.03)
    pts = [(x * 0.95, y, top), (x, y + stride * 0.15, lz(0.62, top)), (x, knee_y, lz(knee_z, top)),
           (x, y + stride * 0.85, lz(0.21, top)), (x, y + stride, FLOOR + 0.065), (x, y + stride, FLOOR)]
    radii = [r_top, r_top * 0.88, r_knee, r_knee * 0.93, r_foot, r_foot * 1.05]
    b.add(smooth_tube(pts, radii, steps=3, sides=18))
    if front:  # the elbow point behind the upper arm
        b.add(oriented((x, y + stride * 0.15 + 0.08, lz(0.66, top)), (r_knee * 0.85, r_knee * 0.8, 0.07)))
    b.add(oriented((x, knee_y - (0.02 if front else -0.02), lz(knee_z, top)), (r_knee * 1.02, r_knee * 0.98, 0.07)))
    b.add(oriented((x, y + stride - 0.01, FLOOR + 0.05), (r_foot * 1.12, r_foot * 1.18, 0.05)))  # round foot pad


# Face (Gomphotherium skulls in side and front view, Horsfall's restoration, Asian elephant faces):
# a rounded, moderately high cranium (lower than an elephant's dome) whose forehead slopes forward
# and down in one line into a WIDE trunk root sitting on the long tusk sockets (premaxillae); the
# sockets flank the trunk root and carry the upper tusks out low and forward; small deep-set eyes
# on the side of the head above the back of the tusk sockets, with a temporal hollow behind them
# and the ear root behind that; the mouth opens under the trunk onto the long lower jaw.
EYE_AT = (0.22, -0.865, 1.06)    # (half spacing, y, z) aimed for; snapped onto the fused skin
HOLLOW_AT = (0.21, -0.75, 1.16)   # temporal hollow


def head(b):
    b.add(oriented((0, -0.76, 1.07), (0.27, 0.28, 0.23), pitch=-15, segments=28, rings=20))  # cranium
    b.add(oriented((0, -0.72, 1.165), (0.22, 0.20, 0.12), pitch=-20, segments=24, rings=16))   # rounded crown
    b.add(oriented((0, -0.88, 1.09), (0.21, 0.11, 0.17), pitch=-35, segments=24, rings=16))   # sloping forehead
    for s in (-1, 1):
        b.add(oriented((s * 0.075, -0.93, 1.15), (0.075, 0.055, 0.07), pitch=-35))        # bosses over the trunk root
        b.add(oriented((s * 0.14, -0.84, 0.97), (0.10, 0.12, 0.12), pitch=-20))          # face side / cheek
        # tusk sockets: broad, round the tusk roots, running forward-down beside the trunk root
        b.add(smooth_tube([(s * 0.11, -0.82, 1.04), (s * 0.135, -0.90, 0.95), (s * 0.15, -0.96, 0.87)],
                          [0.085, 0.080, 0.070], steps=2, sides=16))
    b.add(smooth_tube([(0, -0.52, 0.98), (0, -0.66, 1.04)], [0.27, 0.25], steps=1, sides=18))  # neck
    b.add(oriented((0, -0.70, 0.80), (0.13, 0.12, 0.11)))              # throat under the jaw angle
    # trunk root: wide and flat-fronted, carrying the forehead line down into the trunk
    b.add(smooth_tube([(0, -0.84, 1.22), (0, -0.92, 1.11), (0, -0.97, 1.02), (0, -1.00, 0.96)],
                      [0.10, 0.145, 0.145, 0.13], steps=3, sides=20, scale_xy=(1.22, 0.82)))
    # the long lower jaw, a little wider than deep
    b.add(smooth_tube(JAW, JAW_R, steps=4, sides=18, scale_xy=(1.05, 0.95)))
    b.add(oriented(dip((0, -1.40, 0.645)), (0.10, 0.08, 0.08), pitch=-math.degrees(JAW_DIP)))             # rounded jaw tip round the tusk roots
    b.add(smooth_tube(TRUNK, TRUNK_R, steps=4, sides=16))


EYE_RIM = (0.13, 0.11, 0.10)     # wet dark skin of the lid rims
EYE_SPOTS = []


def snap(tree, s, at, inward=0.5):
    """Point on the fused skin seen from the side at (s*x, y, z), and its normal."""
    x, y, z = at
    hit, n, _i, _d = tree.ray_cast(Vector((s * (x + inward), y, z)), Vector((-s, 0, 0)))
    return hit, n


def groove(x, sharp=0.8):
    """0..1 narrow groove once per period of sin(x)."""
    return nh.smoothstep(sharp, 0.99, 0.5 + 0.5 * math.sin(x))


def carve_face(bm):
    """Sinks the eye sockets, the temporal hollows and the mouth corners into the fused head and
    rings the eyes with lid folds (geometry, so they shade at map size). Returns the eye spots."""
    from mathutils.bvhtree import BVHTree
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    spots, dents = [], []
    for s in (-1, 1):
        e, en = snap(tree, s, EYE_AT)
        h, _hn = snap(tree, s, HOLLOW_AT)
        spots.append((e, en))
        dents += [(e, 0.036, 0.010), (h, 0.075, 0.026)]
        mouth = [snap(tree, s, (0.13, -0.86 - 0.025 * k, 0.835 - 0.012 * k), 0.4)[0] for k in range(5)]
        dents += [(m, 0.022, 0.010) for m in mouth if m is not None]   # mouth line under the trunk
    offs = []
    for v in bm.verts:
        if v.co.y > -0.55 or v.co.z < 0.70:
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
                upper = nh.smoothstep(-0.005, 0.015, rel.z)               # the upper lid hoods the eye
                d -= (0.006 + 0.008 * upper) * math.exp(-((q - 0.026 + 0.006 * upper) / 0.010) ** 2)
                d += 0.004 * groove(q * math.tau * 45.0, 0.6) * nh.smoothstep(0.09, 0.045, q)  # wrinkle rings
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
        c = e - n * 0.010
        mb.add(oriented(c, (0.012, 0.021, 0.010), yaw=yaw, segments=14, rings=10), EYE_RIM)
        mb.add(oriented(c + n * 0.004 - Vector((0, 0, 0.002)), (0.010, 0.013, 0.0088), yaw=yaw, segments=12, rings=8), EYE)


def face_zone(co):
    """1 on the face (forehead, eyes, trunk root, mouth), half on the trunk and jaw."""
    face = nh.smoothstep(-0.62, -0.74, co.y) * nh.smoothstep(0.78, 0.90, co.z) * nh.smoothstep(1.10, 0.98, -co.y)
    if co.y < -0.95 and seg_param(TRUNK, co)[0] < 0.16:
        face = max(face, 0.5)
    if co.y < -0.70 and seg_param(JAW, co)[0] < 0.2:   # the long lower jaw: no torn facets
        face = max(face, 0.7)
    return face


def tail(b):
    # gomphotheres had very short tails (G. steinheimense: 20 caudals; Larramendi 2016)
    pts = [(0, 0.84, 1.00), (0, 0.92, 0.88), (0, 0.945, 0.76), (0.02, 0.945, 0.68)]
    b.add(smooth_tube(pts, [0.040, 0.026, 0.019, 0.015], steps=3, sides=8))


# ---------------------------------------------------------------- skin

def cracks(p, scale, width):
    """1 on the thin lines between voronoi cells (the cracked-mud pattern of the skin)."""
    d = noise.voronoi(p * scale)[0]
    return 1.0 - nh.smoothstep(0.0, width, d[1] - d[0])


def wrinkles(p, n):
    """0..1 crease depth at p."""
    w = 0.0
    d, s = seg_param(TRUNK, p)
    if d < 0.13 and p.y < -0.98 and (d < 0.09 or p.z > 0.6):
        ring = 0.5 + 0.5 * math.sin(s * 120.0 + noise.noise(p * 8.0) * 1.5)
        w = max(w, nh.smoothstep(0.75, 0.98, ring) * nh.smoothstep(0.03, 0.14, s))
    # cracked-mud network everywhere, coarse and fine
    w = max(w, 0.55 * cracks(p, 9.0, 0.06), 0.4 * cracks(p, 24.0, 0.06))
    # horizontal folds around the knees and ankles
    if p.z < 0.42:  # (the knees sit near z=0.25)
        for x, y, stride in LEGS.values():
            if math.hypot(p.x - x, p.y - (y + stride * 0.5)) < 0.21:
                band = 0.5 + 0.5 * math.sin(p.z * 95.0 + noise.noise(p * 6.0) * 2.0)
                w = max(w, 0.9 * nh.smoothstep(0.75, 0.97, band) * nh.smoothstep(0.07, 0.18, p.z - FLOOR))
    # vertical folds on the neck behind the head
    if -0.66 < p.y < -0.48 and p.z > 0.85 and abs(p.x) < 0.24:
        w = max(w, 0.8 * nh.smoothstep(0.8, 0.97, 0.5 + 0.5 * math.sin(p.y * 150.0 + p.z * 8.0)))
    # fine lengthwise folds on the sides of the lower jaw
    dj, sj = seg_param(JAW, p)
    if dj < 0.17 and p.z < 0.74 and abs(p.x) > 0.05:
        w = max(w, 0.35 * nh.smoothstep(0.82, 0.97, 0.5 + 0.5 * math.sin(p.z * 130.0 + noise.noise(p * 7.0) * 1.5)))
    return w


def sculpt(bm):
    bm.normal_update()
    offs = []
    for v in bm.verts:
        p, n = v.co, v.normal
        d = -0.007 * wrinkles(p, n) + 0.002 * noise.noise(p * 7.0)
        offs.append((v, n * d))
    for v, o in offs:
        v.co += o
    bm.normal_update()


def skin_color(p, n):
    c = nh.lerp(SKIN, SKIN_DUST, 0.4 * nh.smoothstep(0.5, 0.95, n.z) * nh.smoothstep(0.95, 1.2, p.z))
    c = nh.lerp(c, SKIN_DARK, 0.45 * nh.smoothstep(-0.3, -0.85, n.z))
    c = nh.lerp(c, SKIN_DARK, 0.8 * wrinkles(p, n))
    for e in EYE_SPOTS:  # dark wet skin round the eye and the tear streak below it
        rel = p - e
        c = nh.lerp(c, SKIN_DARK, 0.6 * math.exp(-(rel.length / 0.035) ** 2)
                    + 0.35 * math.exp(-(rel.y / 0.02) ** 2 - (rel.x / 0.05) ** 2) * nh.smoothstep(0.0, -0.03, rel.z) * nh.smoothstep(-0.12, -0.05, rel.z))
    c = nh.lerp(c, SKIN_DUST, 0.35 * nh.smoothstep(0.30, 0.04, p.z - FLOOR))   # mud on the lower legs
    m = noise.noise(p * 5.0)
    return tuple(max(0.0, v * (1.0 + 0.08 * m)) for v in c)


# ---------------------------------------------------------------- details

EAR_SHAPE = [  # (back, up): a rounded, moderately sized ear, a little taller than wide, short lobe
    (0.0, 0.08), (0.06, 0.14), (0.16, 0.16), (0.26, 0.13), (0.32, 0.04), (0.33, -0.08),
    (0.29, -0.20), (0.21, -0.29), (0.12, -0.33), (0.05, -0.30), (0.01, -0.19), (-0.01, -0.06),
]

EAR_SCALE = 1.05


def ear_outline():
    closed = EAR_SHAPE + EAR_SHAPE[:3]
    pts = catmull([(u * EAR_SCALE, v * EAR_SCALE, 0.0) for u, v in closed], 4)
    pts = pts[4:4 + 4 * len(EAR_SHAPE)]  # one full loop, the end segments only steer the tangents
    return [tuple(p) for p in pts]


def ear(mb, s):
    bm = nh.flat_panel(ear_outline(), thickness=0.018)
    for v in bm.verts:  # cupped, the rim curling toward the body
        u, w = v.co.x, v.co.y
        k = u / (0.33 * EAR_SCALE)
        v.co.z += 0.012 * math.sin(math.pi * min(1.0, k)) - 0.008 * k ** 3 + 0.008 * math.sin(w * 8.0)
    rot = Matrix(((0, 0, s), (1, 0, 0), (0, 1, 0))).to_4x4()  # local x=back, y=up, z=out -> world
    nh.transform(bm, rot)
    nh.transform(bm, Matrix.Rotation(math.radians(-s * 14), 4, "Z"))  # laid back against the neck
    nh.transform(bm, Matrix.Translation(Vector((s * 0.27, -0.68, 1.11))))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def color(co, n):
        inner = nh.smoothstep(-0.1, -0.5, n.x * s)
        c = nh.lerp(skin_color(co, n), EAR_INNER, inner)
        vein = 1.0 - nh.smoothstep(0.0, 0.12, noise.cell(co * 14.0))
        return nh.lerp(c, VEIN if inner > 0.5 else SKIN_DARK, 0.55 * vein)
    mb.add(bm, color)
    mb.add(oriented((s * 0.225, -0.69, 1.03), (0.04, 0.05, 0.10), yaw=-s * 14, segments=12, rings=8), skin_color)


def tusk(mb, pts, rad):
    color = nh.horn_gradient(pts[0], pts[-1], nh.contrast(IVORY_BASE, SKIN, 0.3), IVORY, start=0.05)
    mb.add(smooth_tube(pts, rad, steps=5, sides=12), color, alpha=nh.IVORY_ALPHA)


def tusks(mb):
    for s in (-1, 1):
        # upper pair: long, down out of the face, then sweeping forward and up
        # (G. angustidens: nearly straight, gently down-curved, spreading apart toward the tips)
        tusk(mb, [(s * 0.14, -0.90, 0.92), (s * 0.155, -0.99, 0.81), (s * 0.168, -1.10, 0.715),
                  (s * 0.182, -1.26, 0.625), (s * 0.197, -1.42, 0.565), (s * 0.212, -1.58, 0.53),
                  (s * 0.224, -1.71, 0.515), (s * 0.232, -1.80, 0.51)],
             [0.052, 0.050, 0.047, 0.043, 0.037, 0.029, 0.018, 0.0])
        # lower pair: short and straight, side by side out of the tip of the long jaw
        tusk(mb, [dip(q) for q in [(s * 0.042, -1.30, 0.645), (s * 0.046, -1.46, 0.64), (s * 0.05, -1.60, 0.635),
                                    (s * 0.052, -1.68, 0.635)]],
             [0.048, 0.047, 0.038, 0.0])


class Parts(nh.MeshBuilder):
    """Body builder: parts are plain skin until the fused surface is repainted."""

    def add(self, src, color=SKIN, smooth=True):
        super().add(src, color, smooth)


def build():
    b = Parts()
    torso(b)
    for name in LEGS:
        leg(b, name)
    head(b)
    tail(b)
    fused = b.fuse(voxel=VOXEL, smooth=14, smooth_factor=0.5)
    spots = carve_face(fused)
    EYE_SPOTS[:] = [e for e, _n in spots]
    sculpt(fused)
    fused = decimate(fused, BODY_TRIS, keep=face_zone)

    mb = nh.MeshBuilder()
    mb.add(fused, skin_color)
    for s in (-1, 1):
        ear(mb, s)
    eyes(mb, spots)
    tusks(mb)
    # toenails: 4 on the front feet, 3 on the hind feet
    for name, (x, y, stride) in LEGS.items():
        front = y < 0
        r = 0.158 if front else 0.148
        for k in range(4 if front else 3):
            a = math.radians((-45 + k * 30) if front else (-35 + k * 35))
            cx, cy = x + math.sin(a) * r * 1.08, y + stride - 0.01 - math.cos(a) * r * 1.12
            mb.add(oriented((cx, cy, FLOOR + 0.033), (0.035, 0.021, 0.027), yaw=math.degrees(a), segments=10, rings=6), NAIL)
    # tail tuft
    for k in range(7):
        a = k / 7 * math.tau
        base = Vector((0.02, 0.945, 0.70))
        mb.add(nh.tube([base, base + Vector((math.cos(a) * 0.022, math.sin(a) * 0.018, -0.09))],
                       [0.008, 0.0], sides=4), HAIR)

    obj = mb.to_object("GomphotheriumAngustidens", roughness=0.85)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "GomphotheriumAngustidens", ground=(0.55, 0.48, 0.32),
           views=((35, 22), (-90, 6), (20, 60), (0, 8)))
