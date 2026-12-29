"""
Procedural grey whale (Eschrichtius robustus) for the map (Swim style).

A long, fairly slender baleen whale with a narrow, gently arched head that is
short compared with a right whale's and triangular seen from above, a slightly
arched mouth line, two short throat grooves on each side under the chin and a
V-shaped double blowhole. There is no dorsal fin: a low hump two-thirds of the
way back is followed by a row of small "knuckles" running down the ridge of the
tail stock. Short, paddle-shaped, pointed flippers and broad flukes with
pointed tips, a convex S-curved trailing edge and a deep median notch.

The body, hump, knuckles, flippers and flukes are lofted sections, ridge bumps
and fin slabs fused into one seamless surface (nh_model.MeshBuilder.fuse),
given raised barnacle clusters, throat-groove creases and a mouth-line groove,
then repainted analytically: mottled slate grey heavily dappled with pale
blotches, ring-shaped barnacle scars and cream barnacle clusters with orange
whale lice, densest on the head, around the blowhole and along the back.
Crisp eyes and the blowhole slits are added on top.

Usage:
  blender --background --python tools/blender/eschrichtius_robustus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GreyWhale.fbx
Pivot at the body centre, faces -Y, back up (+Z). About 2 units long.
"""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector, Matrix, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import delphinus_delphis as dd  # noqa: E402  (PCHIP interpolation, loft, fin slab, curve helpers)

VOXEL = 0.0165
MAX_TRIS = None   # an even voxel grid keeps the small scars and barnacles readable

SLATE = (0.37, 0.39, 0.41)        # mottled slate grey
SLATE_DARK = (0.24, 0.26, 0.28)
SLATE_PALE = (0.64, 0.66, 0.67)   # pale dappling
SCAR = (0.86, 0.87, 0.86)         # white barnacle / lice scars
BARNACLE = (0.80, 0.78, 0.72)     # cream barnacle clusters
LICE = (0.80, 0.52, 0.30)         # orange whale lice (cyamids) around the barnacles
GROOVE = (0.17, 0.18, 0.21)
MOUTH = (0.12, 0.12, 0.14)
EYE = (0.03, 0.03, 0.035)
BLOW = (0.06, 0.06, 0.07)

Y_TIP, Y_PED = -1.0, 0.80     # snout tip, end of the tail stock
Y_CORNER = -0.70              # mouth corner (eye just above and behind)
Y_HUMP = 0.20
KNUCKLES = 9                  # row of knuckles from behind the hump to the flukes


# ---------------------------------------------------------------- body profile

HALF_W = [(-1.0, 0.016), (-0.975, 0.040), (-0.92, 0.060), (-0.84, 0.084), (-0.74, 0.112),
          (-0.64, 0.145), (-0.50, 0.166), (-0.30, 0.178), (-0.08, 0.175), (0.12, 0.156),
          (0.32, 0.118), (0.50, 0.072), (0.64, 0.040), (0.74, 0.028), (0.80, 0.026)]
# depth ~0.15 of total length (NOAA side plate: 127 px deep / 840 px snout-fluke tip)
HALF_H_TOP = [(-1.0, 0.012), (-0.975, 0.030), (-0.92, 0.047), (-0.84, 0.064), (-0.74, 0.080),
              (-0.66, 0.097), (-0.54, 0.122), (-0.34, 0.142), (-0.10, 0.146), (0.12, 0.139),
              (0.32, 0.122), (0.50, 0.098), (0.64, 0.076), (0.74, 0.058), (0.80, 0.038)]
HALF_H_BOT = [(-1.0, 0.014), (-0.975, 0.035), (-0.92, 0.058), (-0.84, 0.082), (-0.74, 0.101),
              (-0.62, 0.125), (-0.45, 0.146), (-0.22, 0.155), (0.02, 0.148), (0.20, 0.129),
              (0.38, 0.099), (0.54, 0.072), (0.66, 0.055), (0.74, 0.042), (0.80, 0.032)]
