"""
Procedural humpback whale (Megaptera novaeangliae, Pleistocene to today, all oceans)
for map colonies.

A robust rorqual about 14 m long and 30-40 tonnes, famous for its long, complex
songs, its breaches and the bubble nets it blows to corral herring and krill.
A stout body, deepest round the flippers, a broad flat head studded with knobs
(tubercles, each holding a sensory hair) along the top of the snout and the
lower jaw, a cluster of them on the chin, a dozen-odd broad throat grooves
running back to the navel, a small dorsal fin set on a low hump two-thirds of
the way back, enormous wing-like pectoral flippers (nearly a third of the body
length) with knobbly leading edges, and broad flukes with a scalloped trailing
edge. Black above; a white, mottled belly and throat; white flippers and white
undersides to the flukes, rimmed black.

Reuses the cetacean loft and fin slabs from delphinus_delphis.py (like
balaenoptera_musculus.py) with humpback proportions, fins and colours; the body,
hump, dorsal fin, flukes and flippers are fused into one surface, the throat
grooves pressed in, then the tubercles, eyes and blowholes are added as crisp
shells. Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/megaptera_novaeangliae.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MegapteraNovaeangliae.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import delphinus_delphis as dd  # noqa: E402

VOXEL = 0.0155

BLACK = (0.07, 0.075, 0.09)
SLATE = (0.16, 0.17, 0.20)
WHITE = (0.92, 0.92, 0.90)
MOTTLE = (0.55, 0.56, 0.58)
GROOVE = (0.30, 0.30, 0.33)
KNOB = (0.10, 0.10, 0.12)
EYE = (0.02, 0.02, 0.025)

# a stout body, deepest round the flippers; a broad, flat head and a deep tail stock
dd.HALF_W = [(-1.0, 0.035), (-0.97, 0.070), (-0.90, 0.100), (-0.78, 0.132), (-0.60, 0.165), (-0.40, 0.182),
             (-0.15, 0.178), (0.10, 0.150), (0.35, 0.098), (0.55, 0.058), (0.70, 0.034), (0.80, 0.026)]
dd.HALF_H_TOP = [(-1.0, 0.014), (-0.97, 0.026), (-0.90, 0.044), (-0.78, 0.072), (-0.62, 0.118), (-0.40, 0.162),
                 (-0.15, 0.170), (0.10, 0.155), (0.35, 0.120), (0.55, 0.080), (0.70, 0.052), (0.80, 0.034)]
dd.HALF_H_BOT = [(-1.0, 0.020), (-0.97, 0.046), (-0.90, 0.080), (-0.78, 0.118), (-0.62, 0.155), (-0.40, 0.180),
                 (-0.15, 0.168), (0.10, 0.132), (0.35, 0.090), (0.55, 0.058), (0.70, 0.040), (0.80, 0.030)]
dd.CENTER_Z = [(-1.0, -0.012), (-0.80, 0.0), (0.8, 0.0)]
dd.Y_MELON = -2.0

Y_NAVEL = -0.12          # the throat grooves run back to here
FLIP_ROOT = (-0.50, -0.38)   # leading / trailing edge of the flipper root (y)
FLIP_LEN = 0.60


def lip_r(y):
    """The mouth line as a fraction of the flank height (rel_z): it arches up behind the tip."""
    return -0.18 + 0.10 * math.sin(nh.smoothstep(-1.0, -0.72, y) * math.pi) - 0.10 * nh.smoothstep(-0.80, -0.70, y)


# ---------------------------------------------------------------- fins

def dorsal():
    """Small, stubby dorsal fin on a long low hump, two-thirds of the way back."""
    base_z = lambda y: dd.zc(y) + dd.ht(y) - 0.02  # noqa: E731
    front, back = (0.16, base_z(0.16)), (0.47, base_z(0.47))
    hump = (0.33, dd.zc(0.33) + dd.ht(0.33) + 0.022)
    apex = (0.43, dd.zc(0.42) + dd.ht(0.42) + 0.058)
    notch = (0.45, base_z(0.45) + 0.030)
    pts = [front] + dd.curve(front, hump, 0.03, 6) + dd.curve(hump, apex, 0.05, 4) \
        + dd.curve(apex, notch, -0.12, 4) + [notch, back]
    pts += dd.curve(back, front, 0.0, 5)[1:]
    th = [0.05 for _p in pts]
    return dd.fin_slab(pts, th, lambda u, v: (Vector((0.0, u, v)), Vector((1.0, 0.0, 0.0))))


def _flipper_outline():
    """(u, v) outline: u = position along the body at the root, v = distance out along the flipper.
    Knobbly leading edge (about ten tubercles), smooth trailing edge, rounded-pointed tip."""
    lead, trail = [], []
    n = 40
    for i in range(n + 1):
        t = i / n
        v = FLIP_LEN * t
        chord = 0.13 * (1.0 - 0.45 * t) * (1.0 - nh.smoothstep(0.82, 1.0, t) * 0.85)
        mid = FLIP_ROOT[0] + 0.065 + 0.03 * t * t
        knob = max(0.0, math.sin(t * 10.5 * math.pi)) ** 0.7 * 0.011 * nh.smoothstep(0.08, 0.2, t) \
            * (1.0 - nh.smoothstep(0.85, 1.0, t))
        lead.append((mid - chord * 0.45 - knob, v))
        trail.append((mid + chord * 0.55, v))
    tip = (FLIP_ROOT[0] + 0.065 + 0.03 + 0.005, FLIP_LEN + 0.012)
    return lead + [tip] + list(reversed(trail))


def flipper(sign):
    """Very long, narrow, wing-like flipper, held out and back and drooping a little."""
    droop, sweep = math.radians(16), 0.50

    def frame(u, v):
        x = sign * (dd.w(u) * 0.70 + v * math.cos(droop))
        z = dd.zc(u) - dd.hb(u) * 0.45 - v * math.sin(droop)
        return Vector((x, u + v * sweep, z)), Vector((sign * math.sin(droop), 0.0, math.cos(droop)))
    pts = _flipper_outline()
    th = [0.042 - 0.024 * min(1.0, v / FLIP_LEN) for _u, v in pts]
    return dd.fin_slab(pts, th, frame)


def flukes():
    """Broad flukes, swept back to pointed tips, with a deep median notch and a scalloped
    (wavy, serrated) trailing edge."""
    tip = (0.34, 0.975)
    half = [(0.0, 0.76), (0.035, 0.79)] + dd.curve((0.035, 0.79), tip, -0.10, 12)
    n = 22
    notch = (0.018, 0.925)
    for i in range(n + 1):   # trailing edge from the tip in to the notch, scalloped
        t = i / n
        x = tip[0] + (notch[0] - tip[0]) * t
        y = tip[1] + (notch[1] - tip[1]) * t + 0.035 * math.sin(t * math.pi)
        y += 0.010 * abs(math.sin(t * 7.0 * math.pi)) * nh.smoothstep(0.0, 0.12, t) * (1.0 - nh.smoothstep(0.85, 1.0, t))
        half.append((x, y))
    half.append((0.0, 0.905))
    pts = half + [(-x, y) for x, y in reversed(half[1:-1])]
    th = [0.045 - 0.025 * min(1.0, abs(x) / 0.34) for x, _y in pts]
    return dd.fin_slab(pts, th, lambda u, v: (Vector((u, v, dd.zc(dd.Y_PED))), Vector((0.0, 0.0, 1.0))))


# ---------------------------------------------------------------- surface and colour

def groove_amount(p):
    """0..1 on the throat grooves: broad furrows from the chin back to the navel."""
    y = p.y
    if y > Y_NAVEL or y < -0.985:
        return 0.0
    r = dd.rel_z(p)
    if r > -0.28:
        return 0.0
    xx = p.x / max(dd.w(y), 1e-3)
    g = 0.5 + 0.5 * math.cos(xx * 26.0)
    return nh.smoothstep(0.80, 0.97, g) * nh.smoothstep(-0.28, -0.42, r) * nh.smoothstep(Y_NAVEL, Y_NAVEL - 0.12, y)


def is_flipper(p):
    return dd.outside(p) > 0.010 and FLIP_ROOT[0] - 0.05 < p.y < FLIP_ROOT[0] + 0.5 and p.z < dd.zc(p.y) \
        and abs(p.x) > dd.w(p.y) * 0.7


def body_color(p, n):
    y = p.y
    mott = noise.noise(p * 16.0)
    # flukes: black on top, white below with a black trailing rim and a few dark marks
    if y > dd.Y_PED + 0.02:
        if n.z >= -0.2:
            return BLACK
        rim = 1.0 - nh.smoothstep(0.012, 0.03, _fluke_edge_dist(p))
        col = nh.lerp(WHITE, BLACK, nh.smoothstep(0.35, 0.55, noise.noise(p * 9.0 + Vector((5, 2, 1)))))
        return nh.lerp(col, BLACK, max(rim, 1.0 - nh.smoothstep(0.82, 0.86, y)))
    # flippers: white, a little grey mottling near the root and on top
    if is_flipper(p):
        col = WHITE
        root = 1.0 - nh.smoothstep(0.0, 0.12, abs(p.x) - dd.w(FLIP_ROOT[0]) * 0.7)
        col = nh.lerp(col, SLATE, max(root * 0.8, 0.0) * (1.0 if n.z > 0 else 0.4))
        return nh.lerp(col, MOTTLE, 0.4 * nh.smoothstep(0.3, 0.6, mott))
    if dd.outside(p) > 0.010:   # dorsal fin and hump
        return BLACK
    r = dd.rel_z(p)
    col = nh.lerp(BLACK, SLATE, 0.35 * nh.smoothstep(0.0, 0.6, mott))
    # white mottled belly and throat; white reaches higher on the flanks round the flippers
    belly_b = -0.35 + 0.12 * math.exp(-((y + 0.35) / 0.25) ** 2) - 0.25 * nh.smoothstep(0.15, 0.5, y)
    belly_b += noise.noise(Vector((y * 6.0, p.x * 4.0, 1.3))) * 0.10
    belly_b -= 0.30 * nh.smoothstep(-0.62, -0.80, y)   # the jaws stay dark down past the lip
    under = 1.0 - nh.smoothstep(belly_b - 0.06, belly_b + 0.06, r)
    belly = nh.lerp(WHITE, MOTTLE, 0.45 * nh.smoothstep(0.1, 0.5, noise.noise(p * 22.0 + Vector((2, 7, 1)))))
    col = nh.lerp(col, belly, under)
    col = nh.lerp(col, GROOVE, groove_amount(p) * 0.6)
    # dark lip line along the arched mouth
    if y < -0.70:
        col = nh.lerp(col, BLACK, 1.0 - nh.smoothstep(0.02, 0.06, abs(r - lip_r(y))))
    return col


def _fluke_edge_dist(p):
    """Rough distance from a fluke point to the trailing edge (behind it)."""
    ax = min(abs(p.x), 0.34)
    t = (0.34 - ax) / (0.34 - 0.018)
    y_edge = 0.975 + (0.925 - 0.975) * t + 0.035 * math.sin(t * math.pi)
    return max(0.0, y_edge - p.y)


def skin_detail(bm):
    """Throat grooves pressed in, faint ripple on the flanks."""
    bm.normal_update()
    for v in bm.verts:
        p = v.co
        d = noise.noise(p * 30.0) * 0.0008 - groove_amount(p) * 0.004
        v.co = p + v.normal * d


# ---------------------------------------------------------------- tubercles, eyes, blowholes

def _surface(y, a):
    """A point on the body surface at y, angle a round the section (0 = +x, pi/2 = up)."""
    return dd.section(y, a)


def tubercles(mb):
    rnd = lambda k: noise.noise(Vector((k * 1.37, 0.3, 2.1)))  # noqa: E731
    k = 0
    # rows along the top of the snout, from near the tip back to the blowholes
    for row, ang in enumerate((math.radians(78), math.radians(58))):
        for i in range(7 - row * 2):
            y = -0.972 + i * 0.042 + row * 0.02 + rnd(k) * 0.010
            for sx in (1, -1):
                a = ang + rnd(k + 20) * 0.12
                a = a if sx > 0 else math.pi - a
                c = _surface(y, a)
                r = 0.0090 + 0.0025 * rnd(k + 50)
                mb.add(nh.ellipsoid(tuple(c), (r, r * 1.1, r * 0.75), subdivisions=1), KNOB)
                k += 1
    # a row along each side of the lower jaw, just under the lip
    for i in range(7):
        y = -0.962 + i * 0.036
        for sx in (1, -1):
            a = math.radians(-28 - 10 * (1 - i / 6))
            a = a if sx > 0 else math.pi - a
            c = _surface(y, a)
            r = 0.0085
            mb.add(nh.ellipsoid(tuple(c), (r, r * 1.1, r * 0.8), subdivisions=1), KNOB)
    # the knobbly cluster on the chin
    for i in range(7):
        a = math.radians(-62 - i * 9.5 + rnd(i + 200) * 8.0)
        y = -0.982 + 0.020 * rnd(i + 300) + 0.010 * (i % 2)
        c = _surface(y, a)
        r = 0.010 + 0.002 * rnd(i + 400)
        mb.add(nh.ellipsoid(tuple(c), (r, r, r * 0.8), subdivisions=1), KNOB)


def details(mb):
    tubercles(mb)
    for sx in (-1, 1):
        y = -0.70
        a = math.radians(-12) if sx > 0 else math.pi + math.radians(12)
        c = _surface(y, a)
        mb.add(nh.ellipsoid(tuple(c), (0.010, 0.014, 0.009), subdivisions=2), EYE)
        # paired blowholes behind a low splash guard
        y = -0.66
        mb.add(nh.ellipsoid((sx * 0.012, y, dd.zc(y) + dd.ht(y) - 0.001), (0.008, 0.018, 0.005), subdivisions=1),
               (0.03, 0.03, 0.04))
    y = -0.69
    mb.add(nh.ellipsoid((0, y, dd.zc(y) + dd.ht(y)), (0.03, 0.012, 0.007), subdivisions=2), BLACK)


def build():
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)   # repainted after fusing
    parts.add(dd.loft(dd.Y_TIP, dd.Y_PED + 0.02, 140, 48, dd.section), grey)
    parts.add(dorsal(), grey)
    parts.add(flukes(), grey)
    for sg in (-1, 1):
        parts.add(flipper(sg), grey)
    fused = parts.fuse(voxel=VOXEL, smooth=5, smooth_factor=0.5)
    skin_detail(fused)

    mb = nh.MeshBuilder()
    mb.add(fused, body_color)
    details(mb)
    return mb.to_object("MegapteraNovaeangliae", roughness=0.35)


if __name__ == "__main__":
    nh.run(build, "MegapteraNovaeangliae", background=(0.05, 0.18, 0.24),
           views=((35, 25), (-90, 4), (180, -40), (0, 70)))
