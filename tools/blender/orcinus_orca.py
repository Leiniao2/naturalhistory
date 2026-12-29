"""
Procedural orca or killer whale (Orcinus orca, Pleistocene to today, all oceans)
for map colonies.

The largest dolphin, males up to about 8-9 m and 6 tonnes, a top predator that
hunts in family pods and takes fish, seals, penguins and even great white sharks
and whale calves. A heavy, rounded body with a blunt, beakless head, a very tall,
straight-edged dorsal fin (up to 1.8 m in males), big rounded paddle-shaped
flippers and broad flukes. Glossy black with a white oval patch behind each eye,
a white chin and belly that sends white lobes up the flanks behind the dorsal
fin, and a grey "saddle" behind the fin.

Reuses the dolphin loft from delphinus_delphis.py (elliptical sections) with
orca proportions and colours. The fins are lofted aerofoils (rounded leading
edge, thin trailing edge, rounded tips): only their roots go through the voxel
fuse as a fillet, the blades are added crisp. Proportions after a male (NOAA
Fisheries plate; SR3/NOAA drone photos): dorsal fin 0.22 L tall, flippers
~0.2 L, fluke span ~0.29 L. Skin is smooth and glossy (quality detail "none").
Pivot at the body centre, faces -Y, dorsal fin up (+Z).

--female: the cow (OrcinusOrcaFemale.fbx, species.json femaleModel), drawn at the bull's scale
beside him: ~0.85 of his length (females 5-7 m vs males 6-8 m), a smaller falcate dorsal fin
(~0.9 m, ~0.13 L, concave trailing edge, tip swept back) and much smaller, narrower flippers
(~0.12 L instead of ~0.2 L); same colour pattern.

Usage:
  blender --background --python tools/blender/orcinus_orca.py -- [--female] [--render out.png]

Output: Assets/Resources/Models/Species/OrcinusOrca.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import delphinus_delphis as dd  # noqa: E402

BLACK = (0.03, 0.03, 0.04)
WHITE = (0.95, 0.95, 0.94)
SADDLE = (0.56, 0.57, 0.60)

# stocky body; a conical head tapering to a blunt rounded snout with only a hint of a beak
# (head depth after the NOAA plate: ~0.07 L at the eye, ~0.15 L at 0.17 L; Y_TIP -1 .. tail stock 0.80)
dd.HALF_W = [(-1.0, 0.02), (-0.975, 0.05), (-0.93, 0.078), (-0.86, 0.108), (-0.78, 0.140), (-0.68, 0.172),
             (-0.50, 0.215), (-0.25, 0.225), (0.0, 0.21), (0.20, 0.175), (0.40, 0.12), (0.60, 0.065), (0.72, 0.040), (0.80, 0.032)]
dd.HALF_H_TOP = [(-1.0, 0.02), (-0.975, 0.045), (-0.93, 0.072), (-0.86, 0.105), (-0.78, 0.140), (-0.68, 0.178),
                 (-0.50, 0.22), (-0.25, 0.235), (0.0, 0.22), (0.20, 0.19), (0.40, 0.14), (0.60, 0.10), (0.72, 0.07), (0.80, 0.04)]
dd.HALF_H_BOT = [(-1.0, 0.02), (-0.975, 0.040), (-0.93, 0.066), (-0.86, 0.100), (-0.78, 0.135), (-0.68, 0.170),
                 (-0.50, 0.21), (-0.25, 0.22), (0.0, 0.20), (0.20, 0.16), (0.40, 0.11), (0.60, 0.075), (0.72, 0.05), (0.80, 0.035)]
dd.CENTER_Z = [(-1.0, -0.04), (-0.85, -0.02), (-0.60, 0.0), (0.8, 0.0)]
dd.Y_MELON = -2.0   # no beak


VOXEL = 0.014
MAX_TRIS = 19000      # hero animal, LOD0 budget ~20k


# ---------------------------------------------------------------- aerofoil fins

def _naca(x):
    """Symmetric NACA 00xx thickness shape, normalised to 1 at its thickest point (x ~ 0.3)."""
    x = max(0.0, min(1.0, x))
    f = 0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1036 * x ** 4
    return f / 0.0600


def aero_fin(le, te, tmax, frame, hmin=0.008, ns=18, nc=12):
    """Fin lofted from aerofoil sections: a rounded, thick leading edge tapering to a thin
    trailing edge. le(s)/te(s) give the leading/trailing edge (u, v) in the fin plane for the
    span s 0 (root, buried in the body) .. 1 (tip, where le == te so the tip closes rounded);
    tmax(s) is the full thickness; frame(u, v) -> (pos, normal)."""
    bm = bmesh.new()
    xs = [0.5 - 0.5 * math.cos(math.pi * j / nc) for j in range(nc + 1)]
    rings = []
    for i in range(ns):
        s = math.sin(0.5 * math.pi * i / (ns - 1))      # denser toward the tip
        a, b = Vector(le(s)), Vector(te(s))
        if i == ns - 1 or (b - a).length < 1e-4:
            p, _n = frame(*((a + b) * 0.5))
            rings.append([bm.verts.new(p)])
            break
        ring_top, ring_bot = [], []
        for j, x in enumerate(xs):
            u, v = a + (b - a) * x
            p, n = frame(u, v)
            h = 0.5 * tmax(s) * _naca(x)
            if j > 0:
                h = max(h, hmin * (1.0 - 0.6 * s))
            if j == 0:
                ring_top.append(bm.verts.new(p))
                continue
            ring_top.append(bm.verts.new(p + n * h))
            ring_bot.append(bm.verts.new(p - n * h))
        rings.append(ring_top + list(reversed(ring_bot)))
    m = len(rings[0])
    bm.faces.new(rings[0])                                    # root cap (inside the body)
    for ra, rb in zip(rings, rings[1:]):
        if len(rb) == 1:
            for k in range(m):
                bm.faces.new([ra[k], ra[(k + 1) % m], rb[0]])
        else:
            for k in range(m):
                k2 = (k + 1) % m
                bm.faces.new([ra[k], ra[k2], rb[k2], rb[k]])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _path(tab_u, tab_v):
    return lambda s: (dd._interp(tab_u, s), dd._interp(tab_v, s))


def fin_root(le, te, tm, frame, part=0.3):
    """The inner part of a fin, a little thicker, to blend it into the body in the fuse."""
    return aero_fin(lambda s: le(s * part), lambda s: te(s * part),
                    lambda s: tm(s * part) * (1.25 - 0.4 * s), frame, ns=6)


FEMALE = "--female" in sys.argv
FEMALE_SCALE = 0.85   # cows ~5-7 m against bulls ~6-8 m
NAME = "OrcinusOrcaFemale" if FEMALE else "OrcinusOrca"
DORSAL_H = 0.44       # fin height above the back, 0.22 of body length (1.8 m on an 8 m male)
if FEMALE:
    DORSAL_H = 0.27   # ~0.9 m on a 6.5 m cow: ~0.13 of body length


def dorsal():
    """Tall, nearly triangular male dorsal fin: convex leading edge, almost straight trailing
    edge, apex a little behind the middle of the base; aerofoil in section."""
    v0 = dd.zc(-0.14) + dd.ht(-0.14) - 0.06
    v1 = dd.ht(-0.14) + DORSAL_H
    span = [(0.0, v0), (1.0, v1)]
    le = _path([(0.0, -0.33), (0.3, -0.265), (0.6, -0.205), (0.85, -0.145), (1.0, -0.105)], span)
    te = _path([(0.0, 0.04), (0.3, -0.005), (0.6, -0.045), (0.85, -0.078), (1.0, -0.105)], span)
    tm = lambda s: 0.075 - 0.045 * s  # noqa: E731
    if FEMALE:   # falcate: convex leading edge sweeping back, concave trailing edge, tip behind the base middle
        le = _path([(0.0, -0.31), (0.3, -0.245), (0.6, -0.175), (0.85, -0.105), (1.0, -0.055)], span)
        te = _path([(0.0, 0.03), (0.3, -0.035), (0.6, -0.065), (0.85, -0.068), (1.0, -0.055)], span)
        tm = lambda s: 0.07 - 0.045 * s  # noqa: E731
    return le, te, tm, lambda u, v: (Vector((0.0, u, v)), Vector((1.0, 0.0, 0.0)))


def flipper(sign):
    """Big, rounded, paddle-shaped pectoral flipper (~0.2 of body length in adult males)."""
    droop, sweep = math.radians(48), 0.45
    def frame(u, v):
        x = sign * (dd.w(u) * 0.70 + v * math.cos(droop))
        z = dd.zc(u) - dd.hb(u) * 0.55 - v * math.sin(droop)
        return Vector((x, u + v * sweep, z)), Vector((sign * math.sin(droop), 0.0, math.cos(droop)))
    span = [(0.0, -0.02), (1.0, 0.37)]
    le = _path([(0.0, -0.69), (0.3, -0.735), (0.6, -0.735), (0.85, -0.69), (1.0, -0.61)], span)
    te = _path([(0.0, -0.49), (0.3, -0.465), (0.6, -0.475), (0.85, -0.52), (1.0, -0.61)], span)
    tm = lambda s: 0.085 - 0.05 * s  # noqa: E731
    if FEMALE:   # a cow's flippers: ~0.12 L, narrower ovals
        span = [(0.0, -0.02), (1.0, 0.23)]
        le = _path([(0.0, -0.67), (0.3, -0.70), (0.6, -0.695), (0.85, -0.66), (1.0, -0.60)], span)
        te = _path([(0.0, -0.51), (0.3, -0.50), (0.6, -0.515), (0.85, -0.55), (1.0, -0.60)], span)
        tm = lambda s: 0.06 - 0.035 * s  # noqa: E731
    return le, te, tm, frame


def fluke_half(sign):
    """One fluke blade: swept-back leading edge, gently rounded tips, a slightly concave
    trailing edge meeting its twin at the median notch. Span ~0.29 of body length."""
    zf = dd.zc(dd.Y_PED)
    span = [(0.0, -0.01 * sign), (1.0, 0.29 * sign)]
    le = lambda s: (dd._interp(span, s), dd._interp([(0.0, 0.73), (0.3, 0.78), (0.6, 0.85), (0.85, 0.91), (1.0, 0.955)], s))  # noqa: E731
    te = lambda s: (dd._interp(span, s), dd._interp([(0.0, 0.905), (0.12, 0.935), (0.4, 0.958), (0.7, 0.968), (0.9, 0.966), (1.0, 0.955)], s))  # noqa: E731
    tm = lambda s: 0.05 - 0.025 * s  # noqa: E731
    return le, te, tm, lambda u, v: (Vector((u, v, zf)), Vector((0.0, 0.0, 1.0)))


def ell(p, c, r):
    """Inside-ness (0..1) of side-view point p=(y, rel_z) in an ellipse centre c, radii r."""
    d = math.sqrt(((p[0] - c[0]) / r[0]) ** 2 + ((p[1] - c[1]) / r[1]) ** 2)
    return 1.0 - nh.smoothstep(0.85, 1.05, d)


Y_EYE = -0.872       # eye 0.065 L behind the snout, just above the corner of the mouth
Y_GAPE = -0.862      # corner of the mouth


def lip_r(y):
    """Height of the mouth line (rel_z) along the head: nearly level from the snout tip back
    to the corner of the mouth, a little below the head's mid-line."""
    return -0.30 + 0.06 * nh.smoothstep(-1.0, Y_GAPE, y)


