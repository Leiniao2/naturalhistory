"""
Procedural Gigatitan vulcanicus (Late Triassic titanopteran insect, wingspan ~28-40 cm).

Rework 2026-12-13 (dossier tools/dossiers/animals/gigatitan_vulcanicus.md): wings lengthened to
~1.45x the body length each (dorsal reconstruction with 50 mm scale: span ~28 cm, body ~8-9 cm),
long elliptic green forewings with dark transverse bands, broad hind wings; smooth abdomen.

One of the giant "titan" insects of Madygen in Kyrgyzstan, relatives of grasshoppers and
crickets: a long body, a small head with long thread-like antennae, long, spiny, grasping
forelegs for seizing other insects, and two pairs of large wings. The forewings, leathery and opaque with a fine irregular vein
net (nh_venation "tegmen"), carried a broad, ribbed patch that was probably rubbed to make loud
sounds or flashed as a display; the broad hind wings are a see-through membrane
(nh_model.WING_ALPHA) with a fan of radiating veins and crossveins (nh_venation "fan").
In flight, wings spread. Faces -Y, pivot at the body centre (flier).

Output: Assets/Resources/Models/Species/Gigatitan.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_car_palaeodicty as pd  # noqa: E402
import nh_b3_insects_fossil_kit as fk  # noqa: E402


def wing(root, span, chord, sweep_deg, colour, nu, nv, th, clear, venation, seed, vein_col, vein_w):
    """Like pd.wing_grid, but a long ellipse: narrow root, widest near mid-span, rounded tip
    (Gigatitan's tegmina and hind wings in the dorsal reconstruction), not a parallel-sided slab."""
    sw = math.tan(math.radians(sweep_deg))

    def pos(u, v):
        x = root[0] + span * u
        c = chord * max(0.04, math.sin(math.pi * (0.10 + 0.90 * u))) ** 0.55
        mid = root[1] + sw * span * u + 0.5 * chord          # wing axis, a little behind the leading edge
        lead = mid - 0.46 * c
        return Vector((x, lead + c * v, root[2] + 0.02 * span * u * u))

    bm = fk.membrane(pos, nu, nv, colour, th, clear=clear, opaque=None)
    return fk.add_veins(bm, pos, venation, seed, vein_col, vein_w, th, max_cross=None,
                        pale=None if clear else fk._darkish(vein_col))

BODY = (0.26, 0.40, 0.18)
BODY_MARK = (0.16, 0.26, 0.12)
LEG = (0.32, 0.46, 0.22)
SPINE = (0.12, 0.10, 0.06)
EYE = (0.10, 0.08, 0.06)
FORE = (0.36, 0.52, 0.22)      # green leathery tegmen (after the Commons life restoration; inferred)
FORE_BAND = (0.12, 0.24, 0.14)  # dark transverse stripes (preserved on the fossil wings)
FORE_VEIN = (0.20, 0.30, 0.14)
PATCH = (0.36, 0.20, 0.10)
HIND = (0.84, 0.80, 0.66)
HIND_MARK = (0.40, 0.30, 0.20)


def fore_col(u, v):
    c = nh.lerp(FORE_VEIN, FORE, nh.smoothstep(0.0, 0.15, u))
    # dark transverse bands across the outer two thirds of the forewing
    band = 0.5 + 0.5 * math.sin(u * 26.0 + 1.2 * noise.noise(Vector((u * 5.0, v * 3.0, 0.2))))
    c = nh.lerp(c, FORE_BAND, 0.75 * nh.smoothstep(0.55, 0.85, band) * nh.smoothstep(0.35, 0.45, u))
    # ribbed sound/display patch near the base of the forewing (ribs of uneven spacing)
    m = ((u - 0.24) / 0.13) ** 2 + ((v - 0.62) / 0.26) ** 2      # elongate oval, not a box
    if m < 1.0:
        rib = 0.5 + 0.5 * math.sin(u * 140.0 + 2.0 * noise.noise(Vector((u * 8.0, v * 4.0, 0.5))))
        c = nh.lerp(c, PATCH, (0.5 + 0.3 * rib) * nh.smoothstep(1.0, 0.6, m))
    return c


def hind_col(u, v):
    c = nh.lerp(FORE_VEIN, HIND, nh.smoothstep(0.0, 0.12, u))
    band = 0.5 + 0.5 * math.sin(u * 24.0)
    return nh.lerp(c, HIND_MARK, 0.45 * nh.smoothstep(0.6, 0.9, band) * nh.smoothstep(0.30, 0.40, u))


FORE_VENATION = dict(preset="tegmen", n_long=9, cross=0.026)
HIND_VENATION = dict(preset="fan", n_long=14, cross=0.034)
HIND_VEIN = (0.24, 0.22, 0.14)


def leg(mb, sx, pts, r, spines=0):
    P = [Vector((sx * p[0], p[1], p[2])) for p in pts]
    mb.add(nh.tube(P, [r, r * 0.8, r * 0.6, r * 0.4][:len(P)], sides=6), LEG)
    for i in range(spines):
        t = (i + 0.5) / spines
        seg = 1 if len(P) > 2 else 0
        b = P[seg].lerp(P[seg + 1], t)
        mb.add(nh.tube([b, b + Vector((0, 0.0, -0.035)) + Vector((sx * 0.01, -0.01, 0))], [r * 0.35, 0.0], sides=3),
               SPINE, smooth=False)


def build():
    mb = nh.MeshBuilder()
    body = nh.MeshBuilder()
    body.add(nh.ellipsoid((0, -0.40, 0.0), (0.045, 0.042, 0.055), 2), BODY)               # head
    body.add(nh.uv_ellipsoid((0, -0.31, 0.008), (0.050, 0.07, 0.056), 14, 10), BODY)       # saddle-like pronotum
    body.add(nh.uv_ellipsoid((0, -0.18, 0.0), (0.056, 0.10, 0.056), 14, 10), BODY)        # thorax
    # abdomen: one smooth tapering tube (oval section), segments painted as rings
    ys = [-0.10 + 0.52 * k / 12 for k in range(13)]
    body.add(nh.tube([(0, y, -0.006 - 0.012 * ((y + 0.1) / 0.52) ** 2) for y in ys],
                     [0.050 * (1.0 - 0.50 * ((y + 0.1) / 0.52) ** 1.4) + 0.004 for y in ys], sides=14), BODY)
    fused = body.fuse(voxel=0.007, smooth=3, max_tris=3600)

    def body_col(co, n):
        c = BODY
        if co.y > -0.08:
            ring = ((co.y + 0.08) / 0.054) % 1.0
            c = nh.lerp(c, BODY_MARK, 0.55 * (1.0 - nh.smoothstep(0.0, 0.18, ring)))
        if n.z < -0.4:
            c = nh.lerp(c, (0.50, 0.58, 0.30), 0.5)
        return c
    mb.add(fused, body_col)
    for sx in (1, -1):
        mb.add(nh.ellipsoid((sx * 0.035, -0.425, 0.02), (0.02, 0.025, 0.025), 2), EYE)
        ant = [Vector((sx * (0.015 + 0.10 * t), -0.44 - 0.42 * t, 0.03 + 0.10 * math.sin(t * 2.0))) for t in
               [k / 8 for k in range(9)]]
        mb.add(nh.tube(ant, [0.004] * 8 + [0.001], sides=4), SPINE)
        # cerci
        mb.add(nh.tube([(sx * 0.01, 0.40, 0.0), (sx * 0.05, 0.50, 0.01)], [0.008, 0.0], sides=4), BODY)
        # long grasping forelegs reaching forward, spiny
        leg(mb, sx, [(0.03, -0.30, -0.04), (0.09, -0.40, -0.06), (0.07, -0.55, -0.06), (0.05, -0.64, -0.09)], 0.014,
            spines=4)
        leg(mb, sx, [(0.04, -0.18, -0.04), (0.14, -0.16, -0.06), (0.20, -0.10, -0.14)], 0.012)
        leg(mb, sx, [(0.04, -0.10, -0.04), (0.17, 0.06, -0.05), (0.21, 0.34, -0.10), (0.22, 0.46, -0.12)], 0.014)   # long hind legs trail to the abdomen tip
        # wings: narrower forewing in front, broad fan-like hind wing
        # (the forewing an opaque tegmen, the hind wing a clear membrane)
        for root_y, chord, sweep, span, col, clear, ven, vc in (
                (-0.27, 0.30, 1, 1.32, fore_col, False, FORE_VENATION, FORE_VEIN),
                (-0.18, 0.40, 4, 1.26, hind_col, True, HIND_VENATION, HIND_VEIN)):
            w = wing((0.04, root_y, 0.04), span, chord, sweep, col, nu=30 if clear else 36, nv=8,
                     th=0.005 if not clear else 0.004, clear=clear, venation=ven, vein_col=vc, vein_w=0.0013,
                     seed=3 + clear + 2 * (sx > 0))
            mb.add(pd.mirror(w) if sx < 0 else w, smooth=False)
    obj = mb.to_object("Gigatitan", roughness=0.5)
    vs = obj.data.vertices
    mn = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    mx = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (mn + mx) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, "Gigatitan", background=(0.20, 0.28, 0.18), views=((35, 30), (0, 80), (-90, 8)))
