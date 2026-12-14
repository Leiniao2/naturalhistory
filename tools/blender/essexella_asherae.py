"""
Procedural Essexella asherae (Late Carboniferous, Mazon Creek, Illinois): a burrowing sea
anemone (Actiniaria; Plotnick, Young & Hagadorn 2023), long thought to be a jellyfish.

Modelled as it sat in life, partly buried upright in soft mud (Fixed style, pivot on the
ground at z = 0): the smooth bulb-like pedal disc (the old "bell") is buried and not
modelled; a low collar of mud rings the column where it leaves the sediment. Above it rises
the column (scapus, the old "skirt"), a slightly barrel-shaped cylinder about 1.7 times as
tall as wide, covered in offset rows of low diamond-shaped tubercles (the reconstruction in
Plotnick et al. 2023 fig. 15), widening a little into a smooth capitulum. On top, a shallow
oral disc with a slit mouth and a crown of 24 short finger-like tentacles in two cycles
(hexamerous; the fossils show short, thin, overlapping tentacles), the outer ones splayed
outward, the inner ones held up. Tentacle crown proportions follow living burrowing anemones
(Halcampa, Peachia, Edwardsia). Colour inferred: pale buff-orange translucent column,
cream tentacles banded with brown, brownish oral disc with pale radial lines.

Usage:
  blender --background --python tools/blender/essexella_asherae.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Essexella.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402

NAME = "Essexella"
SEED = 11
R = 0.26            # column radius at the mud surface
H = 0.86            # visible column height (mud surface to capitulum rim)
CAP_R = 0.30        # capitulum / oral disc margin radius
COLLAR_R = 0.50     # outer radius of the mud collar
COLLAR_H = 0.11     # collar height against the column

COLUMN = (0.78, 0.60, 0.44)
COLUMN_DARK = (0.56, 0.40, 0.30)
TUBER = (0.88, 0.74, 0.58)
CAPIT = (0.84, 0.70, 0.56)
DISC = (0.52, 0.36, 0.26)
DISC_LINE = (0.86, 0.78, 0.64)
MOUTH = (0.80, 0.50, 0.46)
MOUTH_DARK = (0.30, 0.14, 0.12)
TENT = (0.92, 0.86, 0.74)
TENT_BAND = (0.55, 0.36, 0.24)
TENT_TIP = (0.96, 0.92, 0.84)
MUD = (0.36, 0.32, 0.27)
MUD_LIGHT = (0.46, 0.41, 0.34)


def col_radius(z):
    t = z / H
    r = R * (1.0 + 0.06 * math.sin(math.pi * min(1.0, t * 1.1)))       # gentle barrel
    return r + (CAP_R - R * 1.0) * nh.smoothstep(0.80, 1.0, t) ** 1.5   # flaring capitulum


def tubercle(a, z):
    """Offset rows of diamond tubercles separated by grooves (a rhombic lattice), fading out
    on the capitulum: 1 on a tubercle's crown, 0 in the grooves."""
    n = 14                       # tubercles around
    u = a / math.tau * n
    v = z / (math.tau * R / n * 1.35)
    dp = abs((u + v) % 1.0 - 0.5)
    dq = abs((u - v) % 1.0 - 0.5)
    return nh.smoothstep(0.03, 0.30, 0.5 - max(dp, dq)) * (1.0 - nh.smoothstep(0.80, 0.88, z / H))


