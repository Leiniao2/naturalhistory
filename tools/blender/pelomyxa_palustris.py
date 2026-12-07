"""
Procedural low-poly Pelomyxa palustris, the giant mud amoeba (Amoebozoa, Archamoebae).

One big, plump, club-shaped cell that flows forward as a single mass (monopodial: no separate
finger pseudopods). It lies on the mud, flattened underneath, broad and rounded in front and
narrowing to a wrinkled, warty trailing uroid with small villi-like knobs. The leading end is a
smooth, clear hyaline cap; the rest is dark grey-brown and opaque, crammed with swallowed sand and
mud grains (angular, tan to near-black), many small pale nuclei and white glycogen bodies that
show through the upper surface. Colour is in vertex colours (see nh_model).

Usage:
  blender --background --python tools/blender/pelomyxa_palustris.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Pelomyxa.fbx
About 2 units long, ~1 wide, ~0.6 tall. Faces -Y (the hyaline cap leads). Pivot at the cell centre.
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402

SEED = 7
LENGTH = 1.0           # half-length along Y
TOP = 0.36             # height of the dome above the centre
BOTTOM = 0.17          # depth of the flattened underside below the centre
TARGET_TRIS = 950      # the cell surface is decimated to about this

BODY = (0.30, 0.26, 0.21)
BODY_DARK = (0.17, 0.14, 0.11)
MUD = (0.33, 0.27, 0.19)
HYALINE = (0.80, 0.86, 0.84)
UROID = (0.20, 0.16, 0.12)
NUCLEUS = (0.78, 0.76, 0.64)
GLYCOGEN = (0.95, 0.94, 0.90)
GRAINS = [(0.62, 0.53, 0.38), (0.48, 0.44, 0.38), (0.08, 0.07, 0.06), (0.40, 0.30, 0.18), (0.70, 0.66, 0.58)]


def half_width(y):
    """Half-width of the club at y (-1 front .. +1 back): fat in front, tapering behind."""
    t = (y / LENGTH + 1.0) * 0.5  # 0 front, 1 back
    return 0.46 + 0.05 * math.sin(t * math.pi) - 0.20 * t ** 1.6


def cap(y):
    """0..1 how far into the clear hyaline cap at the front."""
    return 1.0 - nh.smoothstep(-0.86, -0.66, y)


def rear(y):
    """0..1 how far into the wrinkled trailing uroid."""
    return nh.smoothstep(0.45, 0.85, y)


def make_cell():
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized()
        y = n.y * LENGTH
        # a gentle sideways bend so it reads as a flowing slug, not a pill
        x = n.x * half_width(y) + 0.06 * math.sin((n.y + 1.0) * 1.4)
        z = n.z * (TOP * (1.0 - 0.30 * max(0.0, n.y) ** 1.5) if n.z > 0 else BOTTOM)
        if n.z < 0:  # flat sole on the mud, rounding up at the edges
            z = -BOTTOM * (1.0 - (1.0 - abs(n.z)) ** 3) ** 0.35
        z += 0.05 * (1.0 - n.y ** 2)  # the dome sits highest mid-body
        p = Vector((x, y, z))
        # soft lumps over the body, wrinkles and warts on the uroid; the cap stays smooth
        r = rear(y)
        lump = 0.025 * noise.noise(p * 2.5 + Vector((1.3, 4.1, 0.2)))
        wrinkle = 0.07 * r * noise.noise(Vector((p.x * 9, p.y * 3, p.z * 9)))
        wrinkle += 0.05 * r * max(0.0, noise.noise(p * 16.0))
        k = (lump + wrinkle) * (1.0 - cap(y))
        out = Vector((n.x, n.y * 0.4, n.z if n.z > 0 else n.z * 0.3)).normalized()
        v.co = p + out * k
    bm.normal_update()
    bm = decimate(bm, TARGET_TRIS)

    def color(co, nrm):
        grain = noise.noise(co * 24.0)
        c = nh.lerp(BODY, BODY_DARK, nh.smoothstep(0.0, 0.5, grain) * 0.8)
        mud = noise.noise(co * 6.0 + Vector((3.0, 8.0, 1.0)))
        c = nh.lerp(c, MUD, max(0.0, mud) * 0.6)
        c = nh.lerp(c, UROID, rear(co.y) * 0.6)
        # the clear hyaline front, with a hazy lighter band where it meets the granular mass
        c = nh.lerp(c, nh.lerp(BODY, HYALINE, 0.35), (1.0 - nh.smoothstep(-0.62, -0.48, co.y)) * 0.6)
        return nh.lerp(c, HYALINE, cap(co.y))

    return bm, color


def decimate(bm, tris):
    """Collapse-decimates bm to about `tris` triangles (via a temporary object)."""
    mesh = bpy.data.meshes.new("_dec")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("_dec", mesh)
    bpy.context.scene.collection.objects.link(obj)
    mod = obj.modifiers.new("dec", "DECIMATE")
    mod.ratio = tris / sum(len(p.vertices) - 2 for p in mesh.polygons)
    dg = bpy.context.evaluated_depsgraph_get()
    out = bmesh.new()
    out.from_mesh(obj.evaluated_get(dg).to_mesh())
    obj.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    out.normal_update()
    return out


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    cell, cell_col = make_cell()
    # surface points (with normals) to stud inclusions and knobs onto
    surf = [(v.co.copy(), v.normal.copy()) for v in cell.verts]
    mb.add(cell, cell_col)

    used = []

    def pick(ymin, ymax, min_nz, gap):
        for _ in range(400):
            co, n = rng.choice(surf)
            if ymin < co.y < ymax and n.z > min_nz and all((co - u).length > gap for u in used):
                used.append(co)
                return co, n
        return None

    # villi-like knobs on the trailing uroid
    for _ in range(18):
        s = pick(0.60, 1.1, -0.3, 0.07)
        if s is None:
            continue
        co, n = s
        r = rng.uniform(0.028, 0.045)
        mb.add(nh.uv_ellipsoid(tuple(co - n * r * 0.25), (r, r, r), segments=6, rings=4),
               nh.lerp(UROID, MUD, rng.random() * 0.6))

    # swallowed sand and mud grains: angular, faceted, poking through the skin
    for _ in range(24):
        s = pick(-0.55, 0.75, 0.0, 0.08)
        if s is None:
            continue
        co, n = s
        r = rng.uniform(0.030, 0.060)
        g = nh.ellipsoid((0, 0, 0), (r, r * rng.uniform(0.6, 1.0), r * rng.uniform(0.5, 0.8)), subdivisions=0)
        nh.transform(g, Matrix.Translation(co - n * r * 0.35)
                     @ Matrix.Rotation(rng.uniform(0, math.tau), 4, "Z")
                     @ Matrix.Rotation(rng.uniform(0, math.tau), 4, "X"))
        mb.add(g, rng.choice(GRAINS), smooth=False)

    # many small pale nuclei
    for _ in range(14):
        s = pick(-0.55, 0.65, 0.2, 0.07)
        if s is None:
            continue
        co, n = s
        r = rng.uniform(0.032, 0.040)
        mb.add(nh.uv_ellipsoid(tuple(co - n * r * 0.45), (r, r, r * 0.8), segments=7, rings=4), NUCLEUS)

    # white glycogen bodies
    for _ in range(18):
        s = pick(-0.6, 0.7, 0.0, 0.05)
        if s is None:
            continue
        co, n = s
        r = rng.uniform(0.018, 0.026)
        mb.add(nh.ellipsoid(tuple(co - n * r * 0.3), (r, r, r), subdivisions=0), GLYCOGEN)

    return mb.to_object("Pelomyxa", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "Pelomyxa", views=((35, 30), (0, 80), (-90, 10)))
