"""
Procedural Anchiornis huxleyi (Late Jurassic Tiaojishan Formation paravian, Liaoning) for map colonies.

A crow-sized feathered dinosaur with four "wings": long pennaceous feathers on the arms
and also on the legs, plus a feathered tail. Its colours are known from fossil
melanosomes (Li et al. 2010): grey and black body, white wing feathers with black tips
giving a spangled edge, a rufous crest with a grey front on the crown, rufous speckles on a
black face, grey legs with white, black-tipped leg feathers.

Gliding with all four wings spread: rounded arm wings of real asymmetric primaries (span about
equal to the snout-to-tail length, 57 cm span for a 60 cm animal), long feathered hind legs
trailing back with a fan of vaned feathers along shin and foot, and a long tail whose
rear half carries a narrow frond of banded rectrices. Wing, primary, finger-claw and
feather-vane geometry is shared with archaeopteryx_lithographica.py (imported, not
changed); proportions, legs, tail, crest and colours are Anchiornis' own.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/anchiornis_huxleyi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Anchiornis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import archaeopteryx_lithographica as ar  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

GREY = (0.36, 0.36, 0.37)
GREY_D = (0.16, 0.16, 0.17)
WHITE = (0.90, 0.90, 0.88)
BLACK = (0.05, 0.05, 0.055)
RUFOUS = (0.62, 0.26, 0.10)
SKIN = (0.30, 0.29, 0.28)
CLAW = (0.12, 0.11, 0.10)

KX, KY, LE = 0.55, 0.82, -0.11       # arm wing: span and chord relative to Archaeopteryx'
TAIL = [(0, 0.10, 0.004), (0, 0.22, 0.0), (0, 0.36, -0.004), (0, 0.50, -0.006), (0, 0.62, -0.006), (0, 0.70, -0.005)]
TAIL_R = [0.036, 0.018, 0.012, 0.009, 0.007, 0.005]


def tail_pt(t):
    f = t * (len(TAIL) - 1)
    i = min(int(f), len(TAIL) - 2)
    return Vector(TAIL[i]).lerp(Vector(TAIL[i + 1]), f - i)


def squeeze(bm, ky=KY):
    """Archaeopteryx wing -> Anchiornis: shorter span and chord outboard of the root."""
    for v in bm.verts:
        ax = abs(v.co.x)
        if ax > ar.WING_ROOT:
            v.co.x = math.copysign(ar.WING_ROOT + (ax - ar.WING_ROOT) * KX, v.co.x)
        v.co.y = LE + (v.co.y - LE) * ky
    return bm


def wing_col(co, n):
    """Coverts grey-black with white spots; the flight-feather zone white with black tips."""
    ax = abs(co.x) / KX
    yl, yt = ar.interp(ar.LEADING, ax), ar.interp(ar.TRAILING, ax)
    yl, yt = LE + (yl - LE) * KY, LE + (yt - LE) * KY
    c = (co.y - yl) / (yt - yl) if yt != yl else 0.0
    spot = nh.smoothstep(0.35, 0.55, noise.noise(Vector((co.x * 45.0, co.y * 45.0, 0.3))))
    cov = nh.lerp(GREY_D, WHITE, spot * 0.8)
    col = nh.lerp(cov, WHITE, nh.smoothstep(0.38, 0.5, c))
    return nh.lerp(col, BLACK, nh.smoothstep(0.86, 0.93, c))


def vane_col(base, d, length):
    """White vane with a black tip (the spangled edge of all four wings and the tail)."""
    def col(co, n):
        s = (co - base).dot(d) / length
        return nh.lerp(WHITE, BLACK, nh.smoothstep(0.72, 0.8, s))
    return col


def body_shells():
    s = []
    ys = [-0.17, -0.10, 0.0, 0.08, 0.13]
    rs = [0.055, 0.072, 0.074, 0.06, 0.042]
    s.append(nh.tube([(0, y, 0.0) for y in ys], rs, sides=18, scale_xy=(1.0, 0.85)))
    for sx in (-1, 1):
        s.append(nh.ellipsoid((sx * 0.05, -0.07, 0.012), (0.04, 0.08, 0.03), subdivisions=3))
    s.append(nh.tube([(0, -0.15, 0.012), (0, -0.21, 0.03), (0, -0.25, 0.05), (0, -0.275, 0.06)],
                     [0.045, 0.036, 0.032, 0.032], sides=14))
    s.append(nh.uv_ellipsoid((0, -0.28, 0.064), (0.032, 0.038, 0.032), segments=16, rings=12))
    # short, closed, slightly tapering snout
    s.append(nh.tube([(0, -0.30, 0.058), (0, -0.33, 0.05), (0, -0.36, 0.042), (0, -0.375, 0.038)],
                     [0.024, 0.017, 0.010, 0.004], sides=12, scale_xy=(0.8, 0.9)))
    for sx in (-1, 1):  # feathered thighs
        s.append(nh.ellipsoid((sx * 0.045, 0.06, -0.035), (0.034, 0.065, 0.032), subdivisions=3))
    s.append(nh.tube(TAIL, TAIL_R, sides=10))
    return s


def body_col(co, n):
    x, y, z = co
    g = max(0.0, noise.noise(co * 60.0))
    if y < -0.245:  # black head with rufous speckles; grey crown front
        c = nh.lerp(BLACK, GREY_D, g)
        sp = nh.smoothstep(0.35, 0.5, noise.noise(co * 140.0))
        return nh.lerp(c, RUFOUS, sp * 0.8)
    c = nh.lerp(GREY, GREY_D, nh.smoothstep(-0.2, 0.6, n.z) * 0.6)
    sc = 0.5 + 0.5 * math.sin(y * 160.0 + math.sin(x * 120.0) * 1.5)
    return nh.lerp(c, (0.55, 0.55, 0.56), sc ** 8 * 0.3 + g * 0.1)


def build():
    parts = nh.MeshBuilder()
    for shell in body_shells():
        parts.add(shell, GREY)
    body = parts.fuse(voxel=0.006, smooth=6, smooth_factor=0.5, max_tris=5000)
    ar.plumage(body)
    mb = nh.MeshBuilder()
    mb.add(body, body_col)
    for sx in (-1, 1):  # eyes set in the head, dark iris
        mb.add(nh.ellipsoid((sx * 0.025, -0.292, 0.074), (0.008, 0.010, 0.009), subdivisions=2), (0.35, 0.22, 0.10))
        mb.add(nh.ellipsoid((sx * 0.029, -0.293, 0.075), (0.0045, 0.0055, 0.0055), subdivisions=2), (0.02, 0.02, 0.02))
    # rufous crest of long crown feathers swept back
    for k in range(5):
        a = (k - 2) * 0.18
        b = Vector((math.sin(a) * 0.012, -0.295 + k * 0.012, 0.09))
        tip = b + Vector((math.sin(a) * 0.02, 0.055, 0.03 - abs(a) * 0.03))
        mb.add(nh.tube([b, b.lerp(tip, 0.5) + Vector((0, 0, 0.006)), tip], [0.007, 0.006, 0.0], sides=6,
                       scale_xy=(0.45, 1.0)), lambda co, n, b=b: nh.lerp(GREY, RUFOUS, nh.smoothstep(0.0, 0.015, (co - b).length)))
    # arm wings: lofted coverts and secondaries, primaries, three clawed fingers
    for side in (1, -1):
        mb.add(squeeze(ar.make_wing(side)[0]), wing_col)
        for x0, angle, length in ar.PRIMARIES:
            bm = squeeze(ar.primary(side, x0, angle, length)[0])
            tipx = ar.WING_ROOT + (x0 - ar.WING_ROOT) * KX
            a = math.radians(angle)
            d = Vector((side * math.cos(a) * KX, math.sin(a) * KY, 0)).normalized()
            base = Vector((side * tipx, LE + (ar.interp(ar.LEADING, min(x0, ar.HAND_END)) - LE) * KY, 0))
            mb.add(bm, vane_col(base, d, length * 0.7))
        for shell, col in ar.finger_claws(side):
            mb.add(squeeze(shell, ky=0.55), col)  # fingers mostly hidden in the feathers
    # hind legs trailing back, with a fan of long vaned feathers on shin and foot (hind wings)
    for sx in (-1, 1):
        hip, knee, ankle = Vector((sx * 0.05, 0.07, -0.04)), Vector((sx * 0.075, 0.15, -0.055)), Vector((sx * 0.085, 0.27, -0.055))
        mb.add(nh.tube([hip, knee, ankle], [0.018, 0.011, 0.007], sides=8), GREY)
        for k in range(9):
            t = k / 8
            p = knee.lerp(ankle, t) if t > 0 else knee
            ang = math.radians(70 - 45 * t)
            d = Vector((sx * math.sin(ang), math.cos(ang), 0.0))
            ln = 0.08 + 0.07 * math.sin(math.pi * min(1.0, 0.2 + t * 0.8))
            bm = ar.tail_feather(p + Vector((0, 0, 0.002)), d, ln, width=0.032)
            mb.add(bm, vane_col(p, d, ln))
        for dx in (-0.012, 0.0, 0.012):
            tip = ankle + Vector((sx * dx, 0.045, -0.006))
            mb.add(nh.tube([ankle, ankle.lerp(tip, 0.6), tip], [0.005, 0.004, 0.0025], sides=5), SKIN)
            mb.add(nh.tube([tip, tip + Vector((0, 0.011, -0.007))], [0.0025, 0.0], sides=5), CLAW)
    # tail: downy front half, a narrow frond of banded rectrices on the rear half
    n = 10
    for k in range(n):
        t = 0.45 + 0.55 * k / (n - 1)
        base = tail_pt(t)
        ln = 0.06 + 0.06 * nh.smoothstep(0.45, 0.95, t)
        spread = math.radians(40 - 25 * (t - 0.45) / 0.55)
        for side in (-1, 1):
            d = Vector((side * math.sin(spread), math.cos(spread), 0.0))
            mb.add(ar.tail_feather(base + Vector((side * 0.003, 0, 0.002)), d, ln, width=0.03), vane_col(base, d, ln))
    tip = tail_pt(1.0)
    for side in (-1, 1):
        d = Vector((side * 0.1, 1.0, 0.0)).normalized()
        mb.add(ar.tail_feather(tip + Vector((side * 0.004, -0.01, 0.001)), d, 0.12, width=0.03), vane_col(tip, d, 0.12))
    return mb.to_object("Anchiornis", roughness=0.85)


def main():
    import bpy
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = build()
    nh.export_fbx(obj, "Anchiornis")
    if "--render" in argv:
        out = Path(argv[argv.index("--render") + 1])
        views = ((35, 25), (20, 70), (0, 89), (180, -35))
        if "--views" in argv:
            views = [nh.NAMED_VIEWS[v] for v in argv[argv.index("--views") + 1].split(",")]
        nh.render_preview(obj, out, background=(0.62, 0.72, 0.80), views=views)


if __name__ == "__main__":
    main()
