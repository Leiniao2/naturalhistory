"""
Procedural Tenrec ecaudatus (common or tailless tenrec; living, Madagascar, introduced to the Comoros,
Mauritius, Reunion and the Seychelles) for map colonies.

Built in metres to the dossier (tools/dossiers/animals/tenrec_ecaudatus.md): the largest tenrec, head
and body ~0.33 m, no visible tail; a rounded, egg-shaped body highest over the loins, carried low on
short plantigrade legs half hidden by the coat; the head a long cone running smoothly out of the
body into a long, mobile, pinkish snout with a naked nose pad; small dark eyes, small rounded ears
almost buried in the fur; long whiskers. A coarse, shaggy coat of grizzled grey-brown hair with long
pale-tipped bristles over the back and flanks and a crest of erectile pale spines on the nape and
crown; paler buff face, cheeks and belly.

--juvenile builds TenrecEcaudatusJuvenile, the young (a "forms" entry): about half the adult's
length, shorter-snouted, black with rows of white spines in five to seven cream stripes along the
back, until they moult at ~2 months.

Species-local build (lofted body-and-head, fused; bristles, spines, claws, ears and whiskers as crisp
parts). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/tenrec_ecaudatus.py -- [--juvenile] [--render out.png]

Output: Assets/Resources/Models/Species/TenrecEcaudatus.fbx (TenrecEcaudatusJuvenile.fbx)
"""

import math
import random
import sys
from pathlib import Path

import bmesh
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

JUV = "--juvenile" in sys.argv
NAME = "TenrecEcaudatusJuvenile" if JUV else "TenrecEcaudatus"

# body and head as one loft: (y, z top, z bottom, half width); snout tip at -y
BODY = [
    (0.130, 0.095, 0.062, 0.022),
    (0.118, 0.135, 0.034, 0.062),
    (0.092, 0.158, 0.024, 0.084),
    (0.050, 0.168, 0.021, 0.094),
    (0.000, 0.164, 0.023, 0.092),
    (-0.045, 0.150, 0.031, 0.082),
    (-0.080, 0.133, 0.040, 0.068),
    (-0.110, 0.119, 0.046, 0.057),
    (-0.135, 0.107, 0.048, 0.049),
    (-0.160, 0.095, 0.049, 0.040),
    (-0.185, 0.084, 0.047, 0.033),
    (-0.207, 0.073, 0.046, 0.023),
    (-0.222, 0.067, 0.046, 0.015),
    (-0.232, 0.062, 0.047, 0.008),
]
JUV_SCALE = 0.5   # the young drawn at their true size beside the adult (~half its length at weaning)
if JUV:   # shorter snout
    BODY = BODY[:-3] + [(-0.212, 0.069, 0.048, 0.010)]

FUR = (0.45, 0.36, 0.26)
FUR_DARK = (0.22, 0.18, 0.14)
FACE = (0.70, 0.62, 0.50)
SNOUT = (0.66, 0.50, 0.45)
NOSE = (0.30, 0.20, 0.19)
BELLY = (0.66, 0.58, 0.46)
CLAW = (0.80, 0.74, 0.62)
EAR = (0.50, 0.38, 0.32)
JUV_BLACK = (0.07, 0.065, 0.06)
JUV_STRIPE = (0.86, 0.82, 0.70)