# the head's top line runs almost straight on from the back to a high, blunt snout tip, while
# the chin and throat slope up to it from below (NOAA plate, spyhop photos)
CENTER_Z = [(-1.0, 0.060), (-0.975, 0.053), (-0.92, 0.046), (-0.84, 0.036), (-0.74, 0.024),
            (-0.66, 0.012), (-0.54, -0.003), (-0.3, 0.0), (0.5, 0.0), (0.8, 0.008)]


def w(y): return dd._interp(HALF_W, y)
def ht(y): return dd._interp(HALF_H_TOP, y)
def hb(y): return dd._interp(HALF_H_BOT, y)
def zc(y): return dd._interp(CENTER_Z, y)


def knuckle_ys():
    y0, y1 = Y_HUMP + 0.13, 0.71
    return [y0 + (y1 - y0) * i / (KNUCKLES - 1) for i in range(KNUCKLES)]


def ridge(y):
    """Extra height on the dorsal midline: the low hump and the ridge along the tail stock."""
    r = 0.050 * math.exp(-((y - Y_HUMP) / 0.075) ** 2)
    r += 0.012 * nh.smoothstep(Y_HUMP, Y_HUMP + 0.15, y) * (1.0 - nh.smoothstep(0.70, 0.80, y))
    return r


def keel(y):
    """Low ventral keel along the underside of the tail stock."""
    return 0.012 * nh.smoothstep(0.38, 0.55, y) * (1.0 - nh.smoothstep(0.70, 0.80, y))


# face: share of the head depth (from the top) at which the mouth line runs. NOAA plate and
# spyhop photos: low near the blunt tip (thin lower lip, deep rostrum), arching up to ~0.40
# along the jaw, then dropping to the corner just below the eye.
MOUTH_F = [(-1.0, 0.70), (-0.97, 0.58), (-0.92, 0.47), (-0.84, 0.41), (-0.77, 0.44), (-0.72, 0.51), (-0.70, 0.58)]
ROSTRUM_NARROW = 0.42   # the rostrum is a narrow ridge above the broader lower jaws (front view)
LIP_FLARE = 0.13        # the lower-jaw lip bulges out past the rostrum just below the mouth line


def head_w(y):
    """1 over the head, fading out behind the mouth corner."""
    return 1.0 - nh.smoothstep(Y_CORNER - 0.02, Y_CORNER + 0.16, y)


def section(y, a, n=2.2):
    """Superellipse cross-section point at angle a (0 = +x, pi/2 = up), with a sharp
    dorsal ridge (hump, tail-stock ridge) and a ventral keel on the narrowing tail stock.
    On the head the upper half narrows into the rostrum ridge and the lower-jaw lip flares
    out just below the mouth line, so the head reads as a narrow arch from the front."""
    c, s = math.cos(a), math.sin(a)
    x = w(y) * math.copysign(abs(c) ** (2.0 / n), c)
    hz = ht(y) if s >= 0 else hb(y)
    z = zc(y) + hz * math.copysign(abs(s) ** (2.0 / n), s)
    hw = head_w(y)
    if hw > 0.0:
        top, bot = zc(y) + ht(y), zc(y) - hb(y)
        f = (top - z) / max(top - bot, 1e-4)              # 0 at the crown, 1 at the throat
        fm = dd._interp(MOUTH_F, max(y, -1.0)) if y < Y_CORNER + 0.02 else 0.52
        up = max(0.0, 1.0 - f / max(fm, 1e-3))             # 1 at the crown .. 0 at the mouth line
        x *= 1.0 - hw * ROSTRUM_NARROW * up ** 1.3
        d = (f - fm) / 0.16                                # just below the mouth line
        if d > 0.0:
            x *= 1.0 + hw * LIP_FLARE * d * math.exp(1.0 - d)
    if s > 0:
        z += ridge(y) * s ** 8
    else:
        z -= keel(y) * (-s) ** 8
    return Vector((x, y, z))


