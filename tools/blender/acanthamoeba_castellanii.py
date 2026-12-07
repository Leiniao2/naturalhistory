"""
Procedural low-poly Acanthamoeba castellanii (trophozoite), the spiny soil amoeba, for colony instancing.

Same construction as amoeba.py (Amoeba proteus) and chaos_carolinense.py: the cell outline is
the outermost surface of a smooth union of a lumpy, flattened body and a broad, thin leading
lamellipodium (signed-distance shapes), found by sphere-tracing inwards from a dense icosphere,
relaxed onto the surface and decimated to budget. Unlike its blunt-lobed cousins, Acanthamoeba
has no big pseudopods: its signature is the crown of fine, pointed spine-like acanthopodia that
bristle from the surface, thickest along the clear hyaline front edge of the lamellipodium and
sparser over the back and sides. Granular greyish endoplasm, a single round nucleus with a
large dark central nucleolus, a clear contractile vacuole near the rear and a few food vacuoles
holding rod-shaped bacteria. Colour is in vertex colours (see nh_model).

Usage:
  blender --background --python tools/blender/acanthamoeba_castellanii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Acanthamoeba.fbx
Size: ~2 units across (spines included), ~0.45 thick (body); faces -Y (the lamellipodium); pivot at the
body centre.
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
from mathutils.bvhtree import BVHTree  # noqa: E402

SEED = 31
TARGET_TRIS = 1300  # the cell surface; spines and inclusions bring the total to ~3000

SCALE = 1.3  # applied to the finished mesh

BODY_RADII = Vector((0.40, 0.36, 0.16))
# the broad, thin leading lamellipodium: a flat fan spread in front of the body (-Y)
LAMELLA_CENTER = Vector((0.0, -0.34, -0.06))
LAMELLA_RADII = Vector((0.58, 0.40, 0.055))
# extra lumps that make the body irregular (x, y, radius)
LUMPS = [(-0.24, 0.14, 0.15), (0.26, 0.08, 0.14), (0.06, 0.30, 0.14), (-0.10, -0.12, 0.14)]

ENDOPLASM = (0.62, 0.62, 0.59)
GRANULE = (0.44, 0.45, 0.44)
HYALINE = (0.86, 0.92, 0.95)
SPINE_ROOT = (0.80, 0.86, 0.88)
SPINE_TIP = (0.95, 0.98, 1.00)
NUCLEUS = (0.78, 0.80, 0.76)
NUCLEOLUS = (0.18, 0.18, 0.24)
CONTRACTILE = (0.74, 0.90, 0.97)
VACUOLE = (0.84, 0.85, 0.78)
BACTERIA = [(0.36, 0.30, 0.20), (0.42, 0.36, 0.22), (0.30, 0.32, 0.22)]
CRYSTAL = [(0.90, 0.90, 0.86), (0.36, 0.37, 0.38)]

NUCLEUS_AT = (0.06, 0.06)
CONTRACTILE_AT = (-0.14, 0.32)
FOOD_AT = [(-0.22, -0.06), (0.26, -0.10), (0.24, 0.26), (-0.30, 0.20)]


def smin(a, b, k):
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k * 0.25


def sd_ellipsoid(p, r):
    q = Vector((p.x / r.x, p.y / r.y, p.z / r.z))
    return (q.length - 1.0) * min(r)


def sdf(p):
    wob = noise.noise(p * 2.8 + Vector((5.2, 1.3, 0.7))) * 0.04 + noise.noise(p * 6.5 + Vector((1.0, 9.0, 2.0))) * 0.015
    d = sd_ellipsoid(p, BODY_RADII) + wob
    for x, y, r in LUMPS:
        d = smin(d, sd_ellipsoid(p - Vector((x, y, 0.0)), Vector((r, r, r * 0.85))), 0.12)
    # the lamellipodium: its front edge ruffles gently
    q = p - LAMELLA_CENTER
    ruffle = noise.noise(Vector((p.x * 4.0, p.y * 4.0, 0.3))) * 0.03
    d = smin(d, sd_ellipsoid(q, LAMELLA_RADII) + ruffle, 0.14)
    return d


def ray_surface(direction, start=2.4, origin=Vector()):
    """Outermost surface point along `direction` from `origin` (sphere-trace inwards)."""
    t = start
    for _ in range(220):
        d = sdf(origin + direction * t)
        if d < 0.0015:
            break
        t -= max(d * 0.8, 0.002)
        if t <= 0.01:
            break
    return origin + direction * t


def top_height(x, y):
    """z of the upper surface above (x, y)."""
    z = 1.0
    for _ in range(120):
        d = sdf(Vector((x, y, z)))
        if d < 0.001:
            break
        z -= max(d * 0.8, 0.001)
    return z


def grad(p, e=0.003):
    dx, dy, dz = Vector((e, 0, 0)), Vector((0, e, 0)), Vector((0, 0, e))
    return Vector((sdf(p + dx) - sdf(p - dx), sdf(p + dy) - sdf(p - dy), sdf(p + dz) - sdf(p - dz))) / (2 * e)


def relax(bm, iterations=6):
    """Spread the vertices evenly over the thin lamellipodium edge (radial rays leave it stretched)."""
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


def hyaline_extent(co):
    """0 over the granular body, rising toward 1 out on the clear lamellipodium and the rim."""
    q = Vector((co.x / BODY_RADII.x, co.y / BODY_RADII.y, 0.0))
    front = nh.smoothstep(-0.05, -0.40, co.y)  # mostly the leading side is clear
    return nh.smoothstep(0.95, 1.35, q.length) * (0.35 + 0.65 * front)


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
        grain = noise.noise(co * 26.0)
        col = nh.lerp(ENDOPLASM, GRANULE, nh.smoothstep(0.1, 0.5, grain) * 0.75)
        stream = noise.noise(Vector((co.x * 3.5, co.y * 3.5, co.z)) + Vector((2.0, 7.0, 1.0)))
        col = nh.lerp(col, GRANULE, max(0.0, stream) * 0.3)
        rim = max(hyaline_extent(co), nh.smoothstep(0.7, 1.0, 1.0 - abs(n.z)) * 0.35)
        return nh.lerp(col, HYALINE, min(1.0, rim))

    return out, color


def blister(x, y, radii, rgb, sink=0.55, subdivisions=2):
    """Flattened sphere poking through the upper surface at (x, y)."""
    z = top_height(x, y) - radii[2] * sink
    return nh.ellipsoid((x, y, z), radii, subdivisions=subdivisions), rgb


def spine_sites(rng, tree):
    """Points on the cell surface (with outward normals) for the acanthopodia: a dense fringe
    along the lamellipodium's front edge, sparser round the sides and back, a few on top.
    Found on the signed-distance surface, then snapped onto the decimated cell mesh (`tree`,
    a BVH of it), whose thin lamellipodium rim sits a little inside the exact surface."""
    sites = []

    def try_add(direction, gap, origin):
        p = ray_surface(direction.normalized(), origin=origin)
        hit, _fn, _i, dist = tree.find_nearest(p)
        if hit is None or dist > 0.08:  # a ruffle too thin to survive decimation
            return False
        p = hit
        n = grad(p).normalized()
        if n.z < -0.3 or any((p - q).length < gap for q, _ in sites):
            return False
        sites.append((p, n))
        return True

    lamella = Vector((0.0, -0.15, LAMELLA_CENTER.z))
    groups = (  # (count, angle range from the front in degrees, elevation range, gap, ray origin)
        (34, (-90, 90), (-0.02, 0.06), 0.06, lamella),   # the leading edge of the lamellipodium
        (12, (85, 275), (0.05, 0.25), 0.13, Vector()),   # sides and back of the body
        (5, (0, 360), (0.9, 1.6), 0.18, Vector()),       # a few sticking up from the dorsal surface
    )
    for count, (a0, a1), (e0, e1), gap, origin in groups:
        placed, tries = 0, 0
        while placed < count and tries < 4000:
            tries += 1
            a = math.radians(rng.uniform(a0, a1))
            e = rng.uniform(e0, e1)
            placed += try_add(Vector((math.sin(a), -math.cos(a), e)), gap, origin)
    return sites


def spine(base, normal, length, radius, rng):
    """A fine, tapering, slightly bent acanthopodium rooted just inside the surface."""
    out = Vector((normal.x, normal.y, normal.z * 0.6 + 0.12)).normalized()
    jitter = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 0.5))) * 0.35
    axis = (out + jitter).normalized()
    bend = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.2, 0.3))) * length * 0.12
    p0 = base - Vector((normal.x, normal.y, normal.z * 0.3)).normalized() * 0.035
    p1 = base + axis * length * 0.3 + bend * 0.3
    p2 = base + axis * length + bend
    bm = nh.tube([p0, p1, p2], [radius, radius * 0.45, 0.0], sides=5, cap_start=True, cap_end=False)
    return bm, nh.horn_gradient(p0, p2, SPINE_ROOT, SPINE_TIP, start=0.2)


def bacterium(x, y, z, length, rgb, rng):
    """A small rod bacterium, randomly turned."""
    bm = nh.uv_ellipsoid((0, 0, 0), (length * 0.32, length, length * 0.30), segments=6, rings=4)
    nh.transform(bm, Matrix.Translation(Vector((x, y, z))) @ Matrix.Rotation(rng.uniform(0, math.tau), 4, "Z"))
    return bm, rgb


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    cell, cell_color = make_cell()
    tree = BVHTree.FromBMesh(cell)
    mb.add(cell, cell_color)

    # the acanthopodia
    for p, n in spine_sites(rng, tree):
        front = max(0.0, -n.y)
        length = rng.uniform(0.11, 0.19) * (1.0 + 0.5 * front)
        mb.add(*spine(p, n, length, rng.uniform(0.014, 0.020), rng))

    # one round vesicular nucleus with a big dark central nucleolus
    x, y = NUCLEUS_AT
    z = top_height(x, y)
    mb.add(nh.ellipsoid((x, y, z - 0.035), (0.12, 0.12, 0.06), subdivisions=2), NUCLEUS)
    mb.add(nh.ellipsoid((x, y, z + 0.005), (0.065, 0.065, 0.04), subdivisions=2), NUCLEOLUS)

    # contractile vacuole near the rear
    mb.add(*blister(*CONTRACTILE_AT, (0.075, 0.075, 0.05), CONTRACTILE, sink=0.45))

    # food vacuoles with a few rod bacteria showing through
    for x, y in FOOD_AT:
        r = rng.uniform(0.06, 0.075)
        z = top_height(x, y)
        mb.add(nh.uv_ellipsoid((x, y, z - r * 0.35), (r, r, r * 0.55), segments=10, rings=5), VACUOLE)
        for _ in range(rng.randint(2, 3)):
            a, s = rng.uniform(0, math.tau), rng.uniform(0.0, r * 0.45)
            mb.add(*bacterium(x + math.cos(a) * s, y + math.sin(a) * s, z + r * 0.12, r * 0.38, rng.choice(BACTERIA), rng))

    # pale crystals and dark granules in the endoplasm
    taken = [NUCLEUS_AT, CONTRACTILE_AT] + FOOD_AT
    placed = 0
    while placed < 18:
        x, y = rng.uniform(-0.45, 0.45), rng.uniform(-0.35, 0.45)
        p = Vector((x, y, 0.0))
        if sdf(p) > -0.06 or hyaline_extent(p) > 0.25 or any(math.hypot(x - a, y - b) < 0.10 for a, b in taken):
            continue
        r = rng.uniform(0.010, 0.016)
        mb.add(*blister(x, y, (r, r, r * 1.3), rng.choice(CRYSTAL), sink=0.3, subdivisions=0), smooth=False)
        placed += 1

    # built at ~1.5 units across (spines included); scale to the ~2-unit convention about the centre
    nh.transform(mb.bm, Matrix.Scale(SCALE, 4))
    return mb.to_object("Acanthamoeba", roughness=0.4)


if __name__ == "__main__":
    nh.run(build, "Acanthamoeba", views=((35, 30), (0, 80)))
