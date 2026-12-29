"""
Procedural Acrophoca longirostris (Late Miocene, Pisco Formation of Peru and Bahia Inglesa
Formation of Chile) for map colonies (Swim style): the "swan-necked seal", a slender basal
monk seal (Monachinae). See tools/dossiers/animals/acrophoca_longirostris.md.

A true (earless) seal about 1.5-1.8 m long: a slim spindle body with round-egg cross-sections;
a long, thick neck (cervicals ~21% of the vertebral column against 17-19% in living seals) rising
to a long, low skull with a narrow pointed rostrum (skull ~17% of body length), large eyes
about 60% of the way back along the skull, no ear flaps; short phocid fore-flippers (a clawed
paddle held down and back against the chest); large hind flippers trailing behind the stubby
tail, each widening into a fan whose outer digits are longest (bilobed trailing edge), held in a
shallow V. Grey above, pale cream below with faint dark spots (colour inferred from monk and
leopard seals and the Commons life restoration).

Adapted from allodesmus_kernensis.py (lofted body, aerofoil flippers), with phocid limbs.
Faces -Y, pivot at the body centre (swimmer).

Usage:
  blender --background --python tools/blender/acrophoca_longirostris.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AcrophocaLongirostris.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

BACK = (0.26, 0.26, 0.28)
FLANK = (0.44, 0.43, 0.45)
BELLY = (0.78, 0.75, 0.68)
FLIP = (0.33, 0.32, 0.34)
CLAW = (0.07, 0.06, 0.05)
NOSE = (0.05, 0.045, 0.04)
WHISKER = (0.62, 0.60, 0.56)

# body stations: (y, centre z, half-width, half-height up, half-height down)
# snout tip y=-0.80, tail tip y=+0.53; hind flippers reach ~+0.80 (total ~1.6 units)
STATIONS = [
    (-0.809, 0.172, 0.004, 0.004, 0.004),
    (-0.806, 0.172, 0.013, 0.012, 0.014),   # blunt nose pad
    (-0.799, 0.171, 0.021, 0.019, 0.023),
    (-0.787, 0.170, 0.027, 0.025, 0.030),   # whisker pads (swollen by FACE_BUMPS)
    (-0.765, 0.170, 0.030, 0.028, 0.033),
    (-0.735, 0.171, 0.031, 0.030, 0.034),   # long, narrow rostrum
    (-0.705, 0.173, 0.035, 0.034, 0.037),
    (-0.676, 0.176, 0.043, 0.041, 0.041),   # stop, in front of the orbits
    (-0.648, 0.178, 0.054, 0.049, 0.045),   # orbits
    (-0.616, 0.178, 0.063, 0.055, 0.050),   # zygomatic arches
    (-0.586, 0.174, 0.065, 0.058, 0.054),   # braincase, widest part of the head
    (-0.556, 0.166, 0.062, 0.059, 0.058),   # occiput / throat
    (-0.520, 0.154, 0.060, 0.060, 0.062),   # long neck, rising to the head
    (-0.470, 0.130, 0.066, 0.068, 0.072),
    (-0.420, 0.106, 0.073, 0.075, 0.080),
    (-0.365, 0.080, 0.090, 0.092, 0.098),
    (-0.300, 0.054, 0.116, 0.118, 0.126),   # shoulders
    (-0.220, 0.038, 0.138, 0.140, 0.150),
    (-0.130, 0.030, 0.152, 0.152, 0.162),   # chest
    (-0.030, 0.028, 0.156, 0.155, 0.163),   # deepest, mid-trunk (plumper, as in the life restoration)
    (0.080, 0.030, 0.146, 0.144, 0.148),
    (0.190, 0.032, 0.124, 0.120, 0.124),
    (0.290, 0.036, 0.094, 0.090, 0.088),
    (0.370, 0.038, 0.068, 0.064, 0.060),    # pelvis
    (0.440, 0.040, 0.050, 0.044, 0.040),
    (0.490, 0.041, 0.034, 0.030, 0.027),    # tail base, hind flippers attach
    (0.520, 0.042, 0.016, 0.014, 0.012),
    (0.535, 0.042, 0.0, 0.0, 0.0),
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


# face relief (pre-pose coordinates): (centre, radius, amplitude) gaussian bumps (+) and dents (-),
# mirrored in x; measured on monk seal face photos (front: Monachus DSC_0274; side: Neomonachus on Oahu)
EYE_Y, EYE_Z, EYE_R = -0.646, 0.190, 0.0175
FACE_BUMPS = [
    ((0.024, -0.782, 0.159), 0.015, 0.012),    # whisker pads, swollen either side of the muzzle tip
    ((0.026, -0.758, 0.156), 0.014, 0.005),    # back of the pads, fading into the rostrum
    ((0.050, EYE_Y, EYE_Z), 0.016, -0.007),    # orbit: the eye sits in a shallow socket
    ((0.040, -0.652, 0.214), 0.012, 0.004),    # soft brow over the eye
    ((0.000, -0.684, 0.210), 0.012, -0.003),   # slight stop between forehead and rostrum
    ((0.000, -0.612, 0.228), 0.026, 0.004),    # rounded forehead
    ((0.054, -0.612, 0.160), 0.020, 0.005),    # cheek below and behind the eye
    ((0.000, -0.772, 0.140), 0.014, 0.003),    # chin, tucked under the pads
    ((0.0075, -0.806, 0.181), 0.0045, -0.004),  # nostrils on top of the nose pad
]


def face_relief(x, y, z):
    d = 0.0
    if y > -0.54:
        return d
    for (cx, cy, cz), r, a in FACE_BUMPS:
        for sx in ((-1, 1) if cx else (1,)):
            q = (x - sx * cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2
            d += a * math.exp(-q / (r * r))
    # the gape: a shallow groove from under the whisker pads back to below the eye
    if -0.79 < y < -0.635 and abs(x) > 0.008:
        d -= 0.0022 * math.exp(-((z - mouth_z(y)) / 0.0035) ** 2)
    return d


def loft_body(sides=48):
    """Closed loft through STATIONS with egg-shaped (ellipse, fuller below) cross-sections,
    plus the face relief on the head (denser rows on the head)."""
    bm = bmesh.new()
    rows = _resample(STATIONS[:13], 6)[:-1] + _resample(STATIONS[12:], 4)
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
            w = hw * (1.0 + 0.05 * max(0.0, -s) * (1 - abs(s)))   # flanks bulge a little low down
            px, pz = c * w, zc + s * h
            if y < -0.54:
                nx, nz = c * h, s * w
                ln = math.hypot(nx, nz) or 1.0
                dd = face_relief(px, y, pz)
                px, pz = px + nx / ln * dd, pz + nz / ln * dd
            ring.append(bm.verts.new((px, y, pz)))
        rings.append(ring)
    _skin(bm, rings, sides)
    return bm


TE_HALF = 0.0055


def _naca(x, th):
    return 5 * th * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1036 * x ** 4)


def foil(stations, n_chord=10):
    """Aerofoil loft. stations: (leading-edge point, chord vector LE->TE, thickness normal, thickness ratio)."""
    bm = bmesh.new()
    xs = [(1 - math.cos(math.pi * i / n_chord)) / 2 for i in range(n_chord + 1)]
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
    flat = [tuple(le) + tuple(ch) + tuple(nr) + (th,) for le, ch, nr, th in rows]
    out = _resample(flat, per)
    return [(r[0:3], r[3:6], r[6:9], r[9]) for r in out]


# fore-flipper axis: from the elbow (inside the chest) down, back and a little out to the tip
FORE_ROOT = Vector((0.085, -0.255, -0.075))
FORE_TIP = Vector((0.175, -0.010, -0.200))


def fore_flipper(sx):
    """Short phocid fore-flipper: a clawed paddle held down and back against the chest
    (free length ~0.19, ~12% of body length; widest at the digits, rounded tip)."""
    root = Vector((sx * FORE_ROOT.x, FORE_ROOT.y, FORE_ROOT.z))
    tip = Vector((sx * FORE_TIP.x, FORE_TIP.y, FORE_TIP.z))
    axis = tip - root
    # flat side faces out and a little down; chord runs across the paddle from the
    # leading (front/lower) edge to the trailing (rear/upper) edge
    nrm = Vector((sx * 1.0, 0.0, -0.35)).normalized()
    across = axis.cross(nrm).normalized()
    if across.y < 0:
        across = -across
    spec = [  # (t along the axis, chord, thickness ratio)
        (0.00, 0.070, 0.42),
        (0.20, 0.068, 0.32),
        (0.42, 0.072, 0.24),
        (0.62, 0.078, 0.19),   # digits spread: widest
        (0.76, 0.072, 0.17),
        (0.87, 0.056, 0.16),
        (0.94, 0.036, 0.16),
        (0.985, 0.014, 0.16),
        (1.00, 0.0, 0.16),
    ]
    rows = []
    for t, c, th in spec:
        centre = root + axis * t
        le = centre - across * (c * 0.40)
        rows.append((tuple(le), tuple(across * c), tuple(nrm), th))
    return foil(_smooth_rows(rows[:-1], 3) + [rows[-1]], n_chord=8)


def _hind_frame(sx):
    """Hind flipper: trailing behind, spread ~13 deg out from the midline, its plane tilted
    ~40 deg (outer edge down) as when the pair sweeps side to side."""
    along = Vector((sx * 0.22, 1.0, -0.03)).normalized()
    across = Vector((sx * 1.0, 0.0, -0.85)).normalized()
    across = (across - along * across.dot(along)).normalized()
    nrm = along.cross(across).normalized()
    if nrm.z < 0:
        nrm = -nrm
    return along, across, nrm


HIND_ROOT_Y = 0.470


def hind_flipper(sx):
    """Hind flipper ~0.30 long, ankle chord 0.05 widening to a 0.15 fan at the digits."""
    along, across, nrm = _hind_frame(sx)
    root = Vector((sx * 0.030, HIND_ROOT_Y, 0.040))
    spec = [  # (distance along, chord, thickness)
        (0.00, 0.055, 0.55),
        (0.05, 0.058, 0.42),
        (0.11, 0.072, 0.28),
        (0.17, 0.098, 0.19),
        (0.22, 0.125, 0.15),
        (0.26, 0.145, 0.13),
        (0.285, 0.150, 0.12),
        (0.300, 0.140, 0.12),
        (0.304, 0.0, 0.12),
    ]
    rows = []
    for d, c, th in spec:
        centre = root + along * d
        le = centre - across * (c * 0.5)
        rows.append((tuple(le), tuple(across * c), tuple(nrm), th))
    return foil(_smooth_rows(rows[:-1], 3) + [rows[-1]], n_chord=8)


def hind_toes(b, sx):
    """Five digit lobes on the trailing edge, the outer two (I and V) longest: a bilobed fan."""
    along, across, nrm = _hind_frame(sx)
    root = Vector((sx * 0.030, HIND_ROOT_Y, 0.040))
    for k in range(5):
        u = k / 4.0 - 0.5                      # -0.5 inner edge .. +0.5 outer edge
        reach = 0.020 + 0.050 * (abs(u) * 2) ** 1.6
        base = root + along * 0.270 + across * (u * 0.130)
        p = base + along * (reach * 0.5)
        n = 6
        pts = [tuple(base + along * (reach * i / (n - 1))) for i in range(n)]
        rad = [0.014, 0.0135, 0.013, 0.012, 0.010, 0.006]
        b.add(nh.tube(pts, rad, sides=8, scale_xy=(1.0, 0.45), ), FLIP)
        del p


def body_parts(b):
    b.add(loft_body(), FLANK)
    for sx in (-1, 1):
        b.add(fore_flipper(sx), FLIP)
        b.add(hind_flipper(sx), FLIP)
        hind_toes(b, sx)
    # lower jaw: a slim swell under the long rostrum
    b.add(nh.ellipsoid((0, -0.712, 0.146), (0.024, 0.074, 0.014), subdivisions=3), FLANK)


def mouth_z(y):
    """The gape line: just under the whisker pads, sloping down a little to below the eye."""
    return 0.151 - (y + 0.79) * 0.02


def paint(co, n, c):
    if abs(c[0] - FLIP[0]) < 0.03 and abs(c[2] - FLIP[2]) < 0.03:
        col = FLIP
        if co.z < -0.12 or co.y > 0.50:
            col = nh.lerp(FLIP, BACK, 0.4)
        return col
    k = nh.smoothstep(-0.55, 0.15, n.z)
    col = nh.lerp(BELLY, FLANK, k)
    col = nh.lerp(col, BACK, nh.smoothstep(0.35, 0.9, n.z))
    # faint dark spots, most visible on the pale flanks and throat
    sp = nh.smoothstep(0.30, 0.42, noise.noise(co * 22.0))
    col = nh.lerp(col, (0.15, 0.145, 0.15), 0.75 * sp * (1.0 - 0.6 * nh.smoothstep(0.3, 0.9, n.z)))
    col = nh.lerp(col, BACK, 0.18 * max(0.0, noise.noise(co * 6.0)))
    if co.y < -0.54:
        col = face_paint(co, n, col)
    return col


def face_paint(co, n, col):
    """Monk-seal face: darker rostrum top, a dark ring round the eye, black whisker-root dots in
    rows on the pale pads, a dark nose pad, the gape line and the ear hole."""
    x, y, z = abs(co.x), co.y, co.z
    if y < -0.68:   # rostrum a little darker above, pads paler below
        col = nh.lerp(col, BACK, 0.30 * nh.smoothstep(-0.1, 0.6, n.z))
    # dark eye ring (seals' wet, dark periocular skin)
    de = math.sqrt((x - 0.050) ** 2 + (y - EYE_Y) ** 2 + (z - EYE_Z) ** 2)
    col = nh.lerp(col, (0.13, 0.12, 0.12), 0.8 * (1 - nh.smoothstep(0.018, 0.028, de)))
    # whisker pads: paler, with rows of black whisker-root dots
    dp = math.sqrt(((x - 0.024) / 1.2) ** 2 + ((y + 0.772) / 1.8) ** 2 + (z - 0.158) ** 2)
    pad = 1 - nh.smoothstep(0.012, 0.020, dp)
    col = nh.lerp(col, nh.lerp(FLANK, BELLY, 0.5), 0.6 * pad)
    # nose pad: dark, wet, only round the nostrils on the top front of the tip
    if y < -0.796 and z > 0.170:
        col = nh.lerp(col, nh.lerp(BACK, NOSE, 0.5), 0.8 * nh.smoothstep(-0.796, -0.804, y) * nh.smoothstep(0.170, 0.178, z))
    # gape line
    if -0.79 < y < -0.636 and x > 0.008:
        g = 1 - nh.smoothstep(0.0015, 0.0035, abs(z - mouth_z(y)))
        col = nh.lerp(col, NOSE, 0.75 * g * nh.smoothstep(-0.636, -0.650, y))
    # ear hole: a small dark opening behind the eye, no flap
    da = math.sqrt((x - 0.060) ** 2 + (y + 0.592) ** 2 + (z - 0.184) ** 2)
    col = nh.lerp(col, NOSE, 1 - nh.smoothstep(0.0025, 0.0045, da))
    return col


NECK_LIFT = 0.065      # head raised on the long neck (swan-necked carriage)
ROSTRUM_STRETCH = 0.040


def head_pose(co):
    """Raise the head on the neck (bending only the neck, y -0.56..-0.34) and lengthen the
    rostrum in front of the orbits; applied to every vertex, so eyes and whiskers follow."""
    y = co.y
    t = min(1.0, max(0.0, (-0.34 - y) / 0.22))
    t = t * t * (3 - 2 * t)
    r = min(1.0, max(0.0, (-0.645 - y) / 0.155))
    return Vector((co.x, y - ROSTRUM_STRETCH * r, co.z + NECK_LIFT * t))


def fuse_fine(b, voxel, smooth, smooth_factor, max_tris, head_y=-0.55, protect=4.0):
    """nh MeshBuilder.fuse adapted (as in allodesmus_kernensis.py): voxel remesh + smoothing +
    nearest-colour transfer, but the decimation spares the head (a vertex group), so the face
    keeps its relief while the body is reduced to the budget."""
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
    from mathutils import Matrix
    from mathutils.bvhtree import BVHTree
    b = nh.MeshBuilder()
    body_parts(b)
    fused = fuse_fine(b, voxel=0.0050, smooth=6, smooth_factor=0.5, max_tris=14000)
    col = fused.loops.layers.color.get("Col")
    fused.normal_update()
    for f in fused.faces:
        for l in f.loops:
            c = l[col]
            nc = paint(l.vert.co, l.vert.normal, (c[0], c[1], c[2]))
            l[col] = (nc[0], nc[1], nc[2], 1.0)
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    for sx in (-1, 1):
        # nostrils: two near-black slits on top of the nose pad, angled into a V (set on the surface)
        # (seen from the front as the monk seal's V of comma-shaped slits)
        ndir = Vector((0, 1.0, -0.75)).normalized()
        hit = tree.ray_cast(Vector((sx * 0.0072, -0.806, 0.178)) - ndir * 0.05, ndir)[0]
        if hit is not None:
            rot = Matrix.Rotation(-0.65, 3, "X") @ Matrix.Rotation(sx * 0.40, 3, "Y")
            mb.add(nh.ellipsoid(tuple(hit + ndir * 0.0008), (0.0019, 0.0016, 0.0050), subdivisions=2,
                                rotation=rot), (0.015, 0.012, 0.01))
    mb.add(fused)
    for sx in (-1, 1):
        # large dark phocid eyes on the side of the head, looking out and well forward, in a socket
        out = Vector((sx * 0.80, -0.48, 0.30)).normalized()
        hit = tree.ray_cast(Vector((sx * 0.050, EYE_Y, EYE_Z)) + out * 0.08, -out)[0]
        surf = hit if hit is not None else Vector((sx * 0.050, EYE_Y, EYE_Z))
        cen = surf - out * 0.0115
        mb.add(nh.uv_ellipsoid(tuple(cen), (EYE_R, EYE_R, EYE_R * 0.9), segments=20, rings=12),
               (0.035, 0.028, 0.024))
        look = (out * 0.8 + Vector((0, -0.5, 0.1))).normalized()
        mb.add(nh.ellipsoid(tuple(cen + (look + Vector((0, 0, 0.45))).normalized() * EYE_R * 0.96),
                            (EYE_R * 0.11,) * 3, subdivisions=1), (0.92, 0.92, 0.9))   # catchlight
        # five dark claws at the fore-flipper digit tips
        root = Vector((sx * FORE_ROOT.x, FORE_ROOT.y, FORE_ROOT.z))
        tip = Vector((sx * FORE_TIP.x, FORE_TIP.y, FORE_TIP.z))
        axis = (tip - root).normalized()
        nrm = Vector((sx * 1.0, 0.0, -0.35)).normalized()
        across = axis.cross(nrm).normalized()
        if across.y < 0:
            across = -across
        for k in range(5):
            u = (k - 1.6) / 4.0
            p0 = root + (tip - root) * (0.90 - 0.07 * abs(u * 2)) + across * (u * 0.050) + nrm * 0.004
            p1 = p0 + axis * 0.020
            mb.add(nh.tube([tuple(p0), tuple(p1)], [0.0035, 0.0], sides=5), CLAW)
        # whiskers: pale vibrissae in rows on the pads, sweeping out, back and a little down
        for row in range(3):
            for k in range(5):
                p0 = Vector((sx * (0.028 + 0.003 * row), -0.792 + 0.0062 * k, 0.163 - 0.0055 * row))
                ln = 0.045 + 0.008 * k + 0.006 * (2 - row)
                d = Vector((sx * 0.85, 0.45, -0.05 - 0.12 * row)).normalized()
                p1 = p0 + d * ln * 0.55 + Vector((0, 0, -0.003))
                p2 = p0 + d * ln + Vector((0, 0.004, -0.010))
                mb.add(nh.tube([tuple(p0), tuple(p1), tuple(p2)], [0.0013, 0.0009, 0.0], sides=3), WHISKER)
                hit = tree.ray_cast(p0 + Vector((sx * 0.03, 0, 0)), Vector((-sx, 0, 0)))[0]
                if hit is not None:   # the black whisker-root pore on the pale pad
                    mb.add(nh.ellipsoid(tuple(hit + Vector((sx * -0.0004, 0, 0))), (0.0013, 0.0013, 0.0013), subdivisions=1), (0.05, 0.045, 0.04))
        # two eyebrow whiskers over each eye
        for k in range(2):
            p0 = Vector((sx * (0.040 + 0.006 * k), -0.656 + 0.008 * k, 0.212))
            p2 = p0 + Vector((sx * 0.018, 0.016, 0.004))
            mb.add(nh.tube([tuple(p0), tuple((p0 + p2) / 2 + Vector((0, 0, 0.0025))), tuple(p2)],
                           [0.0010, 0.0007, 0.0], sides=3), WHISKER)
    obj = mb.to_object("AcrophocaLongirostris")
    for v in obj.data.vertices:
        v.co = head_pose(v.co)
    corners = [Vector(c) for c in obj.bound_box]
    c = sum(corners, Vector()) / 8
    for v in obj.data.vertices:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, "AcrophocaLongirostris", background=(0.05, 0.18, 0.24),
           views=((35, 22), (-90, 6), (20, 70)), size=640)
