"""
Procedural Deinotherium giganteum (Middle-Late Miocene of Europe) for map colonies.

One of the largest land mammals ever, a bull about 4 m at the shoulder, shown
mid-stride. Compared with an elephant it stands on much longer, straighter legs
under a relatively short body whose back runs nearly level from the high
withers to the rump. The head is carried low, without a visible neck, below the
line of the back: a long, low, flat skull with no forehead dome, small rounded
ears laid back against it, and a thick, muscular trunk (more tapir than
elephant, shorter than an elephant's) that hangs in front of the mouth to about
the height of the tusk tips. There are no upper tusks; instead the short, deep
lower jaw turns sharply down at its front into a solid chin, and right from it,
just below the mouth, a pair of thick ivory tusks curves straight down and back
towards the chest - the animal's signature.

The body, legs, head, jaw and trunk are built from overlapping parts and fused
into one seamless surface; the skin is then sculpted with a network of fine
cracks, folds at the knees, wrist and neck and soft rings across the trunk, and
painted grey with darker creases. Ears, tusks, eyes, toenails and the tail tuft
are crisp details on top.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/deinotherium_giganteum.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/DeinotheriumGiganteum.fbx
        (with --quality also _LOD1, _LOD2, _Hero and the _N normal map, see nh_quality.py)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402

SKIN = (0.40, 0.385, 0.37)       # grey, a touch warmer than an elephant
SKIN_DARK = (0.25, 0.235, 0.225) # creases, underside
SKIN_DUST = (0.52, 0.47, 0.40)   # dust on the back and the lower legs
EAR_INNER = (0.46, 0.39, 0.38)   # pinkish-grey inside the ear
IVORY = (0.93, 0.89, 0.79)       # worn, pale tusk tips
IVORY_BASE = (0.74, 0.63, 0.44)  # yellowed ivory where it leaves the jaw
NAIL = (0.68, 0.64, 0.56)
EYE = (0.09, 0.06, 0.04)
HAIR = (0.07, 0.06, 0.05)

VOXEL = 0.014
BODY_TRIS = 15500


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


def seg_param(p, path):
    """(distance to the polyline, arc position 0..1 along it)."""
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

# thick, muscular trunk, shorter than an elephant's: hangs from the end of the long snout in
# front of the chin down to about the height of the tusk tips, the tip turned a little forward
TRUNK = [(0, -1.23, 1.47), (0, -1.31, 1.385), (0, -1.345, 1.26), (0, -1.355, 1.12),
         (0, -1.355, 0.98), (0, -1.36, 0.85), (0, -1.375, 0.74), (0, -1.41, 0.665)]
TRUNK_R = [0.16, 0.14, 0.122, 0.108, 0.097, 0.088, 0.080, 0.073]

# the front of the lower jaw: the symphysis, bending sharply down into the chin
JAW = [(0, -0.98, 1.27), (0, -1.06, 1.23), (0, -1.11, 1.15), (0, -1.12, 1.08)]
JAW_R = [0.125, 0.12, 0.11, 0.10]

LEGS = {  # name: (x, y, stride) - walking: left-front and right-hind forward
    "lf": (-0.27, -0.50, -0.11), "rf": (0.27, -0.50, 0.07),
    "lh": (-0.27, 0.54, 0.06), "rh": (0.27, 0.54, -0.11),
}
HEAD_DY = -0.12    # the head and everything on it sits this far forward (and HEAD_DZ lower) than first drawn
HEAD_DZ = -0.08
TRUNK_S = [(x, y + HEAD_DY, z + HEAD_DZ) for x, y, z in TRUNK]
JAW_S = [(x, y + HEAD_DY, z + HEAD_DZ) for x, y, z in JAW]


class Shifted:
    """Adds parts to a builder moved forward by HEAD_DY."""

    def __init__(self, b):
        self.b = b

    def add(self, bm, *args, **kw):
        nh.transform(bm, Matrix.Translation(Vector((0, HEAD_DY, HEAD_DZ))))
        self.b.add(bm, *args, **kw)
LEG_TOP = 1.30     # where the legs vanish into the body
BACK = 1.84        # top of the withers


def torso(b):
    def barrel(n):
        return 1.0 + 0.05 * max(0.0, -n.z)          # slight belly sag
    # a very deep, broad barrel (deeper than the legs below it are long), about as long as the
    # animal is tall; the back falls gently from the withers to the rump
    b.add(oriented((0, 0.02, 1.32), (0.50, 0.74, 0.52), pitch=-2, segments=32, rings=24, deform=barrel))
    b.add(oriented((0, -0.40, 1.34), (0.47, 0.40, 0.50)))             # deep chest
    # one long, smooth back from the withers (the high point) to a slightly lower croup, so the
    # top view is one egg-shaped body with no lobes or waist
    b.add(oriented((0, 0.0, 1.60), (0.34, 0.86, 0.22), pitch=3, segments=28, rings=18))
    b.add(oriented((0, 0.40, 1.34), (0.485, 0.46, 0.45)))             # rump, blending into the barrel
    b.add(oriented((0, 0.0, 0.96), (0.40, 0.52, 0.18)))               # belly, low and full
    for s in (-1, 1):
        b.add(oriented((s * 0.28, -0.48, 1.26), (0.16, 0.28, 0.38), pitch=-8))   # shoulder blade
        b.add(oriented((s * 0.26, 0.50, 1.24), (0.17, 0.32, 0.40), pitch=10))    # haunch
    # the nape: one smooth slope from the withers down onto the low-slung head (no step or collar)
    b.add(oriented((0, -0.70, 1.54), (0.27, 0.26, 0.18), pitch=14))


def leg(b, name):
    x, y, stride = LEGS[name]
    front = y < 0
    fy = y + stride
    if front:
        # a massive pillar: thick upper arm, the elbow at the belly line, forearm, wrist, foot
        pts = [(x * 0.95, y + 0.02, LEG_TOP), (x, y + stride * 0.15 + 0.02, 0.86), (x, y + stride * 0.45, 0.58),
               (x, y + stride * 0.8, 0.30), (x, fy, 0.08), (x, fy, 0.0)]
        radii = [0.23, 0.19, 0.165, 0.15, 0.155, 0.165]
        b.add(oriented((x * 1.03, y - 0.01, 1.08), (0.21, 0.26, 0.32), pitch=-8))            # upper arm muscle
        b.add(oriented((x, y + stride * 0.15 + 0.09, 0.84), (0.13, 0.12, 0.10)))            # elbow point
        b.add(oriented((x, y + stride * 0.4, 0.62), (0.165, 0.16, 0.18)))                   # forearm muscle
    else:
        # hind leg: heavy thigh, the knee forward at the belly line, lower leg, hock
        pts = [(x * 0.95, y, LEG_TOP), (x, y + stride * 0.2 - 0.02, 0.88), (x, y + stride * 0.5 - 0.05, 0.58),
               (x, y + stride * 0.8 + 0.01, 0.30), (x, fy, 0.08), (x, fy, 0.0)]
        radii = [0.24, 0.19, 0.165, 0.148, 0.152, 0.16]
        b.add(oriented((x * 1.02, y + 0.02, 1.05), (0.22, 0.30, 0.40), pitch=12))           # thigh
        b.add(oriented((x, y + stride * 0.5 - 0.09, 0.62), (0.15, 0.12, 0.10)))            # knee
    b.add(smooth_tube(pts, radii, steps=3, sides=20))
    # round, slightly spreading foot pad
    b.add(oriented((x, fy - 0.01, 0.05), (radii[-1] * 1.12, radii[-1] * 1.2, 0.055)))


def head(b):
    b = Shifted(b)
    # long, low, flat skull carried below the back line, with no forehead dome
    def flat_top(n):
        return 1.0 - 0.12 * max(0.0, n.z) ** 2
    b.add(oriented((0, -0.80, 1.46), (0.28, 0.29, 0.28), pitch=-6, segments=24, rings=16, deform=flat_top))  # cranium
    b.add(oriented((0, -1.03, 1.50), (0.20, 0.30, 0.135), pitch=-4, deform=flat_top))      # long flat forehead
    b.add(oriented((0, -1.20, 1.45), (0.165, 0.12, 0.13), pitch=-25))                     # snout, trunk base
    for s in (-1, 1):
        b.add(oriented((s * 0.17, -0.90, 1.36), (0.09, 0.17, 0.10), pitch=-10))           # cheeks
        b.add(oriented((s * 0.22, -0.72, 1.45), (0.08, 0.11, 0.15)))                       # jaw muscle / temple
    # lower jaw, bending down at its tip
    # short, deep mandible under the head; its front (the symphysis) bends sharply down into a
    # solid chin, and the tusks leave it right below the mouth
    b.add(oriented((0, -0.88, 1.27), (0.17, 0.20, 0.13), pitch=-8))                        # mandible body
    b.add(smooth_tube(JAW, JAW_R, steps=3, sides=16, scale_xy=(1.2, 1.0)))                 # down-turned symphysis
    b.add(oriented((0, -1.11, 1.10), (0.11, 0.08, 0.075)))                                 # tusk sockets at the chin
    # thick short neck joining the head to the chest
    b.add(smooth_tube([(0, -0.48, 1.55), (0, -0.66, 1.50)], [0.29, 0.26], steps=1, sides=18, scale_xy=(0.95, 1.0)))
    b.add(smooth_tube(TRUNK, TRUNK_R, steps=4, sides=16, scale_xy=(1.08, 1.0)))
    # nostril pad at the tip
    b.add(oriented((0, -1.42, 0.665), (0.072, 0.035, 0.066), pitch=35))


def tail(b):
    pts = [(0, 0.80, 1.58), (0, 0.88, 1.42), (0, 0.90, 1.22), (0.02, 0.89, 1.04)]
    b.add(smooth_tube(pts, [0.042, 0.026, 0.018, 0.014], steps=3, sides=8))


# ---------------------------------------------------------------- skin

def cracks(p, scale, width):
    """1 on the thin lines between voronoi cells (the cracked-mud pattern of the skin)."""
    d = noise.voronoi(p * scale)[0]
    return 1.0 - nh.smoothstep(0.0, width, d[1] - d[0])


def wrinkles(p, n):
    """0..1 crease depth at p."""
    w = 0.0
    d, s = seg_param(p, TRUNK_S)
    if d < 0.15 and p.y < -1.2 + HEAD_DY:
        # fewer, softer rings than an elephant's trunk: thick and muscular
        ring = 0.5 + 0.5 * math.sin(s * 85.0 + noise.noise(p * 8.0) * 1.5)
        w = max(w, 0.85 * nh.smoothstep(0.72, 0.98, ring) * nh.smoothstep(0.06, 0.2, s))
    w = max(w, 0.5 * cracks(p, 8.0, 0.06), 0.38 * cracks(p, 22.0, 0.06))
    # folds round the wrists, knees and ankles
    if p.z < 1.0:
        for x, y, stride in LEGS.values():
            if math.hypot(p.x - x, p.y - (y + stride * 0.6)) < 0.24:
                band = 0.5 + 0.5 * math.sin(p.z * 80.0 + noise.noise(p * 6.0) * 2.0)
                near = max(1.0 - abs(p.z - 0.30) / 0.14, 1.0 - abs(p.z - 0.60) / 0.14, 1.0 - p.z / 0.14)
                w = max(w, 0.9 * nh.smoothstep(0.75, 0.97, band) * nh.smoothstep(0.0, 0.5, near))
    # vertical folds on the short neck behind the head
    if -0.70 + HEAD_DY < p.y < -0.48 + HEAD_DY and 1.25 + HEAD_DZ < p.z < 1.66 + HEAD_DZ:
        w = max(w, 0.45 * nh.smoothstep(0.8, 0.97, 0.5 + 0.5 * math.sin(p.y * 140.0 + p.z * 8.0)))
    # creases round the mouth and the bend of the jaw
    dj, sj = seg_param(p, JAW_S)
    if dj < 0.14 and sj > 0.3:
        w = max(w, 0.6 * nh.smoothstep(0.8, 0.97, 0.5 + 0.5 * math.sin(sj * 50.0)))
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
    c = nh.lerp(SKIN, SKIN_DUST, 0.4 * nh.smoothstep(0.5, 0.95, n.z) * nh.smoothstep(1.5, 1.8, p.z))
    c = nh.lerp(c, SKIN_DARK, 0.45 * nh.smoothstep(-0.3, -0.85, n.z))
    c = nh.lerp(c, SKIN_DARK, 0.8 * wrinkles(p, n))
    c = nh.lerp(c, SKIN_DUST, 0.35 * nh.smoothstep(0.4, 0.05, p.z))   # dust on the feet
    m = noise.noise(p * 5.0)
    return tuple(max(0.0, v * (1.0 + 0.08 * m)) for v in c)


# ---------------------------------------------------------------- details

EAR_SHAPE = [  # (back, up): a small rounded ear, broader at the top, a short lobe below
    (0.0, 0.08), (0.06, 0.15), (0.16, 0.18), (0.25, 0.14), (0.29, 0.04), (0.28, -0.07),
    (0.22, -0.15), (0.13, -0.21), (0.05, -0.20), (0.01, -0.12), (-0.01, -0.02),
]


def ear_outline():
    closed = EAR_SHAPE + EAR_SHAPE[:3]
    pts = catmull([(u, v, 0.0) for u, v in closed], 4)
    pts = pts[4:4 + 4 * len(EAR_SHAPE)]
    return [tuple(p) for p in pts]


def ear(mb, s):
    bm = nh.flat_panel(ear_outline(), thickness=0.02)
    for v in bm.verts:  # cupped, the rim curling in
        u, w = v.co.x, v.co.y
        v.co.z += 0.022 * math.sin(math.pi * min(1.0, u / 0.29)) - 0.012 * (u / 0.29) ** 3 + 0.006 * math.sin(w * 9.0)
    nh.transform(bm, Matrix.Scale(1.35, 4))
    rot = Matrix(((0, 0, s), (1, 0, 0), (0, 1, 0))).to_4x4()   # local x=back, y=up, z=out -> world
    nh.transform(bm, rot)
    nh.transform(bm, Matrix.Rotation(math.radians(-15), 4, "X"))      # top tipped back
    nh.transform(bm, Matrix.Rotation(math.radians(-s * 8), 4, "Z"))   # laid back, close against the head
    nh.transform(bm, Matrix.Translation(Vector((s * 0.27, -0.70 + HEAD_DY, 1.49 + HEAD_DZ))))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def color(co, n):
        inner = nh.smoothstep(-0.1, -0.5, n.x * s)
        c = nh.lerp(skin_color(co, n), EAR_INNER, inner)
        vein = 1.0 - nh.smoothstep(0.0, 0.12, noise.cell(co * 14.0))
        return nh.lerp(c, SKIN_DARK, 0.45 * vein)
    mb.add(bm, color)
    mb.add(oriented((s * 0.25, -0.70 + HEAD_DY, 1.46 + HEAD_DZ), (0.04, 0.05, 0.10), yaw=-s * 20, segments=12, rings=8), skin_color)


TUSK_PATH = [(0.05, -1.12, 1.13), (0.07, -1.15, 1.01), (0.10, -1.14, 0.89), (0.13, -1.09, 0.78),
             (0.16, -1.00, 0.70), (0.18, -0.90, 0.67), (0.19, -0.81, 0.695)]
TUSK_R = [0.068, 0.067, 0.063, 0.056, 0.046, 0.032, 0.0]


def tusks(mb):
    """The signature: thick lower tusks curving down and back from the chin."""
    for s in (-1, 1):
        pts = [(s * x, y + HEAD_DY, z + HEAD_DZ) for x, y, z in TUSK_PATH]
        color = nh.horn_gradient(pts[0], pts[-1], nh.contrast(IVORY_BASE, SKIN, 0.3), IVORY, start=0.05)
        mb.add(smooth_tube(pts, TUSK_R, steps=5, sides=14), color, alpha=nh.IVORY_ALPHA)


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
        # small eyes far back on the long head, with a wrinkled lid ring
        mb.add(oriented((s * 0.232, -0.93 + HEAD_DY, 1.47 + HEAD_DZ), (0.022, 0.03, 0.022), yaw=s * 25), SKIN_DARK)
        mb.add(oriented((s * 0.241, -0.938 + HEAD_DY, 1.47 + HEAD_DZ), (0.014, 0.02, 0.016), yaw=s * 25), EYE)
    tusks(mb)
    # toenails: 4 on the front feet, 3 on the hind feet
    for name, (x, y, stride) in LEGS.items():
        front = y < 0
        r = 0.168 if front else 0.162
        for k in range(4 if front else 3):
            a = math.radians((-45 + k * 30) if front else (-35 + k * 35))
            cx, cy = x + math.sin(a) * r * 1.08, y + stride - 0.01 - math.cos(a) * r * 1.15
            mb.add(oriented((cx, cy, 0.035), (0.036, 0.022, 0.028), yaw=math.degrees(a), segments=8, rings=5), NAIL)
    # tail tuft
    for k in range(7):
        a = k / 7 * math.tau
        base = Vector((0.02, 0.89, 1.06))
        mb.add(nh.tube([base, base + Vector((math.cos(a) * 0.022, math.sin(a) * 0.018, -0.10))],
                       [0.007, 0.0], sides=4), HAIR)

    # the finished head (with tusks, ears, eyes) a little bigger, blending in along the nape
    pivot = Vector((0, -0.72 + HEAD_DY * 0.5, 1.45))
    for v in mb.bm.verts:
        w = nh.smoothstep(-0.70, -0.92, v.co.y)
        v.co = v.co + (v.co - pivot) * (0.14 * w)
    mb.bm.normal_update()
    obj = mb.to_object("DeinotheriumGiganteum", roughness=0.85)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "DeinotheriumGiganteum", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
