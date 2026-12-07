"""
Procedural low-poly Vampyrella lateritia, the vampyrellid amoeba that sucks out algal cells, for
colony instancing.

A round, brick-red to orange cell (its signature colour) radiating many very fine, straight
filopodia in all directions like a sunburst (4-sided tapering needles, built like the axopodia
of actinophrys_sol.py and just thick enough to survive as geometry at map scale), with a thin
clear outer zone round its equator. It is shown latched on and feeding: its front (-Y) is
pressed flat against a short piece of a Spirogyra-like green filament (three cylinder cells
with domed cross walls, the spiral chloroplast ribbon painted in vertex colour). The middle
cell, which it has pierced, is half emptied: its far half is clear and the rest of its
chloroplast has shrunk back into a dark crumpled clump, and a few green food vacuoles show through the orange cell. Colour is in vertex colours (see
nh_model).

Usage:
  blender --background --python tools/blender/vampyrella_lateritia.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Vampyrella.fbx
Size: ~2 units across (filopodium tips ~0.95 from the centre, the filament ~1.9 long);
faces -Y (the alga it is feeding on); pivot at the body centre.
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

import bmesh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

SEED = 31

BODY_RADIUS = 0.40
FILOPOD_COUNT = 100
FILOPOD_REACH = (0.90, 1.0)    # tip distance from the centre
FILOPOD_RADIUS = 0.0085        # at the base, tapering to a point

# the alga: a filament along X in front of the cell
ALGA_Y = -0.50                 # axis, so the cell overlaps the wall and is pressed flat on it
ALGA_RADIUS = 0.16
ALGA_CELL = 0.62               # cell length (Spirogyra cells are a few times longer than wide)
ALGA_CELLS = 3                 # the middle one is pierced
ALGA_SIDES = 16
ALGA_RINGS = 20                # per cell
RIBBON_PITCH = 0.55            # one ribbon turn per this length along the filament

BODY = (0.80, 0.27, 0.08)      # brick red
BODY_WARM = (0.96, 0.46, 0.12) # orange granules
BODY_DARK = (0.52, 0.13, 0.06)
CLEAR = (0.95, 0.84, 0.74)     # thin hyaline outer zone
FILO_BASE = (0.95, 0.60, 0.38)
FILO_TIP = (0.90, 0.92, 0.90)
FOOD = [(0.30, 0.55, 0.18), (0.38, 0.60, 0.20), (0.26, 0.46, 0.20)]
DIGESTING = (0.50, 0.44, 0.16)

WALL = (0.74, 0.88, 0.66)      # pale green cell wall and cytoplasm
EMPTY = (0.86, 0.92, 0.84)     # emptied: just the clear wall
CROSS_WALL = (0.56, 0.70, 0.48)
RIBBON = (0.12, 0.50, 0.12)
PYRENOID = (0.62, 0.82, 0.48)
CLUMP = (0.20, 0.42, 0.12)


def alga_dist(p):
    """Distance from the alga's axis (in the y-z plane)."""
    return math.hypot(p.y - ALGA_Y, p.z)


def alga_x0():
    return -ALGA_CELL * ALGA_CELLS / 2


# ---------------------------------------------------------------- the amoeba

def make_body():
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized()
        r = BODY_RADIUS * (1.0 + noise.noise(n * 1.8 + Vector((2.0, 5.0, 1.0))) * 0.05)
        p = n * r
        # pressed flat against the filament: no deeper than just touching the wall
        d = alga_dist(p)
        if d < ALGA_RADIUS + 0.012 and abs(p.x) < 0.5:
            q = Vector((0.0, p.y - ALGA_Y, p.z))
            q = q.normalized() * (ALGA_RADIUS + 0.012)
            p = Vector((p.x, ALGA_Y + q.y, q.z))
        v.co = p
    bm.normal_update()

    def color(co, n):
        grain = noise.noise(co * 20.0)
        col = nh.lerp(BODY, BODY_WARM, nh.smoothstep(0.0, 0.6, grain) * 0.7)
        col = nh.lerp(col, BODY_DARK, nh.smoothstep(0.1, 0.6, -noise.noise(co * 9.0 + Vector((4, 1, 7)))) * 0.5)
        # a thin clear zone round the edge seen from above (the map's view)
        u = co.normalized()
        rim = nh.smoothstep(0.58, 0.85, 1.0 - abs(u.z))
        return nh.lerp(col, CLEAR, rim * 0.85)

    return bm, color


def make_filopod(direction, reach, rng):
    """A straight 4-sided needle from just inside the body to a point, stopping on the alga's
    wall if it would run into it."""
    start = BODY_RADIUS * 0.85
    end = reach
    # shorten so it rests on (rather than skewers) the filament
    for k in range(40):
        t = BODY_RADIUS + (reach - BODY_RADIUS) * k / 39
        p = direction * t
        if alga_dist(p) < ALGA_RADIUS + 0.01 and abs(p.x) < ALGA_CELL * ALGA_CELLS / 2:
            end = max(BODY_RADIUS + 0.12, t)
            break
    pts = [direction * start, direction * (BODY_RADIUS + 0.03), direction * (BODY_RADIUS + (end - BODY_RADIUS) * 0.55),
           direction * end]
    radii = [FILOPOD_RADIUS * 1.2, FILOPOD_RADIUS, FILOPOD_RADIUS * 0.8, 0.0]
    bm = nh.tube(pts, radii, sides=4, cap_start=False, cap_end=False)
    nh.transform(bm, Matrix.Rotation(rng.uniform(0, 1.5), 4, direction))  # vary the needles' facets

    def color(co, _n):
        t = nh.smoothstep(BODY_RADIUS, end, co.length)
        return nh.lerp(FILO_BASE, FILO_TIP, t ** 0.7)

    return bm, color


