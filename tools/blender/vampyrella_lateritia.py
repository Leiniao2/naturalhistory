"""
Procedural low-poly Vampyrella lateritia, the vampyrellid amoeba that sucks out algal cells, for
colony instancing.

A round, brick-red to orange cell (its signature colour) radiating many very fine, straight
filopodia in all directions like a sunburst (4-sided tapering needles, built like the axopodia
of actinophrys_sol.py and just thick enough to survive as geometry at map scale), with a thin
clear outer zone round its equator; a few green food vacuoles (the algal cell contents it
has sucked in) show through the orange cell. Only the amoeba is modelled. Colour is in
vertex colours (see nh_model).

Usage:
  blender --background --python tools/blender/vampyrella_lateritia.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Vampyrella.fbx
Size: ~2 units across (filopodium tips ~0.95 from the centre); pivot at the body centre.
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
FILOPOD_COUNT = 160
FILOPOD_REACH = (0.74, 0.86)  # ~2x the body radius (Commons photo, 20 um scale)    # tip distance from the centre
FILOPOD_RADIUS = 0.0065        # at the base, tapering to a point

BODY = (0.80, 0.27, 0.08)      # brick red
BODY_WARM = (0.96, 0.46, 0.12) # orange granules
BODY_DARK = (0.52, 0.13, 0.06)
CLEAR = (0.95, 0.84, 0.74)     # thin hyaline outer zone
FILO_BASE = (0.95, 0.60, 0.38)
FILO_TIP = (0.90, 0.92, 0.90)
FOOD = [(0.30, 0.55, 0.18), (0.38, 0.60, 0.20), (0.26, 0.46, 0.20)]
DIGESTING = (0.50, 0.44, 0.16)

# ---------------------------------------------------------------- the amoeba

def make_body():
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized()
        r = BODY_RADIUS * (1.0 + noise.noise(n * 1.8 + Vector((2.0, 5.0, 1.0))) * 0.05)
        v.co = n * r
    bm.normal_update()

    def color(co, n):
        grain = noise.noise(co * 20.0)
        col = nh.lerp(BODY, BODY_WARM, nh.smoothstep(0.0, 0.6, grain) * 0.7)
        col = nh.lerp(col, BODY_DARK, nh.smoothstep(0.1, 0.6, -noise.noise(co * 9.0 + Vector((4, 1, 7)))) * 0.5)
        # a thin clear zone round the edge seen from above (the map's view)
        u = co.normalized()
        rim = nh.smoothstep(0.80, 0.97, 1.0 - abs(u.z))
        return nh.lerp(col, CLEAR, rim * 0.55)

    return bm, color


def make_filopod(direction, reach, rng):
    """A straight 4-sided needle from just inside the body to a point."""
    start = BODY_RADIUS * 0.85
    end = reach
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

    return mb.to_object("Vampyrella", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "Vampyrella", views=((35, 30), (0, 80)))