# ---------------------------------------------------------------- fins

def knuckles():
    """The row of knuckles on the dorsal ridge: small bumps, shrinking toward the flukes."""
    out = []
    for i, ky in enumerate(knuckle_ys()):
        k = 1.0 - 0.45 * i / (KNUCKLES - 1)
        top = zc(ky) + ht(ky) + ridge(ky)
        out.append(nh.ellipsoid((0.0, ky, top - 0.002), (0.019 * k, 0.021 * k, 0.027 * k), subdivisions=2))
    return out


def flukes():
    """Broad flukes: pointed tips, convex S-curved trailing edge, deep median notch."""
    # tips swept back and pointed (NOAA plate, fluke-up photos); convex trailing edge into the notch
    half = [(0.0, 0.74), (0.05, 0.775)] + dd.curve((0.05, 0.775), (0.25, 0.985), -0.14, 10) \
        + dd.curve((0.25, 0.985), (0.11, 0.965), -0.10, 6) + dd.curve((0.11, 0.965), (0.025, 0.925), -0.05, 5) \
        + [(0.025, 0.925), (0.0, 0.905)]
    pts = half + [(-x, y) for x, y in reversed(half[1:-1])]
    th = [0.06 - 0.034 * min(1.0, abs(x) / 0.25) for x, _y in pts]
    return dd.fin_slab(pts, th, lambda u, v: (Vector((u, v, zc(Y_PED))), Vector((0.0, 0.0, 1.0))))


def flipper(sign):
    """Short, paddle-shaped, pointed flipper set low on the flank behind the head."""
    droop, sweep = math.radians(34), 0.75
    def frame(u, v):
        x = sign * (w(u) * 0.80 + v * math.cos(droop))
        z = zc(u) - hb(u) * 0.50 - v * math.sin(droop)
        return Vector((x, u + v * sweep, z)), Vector((sign * math.sin(droop), 0.0, math.cos(droop)))
    a, b = (-0.60, 0.0), (-0.49, 0.0)
    tip = (-0.565, 0.24)
    pts = [a] + dd.curve(a, tip, 0.16, 8) + dd.curve(tip, b, 0.20, 8) + [b]
    th = [0.055 - 0.03 * min(1.0, v / 0.24) for _u, v in pts]
    return dd.fin_slab(pts, th, frame)


# ---------------------------------------------------------------- surface pattern

def rel_z(p):
    """-1 (belly) .. 1 (back) across the flank at the point's y."""
    y = max(min(p.y, Y_PED), Y_TIP)
    d = p.z - zc(y)
    return d / max(ht(y) if d >= 0 else hb(y), 1e-3)


def outside(p):
    """How far a point sits outside the body envelope (0 on the body), to find the fins."""
    y = max(min(p.y, Y_PED), Y_TIP)
    hz = ht(y) if p.z >= zc(y) else hb(y)
    r = math.sqrt((p.x / max(w(y), 1e-3)) ** 2 + ((p.z - zc(y)) / max(hz, 1e-3)) ** 2)
    return max(0.0, r - 1.0) * min(w(y), hz)


def mouth_z(y):
    """Arched mouth line from the snout tip back to the corner (MOUTH_F)."""
    y = max(min(y, Y_CORNER), Y_TIP)
    top, bot = zc(y) + ht(y), zc(y) - hb(y)
    return top - dd._interp(MOUTH_F, y) * (top - bot)


def mouth_amount(p):
    y = p.y
    if not Y_TIP < y < Y_CORNER + 0.01:
        return 0.0
    d = abs(p.z - mouth_z(y))
    fade = 1.0 - nh.smoothstep(Y_CORNER - 0.01, Y_CORNER + 0.01, y)
    fade *= nh.smoothstep(Y_TIP, Y_TIP + 0.02, y)
    return (1.0 - nh.smoothstep(0.002, 0.009, d)) * fade


