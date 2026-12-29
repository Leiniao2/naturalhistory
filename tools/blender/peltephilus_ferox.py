"""
Procedural Peltephilus ferox (Early-Middle Miocene of Patagonia) for map colonies: the
"horned armadillo", roughly 0.8-1.1 m long including the tail (about 11 kg).

An armadillo build (dossier: tools/dossiers/animals/peltephilus_ferox.md):
  * a long, low, flat-topped carapace (length : height about 2.6 : 1 for the shell
    alone) made of transverse rows of osteoderms, with a skirt that hangs down over
    the upper legs; the middle rows are the deeper, overlapping movable bands;
  * a short, deep, broad head with a bony shield of polygonal plates, small ears behind;
  * the trademark pair of tall, pointed horn-like osteoderms side by side over the
    nasals, in front of the eyes;
  * short, stout legs mostly hidden under the skirt; forefeet with three long curved
    digging claws, hind feet with five shorter ones;
  * a tapering tail about a fifth of the total length, sheathed in rings of armour.
The carapace and tail are lofted shells with real band steps (geometry, not paint);
the soft body, head and legs are fused. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/peltephilus_ferox.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PeltephilusFerox.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

SHELL = (0.55, 0.46, 0.33)
SHELL_PALE = (0.68, 0.59, 0.44)
SEAM = (0.24, 0.19, 0.14)
SKIN = (0.40, 0.31, 0.24)
HAIR = (0.40, 0.32, 0.23)
FOOT = (0.27, 0.21, 0.16)
NOSE = (0.30, 0.22, 0.19)
HORN = (0.70, 0.63, 0.48)
HORN_TIP = (0.22, 0.18, 0.14)
CLAW = (0.20, 0.16, 0.12)

# carapace: front and rear y, rows of osteoderms, the movable rows in the middle
Y0, Y1 = -0.50, 0.44
ROWS = 17
MOVABLE = (6, 12)          # row indices with the deeper overlapping steps


def _lerp_keys(keys, t):
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / max(t1 - t0, 1e-9)
            u = u * u * (3 - 2 * u)
            return v0 + (v1 - v0) * u
    return keys[-1][1]


# side profile (t = 0 front edge, 1 rear edge)
TOP = ((0.0, 0.405), (0.18, 0.475), (0.55, 0.50), (0.85, 0.48), (1.0, 0.395))
HALF_W = ((0.0, 0.150), (0.22, 0.200), (0.55, 0.215), (0.85, 0.200), (1.0, 0.160))
SKIRT = ((0.0, 0.215), (0.12, 0.175), (0.5, 0.150), (0.85, 0.165), (1.0, 0.205))


def carapace_section(t, theta, inset=0.0):
    """Point on the shell at y-parameter t and angle theta (0 = dorsal midline,
    +-pi/2 = skirt edge). Egg-shaped: a full dome, sides curving down into the skirt."""
    top = _lerp_keys(TOP, t) - inset
    w = _lerp_keys(HALF_W, t) - inset
    zb = _lerp_keys(SKIRT, t)
    n = 2.25
    s, c = math.sin(theta), math.cos(theta)
    x = w * math.copysign(abs(s) ** (2 / n), s)
    z = zb + (top - zb) * abs(c) ** (2 / n)
    # the skirt flares a touch outward at its lower edge
    x *= 1.0 + 0.04 * max(0.0, abs(s) - 0.85) / 0.15
    return x, z


def band_rings():
    """y positions of the loft rings with each row's overlap step: (t, lift) pairs.
    Each row rises toward its rear edge, then steps down to the next row."""
    out = [(0.0, 0.0)]
    for i in range(ROWS):
        a, b = i / ROWS, (i + 1) / ROWS
        amp = 0.009 if MOVABLE[0] <= i <= MOVABLE[1] else 0.004
        out.append((a + 0.02 / ROWS, 0.0))
        out.append((a + 0.55 * (b - a), amp * 0.45))
        out.append((b - 0.06 / ROWS, amp))
    out.append((1.0, 0.0))
    return out


def carapace():
    bm = bmesh.new()
    n_out, n_in = 26, 8
    rings = []
    tmax = math.pi / 2
    for (t, lift) in band_rings():
        y = Y0 + (Y1 - Y0) * t
        ring = []
        for k in range(n_out + 1):
            th = -tmax + 2 * tmax * k / n_out
            x, z = carapace_section(t, th)
            # lift outward along the rough normal (more on the back than at the skirt)
            nx, nz = math.sin(th), math.cos(th)
            fade = 0.4 + 0.6 * math.cos(th) ** 0.5 if abs(th) < tmax else 0.4
            ring.append(bm.verts.new((x + nx * lift * fade, y, z + nz * lift * fade)))
        for k in range(n_in - 1, 0, -1):
            th = -tmax + 2 * tmax * k / n_in
            x, z = carapace_section(t, th, inset=0.022)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    m = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(m):
            j = (k + 1) % m
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def carapace_colour(co, _n):
    t = (co.y - Y0) / (Y1 - Y0)
    row = t * ROWS
    ph = row % 1.0
    seam_row = 1.0 - nh.smoothstep(0.0, 0.07, min(ph, 1 - ph))
    # osteoderms in each row: rectangular in the movable bands, rounder in the shields
    ang = math.atan2(co.x, co.z - 0.12)
    per = 22.0 if MOVABLE[0] <= int(row) <= MOVABLE[1] else 17.0
    gx = (ang * per / math.pi + (0.5 if int(row) % 2 else 0.0)) % 1.0
    seam_col = 1.0 - nh.smoothstep(0.0, 0.12, min(gx, 1 - gx))
    base = nh.lerp(SHELL, SHELL_PALE, 0.5 + 0.5 * noise.noise(co * 11.0))
    base = nh.lerp(base, SHELL_PALE, 0.15 * nh.smoothstep(0.5, 0.95, ph))  # rear edge of each row catches light
    movable = MOVABLE[0] <= int(row) <= MOVABLE[1]
    c = nh.lerp(base, SEAM, max((0.8 if movable else 0.5) * seam_row, (0.4 if movable else 0.6) * seam_col))
    if co.z < 0.22:  # the skirt edge darkens
        c = nh.lerp(c, SEAM, 0.35 * nh.smoothstep(0.22, 0.15, co.z))
    return c


def tail():
    """A tapering tail of armour rings, hanging slightly toward the ground."""
    bm = bmesh.new()
    p0, p1, p2 = Vector((0, 0.36, 0.25)), Vector((0, 0.60, 0.14)), Vector((0, 0.82, 0.045))
    sides, nring = 14, 9
    rings = []
    samples = []
    for i in range(nring):
        a, b = i / nring, (i + 1) / nring
        samples += [(a + 0.01, 0.0), (a + 0.6 * (b - a), 0.5), (b - 0.01, 1.0)]
    samples.append((1.0, 0.0))
    for (u, lift) in samples:
        p = (1 - u) ** 2 * p0 + 2 * (1 - u) * u * p1 + u * u * p2
        d = (2 * (1 - u) * (p1 - p0) + 2 * u * (p2 - p1)).normalized()
        r = 0.085 * (1 - u) ** 1.15 + 0.008
        r += lift * (0.010 * (1 - u) + 0.003)
        side = Vector((1, 0, 0))
        up = side.cross(d).normalized()
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            ring.append(bm.verts.new(p + side * math.cos(a) * r + up * math.sin(a) * r * 0.92))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(list(reversed(rings[0])))
    tip = bm.verts.new(tuple(p2 + (p2 - p1).normalized() * 0.012))
    for k in range(sides):
        bm.faces.new([rings[-1][k], rings[-1][(k + 1) % sides], tip])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def tail_colour(co, _n):
    u = (co.y - 0.36) / 0.46
    ph = (u * 9) % 1.0
    seam = 1.0 - nh.smoothstep(0.0, 0.12, min(ph, 1 - ph))
    ang = math.atan2(co.x, co.z)
    gx = (ang * 7 / math.pi) % 1.0
    seam = max(seam, 0.6 * (1.0 - nh.smoothstep(0.0, 0.12, min(gx, 1 - gx))))
    base = nh.lerp(SHELL, SHELL_PALE, 0.5 + 0.5 * noise.noise(co * 13.0))
    return nh.lerp(base, SEAM, 0.8 * seam)


# head geometry anchors
HB = Vector((0, -0.50, 0.27))     # back of the skull
SN = Vector((0, -0.79, 0.165))    # snout tip

# ---- the head: its own loft (t = 0 at the nose, 1 at the back under the nuchal band) ----
# Measured on euphractine face photos (iNat front/side) and the Peltephilus skull figures:
# flat-topped bony shield over a head that narrows downward (a wedge seen from the front),
# short deep blunt snout (brachycephalic), small eyes just under the shield edge about half
# way back, upright rounded ears behind the shield, a dark rounded nose pad.
HY0, HL = -0.805, 0.31
HEAD_TOP = [(0.0, 0.208), (0.06, 0.226), (0.3, 0.255), (0.55, 0.290), (0.8, 0.318), (1.0, 0.330)]
HEAD_BOT = [(0.0, 0.158), (0.08, 0.140), (0.35, 0.124), (0.6, 0.126), (0.8, 0.150), (1.0, 0.192)]   # deep mandible (skull figs)
HEAD_WT = [(0.0, 0.026), (0.15, 0.040), (0.35, 0.064), (0.5, 0.074), (0.7, 0.080), (0.85, 0.082), (1.0, 0.080)]
HEAD_WB = [(0.0, 0.020), (0.2, 0.028), (0.5, 0.046), (0.75, 0.056), (1.0, 0.065)]


def _interp(table, t):
    if t <= table[0][0]:
        return table[0][1]
    for (t0, v0), (t1, v1) in zip(table, table[1:]):
        if t <= t1:
            k = (t - t0) / (t1 - t0)
            k = k * k * (3 - 2 * k)
            return v0 + (v1 - v0) * k
    return table[-1][1]


def head_t(y):
    return (y - HY0) / HL


def mouth_z(t):
    """Mouth line: low under the nose pad, rising a little to a corner well before the eye."""
    return 0.158 - 0.012 * min(1.0, max(0.0, t) / 0.32)


def head_mesh():
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=30, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized()
        ny = n.y
        t = (ny + 1) / 2
        s = (1 - abs(ny) ** 3.5) ** (1 / 3.5) if ny < 0 else (1 - abs(ny) ** 6) ** (1 / 6)
        r = math.hypot(n.x, n.z)
        cs, sn = (n.x / r, n.z / r) if r > 1e-6 else (0.0, 0.0)
        X = math.copysign(abs(cs) ** (2 / 2.4), cs)
        Z = math.copysign(abs(sn) ** (2 / 2.4), sn)
        top, bot = _interp(HEAD_TOP, t), _interp(HEAD_BOT, t)
        zf = (Z + 1) / 2
        w = _interp(HEAD_WB, t) + (_interp(HEAD_WT, t) - _interp(HEAD_WB, t)) * zf ** 0.7
        zc, hh = (top + bot) / 2, (top - bot) / 2
        v.co = Vector((w * X * s, HY0 + HL * t, zc + hh * Z * s))
    return bm


SHIELD_T0, SHIELD_T1 = 0.08, 0.86
SHIELD_W = [(0.0, 0.032), (0.12, 0.048), (0.35, 0.066), (0.65, 0.082), (0.9, 0.090), (1.0, 0.080)]


def shield_mesh():
    """The cephalic shield: a flat, slightly domed bony plate overhanging the head roof."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized()
        u = (n.y + 1) / 2
        t = SHIELD_T0 + (SHIELD_T1 - SHIELD_T0) * u
        s = (1 - abs(n.y) ** 3) ** (1 / 3)
        r = math.hypot(n.x, n.z)
        cs, sn = (n.x / r, n.z / r) if r > 1e-6 else (0.0, 0.0)
        X = math.copysign(abs(cs) ** (2 / 3.5), cs)
        Z = math.copysign(abs(sn) ** (2 / 3.5), sn)
        x = _interp(SHIELD_W, u) * X * s
        base = _interp(HEAD_TOP, t) - 0.005
        thick = 0.007 * (0.55 + 0.45 * s)
        z = base + thick * Z + 0.006 * (1 - X * X) * s - 0.012 * X * X
        v.co = Vector((x, HY0 + HL * t, z))
    return bm


