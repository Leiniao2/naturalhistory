"""
Procedural Lithostrotion vorticale (Early Carboniferous colonial rugose coral) for map colonies
(Fixed style).

A massive, rounded cerioid colony (Lithostrotion sensu stricto; the fasciculate "bundle of
tubes" forms are now Siphonodendron): prismatic corallites packed wall to wall, so the domed
head's surface is a honeycomb of polygonal cups, each with a calicular platform, radiating
septa and a raised central columella; some polyps spread a crown of short orange-brown
tentacles. A wrinkled epitheca skirts the base. Pale tan stony walls. Only the colony is modelled (no sea-floor patch). Faces -Y,
pivot on the ground.

Usage:
  blender --background --python tools/blender/lithostrotion_vorticale.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Lithostrotion.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

NAME = "Lithostrotion"
WALL = (0.80, 0.72, 0.58)      # pale stony walls between the corallites
CUP = (0.40, 0.31, 0.22)       # shadowed calice floor
SEPTA = (0.74, 0.65, 0.50)
COLUMELLA = (0.86, 0.80, 0.68)
EPITHECA = (0.56, 0.47, 0.35)
POLYP = (0.78, 0.48, 0.24)
POLYP_TIP = (0.95, 0.78, 0.52)

# Lithostrotion sensu stricto (type species L. striatum = L. vorticale; Poty 1981, Denayer 2014):
# CERIOID colonies - prismatic, polygonal corallites packed wall to wall (no gaps), so the
# colony is a massive rounded head whose surface is a honeycomb of 5-6-sided cups, each with
# a calicular platform, ~20-24 radiating septa and a central columella (axial plate).
# Corallites ~6-9 mm across (tabularium 3.3-4.1 mm); drawn larger here (about 16 across the
# colony) so the honeycomb reads at map size.
RS = 0.52          # radius of the dome sphere
THMAX = 1.38       # half-angle covered by corallites (the lowest are cut by the sea floor)
THDOME = 1.05      # half-angle above the sea floor
CELL = 0.078       # corallite size along the surface (flat-to-flat)


def cap_point(u, v, depth=0.0):
    """Arc-length plan coords (u, v) on the dome -> 3D point, pushed `depth` inward."""
    s = math.hypot(u, v)
    th = s / RS
    phi = math.atan2(v, u)
    n = Vector((math.sin(th) * math.cos(phi), math.sin(th) * math.sin(phi), math.cos(th)))
    return n * (RS - depth)


def build():
    import bmesh
    rng = random.Random(5)
    bm = bmesh.new()
    cols = {}

    def vert(u, v, depth, col, cache=None):
        key = (round(u, 5), round(v, 5), round(depth, 5))
        if cache is not None and key in cache:
            return cache[key]
        co = cap_point(u, v, depth)
        vv = bm.verts.new(co)
        cols[vv] = col
        if cache is not None:
            cache[key] = vv
        return vv

    corners = {}
    smax = RS * THMAX
    a = CELL / math.sqrt(3)            # hex circumradius
    jit = {}

    def corner(cx, cy, k):
        # jittered shared hex corner (same key from every neighbouring cell)
        x = cx + a * math.cos(math.pi / 6 + k * math.pi / 3)
        y = cy + a * math.sin(math.pi / 6 + k * math.pi / 3)
        key = (round(x, 4), round(y, 4))
        if key not in jit:
            jit[key] = (x + rng.uniform(-0.26, 0.26) * a, y + rng.uniform(-0.26, 0.26) * a)
        return jit[key]

    cells = []
    n = int(smax / CELL) + 2
    for j in range(-n, n + 1):
        for i in range(-n, n + 1):
            cx = (i + 0.5 * (j % 2)) * CELL
            cy = j * CELL * math.sqrt(3) / 2
            if math.hypot(cx, cy) < smax:
                cells.append((cx, cy))
    tent = []
    for cx, cy in cells:
        cs = [corner(cx, cy, k) for k in range(6)]
        rim = [vert(x, y, 0.0, WALL, corners) for x, y in cs]
        dep = CELL * (0.32 + rng.uniform(-0.05, 0.05))
        # calicular platform just inside the wall
        plat = [vert(cx + (x - cx) * 0.78, cy + (y - cy) * 0.78, CELL * 0.07, SEPTA) for x, y in cs]
        # septal ring: 12 points, alternately ridges (septa) and grooves, sloping into the cup
        sep = []
        for k in range(12):
            ang = math.atan2(cs[0][1] - cy, cs[0][0] - cx) + k * math.pi / 6
            rr = a * (0.50 if k % 2 == 0 else 0.46)
            d = dep * (0.55 if k % 2 == 0 else 0.80)
            sep.append(vert(cx + rr * math.cos(ang), cy + rr * math.sin(ang), d, SEPTA if k % 2 == 0 else CUP))
        col = vert(cx, cy, dep * 0.45, COLUMELLA)
        for k in range(6):
            m = (k + 1) % 6
            bm.faces.new([rim[k], rim[m], plat[m], plat[k]])
        for k in range(6):          # platform (6) -> septal ring (12)
            m = (k + 1) % 6
            s0, s1, s2 = sep[2 * k], sep[2 * k + 1], sep[(2 * k + 2) % 12]
            bm.faces.new([plat[k], plat[m], s2, s1, s0])
        for k in range(12):         # septal ring -> columella
            bm.faces.new([sep[k], sep[(k + 1) % 12], col])
        if rng.random() < 0.22 and math.hypot(cx, cy) < RS * THDOME:
            tent.append((cx, cy))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:              # the dome faces outward
        c = f.calc_center_median()
        if f.normal.dot(c) < 0:
            f.normal_flip()

    # colony shape: a lumpy, slightly elongated low head; the epitheca skirt below the cells
    def shape(co):
        nn = noise.noise(co * 2.2 + Vector((3.1, 1.7, 0.4)))
        r = 1.0 + 0.07 * nn
        return Vector((co.x * 1.12 * r, co.y * 0.92 * r, co.z * r))

    mb = nh.MeshBuilder()
    for v in bm.verts:
        v.co = shape(v.co)
    lut = {tuple(round(c, 5) for c in v.co): cols[v] for v in bm.verts}
    mb.add(bm, lambda co, n: lut.get(tuple(round(c, 5) for c in co), WALL), smooth=False)

    # epitheca: wrinkled skirt from the edge of the cells down to the sea floor
    core = nh.uv_ellipsoid((0, 0, 0), (RS * 0.985, RS * 0.985, RS * 0.985), 40, 20)
    for v in core.verts:
        v.co = shape(v.co)

    def ep(co, n):
        k = 0.5 + 0.5 * math.sin(co.z * 160.0)
        return nh.lerp(EPITHECA, WALL, 0.25 * k)
    mb.add(core, ep)

    # expanded polyps on some corallites: a short crown of tentacles over the cup
    for cx, cy in tent:
        base = shape(cap_point(cx, cy, CELL * 0.05))
        nrm = (base).normalized()
        side = nrm.cross(Vector((0, 0, 1)))
        if side.length < 1e-3:
            side = Vector((1, 0, 0))
        side.normalize()
        up = nrm.cross(side).normalized()
        for k in range(6):
            ang = k / 6 * math.tau + rng.uniform(-0.2, 0.2)
            e = side * math.cos(ang) + up * math.sin(ang)
            b = base + e * a * 0.4
            tip = b + (e * 0.7 + nrm).normalized() * CELL * 0.45

            def pc(co, nn, b=b):
                return nh.lerp(POLYP, POLYP_TIP, min(1.0, (co - b).length / (CELL * 0.45)))
            mb.add(nh.tube([b, b.lerp(tip, 0.5), tip], [0.006, 0.0045, 0.0], sides=3), pc)

    obj = mb.to_object(NAME, roughness=0.7)
    off = RS * math.cos(THDOME) * 0.75
    for v in obj.data.vertices:
        v.co.z = max(v.co.z - off, 0.0)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.25, 0.32, 0.30), views=((35, 30), (-90, 8), (10, 75)))