def eye_patch(y, r):
    t = (y + 0.795) / 0.088                       # -1 front .. 1 rear
    if abs(t) > 1.2:
        return 0.0
    rc = 0.17 + 0.06 * t                          # rises gently toward the rear
    hh = 0.20 * (1.0 - 0.45 * nh.smoothstep(-0.2, 1.0, t))    # blunt front, tapering rear
    d = math.sqrt(t * t + ((r - rc) / hh) ** 2)
    return 1.0 - nh.smoothstep(0.90, 1.03, d)


def body_color(p, n):
    y = p.y
    if dd.outside(p) > 0.012 or y > dd.Y_PED + 0.02:
        # fins black; the underside of the flukes white with a dark rim
        if y > dd.Y_PED and n.z < -0.3:
            rim = nh.smoothstep(0.20, 0.27, abs(p.x)) + nh.smoothstep(0.93, 0.955, y)
            return nh.lerp(nh.lerp(BLACK, WHITE, 0.85), BLACK, min(1.0, rim))
        return BLACK
    r = dd.rel_z(p)
    # white chin, throat and belly band, narrowing between the flippers
    belly = -0.55 + 0.15 * nh.smoothstep(-0.6, -0.3, y) - 0.2 * nh.smoothstep(0.35, 0.7, y)
    if y < -0.55:   # the whole lower jaw is white, right up to the lip line
        t = nh.smoothstep(-0.80, -0.87, y)
        belly = -0.33 * (1.0 - t) + (lip_r(y) - 0.03) * t
    k = 1.0 - nh.smoothstep(belly - 0.03, belly + 0.03, r)
    if -0.5 < y < -0.25:   # black between the flippers
        k *= nh.smoothstep(0.08, 0.25, abs(p.x) / max(dd.w(y), 1e-3)) * 0.2 + 0.8 * (r < -0.85)
    # white flank lobe: rises from the belly behind the flippers, its top edge climbing
    # rearward to a point that turns up behind the dorsal fin (~0.72 of the length)
    if -0.18 < y < 0.50:
        top = -0.62 + 0.55 * nh.smoothstep(-0.15, 0.30, y) + 0.12 * nh.smoothstep(0.30, 0.42, y)
        top -= 0.75 * nh.smoothstep(0.42, 0.49, y)
        lobe = (1.0 - nh.smoothstep(top - 0.04, top + 0.04, r)) * nh.smoothstep(-0.18, -0.10, y)
        k = max(k, lobe)
    # white eye patch (NOAA plate): a sharp-edged oval from just above-behind the eye (0.06 L)
    # back to 0.15 L, blunt in front, narrowing and turning up slightly at the rear
    k = max(k, eye_patch(y, r))
    col = nh.lerp(BLACK, WHITE, k)
    # thin black lip line from the snout tip back to the corner of the mouth under the eye
    if y < Y_GAPE + 0.01:
        lip = (1.0 - nh.smoothstep(0.035, 0.07, abs(r - lip_r(y)))) * nh.smoothstep(Y_GAPE + 0.01, Y_GAPE - 0.01, y)
        col = nh.lerp(col, BLACK, lip)
    if y < -0.975 and r > lip_r(y):   # upper jaw tip dark, lower jaw white to the lip
        col = nh.lerp(col, BLACK, nh.smoothstep(-0.975, -0.99, y))
    # grey saddle behind the dorsal fin: seen from above a chevron that wraps both sides of
    # the back from the fin's trailing edge and fades rearward, darker along the midline
    if -0.02 < y < 0.40:
        edge = 0.55 + 0.45 * nh.smoothstep(0.0, 0.32, y)          # lower edge rises rearward
        s = nh.smoothstep(edge - 0.12, edge + 0.06, r) * nh.smoothstep(-0.02, 0.08, y) \
            * (1.0 - nh.smoothstep(0.18, 0.38, y))
        s *= 0.55 + 0.45 * nh.smoothstep(0.03, 0.30, abs(p.x) / max(dd.w(y), 1e-3))
        col = nh.lerp(col, SADDLE, 0.8 * s)
    return nh.lerp(col, nh.lerp(col, BLACK, 0.3), 0.15 * max(0.0, noise.noise(p * 12.0)))