def build_head():
    hb = nh.MeshBuilder()
    hb.add(head_mesh(), SKIN)
    # neck: runs back under the nuchal band into the body
    hb.add(nh.tube([(0, HY0 + HL - 0.07, 0.27), (0, -0.46, 0.27), (0, -0.40, 0.27)],
                   [0.085, 0.10, 0.11], sides=20, scale_xy=(1.0, 0.95)), SKIN)
    for sx in (-1, 1):
        # broad cheeks (wide zygomatic arches) under and behind the eye, mostly sunk in
        hb.add(nh.ellipsoid((sx * 0.040, HY0 + HL * 0.62, 0.215), (0.020, 0.060, 0.022), subdivisions=3), SKIN)
    # blunt rounded nose pad, slightly swollen, tipped down
    hb.add(nh.ellipsoid((0, HY0 + 0.010, 0.184), (0.021, 0.012, 0.016), subdivisions=3), NOSE)
    head = hb.fuse(voxel=0.0055, smooth=3, smooth_factor=0.5, max_tris=4200)
    head.normal_update()
    col = head.loops.layers.color.get("Col")
    for f in head.faces:
        for l in f.loops:
            v = l.vert
            c = l[col]
            c = (c[0], c[1], c[2])
            t = head_t(v.co.y)
            # the dark nose pad and a dark muzzle grading back
            if t < 0.10:
                c = nh.lerp(c, NOSE, nh.smoothstep(0.10, 0.04, t))
            # paler chin and throat
            if v.co.z < mouth_z(t) - 0.006 and t < 0.7:
                c = nh.lerp(c, HAIR, 0.5)
            # small scale-like tubercles on the cheeks
            if 0.1 < t < 0.95 and v.co.z > 0.17:
                dist, _p = noise.voronoi(v.co * 90.0, distance_metric="DISTANCE")
                c = nh.lerp(nh.lerp(c, FOOT, 0.35), c, nh.smoothstep(0.02, 0.12, dist[1] - dist[0]))
            l[col] = (c[0], c[1], c[2], 1.0)
    return head


