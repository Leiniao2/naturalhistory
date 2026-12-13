"""
Procedural Echinochiton dufoei (Ordovician chiton, Forreston Member of the Grand Detour Formation, Wisconsin; the oldest chiton known
from a complete, articulated specimen) for map colonies (Fixed style).

A small chiton a few centimetres long: an oval, low body covered by a row of eight
overlapping, arched shell plates (valves) set in a fleshy girdle, like all chitons, but
with a striking extra: long, hollow, flexible spines set round the body margin
("circumsomal", Pojeta et al. 2003, 2010), a long pair beside each valve and a fan round the
head, sticking out sideways, back and a little up - a defence against predators. It crept slowly over the sea floor on its
broad muscular foot, scraping algae and films of microbes with its rasping tongue.
Olive-brown valves with pale bands, buff girdle, pale spines. Pivot on the sea floor
(z = 0), facing -Y.

Usage:
  blender --background --python tools/blender/echinochiton_dufoei.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EchinochitonDufoei.fbx
"""

import math
import sys

import bmesh
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_b2_ordovician_kit as kit  # noqa: E402

NAME = "EchinochitonDufoei"
VALVE = (0.44, 0.40, 0.26)
VALVE_LIGHT = (0.72, 0.66, 0.46)
GIRDLE = (0.70, 0.60, 0.44)
GIRDLE_DARK = (0.50, 0.42, 0.30)
SPINE = (0.86, 0.80, 0.64)
FOOT = (0.84, 0.66, 0.54)

LEN, WID = 0.62, 0.27   # half-length / half-width of the girdle (elongate, cf. Chelodes/Matthevia)


def arched_plate(y0, y1, half_w, z_crest, arch=1.05, thick=0.016, lift=0.025, nx=14, ny=5):
    """One valve: a thin plate arched across the body (circular arc of half-angle `arch`),
    with a low median keel; its rear edge is raised by `lift` so it laps over the next valve."""
    R = half_w / math.sin(arch)
    bm = bmesh.new()
    top, bot = [], []
    for j in range(ny + 1):
        v = j / ny
        y = y0 + (y1 - y0) * v
        rt, rb = [], []
        for i in range(nx + 1):
            a = -arch + 2 * arch * i / nx
            x = R * math.sin(a)
            z = z_crest + R * (math.cos(a) - 1.0) + lift * v
            z += 0.012 * max(0.0, 1.0 - abs(a) / 0.25)            # keel
            # rounded front/back corners of the plate
            x *= 1.0 - 0.10 * (abs(2 * v - 1) ** 4)
            rt.append(bm.verts.new((x, y, z)))
            rb.append(bm.verts.new((x * 0.97, y, z - thick)))
        top.append(rt)
        bot.append(rb)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new([top[j][i], top[j][i + 1], top[j + 1][i + 1], top[j + 1][i]])
            bm.faces.new([bot[j][i], bot[j + 1][i], bot[j + 1][i + 1], bot[j][i + 1]])
    for j in range(ny):
        for i in (0, nx):
            bm.faces.new([top[j][i], top[j + 1][i], bot[j + 1][i], bot[j][i]])
    for j in (0, ny):
        for i in range(nx):
            bm.faces.new([top[j][i], bot[j][i], bot[j][i + 1], top[j][i + 1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def build():
    mb = nh.MeshBuilder()
    # girdle: one low oval dome, flat sole, a broad margin round the valves
    girdle = nh.uv_ellipsoid((0, 0, 0.0), (WID, LEN, 0.12), 40, 14)
    for v in girdle.verts:
        v.co.z = max(v.co.z, 0.0)
    mb.add(girdle, lambda co, n: nh.lerp(GIRDLE, GIRDLE_DARK,
                                          0.45 * nh.smoothstep(0.3, 0.8, 0.5 + 0.5 * noise.noise(co * 40))))
    # eight valves, front ones lapping over the ones behind
    n = 8
    span = 2 * LEN * 0.84
    seg = span / n
    tops = []
    for i in range(n):
        y0 = -LEN * 0.84 + i * seg - 0.012
        y1 = y0 + seg * 1.12
        hw = WID * (0.60 if 0 < i < n - 1 else 0.50) * (1.0 - 0.10 * abs(i - 3.5) / 3.5)
        yc = (y0 + y1) / 2
        zc = 0.12 * math.sqrt(max(0.0, 1 - (yc / LEN) ** 2)) + 0.05

        def col(co, nn, y0=y0, y1=y1, hw=hw):
            t = (co.y - y0) / (y1 - y0)
            c = nh.lerp(VALVE, VALVE_LIGHT, 0.45 * nh.smoothstep(0.35, 1.0, abs(co.x) / hw))
            c = nh.lerp(c, VALVE_LIGHT, 0.4 * nh.smoothstep(0.75, 1.0, t))
            return c
        mb.add(arched_plate(y0, y1, hw, zc), col)
        tops.append((yc, zc))
    # circumsomal hollow spines from the girdle margin: one long pair beside each valve,
    # a fan round the head and a pair at the tail, pointing out, back and a little up
    spines = []
    for i, (yc, zc) in enumerate(tops):
        spines.append((yc, 0.36 + 0.02 * math.sin(i * 1.7), 0.35 + 0.05 * i, 0.30))
    for k, (fy, ang) in enumerate(((-0.92, 0.0), (-0.98, 0.0))):
        pass
    for sx in (-1, 1):
        for yc, Ls, back, up in spines:
            ex = WID * math.sqrt(max(0.0, 1 - (yc / LEN) ** 2))
            b = Vector((sx * (ex - 0.03), yc, 0.035))
            d = Vector((sx * 1.0, back, up)).normalized()
            mid = b + d * Ls * 0.5 + Vector((0, 0.03, 0.0))
            mb.add(nh.tube([b, mid, b + d * Ls + Vector((0, 0.06, 0))], [0.017, 0.012, 0.0], sides=6), SPINE)
        for k, a in enumerate((0.35, 0.8)):            # front fan
            yb = -LEN * math.cos(a * 0.9)
            ex = WID * math.sin(a * 0.9)
            b = Vector((sx * ex * 0.9, yb + 0.02, 0.035))
            d = Vector((sx * math.sin(a), -math.cos(a), 0.25)).normalized()
            mb.add(nh.tube([b, b + d * 0.12, b + d * 0.24], [0.014, 0.010, 0.0], sides=6), SPINE)
        b = Vector((sx * 0.06, LEN * 0.95, 0.035))      # tail pair
        d = Vector((sx * 0.5, 1.0, 0.2)).normalized()
        mb.add(nh.tube([b, b + d * 0.14, b + d * 0.28], [0.015, 0.010, 0.0], sides=6), SPINE)
    return kit.finish_fixed(mb, NAME, roughness=0.5)


if __name__ == "__main__":
    nh.run(build, NAME, **kit.VIEWS)
