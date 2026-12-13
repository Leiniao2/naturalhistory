"""
Procedural Ambonychia radiata (Late Ordovician pterioid bivalve, Cincinnati region) for map
colonies (Fixed style).

A thick, strongly inflated clam up to about 4 cm tall, taller than long, with a pointed beak
(umbo) at the top front from which strong, rounded ribs fan out over both valves to a
broad, rounded lower margin. It stood upright on its edge, anchored to shells and other
hard bits in the sediment by a tuft of byssal threads from a gape below the beak, filtering
water between its gaping valves. Shown endobyssate, beak down and partly sunk in the mud (as
in Pojeta's reconstructions). Two shells of different sizes. Buff with darker ribs.
Pivot on the sea floor (z = 0), facing -Y.

Usage:
  blender --background --python tools/blender/ambonychia_radiata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AmbonychiaRadiata.fbx
"""

import math
import sys

import bmesh
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_b2_ordovician_kit as kit  # noqa: E402

NAME = "AmbonychiaRadiata"
SHELL = (0.82, 0.74, 0.58)
RIB = (0.60, 0.50, 0.36)
DARK = (0.30, 0.22, 0.15)
BYSSUS = (0.62, 0.52, 0.30)
MUD = (0.38, 0.35, 0.29)

# Shell space: beak at the origin, valves spread below it (v < 0) in the commissure plane (u, v),
# u < 0 = anterior (byssal side), w = inflation. Proportions from ordovicianatlas.org
# (length ~ height, width ~0.75 x length, 45-55 simple radial ribs, beak terminal and pointed).
TH_A, TH_P = math.radians(-40), math.radians(50)   # straight anterior / postero-dorsal margins
ELL_C, ELL_R = (0.05, -0.56), (0.50, 0.40)          # broad rounded ventral margin
INFL = 0.34
N_RIBS = 26          # in geometry; painted interstitial lines double them (~50 as in the fossils)
N_T, N_S = 78, 14


def ray_len(th):
    """Distance from the beak along direction (sin th, -cos th) to the ventral ellipse."""
    dx, dy = math.sin(th), -math.cos(th)
    cx, cy = ELL_C
    a, b = ELL_R
    # solve ((s dx - cx)/a)^2 + ((s dy - cy)/b)^2 = 1 for the far root
    A = (dx / a) ** 2 + (dy / b) ** 2
    B = -2 * (dx * cx / a ** 2 + dy * cy / b ** 2)
    C = (cx / a) ** 2 + (cy / b) ** 2 - 1
    return (-B + math.sqrt(max(B * B - 4 * A * C, 0.0))) / (2 * A)


def valve_point(th, s, side):
    L = ray_len(th)
    f = (th - TH_A) / (TH_P - TH_A)
    across = math.sin(math.pi * f) ** 0.45
    along = math.sin(math.pi * min(1.0, s ** 0.7)) ** 0.75 if s < 1 else 0.0
    w = INFL * across * along * (1.0 - 0.25 * f)       # umbonal ridge leans anterior
    rib = 0.5 + 0.5 * math.cos(f * N_RIBS * math.tau)
    w += 0.012 * rib * min(1.0, s * 2.5) * across
    u, v = math.sin(th) * L * s, -math.cos(th) * L * s
    return Vector((side * w, u, v)), f, s


def valve(side):
    bm = bmesh.new()
    cl = bm.loops.layers.color.new("Col")
    grid, cols = [], []
    for i in range(N_T + 1):
        th = TH_A + (TH_P - TH_A) * i / N_T
        row, crow = [], []
        for j in range(1, N_S + 1):
            s = (j / N_S) ** 0.85
            p, f, ss = valve_point(th, s, side)
            row.append(bm.verts.new(p))
            fine = 0.5 + 0.5 * math.cos(f * N_RIBS * 2 * math.tau)
            c = nh.lerp(SHELL, RIB, 0.55 * nh.smoothstep(0.7, 1.0, fine) * nh.smoothstep(0.1, 0.4, ss))
            g = 0.5 + 0.5 * math.sin(ss * 38)
            c = nh.lerp(c, DARK, 0.12 * nh.smoothstep(0.8, 1.0, g))
            if f < 0.1 and 0.10 < ss < 0.32:          # byssal gape below the beak
                c = DARK
            crow.append(c)
        grid.append(row)
        cols.append(crow)
    beak = bm.verts.new((0, 0, 0))
    faces = []
    for i in range(N_T):
        faces.append(([beak, grid[i][0], grid[i + 1][0]], [SHELL, cols[i][0], cols[i + 1][0]]))
        for j in range(N_S - 1):
            faces.append(([grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]],
                          [cols[i][j], cols[i][j + 1], cols[i + 1][j + 1], cols[i + 1][j]]))
    for vs, cs in faces:
        f = bm.faces.new(vs if side > 0 else list(reversed(vs)))
        cs = cs if side > 0 else list(reversed(cs))
        for l, c in zip(f.loops, cs):
            l[cl] = (c[0], c[1], c[2], 1.0)
    bm.normal_update()
    if sum(f.normal.x * side for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return bm


def make(mb, m, seed):
    """Endobyssate life position: beak and byssal gape down, partly sunk in the sediment."""
    flip = Matrix.Rotation(math.pi, 4, "Y")    # beak at the bottom, shell rising above it
    sink = Matrix.Translation((0, 0, -0.16))   # beak and byssus buried (byssus not shown)
    for side in (1, -1):
        bm = valve(side)
        nh.transform(bm, m @ sink @ flip)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0.0),
                               plane_no=(0, 0, 1), clear_inner=True)
        mb.add(bm, None)
    c = m @ Vector((0, 0.02, 0))
    sc = m.to_scale().x
    # low heap of sediment round the buried beak (flat underside on the sea floor)
    heap = nh.ellipsoid((c.x, c.y, 0.0), (0.34 * sc, 0.40 * sc, 0.12 * sc), 3)
    for v in heap.verts:
        r = math.hypot((v.co.x - c.x) / (0.34 * sc), (v.co.y - c.y) / (0.40 * sc))
        v.co.z = max(0.0, v.co.z) * (1.0 - 0.35 * r) + 0.006 * math.sin(v.co.x * 60) * math.cos(v.co.y * 50)
    mb.add(heap, lambda co, n: nh.lerp(MUD, (0.46, 0.42, 0.34), 0.5 + 0.5 * math.sin(co.x * 40 + co.y * 23)))


def build():
    mb = nh.MeshBuilder()
    make(mb, Matrix.Translation((0.0, 0.0, 0.0)) @ Matrix.Rotation(0.25, 4, 'Z')
         @ Matrix.Rotation(0.12, 4, 'X'), 1)
    make(mb, Matrix.Translation((0.46, 0.34, 0.0)) @ Matrix.Rotation(-0.6, 4, 'Z')
         @ Matrix.Scale(0.6, 4), 2)
    return kit.finish_fixed(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **kit.VIEWS)
