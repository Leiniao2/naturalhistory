"""
Procedural Moeritherium lyonsi (Fayum, Egypt, late Eocene, ~37-35 Ma) for map colonies.

One of the earliest proboscideans, a distant relative of elephants that lived much
like a pygmy hippo in the swamps and rivers of the Fayum: about 2 m long and only
70 cm at the shoulder. A long, barrel-shaped body slung low on short, stout,
pillar-like legs with broad, flat-soled feet and small nails; a short thick neck;
a long, low head with no trunk, ending in a fleshy, slightly overhanging tapir-like
upper lip with the nostrils on top; small eyes and small rounded ears set high on
the head (hippo-fashion, so they stay above the water); and short tusk-like incisors,
the upper pair pointing down from under the lip and the lower pair jutting forward
from the chin. A short tapering tail.

The body, legs, head and tail are built from overlapping parts and fused into one
seamless surface; the skin is sculpted only lightly (it is sleek, not wrinkled like
an elephant's): soft folds across the throat, behind the shoulders and in front of
the thighs, creases at the wrists and ankles, the mouth line between lip and jaw and
a faint pebbling; it is painted dark brownish grey with a darker back, a paler,
warmer belly and a pinkish-grey muzzle. Eyes, ears, tusks, nostrils and nails are crisp details on top.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/moeritherium_lyonsi.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/MoeritheriumLyonsi.fbx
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

SKIN = (0.29, 0.24, 0.205)       # dark brownish grey
SKIN_BACK = (0.19, 0.165, 0.15)   # darker along the back
SKIN_BELLY = (0.40, 0.33, 0.29)   # paler, warmer belly and throat
MUZZLE = (0.42, 0.33, 0.31)       # pinkish-grey lip
CREASE = (0.13, 0.11, 0.10)
MUD = (0.36, 0.30, 0.22)
IVORY = (0.93, 0.89, 0.78)
IVORY_BASE = (0.74, 0.64, 0.46)
NAIL = (0.40, 0.36, 0.31)
NOSTRIL = (0.05, 0.04, 0.04)
EAR_INNER = (0.36, 0.27, 0.26)

VOXEL = 0.0085
BODY_TRIS = 13000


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
    mod.use_symmetry = True
    mod.symmetry_axis = "X"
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


# ---------------------------------------------------------------- anatomy

LEGS = {  # name: (x, y, stride) - walking: left-front and right-hind forward
    "lf": (-0.165, -0.40, -0.06), "rf": (0.165, -0.40, 0.04),
    "lh": (-0.165, 0.50, 0.04), "rh": (0.165, 0.50, -0.06),
}
FOOT_R = {"front": 0.072, "hind": 0.068}

# the mouth line seen from the side: (y, z) from the corner of the mouth to the front, between
# the overhanging upper lip and the lower jaw (it wraps round the front under the lip)
MOUTH = [(-0.83, 0.448), (-0.92, 0.438), (-1.00, 0.428), (-1.08, 0.422)]


# the trunk along the spine, front to back: (y, centre height, half-height); a near-level back, the
# belly sagging in the middle and tucked up a little toward the chest and the groin
SPINE = [(-0.70, 0.51, 0.12), (-0.60, 0.495, 0.195), (-0.45, 0.48, 0.228), (-0.22, 0.465, 0.24),
         (0.05, 0.452, 0.25), (0.30, 0.462, 0.238), (0.50, 0.475, 0.222), (0.66, 0.485, 0.18),
         (0.77, 0.50, 0.105), (0.815, 0.51, 0.0)]
# half-width / half-height along the spine: narrower at the shoulders, broadest at the belly
GIRTH = [(-0.70, 0.98), (-0.55, 1.02), (-0.35, 1.10), (0.0, 1.22), (0.30, 1.18), (0.55, 1.10), (0.82, 1.02)]


def girth(y):
    if y <= GIRTH[0][0]:
        return GIRTH[0][1]
    for (y0, g0), (y1, g1) in zip(GIRTH, GIRTH[1:]):
        if y <= y1:
            t = (y - y0) / (y1 - y0)
            return g0 + (g1 - g0) * t * t * (3 - 2 * t)
    return GIRTH[-1][1]


def torso(b):
    bm = smooth_tube([(0, y, z) for y, z, _r in SPINE], [r for _y, _z, r in SPINE], steps=4, sides=32)
    for v in bm.verts:
        v.co.x *= girth(v.co.y)
    b.add(bm)
    b.add(oriented((0, 0.02, 0.30), (0.225, 0.44, 0.10)))             # round, sagging belly
    b.add(oriented((0, -0.52, 0.36), (0.14, 0.13, 0.09)))             # brisket between the forelegs
    b.add(oriented((0, 0.60, 0.47), (0.24, 0.19, 0.205)))             # rounded rump
    b.add(oriented((0, -0.40, 0.62), (0.13, 0.20, 0.09)))             # withers, barely raised
    b.add(oriented((0, 0.48, 0.62), (0.13, 0.20, 0.085)))             # croup
    for s in (-1, 1):
        b.add(oriented((s * 0.15, -0.40, 0.44), (0.10, 0.17, 0.18), pitch=-8))   # shoulder
        b.add(oriented((s * 0.15, 0.48, 0.43), (0.11, 0.20, 0.19), pitch=8))     # haunch / thigh


def leg(b, name):
    x, y, stride = LEGS[name]
    front = y < 0
    r_foot = FOOT_R["front" if front else "hind"]
    if front:  # straight column, the elbow tucked against the chest
        pts = [(x * 0.95, y + 0.01, 0.42), (x, y + 0.02 + stride * 0.2, 0.28), (x, y + stride * 0.55, 0.17),
               (x, y + stride * 0.85, 0.08), (x, y + stride, 0.035), (x, y + stride, 0.0)]
        radii = [0.098, 0.085, 0.066, 0.060, r_foot * 0.98, r_foot * 1.04]
    else:      # short thigh, the knee forward under the belly, the hock a little back
        pts = [(x * 0.95, y, 0.42), (x, y - 0.04 + stride * 0.3, 0.27), (x, y + 0.02 + stride * 0.6, 0.15),
               (x, y + stride * 0.85, 0.075), (x, y + stride, 0.035), (x, y + stride, 0.0)]
        radii = [0.105, 0.085, 0.064, 0.058, r_foot * 0.98, r_foot * 1.04]
    b.add(smooth_tube(pts, radii, steps=3, sides=18))
    # elbow / knee bump
    if front:
        b.add(oriented((x, y + 0.07, 0.30), (0.06, 0.06, 0.06)))
    else:
        b.add(oriented((x * 1.03, y - 0.05 + stride * 0.3, 0.27), (0.07, 0.07, 0.06)))
    # broad, flat-soled foot
    b.add(oriented((x, y + stride - 0.012, 0.03), (r_foot * 1.12, r_foot * 1.2, 0.035)))


def head(b):
    # short, thick neck, the head carried low
    b.add(smooth_tube([(0, -0.50, 0.50), (0, -0.61, 0.51), (0, -0.70, 0.52), (0, -0.77, 0.53)],
                      [0.205, 0.175, 0.135, 0.09], steps=3, sides=20, scale_xy=(1.0, 1.0)))
    b.add(oriented((0, -0.64, 0.40), (0.12, 0.13, 0.085)))                     # throat
    # long, low skull: a flattish top sloping gently to the snout
    b.add(oriented((0, -0.78, 0.555), (0.115, 0.14, 0.10), segments=24, rings=16))  # braincase
    b.add(smooth_tube([(0, -0.76, 0.555), (0, -0.87, 0.54), (0, -0.97, 0.51), (0, -1.06, 0.482)],
                      [0.10, 0.086, 0.07, 0.058], steps=3, sides=20, scale_xy=(1.0, 0.86)))  # face
    for s in (-1, 1):
        b.add(oriented((s * 0.08, -0.82, 0.52), (0.045, 0.09, 0.04)))          # cheek (zygomatic arch)
        b.add(oriented((s * 0.068, -0.905, 0.567), (0.028, 0.035, 0.016)))     # brow over the eye
        b.add(oriented((s * 0.07, -0.78, 0.445), (0.05, 0.08, 0.065)))         # deep back of the jaw
        b.add(oriented((s * 0.052, -0.92, 0.455), (0.04, 0.13, 0.045), pitch=6))  # full lips along the side
    # the fleshy, slightly mobile upper lip: overhangs the chin and droops a little at the front
    b.add(oriented((0, -1.07, 0.463), (0.058, 0.058, 0.048), pitch=12, segments=20, rings=14))
    b.add(oriented((0, -1.105, 0.468), (0.04, 0.032, 0.036), pitch=25))       # lip tip, nostrils on top
    for s in (-1, 1):
        b.add(oriented((s * 0.036, -1.045, 0.447), (0.03, 0.045, 0.03)))       # lip corners, a little swollen
    # lower jaw, shorter than the lip, with a rounded chin
    b.add(smooth_tube([(0, -0.74, 0.44), (0, -0.86, 0.42), (0, -0.96, 0.405), (0, -1.035, 0.40)],
                      [0.085, 0.068, 0.05, 0.036], steps=3, sides=16, scale_xy=(1.1, 0.75)))


def tail(b):
    pts = [(0, 0.74, 0.58), (0, 0.82, 0.52), (0, 0.87, 0.43), (0.01, 0.89, 0.34), (0.02, 0.895, 0.28)]
    b.add(smooth_tube(pts, [0.045, 0.034, 0.024, 0.016, 0.009], steps=3, sides=10))


# ---------------------------------------------------------------- skin

def mouth_z(y):
    if y >= MOUTH[0][0]:
        return MOUTH[0][1]
    for (y0, z0), (y1, z1) in zip(MOUTH, MOUTH[1:]):
        if y1 <= y <= y0:
            return z0 + (z1 - z0) * (y - y0) / (y1 - y0)
    return MOUTH[-1][1]


def mouth(p, n):
    """0..1: on the mouth line (the lips' parting), fading in from the corner of the mouth."""
    if p.y > MOUTH[0][0] + 0.02 or p.z > 0.5 or p.z < 0.38:
        return 0.0
    side = 1.0 - nh.smoothstep(0.55, 0.85, abs(n.z))
    return (1.0 - nh.smoothstep(0.003, 0.008, abs(p.z - mouth_z(p.y)))) * side \
        * nh.smoothstep(MOUTH[0][0] + 0.02, MOUTH[0][0] - 0.03, p.y)


def folds(p, n):
    """0..1 crease depth at p: the few folds a sleek, thick-skinned swimmer shows."""
    w = 0.0
    w = max(w, mouth(p, n))
    # soft transverse folds across the throat, where the neck bends
    if -0.74 < p.y < -0.52 and p.z < 0.50:
        band = 0.5 + 0.5 * math.sin(p.y * 80.0 + noise.noise(p * 6.0) * 1.0)
        under = nh.smoothstep(0.1, -0.6, n.z)
        fade = nh.smoothstep(-0.74, -0.68, p.y) * nh.smoothstep(-0.52, -0.58, p.y)
        w = max(w, 0.6 * nh.smoothstep(0.75, 0.97, band) * under * fade)
    # the soft skin folds behind the shoulder and in front of the thigh (as on a hippo)
    if abs(p.x) > 0.12:
        for y0, slope, z0, z1 in ((-0.25, 0.10, 0.24, 0.58), (0.31, -0.12, 0.22, 0.50)):
            if z0 < p.z < z1:
                ends = nh.smoothstep(z0, z0 + 0.06, p.z) * nh.smoothstep(z1, z1 - 0.08, p.z)
                d = abs(p.y - (y0 + slope * (p.z - 0.40) + 0.01 * noise.noise(p * 8.0)))
                w = max(w, 0.4 * (1.0 - nh.smoothstep(0.0, 0.014, d)) * ends)
    # creases around the wrists and ankles
    for x, y, stride in LEGS.values():
        r = math.hypot(p.x - x, p.y - (y + stride * 0.8))
        if r < 0.12 and p.z < 0.2:
            band = 0.5 + 0.5 * math.sin(p.z * 120.0 + noise.noise(p * 9.0) * 1.5)
            w = max(w, 0.6 * nh.smoothstep(0.8, 0.97, band) * nh.smoothstep(0.045, 0.08, p.z))
    return w


def sculpt(bm):
    bm.normal_update()
    offs = []
    for v in bm.verts:
        p, n = v.co, v.normal
        d = -0.0045 * folds(p, n)
        d += 0.0009 * noise.noise(p * 60.0)        # faint pebbling of the hide
        d += 0.0015 * noise.noise(p * 9.0)         # soft unevenness, fat under the skin
        offs.append((v, n * d))
    for v, o in offs:
        v.co += o
    bm.normal_update()


def skin_color(p, n):
    c = nh.lerp(SKIN, SKIN_BACK, 0.75 * nh.smoothstep(0.35, 0.9, n.z) * nh.smoothstep(0.45, 0.62, p.z))
    belly = nh.smoothstep(-0.2, -0.75, n.z) * nh.smoothstep(0.45, 0.25, p.z)
    c = nh.lerp(c, SKIN_BELLY, 0.7 * belly)
    # pinkish-grey muzzle and lips, paler chin
    snout = nh.smoothstep(-0.93, -1.01, p.y) * nh.smoothstep(0.52, 0.47, p.z)
    c = nh.lerp(c, MUZZLE, 0.75 * snout)
    chin = nh.smoothstep(-0.86, -0.95, p.y) * nh.smoothstep(0.43, 0.39, p.z)
    c = nh.lerp(c, SKIN_BELLY, 0.6 * chin)
    # the darker skin of the creases
    c = nh.lerp(c, CREASE, 0.75 * folds(p, n))
    # drying mud on the lower legs and feet
    c = nh.lerp(c, MUD, 0.45 * nh.smoothstep(0.16, 0.02, p.z) * (0.6 + 0.4 * noise.noise(p * 14.0)))
    m = noise.noise(p * 6.0) * 0.07 + noise.noise(p * 25.0) * 0.03
    return tuple(max(0.0, v * (1.0 + m)) for v in c)


# ---------------------------------------------------------------- details

class Surface:
    """Ray casts onto the fused body, to seat the details exactly on the skin."""

    def __init__(self, bm):
        from mathutils.bvhtree import BVHTree
        self.tree = BVHTree.FromBMesh(bm)

    def hit(self, origin, direction):
        loc, n, _i, _d = self.tree.ray_cast(Vector(origin), Vector(direction).normalized())
        if loc is None:
            raise RuntimeError(f"no skin from {origin} towards {direction}")
        return loc, n


def ear(mb, surf, s):
    """A small, thick, rounded ear set high at the back of the head, cupped and turned to the side."""
    root, n = surf.hit((s * 0.4, -0.715, 0.615), (-s, 0, 0))
    bm = nh.uv_ellipsoid((0, 0, 0), (0.032, 0.038, 0.013), segments=16, rings=10)
    for v in bm.verts:  # local x = back, y = up, z = out: hollow the outward face into a cup
        u, w = v.co.x / 0.03, v.co.y / 0.038
        if v.co.z > 0:
            v.co.z -= 0.016 * max(0.0, 1.0 - (u * u + w * w) * 1.1)
        v.co.y += 0.038 + 0.006 * u * u   # the base sits at the root, the rim rises from it
        v.co.x += 0.006
    rot = Matrix(((0, 0, s), (1, 0, 0), (0, 1, 0))).to_4x4()
    nh.transform(bm, rot)
    nh.transform(bm, Matrix.Rotation(math.radians(s * 28), 4, "Y"))   # tipped outward
    nh.transform(bm, Matrix.Rotation(math.radians(-s * 35), 4, "Z"))   # opening turned forward-out
    nh.transform(bm, Matrix.Translation(root - n * 0.006 + Vector((0, 0, -0.004))))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def color(co, nn):
        inner = nh.smoothstep(0.0, 0.6, nn.x * s * -0.3 - nn.y * 0.9 + 0.1)
        return nh.lerp(skin_color(co, nn), EAR_INNER, inner * 0.8)
    mb.add(bm, color)


def eye(mb, surf, s):
    """Small dark eye, high on the head and well forward, under a low brow."""
    at, n = surf.hit((s * 0.4, -0.905, 0.555), (-s, 0, 0))
    out = (Vector(n) + Vector((0, -0.15, 0.1))).normalized()
    r = 0.0115
    mb.add(oriented(tuple(at - out * r * 0.55), (r * 1.55, r * 1.7, r * 1.25), yaw=s * 18,
                    segments=14, rings=8), tuple(c * 0.55 for c in SKIN))         # dark lids
    c = at + out * r * 0.05
    mb.add(oriented(tuple(c), (r, r, r * 0.85), segments=14, rings=10), (0.12, 0.07, 0.035))
    mb.add(oriented(tuple(c + (out * 0.8 + Vector((0, -0.4, 0))).normalized() * r * 0.45),
                    (r * 0.55, r * 0.55, r * 0.5), segments=10, rings=6), (0.01, 0.01, 0.01))
    mb.add(oriented(tuple(c + (out + Vector((0, -0.3, 0.6))).normalized() * r * 0.93),
                    (r * 0.2, r * 0.2, r * 0.2), segments=6, rings=4), (0.92, 0.92, 0.88))
    # heavy upper lid
    mb.add(oriented(tuple(at + Vector((0, 0, r * 0.75)) - out * r * 0.3), (r * 1.3, r * 1.5, r * 0.45),
                    yaw=s * 18, segments=12, rings=6), skin_color)


def tusks(mb, surf):
    for s in (-1, 1):
        # upper incisors: short, from under the front of the lip, pointing down and a little forward
        base, _n = surf.hit((s * 0.032, -1.065, 0.25), (0, 0, 1))
        base = base + Vector((0, 0, 0.01))
        pts = [base, base + Vector((s * 0.002, -0.005, -0.018)), base + Vector((s * 0.003, -0.01, -0.032)),
               base + Vector((s * 0.003, -0.014, -0.042))]
        col = nh.horn_gradient(pts[0], pts[-1], nh.contrast(IVORY_BASE, SKIN, 0.3), IVORY, start=0.15)
        mb.add(smooth_tube(pts, [0.0105, 0.0095, 0.007, 0.0], steps=3, sides=10), col, alpha=nh.IVORY_ALPHA)
        # lower incisors: procumbent, jutting forward from the chin
        base, _n = surf.hit((s * 0.015, -1.4, 0.398), (0, 1, 0))
        base = base + Vector((0, 0.012, 0))
        pts = [base, base + Vector((s * 0.002, -0.024, 0.003)), base + Vector((s * 0.005, -0.042, 0.011)),
               base + Vector((s * 0.008, -0.053, 0.022))]
        col = nh.horn_gradient(pts[0], pts[-1], nh.contrast(IVORY_BASE, SKIN, 0.3), IVORY, start=0.2)
        mb.add(smooth_tube(pts, [0.0075, 0.007, 0.005, 0.0], steps=3, sides=10), col, alpha=nh.IVORY_ALPHA)


def nostrils(mb, surf):
    """Slit nostrils on top of the lip, set high (closable underwater)."""
    for s in (-1, 1):
        at, n = surf.hit((s * 0.021, -1.10, 0.7), (0, 0, -1))
        bm = nh.uv_ellipsoid((0, 0, 0), (0.0065, 0.013, 0.004), segments=10, rings=6)
        nh.transform(bm, Matrix.Rotation(math.radians(s * 25), 4, "Z"))      # slits converge forward
        nh.transform(bm, Vector((0, 0, 1)).rotation_difference(Vector(n)).to_matrix().to_4x4())
        nh.transform(bm, Matrix.Translation(at - Vector(n) * 0.0028))
        mb.add(bm, NOSTRIL)


class Parts(nh.MeshBuilder):
    """Body builder: parts are plain skin until the fused surface is repainted."""

    def add(self, src, color=SKIN, smooth=True):
        super().add(src, color, smooth)


HEAD_SCALE, HEAD_PIVOT = 1.32, Vector((0, -0.64, 0.47))


def bigger_head(bm):
    """The finished head (with its eyes, ears, tusks) scaled up about the neck, blending in along it:
    the long, deep head of the skeleton, about a third of the body's length."""
    for v in bm.verts:
        w = nh.smoothstep(-0.54, -0.74, v.co.y)
        v.co = v.co + (v.co - HEAD_PIVOT) * ((HEAD_SCALE - 1.0) * w)
    bm.normal_update()


def build():
    b = Parts()
    torso(b)
    for name in LEGS:
        leg(b, name)
    head(b)
    tail(b)
    fused = b.fuse(voxel=VOXEL, smooth=8, smooth_factor=0.5)
    sculpt(fused)
    fused = decimate(fused, BODY_TRIS)

    surf = Surface(fused)
    mb = nh.MeshBuilder()
    for s in (-1, 1):
        ear(mb, surf, s)
        eye(mb, surf, s)
    nostrils(mb, surf)
    tusks(mb, surf)
    mb.add(fused, skin_color)
    # small hoof-like nails: 4 on the front feet, 3 on the hind feet
    for name, (x, y, stride) in LEGS.items():
        front = y < 0
        r = FOOT_R["front" if front else "hind"]
        for k in range(4 if front else 3):
            a = math.radians((-48 + k * 32) if front else (-36 + k * 36))
            cx, cy = x + math.sin(a) * r * 1.06, y + stride - 0.012 - math.cos(a) * r * 1.14
            mb.add(oriented((cx, cy, 0.018), (0.019, 0.012, 0.013), yaw=math.degrees(a), segments=8, rings=5), NAIL)

    bigger_head(mb.bm)
    obj = mb.to_object("MoeritheriumLyonsi", roughness=0.55)
    nh.ground_to_zero(obj)
    return obj


# Face (2026-12 face rework, nh_face_post): the face was already modelled (brow, lips, slit
# nostrils on top, cupped ears, tusks); only the bead eye is replaced by a small, deep-set eye
# with heavy upper and lower lids under the brow (sculpture restorations; hippo-like face).
FACE = dict(
    drop=[((0.108, -0.986, 0.59), 0.045)],
    eye=dict(at=(0.11, -0.988, 0.592), out=(1, -0.25, 0.3), r=0.0155, sink=0.5, lid=0.25, brow=0.35, bulge=0.1,
             iris=(0.14, 0.09, 0.05), skin=(0.30, 0.24, 0.21)),
)
fp.hook(FACE)

if __name__ == "__main__":
    nh.run(build, "MoeritheriumLyonsi", ground=(0.40, 0.38, 0.27), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
