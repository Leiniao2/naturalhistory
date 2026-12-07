"""
Procedural low-poly Chaos carolinense, the giant multinucleate amoeba, for colony instancing.

Same construction as amoeba.py (Amoeba proteus): the outline is the outermost surface of a
smooth union of a lumpy body and blunt pseudopods (signed-distance shapes), found by
sphere-tracing inwards from a dense icosphere and decimated to budget. Chaos is the bigger,
more sprawling cousin: a broad, lumpy, flattened mass with many wide, blunt, branching
pseudopods, granular whitish-grey endoplasm, clear glassy ectoplasm at the pseudopod tips,
hundreds of tiny nuclei (shown as a scatter of small dark dots instead of Amoeba's single
discoid nucleus), and many food vacuoles, several holding swallowed green ciliates and one a
small amber rotifer. Colour is in vertex colours (see nh_model).

Usage:
  blender --background --python tools/blender/chaos_carolinense.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Chaos.fbx
Size: ~2 units across, ~0.4 thick; faces -Y (the leading lobes); pivot at the body centre.
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

SEED = 23
TARGET_TRIS = 1350  # the cell surface; inclusions bring the total to ~3000

BODY_RADII = Vector((0.38, 0.35, 0.18))
BLEND = 0.11  # smooth-union radius between body and pseudopods (broad, webbed bases)

# Pseudopods as top-down polylines of (x, y, radius); the cell crawls toward -Y.
# Wider and more numerous than Amoeba proteus', several forking into blunt twin lobes.
PSEUDOPODS = [
    [(0.02, -0.20, 0.18), (-0.04, -0.50, 0.16), (-0.16, -0.74, 0.155), (-0.20, -0.90, 0.15)],  # broad leading lobe
    [(-0.05, -0.50, 0.13), (0.16, -0.68, 0.125), (0.24, -0.86, 0.125)],                     # its fork
    [(0.20, -0.16, 0.16), (0.46, -0.30, 0.14), (0.62, -0.50, 0.13), (0.66, -0.64, 0.13)],
    [(0.52, -0.38, 0.11), (0.76, -0.30, 0.10), (0.88, -0.36, 0.10)],                        # fork off the right lobe
    [(-0.22, -0.12, 0.16), (-0.46, -0.30, 0.14), (-0.64, -0.40, 0.13), (-0.90, -0.34, 0.12)],
    [(-0.58, -0.38, 0.10), (-0.62, -0.62, 0.10)],                                            # stubby fork
    [(-0.28, 0.10, 0.15), (-0.56, 0.16, 0.14), (-0.74, 0.32, 0.13)],
    [(-0.66, 0.26, 0.11), (-0.92, 0.22, 0.10)],                                              # fork off the left lobe
    [(0.26, 0.10, 0.17), (0.54, 0.16, 0.15), (0.78, 0.30, 0.14)],                           # wide, short right lobe
    [(0.04, 0.24, 0.17), (0.16, 0.50, 0.15), (0.12, 0.74, 0.14)],                           # trailing lobe
    [(0.14, 0.52, 0.11), (-0.16, 0.62, 0.11), (-0.36, 0.76, 0.10)],                         # its curling fork
]

# extra lumps that make the central mass irregular (x, y, radius)
LUMPS = [(-0.22, 0.26, 0.16), (0.30, -0.06, 0.15), (-0.10, -0.24, 0.15), (0.40, 0.40, 0.10)]



ENDOPLASM = (0.70, 0.70, 0.67)
GRANULE = (0.50, 0.51, 0.50)
ECTOPLASM = (0.84, 0.92, 0.96)
NUCLEUS = (0.30, 0.30, 0.38)
VACUOLE = (0.86, 0.88, 0.82)
DIGESTING = [(0.62, 0.56, 0.38), (0.56, 0.52, 0.40)]
CILIATE = [(0.36, 0.62, 0.24), (0.44, 0.66, 0.28), (0.30, 0.55, 0.26)]
ROTIFER = (0.78, 0.60, 0.32)
CRYSTAL = [(0.92, 0.92, 0.88), (0.44, 0.45, 0.46)]

# (x, y) of the food vacuoles with swallowed ciliates, the rotifer, and digesting remains
CILIATE_AT = [(-0.22, -0.30), (0.30, -0.06), (-0.42, 0.10), (0.12, 0.38), (-0.04, -0.60)]
ROTIFER_AT = (0.34, -0.40)
DIGEST_AT = [(0.08, -0.12), (-0.18, 0.30), (0.46, 0.18), (-0.50, -0.30), (0.22, 0.60)]


def smin(a, b, k):
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k * 0.25


def sd_ellipsoid(p, r):
    q = Vector((p.x / r.x, p.y / r.y, p.z / r.z))
    return (q.length - 1.0) * min(r)


def build_pseudopods():
    """Tapered capsule segments (a, b, radius_a, radius_b); tips droop slightly onto the substrate."""
    segs = []
    for pod in PSEUDOPODS:
        pts = [(Vector((x, y, -0.025 * i)), r) for i, (x, y, r) in enumerate(pod)]
        for (a, ra), (b, rb) in zip(pts, pts[1:]):
            segs.append((a, b, ra, rb))
    return segs


SEGMENTS = build_pseudopods()


def sdf(p):
    # lumpier than A. proteus: two octaves of noise on the body
    wob = noise.noise(p * 2.6 + Vector((5.2, 1.3, 0.7))) * 0.05 + noise.noise(p * 6.0 + Vector((1.0, 9.0, 2.0))) * 0.02
    d = sd_ellipsoid(p, BODY_RADII) + wob
    for x, y, r in LUMPS:
        d = smin(d, sd_ellipsoid(p - Vector((x, y, 0.0)), Vector((r, r, r * 0.9))), 0.12)
    for a, b, ra, rb in SEGMENTS:
        # flatten pseudopods vertically like the body
        q = Vector((p.x, p.y, p.z * 1.6))
        ab = b - a
        h = max(0.0, min(1.0, (q - a).dot(ab) / ab.dot(ab)))
        r = ra + (rb - ra) * h
        lump = noise.noise(q * 5.0 + Vector((3.0, 3.0, 3.0))) * 0.015
        d = smin(d, ((q - a) - ab * h).length / 1.2 - r / 1.2 + lump, BLEND)
    return d


def ray_surface(direction, start=2.4):
    """Outermost surface point along `direction` from the origin (sphere-trace inwards)."""
    t = start
    for _ in range(220):
        d = sdf(direction * t)
        if d < 0.0015:
            break
        t -= max(d * 0.8, 0.002)
        if t <= 0.01:
            break
    return direction * t


def top_height(x, y):
    """z of the upper surface above (x, y)."""
    z = 1.0
    for _ in range(120):
        d = sdf(Vector((x, y, z)))
        if d < 0.001:
            break
        z -= max(d * 0.8, 0.001)
    return z


def tip_extent(co):
    """0 in the cell's interior, rising toward 1 at the pseudopod tips."""
    best = 0.0
    for pod in PSEUDOPODS:
        tx, ty, tr = pod[-1]
        px, py, _ = pod[-2]
        dx, dy = tx - px, ty - py
        ln = math.hypot(dx, dy)
        # how far past the last joint toward (and beyond) the tip
        s = ((co.x - px) * dx + (co.y - py) * dy) / (ln * ln)
        off = abs((co.x - px) * dy - (co.y - py) * dx) / ln
        if off < tr * 1.6:
            best = max(best, nh.smoothstep(0.55, 1.15, s))
    return best