def add_head_plates(mb, stree):
    """The cephalic shield's polygonal osteoderms as real tiles: a Voronoi split of jittered
    seeds over the shield, each cell a low dome sitting on the shield, gaps left as seams."""
    seeds = []
    rows = 7
    for i in range(rows):
        u = 0.06 + 0.88 * i / (rows - 1)
        t = SHIELD_T0 + (SHIELD_T1 - SHIELD_T0) * u
        half = _interp(SHIELD_W, u) * 0.92
        ncol = max(2, int(round(2 * half / 0.034)))
        for j in range(ncol):
            x = -half + (j + 0.5 + (0.25 if i % 2 else -0.25)) * 2 * half / ncol
            y = HY0 + HL * t
            jit = noise.noise(Vector((x * 40, y * 40, 0.3)))
            seeds.append(Vector((x + 0.006 * jit, y + 0.006 * noise.noise(Vector((y * 37, x * 37, 1.7))), 0)))

    def inside(p):
        u = (head_t(p.y) - SHIELD_T0) / (SHIELD_T1 - SHIELD_T0)
        return 0.0 <= u <= 1.0 and abs(p.x) <= _interp(SHIELD_W, u) * 0.98

    def owner(p):
        return min(range(len(seeds)), key=lambda k: (seeds[k] - p).length_squared)

    def drop(p, lift):
        hit = stree.ray_cast(Vector((p.x, p.y, 0.6)), Vector((0, 0, -1)))
        if hit[0] is None:
            return None
        return hit[0] + hit[1] * lift

    nseg = 14
    for k, c in enumerate(seeds):
        if not inside(c):
            continue
        rim = []
        for a in range(nseg):
            ang = a / nseg * math.tau
            d = Vector((math.cos(ang), math.sin(ang), 0))
            r = 0.0
            while r < 0.05:
                q = c + d * (r + 0.001)
                if owner(q) != k or not inside(q):
                    break
                r += 0.001
            rim.append(c + d * max(r - 0.0017, 0.002))
        bm = bmesh.new()
        ctr = drop(c, 0.0045)
        if ctr is None:
            continue
        ring_o, ring_m = [], []
        ok = True
        for q in rim:
            o = drop(q, 0.0012)
            m = drop(c.lerp(q, 0.6), 0.0036)
            if o is None or m is None:
                ok = False
                break
            ring_o.append(bm.verts.new(o))
            ring_m.append(bm.verts.new(m))
        if not ok:
            bm.free()
            continue
        cv = bm.verts.new(ctr)
        for a in range(nseg):
            b2 = (a + 1) % nseg
            bm.faces.new([ring_o[a], ring_o[b2], ring_m[b2], ring_m[a]])
            bm.faces.new([ring_m[a], ring_m[b2], cv])
        bm.normal_update()
        shade = 0.5 + 0.5 * noise.noise(c * 53.0)
        colr = nh.lerp(SHELL, SHELL_PALE, 0.25 + 0.6 * shade)
        mb.add(bm, lambda co, n, colr=colr, cc=Vector(ctr): nh.lerp(colr, nh.lerp(SHELL, SEAM, 0.3),
                                                                  0.5 * nh.smoothstep(0.004, 0.02, (co - cc).length)))


