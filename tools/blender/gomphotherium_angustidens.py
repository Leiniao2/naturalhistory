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


def decimate(bm, max_tris):
    mesh = bpy.data.meshes.new("_dec")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("_dec", mesh)
    bpy.context.scene.collection.objects.link(obj)
    n = sum(len(p.vertices) - 2 for p in mesh.polygons)
    mod = obj.modifiers.new("dec", "DECIMATE")
    mod.ratio = min(1.0, max_tris / max(n, 1))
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
TRUNK = [(0, -0.96, 1.00), (0, -1.06, 0.91), (0, -1.18, 0.86), (0, -1.34, 0.83),
         (0, -1.50, 0.81), (0, -1.62, 0.795), (0, -1.72, 0.765), (0, -1.79, 0.715),
         (0, -1.83, 0.655), (0, -1.85, 0.61)]
TRUNK = [dip_trunk(q) for q in TRUNK]
TRUNK_R = [0.11, 0.088, 0.074, 0.067, 0.063, 0.059, 0.055, 0.051, 0.047, 0.043]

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
    b.add(oriented((0, 0.10, 0.86), (0.42, 0.76, 0.38), pitch=1, segments=28, rings=20, deform=barrel))
    b.add(oriented((0, -0.34, 0.92), (0.38, 0.34, 0.39)))           # deep chest
    b.add(oriented((0, -0.30, 1.16), (0.17, 0.26, 0.10)))           # withers
    b.add(oriented((0, 0.14, 1.12), (0.18, 0.40, 0.08)))            # level back
    b.add(oriented((0, 0.56, 0.90), (0.35, 0.30, 0.33)))            # rump
    b.add(oriented((0, 0.56, 1.10), (0.15, 0.17, 0.09)))            # hip bones
    b.add(oriented((0, 0.10, 0.58), (0.35, 0.56, 0.16)))            # belly
    for s in (-1, 1):
        b.add(oriented((s * 0.23, -0.40, 0.88), (0.16, 0.24, 0.30), pitch=-10))  # shoulder
        b.add(oriented((s * 0.225, 0.58, 0.87), (0.16, 0.26, 0.30), pitch=10))    # haunch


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


def head(b):
    # long, low skull with a flat brow sloping down into the trunk (no elephant dome)
    b.add(oriented((0, -0.78, 1.07), (0.26, 0.32, 0.21), pitch=-20, segments=24, rings=16))  # cranium
    b.add(oriented((0, -0.70, 1.18), (0.19, 0.24, 0.08), pitch=-10))   # flat skull roof
    b.add(oriented((0, -0.92, 1.02), (0.17, 0.15, 0.14), pitch=-35))   # face / trunk root
    for s in (-1, 1):
        b.add(oriented((s * 0.15, -0.80, 0.93), (0.10, 0.13, 0.11)))   # cheeks
        # tusk sheaths: the long upper tusks leave the face low and to the side
        b.add(smooth_tube([(s * 0.13, -0.86, 0.98), (s * 0.15, -0.95, 0.86)], [0.065, 0.056], steps=1))
    b.add(smooth_tube([(0, -0.52, 0.96), (0, -0.66, 1.02)], [0.27, 0.25], steps=1, sides=18))  # neck
    b.add(oriented((0, -0.70, 0.80), (0.13, 0.12, 0.11)))              # throat under the jaw angle
    # the long lower jaw, a little wider than deep
    b.add(smooth_tube(JAW, JAW_R, steps=4, sides=18, scale_xy=(1.05, 0.95)))
    b.add(oriented(dip((0, -1.40, 0.645)), (0.10, 0.08, 0.08), pitch=-math.degrees(JAW_DIP)))             # rounded jaw tip round the tusk roots
    b.add(smooth_tube(TRUNK, TRUNK_R, steps=4, sides=16))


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
    c = nh.lerp(c, SKIN_DUST, 0.35 * nh.smoothstep(0.30, 0.04, p.z - FLOOR))   # mud on the lower legs
    m = noise.noise(p * 5.0)
    return tuple(max(0.0, v * (1.0 + 0.08 * m)) for v in c)


# ---------------------------------------------------------------- details

EAR_SHAPE = [  # (back, up): a rounded, moderately sized ear, a little taller than wide, short lobe
    (0.0, 0.08), (0.06, 0.14), (0.16, 0.16), (0.26, 0.13), (0.32, 0.04), (0.33, -0.08),
    (0.29, -0.20), (0.21, -0.29), (0.12, -0.33), (0.05, -0.30), (0.01, -0.19), (-0.01, -0.06),
]

EAR_SCALE = 0.85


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
        v.co.z += 0.02 * math.sin(math.pi * min(1.0, k)) - 0.015 * k ** 3 + 0.008 * math.sin(w * 8.0)
    rot = Matrix(((0, 0, s), (1, 0, 0), (0, 1, 0))).to_4x4()  # local x=back, y=up, z=out -> world
    nh.transform(bm, rot)
    nh.transform(bm, Matrix.Rotation(math.radians(-s * 30), 4, "Z"))  # held back, a little off the neck
    nh.transform(bm, Matrix.Translation(Vector((s * 0.245, -0.70, 1.09))))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def color(co, n):
        inner = nh.smoothstep(-0.1, -0.5, n.x * s)
        c = nh.lerp(skin_color(co, n), EAR_INNER, inner)
        vein = 1.0 - nh.smoothstep(0.0, 0.12, noise.cell(co * 14.0))
        return nh.lerp(c, VEIN if inner > 0.5 else SKIN_DARK, 0.55 * vein)
    mb.add(bm, color)
    mb.add(oriented((s * 0.225, -0.695, 1.04), (0.045, 0.055, 0.12), yaw=-s * 20, segments=12, rings=8), skin_color)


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
    sculpt(fused)
    fused = decimate(fused, BODY_TRIS)

    mb = nh.MeshBuilder()
    mb.add(fused, skin_color)
    for s in (-1, 1):
        ear(mb, s)
        # small eyes set low on the long head, with a wrinkled lid ring
        mb.add(oriented((s * 0.212, -0.86, 1.06), (0.022, 0.03, 0.022), yaw=s * 30), SKIN_DARK)
        mb.add(oriented((s * 0.221, -0.868, 1.06), (0.014, 0.02, 0.016), yaw=s * 30), EYE)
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
