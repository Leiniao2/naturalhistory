"""
Procedural Heliophyllum halli (Middle Devonian solitary rugose "horn coral", Hamilton Group
of New York and Ontario) for the map (Fixed style).

A large horn coral, often 5-15 cm long: a curved, cone-shaped skeleton lying on its side,
the outer wall ringed by many fine growth lines grouped into bands
(counts of these daily and monthly lines showed that a Devonian year had about 400 days).
The wide, deep cup is lined with very many thin radial septa (sixty or more), whose sides
carry little ridges, so the calice looks like a sunburst ("helio-"). Built with the horn
generator of streptelasma_corniculum.py, re-parametrised: many more, finer septa, more
growth rings, warmer brown colours; one polyp has its tentacles out (soft parts speculative).

Usage:
  blender --background --python tools/blender/heliophyllum_halli.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Heliophyllum.fbx (pivot at the base, z = 0)
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import streptelasma_corniculum as sc  # noqa: E402

# horns: apex (x, y), heading (deg), length, rim radius, major septa, wall rings, polyp extended
HORNS = [
    ((-0.72, -0.18), 12, 1.40, 0.34, 32, 24, False),
    ((0.66, 0.16), 160, 0.85, 0.22, 24, 17, True),
]
sc.EPITHECA = (0.70, 0.56, 0.40)
sc.RUGA = (0.42, 0.30, 0.20)
sc.APEX = (0.56, 0.44, 0.32)
sc.SEPTUM = (0.96, 0.90, 0.78)
sc.LIP = (0.86, 0.74, 0.58)
sc.GAP = (0.34, 0.24, 0.16)
sc.DEEP = (0.16, 0.11, 0.08)
sc.DISC = (0.70, 0.46, 0.30)
sc.TENTACLE = (0.80, 0.58, 0.40)
sc.TENTACLE_TIP = (0.98, 0.90, 0.72)
sc.TENTACLES = 24
sc.MINOR_REACH = 0.30


def horn(apex, heading, length, rim_r, septa, rings, rng, taper=0.62, rugae=9):
    """Local copy of streptelasma_corniculum.horn for Heliophyllum (that script is shared with
    grewingkia_canadensis, so it stays untouched): a more strongly curved horn, many rings carrying
    irregular rugae (growth wrinkles, `rugae` per horn) plus fine growth lines, and stronger septal
    ridges (costae) along the outer wall."""
    h = Vector((math.cos(math.radians(heading)), math.sin(math.radians(heading)), 0))
    p0 = Vector((apex[0], apex[1], 0.02))
    p1 = p0 + h * length * 0.56
    p2 = p0 + h * length * 0.76 + sc.UP * length * 0.57
    ts = [(i / (rings - 1)) ** 0.85 for i in range(rings)]
    fr = sc.frames([sc.bezier(p0, p1, p2, t) for t in ts])
    n = septa * 4
    bm = bmesh.new()
    col = bm.loops.layers.color.new("Col")
    vcol = {}
    rows = []

    def ring(c, side, up, radius_of_k, color_of_k):
        vs = []
        for k in range(n):
            a = k / n * math.tau
            v = bm.verts.new(c(k) + (side * math.cos(a) + up * math.sin(a)) * radius_of_k(k))
            vcol[v] = color_of_k(k, v.co)
            vs.append(v)
        rows.append(vs)

    # outer wall: apex point, then rings widening quickly then slowly, with growth wrinkles
    tip = bm.verts.new(fr[0][0] - fr[0][1] * rim_r * 0.05)
    vcol[tip] = sc.APEX
    for i in range(1, rings):
        p, fwd, side, up = fr[i]
        t = ts[i]
        r = rim_r * (0.06 + 0.94 * t ** taper)
        w = t * rugae + 0.35 * math.sin(t * 17.0 + rugae)
        ruga = (1.0 - 2.0 * (w - math.floor(w)) ** 0.6) if i < rings - 1 else 0.6   # sharp-crested wrinkles
        r *= 1 + 0.045 * ruga * nh.smoothstep(0.08, 0.3, t)
        fine = 0.5 + 0.5 * math.cos(t * 260.0)

        def wall_col(k, co, ruga=ruga, t=t, fine=fine):
            c = nh.lerp(sc.EPITHECA, sc.RUGA, nh.smoothstep(0.2, -0.8, ruga) * 0.8)
            c = nh.lerp(c, sc.RUGA, 0.25 * fine)
            c = nh.lerp(c, sc.APEX, nh.smoothstep(0.35, 0.0, t))
            if k % 2 == 1:
                c = tuple(x * 0.96 for x in c)          # faint grooves between the septa
            return tuple(x * (0.95 + 0.1 * noise.noise(co * 6 + sc.WARP)) for x in c)

        ring(lambda k, p=p: p, side, up,
             lambda k, r=r: r * (0.978 if k % 2 == 1 else 1.0), wall_col)

    p, fwd, side, up = fr[-1]

    def septum(k, frac):
        if k % 4 == 0:
            return "major"
        if k % 4 == 2 and frac >= sc.MINOR_REACH:
            return "minor"
        return "gap"

    # rounded lip
    lip_rise = rim_r * 0.05
    ring(lambda k: p + fwd * (lip_rise + (rim_r * 0.03 if k % 2 == 0 else 0.0)), side, up,
         lambda k: rim_r * 0.93, lambda k, co: sc.SEPTUM if k % 2 == 0 else sc.LIP)
    # funnel-shaped calice lined with septa
    for frac, depth in sc.FUNNEL:
        def lift(k, frac=frac):
            kind = septum(k, frac)
            if kind == "major":
                return sc.MAJOR_H * rim_r
            if kind == "minor":
                return sc.MINOR_H * rim_r
            return -sc.GAP_SINK * rim_r

        def c_col(k, co, frac=frac, depth=depth):
            kind = septum(k, frac)
            dark = nh.smoothstep(0.0, sc.FLOOR, depth)
            if kind == "gap":
                return nh.lerp(sc.GAP, sc.DEEP, dark)
            return nh.lerp(sc.SEPTUM, nh.lerp(sc.SEPTUM, sc.GAP, 0.5), dark * 0.8)

        ring(lambda k, depth=depth, lift=lift: p - fwd * depth * rim_r + fwd * lift(k), side, up,
             lambda k, frac=frac: rim_r * frac, c_col)
    floor = bm.verts.new(p - fwd * sc.FLOOR * rim_r)
    vcol[floor] = sc.DEEP

    for k in range(n):
        bm.faces.new([tip, rows[0][(k + 1) % n], rows[0][k]])
        bm.faces.new([floor, rows[-1][k], rows[-1][(k + 1) % n]])
    for a, b in zip(rows, rows[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
        for lp in f.loops:
            c = vcol[lp.vert]
            lp[col] = (c[0], c[1], c[2], 1.0)
    return bm, fr[-1]


def build():
    rng = random.Random(11)
    mb = nh.MeshBuilder()
    for apex, heading, length, rim_r, septa, rings, extended in HORNS:
        bm, frame = horn(apex, heading, length, rim_r, septa, int(rings * 1.7), rng)
        mb.add(bm)
        if extended:
            sc.polyp(mb, frame, rim_r, rng)
    obj = mb.to_object("Heliophyllum", roughness=0.75)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "Heliophyllum", ground=(0.72, 0.68, 0.56), views=((30, 25), (10, 70), (-100, 12)))
