"""
Procedural Leptodus americanus (Middle Permian lyttoniid brachiopod, ~10 cm) for map colonies.

One of the strangest brachiopods, common on Permian reefs: instead of a neat two-valved
shell, the lower valve is a flat, leaf-shaped, oyster-like plate cemented to the reef,
divided inside by a median ridge and rows of comb-like side ridges, and the thin upper
valve is a lobed, fishbone-like lid that fits down between them. The lid lifted a little
to filter water. Broad ovate valves nearly as wide as long, 13 septa a side. Grey-cream shell
with darker gaps, three shells side by side.
Faces -Y, pivot on the sea floor (Fixed style).

Usage:
  blender --background --python tools/blender/leptodus_americanus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Leptodus.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, Matrix, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_ord_echino as oe  # noqa: E402

SHELL = (0.80, 0.76, 0.66)
SHELL_DARK = (0.56, 0.52, 0.44)
GAP = (0.42, 0.30, 0.24)
LID = (0.90, 0.86, 0.76)
MANTLE = (0.86, 0.58, 0.46)


def outline_w(t):
    """Half-width of the valve at t in 0 (beak) .. 1 (front): a broad ovate leaf, widest at about
    t 0.6 and nearly as wide as long, with a rounded front (USNM / NMNS specimens)."""
    t = min(max(t, 0.0), 1.0)
    return 0.47 * math.sqrt(max(0.0, 1 - (2 * t - 1.0) ** 2)) ** 0.85 * (0.62 + 0.38 * nh.smoothstep(0.0, 0.7, t))


N_SEPTA = 13


def _septum_t(k):
    return 0.13 + 0.80 * k / (N_SEPTA - 1)


def _flat(bm, z0, k):
    """Flatten a part vertically about z0 by factor k."""
    nh.transform(bm, Matrix.Translation((0, 0, z0)) @ Matrix.Diagonal((1, 1, k, 1)) @ Matrix.Translation((0, 0, -z0)))
    return bm


def shell(L, gape):
    """Ventral valve (a shallow, thick-rimmed dish cemented flat) with a median ridge and rows of
    closely spaced, forward-bowed lateral septa; the thin dorsal valve is a lobed plate whose lobes
    fit between the septa, tilted up by `gape` about the beak. Local frame: beak at origin, +Y."""
    parts = []
    nt, ns = 20, 14
    bm = bmesh.new()
    grid = []
    for i in range(nt + 1):
        t = i / nt
        w = max(outline_w(t), 0.03) * L
        row = []
        for j in range(ns + 1):
            u = -1 + 2 * j / ns
            z = 0.018 * L + 0.012 * L * (1 - u * u)
            row.append(bm.verts.new((u * w, t * L, z)))
        grid.append(row)
    for i in range(nt):
        for j in range(ns):
            bm.faces.new([grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]])
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.03 * L)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    parts.append((bm, lambda co, n: nh.lerp(GAP, SHELL_DARK, 0.4)))
    # thick, slightly raised rim wall around the dish (flattened tube)
    ts = [k / 24 for k in range(25)]
    rim = [(outline_w(t) * L, t * L) for t in ts] + [(-outline_w(t) * L, t * L) for t in reversed(ts)][1:]
    pts = [Vector((x, y, 0.045 * L)) for x, y in rim]
    parts.append((_flat(nh.tube(pts, [0.028 * L] * len(pts), sides=6), 0.045 * L, 0.75), SHELL))
    # median ridge and lateral septa (blade-like ridges, bowed toward the front)
    parts.append((_flat(nh.tube([(0, 0.03 * L, 0.045 * L), (0, 0.5 * L, 0.05 * L), (0, 0.93 * L, 0.045 * L)],
                                [0.016 * L, 0.014 * L, 0.010 * L], sides=8), 0.04 * L, 1.3), SHELL))
    for k in range(N_SEPTA):
        t = _septum_t(k)
        w = outline_w(t + 0.03) * L * 0.92
        for sx in (1, -1):
            sp = [(0, t * L, 0.045 * L), (sx * w * 0.45, t * L + 0.045 * L, 0.048 * L),
                  (sx * w * 0.8, t * L + 0.05 * L, 0.046 * L), (sx * w, t * L + 0.03 * L, 0.043 * L)]
            parts.append((_flat(nh.tube(sp, [0.009 * L, 0.009 * L, 0.008 * L, 0.006 * L], sides=5), 0.04 * L, 1.6),
                          SHELL))
    # dorsal valve: a thin median bar and broad, rounded lobes lying between the septa
    lid = [_flat(nh.tube([(0, 0.05 * L, 0.075 * L), (0, 0.9 * L, 0.075 * L)], [0.02 * L, 0.016 * L], sides=8),
                 0.075 * L, 0.6)]
    for k in range(N_SEPTA - 1):
        t = 0.5 * (_septum_t(k) + _septum_t(k + 1))
        w = outline_w(t + 0.03) * L * 0.82
        lr = 0.36 * (_septum_t(1) - _septum_t(0)) * L
        for sx in (1, -1):
            lp = [(0, t * L, 0.075 * L), (sx * w * 0.45, t * L + 0.045 * L, 0.077 * L),
                  (sx * w * 0.8, t * L + 0.05 * L, 0.075 * L), (sx * w, t * L + 0.03 * L, 0.072 * L)]
            lid.append(_flat(nh.tube(lp, [lr, lr, lr * 0.95, lr * 0.6], sides=6), 0.075 * L, 0.35))
    rot = Matrix.Rotation(gape, 4, "X")
    for bl in lid:
        nh.transform(bl, rot)
        parts.append((bl, LID))
    return parts


def place(mb, parts, at, yaw, L):
    """Centre the shell (beak at -L/2) on `at`, turned by yaw."""
    m = (Matrix.Translation(Vector(at)) @ Matrix.Rotation(yaw, 4, "Z")
         @ Matrix.Translation(Vector((0, -L / 2, 0))))
    for bm, col in parts:
        nh.transform(bm, m)
        mb.add(bm, col)


def build():
    mb = nh.MeshBuilder()
    place(mb, shell(0.95, math.radians(7)), (-0.30, 0.0, 0.0), math.radians(185), 0.95)
    place(mb, shell(0.60, math.radians(3)), (0.30, -0.30, 0.0), math.radians(30), 0.60)
    place(mb, shell(0.55, math.radians(10)), (0.32, 0.38, 0.0), math.radians(-150), 0.55)
    return oe._finish(mb, "Leptodus", roughness=0.6)


if __name__ == "__main__":
    nh.run(build, "Leptodus", ground=(0.62, 0.58, 0.48), views=((30, 35), (10, 75), (-100, 12)))