def fibonacci_sphere(n, rng):
    pts = []
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for i in range(n):
        y = 1.0 - (i + 0.5) / n * 2.0
        r = math.sqrt(1.0 - y * y)
        th = golden * i
        v = Vector((math.cos(th) * r, y, math.sin(th) * r))
        v += Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * 0.07
        pts.append(v.normalized())
    return pts


# ---------------------------------------------------------------- the alga

def alga_cell(i):
    """One Spirogyra cell: a cylinder with slightly bulging ends."""
    x0 = alga_x0() + i * ALGA_CELL
    pts, radii = [], []
    for k in range(ALGA_RINGS + 1):
        t = k / ALGA_RINGS
        # ends pinch in a touch at the cross walls
        pinch = 1.0 - 0.07 * (1.0 - nh.smoothstep(0.0, 0.12, min(t, 1 - t)))
        pts.append((x0 + ALGA_CELL * t, ALGA_Y, 0.0))
        radii.append(ALGA_RADIUS * pinch)
    return nh.tube(pts, radii, sides=ALGA_SIDES), x0


def ribbon(x, ang, phase):
    """1 on the spiral chloroplast ribbon (wavy-edged), 0 off it."""
    a = ang - math.tau * x / RIBBON_PITCH + phase
    return nh.smoothstep(0.1, 0.65, math.cos(a))


def alga_color(i, x0):
    pierced = i == ALGA_CELLS // 2
    phase = i * 1.3

    def col(co, _n):
        t = (co.x - x0) / ALGA_CELL
        ang = math.atan2(co.z, co.y - ALGA_Y)
        on = ribbon(co.x, ang, phase)
        pyr = nh.smoothstep(0.55, 0.8, noise.noise(Vector((co.x * 30, ang * 3, 0)))) * on
        c = nh.lerp(WALL, RIBBON, on)
        c = nh.lerp(c, PYRENOID, pyr * 0.6)
        if pierced:
            # the -X half is sucked empty, just clear wall; the chloroplast left has shrunk back
            # into a dense, crumpled dark clump in the other half
            empty = 1.0 - nh.smoothstep(0.42, 0.56, t)
            clump = nh.smoothstep(-0.2, 0.5, noise.noise(Vector((co.x * 14, ang * 1.5, 0.0))))
            c = nh.lerp(nh.lerp(RIBBON, CLUMP, clump), EMPTY, empty)
        wall_band = 1.0 - nh.smoothstep(0.0, 0.05, min(t, 1 - t))
        return nh.lerp(c, CROSS_WALL, wall_band)

    return col


def cross_wall(x):
    bm = nh.tube([(x - 0.008, ALGA_Y, 0), (x + 0.008, ALGA_Y, 0)], [ALGA_RADIUS * 0.97] * 2, sides=ALGA_SIDES)
    return bm


# ---------------------------------------------------------------- assembly

def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    mb.add(*make_body())

    # the green food vacuoles showing through, mostly on the top and the back
    for d, r, col in (((-0.35, 0.30, 0.88), 0.085, FOOD[0]), ((0.42, 0.10, 0.90), 0.07, FOOD[1]),
                      ((0.05, 0.55, 0.83), 0.075, FOOD[2]), ((-0.70, -0.15, 0.70), 0.06, FOOD[1]),
                      ((0.75, 0.45, 0.48), 0.065, FOOD[0]), ((0.10, -0.30, 0.95), 0.06, FOOD[2]),
                      ((-0.25, 0.75, 0.35), 0.055, DIGESTING), ((0.55, 0.60, -0.55), 0.06, FOOD[0]),
                      ((-0.55, 0.40, -0.70), 0.065, FOOD[1])):
        n = Vector(d).normalized()
        r *= 1.05  # broad, low lenses lying in the surface: seen through the cell rather than stuck on it
        bm = nh.uv_ellipsoid((0, 0, 0), (r, r, r * 0.32), segments=8, rings=4)
        nh.transform(bm, Matrix.Translation(n * (BODY_RADIUS - r * 0.10)) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4())
        mb.add(bm, nh.lerp(col, BODY, 0.25))  # tinted by the orange cytoplasm over them

    for d in fibonacci_sphere(FILOPOD_COUNT, rng):
        mb.add(*make_filopod(d, rng.uniform(*FILOPOD_REACH), rng), smooth=False)

    # the Spirogyra filament
    for i in range(ALGA_CELLS):
        bm, x0 = alga_cell(i)
        mb.add(bm, alga_color(i, x0))
    for i in range(1, ALGA_CELLS):
        mb.add(cross_wall(alga_x0() + i * ALGA_CELL), CROSS_WALL)
    return mb.to_object("Vampyrella", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "Vampyrella", views=((35, 30), (0, 80)))
