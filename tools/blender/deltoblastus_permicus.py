"""
Procedural Deltoblastus permicus (Permian blastoid echinoderm, theca ~2 cm) for map colonies.

One of the last blastoids, extremely common in the Permian of Timor: a small, bud-shaped
ellipsoidal cup (theca, H/W ~1.2-1.3) with a blunt, invaginated base on a short stalk, and
five long, wide, lancet-shaped ambulacra running from the summit nearly to the base, set
in shallow depressions between rounded interambulacral ridges and densely crossed by
side plates; each is edged by rows of fine, upright brachioles that strained food from
the water (soft parts inferred, as in Pentremites). The long deltoid plates make a pale
five-rayed star round the summit with its five spiracles and mouth. Muted buff plates,
browner ambulacra (colour inferred). A small group.
Faces -Y, pivot on the sea floor (Fixed style).

Usage:
  blender --background --python tools/blender/deltoblastus_permicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Deltoblastus.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, Matrix, noise  # noqa: E402
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_ord_echino as oe  # noqa: E402

PLATE = (0.84, 0.74, 0.58)
PLATE_DARK = (0.64, 0.54, 0.40)
DELTOID = (0.90, 0.82, 0.68)
AMB = (0.70, 0.50, 0.34)
AMB_RIB = (0.50, 0.34, 0.22)
SPIRACLE = (0.10, 0.07, 0.05)
STEM = (0.70, 0.62, 0.48)
STEM_DARK = (0.50, 0.43, 0.32)
BRACH = (0.90, 0.62, 0.36)


def theca_radius(t):
    """t = 0 at the base, 1 at the summit -> radius / H. Ellipsoidal theca, H/W ~1.25,
    widest a little above mid-height, blunt base around the invaginated stem pit, rounded summit."""
    key = [(0.0, 0.10), (0.06, 0.24), (0.18, 0.34), (0.40, 0.395), (0.58, 0.40), (0.78, 0.36),
           (0.90, 0.28), (0.97, 0.16), (1.0, 0.04)]
    for (a, ra), (b, rb) in zip(key, key[1:]):
        if t <= b:
            u = (t - a) / (b - a)
            u = u * u * (3 - 2 * u)
            return ra + (rb - ra) * u
    return 0.0


def amb_half_width(t):
    """Half-angle (rad) of an ambulacrum: long, wide, lancet-shaped, from the summit down to
    ~t=0.08 (nearly the whole theca, as in all Deltoblastus)."""
    if t < 0.08:
        return 0.0
    u = (t - 0.08) / 0.92
    return math.radians(25) * math.sin(math.pi * min(1.0, u ** 0.8 * 0.92 + 0.04)) ** 0.7


def sector(a):
    """Angular distance from the nearest ambulacrum centre (ambulacra at a = 2*pi*k/5)."""
    return abs(((a + math.pi / 5) % (math.tau / 5)) - math.pi / 5)


def theca(H, rings=30, seg=60):
    bm = bmesh.new()
    verts = []
    for i in range(rings + 1):
        t = i / rings
        r = theca_radius(t) * H
        hw = amb_half_width(t)
        row = []
        for k in range(seg):
            a = k / seg * math.tau
            da = sector(a)
            # rounded interambulacral ridges (radials + long deltoids) between depressed petals
            m = 1.0 + 0.05 * math.cos(5 * (a - math.pi / 5))
            if hw > 0:
                m -= 0.045 * nh.smoothstep(hw * 1.1, hw * 0.6, da)          # shallow petal depression
                m -= 0.02 * math.exp(-(da / 0.05) ** 2)                      # median food groove
            row.append(bm.verts.new((math.cos(a) * r * m, math.sin(a) * r * m, t * H)))
        verts.append(row)
    for a, b in zip(verts, verts[1:]):
        for k in range(seg):
            j = (k + 1) % seg
            bm.faces.new([a[k], a[j], b[j], b[k]])
    pit = bm.verts.new((0, 0, 0.05 * H))           # invaginated base
    top = bm.verts.new((0, 0, H * 1.005))
    for k in range(seg):
        j = (k + 1) % seg
        bm.faces.new([verts[0][j], verts[0][k], pit])
        bm.faces.new([verts[-1][k], verts[-1][j], top])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def one(mb, rng, origin, stem_h, H, lean):
    rot = Matrix.Rotation(lean[0], 4, "X") @ Matrix.Rotation(lean[1], 4, "Y")
    o = Vector(origin)
    inv = rot.inverted()

    def place(v):
        return o + (rot @ Vector(v).to_4d()).to_3d()

    # short stem of thin columnals, into the basal pit
    n = max(8, int(stem_h / 0.014))
    pts = [place((0, 0, (stem_h + 0.05 * H) * i / n)) for i in range(n + 1)]
    stem = nh.tube(pts, [0.03 * H / 0.3 if i % 2 == 0 else 0.026 * H / 0.3 for i in range(n + 1)], sides=7)

    def stem_col(co, nrm):
        z = (inv @ (co - o).to_4d()).to_3d().z
        return STEM_DARK if (z / 0.026) % 1.0 < 0.25 else STEM
    mb.add(stem, stem_col)
    for k in range(4):                               # small rootlets
        a = k * math.tau / 4 + rng.uniform(-0.3, 0.3)
        mb.add(nh.tube([o + Vector((0, 0, 0.015)), o + Vector((math.cos(a) * 0.06, math.sin(a) * 0.06, 0.0))],
                       [0.014, 0.006], sides=5), STEM_DARK)

    base = Vector((0, 0, stem_h))
    th = theca(H)
    nh.transform(th, Matrix.Translation(o) @ rot @ Matrix.Translation(base))

    def col(co, nrm):
        c = (inv @ (co - o).to_4d()).to_3d() - base
        t = max(0.0, min(1.0, c.z / H))
        a = math.atan2(c.y, c.x)
        da = sector(a)
        hw = amb_half_width(t)
        if hw > 0 and da < hw:
            # side plates: dense transverse pore-plate striations, darker food groove
            rib = (t * 70.0) % 1.0
            cc = AMB_RIB if rib < 0.4 else AMB
            if da < hw * 0.14:
                cc = AMB_RIB
            if da > hw * 0.88:
                cc = PLATE_DARK                        # lancet margin
            return cc
        k = 0.5 + 0.5 * noise.noise(c * 30.0)
        cc = nh.lerp(PLATE_DARK, PLATE, 0.6 + 0.4 * k)
        if t > 0.55:                                  # the long deltoids: a pale star at the summit
            cc = nh.lerp(cc, DELTOID, nh.smoothstep(0.55, 0.75, t))
        if t < 0.2:
            cc = nh.lerp(cc, PLATE_DARK, 0.4)
        return cc
    mb.add(th, col)

    # spiracles and mouth at the summit
    for k in range(5):
        a = k * math.tau / 5 + math.pi / 5
        p = place((math.cos(a) * 0.05 * H / 0.3, math.sin(a) * 0.05 * H / 0.3, stem_h + H * 0.99))
        mb.add(nh.ellipsoid(tuple(p), (0.007 * H / 0.3, 0.007 * H / 0.3, 0.004), 1), SPIRACLE)
    mb.add(nh.ellipsoid(tuple(place((0, 0, stem_h + H))), (0.01 * H / 0.3, 0.01 * H / 0.3, 0.005), 1), SPIRACLE)

    # brachioles: dense rows of fine threads along both edges of each ambulacrum, rising
    # into an upright brush over the summit
    for k in range(5):
        a0 = k * math.tau / 5
        for side in (-1, 1):
            for j in range(10):
                t = 0.32 + 0.065 * j
                hw = amb_half_width(t)
                a = a0 + side * hw * 0.9
                r = theca_radius(t) * H * 1.02
                p0 = Vector((math.cos(a) * r, math.sin(a) * r, stem_h + t * H))
                out = Vector((math.cos(a), math.sin(a), 0))
                L = H * (0.75 - 0.25 * (j / 9)) * rng.uniform(0.9, 1.1)
                tw = side * 0.04 * H / 0.3 * rng.uniform(0.5, 1.0)
                side_v = Vector((-math.sin(a), math.cos(a), 0)) * tw
                lean_out = 0.20 - 0.12 * (j / 9)
                p1 = p0 + out * L * lean_out * 0.6 + side_v * 0.5 + Vector((0, 0, L * 0.5))
                p2 = p0 + out * L * lean_out + side_v + Vector((0, 0, L))
                mb.add(nh.tube([place(p0), place(p1), place(p2)], [0.004, 0.0032, 0.0014], sides=3), BRACH)


def build():
    rng = random.Random(4)
    mb = nh.MeshBuilder()
    one(mb, rng, (-0.10, 0.04, 0.0), 0.30, 0.42, (math.radians(6), math.radians(-7)))
    one(mb, rng, (0.30, -0.18, 0.0), 0.22, 0.34, (math.radians(-9), math.radians(11)))
    one(mb, rng, (0.18, 0.40, 0.0), 0.16, 0.27, (math.radians(13), math.radians(6)))
    return oe._finish(mb, "Deltoblastus", roughness=0.6)


if __name__ == "__main__":
    nh.run(build, "Deltoblastus", ground=(0.62, 0.58, 0.48), views=((30, 25), (10, 70), (-100, 12)))
