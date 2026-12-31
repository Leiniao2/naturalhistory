"""
Procedural Imagotaria downsi (early Late Miocene odobenid, ~10-12 Ma, California and Mexico):
a sea-lion-shaped early walrus ~1.8 m long with enlarged (but not tusk-like) canines.
See tools/dossiers/animals/imagotaria_downsi.md.

This script also holds `build_fine(P)`, the fine pinniped builder used by the batch-09
pinniped scripts (Zalophus, Leptonychotes, Lobodon, Mirounga, Odobenus, Pontolis):
  * a lofted spindle body through stations (y, centre z, half-width, half-height up/down) with
    egg-shaped cross-sections and gaussian face relief (whisker pads, orbit sockets, brow, stop,
    cheeks, chin, nostrils) on a densely sampled head;
  * aerofoil flippers: otariid wings (long, out and back) or phocid paddles (short, clawed,
    held against the chest); hind flippers as fans with digit lobes (bilobed for phocids);
  * everything fused into one surface (voxel remesh) with a head-sparing decimation
    (acrophoca_longirostris.fuse_fine), repainted (countershading, spots, face paint);
  * crisp shells: eyes set in sockets with catchlights, nostrils, whiskers with pores,
    ear pinnae (otariids), claws, and species hooks for tusks etc.
The old nh_vg_pinniped builder is left untouched for its other users.
Faces -Y, pivot at the body centre (swimmer).

--rest: the hauled-out pose (ImagotariaDownsiRest.fbx, species.json restModel) - build_fine(P)'s
own opt-in "rest" swap (see build_fine below): fore/hind flippers folded in close against the
body from this script's own fore_rest/hind_rest dicts, the body loft itself unchanged.

Usage:
  blender --background --python tools/blender/imagotaria_downsi.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/ImagotariaDownsi.fbx (--rest: …Rest.fbx)
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import acrophoca_longirostris as AC  # noqa: E402  (loft skin, foils, resampler, fuse_fine only)
from mathutils import Matrix, Vector, noise  # noqa: E402

REST = "--rest" in sys.argv   # hauled-out pose (…Rest.fbx), opt-in: default behaviour unchanged
NAME = "ImagotariaDownsiRest" if REST else "ImagotariaDownsi"
DARK = (0.035, 0.03, 0.025)


# ---------------------------------------------------------------- body loft + face relief
def _relief(P, x, y, z):
    d = 0.0
    if y > P.get("face_y", -0.54):
        return d
    for (cx, cy, cz), r, a in P.get("bumps", []):
        rr = r if not isinstance(r, tuple) else None
        for sx in ((-1, 1) if cx else (1,)):
            if rr is not None:
                q = ((x - sx * cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) / (rr * rr)
            else:   # anisotropic (rx, ry, rz)
                q = ((x - sx * cx) / r[0]) ** 2 + ((y - cy) / r[1]) ** 2 + ((z - cz) / r[2]) ** 2
            d += a * math.exp(-q)
    m = P.get("mouth")
    if m and m[0] < y < m[2] and abs(x) > 0.006:
        d -= m[4] * math.exp(-((z - mouth_z(P, y)) / m[5]) ** 2)
    return d


def mouth_z(P, y):
    y0, z0, y1, z1 = P["mouth"][:4]
    t = (y - y0) / (y1 - y0)
    return z0 + (z1 - z0) * t


def loft_body(P, sides=56):
    st = P["stations"]
    nh_ = P.get("head_rows", 12)
    rows = AC._resample(st[:nh_ + 1], P.get("head_per", 6))[:-1] + AC._resample(st[nh_:], 4)
    bm = bmesh.new()
    rings = []
    fy = P.get("face_y", -0.54)
    for (y, zc, hw, hu, hd) in rows:
        if hw <= 1e-5:
            rings.append([bm.verts.new((0, y, zc))])
            continue
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            s, c = math.sin(a), math.cos(a)
            h = hu if s > 0 else hd
            w = hw * (1.0 + P.get("flank_bulge", 0.05) * max(0.0, -s) * (1 - abs(s)))
            px, pz = c * w, zc + s * h
            if y < fy:
                nx, nz = c * h, s * w
                ln = math.hypot(nx, nz) or 1.0
                dd = _relief(P, px, y, pz)
                px, pz = px + nx / ln * dd, pz + nz / ln * dd
            ring.append(bm.verts.new((px, y, pz)))
        rings.append(ring)
    AC._skin(bm, rings, sides)
    return bm


# ---------------------------------------------------------------- flippers
_ALLO_FORE = [  # allodesmus otariid wing: (x, y_le, z, chord, thickness, twist)
    (0.08, -0.300, -0.040, 0.175, 0.34),
    (0.16, -0.288, -0.075, 0.178, 0.28),
    (0.24, -0.268, -0.105, 0.176, 0.21),
    (0.32, -0.240, -0.128, 0.168, 0.16),
    (0.40, -0.205, -0.146, 0.152, 0.13),
    (0.46, -0.170, -0.158, 0.128, 0.12),
    (0.505, -0.135, -0.166, 0.094, 0.12),
    (0.532, -0.105, -0.170, 0.052, 0.13),
    (0.542, -0.085, -0.171, 0.0, 0.13),
]


def fore_otariid(P, sx):
    """Long otariid fore-flipper (wing): out, back and down from the shoulder; thick rounded
    leading edge, tapering trailing edge, rounded tip. P['fore'] = dict(root, span, chord, sweep, droop)."""
    F = P["fore"]
    rx, ry, rz = F["root"]
    s, ck = F.get("span", 1.0), F.get("chord", 1.0)
    sw, dr = F.get("sweep", 1.0), F.get("droop", 1.0)
    rows = []
    for x, y, z, c, th in _ALLO_FORE:
        px = rx + (x - 0.08) * s
        py = ry + (y + 0.300) * s * sw
        pz = rz + (z + 0.040) * s * dr
        sweep = Vector((sx * 0.30, 1.0, 0.0)).normalized()
        ch = sweep * (c * ck)
        ch.z = -c * ck * 0.10
        nrm = Vector((-sx * 0.25, 0.0, 1.0))
        rows.append(((sx * px, py, pz), tuple(ch), tuple(nrm), th * F.get("thick", 1.0)))
    return AC.foil(AC._smooth_rows(rows[:-1], 3) + [rows[-1]], n_chord=10)


def _phocid_frame(P, sx):
    F = P["fore"]
    root = Vector((sx * F["root"][0], F["root"][1], F["root"][2]))
    tip = Vector((sx * F["tip"][0], F["tip"][1], F["tip"][2]))
    nrm = Vector((sx * 1.0, 0.0, -0.35)).normalized()
    axis = tip - root
    across = axis.cross(nrm).normalized()
    if across.y < 0:
        across = -across
    return root, tip, nrm, across


def fore_phocid(P, sx):
    """Short phocid fore-flipper: a clawed paddle held down and back against the chest."""
    F = P["fore"]
    root, tip, nrm, across = _phocid_frame(P, sx)
    axis = tip - root
    ck = F.get("chord", 1.0)
    spec = [(0.00, 0.070, 0.42), (0.20, 0.068, 0.32), (0.42, 0.072, 0.24), (0.62, 0.078, 0.19),
            (0.76, 0.072, 0.17), (0.87, 0.056, 0.16), (0.94, 0.036, 0.16), (0.985, 0.014, 0.16), (1.00, 0.0, 0.16)]
    rows = []
    for t, c, th in spec:
        centre = root + axis * t
        le = centre - across * (c * ck * 0.40)
        rows.append((tuple(le), tuple(across * c * ck), tuple(nrm), th))
    return AC.foil(AC._smooth_rows(rows[:-1], 3) + [rows[-1]], n_chord=8)


def _hind_frame(P, sx):
    H = P["hind"]
    along = Vector((sx * H.get("spread", 0.22), 1.0, H.get("rise", -0.03))).normalized()
    across = Vector((sx * 1.0, 0.0, -H.get("tilt", 0.85))).normalized()
    across = (across - along * across.dot(along)).normalized()
    nrm = along.cross(across).normalized()
    if nrm.z < 0:
        nrm = -nrm
    root = Vector((sx * H["root"][0], H["root"][1], H["root"][2]))
    return along, across, nrm, root


def hind_flipper(P, sx):
    """Hind flipper trailing behind: narrow ankle widening into a fan (length L, fan width W)."""
    H = P["hind"]
    along, across, nrm, root = _hind_frame(P, sx)
    L, W = H["length"], H["width"]
    spec = [(0.00, 0.37, 0.55), (0.16, 0.39, 0.42), (0.36, 0.48, 0.28), (0.56, 0.65, 0.19),
            (0.72, 0.83, 0.15), (0.86, 0.97, 0.13), (0.94, 1.0, 0.12), (0.99, 0.93, 0.12), (1.0, 0.0, 0.12)]
    rows = []
    for d, c, th in spec:
        centre = root + along * (d * L)
        cw = W * c * (H.get("ankle", 1.0) if d < 0.4 else 1.0)
        le = centre - across * (cw * 0.5)
        rows.append((tuple(le), tuple(across * cw), tuple(nrm), th * H.get("thick", 1.0)))
    return AC.foil(AC._smooth_rows(rows[:-1], 3) + [rows[-1]], n_chord=8)


def hind_toes(P, b, sx, col):
    """Five digit lobes on the trailing edge. bilobe>0: the outer digits (I, V) longest (phocids);
    otariids have long, near-equal cartilage flaps beyond the toes."""
    H = P["hind"]
    along, across, nrm, root = _hind_frame(P, sx)
    L, W = H["length"], H["width"]
    for k in range(5):
        u = k / 4.0 - 0.5
        reach = L * (H.get("toe", 0.07) + H.get("bilobe", 0.16) * (abs(u) * 2) ** 1.6)
        base = root + along * (L * 0.88) + across * (u * W * 0.86)
        pts = [tuple(base + along * (reach * i / 5)) for i in range(6)]
        r0 = W * 0.095
        b.add(nh.tube(pts, [r0, r0 * 0.96, r0 * 0.92, r0 * 0.85, r0 * 0.7, r0 * 0.4], sides=8,
                      scale_xy=(1.0, 0.42)), col)


# ---------------------------------------------------------------- paint
def paint(P, co, n, base):
    back, flank, belly, flip = P["back"], P["flank"], P["belly"], P["flip"]
    if abs(base[0] - P["_flipkey"][0]) < 0.004 and abs(base[2] - P["_flipkey"][2]) < 0.004:
        col = flip
        f = P.get("paint_flip")
        return f(co, n, col) if f else col
    k = nh.smoothstep(P.get("belly_lo", -0.55), P.get("belly_hi", 0.15), n.z)
    col = nh.lerp(belly, flank, k)
    col = nh.lerp(col, back, nh.smoothstep(0.35, 0.9, n.z))
    col = nh.lerp(col, back, P.get("mottle", 0.15) * max(0.0, noise.noise(co * 6.0)))
    sp = P.get("spots")
    if sp:   # (colour, frequency, threshold lo, hi, strength, only-on-pale)
        c2, fq, lo, hi, st, pale = sp
        v = noise.noise(co * fq + Vector((3.1, 1.7, 5.3)))
        w = st * nh.smoothstep(lo, hi, v)
        if pale:
            w *= 1.0 - 0.6 * nh.smoothstep(0.4, 0.9, n.z)
        col = nh.lerp(col, c2, w)
    if co.y < P.get("face_y", -0.54):
        col = face_paint(P, co, n, col)
    f = P.get("paint_extra")
    if f:
        col = f(co, n, col)
    return col


def face_paint(P, co, n, col):
    x, y, z = abs(co.x), co.y, co.z
    ex, ey, ez, er = P["eye"][:4]
    de = math.sqrt((x - ex) ** 2 + (y - ey) ** 2 + (z - ez) ** 2)
    col = nh.lerp(col, P.get("eye_ring", (0.10, 0.08, 0.07)), P.get("eye_ring_k", 0.7) * (1 - nh.smoothstep(er * 1.0, er * 1.6, de)))
    pad = P.get("pad")   # whisker pad (centre, radii, colour, strength)
    if pad:
        (px, py, pz), (rx, ry, rz), pc, ps = pad
        dp = math.sqrt(((x - px) / rx) ** 2 + ((y - py) / ry) ** 2 + ((z - pz) / rz) ** 2)
        col = nh.lerp(col, pc, ps * (1 - nh.smoothstep(0.7, 1.2, dp)))
    nz = P.get("nose_paint")   # (y front limit, z min, colour)
    if nz and y < nz[0] and z > nz[1]:
        col = nh.lerp(col, nz[2], 0.85 * nh.smoothstep(nz[0], nz[0] - 0.006, y))
    m = P.get("mouth")
    if m and m[0] < y < m[2] and x > 0.006:
        g = 1 - nh.smoothstep(m[5] * 0.5, m[5] * 1.1, abs(z - mouth_z(P, y)))
        col = nh.lerp(col, DARK, 0.75 * g)
    eh = P.get("ear_hole")
    if eh:
        da = math.sqrt((x - eh[0]) ** 2 + (y - eh[1]) ** 2 + (z - eh[2]) ** 2)
        col = nh.lerp(col, DARK, 1 - nh.smoothstep(0.0025, 0.0045, da))
    return col


# ---------------------------------------------------------------- crisp shells
def _on_surface(tree, p, d, back=0.08):
    hit = tree.ray_cast(Vector(p) - Vector(d).normalized() * back, Vector(d).normalized())[0]
    return hit


def add_eyes(P, mb, tree):
    ex, ey, ez, er = P["eye"][:4]
    outv = P.get("eye_out", (0.80, -0.45, 0.30))
    sink = P.get("eye_sink", 0.62)
    for sx in (-1, 1):
        out = Vector((sx * outv[0], outv[1], outv[2])).normalized()
        hit = tree.ray_cast(Vector((sx * ex, ey, ez)) + out * 0.1, -out)[0]
        surf = hit if hit is not None else Vector((sx * ex, ey, ez))
        cen = surf - out * er * sink
        mb.add(nh.uv_ellipsoid(tuple(cen), (er, er, er * 0.9), segments=20, rings=12), P.get("eye_col", (0.03, 0.025, 0.02)))
        look = (out * 0.8 + Vector((0, -0.5, 0.1))).normalized()
        mb.add(nh.ellipsoid(tuple(cen + (look + Vector((0, 0, 0.45))).normalized() * er * 0.97),
                            (er * 0.13,) * 3, subdivisions=1), (0.92, 0.92, 0.9))


def add_nostrils(P, mb, tree):
    N = P.get("nostrils")
    if not N:
        return
    (nx, ny, nz), d, size, ang = N   # centre (x mirrored), cast direction, (a, b, c) radii, slit tilt
    for sx in (-1, 1):
        dv = Vector((d[0] * sx, d[1], d[2])).normalized()
        hit = _on_surface(tree, (sx * nx, ny, nz), dv)
        if hit is not None:
            rot = Matrix.Rotation(ang[0], 3, "X") @ Matrix.Rotation(sx * ang[1], 3, "Y") @ Matrix.Rotation(sx * ang[2], 3, "Z")
            mb.add(nh.ellipsoid(tuple(hit + dv * size[1] * 0.3), size, subdivisions=2, rotation=rot), (0.012, 0.01, 0.008))


def add_whiskers(P, mb, tree):
    W = P.get("whiskers")
    if not W:
        return
    for sx in (-1, 1):
        for row in range(W["rows"]):
            for k in range(W["cols"]):
                x0, y0, z0 = W["origin"]
                p0 = Vector((sx * (x0 + W.get("dx", 0.003) * row + W.get("dxk", 0.0) * k),
                             y0 + W["dy"] * k, z0 - W["dz"] * row - W.get("dzk", 0.0) * k))
                hit = tree.ray_cast(p0 + Vector((sx * 0.05, 0, 0)), Vector((-sx, 0, 0)))[0]
                if hit is not None:
                    p0 = hit + Vector((-sx * 0.0015, 0, 0))
                ln = W["len"] * (1 + W.get("grow", 0.12) * k) * (1 + 0.08 * (W["rows"] - 1 - row))
                j = W.get("jitter", 0.0)   # deterministic scatter so the whiskers don't read as a comb
                h1, h2 = math.sin(row * 12.9898 + k * 78.233 + sx) * 43758.5453, math.sin(row * 39.3468 + k * 11.135 - sx) * 24634.6345
                h1, h2 = h1 - math.floor(h1) - 0.5, h2 - math.floor(h2) - 0.5
                d = Vector((sx * W.get("out", 0.85), W.get("back", 0.42) + j * h1, -W.get("down", 0.08) - 0.10 * row + j * h2)).normalized()
                ln *= 1.0 + j * 0.6 * h1
                p1 = p0 + d * ln * 0.55 + Vector((0, 0, -ln * W.get("droop", 0.05)))
                p2 = p0 + d * ln + Vector((0, ln * 0.06, -ln * W.get("droop", 0.05) * 3))
                r = W.get("r", 0.0014)
                mb.add(nh.tube([tuple(p0), tuple(p1), tuple(p2)], [r, r * 0.7, 0.0], sides=W.get("sides", 3)), W.get("col", (0.86, 0.82, 0.72)))
                if W.get("pores", True) and hit is not None:
                    mb.add(nh.ellipsoid(tuple(hit + Vector((sx * 0.0003, 0, 0))), (r * 1.1,) * 3, subdivisions=1), W.get("pore_col", DARK))


def add_ears(P, mb):
    E = P.get("ear")
    if not E:
        return
    pts, rads, col = E
    for sx in (-1, 1):
        mb.add(nh.tube([(sx * p[0], p[1], p[2]) for p in pts], rads, sides=10), col)


def add_claws(P, mb):
    F = P["fore"]
    if F.get("kind") != "phocid" or not F.get("claws", True):
        return
    for sx in (-1, 1):
        root, tip, nrm, across = _phocid_frame(P, sx)
        axis = (tip - root).normalized()
        ck = F.get("chord", 1.0)
        for k in range(5):
            u = (k - 1.6) / 4.0
            p0 = root + (tip - root) * (0.90 - 0.07 * abs(u * 2)) + across * (u * 0.050 * ck) + nrm * 0.004
            p1 = p0 + axis * 0.022 * ck
            mb.add(nh.tube([tuple(p0), tuple(p1)], [0.0040 * ck, 0.0], sides=5), F.get("claw_col", (0.07, 0.06, 0.05)))


# ---------------------------------------------------------------- pose + build
def pose(P, co):
    nl = P.get("neck_lift")
    if not nl:
        return co
    amt, y0, y1 = nl
    t = min(1.0, max(0.0, (y0 - co.y) / (y0 - y1)))
    t = t * t * (3 - 2 * t)
    return Vector((co.x, co.y, co.z + amt * t))


def build_fine(P):
    # REST (hauled-out pose, <Model>Rest.fbx, species.json restModel): opt-in, species-supplied
    # alternate flipper poses swapped in under the same "fore"/"hind" keys that fore_otariid /
    # fore_phocid / hind_flipper / hind_toes / add_claws already read, so no other change is
    # needed here - a species with no fore_rest/hind_rest set just keeps its normal flippers.
    if P.get("rest"):
        if "fore_rest" in P:
            P["fore"] = P["fore_rest"]
        if "hind_rest" in P:
            P["hind"] = P["hind_rest"]
    flipkey = (0.5123, 0.5, 0.4877)
    P["_flipkey"] = flipkey
    b = nh.MeshBuilder()
    b.add(loft_body(P, P.get("sides", 56)), (0.5, 0.5, 0.5))
    for sx in (-1, 1):
        b.add(fore_otariid(P, sx) if P["fore"].get("kind", "otariid") == "otariid" else fore_phocid(P, sx), flipkey)
        b.add(hind_flipper(P, sx), flipkey)
        hind_toes(P, b, sx, flipkey)
    if P.get("extra_parts"):
        P["extra_parts"](b)
    fused = AC.fuse_fine(b, voxel=P.get("voxel", 0.0052), smooth=P.get("smooth", 6), smooth_factor=0.5,
                         max_tris=P.get("tris", 14000), head_y=P.get("head_y", -0.55), protect=P.get("protect", 4.0))
    col = fused.loops.layers.color.get("Col")
    fused.normal_update()
    for f in fused.faces:
        for l in f.loops:
            c = l[col]
            nc = paint(P, l.vert.co, l.vert.normal, (c[0], c[1], c[2]))
            l[col] = (nc[0], nc[1], nc[2], 1.0)
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    add_nostrils(P, mb, tree)
    mb.add(fused)
    add_eyes(P, mb, tree)
    add_whiskers(P, mb, tree)
    add_ears(P, mb)
    add_claws(P, mb)
    if P.get("extra_shells"):
        P["extra_shells"](mb, tree)
    obj = mb.to_object(P["name"], roughness=P.get("roughness", 0.55))
    for v in obj.data.vertices:
        v.co = pose(P, v.co)
    corners = [Vector(c) for c in obj.bound_box]
    c = sum(corners, Vector()) / 8
    for v in obj.data.vertices:
        v.co -= c
    return obj


def run_fine(P):
    nh.run(lambda: build_fine(P), P["name"], background=(0.05, 0.18, 0.24),
           views=((35, 22), (-90, 6), (20, 70)), size=640)


# ---------------------------------------------------------------- Imagotaria downsi
# sea-lion build, snout tip y=-0.80, tail tip +0.66; hind flippers to ~+0.98 (total ~1.8 units)
# (y, centre z, half-width, half-height up, half-height down)
STATIONS = [
    (-0.803, 0.098, 0.006, 0.006, 0.006),
    (-0.798, 0.098, 0.022, 0.020, 0.022),   # nose pad
    (-0.786, 0.098, 0.033, 0.028, 0.035),
    (-0.765, 0.099, 0.043, 0.033, 0.042),   # muzzle, whisker pads (deep, swollen)
    (-0.738, 0.101, 0.046, 0.036, 0.043),
    (-0.708, 0.105, 0.047, 0.040, 0.041),
    (-0.678, 0.110, 0.053, 0.048, 0.046),   # stop, orbits
    (-0.645, 0.113, 0.063, 0.057, 0.053),   # zygomatic arches
    (-0.610, 0.112, 0.068, 0.063, 0.060),   # braincase
    (-0.575, 0.105, 0.069, 0.067, 0.066),
    (-0.540, 0.096, 0.070, 0.070, 0.071),   # occiput / throat
    (-0.500, 0.085, 0.074, 0.076, 0.078),   # neck
    (-0.455, 0.073, 0.086, 0.088, 0.092),
    (-0.390, 0.055, 0.112, 0.114, 0.118),
    (-0.320, 0.038, 0.138, 0.140, 0.146),   # shoulders
    (-0.240, 0.025, 0.158, 0.160, 0.168),
    (-0.150, 0.018, 0.166, 0.166, 0.174),   # chest, deepest
    (-0.050, 0.017, 0.162, 0.160, 0.166),
    (0.060, 0.019, 0.146, 0.142, 0.144),
    (0.180, 0.023, 0.118, 0.114, 0.112),
    (0.300, 0.027, 0.086, 0.082, 0.078),
    (0.400, 0.029, 0.062, 0.058, 0.054),    # pelvis
    (0.480, 0.031, 0.045, 0.040, 0.036),
    (0.550, 0.033, 0.031, 0.026, 0.023),    # tail base
    (0.610, 0.034, 0.017, 0.014, 0.012),
    (0.650, 0.035, 0.006, 0.005, 0.005),
    (0.660, 0.035, 0.0, 0.0, 0.0),
]
EYE = (0.048, -0.676, 0.124, 0.0215)
P = dict(
    name=NAME, stations=STATIONS, head_rows=11, face_y=-0.53, head_y=-0.54,
    bumps=[
        ((0.034, -0.770, 0.088), (0.021, 0.028, 0.019), 0.013),   # whisker pads
        ((EYE[0], EYE[1], EYE[2]), 0.014, -0.004),                # orbit socket
        ((0.038, -0.680, 0.146), (0.016, 0.014, 0.010), 0.006),   # brow over the eye
        ((0.000, -0.700, 0.143), (0.014, 0.020, 0.010), -0.003),  # stop
        ((0.000, -0.620, 0.170), 0.028, 0.006),                   # forehead
        ((0.055, -0.632, 0.095), 0.022, 0.006),                   # cheek
        ((0.000, -0.748, 0.067), 0.020, 0.004),                   # chin
        ((0.030, -0.748, 0.078), (0.012, 0.016, 0.010), 0.004),   # canine bulge in the upper lip
    ],
    mouth=(-0.792, 0.085, -0.690, 0.080, 0.0022, 0.0035),
    eye=EYE, eye_out=(0.80, -0.42, 0.30), eye_sink=0.78,
    nostrils=((0.0105, -0.800, 0.104), (0, 1, 0), (0.0050, 0.0016, 0.0035), (0.0, 0.45, 0.0)),
    nose_paint=(-0.794, 0.088, (0.06, 0.05, 0.045)),
    pad=((0.034, -0.770, 0.090), (0.016, 0.024, 0.016), (0.28, 0.21, 0.15), 0.45),
    whiskers=dict(rows=5, cols=6, origin=(0.034, -0.788, 0.100), dy=0.0085, dz=0.0062, len=0.062, grow=0.15, back=0.45, down=0.04, r=0.0010, jitter=0.35, col=(0.80, 0.76, 0.66)),
    ear=([(0.056, -0.594, 0.140), (0.067, -0.585, 0.145), (0.077, -0.573, 0.146), (0.084, -0.560, 0.143), (0.088, -0.550, 0.139)],
         [0.0085, 0.0088, 0.0072, 0.0046, 0.0012], (0.27, 0.20, 0.14)),
    fore=dict(kind="otariid", root=(0.08, -0.310, -0.040), span=0.95, chord=0.95, sweep=1.0, droop=1.0),
    hind=dict(root=(0.035, 0.540, 0.030), length=0.34, width=0.15, spread=0.20, tilt=0.55, toe=0.10, bilobe=0.04),
    # REST: the otariid wing fore-flipper folded down close against the flank (shorter span, less
    # swept back, curled down) instead of held out, hind flippers brought together (same recipe as
    # zalophus_californianus.py/pontolis_magnus.py's otariid-type rest flippers)
    fore_rest=dict(kind="otariid", root=(0.08, -0.310, -0.040), span=0.50, chord=0.81, sweep=0.45, droop=2.0),
    hind_rest=dict(root=(0.035, 0.540, 0.030), length=0.34, width=0.15, spread=0.05, tilt=0.75, toe=0.10, bilobe=0.04),
    rest=REST,
    back=(0.17, 0.12, 0.085), flank=(0.30, 0.22, 0.15), belly=(0.52, 0.42, 0.31), flip=(0.13, 0.10, 0.075),
    voxel=0.0050, tris=11500,
)


# The enlarged canines stayed inside the closed mouth (no tusks; the upper lip is only fuller
# over the canine roots, see the 'canine bulge' bump), so no teeth are drawn.

if __name__ == "__main__":
    run_fine(P)