GROOVES = [(-0.042, -0.86, -0.74), (-0.088, -0.84, -0.735), (0.042, -0.86, -0.74), (0.088, -0.84, -0.735)]


def groove_amount(p):
    """Two short throat grooves on each side of the chin."""
    if p.z > zc(p.y) - hb(p.y) * 0.55:
        return 0.0
    best = 0.0
    for gx, y0, y1 in GROOVES:
        if not y0 < p.y < y1:
            continue
        ends = nh.smoothstep(y0, y0 + 0.02, p.y) * (1.0 - nh.smoothstep(y1 - 0.02, y1, p.y))
        cx = gx * (0.85 + 0.15 * (p.y - y0) / (y1 - y0))
        best = max(best, (1.0 - nh.smoothstep(0.003, 0.009, abs(p.x - cx))) * ends)
    return best


def _cells(p, freq, seed):
    """Distance (in cell units) to the nearest Voronoi feature, plus a per-cell random value."""
    q = p * freq + Vector(seed)
    d, pts = noise.voronoi(q)
    rnd = noise.noise(pts[0] * 3.7 + Vector((1.3, 2.9, 0.4))) * 0.5 + 0.5
    return d[0], rnd


def barnacle_density(p):
    """Where barnacle clusters are thickest: top and sides of the head, around the blowhole,
    the hump and the back, scattered elsewhere (the belly stays fairly clean)."""
    y, r = p.y, rel_z(p)
    head = 1.0 - nh.smoothstep(-0.60, -0.48, y)
    back = nh.smoothstep(-0.1, 0.4, r) * (1.0 - nh.smoothstep(0.55, 0.72, y))
    hump = math.exp(-((y - Y_HUMP) / 0.15) ** 2) * nh.smoothstep(0.0, 0.5, r)
    blob = noise.noise(p * 3.0 + Vector((5.0, 1.0, 3.0))) * 0.5 + 0.5
    d = 0.08 + 0.75 * head * nh.smoothstep(-0.1, 0.6, r) + 0.45 * back + 0.35 * hump
    return min(1.0, d * (0.45 + 0.9 * blob))


def barnacle_amount(p):
    """0..1 inside a barnacle cluster: irregular crusty blobs (fractal noise) plus a few
    small isolated barnacles (Voronoi cells), thresholded by barnacle_density()."""
    if outside(p) > 0.02:   # flipper leading edges carry a few, flukes hardly any
        dens = 0.3 if p.y < 0.0 else 0.0
    else:
        dens = barnacle_density(p)
    if p.y < Y_CORNER + 0.03:   # the lips stay clear, so the mouth line reads unbroken
        dens *= nh.smoothstep(0.012, 0.035, abs(p.z - mouth_z(p.y)))
    if dens <= 0.0:
        return 0.0
    m = noise.fractal(p * 14.0 + Vector((2.0, 5.0, 9.0)), 0.6, 2.2, 3)
    thr = 0.92 - 0.75 * dens
    blob = nh.smoothstep(thr - 0.12, thr + 0.10, m) * 0.85
    dist, rnd = _cells(p, 18.0, (0.0, 0.0, 0.0))
    single = 0.0
    if rnd < dens * 0.5:
        single = 1.0 - nh.smoothstep(0.17, 0.25, dist + noise.noise(p * 70.0) * 0.06)
    return max(blob, single)


