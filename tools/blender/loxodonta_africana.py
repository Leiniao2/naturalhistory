"""
Procedural African bush elephant (Loxodonta africana) for map colonies.

A big bull mid-stride: deep barrel body with the saddle-shaped back that dips
behind the high shoulders, heavy pillar legs ending in round feet with pale
toenails, a high forehead with the two bulges over the trunk base, a long
ringed trunk swung forward mid-stride with the tip curled up, upward-curving ivory
tusks, and the huge Africa-shaped ears laid back flat against the neck and shoulders.
A thin tail ends in a tuft of black hair.

The body, legs, head and trunk are built from overlapping parts and fused into
one seamless surface (the body is lofted through cross-sections measured on a
side photo); only the big creases go into the geometry (deep rings across the
trunk, rings round the legs, folds on the flanks and neck) - the fine cracked
network is the normal map's (nh_quality detail "wrinkle") - and it is painted
dusty grey with darker creases. Ears, tusks, eyes, toenails and the tail tuft
are crisp details on top.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/loxodonta_africana.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AfricanElephant.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402

SKIN = (0.50, 0.435, 0.37)        # dusty grey-brown
SKIN_DARK = (0.25, 0.22, 0.20)   # creases, wet-looking underside
SKIN_DUST = (0.60, 0.52, 0.43)   # reddish dust on the back
EAR_INNER = (0.48, 0.40, 0.39)   # pinkish-grey inside with veins
VEIN = (0.36, 0.28, 0.28)
IVORY = (0.95, 0.92, 0.84)       # clean pale tusk tips
IVORY_BASE = (0.78, 0.68, 0.48)  # yellowed ivory at the lip
NAIL = (0.70, 0.66, 0.58)
EYE = (0.10, 0.06, 0.04)
HAIR = (0.06, 0.05, 0.05)

VOXEL = 0.012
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

# swung forward mid-stride (as in the total-length measurement: trunk tip to tail): it leaves the
# face steeply, then reaches out ahead at knee height with the tip curled a little up
TRUNK = [(0, -0.99, 1.16), (0, -1.08, 1.00), (0, -1.18, 0.83), (0, -1.31, 0.67),
         (0, -1.46, 0.55), (0, -1.62, 0.47), (0, -1.76, 0.45), (0, -1.86, 0.49)]
TRUNK_R = [0.16, 0.13, 0.11, 0.095, 0.085, 0.077, 0.07, 0.062]

LEGS = {  # name: (x, y, stride) - walking: left-front and right-hind forward
    "lf": (-0.25, -0.40, -0.10), "rf": (0.25, -0.40, 0.06),
    "lh": (-0.24, 0.56, 0.05), "rh": (0.24, 0.56, -0.10),
}

# body cross-sections from chest to rump, measured on a side photo of a bull (shoulder height
# 1.55): y, half width, back line z, belly line z, where the section is widest (0 belly .. 1 back).
# High withers over the front legs, a saddle dip behind them, the hips a little lower, then the
# rump rounds steeply down to the tail; the barrel is widest behind the ribs.
BODY = [
    (-0.72, 0.16, 1.30, 0.98, 0.50),
    (-0.62, 0.29, 1.47, 0.80, 0.50),
    (-0.46, 0.34, 1.555, 0.70, 0.48),
    (-0.30, 0.37, 1.545, 0.66, 0.45),
    (-0.10, 0.40, 1.485, 0.61, 0.36),
    (0.10, 0.41, 1.46, 0.58, 0.36),
    (0.30, 0.39, 1.47, 0.60, 0.40),
    (0.46, 0.355, 1.46, 0.66, 0.46),
    (0.59, 0.30, 1.39, 0.70, 0.50),
    (0.69, 0.235, 1.27, 0.74, 0.50),
    (0.76, 0.15, 1.12, 0.80, 0.50),
    (0.80, 0.05, 0.98, 0.86, 0.50),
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
            x = math.copysign(abs(c) ** 0.92, c) * w          # a little fuller than an ellipse
            x *= 1.0 - 0.42 * max(0.0, s) ** 1.4               # the back slopes off a spine ridge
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
        b.add(oriented((s * 0.22, -0.40, 1.10), (0.15, 0.22, 0.30), pitch=-8))   # shoulder blade
        b.add(oriented((s * 0.21, 0.52, 1.00), (0.14, 0.22, 0.32), pitch=8))     # haunch / thigh


def leg(b, name):
    x, y, stride = LEGS[name]
    front = y < 0
    top = 1.02 if front else 1.0
    knee_z = 0.50 if front else 0.52
    r_top, r_knee, r_foot = (0.16, 0.13, 0.145) if front else (0.17, 0.125, 0.135)
    knee_y = y + stride * 0.5 + (0.0 if front else -0.03)
    pts = [(x * 0.95, y, top), (x, y + stride * 0.15, 0.75), (x, knee_y, knee_z),
           (x, y + stride * 0.85, 0.25), (x, y + stride, 0.07), (x, y + stride, 0.0)]
    radii = [r_top, r_top * 0.9, r_knee, r_knee * 0.95, r_foot, r_foot * 1.05]
    b.add(smooth_tube(pts, radii, steps=3, sides=18))
    b.add(oriented((x, knee_y - (0.02 if front else -0.02), knee_z), (r_knee * 1.05, r_knee * 1.0, 0.09)))
    # round foot pad
    b.add(oriented((x, y + stride - 0.01, 0.05), (r_foot * 1.12, r_foot * 1.15, 0.055)))


def head(b):
    b.add(oriented((0, -0.80, 1.26), (0.25, 0.28, 0.31), pitch=-15, segments=24, rings=16))  # cranium
    b.add(oriented((0, -0.92, 1.12), (0.17, 0.12, 0.22), pitch=-10))            # flat, near-vertical face
    for s in (-1, 1):
        b.add(oriented((s * 0.10, -0.91, 1.33), (0.10, 0.09, 0.11), pitch=-25))  # forehead bulges
        b.add(oriented((s * 0.20, -0.82, 1.30), (0.08, 0.12, 0.13)))            # temples to the ear roots
        b.add(oriented((s * 0.15, -0.87, 1.03), (0.10, 0.12, 0.10)))            # cheeks / tusk sheaths
        b.add(smooth_tube([(s * 0.13, -0.90, 1.01), (s * 0.135, -0.98, 0.90)], [0.065, 0.055], steps=1))
    b.add(oriented((0, -0.85, 0.93), (0.10, 0.10, 0.07)))                       # lower lip / chin
    b.add(smooth_tube([(0, -0.55, 1.16), (0, -0.74, 1.20)], [0.26, 0.24], steps=1, sides=18, scale_xy=(0.85, 1.0)))  # neck
    b.add(smooth_tube(TRUNK, TRUNK_R, steps=4, sides=16))


def tail(b):
    pts = [(0, 0.76, 1.12), (0, 0.85, 1.00), (0, 0.94, 0.85), (0.02, 1.01, 0.69)]  # swinging back
    b.add(smooth_tube(pts, [0.04, 0.025, 0.018, 0.014], steps=3, sides=8))


# ---------------------------------------------------------------- skin

def trunk_param(p):
    """(distance to trunk axis, arc position 0..1) - for the trunk rings."""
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


def cracks(p, scale, width):
    """1 on the thin lines between voronoi cells (the cracked-mud pattern of elephant skin)."""
    d = noise.voronoi(p * scale)[0]
    return 1.0 - nh.smoothstep(0.0, width, d[1] - d[0])


def groove(x, sharp=0.8):
    """0..1 narrow groove once per period of sin(x)."""
    return nh.smoothstep(sharp, 0.99, 0.5 + 0.5 * math.sin(x))


def wrinkles(p, n):
    """0..1 depth of the big creases that belong in the geometry (the fine crack network is the
    normal map's job): deep rings across the trunk, rings round the legs (deepest at the knees
    and ankles), up-and-down folds on the flanks and round the neck behind the ears."""
    w = 0.0
    d, s = trunk_param(p)
    if d < 0.20 and p.y < -0.95:
        ring = groove(s * math.tau * 26.0 + noise.noise(p * 8.0) * 1.2, 0.72)
        w = max(w, ring * nh.smoothstep(0.03, 0.15, s) * (0.6 + 0.4 * noise.noise(p * 11.0 + Vector((2, 0, 0)))))
    if p.z < 0.80:
        for x, y, stride in LEGS.values():
            if math.hypot(p.x - x, p.y - (y + stride * 0.5)) < 0.24:
                ring = groove(p.z * math.tau * 17.0 + noise.noise(p * 7.0) * 3.0, 0.8)
                joint = max(math.exp(-((p.z - 0.50) / 0.09) ** 2), math.exp(-((p.z - 0.16) / 0.06) ** 2))
                vary = nh.smoothstep(-0.4, 0.5, noise.noise(p * 9.0 + Vector((0, 0, 4))))  # broken rings
                w = max(w, ring * (0.15 + 0.85 * joint) * (0.4 + 0.6 * vary) * nh.smoothstep(0.06, 0.14, p.z))
    if -0.35 < p.y < 0.62 and 0.7 < p.z < 1.35 and abs(n.x) > 0.5:  # flank folds
        fold = groove(p.y * math.tau * 3.5 + p.z * 2.0 + noise.noise(p * 2.5) * 4.0, 0.93)
        w = max(w, 0.35 * fold * nh.smoothstep(-0.2, 0.4, noise.noise(p * 4.0 + Vector((9, 0, 0)))))
    if -0.72 < p.y < -0.50 and p.z > 0.95 and abs(n.x) > 0.4:        # neck folds
        w = max(w, 0.5 * groove(p.y * math.tau * 22.0 + p.z * 4.0, 0.82))
    return w


def sculpt(bm):
    bm.normal_update()
    offs = []
    for v in bm.verts:
        p, n = v.co, v.normal
        d = -0.010 * wrinkles(p, n) + 0.003 * noise.noise(p * 4.0)
        offs.append((v, n * d))
    for v, o in offs:
        v.co += o
    bm.normal_update()


CAVITY = {}  # rounded vertex position -> 0..1 how deep in a crease (set by measure_cavities)


def _key(co):
    return (round(co.x, 4), round(co.y, 4), round(co.z, 4))


def measure_cavities(bm):
    """How far each vertex sits below its neighbours (the sculpted ring and fold grooves), so the
    paint can darken them: the normal map shades creases but can't darken them."""
    bm.normal_update()
    raw = {}
    for v in bm.verts:
        if not v.link_edges:
            continue
        d = sum((e.other_vert(v).co - v.co).dot(v.normal) for e in v.link_edges) / len(v.link_edges)
        raw[v] = d
    for v, d in raw.items():  # one smoothing pass over the neighbours
        nb = [raw.get(e.other_vert(v), d) for e in v.link_edges]
        CAVITY[_key(v.co)] = nh.smoothstep(0.0003, 0.0025, 0.5 * d + 0.5 * sum(nb) / len(nb))


