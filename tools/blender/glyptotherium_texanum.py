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
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402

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


def carapace(sub=5):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized()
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
        v.co = Vector((x, y, z))
    return bm


def build():
    b = nh.MeshBuilder()
    b.add(carapace(), SHELL)
    # belly and flanks of skin under the shell
    b.add(nh.ellipsoid((0, 0.0, RIM_Z + 0.02), (RX * 0.78, RY * 0.80, 0.11), subdivisions=4), BELLY)

    # head: short, deep and blunt, under the front notch; a bony head shield on top
    hy, hz = -RY - 0.07, 0.36
    b.add(nh.ellipsoid((0, hy + 0.04, hz + 0.02), (0.16, 0.14, 0.15), subdivisions=4), SKIN)        # cranium
    b.add(nh.ellipsoid((0, hy - 0.11, hz - 0.04), (0.135, 0.12, 0.16), subdivisions=4), SKIN)       # deep blunt snout
    b.add(nh.ellipsoid((0, hy - 0.03, hz - 0.13), (0.11, 0.12, 0.08), subdivisions=3), SKIN)        # deep lower jaw
    b.add(nh.ellipsoid((0, hy + 0.12, hz - 0.02), (0.12, 0.10, 0.11), subdivisions=3), SKIN)        # short neck
    b.add(nh.ellipsoid((0, hy - 0.01, hz + 0.105), (0.125, 0.13, 0.05), subdivisions=4), CAP)       # head shield
    for sx in (-1, 1):  # small rounded ears behind the shield
        b.add(nh.ellipsoid((sx * 0.11, hy + 0.10, hz + 0.10), (0.025, 0.035, 0.045), subdivisions=2), SKIN)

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

    fused = b.fuse(voxel=0.014, smooth=3, smooth_factor=0.5, max_tris=13000)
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
                ny = v.co.y / RY
                if not on_tail and v.co.z < rim_z(max(-1, min(1, ny))) + 0.12:
                    c = nh.lerp(c, RIM, 0.5)
            l[col] = (c[0], c[1], c[2], 1.0)

    mb = nh.MeshBuilder()
    mb.add(fused)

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

    # eyes: small, mid-side on the deep head, just under the shield
    for sx in (-1, 1):
        at = Vector((sx * 0.128, hy - 0.05, hz + 0.04))
        nh.eye(mb, at, (sx * 0.9, -0.35, 0.2), 0.014, SKIN, forward=(0, -1, 0))
    # nostrils on the blunt snout tip
    for sx in (-1, 1):
        mb.add(nh.ellipsoid((sx * 0.045, hy - 0.225, hz - 0.02), (0.016, 0.010, 0.012), subdivisions=2), (0.10, 0.08, 0.07))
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