def grad(p, e=0.003):
    dx, dy, dz = Vector((e, 0, 0)), Vector((0, e, 0)), Vector((0, 0, e))
    return Vector((sdf(p + dx) - sdf(p - dx), sdf(p + dy) - sdf(p - dy), sdf(p + dz) - sdf(p - dz))) / (2 * e)


def relax(bm, iterations=6):
    """Radial rays from the centre leave the sides of the forked pseudopods as long stretched
    faces; alternately smoothing the mesh and projecting it back onto the surface spreads the
    vertices evenly over those hidden flanks."""
    for _ in range(iterations):
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.9, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        for v in bm.verts:
            for _ in range(3):
                d = sdf(v.co)
                if abs(d) < 0.001:
                    break
                g = grad(v.co)
                if g.length_squared < 1e-9:
                    break
                v.co -= g * (d / g.length_squared)


def make_cell():
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1.0)
    for v in bm.verts:
        v.co = ray_surface(v.co.normalized())
    relax(bm)
    bm.normal_update()

    # decimate to budget with a temporary object, then take the evaluated mesh back
    mesh = bpy.data.meshes.new("tmp")
    bm.to_mesh(mesh)
    bm.free()
    tmp = bpy.data.objects.new("tmp", mesh)
    bpy.context.scene.collection.objects.link(tmp)
    mod = tmp.modifiers.new("dec", "DECIMATE")
    mod.ratio = TARGET_TRIS / len(mesh.polygons)
    dg = bpy.context.evaluated_depsgraph_get()
    out = bmesh.new()
    out.from_mesh(tmp.evaluated_get(dg).to_mesh())
    bpy.data.objects.remove(tmp)
    bpy.data.meshes.remove(mesh)

    def color(co, n):
        grain = noise.noise(co * 24.0)
        col = nh.lerp(ENDOPLASM, GRANULE, nh.smoothstep(0.1, 0.5, grain) * 0.7)
        # streaming bands of denser granules flowing out toward the pseudopods
        stream = noise.noise(Vector((co.x * 3.5, co.y * 3.5, co.z)) + Vector((2.0, 7.0, 1.0)))
        col = nh.lerp(col, GRANULE, max(0.0, stream) * 0.35)
        # clear hyaline caps at the pseudopod tips and a thin glassy lower rim
        rim = max(tip_extent(co), nh.smoothstep(0.7, 1.0, 1.0 - abs(n.z)) * 0.3)
        return nh.lerp(col, ECTOPLASM, min(1.0, rim))

    return out, color


