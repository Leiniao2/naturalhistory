"""
Procedural Beothukis mistakensis (Ediacaran rangeomorph) for the map, Fixed style.

A small stand of three spoon-shaped fronds (the largest 15 cm, Wikipedia: 12.5-15.5 cm long,
4.5-6 cm wide), widest a little above the middle with a bluntly rounded tip, narrowing into a
very short stalk on a small holdfast disc (Hoyal Cuthill & Conway Morris 2014 L-system model).
Each frond is two half-blades either side of a raised midline: a few large primary branches
(6-7 per side) climb steeply and obliquely from the midline, alternating and slightly irregular
between the sides, each corrugated into clearly visible secondary branches, with a colour hint
of a third order (the construction of charnia_masoni.py). Pale salmon-grey.
Pivot at the base (z = 0), faces -Y; fronds upright so the map can sway them.

Output: Assets/Resources/Models/Species/Beothukis.fbx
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

CREST = (0.88, 0.72, 0.62)
BLADE = (0.74, 0.55, 0.47)
FURROW = (0.33, 0.21, 0.18)
AXIS = (0.62, 0.46, 0.40)
STEM = (0.52, 0.40, 0.36)

SECONDARIES = 5
ROWS_PER = 4
SLANT = 1.3          # large primaries climb obliquely (about 45 deg): 1.3 branch spacings from midline to margin
SHEAR = 0.6

# (x, y, height, yaw, lean, primaries per side)
FRONDS = [(0.0, 0.0, 0.150, 8, 4, 7), (0.050, 0.030, 0.118, -40, 8, 6), (-0.046, 0.034, 0.092, 55, 9, 6)]


def outline(v):
    """Spoon outline: narrow base, broadest at about 0.58, bluntly rounded tip."""
    v = max(0.0, min(1.0, v))
    w = 0.10 + 0.90 * nh.smoothstep(0.0, 0.58, v) ** 0.75
    if v > 0.58:
        w *= max(0.0, 1.0 - ((v - 0.58) / 0.42) ** 2.2) ** 0.5
    return w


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


def frond(h, primaries, seed):
    stalk = h * 0.07
    length = h - stalk
    width = h * 0.19              # half-width: frond w/l about 0.40
    thick = h * 0.022
    parts = []
    for side in (-1, 1):
        bm, vcol = half_blade(side, length, width, thick, primaries + (0 if side > 0 else -1), seed)
        for v in bm.verts:
            v.co.z += stalk
        parts.append((bm, vcol))
    pts, rad = [], []
    for k in range(10):
        t = k / 9
        pts.append((0.0, 0.0, stalk * 0.3 + (h * 0.94 - stalk * 0.3) * t))
        rad.append(h * (0.013 * (1 - t) + 0.005 * t) if k < 9 else 0.0)
    rib = nh.tube(pts, rad, sides=7, scale_xy=(0.8, 1.0))
    stem = nh.tube([(0, 0, -0.004), (0, 0, stalk * 0.5), (0, 0, stalk * 1.2)],
                   [h * 0.035, h * 0.022, h * 0.016], sides=9)
    r = h * 0.10
    disc = nh.uv_ellipsoid((0, 0, 0.0), (r, r, r * 0.25), 16, 6,
                           deform=lambda n: 1.0 + 0.05 * noise.noise(n * 3.0 + Vector((seed, 0, 0))))
    return parts, rib, stem, disc, r


def disc_col(r):
    def fn(co, n):
        q = math.hypot(co.x, co.y) / r
        ring = 0.5 + 0.5 * math.cos(q * 4.5 * math.tau)
        return nh.lerp(nh.lerp(STEM, (0.32, 0.24, 0.21), 0.35 * ring), AXIS, nh.smoothstep(0.35, 0.0, q))
    return fn


def build():
    mb = nh.MeshBuilder()
    for i, (x, y, h, yaw, lean, prim) in enumerate(FRONDS):
        parts, rib, stem, disc, r = frond(h, prim, i * 2.3)
        for bm, vcol in parts:
            ep.place(bm, x, y, yaw, -lean)
            ep.nf.add_colored(mb, bm, {v: vcol[v] for v in bm.verts if v in vcol})
        mb.add(ep.place(rib, x, y, yaw, -lean), AXIS)
        mb.add(ep.place(stem, x, y, yaw, -lean), STEM)
        f = disc_col(r)
        mb.add(ep.place(disc, x, y, yaw, 0.0),
               lambda co, n, x=x, y=y, f=f: f(Vector((co.x - x, co.y - y, co.z)), n))
    return ep.finish(mb, "Beothukis")


if __name__ == "__main__":
    ep.export(build, "Beothukis")
