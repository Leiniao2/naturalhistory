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
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402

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


def carapace(sub=5):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized()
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
        v.co = Vector((x, y, z))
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


def build():
    b = nh.MeshBuilder()
    b.add(carapace(), SHELL)
    b.add(nh.ellipsoid((0, 0.0, RIM_Z + 0.02), (RX * 0.78, RY * 0.80, 0.14), subdivisions=4), BELLY)

    # head: short, deep, blunt, carried low under the front notch; bony head shield
    hy, hz = -RY - 0.09, 0.50
    b.add(nh.ellipsoid((0, hy + 0.05, hz + 0.02), (0.19, 0.17, 0.18), subdivisions=4), SKIN)        # cranium
    b.add(nh.ellipsoid((0, hy - 0.15, hz - 0.05), (0.15, 0.16, 0.19), subdivisions=4), SKIN)       # deep blunt snout
    b.add(nh.ellipsoid((0, hy - 0.03, hz - 0.16), (0.13, 0.14, 0.10), subdivisions=3), SKIN)        # deep lower jaw
    b.add(nh.ellipsoid((0, hy + 0.18, hz + 0.0), (0.17, 0.16, 0.17), subdivisions=3), SKIN)        # short neck
    b.add(nh.ellipsoid((0, hy - 0.01, hz + 0.13), (0.15, 0.16, 0.06), subdivisions=4), CAP)         # head shield
    for sx in (-1, 1):  # small rounded ears behind the shield
        b.add(nh.ellipsoid((sx * 0.14, hy + 0.13, hz + 0.13), (0.03, 0.04, 0.055), subdivisions=2), SKIN)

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

    fused = b.fuse(voxel=0.017, smooth=3, smooth_factor=0.5, max_tris=14000)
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
                ny = v.co.y / RY
                if not on_tail and v.co.z < rim_z(max(-1, min(1, ny))) + 0.14:
                    c = nh.lerp(c, RIM, 0.5)
            l[col] = (c[0], c[1], c[2], 1.0)

    mb = nh.MeshBuilder()
    mb.add(fused)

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

    # eyes: small, mid-side on the deep head, under the shield
    for sx in (-1, 1):
        at = Vector((sx * 0.165, hy - 0.02, hz + 0.06))
        nh.eye(mb, at, (sx * 0.9, -0.35, 0.2), 0.017, SKIN, forward=(0, -1, 0))
    for sx in (-1, 1):
        mb.add(nh.ellipsoid((sx * 0.05, hy - 0.305, hz - 0.03), (0.018, 0.011, 0.014), subdivisions=2), (0.10, 0.08, 0.07))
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
