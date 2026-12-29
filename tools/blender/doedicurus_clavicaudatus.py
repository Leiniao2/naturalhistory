"""
Procedural Doedicurus clavicaudatus (Late Pleistocene of the Argentine and Uruguayan
pampas) for map colonies: the largest glyptodont, about 3.6 m long including the tail,
about 1.5 m tall, around 1.4 tonnes.

Measured on Burmeister's plate (Anales del Museo Publico de Buenos Aires, carapace and tail
in rear three-quarter view), Abel's 1908 reconstruction and Burian's restoration (side),
and Glyptodon / Glyptotherium mounts for the front and top
(tools/dossiers/animals/doedicurus_clavicaudatus.md):
  * a very high, rigid domed carapace about half the total length, highest a little in
    front of the middle, steep in front, a long slope behind; near-vertical sides down to
    a rim that stops about a seventh of the height above the ground and rises into
    notches over the head and the tail; smooth osteoderms (no rosettes);
  * a short, deep, blunt head with a bony head shield, carried low under the front notch;
  * short stout pillar legs, only the lower legs and broad clawed feet below the rim;
  * a tail as long as the carapace: 5 thick movable armour rings, then a long slim
    caudal tube that slopes down and swells into a flattened mace carrying big keratin
    spikes in sockets on its top, sides and end.
Dark brown (inferred). Faces -Y, pivot on the ground. Custom geometry here (the shared
nh_neo_armour ellipsoid shell reached the ground and its tail was a short stub).

Usage:
  blender --background --python tools/blender/doedicurus_clavicaudatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DoedicurusClavicaudatus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import glyptodon_clavipes as glyptodon  # noqa: E402  (rosette_shell)

NAME = "DoedicurusClavicaudatus"
SHELL = (0.30, 0.22, 0.15)
SHELL_PALE = (0.40, 0.31, 0.21)
SEAM = (0.16, 0.11, 0.07)
RIM = (0.22, 0.16, 0.11)
SKIN = (0.33, 0.27, 0.22)
BELLY = (0.25, 0.20, 0.16)
CAP = (0.36, 0.27, 0.18)
CLAW = (0.18, 0.15, 0.12)
SPIKE = (0.40, 0.33, 0.24)

# carapace (model units ~ metres)
RY, RX = 0.95, 0.68   # half-length, half-width
RIM_Z = 0.26          # lower edge of the rim at mid-length
ZC = 0.70             # widest level of the shell
TOP = 1.40            # top of the dome


def _ss(e0, e1, x):
    return nh.smoothstep(min(e0, e1), max(e0, e1), x) if e0 < e1 else 1.0 - nh.smoothstep(e1, e0, x)


def rim_z(ny):
    """Lower edge of the carapace at a unit-length position (-1 front, +1 rear)."""
    return RIM_Z + 0.24 * _ss(-0.50, -0.98, ny) + 0.24 * _ss(0.55, 0.98, ny) - 0.02 * math.exp(-((ny - 0.1) / 0.4) ** 2)


def shell_point(n):
    """The carapace surface point for a unit direction n."""
    ny = n.y
    x = RX * n.x * (1.0 + 0.03 * ny - 0.06 * ny * ny)
    y = RY * math.copysign(abs(ny) ** 0.80, ny)
    if n.z >= 0:
        h = (TOP - ZC) * (1.0 + 0.03 * (-ny))
        z = ZC + h * (n.z ** 0.80)
        # peak a little forward: steep front, long rear slope
        z += 0.07 * math.sin(math.pi * n.z) * (-ny) * (1 - abs(ny))
    else:
        fl = rim_z(ny)
        t = min(1.0, -n.z * 2.4)
        z = ZC - (ZC - fl) * t
        x *= 1.0 - 0.05 * t * t
    return Vector((x, y, z))


def carapace(sub=5, scale=1.0):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in bm.verts:
        p = shell_point(v.co.normalized())
        v.co = Vector((p.x * scale, p.y * scale, p.z * scale + (1 - scale) * ZC))
    return bm


def tail_path():
    """Centre line of the tail: rings, then the caudal tube sloping down to the mace."""
    pts = [Vector((0, RY * 0.80, 0.78)), Vector((0, RY + 0.10, 0.74)), Vector((0, RY + 0.30, 0.66)),
           Vector((0, RY + 0.52, 0.55)), Vector((0, RY + 0.84, 0.42)), Vector((0, RY + 1.10, 0.34)),
           Vector((0, RY + 1.28, 0.31))]
    return pts


def ring_bands(tp):
    """(start, end, radius) of the 5 movable tail rings along the first part of the tail."""
    bands = []
    rs = [0.40, 0.355, 0.31, 0.265, 0.22]
    L = 0.0
    seglen = [(tp[k + 1] - tp[k]).length for k in range(3)]
    total = sum(seglen)

    def at(s):
        for k in range(3):
            if s <= seglen[k] or k == 2:
                return tp[k].lerp(tp[k + 1], min(1.0, s / seglen[k]))
            s -= seglen[k]

    step = (total * 0.92) / 5
    for i in range(5):
        L = 0.02 + i * step
        bands.append((at(L), at(L + step * 1.08), rs[i]))
    return bands


# ---------------------------------------------------------------- head and face
# Measured on the Doedicurus skull plates (Commons "Doedicurus skull.jpg", anterior and lateral
# views; Lydekker/Burmeister) and on life restorations (Tetrapod Zoology 2025 montage, the
# fighting pair; Burian): a short, very tall head (depth incl. the mandible ~ its length); a
# tall, nearly vertical blunt front face; a cephalic shield over the roof; orbits high, about a
# third of the head length behind the front, just above the long descending jugal processes,
# which make the lower cheeks flare wider than the narrow roof; a huge, very deep lower jaw with
# a rounded angle at the back; small ears behind the shield. The head is built in a local frame
# (the Glyptodon head's, copied from glyptodon_clavipes.py) and scaled into place by HEAD_M.
HY0, HL = -1.16, 0.36   # local frame: snout tip (y) and head length; the back of the head is at HY0 + HL
HEAD_S = 1.15          # local -> model scale; the snout tip lands 0.36 in front of the carapace
HEAD_M = Matrix.Translation((0, -RY - 0.36 - HEAD_S * HY0, 0.08)) @ Matrix.Scale(HEAD_S, 4)
NOSE = (0.30, 0.24, 0.22)
LIP = (0.15, 0.11, 0.09)


def _interp(table, t):
    """Piecewise-linear lookup in [(t, value), ...]."""
    if t <= table[0][0]:
        return table[0][1]
    for (t0, v0), (t1, v1) in zip(table, table[1:]):
        if t <= t1:
            k = (t - t0) / (t1 - t0)
            k = k * k * (3 - 2 * k)
            return v0 + (v1 - v0) * k
    return table[-1][1]


HEAD_TOP = [(0.0, 0.39), (0.12, 0.42), (0.35, 0.452), (0.6, 0.468), (1.0, 0.468)]
HEAD_BOT = [(0.0, 0.238), (0.15, 0.195), (0.35, 0.145), (0.55, 0.112), (0.78, 0.12), (1.0, 0.235)]
HEAD_WT = [(0.0, 0.066), (0.3, 0.094), (0.6, 0.112), (1.0, 0.112)]     # half-width at the roof
HEAD_WB = [(0.0, 0.068), (0.2, 0.105), (0.45, 0.168), (0.7, 0.17), (1.0, 0.12)]   # at the jaw


def head_t(y):
    return (y - HY0) / HL


def mouth_z(t):
    """The mouth line: from low on the blunt snout back to a corner under the eye."""
    return 0.29 - 0.05 * min(1.0, max(0.0, t) / 0.46) ** 1.6


def head_mesh():
    """The head as one lofted solid: superelliptic cross-sections, narrow roof and wide jaw."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=30, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized()
        ny = n.y
        t = (ny + 1) / 2
        s = (1 - abs(ny) ** 4) ** 0.25            # blunt rounded ends
        r = math.hypot(n.x, n.z)
        cs, sn = (n.x / r, n.z / r) if r > 1e-6 else (0.0, 0.0)
        X = math.copysign(abs(cs) ** (2 / 2.6), cs)
        Z = math.copysign(abs(sn) ** (2 / 2.6), sn)
        top, bot = _interp(HEAD_TOP, t), _interp(HEAD_BOT, t)
        zf = (Z + 1) / 2
        w = _interp(HEAD_WB, t) + (_interp(HEAD_WT, t) - _interp(HEAD_WB, t)) * zf
        zc, hh = (top + bot) / 2, (top - bot) / 2
        v.co = Vector((w * X * s, HY0 + HL * t, zc + hh * Z * s))
    return bm