def column():
    n_a, n_z = 84, 36
    bm = bmesh.new()
    rings = []
    for i in range(n_z + 1):
        z = -0.03 + (H + 0.03) * i / n_z
        ring = []
        for j in range(n_a):
            a = j / n_a * math.tau
            r = col_radius(max(0.0, z)) * (1.0 + 0.06 * tubercle(a, z)
                                           + 0.015 * noise.noise(Vector((a * 1.5, z * 4, 2.0))))
            ring.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, z)))
        rings.append(ring)
    for p, q in zip(rings, rings[1:]):
        for j in range(n_a):
            k = (j + 1) % n_a
            bm.faces.new([p[j], p[k], q[k], q[j]])
    bm.faces.new(list(reversed(rings[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def color(co, n):
        a = math.atan2(co.y, co.x)
        t = co.z / H
        c = nh.lerp(COLUMN_DARK, COLUMN, nh.smoothstep(0.0, 0.35, t))
        c = nh.lerp(c, TUBER, nh.smoothstep(0.35, 0.8, tubercle(a, co.z)))
        return nh.lerp(c, CAPIT, nh.smoothstep(0.80, 0.92, t))
    return bm, color


def disc_z(rf):
    return H - 0.035 * (1.0 - rf * rf)


def oral_disc():
    n_r, n_t = 6, 96
    bm = bmesh.new()
    centre = bm.verts.new((0, 0, disc_z(0.0) - 0.01))
    rings = []
    for i in range(1, n_r + 1):
        rf = i / n_r
        rings.append([bm.verts.new((math.cos(j / n_t * math.tau) * CAP_R * rf,
                                    math.sin(j / n_t * math.tau) * CAP_R * rf, disc_z(rf)))
                      for j in range(n_t)])
    for j in range(n_t):
        bm.faces.new([centre, rings[0][j], rings[0][(j + 1) % n_t]])
    for p, q in zip(rings, rings[1:]):
        for j in range(n_t):
            k = (j + 1) % n_t
            bm.faces.new([p[j], p[k], q[k], q[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def color(co, n):
        rf = math.hypot(co.x, co.y) / CAP_R
        m = math.hypot(co.x / 0.07, co.y / 0.03)
        if m < 0.5:
            return MOUTH_DARK
        if m < 1.0:
            return MOUTH
        return nh.lerp(DISC, DISC_LINE, 0.35 * nh.smoothstep(0.6, 1.0, rf))
    return bm, color


def tentacle(rng, angle, rf, length, tilt_deg):
    """Short finger-like tentacle rising from the disc margin and bending outward."""
    r0 = CAP_R * rf
    base = Vector((math.cos(angle) * r0, math.sin(angle) * r0, disc_z(rf) - 0.012))
    out = Vector((math.cos(angle), math.sin(angle), 0.0))
    t0 = math.radians(tilt_deg * 0.4)
    t1 = math.radians(tilt_deg + rng.uniform(-8, 8))
    steps = 6
    seg = length * rng.uniform(0.9, 1.1) / steps
    rad = 0.026 * rng.uniform(0.9, 1.1)
    pts, radii, p = [], [], base.copy()
    for k in range(steps + 1):
        t = k / steps
        pts.append(p.copy())
        radii.append(rad * (1.0 - 0.55 * t))
        tilt = t0 + (t1 - t0) * t
        p += (out * math.sin(tilt) + Vector((0, 0, math.cos(tilt)))) * seg
    bm = nh.tube(pts, radii, sides=6)
    total = length

    def color(co, n):
        t = min(1.0, (co - base).length / total)
        band = nh.smoothstep(0.75, 0.95, 0.5 + 0.5 * math.cos(t * math.tau * 3.0))
        c = nh.lerp(TENT, TENT_BAND, band * 0.75 * (1.0 - nh.smoothstep(0.75, 0.9, t)))
        return nh.lerp(c, TENT_TIP, nh.smoothstep(0.85, 1.0, t))
    return bm, color


def mud_collar():
    """Low mound of displaced mud ringing the column (closed underneath at z = 0)."""
    n_r, n_t = 8, 72
    bm = bmesh.new()
    rings = []
    for i in range(n_r + 1):
        f = i / n_r
        rr = R * 0.97 + (COLLAR_R - R * 0.97) * f
        ring = []
        for j in range(n_t):
            a = j / n_t * math.tau
            wob = 1.0 + 0.06 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.5)))
            h = COLLAR_H * (0.5 + 0.5 * math.cos(math.pi * f)) ** 1.3 * (0.8 + 0.4 * noise.noise(Vector((a * 2, f * 3, 4.0))) + 0.2)
            ring.append(bm.verts.new((math.cos(a) * rr * wob, math.sin(a) * rr * wob, max(0.0, h))))
        rings.append(ring)
    for p, q in zip(rings, rings[1:]):
        for j in range(n_t):
            k = (j + 1) % n_t
            bm.faces.new([p[j], p[k], q[k], q[j]])
    bm.faces.new(rings[-1])           # flat underside (at z = 0)
    bm.faces.new(list(reversed(rings[0])))
    nh.outward(bm)

    def color(co, n):
        return nh.lerp(MUD_LIGHT, MUD, nh.smoothstep(0.0, COLLAR_H, co.z))
    return bm, color


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    mb.add(*mud_collar())
    mb.add(*column())
    mb.add(*oral_disc())
    # two hexamerous cycles of 12: outer longer, splayed outward; inner shorter, held up
    for cyc, (count, rf, length, tilt) in enumerate(((12, 0.93, 0.30, 62), (12, 0.80, 0.24, 28))):
        off = rng.random() * 0.1 + cyc * math.pi / 12
        for k in range(count):
            a = off + k / count * math.tau + rng.uniform(-0.04, 0.04)
            mb.add(*tentacle(rng, a, rf, length, tilt))
    obj = mb.to_object(NAME, roughness=0.4)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.04, 0.12, 0.18), ground=(0.36, 0.32, 0.27),
           views=((35, 30), (10, 75), (-90, 10)))
