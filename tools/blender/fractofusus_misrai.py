"""
Procedural Fractofusus misrai (Ediacaran rangeomorph, Mistaken Point, Newfoundland) for the map,
Fixed style: a reclining spindle-shaped frond lying flat on the deep seafloor.

A fusiform frond (the largest 15 cm long, w/l 0.30; Gehling & Narbonne 2007; Geol. Mag. 2022
measurements: mean ~10-11 cm, up to 28.6 cm, width ~0.3 of length) with two rows of first-order
rangeomorph branches (frondlets) offset between the rows (glide symmetry), 14 per row here (8 to
>30 in real specimens), each corrugated into secondary branches with a colour hint of a third
order. Built like charnia_masoni.py (two half-blades either side of a midline) but laid flat:
low relief, highest along the midline, branches sloping down toward the sediment with slightly
raised margins; flat underside on the seabed. A mature frond with two juveniles nearby (it
spread in clusters), joined by thin stolons. Pale pinkish beige, darker furrows.
Faces -Y (long axis along Y), pivot on the seabed.

Output: Assets/Resources/Models/Species/Fractofusus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_b2_ediacaran_plan as ep  # noqa: E402

CREST = (0.88, 0.72, 0.64)
BLADE = (0.76, 0.58, 0.50)
FURROW = (0.36, 0.24, 0.20)
AXIS = (0.50, 0.35, 0.30)

SECONDARIES = 4
ROWS_PER = 3
SLANT = 0.7          # branches only a little oblique (nearly across the spindle)
SHEAR = 0.6

# (x, y, length, yaw degrees, first-order branches per row)
FRONDS = [(0.0, 0.0, 0.150, 0, 14), (0.062, 0.040, 0.062, 38, 9), (-0.055, -0.052, 0.048, -25, 8)]


def outline(v):
    """Spindle: pointed at both ends, broadest a little past the middle."""
    v = max(0.0, min(1.0, v))
    return max(0.0, math.sin(math.pi * v)) ** 0.85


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
            x = side * (0.04 * width * (1.0 - vc) + u * w)
            z = vc * length
            env = math.sqrt(max(0.0, 1.0 - u ** 2.2)) * (max(w, 1e-4) / width) ** 0.6
            prim = 0.5 - 0.5 * math.cos(p * math.tau)
            sec = 1.0 if i % 2 else 0.0
            t = thick * env * (0.10 + 0.58 * prim + 0.32 * sec * prim)   # deep primary furrows
            tert = 0.5 + 0.5 * math.sin((q * cols * 2 + p * 3.0) * math.pi)
            c = nh.lerp(FURROW, BLADE, nh.smoothstep(0.08, 0.45, prim))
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


def spindle(length, prim, seed):
    width = length * 0.15                # half-width: w/l 0.30
    thick = length * 0.020
    ridge = length * 0.045               # midline high point above the seabed
    parts = []
    for side in (-1, 1):
        bm, vcol = half_blade(side, length, width, thick, prim, seed)
        # lay the blade flat: its front (-Y) becomes the upper surface (+Z), length along +Y
        nh.transform(bm, Matrix.Rotation(math.radians(-90), 4, "X"))
        for v in bm.verts:
            t = v.co.y / length
            w = width * max(outline(t), 1e-3)
            a = min(1.0, abs(v.co.x) / w)
            env = max(0.0, math.sin(math.pi * max(0.0, min(1.0, t)))) ** 0.5
            up = ridge * env * ((1.0 - a * a) * 0.85 + 0.15) + length * 0.006 * a ** 6 * env
            if v.co.z >= 0.0:            # upper surface
                v.co.z = v.co.z * 1.0 + up
            else:                         # underside flat on the seabed
                v.co.z = -0.0004
            v.co.y -= length * 0.5
        parts.append((bm, vcol))
    pts = [(0.0, (k / 9 - 0.5) * length * 0.96, 0.0) for k in range(10)]
    for k, p in enumerate(pts):
        t = k / 9
        env = math.sin(math.pi * (0.02 + 0.96 * t)) ** 0.5
        pts[k] = (0.0, p[1], ridge * env + thick * 0.35 * env)
    rad = [length * 0.014 * math.sin(math.pi * (0.04 + 0.92 * k / 9)) ** 0.6 for k in range(10)]
    rib = nh.tube(pts, rad, sides=6, scale_xy=(1.0, 0.6))
    return parts, rib


def build():
    mb = nh.MeshBuilder()
    for i, (x, y, L, yaw, prim) in enumerate(FRONDS):
        parts, rib = spindle(L, prim, i * 1.9)
        m = Matrix.Translation(Vector((x, y, 0.0))) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
        for bm, vcol in parts:
            nh.transform(bm, m)
            ep.nf.add_colored(mb, bm, {v: vcol[v] for v in bm.verts if v in vcol})
        nh.transform(rib, m)
        mb.add(rib, AXIS)
    # thin runner-like stolons from the mature frond's tips to the juveniles (Mitchell et al. 2015)
    for (x0, y0), (x1, y1) in (((0.0, 0.074), (0.050, 0.030)), ((0.0, -0.074), (-0.046, -0.040))):
        pts = []
        for k in range(8):
            t = k / 7
            bow = math.sin(math.pi * t) * 0.012
            pts.append((x0 + (x1 - x0) * t + bow, y0 + (y1 - y0) * t, 0.0006))
        mb.add(nh.tube(pts, [0.0007] * 8, sides=4), AXIS)
    return ep.finish(mb, "Fractofusus")


if __name__ == "__main__":
    ep.export(build, "Fractofusus", views=((35, 40), (0, 80)))
