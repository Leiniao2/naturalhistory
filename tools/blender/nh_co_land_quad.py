"""
Shared helpers for the sprawling four-legged animals of the colourful batch, set "land"
(heloderma_suspectum.py, salamandra_salamandra.py), and the colour tools the set's other
fused bodies use (phyllobates_terribilis.py).

The species script lists the overlapping body parts (a centre line from snout to tail tip with
a radius per point, head lumps, sprawled legs); build() fuses them into one seamless surface,
splits the edges that cross a colour boundary so bands and spots stay crisp, repaints it with
the species' paint(co, n) and adds the crisp details (eyes, toes and claws, tongue).

Axis: paint functions often need to know where a point lies along the animal; Axis(points)
gives the arc length along the centre line (0 at the snout) and the distance from it.
Faces -Y, pivot on the ground.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402


def srgb(r, g, b):
    """A colour picked off a photo (sRGB 0..1). The "Col" layer holds byte colours, exported as
    they are and shown as they are by the game (gamma colour space), so this is the identity;
    it marks the colours that were matched to photos."""
    return (r, g, b)


def standard_view():
    """Preview renders without Blender's AgX look (which washes out saturated colours), so the
    renders show the colours as the game does. Changes only the render settings, not the model."""
    import bpy
    try:
        bpy.context.scene.view_settings.view_transform = "Standard"
    except TypeError:
        pass


def catmull_rom(pts, n=8):
    """A smooth curve through pts (Vectors), n points per span."""
    pts = [Vector(p) for p in pts]
    out = []
    p = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
    out.append(pts[-1])
    return out


class Axis:
    """Arc-length parameter along a centre line (snout -> tail tip)."""

    def __init__(self, points, n=8):
        self.pts = catmull_rom(points, n)
        self.len = [0.0]
        for a, b in zip(self.pts, self.pts[1:]):
            self.len.append(self.len[-1] + (b - a).length)
        self.total = self.len[-1]

    def at(self, co):
        """(s, d, i): arc length of the nearest centre-line point, distance to it, its index."""
        best, bi = 1e9, 0
        for i, p in enumerate(self.pts):
            d = (p - co).length_squared
            if d < best:
                best, bi = d, i
        # refine between the neighbouring samples
        s = self.len[bi]
        if 0 < bi < len(self.pts) - 1:
            a, b = self.pts[bi - 1], self.pts[bi + 1]
            d = b - a
            t = max(0.0, min(1.0, (co - a).dot(d) / max(d.length_squared, 1e-12)))
            s = self.len[bi - 1] + t * (self.len[bi + 1] - self.len[bi - 1])
        return s, math.sqrt(best), bi

    def frame(self, i):
        """Tangent at sample i."""
        a = self.pts[max(i - 1, 0)]
        b = self.pts[min(i + 1, len(self.pts) - 1)]
        return (b - a).normalized()

    def point(self, s):
        for i in range(len(self.len) - 1):
            if self.len[i + 1] >= s:
                t = (s - self.len[i]) / max(self.len[i + 1] - self.len[i], 1e-9)
                return self.pts[i].lerp(self.pts[i + 1], t)
        return self.pts[-1]


def refine(bm, paint, contrast=0.15, passes=2):
    """Splits edges whose ends differ in colour, so painted bands and spots stay crisp."""
    for k in range(passes):
        bm.normal_update()
        lum = {}
        for v in bm.verts:
            c = paint(v.co, v.normal)
            lum[v] = c[0] * 0.3 + c[1] * 0.6 + c[2] * 0.1
        edges = [e for e in bm.edges if abs(lum[e.verts[0]] - lum[e.verts[1]]) > contrast * (1 + k)
                 and e.calc_length() > 0.002]
        if not edges:
            break
        bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.normal_update()


def drop_islands(bm, min_verts=60):
    """Removes stray voxel fragments."""
    seen = set()
    islands = []
    for start in bm.verts:
        if start in seen:
            continue
        stack, isl = [start], []
        seen.add(start)
        while stack:
            v = stack.pop()
            isl.append(v)
            for e in v.link_edges:
                o = e.other_vert(v)
                if o not in seen:
                    seen.add(o)
                    stack.append(o)
        islands.append(isl)
    for isl in islands:
        if len(isl) < min_verts:
            bmesh.ops.delete(bm, geom=isl, context="VERTS")


class Surface:
    def __init__(self, bm):
        self.tree = BVHTree.FromBMesh(bm)

    def ray(self, origin, direction):
        hit, normal, _i, _d = self.tree.ray_cast(Vector(origin), Vector(direction).normalized())
        return hit, normal

    def snap(self, p):
        hit, normal, _i, _d = self.tree.find_nearest(Vector(p))
        return hit, normal


def toes(palm, forward, lengths, spread, radius, color, claw=None, claw_len=0.0, up=0.0, pad=0.0,
         pad_col=None):
    """Splayed digits on the ground from `palm` in the direction `forward` (fan of `spread`
    radians); optional claws (colour, length) and round pads at the tips. Returns [(bm, col)]."""
    out = []
    n = len(lengths)
    forward = Vector(forward).normalized()
    for k, L in enumerate(lengths):
        a = (k / max(n - 1, 1) - 0.5) * spread
        d = Vector((forward.x * math.cos(a) - forward.y * math.sin(a),
                    forward.x * math.sin(a) + forward.y * math.cos(a), 0)).normalized()
        p0 = Vector(palm) + Vector((0, 0, radius * 1.2 + up))
        p1 = p0 + d * L * 0.55 + Vector((0, 0, radius * 0.3))
        p2 = p0 + d * L
        p2.z = radius * 1.05
        out.append((nh.tube([p0, p1, p2], [radius * 1.1, radius, radius * 0.85], sides=7), color))
        if pad > 0:
            out.append((nh.uv_ellipsoid(p2 + d * radius * 0.6, (pad, pad, pad * 0.65), 8, 5), pad_col or color))
        if claw is not None:
            c0 = p2 - d * radius * 0.3
            c1 = p2 + d * claw_len * 0.6 + Vector((0, 0, radius * 0.1))
            c2 = p2 + d * claw_len + Vector((0, 0, -radius * 0.8))
            out.append((nh.tube([c0, c1, c2], [radius * 0.55, radius * 0.4, 0.0], sides=5), claw))
    return out


def fork_tongue(tip, length, width, color, droop=0.0):
    """A forked tongue flicking forward (-Y) from `tip`. Returns [(bm, col)]."""
    tip = Vector(tip)
    fork = tip + Vector((0, -length * 0.6, -droop))
    out = [(nh.tube([tip + Vector((0, length * 0.2, 0)), fork], [width, width * 0.8], sides=6,
                    scale_xy=(1.0, 0.6)), color)]
    for sx in (-1, 1):
        out.append((nh.tube([fork, fork + Vector((sx * length * 0.18, -length * 0.4, -droop * 0.5))],
                            [width * 0.7, 0.0], sides=5, scale_xy=(1.0, 0.6)), color))
    return out


def build(name, parts, paint, details=None, voxel=0.012, smooth=4, max_tris=None, contrast=0.15,
          passes=2, roughness=0.5, min_island=60):
    """parts: [bmesh] overlapping body shells; paint(co, n) -> rgb; details(surface) -> [(bm, col)]."""
    standard_view()
    body = nh.MeshBuilder()
    for p in parts:
        body.add(p, (0.5, 0.5, 0.5))
    fused = body.fuse(voxel=voxel, smooth=smooth, smooth_factor=0.5, max_tris=max_tris)
    drop_islands(fused, min_island)
    refine(fused, paint, contrast, passes)
    surf = Surface(fused)
    extra = details(surf) if details else []
    mb = nh.MeshBuilder()
    mb.add(fused, color=paint)
    for bm, col in extra:
        mb.add(bm, col)
    obj = mb.to_object(name, roughness=roughness)
    nh.ground_to_zero(obj)
    return obj