def body_color(p, n):
    y = p.y
    fin = outside(p) > 0.012 or y > Y_PED + 0.02
    r = rel_z(p)

    # mottled slate: darker on the back, a little paler below, large soft blotches
    col = nh.lerp(SLATE, SLATE_DARK, nh.smoothstep(0.1, 0.9, r) * 0.6)
    col = nh.lerp(col, (0.38, 0.40, 0.42), nh.smoothstep(-0.3, -0.9, r) * 0.6)
    big = noise.noise(p * 5.0 + Vector((2.0, 7.0, 1.0)))
    col = nh.lerp(col, SLATE_DARK, nh.smoothstep(0.1, 0.5, big) * 0.5)
    # dense pale dappling (old healed scars), all over the body
    mid = noise.noise(p * 16.0 + Vector((9.0, 3.0, 4.0)))
    col = nh.lerp(col, SLATE_PALE, nh.smoothstep(0.25, 0.45, mid) * 0.75)
    d, rnd = _cells(p, 15.0, (11.0, 4.0, 8.0))
    if rnd > 0.40:
        sz = 0.16 + 0.22 * (rnd - 0.40) / 0.60
        d += noise.noise(p * 45.0) * 0.08
        col = nh.lerp(col, nh.lerp(SLATE_PALE, SCAR, (rnd - 0.40) / 0.60), (1.0 - nh.smoothstep(sz - 0.10, sz + 0.02, d)) * 0.95)
    # ring-shaped scars where barnacles fell off (pale ring, grey centre)
    d, rnd = _cells(p, 11.0, (3.0, 13.0, 6.0))
    if rnd > 0.72:
        ring = 1.0 - nh.smoothstep(0.03, 0.10, abs(d + noise.noise(p * 40.0) * 0.05 - 0.22))
        col = nh.lerp(col, SCAR, ring * 0.7)
    if fin:
        col = nh.lerp(col, SLATE_DARK, 0.3)

    # barnacle clusters: cream crust with orange whale lice in and around it
    b = barnacle_amount(p)
    if b > 0.0:
        lice = noise.noise(p * 95.0 + Vector((4.0, 4.0, 4.0)))
        crust = nh.lerp(BARNACLE, LICE, nh.smoothstep(0.40, 0.60, lice) * 0.6)
        grain = noise.noise(p * 160.0) * 0.08
        crust = tuple(max(0.0, c - grain) for c in crust)
        col = nh.lerp(col, crust, b)

    # dark lids around the small eye
    if abs(p.y - EYE_Y) < 0.04 and abs(p.z - EYE_Z) < 0.04:
        de = math.hypot((p.y - EYE_Y) / 1.3, p.z - EYE_Z)
        col = nh.lerp(col, SLATE_DARK, (1.0 - nh.smoothstep(0.008, 0.017, de)) * 0.8)

    # mouth line, throat grooves
    col = nh.lerp(col, MOUTH, mouth_amount(p) * 0.8)
    col = nh.lerp(col, GROOVE, groove_amount(p) * 0.8)
    return col


def skin_detail(bm):
    """Raised barnacle clusters, throat-groove creases, the mouth-line groove and a faint ripple."""
    bm.normal_update()
    for v in bm.verts:
        p = v.co
        d = noise.noise(p * 30.0) * 0.0008
        d += barnacle_amount(p) * (0.006 + noise.noise(p * 120.0) * 0.002)
        d -= groove_amount(p) * 0.006
        d -= mouth_amount(p) * 0.009
        v.co = p + v.normal * d


# ---------------------------------------------------------------- build

EYE_Y = Y_CORNER + 0.016
EYE_Z = None   # set below, once mouth_z is defined


def surface_x(y, z):
    """Half-width of the body surface at height z of section y."""
    best = None
    for i in range(181):
        a = -math.pi / 2 + math.pi * i / 180
        q = section(y, a)
        if best is None or abs(q.z - z) < abs(best.z - z):
            best = q
    return abs(best.x)


