"""
Procedural Waeringoscorpio hefteri for the map: a small aquatic scorpion from the Early
Devonian (late Early Emsian, about 400 million years ago) Nellenkoepfchen Formation at Alken
an der Mosel, western Germany (Stormer 1970; holotype SMF VIII 31, the only specimen), about
3 cm long.

Stormer 1970 diagnosis: long, slender postabdomen (tail) with long segments (1.4, 2.1, 2.1,
2.3, 2.6 mm long, 1.3-0.9 mm wide; tail 12.5 mm, telson 1.9 mm, lanceolate-triangular in
dorsal view), each with close-set longitudinal ridges; powerful chelicerae; pedipalps with a
slender hand and long slender fingers; rather long, scorpion-like walking legs; small combs
(pectines). Two or three pairs of ovate tufts of filaments (1.8 x 1 mm) on the ventral
abdominal plates, interpreted as gills; Poschmann et al. 2008 (W. westerwaldensis) showed fans
of filaments projecting beyond the body outline, posterolaterally.

Built on the slender Kirkton scorpion kit of pulmonoscorpius_kirktonensis.py (as
gigantoscorpio_willsi.py), with its own longer, slimmer tail, slender pedipalps, small
pectines and the gill fans. Only this process's copy of the pk module colours changes.
Colours are unknown: dark brown-black with paler joints, pale pinkish gill filaments.
Faces -Y, pivot at the body centre (Swim style).

Usage:
  blender --background --python tools/blender/waeringoscorpio_hefteri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Waeringoscorpio.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector  # noqa: E402
import pulmonoscorpius_kirktonensis as pk  # noqa: E402

pk.K_BODY = (0.17, 0.13, 0.10)
pk.K_DARK = (0.06, 0.045, 0.04)
pk.K_RIM = (0.32, 0.26, 0.21)
pk.K_CLAW = (0.22, 0.15, 0.11)
pk.K_LEG = (0.26, 0.20, 0.15)
pk.LEG_TIP = (0.38, 0.30, 0.22)
pk.FINGER = (0.08, 0.06, 0.05)
GILL = (0.78, 0.56, 0.52)
GILL_TIP = (0.90, 0.78, 0.74)
# broader mesosoma than the Kirkton kit (the fossil abdomen is wide and ovate)
pk.K_MESO_W = [w * 1.18 for w in pk.K_MESO_W]

# tail held in the usual curl, but longer: the five segments in Stormer's proportions
W_TAIL = [(0.165, 0.093), (0.25, 0.100), (0.33, 0.125), (0.40, 0.18), (0.44, 0.255), (0.43, 0.32),
          (0.38, 0.36), (0.32, 0.365)]
SEG_LENS = [1.4, 2.1, 2.1, 2.3, 2.6]       # mm (Stormer 1970)
SEG_R = [0.025, 0.023, 0.022, 0.0205, 0.019]  # 1.3 -> 0.9 mm wide on a ~3 cm animal


def w_metasoma(mb):
    ctrl = [Vector((0.0, y, z)) for y, z in W_TAIL]
    ctrl = [ctrl[0] * 2 - ctrl[1]] + ctrl + [ctrl[-1] * 2 - ctrl[-2]]
    path = []
    for i in range(1, len(ctrl) - 2):
        p0, p1, p2, p3 = ctrl[i - 1:i + 3]
        for k in range(10):
            t = k / 10
            path.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                               + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    path.append(ctrl[-2])
    acc = [0.0]
    for a, b in zip(path, path[1:]):
        acc.append(acc[-1] + (b - a).length)

    def at(s):
        for i in range(1, len(acc)):
            if acc[i] >= s:
                t = (s - acc[i - 1]) / max(acc[i] - acc[i - 1], 1e-6)
                return path[i - 1].lerp(path[i], t)
        return path[-1]

    scale = acc[-1] * 0.87 / sum(SEG_LENS)
    s0 = 0.0
    for i, L in enumerate(SEG_LENS):
        L *= scale
        pts = [at(s0 + L * f) for f in (0.0, 0.1, 0.5, 0.9, 1.0)]
        r = SEG_R[i]

        def col(co, n, c0=pts[0], c1=pts[-1]):
            g = pk.glossy(pk.K_BODY, pk.K_DARK, 0.35)(co, n)
            # close-set longitudinal ridges: alternate light/dark keels around the segment
            d = (c1 - c0).normalized()
            side = Vector((1, 0, 0))
            up = d.cross(side)
            a = math.atan2(n.dot(up), n.dot(side))
            g = nh.lerp(g, pk.K_DARK, 0.35 * (0.5 + 0.5 * math.cos(a * 8)))
            return g
        mb.add(nh.tube(pts, [r * 0.8, r * 0.97, r, r * 0.96, r * 0.8], sides=16, scale_xy=(1.0, 0.92)), col)
        mb.add(nh.tube([pts[-2], pts[-1]], [r * 1.0, r * 0.84], sides=16), pk.K_RIM)
        s0 += L
    # telson: lanceolate-triangular vesicle tapering into a slightly curved aculeus
    v0 = at(s0 + 0.003)
    fwd = (path[-1] - v0).normalized()
    mb.add(nh.tube([v0, v0 + fwd * 0.018, v0 + fwd * 0.040, v0 + fwd * 0.060],
                   [0.017, 0.019, 0.014, 0.007], sides=10, scale_xy=(1.0, 0.8)), pk.glossy(pk.K_CLAW, pk.K_DARK, 0.4))
    down = Vector((0, 0.15, -1.0)).normalized()
    a0 = v0 + fwd * 0.058
    mb.add(nh.tube([a0, a0 + fwd * 0.018 + down * 0.004, a0 + fwd * 0.030 + down * 0.016,
                    a0 + fwd * 0.034 + down * 0.030], [0.007, 0.005, 0.003, 0.0], sides=6), pk.K_DARK)


def w_pedipalps(mb):
    """Slender pedipalps: a narrow hand barely wider than the patella and long thin fingers."""
    K_BASE = pk.K_BASE
    for s in (-1, 1):
        root = Vector((s * 0.030, -0.395, K_BASE + 0.022))
        troch = root + Vector((s * 0.038, -0.016, 0.012))
        femur = troch + Vector((s * 0.110, -0.012, 0.024))
        patella = femur + Vector((s * 0.008, -0.110, 0.004))
        pk.jointed(mb, [root, troch, femur, patella], [0.012, 0.013, 0.014, 0.016],
                   [pk.glossy(pk.K_CLAW)] * 3, sides=8)
        d = Vector((-s * 0.10, -1.0, -0.05)).normalized()
        mb.add(nh.tube([patella, patella + d * 0.02, patella + d * 0.065, patella + d * 0.110],
                       [0.016, 0.024, 0.024, 0.017], sides=12, scale_xy=(1.0, 0.72)), pk.glossy(pk.K_CLAW, gloss=0.5))
        base = patella + d * 0.105
        side = Vector((s, 0, 0))
        fixed = [base - side * 0.008, base + d * 0.070 - side * 0.010,
                 base + d * 0.130 - side * 0.004 - Vector((s * 0.012, 0, 0))]
        movable = [base + side * 0.008, base + d * 0.070 + side * 0.007,
                   base + d * 0.126 - Vector((s * 0.014, 0, 0))]
        mb.add(nh.tube(fixed, [0.009, 0.006, 0.0], sides=6), pk.FINGER)
        mb.add(nh.tube(movable, [0.009, 0.006, 0.0], sides=6), pk.FINGER)


def w_pectines(mb):
    """Small combs under the front of the mesosoma."""
    K_BASE = pk.K_BASE
    for s in (-1, 1):
        root = Vector((s * 0.012, -0.205, K_BASE + 0.004))
        tip = Vector((s * 0.052, -0.165, K_BASE - 0.002))
        mb.add(nh.tube([root, root.lerp(tip, 0.5), tip], [0.008, 0.006, 0.002], sides=6, scale_xy=(1.0, 0.4)), pk.K_RIM)
        for k in range(6):
            q = root.lerp(tip, 0.12 + 0.15 * k)
            mb.add(nh.tube([q, q + Vector((s * 0.003, 0.010, -0.002))], [0.002, 0.0], sides=4), pk.K_RIM)


def w_gills(mb):
    """Two pairs of fans of filaments from the ventral plates of mesosomal segments IV-V (a third,
    smaller pair in front on VI is hinted at), spreading backward and outward past the body edge."""
    K_BASE = pk.K_BASE
    y0, y1 = -0.225, 0.17
    L = (y1 - y0) / 7
    for seg, size in ((2, 0.7), (3, 1.0), (4, 0.95)):
        y = y0 + L * (seg + 0.45)
        w = pk.K_MESO_W[seg]
        for s in (-1, 1):
            base = Vector((s * w * 0.70, y, K_BASE + 0.006))
            n = 15
            for k in range(n):
                f = k / (n - 1)
                ang = math.radians(5 + 75 * f)          # from outward to backward
                d = Vector((s * math.cos(ang), math.sin(ang), -0.08)).normalized()
                ln = (0.15 + 0.05 * math.sin(f * math.pi)) * size
                mid = base + d * ln * 0.5 + Vector((0, 0.006 * f, 0.004))
                tip = base + d * ln + Vector((0, 0.012 * f, -0.002))
                mb.add(nh.tube([base, mid, tip], [0.006, 0.0045, 0.0], sides=5),
                       lambda co, nn, b0=base, l0=ln: nh.lerp(GILL, GILL_TIP, min(1.0, (co - b0).length / l0)))
            # the ovate filament-bearing pad on the plate
            mb.add(nh.uv_ellipsoid(base + Vector((s * 0.006, 0.004, 0)), (0.020 * size, 0.014 * size, 0.005), 8, 4), GILL)


def build():
    mb = nh.MeshBuilder()
    pk.k_prosoma(mb)
    pk.k_mesosoma(mb)
    w_metasoma(mb)
    w_pedipalps(mb)
    w_pectines(mb)
    w_gills(mb)
    pk.k_legs(mb)
    obj = mb.to_object("Waeringoscorpio", roughness=0.4)
    vs = obj.data.vertices
    zs = [v.co.z for v in vs]
    ys = [v.co.y for v in vs]
    off = Vector((0, -(min(ys) + max(ys)) / 2, -(min(zs) + max(zs)) / 2))   # Swim style: centre pivot
    for v in vs:
        v.co += off
    return obj


if __name__ == "__main__":
    nh.run(build, "Waeringoscorpio", background=(0.05, 0.20, 0.24), views=((35, 30), (0, 75), (-90, 10)))
