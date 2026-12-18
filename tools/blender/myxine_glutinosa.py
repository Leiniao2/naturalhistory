"""
Procedural Atlantic hagfish (Myxine glutinosa) for the map (Swim style).

A jawless, eel-shaped scavenger of cold muddy sea floors, 40-60 cm long, that
burrows into carcasses and smothers attackers in litres of slime. A soft,
scaleless, round body with no paired fins, compressed toward a flat paddle of
a tail wrapped in a low finfold (along the rear of the back, round the tail
tip and forward under the belly to the cloaca). A blunt head with no visible
eyes (they lie buried under the skin), a single nostril at the very tip, a
slit-like mouth just beneath it and three pairs of short fleshy barbels
round the two. A row of small pale slime pores runs along each lower flank
from behind the head to the tail, with the single gill opening in front of
them. Pinkish grey-brown, paler and pinker below.

The body is a lofted shell fused into one seamless surface
(nh_model.MeshBuilder.fuse), given loose-skin wrinkles, a mouth slit and the pores,
then repainted procedurally. The finfold, barbels and nostril are crisp separate
shells. The body is left straight along -Y, like electrophorus_electricus.py: on the
map the shader (MapFeatureFlap.cginc, ApplyUndulate) swims it with a travelling wave.

Usage:
  blender --background --python tools/blender/myxine_glutinosa.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MyxineGlutinosa.fbx
Pivot at the body centre, faces -Y, back up (+Z). About 2 units long.
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

VOXEL = 0.0105

# linear values: the old ones (0.56-0.88) rendered as pale pink; live hagfish are
# reddish grey-brown, pinker below
BACK = (0.28, 0.15, 0.12)        # pinkish grey-brown back
FLANK = (0.38, 0.22, 0.18)
BELLY = (0.52, 0.33, 0.29)       # pinker underside
PORE = (0.72, 0.62, 0.55)
PORE_DOT = (0.25, 0.15, 0.14)
MOUTH = (0.20, 0.08, 0.08)
BARBEL = (0.50, 0.31, 0.27)
FOLD = (0.34, 0.20, 0.17)
FOLD_EDGE = (0.52, 0.36, 0.31)

Y_TIP, Y_END = -1.0, 1.0
Y_MOUTH = -0.968        # the mouth slit, on the underside just behind the snout tip
Y_GILL = -0.60          # single external gill opening
Y_PORE0, Y_PORE1 = -0.74, 0.86
N_PORES = 78
Y_FOLD_TOP = 0.36       # dorsal finfold starts here
Y_FOLD_BOT = 0.56       # ventral finfold ends at the cloaca


def _interp(table, y):
    """Smoothstep-blended piecewise interpolation through (y, value) points."""
    if y <= table[0][0]:
        return table[0][1]
    for (y0, v0), (y1, v1) in zip(table, table[1:]):
        if y <= y1:
            t = (y - y0) / (y1 - y0)
            t = t * t * (3 - 2 * t)
            return v0 + (v1 - v0) * t
    return table[-1][1]


HALF_W = [(-1.0, 0.014), (-0.985, 0.032), (-0.955, 0.043), (-0.90, 0.048), (-0.70, 0.051), (-0.30, 0.052),
          (0.10, 0.050), (0.40, 0.043), (0.60, 0.032), (0.78, 0.022), (0.90, 0.014), (0.97, 0.008), (1.0, 0.003)]
HALF_TOP = [(-1.0, 0.012), (-0.985, 0.028), (-0.955, 0.038), (-0.90, 0.045), (-0.70, 0.050), (-0.30, 0.054),
            (0.10, 0.055), (0.40, 0.055), (0.60, 0.053), (0.78, 0.048), (0.90, 0.038), (0.97, 0.022), (1.0, 0.004)]
HALF_BOT = [(-1.0, 0.012), (-0.985, 0.026), (-0.955, 0.038), (-0.90, 0.046), (-0.70, 0.053), (-0.30, 0.058),
            (0.10, 0.059), (0.40, 0.057), (0.60, 0.053), (0.78, 0.047), (0.90, 0.036), (0.97, 0.020), (1.0, 0.004)]
CENTER_Z = [(-1.0, 0.004), (-0.9, 0.0), (1.0, 0.0)]


def w(y): return _interp(HALF_W, y)
def ht(y): return _interp(HALF_TOP, y)
def hb(y): return _interp(HALF_BOT, y)
def zc(y): return _interp(CENTER_Z, y)


def section(y, a):
    """Round cross-section, a little squarer on the blunt head."""
    n = 2.0 + 0.5 * (1.0 - nh.smoothstep(-0.97, -0.85, y))
    c, s = math.cos(a), math.sin(a)
    x = w(y) * math.copysign(abs(c) ** (2.0 / n), c)
    z = zc(y) + (ht(y) if s >= 0 else hb(y)) * math.copysign(abs(s) ** (2.0 / n), s)
    return Vector((x, y, z))


def loft(y0, y1, ny, na):
    bm = bmesh.new()
    ys = [y0 + (y1 - y0) * (0.5 - 0.5 * math.cos(i / (ny - 1) * math.pi)) for i in range(ny)]
    rings = []
    for i, y in enumerate(ys):
        if i in (0, ny - 1):
            p = sum((section(y, k / na * math.tau) for k in range(na)), Vector()) / na
            rings.append([bm.verts.new(p)])
        else:
            rings.append([bm.verts.new(section(y, k / na * math.tau)) for k in range(na)])
    for a, b in zip(rings, rings[1:]):
        for k in range(na):
            j = (k + 1) % na
            if len(a) == 1:
                bm.faces.new([a[0], b[j], b[k]])
            elif len(b) == 1:
                bm.faces.new([a[k], a[j], b[0]])
            else:
                bm.faces.new([a[k], a[j], b[j], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# ---------------------------------------------------------------- surface detail

PORE_ANGLE = math.radians(-38)   # the pore rows sit low on the flanks


def pore_points():
    """(position, radius) of each slime pore, both sides, evenly spaced along the flank."""
    pts = []
    for i in range(N_PORES):
        y = Y_PORE0 + (Y_PORE1 - Y_PORE0) * i / (N_PORES - 1)
        for side in (1, -1):
            a = PORE_ANGLE if side > 0 else math.pi - PORE_ANGLE
            pts.append((section(y, a), 0.0058, i))
    # the single gill opening each side, a little bigger and in front of the pore row
    for side in (1, -1):
        a = math.radians(-30) if side > 0 else math.pi + math.radians(30)
        pts.append((section(Y_GILL, a), 0.0075, -1))
    return pts


PORES = []


def pore_amount(p):
    """0..1: inside a pore (1 at the centre)."""
    if p.y < Y_GILL - 0.03 or p.z > zc(p.y):
        return 0.0
    dy = (Y_PORE1 - Y_PORE0) / (N_PORES - 1)
    i = round((p.y - Y_PORE0) / dy)
    best = 0.0
    for c, r, k in PORES:
        if k == -1 or abs(k - i) <= 1:
            d = (p - c).length
            if d < r * 2.0:
                best = max(best, 1.0 - nh.smoothstep(r * 0.4, r * 1.3, d))
    return best


def mouth_amount(p):
    """The transverse mouth slit on the underside of the snout."""
    if p.y > Y_MOUTH + 0.02 or p.z > zc(p.y) - hb(p.y) * 0.3:
        return 0.0
    d = abs(p.y - Y_MOUTH)
    across = abs(p.x) / max(w(p.y), 1e-3)
    return (1.0 - nh.smoothstep(0.003, 0.008, d)) * (1.0 - nh.smoothstep(0.55, 0.8, across))


def skin_detail(bm):
    bm.normal_update()
    for v in bm.verts:
        p = v.co
        d = noise.noise(p * 60.0) * 0.0005 + noise.noise(p * 14.0 + Vector((4, 1, 7))) * 0.0012
        # loose skin: soft oblique wrinkles across the body
        wr = math.sin(p.y * 95.0 + p.z * 60.0 + noise.noise(p * 5.0) * 9.0)
        d += 0.0005 * wr * (0.5 + 0.5 * noise.noise(p * 9.0 + Vector((7, 3, 1)))) * nh.smoothstep(-0.9, -0.8, p.y)
        d -= mouth_amount(p) * 0.006
        d -= pore_amount(p) * 0.0018
        v.co = p + v.normal * d


def body_color(p, n):
    y = max(min(p.y, Y_END), Y_TIP)
    rel = (p.z - zc(y)) / max(ht(y) if p.z >= zc(y) else hb(y), 1e-3)   # -1 belly .. 1 back
    col = nh.lerp(BELLY, FLANK, nh.smoothstep(-0.75, -0.1, rel))
    col = nh.lerp(col, BACK, nh.smoothstep(0.0, 0.85, rel))
    mott = noise.noise(p * 11.0 + Vector((1, 2, 3))) * 0.5 + 0.5
    col = nh.lerp(col, (col[0] * 0.86, col[1] * 0.84, col[2] * 0.84), mott * 0.4)
    # pinker, paler snout round the barbels
    col = nh.lerp(col, BELLY, 0.5 * (1.0 - nh.smoothstep(-0.99, -0.93, y)))
    pa = pore_amount(p)
    col = nh.lerp(col, PORE, nh.smoothstep(0.0, 0.2, pa) * 0.95)
    col = nh.lerp(col, PORE_DOT, nh.smoothstep(0.75, 0.95, pa) * 0.7)
    return nh.lerp(col, MOUTH, mouth_amount(p))


# ---------------------------------------------------------------- finfold, barbels, nostril

def _fold_outline():
    """Outer edge of the finfold, from the front of the dorsal fold round the tail tip to the
    cloaca, with the axis point each edge point hangs from."""
    pts = []
    for i in range(70):   # along the back
        y = Y_FOLD_TOP + (0.94 - Y_FOLD_TOP) * i / 69
        h = 0.020 * nh.smoothstep(Y_FOLD_TOP, Y_FOLD_TOP + 0.18, y) + 0.006 * nh.smoothstep(0.8, 0.94, y) + 0.001
        pts.append((Vector((0, y, zc(y) + ht(y) + h)), Vector((0, y, zc(y)))))
    c = Vector((0, 0.94, zc(0.94)))
    for i in range(1, 24):   # round the paddle of the tail
        a = math.pi * 0.5 - math.pi * i / 24
        r_up, r_dn = ht(0.94) + 0.026, hb(0.94) + 0.028
        rz = r_up if math.sin(a) >= 0 else r_dn
        pts.append((c + Vector((0, math.cos(a) * 0.10, math.sin(a) * rz)), c))
    for i in range(55):   # back under the belly to the cloaca
        y = 0.94 - (0.94 - Y_FOLD_BOT) * i / 54
        h = 0.022 * nh.smoothstep(Y_FOLD_BOT, Y_FOLD_BOT + 0.12, y) + 0.006 * nh.smoothstep(0.8, 0.94, y) + 0.001
        pts.append((Vector((0, y, zc(y) - hb(y) - h)), Vector((0, y, zc(y)))))
    return pts


def finfold():
    """The low fleshy finfold as a ribbon: rooted inside the body, thin at the free edge."""
    bm = bmesh.new()
    nv = 5
    rows_l, rows_r = [], []
    for outer, axis in _fold_outline():
        ring_l, ring_r = [], []
        for k in range(nv):
            v = k / (nv - 1)
            p = axis.lerp(outer, 0.45 + 0.55 * v)
            tk = 0.0055 * (1.0 - 0.6 * v)
            ring_l.append(bm.verts.new(p + Vector((-tk, 0, 0))))
            ring_r.append(bm.verts.new(p + Vector((tk, 0, 0))))
        rows_l.append(ring_l)
        rows_r.append(ring_r)
    for i in range(len(rows_l) - 1):
        for k in range(nv - 1):
            bm.faces.new([rows_l[i][k], rows_l[i + 1][k], rows_l[i + 1][k + 1], rows_l[i][k + 1]])
            bm.faces.new([rows_r[i][k], rows_r[i][k + 1], rows_r[i + 1][k + 1], rows_r[i + 1][k]])
        bm.faces.new([rows_l[i][-1], rows_l[i + 1][-1], rows_r[i + 1][-1], rows_r[i][-1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def fold_color(co, n):
    y = max(min(co.y, Y_END), Y_TIP)
    r = math.hypot(co.y - min(co.y, 0.94), co.z - zc(y))
    body_r = ht(min(y, 0.94)) if co.z >= zc(y) else hb(min(y, 0.94))
    edge = nh.smoothstep(body_r + 0.006, body_r + 0.02, r) if co.y < 0.94 else nh.smoothstep(0.07, 0.10, r)
    return nh.lerp(FOLD, FOLD_EDGE, edge * 0.8)


def barbels(mb):
    """Three pairs of short fleshy barbels: two round the nostril at the tip, one by the mouth."""
    specs = [  # (angle round the snout, y on the head, direction (x, y, z), length, radius)
        (math.radians(35), -0.992, (0.55, -0.75, 0.25), 0.042, 0.0065),
        (math.radians(-10), -0.990, (0.70, -0.65, -0.20), 0.046, 0.0065),
        (math.radians(-55), Y_MOUTH - 0.004, (0.65, -0.45, -0.55), 0.036, 0.0060),
    ]
    for a, y, d, length, r in specs:
        for sx in (1, -1):
            ang = a if sx > 0 else math.pi - a
            root = section(y, ang)
            dv = Vector((d[0] * sx, d[1], d[2])).normalized()
            pts = [root - dv * 0.006]
            for k in range(1, 6):
                t = k / 5
                bend = Vector((0, 0.010, -0.008)) * t * t   # curl back and down a little
                pts.append(root + dv * length * t + bend)
            radii = [r * (1.0 - 0.55 * k / 5) for k in range(6)]
            radii[-1] = r * 0.3
            mb.add(nh.tube(pts, radii, sides=8), BARBEL)
            mb.add(nh.ellipsoid(tuple(pts[-1]), (r * 0.35,) * 3, subdivisions=1), BARBEL)
    # the single median nostril at the very tip of the snout
    mb.add(nh.ellipsoid((0.0, -1.0, zc(-1.0) + 0.006), (0.009, 0.006, 0.007), subdivisions=2), (0.68, 0.50, 0.48))
    mb.add(nh.ellipsoid((0.0, -1.004, zc(-1.0) + 0.006), (0.005, 0.004, 0.004), subdivisions=2), MOUTH)


def build():
    global PORES
    PORES = pore_points()
    parts = nh.MeshBuilder()
    parts.add(loft(Y_TIP, Y_END, 240, 44), (0.5, 0.5, 0.5))
    fused = parts.fuse(voxel=VOXEL, smooth=5, smooth_factor=0.5)
    skin_detail(fused)

    mb = nh.MeshBuilder()
    mb.add(fused, color=body_color)
    mb.add(finfold(), color=fold_color)
    barbels(mb)
    return mb.to_object("MyxineGlutinosa", roughness=0.35)


if __name__ == "__main__":
    nh.run(build, "MyxineGlutinosa", background=(0.10, 0.12, 0.12),
           views=((35, 25), (-90, 8), (-30, -20), (0, 90), (150, 35)))