def refine_face(bm):
    """Halves the voxel spacing around the mouth line and the eye, so the lip groove and the
    eye mound are crisp in close-up instead of a dashed smear."""
    import bmesh
    def near(v):
        p = v.co
        return Y_TIP - 0.01 < p.y < Y_CORNER + 0.06 and abs(p.z - mouth_z(p.y)) < 0.032
    edges = [e for e in bm.edges if near(e.verts[0]) and near(e.verts[1])]
    bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    def lip(v):   # a second, narrower pass right on the lips
        p = v.co
        return Y_TIP < p.y < Y_CORNER + 0.03 and abs(p.z - mouth_z(p.y)) < 0.014
    edges = [e for e in bm.edges if lip(e.verts[0]) and lip(e.verts[1])]
    bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    face_vs = [v for v in bm.verts if near(v)]
    for _ in range(3):   # relax the new vertices so the groove runs smooth, not toothed
        bmesh.ops.smooth_vert(bm, verts=face_vs, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)



def blowhole(sign):
    """One of the paired blowhole slits; together they form a V on top of the head."""
    y = -0.645
    bm = nh.ellipsoid((0, 0, 0), (0.0045, 0.022, 0.005), subdivisions=2)
    nh.transform(bm, Matrix.Rotation(sign * math.radians(-18), 4, "Z"))
    nh.transform(bm, Matrix.Translation(Vector((sign * 0.012, y, zc(y) + ht(y) - 0.001))))
    return bm


EYE_Z = mouth_z(Y_CORNER) + 0.011


def build():
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)   # repainted after fusing
    parts.add(dd.loft(Y_TIP, Y_PED + 0.02, 150, 44, section), grey)
    parts.add(flukes(), grey)
    for kn in knuckles():
        parts.add(kn, grey)
    for sg in (-1, 1):
        parts.add(flipper(sg), grey)
        # the eye sits in a low mound just behind and above the mouth corner
        parts.add(nh.ellipsoid((sg * (surface_x(EYE_Y, EYE_Z) - 0.006), EYE_Y + 0.004, EYE_Z),
                               (0.016, 0.030, 0.019), subdivisions=2), grey)
    fused = parts.fuse(voxel=VOXEL, smooth=5, smooth_factor=0.5, max_tris=MAX_TRIS)
    refine_face(fused)
    skin_detail(fused)

    mb = nh.MeshBuilder()
    mb.add(fused, body_color)
    for sg in (-1, 1):
        y, z = EYE_Y, EYE_Z
        mb.add(nh.ellipsoid((sg * (surface_x(y, z) + 0.004), y, z), (0.0045, 0.0085, 0.005), subdivisions=2), EYE)
        mb.add(blowhole(sg), BLOW)

    return mb.to_object("GreyWhale", roughness=0.55)


def closeup(path, cam_loc, target, lens=55):
    scene = bpy.context.scene
    cam = scene.camera
    cam.data.lens = lens
    cam.location = Vector(cam_loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--views" in argv or "--quality" in argv:   # named views / quality export (model-iterate skill)
        kw = dict(background=(0.05, 0.18, 0.24))
        if "--face" in argv:   # head close-up (front, side) for comparing with face photos
            kw["focus"] = (Vector((0.0, -0.78, -0.02)), 0.24)
        nh.run(build, "GreyWhale", **kw)
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = build()
    nh.export_fbx(obj, "GreyWhale")
    if "--render" in argv:
        out = Path(argv[argv.index("--render") + 1])
        nh.render_preview(obj, out, background=(0.05, 0.18, 0.24),
                          views=((35, 25), (-90, 4), (90, 4), (30, 62), (180, -40)))
        closeup(out.with_name(f"{out.stem}_head.png"), (0.75, -1.75, 0.25), (0.0, -0.78, -0.02), lens=50)
        closeup(out.with_name(f"{out.stem}_throat.png"), (0.55, -1.55, -0.75), (0.0, -0.80, -0.10), lens=50)
        closeup(out.with_name(f"{out.stem}_back.png"), (1.3, 0.35, 0.45), (0.0, 0.42, 0.10), lens=50)


if __name__ == "__main__":
    main()
