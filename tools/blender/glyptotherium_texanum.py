"""
Procedural Glyptotherium texanum (Pliocene to Early Pleistocene of southern North America
and Central America) for map colonies: a glyptodont about 2.2-2.5 m long including the
tail, with a carapace about 1.4 m long (Gillette & Ray 1981).

Measured on the Texas (G. floridanum) and Arizona (G. arizonae) mounts and Glyptodon mounts
seen from the side, front and above (tools/dossiers/animals/glyptotherium_texanum.md):
  * a tall, rigid domed carapace (rim-to-top about 0.6 of its length, width about 0.72),
    highest a little in front of the middle, its sides near-vertical down to a rim of
    conical marginal osteoderms that stops about a fifth of the height above the ground;
    the rim rises into a notch over the head and over the tail;
  * a short, deep, blunt head under the front notch with a bony head shield;
  * very short, stout pillar legs, only the lower legs and broad hoof-like clawed feet
    showing below the rim;
  * a long conical tail (about half the carapace length) of 8-9 armoured rings studded with
    conical osteoderms, held sloping down, no club.
Pale sandy brown shell with cream rosette centres (colour inferred). Faces -Y, pivot on the
ground. Custom geometry here (not the shared nh_neo_armour body, whose low ellipsoid shell
reached the ground).

Usage:
  blender --background --python tools/blender/glyptotherium_texanum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GlyptotheriumTexanum.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import glyptodon_clavipes as glyptodon  # noqa: E402  (rosette_shell)

NAME = "GlyptotheriumTexanum"
SHELL = (0.63, 0.52, 0.37)
SHELL_PALE = (0.74, 0.64, 0.48)
SEAM = (0.36, 0.28, 0.18)
RIM = (0.42, 0.33, 0.22)
SKIN = (0.40, 0.35, 0.30)
BELLY = (0.30, 0.26, 0.22)
CAP = (0.50, 0.41, 0.29)
CLAW = (0.20, 0.17, 0.13)

# carapace (model units ~ metres): half-length, half-width, centre and top heights, rim height
RY, RX = 0.70, 0.50
RIM_Z = 0.16          # lower edge of the rim at mid-length
ZC = 0.56             # widest level of the shell
TOP = 1.06            # top of the dome


def _ss(e0, e1, x):
    return nh.smoothstep(min(e0, e1), max(e0, e1), x) if e0 < e1 else 1.0 - nh.smoothstep(e1, e0, x)


def rim_z(ny):
    """Lower edge of the carapace at a given unit-length position (-1 front, +1 rear)."""
    return RIM_Z + 0.17 * _ss(-0.62, -0.98, ny) + 0.10 * _ss(0.70, 0.98, ny) - 0.02 * math.exp(-((ny - 0.2) / 0.4) ** 2)


def shell_point(n):
    """The carapace surface point for a unit direction n."""
    ny = n.y
    # outline from above: a rounded oblong, a little broader behind the middle
    x = RX * n.x * (1.0 + 0.04 * ny - 0.05 * ny * ny)
    y = RY * math.copysign(abs(ny) ** 0.85, ny)   # blunt, rounded ends from above
    if n.z >= 0:
        # dome: highest a little in front of the middle; the rear slope long and slightly
        # concave over the hips (convex pre-iliac, concave post-iliac)
        h = (TOP - ZC) * (1.0 + 0.04 * (-ny))
        z = ZC + h * (n.z ** 0.92)
        # peak a little forward: the front falls steeply, the rear in a long flatter slope
        z += 0.05 * math.sin(math.pi * n.z) * (-ny) * (1 - abs(ny))
        z -= 0.05 * max(0.0, ny) * n.z * (1 - n.z) * 4
    else:
        fl = rim_z(ny)
        t = min(1.0, -n.z * 2.4)
        z = ZC - (ZC - fl) * t
        x *= 1.0 - 0.05 * t * t   # the sides tuck in slightly to the rim
    return Vector((x, y, z))


def carapace(sub=5, scale=1.0):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in bm.verts:
        p = shell_point(v.co.normalized())
        v.co = Vector((p.x * scale, p.y * scale, p.z * scale + (1 - scale) * ZC))
    return bm


# ---------------------------------------------------------------- head and face
# Measured on the juvenile G. texanum skull (Commons "Juvenile Glyptotherium texanum skull with
# bite marks"), the G. arizonae mount seen head-on (Commons "Glyptotherium.jpg"), the Glyptodon skull (MNHN, Commons "Glyptodon skull IMG 8111"; G. munizi skull
# outlines in lateral and anterior view, Swiss J. Palaeontol. 2023, fig. 2) and on life
# restorations (Tetrapod Zoology 2025 montage): a short, very deep, blunt head; a thick flat
# cephalic shield of polygonal osteoderms over the whole roof, from the nose to behind the eyes;
# the orbits high under the shield edge about 0.3 of the head length behind the snout tip; the
# nose a blunt forward-facing pad with large nostrils; the cheeks flare wide and low over the
# huge descending jugal processes; a very deep lower jaw; small rounded ears behind the shield.
HY0, HL = -0.98, 0.34   # snout tip (y) and head length; the back of the head is at HY0 + HL
# (the old head's length and depth, under the front notch of this smaller carapace)
NOSE = (0.27, 0.21, 0.19)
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


HEAD_TOP = [(0.0, 0.385), (0.12, 0.418), (0.35, 0.452), (0.6, 0.468), (1.0, 0.468)]
HEAD_BOT = [(0.0, 0.235), (0.15, 0.192), (0.35, 0.155), (0.55, 0.125), (0.78, 0.14), (1.0, 0.235)]
HEAD_WT = [(0.0, 0.066), (0.3, 0.094), (0.6, 0.112), (1.0, 0.112)]     # half-width at the roof
HEAD_WB = [(0.0, 0.066), (0.2, 0.10), (0.45, 0.152), (0.7, 0.155), (1.0, 0.115)]   # at the jaw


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
    sw = [(0.0, 0.074), (0.15, 0.102), (0.35, 0.124), (0.6, 0.13), (0.85, 0.124), (1.0, 0.105)]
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
    b.add(carapace(scale=0.985), SHELL)   # the solid body; the rosette shell (below) covers it
    # belly and flanks of skin under the shell
    b.add(nh.ellipsoid((0, 0.0, RIM_Z + 0.02), (RX * 0.78, RY * 0.80, 0.11), subdivisions=4), BELLY)

    # legs: very short stout pillars, hind ones heavier; broad hoof-like feet
    feet = []
    for (x, y, r, rf) in ((-0.27, -0.36, 0.11, 0.12), (0.27, -0.36, 0.11, 0.12),
                          (-0.28, 0.36, 0.13, 0.14), (0.28, 0.36, 0.13, 0.14)):
        sx = 1 if x > 0 else -1
        b.add(nh.tube([(x * 0.85, y, RIM_Z + 0.10), (x, y, 0.12), (x + sx * 0.01, y - 0.01, 0.05)],
                      [r * 1.25, r, r * 0.95], sides=14), SKIN)
        b.add(nh.ellipsoid((x + sx * 0.01, y - 0.03, 0.045), (rf, rf * 1.15, 0.05), subdivisions=3), SKIN)
        feet.append((Vector((x + sx * 0.01, y - 0.03, 0.0)), rf, 4 if y < 0 else 5))

    # tail: a long cone of armoured rings, sloping down from the rear notch
    t0 = Vector((0, RY * 0.86, 0.46))
    t1 = Vector((0, RY + 0.62, 0.13))
    tp = [t0.lerp(t1, k / 4) + Vector((0, 0, 0.03 * math.sin(math.pi * k / 4))) for k in range(5)]
    tr = [0.17, 0.14, 0.11, 0.085, 0.06]
    b.add(nh.tube([tuple(p) for p in tp], tr, sides=16), SHELL)
    b.add(nh.tube([tuple(tp[-1]), tuple(tp[-1] + (tp[-1] - tp[-2]).normalized() * 0.06)], [0.06, 0.035], sides=12), SHELL)

    fused = b.fuse(voxel=0.014, smooth=3, smooth_factor=0.5, max_tris=4400)
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")

    def cdist(c, ref):
        return sum((c[i] - ref[i]) ** 2 for i in range(3))

    # classify vertices by their copied colour, then emboss and paint the rosette osteoderms
    vcol = {}
    for f in fused.faces:
        for l in f.loops:
            vcol[l.vert] = l[col]
    armour = {}
    for v, c in vcol.items():
        if cdist(c, SHELL) < min(cdist(c, SKIN), cdist(c, BELLY), cdist(c, CAP)):
            on_tail = v.co.y > RY * 0.9
            dist, _p = noise.voronoi(v.co * (15.0 if not on_tail else 20.0), distance_metric="DISTANCE")
            d = dist[1] - dist[0]
            if on_tail:   # the carapace itself is covered by the rosette shell: no emboss poking through
                v.co += v.normal * 0.008 * nh.smoothstep(0.0, 0.25, d)
            armour[v] = (d, on_tail)
        elif cdist(c, CAP) < min(cdist(c, SKIN), cdist(c, BELLY)):
            dist, _p = noise.voronoi(v.co * 22.0, distance_metric="DISTANCE")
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
                c = nh.lerp(SEAM, nh.lerp(SHELL, SHELL_PALE, nh.smoothstep(0.25, 0.6, d)), nh.smoothstep(0.02, 0.08, d))
                if not on_tail:
                    c = SEAM   # under the rosette shell: dark, like its seams, wherever it shows
                ny = v.co.y / RY
                if not on_tail and v.co.z < rim_z(max(-1, min(1, ny))) + 0.12:
                    c = nh.lerp(c, RIM, 0.5)
            l[col] = (c[0], c[1], c[2], 1.0)

    mb = nh.MeshBuilder()
    mb.add(fused)
    # the carapace armour as real hexagonal osteoderms (rosette_shell of glyptodon_clavipes.py): raised
    # pale centres and dark seams, the rosettes seen on the mounts
    mb.add(glyptodon.rosette_shell(shell_point, sub=4, keep=lambda n: n.z > -0.40, pale=SHELL_PALE, base=SHELL,
                                   seam_col=SEAM, centre=Vector((0, 0, ZC * 0.6))))

    # conical marginal osteoderms along the rim (the scalloped lower edge seen in every mount)
    n_rim = 64
    for i in range(n_rim):
        a = (i + 0.5) / n_rim * math.tau
        ny = math.cos(a)
        if ny > 0.93:      # leave the tail notch open
            continue
        nx = math.sin(a)
        s = math.sqrt(nx * nx + ny * ny)
        x = RX * nx / s * (1.0 + 0.04 * ny - 0.05 * ny * ny) * 0.955
        y = RY * ny / s * 0.985
        z = rim_z(ny) + 0.015
        out = Vector((x / RX ** 2, y / RY ** 2, 0)).normalized()
        base = Vector((x, y, z)) - out * 0.02
        tip = base + out * 0.045 + Vector((0, 0, -0.02))
        k = 1.0 if ny > -0.6 else 0.8
        mb.add(nh.tube([tuple(base + Vector((0, 0, 0.03))), tuple(tip)], [0.030 * k, 0.014], sides=7), RIM)

    # knobbly conical osteoderms round the rear edge of each tail ring
    rings = 8
    for i in range(rings):
        t = (i + 0.6) / (rings + 0.6)
        seg = min(3, int(t * 4))
        p = tp[seg].lerp(tp[seg + 1], t * 4 - seg)
        r = tr[seg] + (tr[seg + 1] - tr[seg]) * (t * 4 - seg)
        fwd = (tp[seg + 1] - tp[seg]).normalized()
        side = fwd.cross(Vector((0, 0, 1))).normalized()
        up = side.cross(fwd).normalized()
        nk = 11 if i < 5 else 9
        for k in range(nk):
            a = (k + 0.5 * (i % 2)) / nk * math.tau
            d = side * math.cos(a) + up * math.sin(a)
            if d.z < -0.55:
                continue   # none under the tail
            base = p + d * r * 0.85
            mb.add(nh.tube([tuple(base), tuple(base + d * (0.035 - 0.002 * i) + fwd * 0.015)],
                           [0.026 - 0.0015 * i, 0.007], sides=6), SHELL)

    # the head and face, fused on their own (finer than the shell)
    head = build_head()
    head_copy = head.copy()
    mb.add(head)
    add_face(mb, head_copy)
    head_copy.free()
    # short blunt hoof-like claws
    for (c, rf, nd) in feet:
        for j in range(nd):
            a = (j / (nd - 1) - 0.5) * 1.5
            base = c + Vector((math.sin(a) * rf * 0.85, -math.cos(a) * rf * 1.0, 0.03))
            dirv = Vector((math.sin(a) * 0.5, -1.0, -0.6)).normalized()
            mb.add(nh.tube([tuple(base - dirv * 0.01), tuple(base + dirv * 0.04)], [0.022, 0.008], sides=6), CLAW)

    obj = mb.to_object(NAME)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.45, 0.42, 0.30), views=((35, 20), (-90, 5), (0, 10)))