def skin_color(p, n):
    c = nh.lerp(SKIN, SKIN_DUST, 0.40 * nh.smoothstep(0.5, 0.95, n.z) * nh.smoothstep(1.1, 1.4, p.z))
    c = nh.lerp(c, SKIN_DARK, 0.40 * nh.smoothstep(-0.3, -0.85, n.z))
    c = nh.lerp(c, SKIN_DARK, max(0.45 * wrinkles(p, n), 0.85 * CAVITY.get(_key(p), 0.0)))
    # a faint coarse crack network, the cells drawn out up and down, so the skin reads from afar
    q = Vector((p.x, p.y, p.z * 0.5))
    c = nh.lerp(c, SKIN_DARK, 0.22 * cracks(q, 8.0, 0.05))
    # mud splash on the lower legs
    c = nh.lerp(c, SKIN_DUST, 0.30 * nh.smoothstep(0.35, 0.05, p.z))
    m = noise.noise(p * 3.0)
    return tuple(max(0.0, v * (1.0 + 0.07 * m)) for v in c)


# ---------------------------------------------------------------- details

EAR_SHAPE = [  # (back, up) control points, clockwise from the root: broad top, lobe hanging at the front
    (0.0, 0.12), (0.10, 0.22), (0.30, 0.25), (0.48, 0.20), (0.60, 0.06), (0.62, -0.12), (0.55, -0.30),
    (0.42, -0.42), (0.30, -0.50), (0.20, -0.64), (0.10, -0.70), (0.03, -0.62), (0.02, -0.40), (-0.02, -0.15),
]
EAR_SCALE = 1.0
EAR_OUTER = (0.56, 0.50, 0.47)   # the outside of the ear: paler, pinkish grey, smoother


