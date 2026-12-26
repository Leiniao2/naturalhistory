"""
Procedural by-the-wind sailor (Velella velella) for the map (Float style).

A small oval, flattened gas float, pale blue fading to deep blue at the rim, with a stiff
triangular translucent sail standing diagonally across the top (this colony is right-sailed:
the sail leans to the right of the long axis), a fringe of short blue tentacles and feeding
polyps hanging from the underside, and a larger central gastrozooid.
Pivot at the waterline (z = 0 at the float's underside). Faces -Y.

Usage:
  blender --background --python tools/blender/velella_velella.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ByTheWindSailor.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

SEED = 21
FLOAT_LENGTH = 0.85
FLOAT_RADII = (0.30, 0.09)   # x (width), z (height)
SAIL_HEIGHT = 0.30
SAIL_LEAN_X = 0.16           # how far the sail tip leans sideways (right-sailed)
TENTACLES = 10

FLOAT_EDGE = (0.30, 0.45, 0.78)      # deep blue rim
FLOAT_CENTRE = (0.72, 0.84, 0.95)    # pale blue-white centre
SAIL_COL = (0.68, 0.70, 0.86)
SAIL_EDGE = (0.42, 0.42, 0.68)
POLYP = (0.18, 0.30, 0.70)
POLYP_TIP = (0.42, 0.55, 0.88)
GASTRO = (0.30, 0.42, 0.80)
TENT_ROOT = (0.16, 0.26, 0.64)
TENT_TIP = (0.36, 0.60, 0.92)


def _profile(t):
    """Cross-section scale along the oval float, t in [-1 front, 1 back]."""
    body = math.sqrt(max(0.0, 1.0 - t * t))
    return body * (1.0 - 0.08 * t)


def make_float(rings=16, segments=20):
    bm = bmesh.new()
    half = FLOAT_LENGTH * 0.5
    grid = []
    for i in range(1, rings):
        u = i / rings
        t = -math.cos(math.pi * u)
        scale = _profile(t)
        ring = []
        for j in range(segments):
            a = j / segments * math.tau
            zr = FLOAT_RADII[1] * (0.7 if math.sin(a) < 0 else 1.0)
            ring.append(bm.verts.new((FLOAT_RADII[0] * scale * math.cos(a), t * half, zr * scale * math.sin(a))))
        grid.append(ring)
    front = bm.verts.new((0, -half, 0.0))
    back = bm.verts.new((0, half, 0.0))
    for a, b in zip(grid, grid[1:]):
        for j in range(segments):
            k = (j + 1) % segments
            bm.faces.new([a[j], a[k], b[k], b[j]])
    for j in range(segments):
        k = (j + 1) % segments
        bm.faces.new([front, grid[0][k], grid[0][j]])
        bm.faces.new([back, grid[-1][j], grid[-1][k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    zmax = max(v.co.z for v in bm.verts)

    def color(co, n):
        edge = math.hypot(co.x / (FLOAT_RADII[0] + 1e-6), co.y / (FLOAT_LENGTH * 0.5))
        c = nh.lerp(FLOAT_CENTRE, FLOAT_EDGE, nh.smoothstep(0.55, 1.0, edge))
        shine = max(0.0, n.z) ** 2
        return nh.lerp(c, (0.95, 0.97, 1.0), shine * 0.35)

    return bm, color


def make_sail():
    """A stiff, roughly triangular sail standing diagonally (right-sailed) across the float."""
    y0, y1 = -0.34, 0.30
    steps = 20
    left, right = [], []
    for i in range(steps + 1):
        s = i / steps
        y = y0 + (y1 - y0) * s
        height = SAIL_HEIGHT * math.sin(math.pi * s) ** 0.7
        lean = SAIL_LEAN_X * s   # the sail tips over to the right (x+) toward the back
        thick = 0.006
        left.append((Vector((lean - thick, y, 0.01)), Vector((lean - thick * 0.4, y, 0.01 + height))))
        right.append((Vector((lean + thick, y, 0.01)), Vector((lean + thick * 0.4, y, 0.01 + height))))
    bm = bmesh.new()
    vleft = [(bm.verts.new(b), bm.verts.new(t)) for b, t in left]
    vright = [(bm.verts.new(b), bm.verts.new(t)) for b, t in right]
    for (b0, t0), (b1, t1) in zip(vleft, vleft[1:]):
        bm.faces.new([b0, b1, t1, t0])
    for (b0, t0), (b1, t1) in zip(vright, vright[1:]):
        bm.faces.new([b1, b0, t0, t1])
    for (lb0, lt0), (lb1, lt1), (rb0, rt0), (rb1, rt1) in zip(vleft, vleft[1:], vright, vright[1:]):
        bm.faces.new([lt0, lt1, rt1, rt0])
    bm.faces.new([vleft[0][0], vleft[0][1], vright[0][1], vright[0][0]])
    bm.faces.new([vleft[-1][0], vright[-1][0], vright[-1][1], vleft[-1][1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    zmax = SAIL_HEIGHT

    def color(co, n):
        return nh.lerp(SAIL_COL, SAIL_EDGE, nh.smoothstep(zmax * 0.3, zmax, co.z))

    return nh.outward(bm), color


def polyp(rng, root, length_rng=(0.02, 0.05)):
    length = rng.uniform(*length_rng)
    lean = Vector((rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), 0))
    pts = [root, root + lean * 0.5 + Vector((0, 0, -length * 0.5)), root + lean + Vector((0, 0, -length))]
    r = rng.uniform(0.008, 0.013)
    bm = nh.tube(pts, [r, r * 0.8, r * 0.5], sides=5)
    tip = nh.ellipsoid(pts[-1], (r * 1.2, r * 1.2, r * 1.3), subdivisions=1)
    out = bmesh.new()
    for src in (bm, tip):
        vmap = {v: out.verts.new(v.co) for v in src.verts}
        for f in src.faces:
            out.faces.new([vmap[v] for v in f.verts])
        src.free()
    top = root.z

    def color(co, n):
        return nh.lerp(POLYP, POLYP_TIP, nh.smoothstep(top, top - length, co.z))

    return out, color


def tentacle(rng, root):
    length = rng.uniform(0.18, 0.32)
    n = 20
    phase = rng.uniform(0, math.tau)
    pts, radii = [], []
    for i in range(n + 1):
        t = i / n
        wob = 0.025 * math.sin(t * 5 + phase) * t
        pts.append(root + Vector((wob, wob * 0.3, -length * t)))
        radii.append(0.006 * (1.0 - t) ** 0.7 + 0.0015)
    bm = nh.tube(pts, radii, sides=5, cap_end=False)
    top = root.z

    def color(co, n_):
        return nh.lerp(TENT_ROOT, TENT_TIP, nh.smoothstep(top, top - length, co.z) ** 0.7)

    return bm, color


def build():
    rng = random.Random(SEED)
    float_bm, float_col = make_float()
    sail_bm, sail_col = make_sail()
    parts = [(float_bm, float_col), (sail_bm, sail_col)]

    belly = []
    for _ in range(40):
        y = rng.uniform(-0.32, 0.30)
        t = y / (FLOAT_LENGTH * 0.5)
        scale = _profile(t)
        x = rng.uniform(-0.75, 0.75) * FLOAT_RADII[0] * scale
        belly.append(Vector((x, y, -FLOAT_RADII[1] * 0.8 * scale * 0.85)))
    for root in belly[:30]:
        parts.append(polyp(rng, root))
    for i in range(TENTACLES):
        parts.append(tentacle(rng, belly[30 + i % 10]))
    parts.append((nh.ellipsoid((0, 0.02, -0.07), (0.045, 0.06, 0.05), subdivisions=2), GASTRO))

    zmin = min(v.co.z for bm, _ in parts for v in bm.verts)
    shift = Matrix.Translation((0, 0, -zmin))
    mb = nh.MeshBuilder()
    for bm, color in parts:
        nh.transform(bm, shift)
        if callable(color):
            mb.add(bm, (lambda c: lambda co, n: c(co - Vector((0, 0, -zmin)), n))(color))
        else:
            mb.add(bm, color)
    return mb.to_object("ByTheWindSailor", roughness=0.3)


if __name__ == "__main__":
    nh.run(build, "ByTheWindSailor", background=(0.05, 0.22, 0.32), views=((40, 22), (-90, 6), (150, 30)))
