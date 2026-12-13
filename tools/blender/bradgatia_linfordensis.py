"""
Procedural Bradgatia linfordensis (Ediacaran rangeomorph) for the map, Fixed style.

A low, cabbage-like "petalage" about 20 cm across: eight spoon-shaped rangeomorph petals rise
and fan outward from one small basal knob, cupped toward the centre like the leaves of an
opening cabbage (Flude & Narbonne 2008; Wikipedia reconstruction; Hoyal Cuthill & Conway Morris
2014 fig. 3). Each petal is two half-blades either side of a midrib; a half-blade is a grid laid
along its primary branches - oblique ridges sweeping up and out from the midrib, alternating
between the sides - each corrugated across into secondary branches, with a colour hint of a
third order (the same construction as charnia_masoni.py). Pale pinkish tan.
Pivot at the base (z = 0), faces -Y.

Output: Assets/Resources/Models/Species/Bradgatia.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_b2_ediacaran_plan as ep  # noqa: E402

CREST = (0.90, 0.72, 0.60)
BLADE = (0.78, 0.56, 0.45)
FURROW = (0.36, 0.21, 0.16)
AXIS = (0.66, 0.46, 0.36)
BASE = (0.55, 0.40, 0.32)

N_PETALS = 8
PRIMARIES = 8        # primary branches per side of a petal (Wikipedia reconstruction: 6-8)
SECONDARIES = 3
ROWS_PER = 3
SLANT = 1.6
SHEAR = 0.6


def outline(v):
    """Spoon / obovate petal: narrow stalk-like base, broadest at about 0.65, rounded tip."""
    v = max(0.0, min(1.0, v))
    w = 0.10 + 0.90 * nh.smoothstep(0.0, 0.62, v) ** 0.8
    return w * max(0.0, 1.0 - ((v - 0.62) / 0.38) ** 2 if v > 0.62 else 1.0) ** 0.5


def half_blade(side, length, width, thick, primaries, seed):
    """One side of a petal (x across, z along, front toward -Y) as a closed front/back grid."""
    bm = bmesh.new()
    vcol = {}
    cols = SECONDARIES * 2
    off = 0.0 if side > 0 else 0.5
    s_lo = -SLANT - 1.0 - off
    rows = int((primaries + SLANT + 2.0) * ROWS_PER)
    front, back = [], []
    for j in range(rows + 1):
        s = s_lo + j / ROWS_PER
        frow, brow = [], []
        for i in range(cols + 1):
            q = i / cols
            p = (s + off) - math.floor(s + off)
            u = min(1.0, q + SHEAR / SECONDARIES * (p - 0.5) * (q > 0) * (q < 1))
            v = (s + SLANT * (0.55 * u + 0.45 * u * u)) / primaries
            vc = max(0.0, min(1.0, v))
            w = width * outline(vc)
            x = side * (0.05 * width * (1.0 - vc) + u * w)
            z = vc * length
            env = math.sqrt(max(0.0, 1.0 - u ** 2.2)) * (max(w, 1e-4) / width) ** 0.6
            prim = 0.5 - 0.5 * math.cos(p * math.tau)
            sec = 1.0 if i % 2 else 0.0
            t = thick * env * (0.30 + 0.40 * prim + 0.30 * sec * prim)
            tert = 0.5 + 0.5 * math.sin((q * cols * 2 + p * 3.0) * math.pi)
            c = nh.lerp(FURROW, BLADE, nh.smoothstep(0.0, 0.5, prim))
            c = nh.lerp(c, CREST, prim * sec)
            c = nh.lerp(c, FURROW, (1.0 - sec) * prim * 0.45 + 0.1 * tert)
            c = nh.lerp(c, AXIS, nh.smoothstep(0.08, 0.0, u) * 0.6)
            k = 1.0 + 0.06 * noise.noise(Vector((x * 30, z * 30, seed + side * 3.0)))
            c = tuple(min(1.0, a * k) for a in c)
            vf = bm.verts.new((x, -t, z))
            vb = bm.verts.new((x, t, z)) if i < cols else vf
            vcol[vf] = vcol[vb] = c
            frow.append(vf)
            brow.append(vb)
        front.append(frow)
        back.append(brow)
    for j in range(rows):
        for i in range(cols):
            # explicit winding (front faces -Y on both sides); recalc_face_normals on this thin,
            # partly open shell flips patches of faces
            for grid, flip in ((front, side < 0), (back, side > 0)):
                quad = [grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]]
                if flip:
                    quad.reverse()
                if len(set(quad)) < 3:
                    continue
                try:
                    bm.faces.new(list(dict.fromkeys(quad)))
                except ValueError:
                    pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7)
    vcol = {v: vcol.get(v, BLADE) for v in bm.verts}
    return bm, vcol


def shape_petal(bm, length, width, cup, flare):
    """Cup the petal (edges toward the front, -Y = the centre of the bush) and curl the upper
    part outward (+Y)."""
    for v in bm.verts:
        s = v.co.x / width
        t = v.co.z / length
        v.co.y += -cup * width * s * s + flare * length * t ** 2.2


def petal(length, primaries, seed):
    width = length * 0.30          # half-width: whole petal w/l about 0.6
    thick = length * 0.022
    parts = [half_blade(side, length, width, thick, primaries, seed) for side in (-1, 1)]
    for bm, _ in parts:
        shape_petal(bm, length, width, 0.30, 0.10)
    pts, rad = [], []
    for k in range(10):
        t = k / 9
        z = length * 0.92 * t
        pts.append((0.0, -0.0 + 0.10 * length * (z / length) ** 2.2, z))
        rad.append(length * (0.016 * (1 - t) + 0.006 * t) if k < 9 else 0.0)
    rib = nh.tube(pts, rad, sides=6, scale_xy=(0.8, 1.0))
    return parts, rib


def build():
    rng = random.Random(4)
    mb = nh.MeshBuilder()
    for i in range(N_PETALS):
        inner = i % 2 == 1                    # two staggered whorls so the petals don't cut through each other
        yaw = i / N_PETALS * 360 + rng.uniform(-6, 6)
        lean = rng.uniform(9, 14) if inner else rng.uniform(26, 32)
        L = rng.uniform(0.130, 0.145) if inner else rng.uniform(0.150, 0.165)
        parts, rib = petal(L, PRIMARIES, i * 1.7)
        r0 = 0.004 if inner else 0.010
        x0, y0 = -r0 * math.sin(math.radians(yaw)), r0 * math.cos(math.radians(yaw))
        for bm, vcol in parts:
            ep.place(bm, x0, y0, yaw, -lean, z=0.006)
            nf_add(mb, bm, vcol)
        mb.add(ep.place(rib, x0, y0, yaw, -lean, z=0.006), AXIS)
    mb.add(nh.uv_ellipsoid((0, 0, 0.004), (0.016, 0.016, 0.010), 14, 6), BASE)
    return ep.finish(mb, "Bradgatia")


def nf_add(mb, bm, vcol):
    ep.nf.add_colored(mb, bm, {v: vcol[v] for v in bm.verts if v in vcol})


if __name__ == "__main__":
    ep.export(build, "Bradgatia")