def ear_outline():
    """Africa-shaped ear in local (u = back, v = up) coordinates, attached near u = 0."""
    closed = EAR_SHAPE + EAR_SHAPE[:3]
    pts = catmull([(u, v, 0.0) for u, v in closed], 4)
    pts = pts[4:4 + 4 * len(EAR_SHAPE)]  # one full loop, the end segments only steer the tangents
    return [Vector((p.x * EAR_SCALE, p.y * EAR_SCALE)) for p in pts]


def ear_shell(rings=7, thickness=0.05):
    """A lens-shaped ear: thick at the middle, thin at the rim, local (u back, v up, w out)."""
    outline = ear_outline()
    c = sum(outline, Vector((0, 0))) / len(outline)
    c = Vector((c.x * 0.6, c.y))  # the thick middle sits toward the root
    bm = bmesh.new()
    m = len(outline)

    def point(rho, k, side):
        q = c + (outline[k] - c) * rho
        u, v = q.x, q.y
        umax = 0.62 * EAR_SCALE
        w = side * 0.5 * thickness * math.sqrt(max(0.0, 1.0 - rho * rho)) + 0.002 * side
        # cupped: the middle bulges out a little, the back edge curls in toward the shoulder
        w += 0.035 * math.sin(math.pi * min(1.0, max(0.0, u) / umax)) - 0.02 * (max(0.0, u) / umax) ** 2
        return (u, v, w)

    sides = {}
    for side in (1, -1):
        centre = bm.verts.new(point(0.0, 0, side))
        grid = [[bm.verts.new(point(i / rings, k, side)) for k in range(m)] for i in range(1, rings + 1)]
        sides[side] = (centre, grid)
    rim_f, rim_b = sides[1][1][-1], sides[-1][1][-1]
    for side in (1, -1):
        centre, grid = sides[side]
        flip = side < 0
        for k in range(m):
            j = (k + 1) % m
            f = [centre, grid[0][k], grid[0][j]]
            bm.faces.new(f[::-1] if flip else f)
            for i in range(rings - 1):
                q = [grid[i][k], grid[i + 1][k], grid[i + 1][j], grid[i][j]]
                bm.faces.new(q[::-1] if flip else q)
    for k in range(m):  # close the thin rim
        j = (k + 1) % m
        bm.faces.new([rim_f[k], rim_b[k], rim_b[j], rim_f[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def ear(mb, s):
    bm = ear_shell()
    # local x=back, y=up, z=out -> world; laid back against the neck and shoulder
    rot = Matrix(((0, 0, s), (1, 0, 0), (0, 1, 0))).to_4x4()
    nh.transform(bm, rot)
    nh.transform(bm, Matrix.Rotation(math.radians(-s * 28), 4, "Z"))
    nh.transform(bm, Matrix.Rotation(math.radians(s * 6), 4, "Y"))   # lobe tucked in under the jaw
    nh.transform(bm, Matrix.Translation(Vector((s * 0.30, -0.70, 1.33))))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)  # the left ear's basis is a reflection

    def color(co, n):
        outward = n.x * s
        inner = nh.smoothstep(0.1, -0.4, outward)  # faces the body
        c = nh.lerp(EAR_OUTER, EAR_INNER, inner)
        # branching veins: thin ridges of a noise field
        vein = 1.0 - nh.smoothstep(0.0, 0.07, abs(noise.noise(co * 7.0)))
        c = nh.lerp(c, VEIN, (0.45 if inner > 0.5 else 0.18) * vein)
        rim = nh.smoothstep(0.05, 0.0, abs(n.x)) * 0.3
        return nh.lerp(c, SKIN_DARK, rim)
    mb.add(bm, color)
    # thick ear root blending into the head
    mb.add(oriented((s * 0.23, -0.71, 1.22), (0.05, 0.06, 0.15), yaw=-s * 15, segments=12, rings=8), skin_color)


def tusks(mb):
    for s in (-1, 1):
        pts = [(s * 0.13, -0.92, 0.99), (s * 0.155, -1.01, 0.86), (s * 0.18, -1.13, 0.76),
               (s * 0.20, -1.27, 0.73), (s * 0.20, -1.38, 0.78), (s * 0.19, -1.44, 0.85)]
        rad = [0.05, 0.047, 0.042, 0.035, 0.024, 0.0]
        # ivory, clearly paler than the grey skin: yellowed root to a clean tip
        color = nh.horn_gradient(pts[0], pts[-1], nh.contrast(IVORY_BASE, SKIN, 0.3), IVORY, start=0.05)
        mb.add(smooth_tube(pts, rad, steps=4, sides=12), color, alpha=nh.IVORY_ALPHA)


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
    measure_cavities(fused)
    mb.add(fused, skin_color)
    for s in (-1, 1):
        ear(mb, s)
        # small eyes behind the trunk base, with a wrinkled lid ring
        mb.add(oriented((s * 0.195, -0.93, 1.18), (0.022, 0.03, 0.022), yaw=s * 30), SKIN_DARK)
        mb.add(oriented((s * 0.204, -0.938, 1.18), (0.014, 0.02, 0.016), yaw=s * 30), EYE)
    tusks(mb)
    # toenails: 4 on the front feet, 3 on the hind feet
    for name, (x, y, stride) in LEGS.items():
        front = y < 0
        r = 0.145 if front else 0.135
        for k in range(4 if front else 3):
            a = math.radians((-45 + k * 30) if front else (-35 + k * 35))
            cx, cy = x + math.sin(a) * r * 1.08, y + stride - 0.01 - math.cos(a) * r * 1.12
            mb.add(oriented((cx, cy, 0.035), (0.034, 0.02, 0.026), yaw=math.degrees(a), segments=10, rings=6), NAIL)
    # tail tuft
    for k in range(7):
        a = k / 7 * math.tau
        base = Vector((0.02, 1.00, 0.71))
        mb.add(nh.tube([base, base + Vector((math.cos(a) * 0.025, 0.05 + math.sin(a) * 0.02, -0.11))],
                       [0.008, 0.0], sides=4), HAIR)

    obj = mb.to_object("AfricanElephant", roughness=0.85)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "AfricanElephant", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