def catmull(rows, n):
    out = []
    m = len(rows)
    for i in range(m - 1):
        p0, p1, p2, p3 = rows[max(i - 1, 0)], rows[i], rows[i + 1], rows[min(i + 2, m - 1)]
        for k in range(n):
            u = k / n
            out.append(tuple(0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u
                                    + (-a + 3 * b - 3 * c + d) * u ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(rows[-1])
    return out


def loft(rows, sides, steps=4):
    bm = bmesh.new()
    rings = []
    for y, zt, zb, hw in catmull(rows, steps):
        zc, hh = (zt + zb) / 2, (zt - zb) / 2
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            sa, ca = math.sin(a), math.cos(a)
            w = hw * (1.0 - 0.10 * max(0.0, sa) ** 2 - 0.12 * max(0.0, -sa) ** 2)
            ring.append(bm.verts.new((ca * w, y, zc + sa * hh)))
        rings.append(ring)
    for a, d in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], d[j], d[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def head_t(y):
    """0 behind the head, 1 at the snout tip."""
    return nh.smoothstep(-0.10, BODY[-1][0], y)


def colour(co, n):
    x, y, z = co
    if JUV:
        # black-brown with many thin cream stripes (rows of white spines) along the back and flanks;
        # a buff face with a dark band through the eye, pink snout
        ang = math.atan2(x, max(1e-4, z - 0.07))
        stripe = 0.5 + 0.5 * math.cos(ang * 13.0)
        k = 0.85 * nh.smoothstep(0.74, 0.95, stripe) * nh.smoothstep(-0.13, -0.09, y) * nh.smoothstep(0.045, 0.08, z)
        c = nh.lerp(JUV_BLACK, JUV_STRIPE, k)
        c = nh.lerp(c, (0.40, 0.33, 0.27), nh.smoothstep(0.04, 0.02, z))
        ht = head_t(y)
        c = nh.lerp(c, (0.72, 0.62, 0.52), nh.smoothstep(0.2, 0.45, ht))
        c = nh.lerp(c, JUV_BLACK, 0.8 * nh.smoothstep(0.016, 0.008, abs(z - 0.086)) * nh.smoothstep(0.25, 0.4, ht) * nh.smoothstep(0.75, 0.6, ht))
        c = nh.lerp(c, SNOUT, nh.smoothstep(0.7, 0.9, ht))
        return c
    ht = head_t(y)
    c = FUR
    c = nh.lerp(c, FUR_DARK, 0.55 * nh.smoothstep(0.3, 0.9, n[2]) * (1 - ht))
    c = nh.lerp(c, BELLY, nh.smoothstep(-0.1, -0.7, n[2]))
    c = nh.lerp(c, FACE, nh.smoothstep(0.15, 0.45, ht))
    c = nh.lerp(c, SNOUT, nh.smoothstep(0.7, 0.92, ht))
    c = nh.lerp(c, NOSE, nh.smoothstep(0.975, 1.0, ht))
    # dark smudge round the eye, grizzled noise in the coat
    c = nh.lerp(c, FUR_DARK, 0.5 * nh.smoothstep(0.018, 0.008, (Vector((abs(x), y, z)) - Vector((0.031, -0.170, 0.085))).length))
    g = noise.noise(Vector((co[0] * 420.0, co[1] * 160.0, co[2] * 420.0)))
    return nh.lerp(c, (0.78, 0.70, 0.55) if g > 0 else FUR_DARK, min(1.0, 0.75 * abs(g)) * (1 - ht))


def leg(b, x, y, front):
    sx = 1 if x > 0 else -1
    top = Vector((x * 0.8, y, 0.07))
    knee = Vector((x * 1.05, y + (0.008 if front else -0.012), 0.035))
    foot = Vector((x * 1.08, y - 0.006, 0.008))
    b.add(nh.tube([tuple(top), tuple(knee), tuple(foot)], [0.019, 0.012, 0.009], sides=10), FUR_DARK)
    b.add(nh.ellipsoid(tuple(foot + Vector((0, -0.008, -0.002))), (0.011, 0.017, 0.007)), SNOUT)
    claws = []
    for i in range(5):
        a = math.radians(-40 + i * 20)
        d = Vector((math.sin(a) * sx * 0.8, -math.cos(a), -0.35)).normalized()
        claws.append((foot + Vector((math.sin(a) * 0.009 * sx, -0.020, 0.0)), d))
    return claws


def build():
    random.seed(7)
    b = nh.MeshBuilder()
    b.add(loft(BODY, 36), colour)
    claws = []
    for front, y in ((True, -0.062), (False, 0.072)):
        for sx in (-1, 1):
            claws += leg(b, sx * 0.055, y, front)
    fused = b.fuse(voxel=0.0028, smooth=6, smooth_factor=0.5, max_tris=5200 if not JUV else 3800)
    fused.normal_update()
    # shaggy coat: lumpy, longer over the back, none on the snout and feet
    for v in fused.verts:
        x, y, z = v.co
        ht = head_t(y)
        if z < 0.03 or ht > 0.55:
            continue
        a = 0.009 * (1 - ht / 0.55) * (0.4 + 0.6 * nh.smoothstep(-0.3, 0.8, v.normal.z))
        a *= 0.4 + 0.8 * max(0.0, noise.noise(Vector((x * 90, y * 40, z * 90)))) + 0.5 * max(0.0, noise.noise(Vector((x * 300, y * 160, z * 300))))
        v.co += v.normal * a
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for l in f.loops:
            c = colour(l.vert.co, l.vert.normal)
            l[col] = (c[0], c[1], c[2], 1.0)
    tree = BVHTree.FromBMesh(fused)
    faces = [f for f in fused.faces if f.calc_center_median().z > 0.028 and head_t(f.calc_center_median().y) < 0.5]
    areas = [f.calc_area() for f in faces]
    samples = [(f.calc_center_median(), f.normal.copy()) for f in random.choices(faces, weights=areas, k=950 if not JUV else 480)]
    mb = nh.MeshBuilder()
    mb.add(fused)

    def surf(o, d):
        loc, nrm, _i, _d = tree.ray_cast(Vector(o), Vector(d).normalized())
        if loc is None:
            loc, nrm, _i, _d = tree.find_nearest(Vector(o))
        return loc, nrm

    # bristles all over the coat (area-weighted on the fused skin): dark with pale tips, lying back,
    # longest over the back, a crest of stiffer pale spines on the nape and crown
    for p, n in samples:
        y = p.y
        crest = nh.smoothstep(-0.02, -0.08, y) * nh.smoothstep(-0.14, -0.105, y) * nh.smoothstep(0.5, 0.9, n.z)
        back = nh.smoothstep(-0.2, 0.8, n.z)
        ln = (0.008 + 0.010 * random.random()) * (0.6 + 0.6 * back) * (1 + 0.9 * crest)
        if JUV:
            ln = 0.010 + 0.006 * random.random()
        d = (n * 0.8 + Vector((0, 0.9, 0.1)) * (1 - crest * 0.5)).normalized()   # lying back along the body
        d = (d + Vector((random.uniform(-0.25, 0.25), random.uniform(-0.1, 0.1), random.uniform(-0.1, 0.2)))).normalized()
        root = p - n * 0.0015
        tip = root + d * ln
        r = 0.0011 + 0.0007 * crest
        if JUV:
            ang = math.atan2(p.x, max(1e-4, p.z - 0.07))
            pale = (0.5 + 0.5 * math.cos(ang * 13.0)) > 0.6 and n.z > -0.2
            mb.add(nh.tube([tuple(root), tuple(tip)], [0.0010, 0.0], sides=3), JUV_STRIPE if pale else JUV_BLACK)
        else:
            mb.add(nh.tube([tuple(root), tuple(tip)], [r, 0.0], sides=3),
                   lambda co, _n, rt=root, ln=ln: nh.lerp(FUR_DARK, (0.86, 0.80, 0.66),
                                                          nh.smoothstep(0.4, 0.85, (Vector(co) - rt).length / ln)))
    # eyes: small and dark, set in the side of the head
    for sx in (-1, 1):
        p, n = surf((0, -0.170, 0.085), (sx, 0.05, 0.25))
        q.set_eye(mb, p, n, 0.0042, FUR_DARK, (0, -1, 0), iris=(0.04, 0.03, 0.03))
        # small rounded ears, half buried in the fur behind the eye
        base, en = surf((0, -0.140, 0.096), (sx, 0.1, 0.35))
        up = (en + Vector((0, 0.35, 0.4))).normalized()
        mb.add(nh.ellipsoid(tuple(base + up * 0.003), (0.0065, 0.0028, 0.0075),
                            rotation=Matrix.Rotation(sx * -0.5, 3, "Y") @ Matrix.Rotation(0.3, 3, "X")), EAR)
        # whiskers: long, from the snout sides, fanning back and out
        for i in range(7):
            yy = -0.212 + i * 0.005
            p, n = surf((0, yy, 0.058 + (i % 3) * 0.003), (sx, 0, 0))
            d = Vector((sx * 0.8, 0.55, random.uniform(-0.25, 0.15))).normalized()
            ln = 0.03 + 0.018 * random.random()
            mb.add(nh.tube([tuple(p), tuple(p + d * ln * 0.5 + Vector((0, 0, -0.003))), tuple(p + d * ln)],
                           [0.0004, 0.0003, 0.0], sides=3), (0.30, 0.26, 0.22))
    # nostrils
    tip = Vector((0, BODY[-1][0] + 0.002, 0.053))
    for sx in (-1, 1):
        mb.add(nh.ellipsoid(tuple(tip + Vector((sx * 0.003, -0.002, 0.001))), (0.0015, 0.0012, 0.002)), (0.05, 0.03, 0.03))
    for p, d in claws:
        mb.add(nh.tube([tuple(p), tuple(p + d * 0.008)], [0.0016, 0.0], sides=5), CLAW, alpha=nh.HORN_ALPHA)
    obj = mb.to_object(NAME, roughness=0.85)
    if JUV:
        for v in obj.data.vertices:
            v.co *= JUV_SCALE
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
