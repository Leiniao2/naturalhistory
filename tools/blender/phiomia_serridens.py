"""
Procedural Phiomia serridens (Fayum, Egypt; late Eocene - early Oligocene, ~37-30 Ma) for map
colonies.

An early proboscidean about 2.5 m long and 1.2 m at the shoulder: a pig-to-tapir-sized animal
with a deep body on fairly long pillar legs, a short neck and a long, low head. There is no long
trunk, only a short, mobile, tapir-like proboscis (the nose fused with the upper lip) that droops
over the mouth. A pair of short upper tusks curves down and a little forward at the sides of the
proboscis base, and the long lower jaw ends in two flat, spoon-like lower incisor tusks jutting
forward side by side. Small rounded ears lie back against the head; a thin tail ends in a small
tuft. Round elephant-like feet with pale nails.

The body, legs, head, jaw and proboscis are built from overlapping parts and fused into one
seamless surface; the skin is then sculpted (rings across the proboscis, folds at the knees,
the neck and the corner of the mouth, a fine cracked network) and painted greyish brown, darker
on the back and in the creases, dusty on the lower legs. Ears, tusks, eyes, nails and the tail
tuft are crisp details on top.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/phiomia_serridens.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/PhiomiaSerridens.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_face_post as fp  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402

SKIN = (0.45, 0.39, 0.33)        # greyish brown
SKIN_BACK = (0.34, 0.29, 0.25)   # darker along the back
SKIN_DARK = (0.22, 0.19, 0.16)   # creases, underside
SKIN_DUST = (0.52, 0.46, 0.38)   # dust on the legs
SKIN_PALE = (0.50, 0.45, 0.40)   # paler lips, cheeks and throat
EAR_INNER = (0.46, 0.37, 0.34)
MUZZLE = (0.25, 0.21, 0.19)      # moist proboscis tip
IVORY = (0.93, 0.90, 0.80)
IVORY_BASE = (0.76, 0.66, 0.48)
NAIL = (0.66, 0.61, 0.53)
HAIR = (0.10, 0.08, 0.07)

VOXEL = 0.011
BODY_TRIS = 17000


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


def dist_to_polyline(p, pts):
    """(distance to the polyline, position along it 0..1)."""
    best = (1e9, 0.0)
    total = len(pts) - 1
    for i in range(total):
        a, c = Vector(pts[i]), Vector(pts[i + 1])
        ab = c - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
        d = (a + ab * t - p).length
        if d < best[0]:
            best = (d, (i + t) / total)
    return best


# ---------------------------------------------------------------- anatomy

# short tapir-like proboscis: out of the face, forward over the jaw, drooping at the tip
PROBOSCIS = [(0, -1.14, 0.85), (0, -1.25, 0.815), (0, -1.34, 0.775), (0, -1.41, 0.725), (0, -1.45, 0.675),
             (0, -1.47, 0.64)]
PROBOSCIS_R = [0.10, 0.088, 0.078, 0.07, 0.063, 0.057]
PROBOSCIS_FLAT = (1.2, 0.88)  # broader than deep, like a tapir's
_TIP, _AXIS = Vector(PROBOSCIS[-1]), (Vector(PROBOSCIS[-1]) - Vector(PROBOSCIS[-2])).normalized()
NOSTRILS = [_TIP + _AXIS * 0.035 + Vector((s * 0.026, -0.022, 0.0)) for s in (-1, 1)]

# lower jaw: long, low, narrowing to the symphysis that carries the spoon tusks
JAW = [(0, -0.92, 0.72), (0, -1.10, 0.655), (0, -1.26, 0.605), (0, -1.37, 0.585)]
JAW_R = [0.125, 0.10, 0.078, 0.062]

LEGS = {  # name: (x, y, stride) - walking: left-front and right-hind forward
    "lf": (-0.19, -0.46, -0.08), "rf": (0.19, -0.46, 0.05),
    "lh": (-0.18, 0.66, 0.04), "rh": (0.18, 0.66, -0.08),
}
SHOULDER_Z = 0.78
KNEE_Z = (0.32, 0.34)  # front, hind


def torso(b):
    def barrel(n):
        k = 1.0 + 0.07 * max(0.0, -n.z)                       # round, slightly sagging belly
        k *= 1.0 - 0.03 * max(0.0, n.z) * (1.0 - abs(n.y))   # a gentle dip behind the shoulders
        return k
    b.add(oriented((0, 0.10, 0.80), (0.345, 0.86, 0.30), pitch=1, segments=32, rings=20, deform=barrel))
    b.add(oriented((0, -0.42, 0.84), (0.31, 0.36, 0.30)))           # deep chest
    b.add(oriented((0, -0.46, 1.02), (0.15, 0.24, 0.10)))           # withers, the high point
    b.add(oriented((0, 0.62, 0.84), (0.30, 0.34, 0.28)))            # rump
    b.add(oriented((0, 0.70, 1.02), (0.13, 0.18, 0.08)))            # hip bones
    b.add(oriented((0, 0.02, 0.60), (0.27, 0.56, 0.16)))            # belly
    b.add(oriented((0, 0.08, 0.95), (0.25, 0.72, 0.15), segments=24))  # back: one smooth line from withers to hips
    for k in (-1, 1):
        b.add(oriented((k * 0.12, 0.08, 0.84), (0.23, 0.74, 0.25)))   # flanks, bridging shoulder and haunch
    b.add(oriented((0, -0.14, 0.83), (0.345, 0.46, 0.27)))           # rib cage, widest behind the shoulders
    b.add(oriented((0, -0.60, 0.70), (0.15, 0.14, 0.12)))           # brisket
    for s in (-1, 1):
        b.add(oriented((s * 0.19, -0.48, 0.82), (0.13, 0.22, 0.25), pitch=-10))  # shoulder
        b.add(oriented((s * 0.18, 0.65, 0.81), (0.14, 0.24, 0.26), pitch=10))    # haunch


def leg(b, name):
    x, y, stride = LEGS[name]
    front = y < 0
    top = SHOULDER_Z if front else 0.76
    knee_z = KNEE_Z[0] if front else KNEE_Z[1]
    r_top, r_knee, r_foot = (0.155, 0.112, 0.116) if front else (0.165, 0.108, 0.11)
    knee_y = y + stride * 0.5 + (0.0 if front else -0.03)
    pts = [(x * 0.95, y, top), (x, y + stride * 0.15, 0.54), (x, knee_y, knee_z),
           (x, y + stride * 0.85, 0.15), (x, y + stride, 0.05), (x, y + stride, 0.0)]
    radii = [r_top, r_top * 0.85, r_knee, r_knee * 0.92, r_foot, r_foot * 1.05]
    b.add(smooth_tube(pts, radii, steps=3, sides=18))
    b.add(oriented((x, knee_y - (0.015 if front else -0.015), knee_z), (r_knee * 1.06, r_knee, 0.07)))
    b.add(oriented((x, y + stride - 0.01, 0.04), (r_foot * 1.12, r_foot * 1.2, 0.045)))  # foot pad


def head(b):
    # short thick neck, the head carried low
    b.add(smooth_tube([(0, -0.56, 0.88), (0, -0.72, 0.87), (0, -0.84, 0.87)], [0.24, 0.21, 0.18], steps=2, sides=18))
    # long, low skull: domed at the back, flat forehead sloping to the face
    b.add(oriented((0, -0.92, 0.905), (0.165, 0.22, 0.15), pitch=-6, segments=24, rings=16))   # braincase
    b.add(oriented((0, -1.06, 0.87), (0.14, 0.24, 0.11), pitch=-10, segments=24, rings=16))    # face
    b.add(oriented((0, -1.13, 0.835), (0.115, 0.14, 0.09), pitch=-14))                         # nasal region
    for s in (-1, 1):
        b.add(oriented((s * 0.105, -0.96, 0.82), (0.075, 0.14, 0.085), pitch=-8))   # cheeks / jaw muscles
        b.add(oriented((s * 0.075, -1.20, 0.755), (0.05, 0.09, 0.05), pitch=-20))   # tusk sockets (premaxilla)
        b.add(oriented((s * 0.115, -1.03, 0.94), (0.04, 0.07, 0.035)))              # brow over the eye
    b.add(smooth_tube(PROBOSCIS, PROBOSCIS_R, steps=4, sides=16, scale_xy=PROBOSCIS_FLAT))
    b.add(oriented((0, -1.375, 0.668), (0.07, 0.05, 0.035), pitch=30))                        # nostril disc
    b.add(oriented((0, -1.27, 0.68), (0.085, 0.11, 0.05), pitch=-15))                # upper lip under the proboscis
    # long lower jaw: flat-sided, tapering forward, deep at the back
    b.add(smooth_tube(JAW, JAW_R, steps=4, sides=16, scale_xy=(1.0, 0.85)))
    b.add(oriented((0, -0.92, 0.73), (0.13, 0.12, 0.12)))                           # jaw angle / throat
    b.add(oriented((0, -1.33, 0.575), (0.07, 0.07, 0.048)))                         # chin under the symphysis


def tail(b):
    pts = [(0, 0.92, 0.95), (0, 0.98, 0.84), (0, 1.00, 0.70), (0.015, 0.99, 0.57)]
    b.add(smooth_tube(pts, [0.035, 0.022, 0.016, 0.012], steps=3, sides=8))


# ---------------------------------------------------------------- skin

def cracks(p, scale, width):
    """1 on the thin lines between voronoi cells (a fine cracked network in the skin)."""
    d = noise.voronoi(p * scale)[0]
    return 1.0 - nh.smoothstep(0.0, width, d[1] - d[0])


def wrinkles(p, n):
    """0..1 crease depth at p."""
    w = 0.0
    d, s = dist_to_polyline(p, PROBOSCIS)
    if d < 0.12 and p.y < -1.18:
        ring = 0.5 + 0.5 * math.sin(s * 40.0 + noise.noise(p * 9.0) * 1.2)
        w = max(w, 0.22 * nh.smoothstep(-0.3, 0.4, n.z - n.y * 0.5) * nh.smoothstep(0.80, 0.98, ring) * nh.smoothstep(0.05, 0.25, s) * nh.smoothstep(1.0, 0.85, s))
    # fine cracked network, much less pronounced than on an elephant
    w = max(w, 0.22 * cracks(p, 11.0, 0.05), 0.2 * cracks(p, 28.0, 0.06))
    # a few folds round the knees (wrists) and above the feet
    if p.z < 0.5:
        for name, (x, y, stride) in LEGS.items():
            if math.hypot(p.x - x, p.y - (y + stride * 0.5)) < 0.15:
                kz = KNEE_Z[0] if y < 0 else KNEE_Z[1]
                near = max(nh.smoothstep(0.07, 0.0, abs(p.z - kz)), 0.6 * nh.smoothstep(0.04, 0.0, abs(p.z - 0.11)))
                band = 0.5 + 0.5 * math.sin(p.z * 210.0 + noise.noise(p * 6.0) * 3.0)
                w = max(w, 0.4 * near * nh.smoothstep(0.75, 0.97, band))
    # soft vertical folds on the neck behind the head
    if -0.84 < p.y < -0.62 and p.z > 0.72:
        w = max(w, 0.4 * nh.smoothstep(0.82, 0.97, 0.5 + 0.5 * math.sin(p.y * 110.0 + p.z * 12.0 + noise.noise(p * 5.0))))
    # the mouth: a crease along the lip line from the corner to the front
    lip = abs(p.z - (0.735 + (p.y + 0.97) * 0.30))
    if -1.30 < p.y < -0.95 and abs(p.x) > 0.03:
        w = max(w, nh.smoothstep(0.02, 0.0, lip) * nh.smoothstep(-0.95, -1.0, p.y))
    return w


def nostril(p):
    """1 inside the two nostrils on the front of the proboscis tip."""
    return max(nh.smoothstep(0.03, 0.014, (p - q).length) for q in NOSTRILS)


def sculpt(bm):
    bm.normal_update()
    offs = []
    for v in bm.verts:
        p, n = v.co, v.normal
        d = -0.006 * wrinkles(p, n) + 0.0015 * noise.noise(p * 7.0)  # nostrils: nh_face_post (FACE) at the tip
        offs.append((v, n * d))
    for v, o in offs:
        v.co += o
    bm.normal_update()


def skin_color(p, n):
    c = nh.lerp(SKIN, SKIN_BACK, 0.7 * nh.smoothstep(0.35, 0.9, n.z) * nh.smoothstep(0.85, 1.05, p.z))
    c = nh.lerp(c, SKIN_DARK, 0.35 * nh.smoothstep(-0.3, -0.85, n.z) * nh.smoothstep(0.75, 0.5, p.z))
    # paler lips, cheeks and throat
    if p.y < -0.85:
        c = nh.lerp(c, SKIN_PALE, 0.5 * nh.smoothstep(0.80, 0.62, p.z) * nh.smoothstep(-0.9, -1.05, p.y))
    # the moist tip of the proboscis
    d, s = dist_to_polyline(p, PROBOSCIS)
    if d < 0.12:
        c = nh.lerp(c, MUZZLE, 0.8 * nh.smoothstep(0.75, 1.0, s))
    c = nh.lerp(c, SKIN_DARK, 0.75 * wrinkles(p, n))
    c = nh.lerp(c, (0.06, 0.05, 0.05), nostril(p))
    c = nh.lerp(c, SKIN_DUST, 0.4 * nh.smoothstep(0.3, 0.04, p.z))  # dust on the lower legs
    m = noise.noise(p * 4.0)
    return tuple(max(0.0, v * (1.0 + 0.09 * m)) for v in c)


# ---------------------------------------------------------------- details

EAR_SHAPE = [  # (back, up): a small rounded flap, a little taller than wide
    (0.0, 0.05), (0.03, 0.10), (0.08, 0.13), (0.13, 0.12), (0.16, 0.07), (0.165, 0.0),
    (0.15, -0.06), (0.11, -0.10), (0.06, -0.11), (0.02, -0.08), (0.0, -0.03),
]


def ear_outline():
    closed = EAR_SHAPE + EAR_SHAPE[:3]
    pts = catmull([(u, v, 0.0) for u, v in closed], 4)
    pts = pts[4:4 + 4 * len(EAR_SHAPE)]
    return [tuple(p) for p in pts]


def ear(mb, s):
    bm = nh.flat_panel(ear_outline(), thickness=0.016)
    for v in bm.verts:  # cupped, the rim curling forward
        u, w = v.co.x, v.co.y
        r = math.hypot(u - 0.08, w) / 0.12
        v.co.z += 0.012 * (1.0 - r * r) - 0.01 * (u / 0.16) ** 2
    rot = Matrix(((0, 0, s), (1, 0, 0), (0, 1, 0))).to_4x4()  # local x=back, y=up, z=out
    nh.transform(bm, rot)
    nh.transform(bm, Matrix.Rotation(math.radians(-s * 22), 4, "Z"))  # lies back along the neck
    nh.transform(bm, Matrix.Rotation(math.radians(s * 10), 4, "Y"))
    nh.transform(bm, Matrix.Scale(0.9, 4))
    nh.transform(bm, Matrix.Translation(Vector((s * 0.15, -0.85, 0.93))))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def color(co, n):
        inner = nh.smoothstep(-0.1, -0.5, n.x * s)
        return nh.lerp(skin_color(co, n), EAR_INNER, inner)
    mb.add(bm, color)
    mb.add(oriented((s * 0.14, -0.85, 0.92), (0.02, 0.035, 0.045), yaw=-s * 20, segments=12, rings=8), skin_color)


def tusks(mb):
    tint = nh.contrast(IVORY_BASE, SKIN, 0.3)
    for s in (-1, 1):
        # short upper tusks: out of the sockets beside the proboscis, down and a little forward
        pts = [(s * 0.078, -1.22, 0.73), (s * 0.088, -1.265, 0.675), (s * 0.093, -1.315, 0.632), (s * 0.094, -1.36, 0.615)]
        rad = [0.030, 0.026, 0.017, 0.0]
        mb.add(smooth_tube(pts, rad, steps=4, sides=12),
               nh.horn_gradient(pts[0], pts[-1], tint, IVORY, start=0.1), alpha=nh.IVORY_ALPHA)
        # flat spoon-like lower incisors, side by side, out of the front of the jaw
        # (a flat ellipsoid, widest toward the rounded tip, the upper face dished, the tip turned up a little)
        root = Vector((s * 0.027, -1.34, 0.588))
        tip = Vector((s * 0.035, -1.565, 0.588))
        half = (tip - root).length * 0.5
        bm = nh.uv_ellipsoid((0, 0, 0), (0.028, half, 0.011), segments=18, rings=12)
        for v in bm.verts:
            t = (-v.co.y / half + 1.0) * 0.5                        # 0 at the root, 1 at the tip
            v.co.x *= 0.75 + 0.35 * t
            v.co.z -= 0.006 * (1.0 - (v.co.x / 0.035) ** 2) * (v.co.z > 0)  # dished upper face
            v.co.z += 0.018 * t * t                                 # tip turned up
        nh.transform(bm, Matrix.Translation(root.lerp(tip, 0.5)))
        mb.add(bm, nh.horn_gradient(tuple(root), tuple(tip), tint, IVORY, start=0.2), alpha=nh.IVORY_ALPHA)


HEAD_SCALE, HEAD_PIVOT = 1.28, Vector((0, -0.78, 0.86))
LEG_SCALE, LEG_TOP, LEG_BLEND = 1.05, 0.40, 0.20
BACK_SCALE, RUMP_RISE = 0.86, 0.06


def proportions(bm):
    """Final proportions on the finished mesh (body and details alike): a bigger, longer head
    (scaled about the back of the skull, blending in along the neck) and longer legs (the
    lower legs stretched, blending back to full scale under the belly)."""
    def leg_z(z):
        if z <= LEG_TOP:
            return z * LEG_SCALE
        t = min(z - LEG_TOP, LEG_BLEND)
        blend = LEG_TOP * LEG_SCALE + LEG_SCALE * t + (1.0 - LEG_SCALE) * t * t / (2.0 * LEG_BLEND)
        return blend + max(0.0, z - LEG_TOP - LEG_BLEND)
    for v in bm.verts:
        p = v.co
        w = nh.smoothstep(-0.66, -0.86, p.y)
        p = p + (p - HEAD_PIVOT) * ((HEAD_SCALE - 1.0) * w)
        z = p.z + RUMP_RISE * nh.smoothstep(0.0, 0.55, p.y) * nh.smoothstep(0.55, 0.95, p.z)  # arched loins
        y = p.y * BACK_SCALE if p.y > 0.0 else p.y  # a shorter back half
        v.co = Vector((p.x, y, leg_z(z)))
    bm.normal_update()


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
    fused = b.fuse(voxel=VOXEL, smooth=6, smooth_factor=0.5)
    sculpt(fused)
    fused = decimate(fused, BODY_TRIS)

    mb = nh.MeshBuilder()
    mb.add(fused, skin_color)
    for s in (-1, 1):
        ear(mb, s)
        nh.eye(mb, (s * 0.142, -1.06, 0.92), (s * 0.85, -0.35, 0.25), 0.014, SKIN, iris=(0.22, 0.13, 0.07))
    tusks(mb)
    # nails: 4 on the front feet, 3 on the hind feet
    for name, (x, y, stride) in LEGS.items():
        front = y < 0
        r = 0.116 if front else 0.11
        for k in range(4 if front else 3):
            a = math.radians((-45 + k * 30) if front else (-35 + k * 35))
            cx, cy = x + math.sin(a) * r * 1.08, y + stride - 0.01 - math.cos(a) * r * 1.15
            mb.add(oriented((cx, cy, 0.028), (0.026, 0.016, 0.022), yaw=math.degrees(a), segments=10, rings=6), NAIL)
    # tail tuft
    for k in range(6):
        a = k / 6 * math.tau
        base = Vector((0.015, 0.99, 0.59))
        mb.add(nh.tube([base, base + Vector((math.cos(a) * 0.018, math.sin(a) * 0.015, -0.08))],
                       [0.006, 0.0], sides=4), HAIR)

    proportions(mb.bm)
    obj = mb.to_object("PhiomiaSerridens", roughness=0.85)
    nh.ground_to_zero(obj)
    return obj


# Face (2026-12 face rework, nh_face_post), model units after the build. Phiomia skulls, the
# AMNH and museum models (closest living relatives: elephants): a domed forehead, small deep-set
# eyes with heavy lids high and forward of the ears, a short trunk (fused upper lip and nose)
# ending in forward nostrils, sitting low between the down-curved upper tusks over the long
# shovel-tusked lower jaw, and rounded, cupped, elephant-like ears of modest size. The old bead
# eyes and the flat panel ears are dropped.
FACE = dict(
    drop=[((0.172, -1.135, 0.963), 0.045), ((0.2074, -0.7917, 0.9767), 0.17)],
    eye=dict(at=(0.17, -1.135, 0.965), out=(0.85, -0.35, 0.25), r=0.021, sink=0.35, lid=0.25, brow=0.8, bulge=0.05,
             iris=(0.15, 0.10, 0.06), skin=(0.42, 0.37, 0.31)),
    nostrils=dict(at=(0.026, -1.705, 0.665), out=(0.2, -1, 0.0), r=0.013, depth=0.8, shape=(0.6, 0.35, 0.9)),
    ears=[dict(base=(0.215, -0.87, 0.96), up=(0.7, 0.55, 0.45), open=(1, -0.7, 0.0), length=0.22, width=0.12,
               cup=0.3, thick=0.1, shape="round", coat=(0.42, 0.37, 0.31), inner=(0.50, 0.41, 0.37))],
)
fp.hook(FACE)

if __name__ == "__main__":
    nh.run(build, "PhiomiaSerridens", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
