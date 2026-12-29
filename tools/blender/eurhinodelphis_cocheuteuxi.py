"""
Procedural Eurhinodelphis cocheteuxi (Eurhinodelphinidae; middle Miocene of the North Sea basin,
Antwerp, Belgium) for map colonies: a ~2.2 m "swordfish-like" dolphin whose long, narrow, toothed
upper jaw (rostrum) projects far beyond the shorter lower jaw as a toothless sword.

Measured on Abel's (1919) skeleton of E. longirostris and the Brussels (RBINS) mounts
(tools/dossiers/animals/eurhinodelphis_cocheuteuxi.md): skull 0.29 of the total length, the
rostrum ~0.23 L, the upper jaw projecting 0.10 L past the lower jaw; the body slender and
dolphin-like, deepest (~0.15 L) a little in front of mid-length; a small rising melon over the
rostrum base; a long slender tail stock and moderate flukes. The dorsal fin, flukes, flipper size and
colour are inferred from living long-beaked dolphins (no soft tissue known).

This script also holds Kit, the small lofted-cetacean builder shared by this batch's toothed whales
(physeter_macrocephalus.py, simocetus_rayi.py, zygophyseter_varolai.py): a body lofted from
(y, z top, z bottom, half width, squareness) rows (the snout at y = -1, the fluke tips at y = +1),
an optional separate lower jaw, flippers, dorsal fin and flukes as fin slabs with rounded leading
edges, fused into one skin; then crisp eyes, teeth and blowhole. Faces -Y, pivot at the body
centre (Swim).

Usage:
  blender --background --python tools/blender/eurhinodelphis_cocheuteuxi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EurhinodelphisCocheuteuxi.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

TOOTH = (0.90, 0.87, 0.78)


# ---------------------------------------------------------------- the kit

def catmull(rows, n):
    out = []
    m = len(rows)
    for i in range(m - 1):
        p0, p1, p2, p3 = rows[max(i - 1, 0)], rows[i], rows[i + 1], rows[min(i + 2, m - 1)]
        for k in range(n):
            u = k / n
            out.append(tuple(0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u
                                    + (-a + 3 * b - 3 * c + d) * u ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(rows[-1])
    return out


def interp(rows, y, col):
    """Linear lookup of column col in rows sorted by y (col 0)."""
    if y <= rows[0][0]:
        return rows[0][col]
    for a, b in zip(rows, rows[1:]):
        if y <= b[0]:
            t = (y - a[0]) / max(1e-9, b[0] - a[0])
            return a[col] + (b[col] - a[col]) * t
    return rows[-1][col]


def loft(rows, sides=40, steps=4, keel=0.0, cap=True):
    """Closed loft of superelliptic sections. rows: (y, z top, z bottom, half width, n) with n = 2 an
    ellipse, > 2 squarer (the sperm whale's box head). keel > 0 narrows the bottom into a keel."""
    bm = bmesh.new()
    rings = []
    for y, zt, zb, hw, n in catmull(rows, steps):
        zc, hh = (zt + zb) / 2, (zt - zb) / 2
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            c, s = math.cos(a), math.sin(a)
            x = hw * math.copysign(abs(c) ** (2.0 / n), c)
            z = hh * math.copysign(abs(s) ** (2.0 / n), s)
            x *= 1.0 - keel * max(0.0, -s) ** 2
            ring.append(bm.verts.new((x, y, zc + z)))
        rings.append(ring)
    for a, d in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], d[j], d[k]])
    if cap:
        for ring, rev in ((rings[0], True), (rings[-1], False)):
            c = bm.verts.new(sum((v.co for v in ring), Vector()) / len(ring))
            for k in range(sides):
                j = (k + 1) % sides
                bm.faces.new([ring[k], ring[j], c] if not rev else [ring[j], ring[k], c])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def curve(p0, p1, bulge, steps):
    """Points from p0 to p1 (excluding p1), bowed sideways by bulge (fraction of the length)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    side = Vector((-d.y, d.x))
    return [tuple(p0 + d * (i / steps) + side * bulge * math.sin(i / steps * math.pi)) for i in range(steps)]


def foil(outline, chord_dir, thick, frame, n_span=1):
    """A fin as an aerofoil slab: outline [(u, v)] (closed), thickness at each outline point is
    thick * f(position across the chord): the leading edge (the side toward -chord_dir) rounded and
    thick, tapering to a thin trailing edge. frame(u, v) -> (position, normal)."""
    bm = bmesh.new()
    us = [Vector(p).dot(Vector(chord_dir)) for p in outline]
    lo, hi = min(us), max(us)
    top, bot = [], []
    for p, uu in zip(outline, us):
        c = (uu - lo) / max(1e-6, hi - lo)          # 0 leading .. 1 trailing (global; good enough)
        t = thick * (0.35 + 0.65 * math.sin(math.pi * min(1.0, 0.12 + 0.88 * (1 - c))) ** 0.6)
        pos, nrm = frame(*p)
        top.append(bm.verts.new(pos + nrm * t * 0.5))
        bot.append(bm.verts.new(pos - nrm * t * 0.5))
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    m = len(outline)
    for i in range(m):
        j = (i + 1) % m
        bm.faces.new([top[i], bot[i], bot[j], top[j]])
    bmesh.ops.triangulate(bm, faces=bm.faces, ngon_method="EAR_CLIP")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


class Kit:
    """Override the tables and hooks per species. Units: total length 2 (y -1 .. +1)."""
    name = "Whale"
    BODY = []            # (y, z top, z bottom, half width, n)
    BODY_SIDES = 44
    KEEL = 0.0
    JAW = []             # optional lower jaw rows (y, z top, z bottom, half width, n)
    FLIPPER = None       # dict(y, z, x, length, chord, droop deg, sweep, thick)
    DORSAL = None        # [(y, z)] outline (closed, along the back), thick
    DORSAL_THICK = 0.03
    FLUKE = None         # dict(y0 root, span (half), chord, sweep, notch, thick)
    EYES = None          # dict(y, z, r)
    TEETH = []           # (y0, y1, n, z, length, up?) tooth rows hanging from the upper / rising from the lower jaw
    VOXEL = 0.008
    MAX_TRIS = 12000
    SMOOTH = 6

    def extra(self, b):
        """More fused parts (humps, ridges)."""

    def colour(self, co, n):
        return (0.3, 0.3, 0.32)

    def displace(self, v):
        """Vertex displacement after fusing (wrinkles); return the offset vector."""
        return None

    def details(self, mb, surf):
        """More crisp parts (blowhole, lips)."""

    # ---- helpers
    def zc(self, y):
        return (interp(self.BODY, y, 1) + interp(self.BODY, y, 2)) / 2

    def top(self, y):
        return interp(self.BODY, y, 1)

    def bottom(self, y):
        return interp(self.BODY, y, 2)

    def hw(self, y):
        return interp(self.BODY, y, 3)

    def flipper(self, sign):
        f = self.FLIPPER
        droop, sweep = math.radians(f["droop"]), f["sweep"]
        L, C = f["length"], f["chord"]

        def frame(u, v):
            x = sign * (f["x"] + v * math.cos(droop))
            z = f["z"] - v * math.sin(droop)
            return Vector((x, f["y"] + u + v * sweep, z)), Vector((sign * math.sin(droop), 0.0, math.cos(droop)))
        # a paddle: rounded leading edge, straighter trailing edge, rounded tip
        a, b = (-C * 0.5, 0.0), (C * 0.5, 0.0)
        tip = (C * 0.15 + f.get("tip_back", 0.0), L)
        pts = [a] + curve(a, tip, f.get("lead_bulge", 0.12), 10) + curve(tip, b, f.get("trail_bulge", 0.06), 10) + [b]
        return foil(pts, (1, 0), f["thick"], frame)

    def dorsal(self):
        pts = self.DORSAL
        return foil(pts, (1, 0), self.DORSAL_THICK, lambda u, v: (Vector((0.0, u, v)), Vector((1.0, 0.0, 0.0))))

    def flukes(self):
        f = self.FLUKE
        y0, span, chord, sweep, notch = f["y0"], f["span"], f["chord"], f["sweep"], f["notch"]
        z = self.zc(y0) + f.get("dz", 0.0)
        # half outline from the root leading edge out to the tip and back along the trailing edge
        tip = (span, y0 + sweep)
        half = [(0.0, y0)] + curve((0.0, y0), tip, -f.get("lead_bulge", 0.08), 12) \
            + curve(tip, (0.0, y0 + chord), -f.get("trail_bulge", 0.03), 12) + [(0.0, y0 + chord - notch)]
        pts = half + [(-x, y) for x, y in reversed(half[1:-1])]

        def frame(u, v):
            return Vector((u, v, z)), Vector((0.0, 0.0, 1.0))
        # thick at the leading edge, thin at the trailing edge: chord direction is +y
        bm = bmesh.new()
        top, bot = [], []
        for x, y in pts:
            lead = interp(half, abs(x), 1) if False else None  # noqa: F841 (outline lookup not needed)
            yl = y0 + sweep * min(1.0, abs(x) / span)           # leading edge y at this x (approx.)
            yt = y0 + chord - notch * (1 - min(1.0, abs(x) / span))
            c = max(0.0, min(1.0, (y - yl) / max(1e-4, yt - yl)))
            t = f["thick"] * (1 - 0.65 * min(1.0, abs(x) / span)) * (0.3 + 0.7 * (1 - c) ** 0.7)
            p, n = frame(x, y)
            top.append(bm.verts.new(p + n * t * 0.5))
            bot.append(bm.verts.new(p - n * t * 0.5))
        bm.faces.new(top)
        bm.faces.new(list(reversed(bot)))
        m = len(pts)
        for i in range(m):
            j = (i + 1) % m
            bm.faces.new([top[i], bot[i], bot[j], top[j]])
        bmesh.ops.triangulate(bm, faces=bm.faces, ngon_method="EAR_CLIP")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return bm

    def build(self):
        b = nh.MeshBuilder()
        b.add(loft(self.BODY, self.BODY_SIDES, keel=self.KEEL), (0.5, 0.5, 0.5))
        if self.JAW:
            b.add(loft(self.JAW, 24), (0.5, 0.5, 0.5))
        if self.FLIPPER:
            for sx in (-1, 1):
                b.add(self.flipper(sx), (0.5, 0.5, 0.5))
        if self.DORSAL:
            b.add(self.dorsal(), (0.5, 0.5, 0.5))
        if self.FLUKE:
            b.add(self.flukes(), (0.5, 0.5, 0.5))
        self.extra(b)
        fused = b.fuse(voxel=self.VOXEL, smooth=self.SMOOTH, smooth_factor=0.5, max_tris=self.MAX_TRIS)
        fused.normal_update()
        offs = [(v, self.displace(v)) for v in fused.verts]
        for v, o in offs:
            if o is not None:
                v.co += o
        fused.normal_update()
        col = fused.loops.layers.color.get("Col")
        for f in fused.faces:
            for l in f.loops:
                c = self.colour(l.vert.co, l.vert.normal)
                l[col] = (c[0], c[1], c[2], 1.0)
        tree = BVHTree.FromBMesh(fused)
        self.tree = tree
        mb = nh.MeshBuilder()
        mb.add(fused)
        surf = q.Surface.__new__(q.Surface)
        surf.tree = tree
        if self.EYES:
            e = self.EYES
            for sx in (-1, 1):
                p, n = surf.hit((0, e["y"], e["z"]), (sx, 0, 0))
                q.set_eye(mb, p, n, e["r"], e.get("skin", (0.25, 0.25, 0.27)), (0, -1, 0),
                          iris=e.get("iris", (0.06, 0.05, 0.05)))
        for y0, y1, n, z, ln, up in self.TEETH:
            for i in range(n):
                y = y0 + (y1 - y0) * i / max(1, n - 1)
                for sx in (-1, 1):
                    p, nrm = surf.hit((0, y, z), (sx, 0, 0))
                    if p is None:
                        continue
                    d = Vector((sx * 0.25, -0.15 if up else 0.15, 1.0 if up else -1.0)).normalized()
                    lk = ln * (0.8 + 0.3 * math.sin(math.pi * (i + 0.5) / n))
                    mb.add(nh.tube([tuple(p - d * lk * 0.35), tuple(p + d * lk * 0.15), tuple(p + d * lk)],
                                   [lk * 0.28, lk * 0.24, 0.0], sides=6), TOOTH, alpha=nh.IVORY_ALPHA)
        self.details(mb, surf)
        obj = mb.to_object(self.name)
        vs = obj.data.vertices
        lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
        hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
        c = (lo + hi) / 2
        for v in vs:
            v.co -= c
        return obj

    def main(self):
        nh.run(self.build, self.name, background=(0.05, 0.22, 0.32), views=((35, 25), (-90, 5), (0, 80)))

    # ---- colour helpers
    def rel_z(self, co):
        y = max(-1.0, min(1.0, co[1]))
        t, bt = self.top(y), self.bottom(y)
        zc = (t + bt) / 2
        return (co[2] - zc) / max(1e-3, (t - bt) / 2)


def countershade(k, co, n, back, belly, line=0.0, soft=0.25, mottle=0.0):
    """Dark above, pale below: the boundary at rel_z = line."""
    r = k.rel_z(co)
    c = nh.lerp(belly, back, nh.smoothstep(line - soft, line + soft, r))
    if mottle:
        g = noise.noise(Vector(co) * 9.0)
        c = nh.lerp(c, tuple(x * 0.8 for x in c), mottle * max(0.0, g))
    return c


# ---------------------------------------------------------------- Eurhinodelphis

class Eurhinodelphis(Kit):
    name = "EurhinodelphisCocheuteuxi"
    BODY = [
        (-1.000, -0.036, -0.046, 0.004, 2.0),
        (-0.975, -0.030, -0.050, 0.008, 2.0),
        (-0.90, -0.026, -0.054, 0.012, 2.0),
        (-0.80, -0.021, -0.058, 0.017, 2.0),
        (-0.70, -0.014, -0.062, 0.022, 2.0),
        (-0.61, -0.002, -0.066, 0.029, 2.0),
        (-0.555, 0.030, -0.074, 0.044, 2.1),
        (-0.50, 0.068, -0.086, 0.064, 2.1),
        (-0.44, 0.094, -0.098, 0.080, 2.1),
        (-0.36, 0.114, -0.116, 0.094, 2.1),
        (-0.20, 0.133, -0.140, 0.108, 2.1),
        (-0.05, 0.138, -0.148, 0.112, 2.1),
        (0.15, 0.124, -0.130, 0.098, 2.1),
        (0.35, 0.094, -0.090, 0.072, 2.15),
        (0.55, 0.060, -0.054, 0.042, 2.2),
        (0.72, 0.036, -0.032, 0.021, 2.2),
        (0.82, 0.025, -0.022, 0.013, 2.2),
        (0.90, 0.014, -0.012, 0.011, 2.0),
        (0.93, 0.004, -0.004, 0.004, 2.0),
    ]
    # the lower jaw: a slim rod under the rostrum, its tip at 0.10 L behind the snout tip
    JAW = [
        (-0.805, -0.052, -0.062, 0.006, 2.0),
        (-0.79, -0.050, -0.068, 0.012, 2.0),
        (-0.70, -0.054, -0.076, 0.018, 2.0),
        (-0.60, -0.060, -0.086, 0.026, 2.0),
        (-0.50, -0.066, -0.098, 0.040, 2.0),
        (-0.44, -0.070, -0.104, 0.050, 2.0),
    ]
    FLIPPER = dict(y=-0.34, z=-0.06, x=0.07, length=0.16, chord=0.085, droop=28, sweep=0.55, thick=0.024,
                   lead_bulge=0.16, trail_bulge=0.10)
    DORSAL = [(-0.06, 0.12)] + curve((-0.06, 0.12), (0.085, 0.235), 0.10, 10) \
        + curve((0.085, 0.235), (0.07, 0.15), -0.12, 6) + [(0.07, 0.15), (0.12, 0.115)]
    DORSAL_THICK = 0.024
    FLUKE = dict(y0=0.84, span=0.21, chord=0.12, sweep=0.20, notch=0.03, thick=0.022, lead_bulge=0.10, trail_bulge=0.12)
    EYES = dict(y=-0.47, z=-0.035, r=0.0105)
    TEETH = [(-0.79, -0.56, 22, -0.050, 0.0085, False), (-0.785, -0.56, 22, -0.058, 0.0075, True)]
    VOXEL = 0.0055
    MAX_TRIS = 12500

    def colour(self, co, n):
        # inferred (living long-beaked dolphins): dark grey back, a lighter flank band, white belly,
        # dark rostrum top and a dark eye-to-flipper stripe
        back, flank, belly = (0.24, 0.27, 0.32), (0.52, 0.55, 0.60), (0.86, 0.86, 0.85)
        r = self.rel_z(co)
        y = co[1]
        c = nh.lerp(flank, back, nh.smoothstep(0.05, 0.45, r - 0.15 * math.sin(math.pi * nh.smoothstep(-0.5, 0.6, y))))
        c = nh.lerp(belly, c, nh.smoothstep(-0.55, -0.2, r))
        if y < -0.6:   # the sword: dark above, paler below
            c = nh.lerp(nh.lerp((0.60, 0.62, 0.64), back, nh.smoothstep(-0.4, 0.4, r)), c, nh.smoothstep(-0.62, -0.58, y))
        # stripe from the eye back to the flipper
        d = abs(co[2] - (-0.035 - (y + 0.47) * 0.35))
        stripe = nh.smoothstep(0.018, 0.008, d) * nh.smoothstep(-0.50, -0.46, y) * nh.smoothstep(-0.28, -0.34, y)
        c = nh.lerp(c, back, 0.7 * stripe)
        if abs(co[0]) < 0.005 and co[2] > self.top(y):   # fins dark
            c = back
        if co[2] > self.top(y) + 0.01 or abs(co[0]) > self.hw(y) + 0.02 or y > 0.86:
            c = nh.lerp(back, (0.3, 0.33, 0.37), 0.3)
        return nh.lerp(c, tuple(x * 0.92 for x in c), max(0.0, noise.noise(Vector(co) * 6.0)))

    def details(self, mb, surf):
        # blowhole: a crescent just behind the melon
        p, n = surf.hit((0, -0.40, 0.3), (0, 0, -1))
        mb.add(nh.ellipsoid(tuple(p + n * 0.001), (0.012, 0.004, 0.003), subdivisions=2), (0.05, 0.05, 0.06))
        # mouth line: from the lower-jaw tip back to below the eye
        for sx in (-1, 1):
            pts = []
            for y in (-0.80, -0.70, -0.60, -0.52, -0.48):
                pp, _n = surf.hit((0, y, -0.058 - (y + 0.8) * 0.04), (sx, 0, 0))
                pts.append(pp)
            mb.add(nh.tube([tuple(p) for p in pts], [0.0012, 0.0016, 0.0018, 0.0016, 0.001], sides=5), (0.08, 0.08, 0.09))


K = Eurhinodelphis()

if __name__ == "__main__":
    K.main()