def add_face(mb, head):
    """Crisp face parts over the fused head: shield, horns, eyes, nostrils, mouth, ears."""
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromBMesh(head)

    def surface(y, z, sx):
        hit = tree.ray_cast(Vector((sx * 0.4, y, z)), Vector((-sx, 0, 0)))
        return hit[0], hit[1]

    sh = shield_mesh()
    sh.normal_update()
    stree = BVHTree.FromBMesh(sh)
    mb.add(sh, lambda co, n: nh.lerp(SEAM, SHELL, 0.4))   # dark seams show between the plates
    add_head_plates(mb, stree)

    # the mouth: a thin dark seam under the nose, back to a corner
    pts = []
    for k in range(7):
        t = 0.34 * (1 - k / 6)
        p, _n = surface(HY0 + HL * t, mouth_z(t), -1)
        if p is not None:
            pts.append(p + Vector((0.002, 0, 0)))
    for k in range(1, 4):
        x = -0.02 + 0.04 * k / 4
        hit = tree.ray_cast(Vector((x, HY0 - 0.3, mouth_z(0.0))), Vector((0, 1, 0)))
        if hit[0] is not None:
            pts.append(hit[0] + Vector((0, 0.002, 0)))
    for k in range(7):
        t = 0.34 * k / 6
        p, _n = surface(HY0 + HL * t, mouth_z(t), 1)
        if p is not None:
            pts.append(p + Vector((-0.002, 0, 0)))
    if len(pts) > 4:
        rr = [0.0028 if 0 < i < len(pts) - 1 else 0.0012 for i in range(len(pts))]
        mb.add(nh.tube([tuple(q) for q in pts], rr, sides=6), (0.10, 0.07, 0.06))

    for sx in (-1, 1):
        # nostrils: down-and-forward slits on the front of the nose pad
        hit = tree.ray_cast(Vector((sx * 0.009, HY0 - 0.3, 0.180)), Vector((0, 1, 0)))
        if hit[0] is not None:
            q = hit[0] + Vector((0, 0.003, 0))
            mb.add(nh.ellipsoid(tuple(q), (0.0045, 0.003, 0.0075), subdivisions=2,
                                rotation=Matrix.Rotation(sx * 0.5, 3, "Y")), (0.06, 0.04, 0.04))
        # eyes: small, dark, just under the shield edge about half way back
        p, nrm = surface(HY0 + HL * 0.49, 0.250, sx)
        if p is not None:
            nrm = (nrm + Vector((0, -0.45, 0))).normalized()
            # a slightly bulging eye, so it shows from the front past the shield edge
            nh.eye(mb, p + nrm * 0.003, nrm, 0.0080, SKIN, iris=(0.16, 0.10, 0.06), forward=(0, -1, 0), lid=False,
                   socket=(0.10, 0.07, 0.06))
            # a paler bare-skin ring round the eye, as on living euphractines
            mb.add(nh.ellipsoid(tuple(p - nrm * 0.004), (0.0135, 0.0135, 0.011), subdivisions=2), (0.50, 0.42, 0.35))
        # ears: upright, rounded, cupped leaves behind the shield, turned out and forward
        p, nrm = surface(HY0 + HL * 0.86, 0.300, sx)
        if p is not None:
            rot = Matrix.Rotation(sx * -0.35, 3, "Y") @ Matrix.Rotation(-0.2, 3, "X") @ Matrix.Rotation(sx * 0.75, 3, "Z")
            base = p + Vector((sx * -0.006, 0.004, 0.040))
            mb.add(nh.ellipsoid(tuple(base), (0.008, 0.022, 0.036), subdivisions=3, rotation=rot), (0.33, 0.25, 0.20))
            mb.add(nh.ellipsoid(tuple(base + rot @ Vector((sx * 0.0042, 0.0, 0.003))), (0.004, 0.015, 0.026),
                                subdivisions=2, rotation=rot), (0.16, 0.11, 0.09))
        # the paired nasal horns: tall, laterally flattened, pointed osteoderms side by side at the
        # front of the shield, over the nasals, leaning a little back and out
        root = Vector((sx * 0.015, HY0 + HL * 0.18, _interp(HEAD_TOP, 0.18) + 0.004))
        mid = root + Vector((sx * 0.002, 0.003, 0.040))
        tip = root + Vector((sx * 0.005, 0.012, 0.080))
        mb.add(nh.tube([tuple(root + Vector((0, 0, -0.015))), tuple(root), tuple(mid), tuple(tip)],
                       [0.026, 0.025, 0.014, 0.0], sides=12, scale_xy=(1.0, 0.5)),
               nh.horn_gradient(root, tip, HORN, HORN_TIP), alpha=nh.HORN_ALPHA)