def blister(x, y, radii, rgb, sink=0.55, subdivisions=2):
    """Flattened sphere poking through the upper surface at (x, y)."""
    z = top_height(x, y) - radii[2] * sink
    return nh.ellipsoid((x, y, z), radii, subdivisions=subdivisions), rgb


def ciliate(x, y, z, length, rgb, rng):
    """A swallowed ciliate: a slipper-shaped green ovoid with a pale oral groove, randomly turned."""
    bm = nh.uv_ellipsoid((0, 0, 0), (length * 0.42, length, length * 0.36), segments=8, rings=5,
                         deform=lambda n: 1.0 + 0.18 * n.y - 0.12 * max(0.0, n.x) * (1 - abs(n.y)))
    nh.transform(bm, Matrix.Translation(Vector((x, y, z))) @ Matrix.Rotation(rng.uniform(0, math.tau), 4, "Z")
                 @ Matrix.Rotation(rng.uniform(-0.3, 0.3), 4, "X"))
    pale = nh.lerp(rgb, (0.80, 0.86, 0.60), 0.45)

    def col(co, n):
        g = noise.noise(co * 60.0)
        return nh.lerp(rgb, pale, nh.smoothstep(0.2, 0.6, g))

    return bm, col


def free_spot(x, y, taken, gap):
    return all(math.hypot(x - a, y - b) >= gap for a, b in taken)


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    mb.add(*make_cell())
    taken = []

    # food vacuoles with swallowed green ciliates showing through the top
    for x, y in CILIATE_AT:
        r = rng.uniform(0.085, 0.10)
        z = top_height(x, y)
        mb.add(nh.uv_ellipsoid((x, y, z - r * 0.3), (r, r, r * 0.6), segments=10, rings=5), VACUOLE)
        mb.add(*ciliate(x, y, z + r * 0.12, r * 0.78, rng.choice(CILIATE), rng))
        taken.append((x, y))

    # a large vacuole holding a small rotifer: amber trunk with a two-lobed corona and a foot
    x, y = ROTIFER_AT
    z = top_height(x, y)
    r = 0.13
    mb.add(nh.uv_ellipsoid((x, y, z - r * 0.3), (r, r * 1.1, r * 0.55), segments=12, rings=5), VACUOLE)
    rot = Matrix.Translation(Vector((x, y, z + 0.02))) @ Matrix.Rotation(0.7, 4, "Z")
    for bm in (nh.uv_ellipsoid((0, 0, 0), (0.045, 0.08, 0.035), segments=8, rings=5),
               nh.uv_ellipsoid((-0.026, -0.085, 0.004), (0.026, 0.024, 0.022), segments=6, rings=4),
               nh.uv_ellipsoid((0.026, -0.085, 0.004), (0.026, 0.024, 0.022), segments=6, rings=4),
               nh.uv_ellipsoid((0, 0.10, -0.004), (0.016, 0.04, 0.016), segments=6, rings=3)):
        nh.transform(bm, rot)
        mb.add(bm, ROTIFER)
    taken.append((x, y))

    # digesting food vacuoles: brownish remains
    for x, y in DIGEST_AT:
        r = rng.uniform(0.045, 0.065)
        mb.add(*blister(x, y, (r, r, r * 0.7), rng.choice(DIGESTING), sink=0.55, subdivisions=1))
        taken.append((x, y))

    # hundreds of small nuclei: a dense scatter of tiny dark dots through the endoplasm
    placed, tries = 0, 0
    while placed < 85 and tries < 20000:
        tries += 1
        x, y = rng.uniform(-0.85, 0.85), rng.uniform(-0.85, 0.75)
        p = Vector((x, y, 0.0))
        if sdf(p) > -0.07 or tip_extent(p) > 0.3 or not free_spot(x, y, taken, 0.12):
            continue
        r = rng.uniform(0.019, 0.025)
        bm = nh.uv_ellipsoid((x, y, top_height(x, y) - r * 0.35), (r, r, r * 0.6), segments=4, rings=2)
        mb.add(bm, NUCLEUS, smooth=False)
        placed += 1

    # pale crystals and dark granules give the endoplasm its grainy look
    placed = 0
    while placed < 16:
        x, y = rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.6)
        p = Vector((x, y, 0.0))
        if sdf(p) > -0.06 or tip_extent(p) > 0.3 or not free_spot(x, y, taken, 0.10):
            continue
        r = rng.uniform(0.010, 0.016)
        mb.add(*blister(x, y, (r, r, r * 1.3), rng.choice(CRYSTAL), sink=0.3, subdivisions=0), smooth=False)
        placed += 1

    return mb.to_object("Chaos", roughness=0.4)


if __name__ == "__main__":
    nh.run(build, "Chaos", views=((35, 30), (0, 80)))
