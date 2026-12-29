"""
Procedural Numidotherium koholense (El Kohol, Algeria, early-middle Eocene, ~46 Ma) for map colonies.

One of the oldest well-known proboscideans, known from an almost complete skeleton: about
0.9-1.0 m at the shoulder, 250-300 kg, a body roughly 1.8-2 m long. A deep, barrel-shaped body on
fairly short, thick, slightly bowed legs with a semi-plantigrade stance (Court 1994) and broad
feet with spread toes and small hoof-like nails; a short, thick neck; a big head with a raised,
domed cranial roof and wide cheek arches, the forehead dropping steeply to a short rostrum that
carried a short, thick, tapir-like proboscis hanging over the mouth (retracted nasal opening);
small eyes, small upright ears; tiny tusk-like incisors (upper I2 ~4.5 cm, lower I1 ~3.5 cm),
barely showing under the proboscis; a short tail. Skin colour unknown: a tapir/elephant
grey-brown with a sparse, paler, tan coat along the back is used (as in the Wikipedia restoration).

Rebuilt 2026-12 (model-iterate): the old shared nh_vg_proboscid blob body is replaced by this own
fused body with a sculpted head (nh_face_post eyes, nostrils, mouth line).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/numidotherium_koholense.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/NumidotheriumKoholense.fbx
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

SKIN = (0.33, 0.29, 0.27)        # grey-brown hide
SKIN_BACK = (0.58, 0.47, 0.33)   # sparse tan coat along the back
SKIN_BELLY = (0.39, 0.35, 0.32)
LEGS_DARK = (0.27, 0.24, 0.22)
MUZZLE = (0.40, 0.33, 0.31)
CREASE = (0.17, 0.15, 0.13)
IVORY = (0.92, 0.88, 0.76)
IVORY_BASE = (0.72, 0.62, 0.46)
NAIL = (0.62, 0.57, 0.48)
EAR_INNER = (0.50, 0.38, 0.36)

VOXEL = 0.011
BODY_TRIS = 8000


# ---------------------------------------------------------------- helpers (also used by phosphatherium_escuilliei.py)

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


def lerp_table(table, y):
    if y <= table[0][0]:
        return table[0][1]
    for (y0, g0), (y1, g1) in zip(table, table[1:]):
        if y <= y1:
            t = (y - y0) / (y1 - y0)
            return g0 + (g1 - g0) * t * t * (3 - 2 * t)
    return table[-1][1]


class Surface:
    def __init__(self, bm):
        from mathutils.bvhtree import BVHTree
        self.tree = BVHTree.FromBMesh(bm)

    def hit(self, origin, direction):
        loc, n, _i, _d = self.tree.ray_cast(Vector(origin), Vector(direction).normalized())
        if loc is None:
            raise RuntimeError(f"no skin from {origin} towards {direction}")
        return loc, n


class Parts(nh.MeshBuilder):
    def add(self, src, color=SKIN, smooth=True):
        super().add(src, color, smooth)


# ---------------------------------------------------------------- anatomy (metres; shoulder ~0.95 m)

LEGS = {  # name: (x, y, stride) - walking: left-front and right-hind forward
    "lf": (-0.215, -0.44, -0.07), "rf": (0.215, -0.44, 0.05),
    "lh": (-0.205, 0.50, 0.05), "rh": (0.205, 0.50, -0.07),
}
FOOT_R = {"front": 0.088, "hind": 0.082}

# spine, front to back: (y, centre height, half-height): withers a little above the croup, a deep
# chest and a round belly well clear of the ground (~0.42 m)
SPINE = [(-0.66, 0.74, 0.14), (-0.58, 0.72, 0.23), (-0.44, 0.69, 0.27), (-0.20, 0.675, 0.285),
         (0.08, 0.67, 0.29), (0.32, 0.675, 0.275), (0.52, 0.69, 0.25), (0.66, 0.70, 0.20),
         (0.76, 0.70, 0.12), (0.80, 0.70, 0.0)]
GIRTH = [(-0.66, 0.95), (-0.50, 1.0), (-0.30, 1.08), (0.05, 1.16), (0.35, 1.12), (0.60, 1.04), (0.80, 1.0)]

MOUTH = [(-0.95, 0.655), (-1.01, 0.640), (-1.06, 0.628), (-1.09, 0.622)]


def torso(b):
    bm = smooth_tube([(0, y, z) for y, z, _r in SPINE], [r for _y, _z, r in SPINE], steps=4, sides=36)
    for v in bm.verts:
        v.co.x *= lerp_table(GIRTH, v.co.y)
    b.add(bm)
    b.add(oriented((0, 0.04, 0.44), (0.24, 0.48, 0.13)))              # round belly
    b.add(oriented((0, -0.55, 0.55), (0.17, 0.14, 0.12)))             # brisket
    b.add(oriented((0, 0.62, 0.72), (0.27, 0.20, 0.22)))              # rounded rump
    b.add(oriented((0, -0.36, 0.90), (0.15, 0.22, 0.07)))              # withers
    b.add(oriented((0, 0.46, 0.89), (0.15, 0.22, 0.07)))              # croup
    for s in (-1, 1):
        b.add(oriented((s * 0.19, -0.44, 0.68), (0.12, 0.19, 0.21), pitch=-8))   # shoulder / upper arm
        b.add(oriented((s * 0.19, 0.50, 0.66), (0.13, 0.22, 0.23), pitch=8))     # thigh


def leg(b, name):
    x, y, stride = LEGS[name]
    front = y < 0
    r_foot = FOOT_R["front" if front else "hind"]
    bow = 1.10   # slightly bowed: elbows and knees a little outside the feet
    if front:
        pts = [(x * 0.92, y + 0.01, 0.64), (x * bow, y + 0.03 + stride * 0.2, 0.44), (x * 1.05, y + stride * 0.5, 0.30),
               (x, y + stride * 0.8, 0.16), (x, y + stride, 0.06), (x, y + stride, 0.0)]
        radii = [0.14, 0.12, 0.098, 0.082, r_foot * 0.9, r_foot]
    else:
        pts = [(x * 0.92, y, 0.64), (x * bow, y - 0.06 + stride * 0.3, 0.42), (x * 1.04, y + 0.03 + stride * 0.6, 0.26),
               (x, y + stride * 0.85, 0.13), (x, y + stride, 0.05), (x, y + stride, 0.0)]
        radii = [0.15, 0.12, 0.094, 0.080, r_foot * 0.9, r_foot]
    b.add(smooth_tube(pts, radii, steps=3, sides=18))
    if front:
        b.add(oriented((x * bow, y + 0.08, 0.45), (0.07, 0.07, 0.07)))           # elbow
    else:
        b.add(oriented((x * bow, y - 0.08 + stride * 0.3, 0.43), (0.08, 0.08, 0.07)))  # knee
        b.add(oriented((x * 1.02, y + 0.07 + stride * 0.7, 0.20), (0.045, 0.05, 0.05)))  # heel/hock
    # broad, spreading, semi-plantigrade foot
    b.add(oriented((x, y + stride - 0.02, 0.035), (r_foot * 1.25, r_foot * 1.35, 0.045)))


def head(b):
    # short, thick neck, the head carried a little below the withers
    b.add(smooth_tube([(0, -0.50, 0.70), (0, -0.62, 0.74), (0, -0.72, 0.78), (0, -0.82, 0.81)],
                      [0.25, 0.22, 0.185, 0.15], steps=3, sides=22))
    b.add(oriented((0, -0.72, 0.62), (0.15, 0.15, 0.10)))                      # throat / dewlap
    # braincase with the raised, domed roof
    b.add(oriented((0, -0.86, 0.84), (0.14, 0.15, 0.13), segments=24, rings=16))
    b.add(oriented((0, -0.88, 0.92), (0.11, 0.13, 0.08), pitch=-10))          # domed cranial roof
    # the forehead dropping steeply to a short, deep rostrum
    b.add(smooth_tube([(0, -0.90, 0.84), (0, -0.98, 0.80), (0, -1.04, 0.75), (0, -1.08, 0.71)],
                      [0.115, 0.10, 0.085, 0.075], steps=3, sides=20, scale_xy=(1.0, 0.95)))
    for s in (-1, 1):
        b.add(oriented((s * 0.10, -0.89, 0.765), (0.05, 0.11, 0.045)))         # wide cheek (zygomatic) arch
        b.add(oriented((s * 0.08, -0.85, 0.68), (0.06, 0.11, 0.08)))           # deep jaw / masseter
        b.add(oriented((s * 0.07, -1.00, 0.66), (0.045, 0.09, 0.04), pitch=8))  # lips along the side
        b.add(oriented((s * 0.06, -1.02, 0.70), (0.05, 0.07, 0.05)))  # upper lip filling under the proboscis root
        b.add(oriented((s * 0.08, -0.93, 0.72), (0.06, 0.10, 0.06)))  # cheek filling between arch and jaw
    # the short proboscis: from the rostrum, hanging forward and down over the mouth
    b.add(smooth_tube([(0, -1.03, 0.76), (0, -1.10, 0.73), (0, -1.145, 0.68), (0, -1.16, 0.62), (0, -1.155, 0.585)],
                      [0.095, 0.088, 0.08, 0.075, 0.072], steps=4, sides=22, scale_xy=(1.2, 1.0)))
    b.add(oriented((0, -1.16, 0.585), (0.085, 0.065, 0.034), pitch=-10))      # broad, slightly flared tip
    # lower jaw with a rounded chin, shorter than the proboscis
    b.add(smooth_tube([(0, -0.84, 0.66), (0, -0.94, 0.62), (0, -1.02, 0.605), (0, -1.075, 0.60)],
                      [0.10, 0.08, 0.06, 0.042], steps=3, sides=16, scale_xy=(1.1, 0.8)))


def tail(b):
    pts = [(0, 0.76, 0.86), (0, 0.83, 0.80), (0, 0.87, 0.70), (0.01, 0.885, 0.60), (0.015, 0.89, 0.54)]
    b.add(smooth_tube(pts, [0.05, 0.038, 0.027, 0.018, 0.010], steps=3, sides=10))


# ---------------------------------------------------------------- skin

def folds(p, n):
    w = 0.0
    # transverse folds across the proboscis
    if p.y < -1.08 and p.z < 0.72:
        band = 0.5 + 0.5 * math.sin(p.z * 160.0 + noise.noise(p * 8.0) * 1.0)
        w = max(w, 0.25 * nh.smoothstep(0.8, 0.97, band) * nh.smoothstep(0.0, -0.4, n.y))
    # throat folds
    if -0.82 < p.y < -0.60 and p.z < 0.72:
        band = 0.5 + 0.5 * math.sin(p.y * 70.0 + noise.noise(p * 6.0))
        w = max(w, 0.5 * nh.smoothstep(0.75, 0.97, band) * nh.smoothstep(0.1, -0.6, n.z))
    # folds behind the shoulder and in front of the thigh
    if abs(p.x) > 0.16:
        for y0, slope, z0, z1 in ((-0.27, 0.10, 0.42, 0.88), (0.30, -0.12, 0.40, 0.84)):
            if z0 < p.z < z1:
                ends = nh.smoothstep(z0, z0 + 0.08, p.z) * nh.smoothstep(z1, z1 - 0.1, p.z)
                d = abs(p.y - (y0 + slope * (p.z - 0.6) + 0.012 * noise.noise(p * 8.0)))
                w = max(w, 0.45 * (1.0 - nh.smoothstep(0.0, 0.02, d)) * ends)
    # wrist and ankle creases
    for x, y, stride in LEGS.values():
        r = math.hypot(p.x - x, p.y - (y + stride * 0.8))
        if r < 0.14 and p.z < 0.26:
            band = 0.5 + 0.5 * math.sin(p.z * 100.0 + noise.noise(p * 9.0) * 1.5)
            w = max(w, 0.6 * nh.smoothstep(0.8, 0.97, band) * nh.smoothstep(0.06, 0.1, p.z))
    return w


def sculpt(bm):
    bm.normal_update()
    offs = []
    for v in bm.verts:
        p, n = v.co, v.normal
        d = -0.006 * folds(p, n)
        d += 0.0012 * noise.noise(p * 50.0)
        d += 0.002 * noise.noise(p * 8.0)
        # sparse coat along the back: a faintly shaggy dorsal surface
        d += 0.004 * nh.smoothstep(0.3, 0.8, n.z) * nh.smoothstep(0.76, 0.84, p.z) * nh.smoothstep(-0.85, -0.70, p.y) \
            * (0.5 + 0.5 * noise.noise(p * Vector((60, 14, 60))))
        offs.append((v, n * d))
    for v, o in offs:
        v.co += o
    bm.normal_update()


def skin_color(p, n):
    c = SKIN
    back = nh.smoothstep(-0.35, 0.35, n.z) * nh.smoothstep(0.62, 0.80, p.z) * nh.smoothstep(-0.95, -0.80, p.y)
    c = nh.lerp(c, SKIN_BACK, 0.95 * back * (0.85 + 0.15 * noise.noise(p * Vector((40, 8, 40)))))
    head_top = nh.smoothstep(-0.80, -0.95, p.y) * nh.smoothstep(0.80, 0.95, p.z) * nh.smoothstep(0.0, 0.6, n.z)
    c = nh.lerp(c, SKIN_BACK, 0.55 * head_top)
    belly = nh.smoothstep(-0.2, -0.75, n.z) * nh.smoothstep(0.62, 0.45, p.z)
    c = nh.lerp(c, SKIN_BELLY, 0.5 * belly)
    c = nh.lerp(c, LEGS_DARK, 0.6 * nh.smoothstep(0.42, 0.12, p.z))
    tip = nh.smoothstep(0.60, 0.53, p.z) * nh.smoothstep(-1.10, -1.14, p.y)
    c = nh.lerp(c, MUZZLE, 0.6 * tip)
    c = nh.lerp(c, CREASE, 0.7 * folds(p, n))
    m = noise.noise(p * 6.0) * 0.07 + noise.noise(p * 25.0) * 0.03
    return tuple(max(0.0, v * (1.0 + m)) for v in c)


# ---------------------------------------------------------------- details

def ear(mb, surf, s):
    """A small, upright, rounded-pointed ear high on the back of the head (restoration)."""
    root, n = surf.hit((s * 0.5, -0.80, 0.93), (-s, 0, 0))
    L, W = 0.065, 0.05
    bm = nh.uv_ellipsoid((0, 0, 0), (W, L, 0.014), segments=16, rings=10)
    for v in bm.verts:  # local x = back, y = up, z = out: cup the outer face, point the tip
        u, w = v.co.x / W, v.co.y / L
        if v.co.z > 0:
            v.co.z -= 0.016 * max(0.0, 1.0 - (u * u + w * w) * 1.1)
        v.co.x *= 1.0 - 0.25 * max(0.0, w)  # a little narrower toward the rounded tip
        v.co.y += L * 0.9
    rot = Matrix(((0, 0, s), (1, 0, 0), (0, 1, 0))).to_4x4()
    nh.transform(bm, rot)
    nh.transform(bm, Matrix.Rotation(math.radians(s * 40), 4, "Y"))   # tipped outward
    nh.transform(bm, Matrix.Rotation(math.radians(-s * 30), 4, "Z"))   # opening turned forward-out
    nh.transform(bm, Matrix.Translation(root - n * 0.01))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def color(co, nn):
        inner = nh.smoothstep(0.0, 0.6, nn.x * s * -0.3 - nn.y * 0.9 + 0.1)
        return nh.lerp(skin_color(co, nn), EAR_INNER, inner * 0.7)
    mb.add(bm, color)


def tusks(mb, surf):
    for s in (-1, 1):
        # upper I2: short peg pointing down, just visible at the side of the proboscis base
        base, _n = surf.hit((s * 0.055, -1.06, 0.40), (0, 0, 1))
        base = base + Vector((0, 0, 0.012))
        pts = [base, base + Vector((0, -0.006, -0.02)), base + Vector((0, -0.012, -0.037)), base + Vector((0, -0.015, -0.048))]
        col = nh.horn_gradient(pts[0], pts[-1], nh.contrast(IVORY_BASE, SKIN, 0.3), IVORY, start=0.15)
        mb.add(smooth_tube(pts, [0.012, 0.011, 0.008, 0.0], steps=3, sides=10), col, alpha=nh.IVORY_ALPHA)
        # lower I1: procumbent, from the chin
        base = Vector((s * 0.022, -1.09, 0.605))   # at the chin, behind the hanging proboscis
        pts = [base, base + Vector((s * 0.002, -0.012, 0.004)), base + Vector((s * 0.003, -0.02, 0.01)), base + Vector((s * 0.004, -0.026, 0.016))]
        col = nh.horn_gradient(pts[0], pts[-1], nh.contrast(IVORY_BASE, SKIN, 0.3), IVORY, start=0.2)
        mb.add(smooth_tube(pts, [0.009, 0.008, 0.006, 0.0], steps=3, sides=10), col, alpha=nh.IVORY_ALPHA)


HEAD_SCALE, HEAD_PIVOT = 1.2, Vector((0, -0.70, 0.80))
BODY_Y = 0.92


def warp(co):
    """The finished head scaled up about the neck, blending in along it (the big, deep head of the
    restoration: skull 37 cm, head about a third of the body's length)."""
    co = Vector(co)
    w = nh.smoothstep(-0.60, -0.80, co.y)
    co = co + (co - HEAD_PIVOT) * ((HEAD_SCALE - 1.0) * w)
    co.y *= BODY_Y   # a compact, stocky body (restoration)
    return co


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
    tusks(mb, surf)
    mb.add(fused, skin_color)
    # spread toes with small hoof-like nails: 5 in front, 4 behind
    for name, (x, y, stride) in LEGS.items():
        front = y < 0
        r = FOOT_R["front" if front else "hind"]
        n = 5 if front else 4
        for k in range(n):
            a = math.radians(-60 + k * (120 / (n - 1)))
            cx, cy = x + math.sin(a) * r * 1.2, y + stride - 0.02 - math.cos(a) * r * 1.3
            mb.add(oriented((cx, cy, 0.02), (0.024, 0.017, 0.018), yaw=math.degrees(a), segments=8, rings=5), NAIL)

    for v in mb.bm.verts:
        v.co = warp(v.co)
    mb.bm.normal_update()
    obj = mb.to_object("NumidotheriumKoholense", roughness=0.6)
    nh.ground_to_zero(obj)
    return obj


def W(x, y, z):
    return tuple(round(c, 4) for c in warp((x, y, z)))


FACE = dict(
    eye=dict(at=W(0.12, -0.965, 0.835), out=(1, -0.35, 0.25), r=0.016, sink=0.5, lid=0.3, brow=0.4, bulge=0.1,
             iris=(0.30, 0.18, 0.08), skin=(0.30, 0.26, 0.23)),
    nostrils=dict(at=W(0.03, -1.215, 0.585), out=(0.2, -1.0, -0.35), r=0.013, depth=0.9, shape=(0.65, 0.45, 0.9)),
    lip=dict(path=[W(0, y, z)[1:] for y, z in MOUTH], depth=0.006, width=0.006, x_min=0.02, col=(0.12, 0.10, 0.09)),
    sculpt=[(W(0.10, -0.96, 0.87), (0.05, 0.05, 0.03), 0.008)],   # brow over the eye
)
if __name__ == "__main__":
    fp.hook(FACE)   # only when run as the script (phosphatherium_escuilliei.py imports the helpers)
    nh.run(build, "NumidotheriumKoholense", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
