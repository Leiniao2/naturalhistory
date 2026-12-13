"""
Procedural Platycrinites laevis (Early Carboniferous sea lily of the crinoid meadows
whose remains built the Carboniferous Limestone of England) for the map.

A stalked crinoid of the great Carboniferous crinoid meadows: a root-like holdfast, a long
column of elliptical columnals (Platycrinites stems are famous for their slight twist), a
smooth, bowl-shaped cup of a few large plates and five arms that fork into a feathery fan
for catching drifting food. Wine-red with paler arms (colour conjectural).
Built with nh_ord_echino.crinoid; only the animal is modelled (mud=None: no
sediment patch). Fixed style: pivot on the sea floor (z = 0).

Usage:
  blender --background --python tools/blender/platycrinites_laevis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Platycrinites.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_echino as ec  # noqa: E402

import math  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

# Platycrinites' own build (the shared ec.crinoid() stays as it is for the other crinoids).
# After the platycrinitid reconstructions (Commons "Crinoids with helically spiraled column")
# and P. hemisphericus crowns: a long, helically twisted column of lens-shaped (elliptical)
# columnals that turn round toward the cup; a smooth, wide bowl-shaped cup of large plates with
# a low tegmen; about twenty long, slender, pinnulate arms (five rays forking twice near the
# cup) spread as a feeding vase. Crown about a quarter of the height (compressed from ~1/8 so
# it reads on the map).

CUP = (0.56, 0.24, 0.24)
CUP_DARK = (0.34, 0.12, 0.14)
ARM = (0.82, 0.52, 0.46)
PINNULE = (0.70, 0.42, 0.38)
STEM = (0.62, 0.36, 0.30)
STEM_DARK = (0.38, 0.18, 0.16)

STEM_H = 1.45
TWIST_TURNS = 2.5          # full turns of the lens-shaped section along the column
COLUMNALS = 64


def stem_centre(t):
    return Vector((0.10 * math.sin(t * 2.4) * t - 0.03 * math.sin(t * 7.0) * (1 - t), 0.0, 0.03 + STEM_H * t))


def twisted_stem(mb):
    rings_n = COLUMNALS * 3
    sides = 14
    bm = bmesh.new()
    rings = []
    for i in range(rings_n + 1):
        t = i / rings_n
        c = stem_centre(t)
        # lens-shaped columnals (a >> b) that become round in the top ~12 % below the cup
        round_k = nh.smoothstep(0.86, 0.99, t)
        a = 0.050 - 0.010 * t
        b = a * (0.42 + 0.58 * round_k)
        a = a * (1.0 - 0.25 * round_k)
        # sutures: each columnal swells in the middle and pinches at its joints
        ph = (t * COLUMNALS) % 1.0
        k = 0.90 + 0.10 * math.sin(ph * math.pi)
        rot = TWIST_TURNS * math.tau * t
        ring = []
        for j in range(sides):
            ang = j / sides * math.tau
            x, y = a * k * math.cos(ang), b * k * math.sin(ang)
            ring.append(bm.verts.new((c.x + x * math.cos(rot) - y * math.sin(rot),
                                      c.y + x * math.sin(rot) + y * math.cos(rot), c.z)))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(sides):
            jj = (j + 1) % sides
            bm.faces.new([r0[j], r0[jj], r1[jj], r1[j]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def col(co, n):
        t = max(0.0, min(1.0, (co.z - 0.03) / STEM_H))
        ph = (t * COLUMNALS) % 1.0
        return nh.lerp(STEM, STEM_DARK, 0.7 * nh.smoothstep(0.80, 1.0, abs(ph - 0.5) * 2.0))
    mb.add(bm, col)
    return stem_centre(1.0)


def holdfast(mb):
    # branching radix roots spreading over the bottom
    for k in range(6):
        a = k / 6 * math.tau + 0.4
        p1 = Vector((math.cos(a) * 0.10, math.sin(a) * 0.10, 0.025))
        p2 = Vector((math.cos(a + 0.25) * 0.22, math.sin(a + 0.25) * 0.22, 0.008))
        mb.add(nh.tube([(0, 0, 0.05), p1, p2], [0.030, 0.016, 0.0], sides=6), STEM_DARK)
        q = p1.lerp(p2, 0.4)
        mb.add(nh.tube([q, q + Vector((math.cos(a - 0.6) * 0.08, math.sin(a - 0.6) * 0.08, -0.012))],
                       [0.010, 0.0], sides=5), STEM_DARK)


def cup(mb, top):
    # smooth, wide bowl: rounded base on the stem, widest at the rim
    prof = [(0.0, 0.030), (0.02, 0.080), (0.045, 0.118), (0.080, 0.140), (0.110, 0.150), (0.13, 0.148)]
    sides = 20
    bm = bmesh.new()
    rings = []
    for dz, r in prof:
        rings.append([bm.verts.new((top.x + r * math.cos(j / sides * math.tau),
                                    top.y + r * math.sin(j / sides * math.tau), top.z + dz)) for j in range(sides)])
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(sides):
            jj = (j + 1) % sides
            bm.faces.new([r0[j], r0[jj], r1[jj], r1[j]])
    bm.faces.new(list(reversed(rings[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def col(co, n):
        # sutures between the five large radial plates and the basal circlet
        ang = math.atan2(co.y - top.y, co.x - top.x)
        seam = abs(math.sin(ang * 2.5 + 0.3))
        c = CUP
        if seam < 0.07 and co.z > top.z + 0.05:
            c = CUP_DARK
        if abs(co.z - (top.z + 0.050)) < 0.005:
            c = CUP_DARK
        return c
    mb.add(bm, col)
    # low tegmen dome with a small anal tube off-centre
    rim = top + Vector((0, 0, 0.13))
    mb.add(nh.uv_ellipsoid(rim, (0.146, 0.146, 0.045), 20, 8), CUP_DARK)
    mb.add(nh.tube([rim + Vector((0.04, 0.025, 0.03)), rim + Vector((0.06, 0.04, 0.09))], [0.020, 0.013], sides=8),
           CUP_DARK)
    return rim


def arm(mb, p, d, L, r, seed):
    """One slender arm: rises along d, flares out a little, the tip curling in; paired
    pinnules all along make it feathery."""
    steps = 9
    pts = [Vector(p)]
    q, dd = Vector(p), Vector(d).normalized()
    for i in range(steps):
        out = Vector((dd.x, dd.y, 0.0))
        bend = (0.10 if i < 2 else -0.03) if i < steps - 3 else -0.14   # flare at the base, rise, curl the tips in
        if out.length > 1e-6:
            dd = (dd + out.normalized() * bend).normalized()
        q = q + dd * (L / steps)
        pts.append(q.copy())
    radii = [r * (1.0 - 0.75 * i / steps) for i in range(steps + 1)]
    radii[-1] = 0.0
    mb.add(nh.tube(pts, radii, sides=6), ARM)
    side0 = Vector((-d[1], d[0], 0.0))
    if side0.length < 1e-6:
        side0 = Vector((1, 0, 0))
    side0.normalize()
    for i in range(1, steps):
        a, b = pts[i], pts[i + 1]
        fwd = (b - a).normalized()
        for f in (0.0, 0.5):
            base = a.lerp(b, f)
            pl = L * (0.10 - 0.05 * i / steps)
            for sg in (-1, 1):
                tip = base + (side0 * sg * 0.9 + fwd * 0.8).normalized() * pl
                mb.add(nh.tube([base, tip], [r * 0.30, 0.0], sides=3), PINNULE, smooth=False)


def build():
    mb = nh.MeshBuilder()
    holdfast(mb)
    top = twisted_stem(mb)
    rim = cup(mb, top)
    for ray in range(5):
        a0 = ray / 5 * math.tau + math.pi / 2
        for k, da in enumerate((-0.27, -0.09, 0.09, 0.27)):   # two dichotomies near the cup: 4 arms a ray
            a = a0 + da
            p = rim + Vector((math.cos(a) * 0.13, math.sin(a) * 0.13, -0.005))
            tilt = 0.26 + 0.06 * ((ray + k) % 2)
            d = Vector((math.cos(a) * tilt, math.sin(a) * tilt, 1.0))
            arm(mb, p, d, 0.50 + 0.03 * ((ray * 3 + k) % 3), 0.016, ray * 4 + k)
    return ec._finish(mb, "Platycrinites")


if __name__ == "__main__":
    nh.run(build, "Platycrinites", **ec.VIEWS)