def shield_mesh():
    """The cephalic shield: a thick, flat, slightly domed plate overhanging the roof of the head."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=18, radius=1.0)
    sw = [(0.0, 0.05), (0.15, 0.084), (0.35, 0.118), (0.6, 0.128), (0.85, 0.122), (1.0, 0.10)]
    t0, t1 = 0.02, 0.93
    for v in bm.verts:
        n = v.co.normalized()
        ny = n.y
        t = t0 + (t1 - t0) * (ny + 1) / 2
        s = (1 - abs(ny) ** 3) ** (1 / 3)
        r = math.hypot(n.x, n.z)
        cs, sn = (n.x / r, n.z / r) if r > 1e-6 else (0.0, 0.0)
        X = math.copysign(abs(cs) ** (2 / 3.5), cs)
        Z = math.copysign(abs(sn) ** (2 / 3.5), sn)
        x = _interp(sw, t) * X * s
        base = _interp(HEAD_TOP, t) - 0.006
        thick = 0.017 * (0.55 + 0.45 * s)
        z = base + thick * Z + 0.018 * (1 - X * X) * s
        v.co = Vector((x, HY0 + HL * t, z))
    return bm


def build_head():
    """Head and neck, fused on their own (a finer voxel and budget than the shell) so the face
    keeps its modelling. The neck runs back under the carapace, where it meets the body."""
    hb = nh.MeshBuilder()
    hb.add(head_mesh(), SKIN)
    hb.add(nh.tube([(0, HY0 + HL - 0.08, 0.31), (0, HY0 + HL + 0.04, 0.33), (0, HY0 + HL + 0.20, 0.34)],
                   [0.11, 0.12, 0.13], sides=20), SKIN)
    for sx in (-1, 1):
        # the jaw angle, deep and rounded
        hb.add(nh.ellipsoid((sx * 0.08, HY0 + HL * 0.66, 0.175), (0.05, 0.07, 0.05), subdivisions=3), SKIN)
    # a blunt, slightly swollen nose under the front of the shield
    hb.add(nh.ellipsoid((0, HY0 + 0.03, 0.335), (0.05, 0.04, 0.042), subdivisions=3), NOSE)
    head = hb.fuse(voxel=0.008, smooth=3, smooth_factor=0.5, max_tris=3600)
    head.normal_update()
    col = head.loops.layers.color.get("Col")
    # paint the face: a dark lip line, a paler lower lip and chin, armadillo-like scute mottling
    for f in head.faces:
        for l in f.loops:
            v = l.vert
            c = l[col]
            c = (c[0], c[1], c[2])
            t = head_t(v.co.y)
            if t < 0.5 and v.co.z < 0.36:
                if v.co.z < mouth_z(t) - 0.008:
                    c = nh.lerp(c, BELLY, 0.25 * (1 - nh.smoothstep(0.3, 0.5, t)))
            if t < 0.9 and v.co.z > 0.2:
                dist, _p = noise.voronoi(v.co * 70.0, distance_metric="DISTANCE")
                c = nh.lerp(nh.lerp(c, SEAM, 0.18), c, nh.smoothstep(0.02, 0.12, dist[1] - dist[0]))
            l[col] = (c[0], c[1], c[2], 1.0)
    return head


def add_face(mb, head_bm_copy):
    """Crisp parts of the face added after the fuse: the shield, eyes, nostrils, ears."""
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromBMesh(head_bm_copy)

    def surface(y, z, sx):
        hit = tree.ray_cast(Vector((sx * 0.4, y, z)), Vector((-sx, 0, 0)))
        return hit[0], hit[1]

    # shield with embossed polygonal osteoderms; dark seams
    sh = shield_mesh()
    sh.normal_update()
    for v in sh.verts:
        dist, _p = noise.voronoi(v.co * 34.0, distance_metric="DISTANCE")
        d = dist[1] - dist[0]
        if v.normal.z > 0.2:
            v.co += v.normal * 0.0025 * nh.smoothstep(0.0, 0.3, d)
    sh.normal_update()

    def shield_col(co, _n):
        dist, _p = noise.voronoi(Vector(co) * 34.0, distance_metric="DISTANCE")
        d = dist[1] - dist[0]
        return nh.lerp(SEAM, nh.lerp(CAP, SHELL_PALE, nh.smoothstep(0.25, 0.6, d)), nh.smoothstep(0.02, 0.08, d))
    mb.add(sh, shield_col)

    # the mouth: a thin dark lip seam low round the blunt snout, back to a corner under the eye
    pts = []
    for k in range(9):
        t = 0.46 * (1 - k / 8)
        p, _n = surface(HY0 + HL * t, mouth_z(t), -1)
        if p is not None:
            pts.append(p + Vector((0.0025, 0, 0)))
    for k in range(1, 6):
        x = -0.05 + 0.1 * k / 6
        hit = tree.ray_cast(Vector((x, HY0 - 0.3, mouth_z(0.02))), Vector((0, 1, 0)))
        if hit[0] is not None:
            pts.append(hit[0] + Vector((0, 0.0025, 0)))
    for k in range(9):
        t = 0.46 * k / 8
        p, _n = surface(HY0 + HL * t, mouth_z(t), 1)
        if p is not None:
            pts.append(p + Vector((-0.0025, 0, 0)))
    if len(pts) > 4:
        rr = [0.0035 if 0 < i < len(pts) - 1 else 0.0015 for i in range(len(pts))]
        mb.add(nh.tube([tuple(q) for q in pts], rr, sides=6), LIP)

    for sx in (-1, 1):
        # eyes: small and deep, high under the shield edge, 0.3 of the head behind the snout
        p, nrm = surface(HY0 + HL * 0.31, 0.402, sx)
        if p is not None:
            nh.eye(mb, p, nrm, 0.018, SKIN, forward=(0, -1, 0))
        # nostrils: large, on the front of the blunt nose, a little apart
        hit = tree.ray_cast(Vector((sx * 0.027, HY0 - 0.3, 0.325)), Vector((0, 1, 0)))
        if hit[0] is not None:
            q = hit[0] + Vector((0, 0.004, 0))
            mb.add(nh.ellipsoid(tuple(q), (0.008, 0.005, 0.016), subdivisions=2,
                                rotation=Matrix.Rotation(sx * 0.45, 3, "Y")), (0.12, 0.08, 0.07))
        # ears: small, rounded, a little cupped, behind the shield and turned out
        ey, ez = HY0 + HL * 0.8, 0.425
        p, nrm = surface(ey, ez, sx)
        if p is not None:
            rot = Matrix.Rotation(sx * -0.5, 3, "Y") @ Matrix.Rotation(-0.35, 3, "X")
            base = p + Vector((sx * 0.004, 0, 0.018))
            mb.add(nh.ellipsoid(tuple(base), (0.011, 0.024, 0.034), subdivisions=3, rotation=rot), SKIN)
            mb.add(nh.ellipsoid(tuple(base + Vector((sx * 0.006, -0.006, 0.003))), (0.004, 0.016, 0.024),
                                subdivisions=2, rotation=rot), tuple(c * 0.6 for c in SKIN))


def build():
    b = nh.MeshBuilder()
    b.add(carapace(scale=0.985), SHELL)   # the solid body; the osteoderm shell (below) covers it
    b.add(nh.ellipsoid((0, 0.0, RIM_Z + 0.02), (RX * 0.78, RY * 0.80, 0.14), subdivisions=4), BELLY)

    # (the head and face are built and fused on their own: build_head / add_face)

    # legs: short stout pillars, hind ones heavier; broad feet
    feet = []
    for (x, y, r, rf) in ((-0.34, -0.46, 0.13, 0.14), (0.34, -0.46, 0.13, 0.14),
                          (-0.36, 0.46, 0.155, 0.165), (0.36, 0.46, 0.155, 0.165)):
        sx = 1 if x > 0 else -1
        b.add(nh.tube([(x * 0.85, y, RIM_Z + 0.14), (x, y, 0.15), (x + sx * 0.01, y - 0.01, 0.06)],
                      [r * 1.25, r, r * 0.95], sides=14), SKIN)
        b.add(nh.ellipsoid((x + sx * 0.01, y - 0.035, 0.05), (rf, rf * 1.15, 0.055), subdivisions=3), SKIN)
        feet.append((Vector((x + sx * 0.01, y - 0.035, 0.0)), rf, 4 if y < 0 else 5))

    # tail: thick armour rings then a slim caudal tube swelling into a flattened mace
    tp = tail_path()
    ring_r = [0.34, 0.30, 0.24, 0.17, 0.0, 0.0, 0.0]
    b.add(nh.tube([tuple(p) for p in tp[:4]], [0.36, 0.32, 0.25, 0.16], sides=20), SHELL)
    tube_pts = [tp[3], tp[4], tp[5], tp[6]]
    b.add(nh.tube([tuple(p) for p in tube_pts], [0.14, 0.115, 0.13, 0.14], sides=18), SHELL)
    fwd = (tp[6] - tp[5]).normalized()
    mace_c = tp[5] + fwd * 0.20
    mace = [mace_c - fwd * 0.30, mace_c - fwd * 0.12, mace_c + fwd * 0.05, mace_c + fwd * 0.18, mace_c + fwd * 0.26]
    b.add(nh.tube([tuple(p) for p in mace], [0.12, 0.17, 0.20, 0.17, 0.05], sides=20, scale_xy=(1.0, 0.72)), SHELL)
    # 5 movable rings: stepped bands, each a short cone whose rear edge overhangs the next
    for (p0, p1, r) in ring_bands(tp):
        b.add(nh.tube([tuple(p0), tuple(p0.lerp(p1, 0.7)), tuple(p1)], [r * 0.86, r, r * 0.98], sides=22), SHELL)

    fused = b.fuse(voxel=0.017, smooth=3, smooth_factor=0.5, max_tris=5200)
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")

    def cdist(c, ref):
        return sum((c[i] - ref[i]) ** 2 for i in range(3))

    vcol = {}
    for f in fused.faces:
        for l in f.loops:
            vcol[l.vert] = l[col]
    armour = {}
    for v, c in vcol.items():
        if cdist(c, SHELL) < min(cdist(c, SKIN), cdist(c, BELLY), cdist(c, CAP)):
            on_tail = v.co.y > RY * 0.92
            dist, _p = noise.voronoi(v.co * (11.0 if not on_tail else 16.0), distance_metric="DISTANCE")
            d = dist[1] - dist[0]
            if on_tail:   # the carapace itself is covered by the osteoderm shell: no emboss poking through
                v.co += v.normal * 0.006 * nh.smoothstep(0.0, 0.2, d)   # smooth, low osteoderms
            armour[v] = (d, on_tail)
        elif cdist(c, CAP) < min(cdist(c, SKIN), cdist(c, BELLY)):
            dist, _p = noise.voronoi(v.co * 20.0, distance_metric="DISTANCE")
            d = dist[1] - dist[0]
            v.co += v.normal * 0.004 * nh.smoothstep(0.0, 0.25, d)
            armour[v] = (d, False)
    fused.normal_update()
    for f in fused.faces:
        for l in f.loops:
            v = l.vert
            c = l[col]
            c = (c[0], c[1], c[2])
            if v in armour:
                d, on_tail = armour[v]
                c = nh.lerp(SEAM, nh.lerp(SHELL, SHELL_PALE, nh.smoothstep(0.3, 0.7, d)), nh.smoothstep(0.02, 0.07, d))
                if not on_tail:
                    c = SEAM   # under the osteoderm shell: dark, like its seams, wherever it shows
                ny = v.co.y / RY
                if not on_tail and v.co.z < rim_z(max(-1, min(1, ny))) + 0.14:
                    c = nh.lerp(c, RIM, 0.5)
            l[col] = (c[0], c[1], c[2], 1.0)

    mb = nh.MeshBuilder()
    mb.add(fused)
    # the carapace armour as real polygonal osteoderms (rosette_shell of glyptodon_clavipes.py): ~1800
    # small smooth, low plates (~5 cm; no rosettes, unlike Glyptodon), each a little raised and paler in
    # the middle, with dark seams - a fine mosaic, not big turtle scutes (Commons "Doedicurus sp plates")
    mb.add(glyptodon.rosette_shell(shell_point, sub=4, keep=lambda n: n.z > -0.40, pale=SHELL_PALE,
                                   base=SHELL, seam_col=SEAM, boss=0.005, seam=0.003,
                                   centre=Vector((0, 0, ZC * 0.6))))

    # low conical marginal osteoderms along the rim
    n_rim = 60
    for i in range(n_rim):
        a = (i + 0.5) / n_rim * math.tau
        ny = math.cos(a)
        if ny > 0.90:
            continue
        nx = math.sin(a)
        s = math.sqrt(nx * nx + ny * ny)
        x = RX * nx / s * (1.0 + 0.03 * ny - 0.06 * ny * ny) * 0.955
        y = RY * ny / s * 0.985
        z = rim_z(ny) + 0.015
        out = Vector((x / RX ** 2, y / RY ** 2, 0)).normalized()
        base = Vector((x, y, z)) - out * 0.02
        tip = base + out * 0.03 + Vector((0, 0, -0.015))
        mb.add(nh.tube([tuple(base + Vector((0, 0, 0.03))), tuple(tip)], [0.026, 0.010], sides=7), RIM)

    # knobs along the rear edge of each movable ring
    for i, (p0, p1, r) in enumerate(ring_bands(tp)):
        fw = (p1 - p0).normalized()
        side = fw.cross(Vector((0, 0, 1))).normalized()
        up = side.cross(fw).normalized()
        nk = 16 - 2 * i
        for j in range(nk):
            a = (j + 0.5 * (i % 2)) / nk * math.tau
            d = side * math.cos(a) + up * math.sin(a)
            if d.z < -0.6:
                continue
            base = p1 - fw * 0.02 + d * r * 0.93
            mb.add(nh.tube([tuple(base), tuple(base + d * 0.03 + fw * 0.02)], [0.03, 0.009], sides=6), SHELL)

    # keratin spikes in the mace sockets: a crown at the end, rows along the sides and top
    spikes = []
    for (u, ang, ln) in ((0.85, 0, 0.17), (0.85, 180, 0.17), (0.85, 60, 0.15), (0.85, 120, 0.15),
                         (0.45, 10, 0.16), (0.45, 170, 0.16), (0.45, 75, 0.12), (0.45, 105, 0.12),
                         (0.05, 5, 0.12), (0.05, 175, 0.12), (0.05, 90, 0.10),
                         (0.85, -30, 0.13), (0.85, 210, 0.13), (0.45, -35, 0.11), (0.45, 215, 0.11)):
        # position u along the mace (0 near the tube, 1 at the end)
        p = mace[1].lerp(mace[3], u)
        rr = 0.17 + 0.02 * math.sin(math.pi * u)
        side = fwd.cross(Vector((0, 0, 1))).normalized()
        up = side.cross(fwd).normalized()
        a = math.radians(ang)
        d = (side * math.cos(a) + up * math.sin(a) * 0.72).normalized()
        base = p + side * math.cos(a) * rr * 0.92 + up * math.sin(a) * rr * 0.68
        tipd = (d + fwd * 0.35).normalized()
        spikes.append((base - tipd * 0.03, base + tipd * ln * 1.35, 0.05 + ln * 0.22))
    end = mace[-1]
    spikes.append((end - fwd * 0.04, end + fwd * 0.16, 0.06))
    for (a0, a1, r0) in spikes:
        mb.add(nh.tube([tuple(a0), tuple(a0.lerp(a1, 0.5)), tuple(a1)], [r0, r0 * 0.5, 0.0], sides=8), SPIKE)

    # the head and face, fused on their own in the local frame, then scaled into place
    hm = nh.MeshBuilder()
    head = build_head()
    head_copy = head.copy()
    hm.add(head)
    add_face(hm, head_copy)
    head_copy.free()
    bmesh.ops.transform(hm.bm, matrix=HEAD_M, verts=hm.bm.verts)
    hm.bm.normal_update()
    mb.add(hm.bm)
    for (c, rf, nd) in feet:
        for j in range(nd):
            a = (j / (nd - 1) - 0.5) * 1.5
            base = c + Vector((math.sin(a) * rf * 0.85, -math.cos(a) * rf * 1.0, 0.035))
            dirv = Vector((math.sin(a) * 0.5, -1.0, -0.6)).normalized()
            mb.add(nh.tube([tuple(base - dirv * 0.01), tuple(base + dirv * 0.05)], [0.026, 0.009], sides=6), CLAW)

    obj = mb.to_object(NAME)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.45, 0.42, 0.30), views=((35, 20), (-90, 5), (0, 10)))
