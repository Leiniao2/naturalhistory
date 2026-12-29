"""
Procedural sea otter (Enhydra lutris, living, North Pacific coasts) for map colonies.

The heaviest mustelid and the smallest marine mammal: about 1.3 m long including
a short (about 30 cm), flat, thick tail. A stocky, loose-skinned body in the
densest fur of any animal, very dark brown; the head, neck and chest are much
paler, grey to cream (most of all in old animals). A blunt, round head with
tiny ears, small eyes and a short, broad, whitish muzzle with thick whiskers
round a dark nose pad; small, rounded forepaws tucked under the chest, and big,
flat, webbed hind flippers trailing behind. Shown swimming prone at the surface:
body level, head lifted a little. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/enhydra_lutris.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EnhydraLutris.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

FUR = (0.17, 0.11, 0.07)        # very dark brown body
FUR_TIP = (0.32, 0.23, 0.15)     # paler guard-hair tips
HEAD = (0.70, 0.60, 0.43)        # grizzled grey-cream head and neck
MUZZLE = (0.76, 0.68, 0.52)      # whitish muzzle
FLIP = (0.10, 0.075, 0.06)       # hind flippers / paws
NOSE = (0.05, 0.04, 0.04)
WHISKER = (0.92, 0.90, 0.84)

# marker colours for the parts (repainted after fusing)
M_BODY, M_HEAD, M_FLIP = (0.5, 0.0, 0.0), (0.0, 0.5, 0.0), (0.0, 0.0, 0.5)

Y_NOSE = -0.65


def body_parts(b):
    # stocky, barrel body lying level in the water, deepest at the belly
    pts = [(0, -0.36, 0.035), (0, -0.28, 0.02), (0, -0.14, 0.0), (0, 0.02, -0.005),
           (0, 0.16, 0.0), (0, 0.27, 0.005), (0, 0.34, 0.01)]
    # heavy, deep body (side photos on rocks: trunk length ~3.5 x depth)
    rad = [0.112, 0.142, 0.165, 0.170, 0.156, 0.120, 0.078]
    b.add(nh.tube(pts, rad, sides=26, scale_xy=(1.0, 0.94)), M_BODY)
    # thick neck lifting the head a little
    b.add(nh.tube([(0, -0.30, 0.03), (0, -0.40, 0.06), (0, -0.48, 0.09)], [0.118, 0.108, 0.095], sides=18,
                  scale_xy=(1.0, 0.92)), M_HEAD)
    # blunt, round head
    # broad, flat-topped round head (wider than deep), the face flat in front
    b.add(nh.uv_ellipsoid((0, -0.52, 0.105), (0.108, 0.085, 0.076), segments=24, rings=14), M_HEAD)
    # very short, broad muzzle: two big puffy whisker pads either side of the nose, and a chin
    b.add(nh.uv_ellipsoid((0, -0.585, 0.088), (0.062, 0.045, 0.045), segments=18, rings=12), M_HEAD)
    b.add(nh.uv_ellipsoid((0, -0.585, 0.052), (0.040, 0.036, 0.024), segments=14, rings=10), M_HEAD)
    for sx in (-1, 1):
        b.add(nh.uv_ellipsoid((sx * 0.036, -0.612, 0.078), (0.040, 0.032, 0.034), segments=14, rings=10), M_HEAD)
        b.add(nh.uv_ellipsoid((sx * 0.065, -0.51, 0.085), (0.050, 0.06, 0.05), segments=14, rings=10), M_HEAD)  # cheeks

        # small forepaws tucked under the chest
        # held folded against the chest when swimming prone (not dangling as legs)
        sh = Vector((sx * 0.090, -0.26, -0.05))
        wr = Vector((sx * 0.060, -0.33, -0.095))
        b.add(nh.tube([tuple(sh), tuple(sh.lerp(wr, 0.5)), tuple(wr)], [0.045, 0.034, 0.026], sides=12), M_BODY)
        b.add(nh.uv_ellipsoid(tuple(wr + Vector((-sx * 0.006, -0.012, 0.004))), (0.032, 0.030, 0.017), segments=12, rings=8), M_FLIP)

        # hind legs: short thighs to big, flat, webbed flippers trailing back and splayed out
        hip = Vector((sx * 0.085, 0.20, -0.04))
        ank = Vector((sx * 0.12, 0.33, -0.03))
        b.add(nh.tube([tuple(hip), tuple(hip.lerp(ank, 0.5)), tuple(ank)], [0.065, 0.05, 0.035], sides=12), M_BODY)
        b.add(flipper(sx, ank), M_FLIP)
    # flat, thick tail trailing behind, flattened top to bottom
    b.add(nh.tube([(0, 0.28, 0.0), (0, 0.42, -0.01), (0, 0.54, -0.02), (0, 0.63, -0.025), (0, 0.67, -0.026)],
                  [0.062, 0.068, 0.064, 0.045, 0.0], sides=16, scale_xy=(1.0, 0.33)), M_BODY)


def flipper(sx, ank):
    """A broad paddle: narrow at the ankle, fanning to five rounded, webbed toe lobes."""
    a = math.radians(sx * 22)                     # splayed outwards
    d = Vector((math.sin(a), math.cos(a), 0.0))   # along the flipper (backwards)
    s = Vector((math.cos(a), -math.sin(a), 0.0))  # across
    L = 0.25
    outline = []
    # inner and outer edge, then a scalloped trailing edge
    for t, w in ((0.0, 0.035), (0.25, 0.055), (0.55, 0.075), (0.8, 0.085)):
        outline.append(ank + d * (L * t) - s * w)
    n = 9
    for k in range(n + 1):
        u = -1.0 + 2.0 * k / n
        scallop = 0.018 * abs(math.cos(u * math.pi * 2.25))
        outline.append(ank + d * (L * (0.86 + 0.12 * (1 - u * u) ** 0.5) + scallop) + s * (0.088 * u))
    for t, w in ((0.8, 0.085), (0.55, 0.075), (0.25, 0.055), (0.0, 0.035)):
        outline.append(ank + d * (L * t) + s * w)
    # drop duplicated corners
    pts = [outline[0]]
    for p in outline[1:]:
        if (p - pts[-1]).length > 1e-4:
            pts.append(p)
    pts = [Vector((p.x, p.y, p.z - 0.01 * ((p - ank).length / L))) for p in pts]  # sag slightly
    return nh.flat_panel([tuple(p) for p in pts], thickness=0.024)


def paint(co, n, marker):
    if marker[2] > 0.25 and marker[2] > marker[0]:     # flippers and paws
        return nh.lerp(FLIP, FUR, 0.25 * max(0.0, noise.noise(co * 25.0)))
    # dark body; the head, neck and chest grizzled pale, fading back over the shoulders
    c = nh.lerp(FUR, FUR_TIP, 0.45 * max(0.0, noise.noise(co * 32.0)) + 0.15 * nh.smoothstep(0.6, -0.2, n.z))
    pale = nh.smoothstep(-0.22, -0.44, co.y + 0.08 * max(0.0, -n.z) + 0.05 * noise.noise(co * 9.0))  # reaches further back underneath
    pale *= 0.85 + 0.15 * noise.noise(co * 18.0)
    head_c = nh.lerp(HEAD, (0.55, 0.49, 0.41), 0.4 * max(0.0, noise.noise(co * 22.0 + Vector((2, 5, 1)))))
    c = nh.lerp(c, head_c, max(0.0, min(1.0, pale)))
    m = nh.smoothstep(-0.57, -0.61, co.y)                  # whitish muzzle
    return nh.lerp(c, MUZZLE, m)


def build():
    b = nh.MeshBuilder()
    body_parts(b)
    fused = b.fuse(voxel=0.0095, smooth=6, smooth_factor=0.5, max_tris=9000)
    fused.normal_update()
    for v in fused.verts:                             # dense fur: fine noise, a little streaking
        streak = noise.noise(Vector((v.co.x * 70.0, v.co.y * 16.0, v.co.z * 70.0)))
        v.co += v.normal * (0.0018 * noise.noise(v.co * 55.0) + 0.0014 * streak)
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for l in f.loops:
            c = l[col]
            nc = paint(l.vert.co, l.vert.normal, (c[0], c[1], c[2]))
            l[col] = (nc[0], nc[1], nc[2], 1.0)
    tree = BVHTree.FromBMesh(fused)

    def snap(p):
        hit, nrm, _i, _d = tree.find_nearest(Vector(p))
        return hit, nrm

    mb = nh.MeshBuilder()
    mb.add(fused)
    # dark nose pad on the front of the muzzle
    p, nrm = snap((0, Y_NOSE, 0.105))   # big, rounded-triangular nose pad
    mb.add(nh.ellipsoid(tuple(p - nrm * 0.005), (0.029, 0.012, 0.019), subdivisions=3,
                        deform=lambda n: 1.0 - 0.18 * max(0.0, -n.z)), NOSE)
    for sx in (-1, 1):
        # small round dark eyes on the front of the face, looking forward, no heavy lid
        p, nrm = snap((sx * 0.063, -0.585, 0.135))
        nh.eye(mb, p, (nrm + Vector((0, -0.8, 0))).normalized(), 0.0125, HEAD, iris=(0.03, 0.022, 0.018), lid=False,
               socket=(0.50, 0.42, 0.30))
        # tiny rounded ears, low on the sides of the head
        p, nrm = snap((sx * 0.08, -0.49, 0.15))
        mb.add(nh.ellipsoid(tuple(p + nrm * 0.004), (0.012, 0.01, 0.014), subdivisions=2), (0.45, 0.40, 0.34))
        # thick white whiskers fanning out from the pads
        # dense, bunched whiskers on the puffy pads, swept sideways, back and down (photos: ~20 a side)
        for k in range(16):
            u = (k % 4) / 3.0
            w = (k // 4) / 3.0
            p, nrm = snap((sx * (0.035 + 0.025 * w), -0.635 + 0.022 * w, 0.098 - 0.034 * u))
            d = (nrm * 0.45 + Vector((sx * 0.75, 0.35 + 0.15 * w, -0.10 - 0.30 * u))).normalized()
            ln = 0.045 + 0.025 * ((k * 7) % 5) / 4.0
            mb.add(nh.tube([tuple(p - nrm * 0.002), tuple(p + d * ln * 0.55), tuple(p + d * ln + Vector((0, 0.006, -0.010)))],
                           [0.0017, 0.0011, 0.0], sides=3), WHISKER)
    obj = mb.to_object("EnhydraLutris", roughness=0.55)
    corners = [Vector(c) for c in obj.bound_box]
    c = sum(corners, Vector()) / 8
    for v in obj.data.vertices:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, "EnhydraLutris", background=(0.05, 0.18, 0.24),
           views=((35, 22), (-90, 6), (20, 70)), size=640)