def refine(bm, fn, passes=2, thresh=0.2, region=lambda co: True):
    """Splits the edges that cross a colour boundary (vertex colours differ by more than
    thresh) so the black-and-white markings come out crisp instead of as zig-zags of
    decimated triangles. region(co) limits it to part of the body."""
    for _ in range(passes):
        bm.normal_update()
        col = {v: Vector(fn(v.co, v.normal)) for v in bm.verts}
        edges = [e for e in bm.edges
                 if (col[e.verts[0]] - col[e.verts[1]]).length > thresh
                 and region(e.verts[0].co) and region(e.verts[1].co)]
        if not edges:
            break
        bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=bm.faces)


def mouth_crease(bm, depth=0.0035, width=0.006):
    """A shallow groove along the mouth line, from the snout tip to the corner of the mouth."""
    bm.normal_update()
    for v in bm.verts:
        y = v.co.y
        if y > Y_GAPE + 0.02 or dd.outside(v.co) > 0.01:
            continue
        hz = dd.hb(y)
        d = abs(v.co.z - (dd.zc(y) + lip_r(y) * hz))
        f = (1.0 - nh.smoothstep(0.0, width, d)) * nh.smoothstep(Y_GAPE + 0.02, Y_GAPE - 0.005, y)
        if f > 0:
            v.co = v.co - v.normal * depth * f