def build():
    b = nh.MeshBuilder()
    # soft body inside the shell: belly fur below the skirt, filling up to the shell
    b.add(nh.ellipsoid((0, -0.02, 0.255), (0.175, 0.47, 0.135), subdivisions=4), HAIR)
    b.add(nh.ellipsoid((0, 0.0, 0.32), (0.175, 0.46, 0.14), subdivisions=4), HAIR)
    b.add(nh.ellipsoid((0, 0.33, 0.26), (0.15, 0.13, 0.13), subdivisions=3), HAIR)   # rump to the tail
    # neck under the nuchal edge
    b.add(nh.ellipsoid((0, -0.48, 0.255), (0.12, 0.10, 0.105), subdivisions=3), SKIN)
    # nuchal band: closes the shell's front opening over the neck
    b.add(nh.ellipsoid((0, -0.465, 0.345), (0.125, 0.055, 0.075), subdivisions=3), SHELL)
    # legs: short, stout, mostly under the skirt
    legs = []
    for sx in (-1, 1):
        for (y, front) in ((-0.36, True), (0.27, False)):
            x = sx * 0.145
            top = Vector((x * 0.85, y, 0.27))
            knee = Vector((x * 1.05, y + (-0.01 if front else 0.035), 0.12))
            foot = Vector((x * 1.08, y - 0.03, 0.035))
            b.add(nh.tube([tuple(top), tuple(knee), tuple(foot)], [0.068, 0.055, 0.042], sides=12), HAIR)
            b.add(nh.ellipsoid(tuple(foot + Vector((0, -0.03, -0.01))), (0.048, 0.07, 0.028), subdivisions=3), FOOT)
            legs.append((foot, front, sx))
    fused = b.fuse(voxel=0.010, smooth=3, smooth_factor=0.5, max_tris=4000)
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    # repaint: darker fur low on the legs
    for f in fused.faces:
        for l in f.loops:
            co = l.vert.co
            c = l[col]
            c = (c[0], c[1], c[2])
            if co.y > -0.47 and co.z < 0.21:
                c = nh.lerp(HAIR, FOOT, nh.smoothstep(0.12, 0.03, co.z))
            l[col] = (c[0], c[1], c[2], 1.0)

    mb = nh.MeshBuilder()
    mb.add(fused)
    mb.add(carapace(), carapace_colour)
    mb.add(tail(), tail_colour)
    # the head: its own finer fuse, with the shield, horns, eyes, ears and mouth added crisp
    head = build_head()
    add_face(mb, head)
    mb.add(head)
    # claws: three long curved digging claws on the forefeet, five short ones behind
    for foot, front, sx in legs:
        spread = (-0.5, 0.0, 0.5) if front else (-0.7, -0.35, 0.0, 0.35, 0.7)
        for a in spread:
            base = foot + Vector((math.sin(a) * 0.032, -0.085, 0.008))
            ln = (0.085 if abs(a) < 0.1 else 0.065) if front else 0.035
            dirv = Vector((math.sin(a) * 0.35, -1.0, 0.0)).normalized()
            p1 = base + dirv * ln * 0.55 + Vector((0, 0, -0.004))
            p2 = base + dirv * ln + Vector((0, 0, -0.02))
            mb.add(nh.tube([tuple(base), tuple(p1), tuple(p2)], [0.011 if front else 0.008, 0.007, 0.0], sides=6,
                           scale_xy=(0.7, 1.0)), CLAW, alpha=nh.HORN_ALPHA)
    obj = mb.to_object("PeltephilusFerox")
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "PeltephilusFerox", ground=(0.45, 0.42, 0.30), views=((35, 20), (-90, 5), (-20, 10)))
