"""
Procedural Allodesmus kernensis (Middle Miocene desmatophocid pinniped of the
North Pacific coast, Sharktooth Hill Bonebed, California) for map colonies (Swim style).

A sea-lion-like pinniped (adult male ~2.5 m; see tools/dossiers/animals/allodesmus_kernensis.md):
a smooth spindle body with egg-shaped cross-sections, deepest at the chest; a long neck
carrying a long, low skull with a narrow elongate rostrum and enormous orbits (deep diver);
tiny ear stubs; long otariid-like fore-flippers held out and swept back for underwater
"flight" (tapered aerofoils with a thick leading edge and rounded tips); long hind flippers
trailing behind, widening to a fan with lobed toe tips; a stub tail. Dark brown above,
paler tan below (colour inferred from sea lions).

The body is one lofted surface (stations below, interpolated), the flippers are aerofoil
lofts; all are fused into one seamless surface (nh_model.MeshBuilder.fuse) and repainted.
Eyes, nose and whiskers are crisp shells. Faces -Y, pivot at the body centre (swimmer).

Usage:
  blender --background --python tools/blender/allodesmus_kernensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AllodesmusKernensis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

BACK = (0.17, 0.12, 0.08)
FLANK = (0.30, 0.22, 0.15)
BELLY = (0.58, 0.47, 0.34)
FLIP = (0.13, 0.10, 0.075)
NOSE = (0.05, 0.04, 0.035)
WHISKER = (0.85, 0.80, 0.70)

# body stations: (y, centre z, half-width, half-height up, half-height down)
# snout tip at y=-0.80, tail tip at y=+0.70 (standard length 1.5 units)
STATIONS = [
    (-0.802, 0.100, 0.010, 0.010, 0.010),
    (-0.796, 0.100, 0.026, 0.024, 0.026),   # blunt nose pad
    (-0.780, 0.101, 0.032, 0.028, 0.032),
    (-0.755, 0.102, 0.038, 0.031, 0.035),   # long, narrow muzzle, whisker pads
    (-0.725, 0.104, 0.040, 0.034, 0.037),
    (-0.695, 0.108, 0.044, 0.039, 0.041),
    (-0.665, 0.113, 0.055, 0.050, 0.047),   # stop, orbits
    (-0.630, 0.116, 0.064, 0.058, 0.054),   # zygomatic arches behind the eyes
    (-0.595, 0.114, 0.068, 0.063, 0.060),   # braincase
    (-0.560, 0.106, 0.068, 0.066, 0.065),
    (-0.525, 0.096, 0.067, 0.068, 0.069),   # occiput / throat
    (-0.490, 0.086, 0.068, 0.071, 0.073),   # long neck
    (-0.450, 0.076, 0.077, 0.081, 0.084),
    (-0.390, 0.058, 0.104, 0.108, 0.110),
    (-0.320, 0.040, 0.132, 0.136, 0.140),   # shoulders
    (-0.240, 0.026, 0.156, 0.160, 0.166),
    (-0.150, 0.018, 0.168, 0.170, 0.176),   # chest, deepest
    (-0.050, 0.016, 0.166, 0.166, 0.170),
    (0.060, 0.018, 0.152, 0.150, 0.150),
    (0.180, 0.022, 0.126, 0.122, 0.120),
    (0.300, 0.026, 0.094, 0.090, 0.086),
    (0.400, 0.028, 0.068, 0.064, 0.060),    # pelvis
    (0.490, 0.030, 0.050, 0.044, 0.040),
    (0.570, 0.032, 0.036, 0.030, 0.026),    # tail base, hind flippers attach
    (0.640, 0.034, 0.020, 0.016, 0.014),
    (0.690, 0.035, 0.008, 0.007, 0.006),
    (0.700, 0.035, 0.0, 0.0, 0.0),
]


def _catmull(p0, p1, p2, p3, t):
    t2, t3 = t * t, t * t * t
    return tuple(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3)
                 for a, b, c, d in zip(p0, p1, p2, p3))


def _resample(rows, per=4):
    out = []
    n = len(rows)
    for i in range(n - 1):
        p0, p1, p2, p3 = rows[max(i - 1, 0)], rows[i], rows[i + 1], rows[min(i + 2, n - 1)]
        for k in range(per):
            out.append(_catmull(p0, p1, p2, p3, k / per))
    out.append(rows[-1])
    return out


# face relief: (centre, radius, amplitude) gaussian bumps (+) and dents (-) on the head, mirrored in x
EYE_Y, EYE_Z, EYE_R = -0.655, 0.130, 0.023
FACE_BUMPS = [
    ((0.036, -0.764, 0.093), 0.021, 0.012),    # whisker pads, swollen either side of the muzzle
    ((0.050, EYE_Y, EYE_Z), 0.019, -0.011),    # orbit: the eye sits deep in a socket
    ((0.040, -0.662, 0.153), 0.014, 0.006),    # brow ridge over the eye
    ((0.000, -0.620, 0.172), 0.028, 0.006),    # domed forehead behind the stop
    ((0.056, -0.625, 0.096), 0.022, 0.006),    # cheek / zygomatic arch below and behind the eye
    ((0.000, -0.745, 0.066), 0.020, 0.004),    # chin
    ((0.011, -0.800, 0.106), 0.0055, -0.006),  # nostrils
]


def face_relief(x, y, z):
    d = 0.0
    if y > -0.55:
        return d
    for (cx, cy, cz), r, a in FACE_BUMPS:
        for sx in ((-1, 1) if cx else (1,)):
            q = (x - sx * cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2
            d += a * math.exp(-q / (r * r))
    return d


def loft_body(sides=48):
    """Closed loft through STATIONS with egg-shaped (ellipse, fuller below) cross-sections,
    plus the face relief on the head."""
    bm = bmesh.new()
    rows = _resample(STATIONS[:12], 6)[:-1] + _resample(STATIONS[11:], 4)
    rings = []
    for (y, zc, hw, hu, hd) in rows:
        if hw <= 1e-5:
            rings.append([bm.verts.new((0, y, zc))])
            continue
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            s, c = math.sin(a), math.cos(a)
            h = hu if s > 0 else hd
            # slight bulge of the flanks below the midline (egg section, never a box)
            w = hw * (1.0 + 0.04 * max(0.0, -s) * (1 - abs(s)))
            px, pz = c * w, zc + s * h
            if y < -0.55:
                nx, nz = c * h, s * w                     # ellipse normal in the ring plane
                ln = math.hypot(nx, nz) or 1.0
                dd = face_relief(px, y, pz)
                px, pz = px + nx / ln * dd, pz + nz / ln * dd
            ring.append(bm.verts.new((px, y, pz)))
        rings.append(ring)
    _skin(bm, rings, sides)
    return bm


def _skin(bm, rings, sides):
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for k in range(sides):
                bm.faces.new([a[0], b[(k + 1) % sides], b[k]])
        elif len(b) == 1:
            for k in range(sides):
                bm.faces.new([a[k], a[(k + 1) % sides], b[0]])
        else:
            for k in range(sides):
                bm.faces.new([a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]])
    if len(rings[0]) > 1:
        bm.faces.new(list(reversed(rings[0])))
    if len(rings[-1]) > 1:
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


TE_HALF = 0.006   # trailing edge kept a little thicker than the fuse voxel so it stays solid


def _naca(x, th):
    return 5 * th * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1036 * x ** 4)


def foil(stations, n_chord=10):
    """Aerofoil loft. stations: (leading-edge point, chord vector LE->TE, thickness normal, thickness ratio).
    Each section has a rounded, thick leading edge tapering to a thin trailing edge."""
    bm = bmesh.new()
    xs = [(1 - math.cos(math.pi * i / n_chord)) / 2 for i in range(n_chord + 1)]   # cosine spacing
    rings = []
    for le, ch, nrm, th in stations:
        le, ch, nrm = Vector(le), Vector(ch), Vector(nrm).normalized()
        c = ch.length
        if c < 1e-5:
            rings.append([bm.verts.new(le)])
            continue
        top = [le + ch * x + nrm * max(_naca(x, th) * c, TE_HALF) for x in xs]
        bot = [le + ch * x - nrm * max(_naca(x, th) * c, TE_HALF) for x in xs]
        loop = top + list(reversed(bot[1:-1]))
        rings.append([bm.verts.new(p) for p in loop])
    _skin(bm, rings, 2 * n_chord)
    return bm


def _smooth_rows(rows, per=3):
    """Catmull-Rom between flipper stations given as flat tuples."""
    flat = [tuple(le) + tuple(ch) + tuple(nr) + (th,) for le, ch, nr, th in rows]
    out = _resample(flat, per)
    return [(r[0:3], r[3:6], r[6:9], r[9]) for r in out]


def fore_flipper(sx):
    """Long otariid-like fore-flipper, out to the side, swept back and a little down, a tapered
    paddle with a thick leading edge and a rounded tip (span ~0.42, root chord ~0.16)."""
    rows = []
    # span parameter: root inside the shoulder -> tip
    spec = [  # (x, y_le, z, chord, thickness ratio, nose-down twist)
        (0.08, -0.300, -0.040, 0.175, 0.34, 0.25),
        (0.16, -0.288, -0.075, 0.178, 0.28, 0.25),
        (0.24, -0.268, -0.105, 0.176, 0.21, 0.20),
        (0.32, -0.240, -0.128, 0.168, 0.16, 0.16),
        (0.40, -0.205, -0.146, 0.152, 0.13, 0.12),
        (0.46, -0.170, -0.158, 0.128, 0.12, 0.10),
        (0.505, -0.135, -0.166, 0.094, 0.12, 0.08),   # rounded tip: the chord closes on its middle
        (0.532, -0.105, -0.170, 0.052, 0.13, 0.06),
        (0.542, -0.085, -0.171, 0.0, 0.13, 0.06),
    ]
    for x, y, z, c, th, tw in spec:
        sweep = Vector((sx * 0.30, 1.0, 0.0)).normalized()   # chord runs back and a little outward
        ch = sweep * c
        ch.z = -c * 0.12 * (1 - tw)                          # slight incidence
        nrm = Vector((-sx * 0.25, 0.0, 1.0))                 # flat side faces up, tilted out
        rows.append(((sx * x, y, z), tuple(ch), tuple(nrm), th))
    return foil(_smooth_rows(rows[:-1], 3) + [rows[-1]])


def hind_flipper(sx):
    """Hind flipper trailing behind the tail, widening into a fan (span ~0.30)."""
    rows = []
    spec = [  # (y, x, z, chord, thickness)
        (0.520, 0.040, 0.010, 0.060, 0.55),
        (0.590, 0.056, 0.008, 0.068, 0.40),
        (0.680, 0.076, 0.006, 0.095, 0.24),
        (0.770, 0.098, 0.004, 0.135, 0.17),
        (0.850, 0.118, 0.002, 0.165, 0.14),
        (0.900, 0.128, 0.000, 0.170, 0.13),
        (0.925, 0.132, 0.000, 0.150, 0.13),
        (0.940, 0.134, 0.000, 0.0, 0.13),
    ]
    for y, x, z, c, th in spec:
        # chord runs across the flipper (inner edge -> outer edge), the flipper plane tilted 30 deg
        across = Vector((sx * 1.0, 0.0, -0.45)).normalized() * c
        nrm = Vector((sx * 0.45, 0.0, 1.0))
        le = Vector((sx * x, y, z)) - across * 0.45
        rows.append((tuple(le), tuple(across), tuple(nrm), th))
    return foil(_smooth_rows(rows[:-1], 3) + [rows[-1]], n_chord=8)


def body_parts(b):
    b.add(loft_body(), FLANK)
    for sx in (-1, 1):
        b.add(fore_flipper(sx), FLIP)
        b.add(hind_flipper(sx), FLIP)
        # hind flipper toe lobes: 5 short rounded digit tips on the trailing edge
        for k in range(5):
            t = k / 4.0
            p = Vector((sx * (0.072 + 0.122 * t), 0.922 + 0.010 * (1 - abs(2 * t - 1)), 0.024 - 0.054 * t))
            b.add(nh.ellipsoid(tuple(p), (0.015, 0.022, 0.007), subdivisions=2), FLIP)


def mouth_z(y):
    # gape line from under the nose pad back to below the front of the eye, curving down at its end
    t = (y + 0.796) / 0.10
    return 0.084 - 0.002 * t - 0.004 * max(0.0, t - 0.7) / 0.3


def paint(co, n, c):
    if c[0] < 0.15 and c[1] < 0.11:       # flippers stay dark
        return FLIP
    k = nh.smoothstep(-0.55, 0.15, n.z)
    col = nh.lerp(BELLY, FLANK, k)
    col = nh.lerp(col, BACK, nh.smoothstep(0.35, 0.9, n.z))
    col = nh.lerp(col, BACK, 0.22 * max(0.0, noise.noise(co * 7.0)))
    if co.y < -0.68:                      # darker muzzle
        col = nh.lerp(col, BACK, 0.2 * nh.smoothstep(-0.68, -0.74, co.y))
    if co.y < -0.780 and co.z > 0.088:    # bare nose pad on the blunt snout tip, nostrils darker
        k = nh.smoothstep(-0.790, -0.798, co.y) * (1 - nh.smoothstep(0.016, 0.024, abs(co.x))) * nh.smoothstep(0.090, 0.097, co.z)
        col = nh.lerp(col, (0.13, 0.10, 0.085), k)
        for sx in (-1, 1):
            q = math.hypot(co.x - sx * 0.011, (co.z - 0.106) * 0.8)
            col = nh.lerp(col, (0.02, 0.015, 0.012), 1 - nh.smoothstep(0.0035, 0.0060, q))
    for sx in (-1, 1):                    # darker bare ring round the eye
        q = math.sqrt((co.x - sx * 0.050) ** 2 + (co.y - EYE_Y) ** 2 + (co.z - EYE_Z) ** 2)
        col = nh.lerp(col, NOSE, 0.6 * (1 - nh.smoothstep(0.020, 0.030, q)))
    if -0.796 < co.y < -0.690 and abs(co.x) > 0.010:   # mouth line
        col = nh.lerp(col, NOSE, 1 - nh.smoothstep(0.0015, 0.0035, abs(co.z - mouth_z(co.y))))
    return col


def fuse_fine(b, voxel, smooth, smooth_factor, max_tris, head_y=-0.57, protect=4.0):
    """nh MeshBuilder.fuse adapted: same voxel remesh + smoothing + nearest-colour transfer, but the
    decimation spares the head (a vertex group), so the face keeps its relief while the body is
    reduced to the budget."""
    from mathutils.bvhtree import BVHTree
    import bpy
    src = b.bm
    src.normal_update()
    bmesh.ops.triangulate(src, faces=src.faces)
    col = b.col
    src.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(src)
    mesh = bpy.data.meshes.new("_fuse_src")
    src.to_mesh(mesh)
    obj = bpy.data.objects.new("_fuse_src", mesh)
    bpy.context.scene.collection.objects.link(obj)
    rem = obj.modifiers.new("remesh", "REMESH")
    rem.mode, rem.voxel_size, rem.adaptivity = "VOXEL", voxel, 0.0
    sm = obj.modifiers.new("smooth", "SMOOTH")
    sm.factor, sm.iterations = smooth_factor, smooth
    dg = bpy.context.evaluated_depsgraph_get()
    mesh2 = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    obj2 = bpy.data.objects.new("_fuse_dec", mesh2)
    bpy.context.scene.collection.objects.link(obj2)
    vg = obj2.vertex_groups.new(name="head")
    for v in mesh2.vertices:   # weight 1 = protected (inverted group below)
        vg.add([v.index], nh.smoothstep(head_y + 0.04, head_y - 0.02, v.co.y), "REPLACE")
    n = sum(len(p.vertices) - 2 for p in mesh2.polygons)
    print('FUSE remeshed tris', n)
    dec = obj2.modifiers.new("decimate", "DECIMATE")
    dec.decimate_type = "COLLAPSE"
    dec.ratio = min(1.0, max_tris / max(n, 1))
    dec.vertex_group = "head"
    dec.invert_vertex_group = True
    dec.vertex_group_factor = protect
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    out = bmesh.new()
    ev = obj2.evaluated_get(dg)
    out.from_mesh(ev.to_mesh())
    ev.to_mesh_clear()
    bpy.data.objects.remove(obj2)
    bpy.data.meshes.remove(mesh2)
    out_col = out.loops.layers.color.new("Col")
    for f in out.faces:
        f.smooth = True
        for l in f.loops:
            hit, _n, idx, _d = tree.find_nearest(l.vert.co)
            c = src.faces[idx].loops[0][col] if idx is not None else (0.5, 0.5, 0.5, 1)
            l[out_col] = (c[0], c[1], c[2], 1.0)
    src.free()
    return out


def build():
    b = nh.MeshBuilder()
    body_parts(b)
    fused = fuse_fine(b, voxel=0.0052, smooth=8, smooth_factor=0.5, max_tris=17500)
    col = fused.loops.layers.color.get("Col")
    fused.normal_update()
    for f in fused.faces:
        for l in f.loops:
            c = l[col]
            nc = paint(l.vert.co, l.vert.normal, (c[0], c[1], c[2]))
            l[col] = (nc[0], nc[1], nc[2], 1.0)
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    for sx in (-1, 1):
        # nostrils: two near-black comma slits on the nose pad, set on the surface (ray-cast)
        hit = tree.ray_cast(Vector((sx * 0.0115, -0.90, 0.106)), Vector((0, 1, 0)))[0]
        if hit is not None:
            mb.add(nh.ellipsoid(tuple(hit + Vector((0, 0.0012, 0))), (0.0055, 0.0018, 0.0038), subdivisions=2,
                                rotation=Matrix.Rotation(sx * 0.45, 3, "Y")), (0.015, 0.012, 0.01))
    mb.add(fused)
    for sx in (-1, 1):
        # enormous orbits: a large, all-dark glossy eye set deep in its socket, looking forward and out
        out = Vector((sx * 0.80, -0.42, 0.30)).normalized()
        cen = Vector((sx * 0.050, EYE_Y, EYE_Z)) - out * 0.012
        mb.add(nh.uv_ellipsoid(tuple(cen), (EYE_R, EYE_R, EYE_R * 0.88), segments=20, rings=12), (0.025, 0.02, 0.018))
        look = (out * 0.8 + Vector((0, -0.5, 0.1))).normalized()
        mb.add(nh.ellipsoid(tuple(cen + (look + Vector((0, 0, 0.45))).normalized() * EYE_R * 0.96),
                            (EYE_R * 0.15,) * 3, subdivisions=1), (0.92, 0.92, 0.9))   # catchlight
        # small rolled ear pinna behind the eye, pointing back and a little down (otariid ear),
        # its root sunk into the head
        mb.add(nh.tube([(sx * 0.050, -0.592, 0.146), (sx * 0.060, -0.580, 0.148), (sx * 0.067, -0.565, 0.146),
                        (sx * 0.071, -0.548, 0.141), (sx * 0.072, -0.538, 0.137)],
                       [0.0075, 0.0072, 0.0060, 0.0040, 0.0012], sides=10), (0.22, 0.16, 0.11))
        # whiskers: long pale vibrissae in rows on the whisker pad, sweeping back and down
        for row in range(3):
            for k in range(5):
                y0 = -0.778 + 0.012 * k
                z0 = 0.100 - 0.008 * row - 0.001 * k
                p0 = Vector((sx * (0.036 + 0.004 * row), y0, z0))
                ln = 0.055 + 0.012 * k + 0.008 * (2 - row)
                d = Vector((sx * 0.85, 0.42, -0.10 - 0.12 * row)).normalized()
                p1 = p0 + d * ln * 0.55 + Vector((0, 0, -0.004))
                p2 = p0 + d * ln + Vector((0, 0.004, -0.014))
                mb.add(nh.tube([tuple(p0), tuple(p1), tuple(p2)], [0.0016, 0.0011, 0.0], sides=3), WHISKER)
    obj = mb.to_object("AllodesmusKernensis")
    corners = [Vector(c) for c in obj.bound_box]
    c = sum(corners, Vector()) / 8
    for v in obj.data.vertices:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, "AllodesmusKernensis", background=(0.05, 0.18, 0.24),
           views=((35, 22), (-90, 6), (20, 70)), size=640)