def section(y, a):
    return dd.section(y, a, 2.0)   # elliptical cross-sections, not rounded squares


def build():
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)   # repainted after fusing
    parts.add(dd.loft(dd.Y_TIP, dd.Y_PED + 0.02, 110, 48, section), grey)
    fins = [dorsal()] + [f(sg) for sg in (-1, 1) for f in (fluke_half, flipper)]
    for spec in fins:   # only the fin roots go through the voxel fuse: a smooth fillet
        parts.add(fin_root(*spec), grey)
    fused = parts.fuse(voxel=VOXEL, smooth=6, smooth_factor=0.5, max_tris=MAX_TRIS - 9200)
    dd.skin_detail(fused)
    # crisp markings: split the triangles along every colour edge (three times on the face)
    refine(fused, body_color, passes=3, region=lambda co: co.y < -0.55)
    refine(fused, body_color, passes=1, region=lambda co: co.y >= -0.55)
    mouth_crease(fused)

    mb = nh.MeshBuilder()
    mb.add(fused, body_color)
    for spec in fins:   # the blades themselves stay crisp aerofoils (voxels would serrate them)
        mb.add(aero_fin(*spec), body_color)
    for sg in (-1, 1):   # small eyes set into the skin just above the corner of the mouth,
        y = Y_EYE         # under the front of the eye patch
        rz = lip_r(y) + 0.13
        a = math.asin(rz)
        p = dd.section(y, a, 2.0)
        mb.add(nh.ellipsoid((sg * (abs(p.x) - 0.003), y, p.z), (0.006, 0.011, 0.008), subdivisions=2), (0.02, 0.02, 0.025))
    y = -0.62   # blowhole
    mb.add(nh.ellipsoid((0, y, dd.zc(y) + dd.ht(y) - 0.002), (0.020, 0.007, 0.006), subdivisions=1), (0.05, 0.05, 0.06))
    obj = mb.to_object(NAME, roughness=0.3)
    if FEMALE:
        from mathutils import Matrix
        obj.data.transform(Matrix.Scale(FEMALE_SCALE, 4))   # about the body-centre pivot
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.05, 0.18, 0.24), views=((35, 25), (-90, 4), (30, 62)))
