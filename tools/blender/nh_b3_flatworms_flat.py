"""
Shared builder for the batch-3 flatworm models (Platyhelminthes): planarians, land planarians,
polyclads, Macrostomum, flukes and monogeneans.

A flatworm is an unsegmented, dorsoventrally flattened sheet of tissue with no body cavity, so
every model here is one lofted shell: a flattened cross-section (domed back, flatter sole, thin
margin) swept along the long axis with a half-width profile (head lobes, auricles, a hammer-shaped
head plate, a tail...). Optional ruffles wave the margin up and down (polyclads), an optional
bend curves the centreline, and the colours come from a paint(t, xr, top) function (t = 0 head ..
1 tail, xr = -1 left margin .. 1 right margin, top = back or sole), sampled densely across the
back so stripes, bands and rims stay crisp. Species scripts add their crisp extras (eye spots,
pharynx, suckers, hooks, pseudotentacles) with the helpers below and nh_model primitives.

  * Faces -Y (head), about 1.8 units long.
  * Pivot: body centre for swimmers / drifters; ground() puts the sole at z = 0 for crawlers.
"""

import math
from dataclasses import dataclass, field

import bmesh
from mathutils import Vector, noise

import nh_model as nh


def interp(table, t):
    if t <= table[0][0]:
        return table[0][1]
    for (t0, v0), (t1, v1) in zip(table, table[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0)
            u = u * u * (3 - 2 * u)
            return v0 + (v1 - v0) * u
    return table[-1][1]


@dataclass
class Spec:
    length: float = 1.8
    half_width: float = 0.2
    profile: list = field(default_factory=lambda: [(0.0, 0.3), (0.2, 0.9), (0.6, 1.0), (1.0, 0.2)])
    top: float = 0.30          # back height, fraction of local half-width
    belly: float = 0.10        # sole depth, fraction of local half-width
    thick_profile: list = None # optional (t, multiplier) on top/belly along the body
    min_thick: float = 0.0     # absolute minimum half-thickness (round worms: tube-like)
    dome: float = 2.2          # 2 elliptical, higher = flatter back with a sharper margin
    rings: int = 90
    sides_top: int = 28
    sides_belly: int = 10
    ruffle_amp: float = 0.0    # margin wave height (model units)
    ruffle_freq: float = 0.0   # waves along the whole length
    ruffle_power: float = 3.0  # how close to the margin the wave is confined
    bend: object = None        # fn(t) -> x offset of the centreline
    lift: object = None        # fn(t) -> z offset of the centreline
    mottle: float = 0.10
    mottle_scale: float = 12.0
    paint: object = None       # fn(t, xr, top) -> rgb
    deform: object = None      # fn(t, xr, top, point) -> point (e.g. sweep a hammer head's wings back)


class Flat:
    def __init__(self, s: Spec):
        self.s = s
        self.y0 = -s.length * 0.5

    def w(self, t):
        return interp(self.s.profile, t) * self.s.half_width

    def thick(self, t):
        return interp(self.s.thick_profile, t) if self.s.thick_profile else 1.0

    def ht(self, t):
        return max(self.w(t) * self.s.top * self.thick(t), self.s.min_thick)

    def hb(self, t):
        return max(self.w(t) * self.s.belly * self.thick(t), self.s.min_thick * self.s.belly / max(self.s.top, 1e-4))

    def centre(self, t):
        s = self.s
        return Vector((s.bend(t) if s.bend else 0.0, self.y0 + t * s.length, s.lift(t) if s.lift else 0.0))

    def ruffle(self, t, xr):
        s = self.s
        if not s.ruffle_amp:
            return 0.0
        return s.ruffle_amp * math.sin(t * s.ruffle_freq * math.tau) * abs(xr) ** s.ruffle_power

    def point(self, t, xr, top=True, out=0.0):
        """Surface point at (t, xr) on the back (top) or sole; out: push along +-z."""
        s = self.s
        w = self.w(t)
        m = s.dome if top else 2.0
        z = (1 - min(1.0, abs(xr)) ** m) ** (1 / m)
        z = z * (self.ht(t) if top else -self.hb(t))
        c = self.centre(t)
        p = Vector((c.x + xr * w, c.y, c.z + z + self.ruffle(t, xr) + (out if top else -out)))
        return s.deform(t, xr, top, p) if s.deform else p

    def body(self):
        s = self.s
        bm = bmesh.new()
        col = bm.loops.layers.color.new("Col")
        nt, nb = s.sides_top, s.sides_belly
        angles = [math.pi * k / nt for k in range(nt)] + [math.pi + math.pi * k / nb for k in range(nb)]
        params = []
        for a in angles:
            top = math.sin(a) > 1e-6 or abs(a) < 1e-6
            lin = 1 - 2 * ((a % math.tau) / math.pi if a <= math.pi else (math.tau - a) / math.pi)
            xr = 0.45 * math.cos(a) + 0.55 * lin
            params.append((xr, a <= math.pi))
        ts = [0.5 - 0.5 * math.cos(math.pi * (i + 1) / (s.rings + 1)) for i in range(s.rings)]
        vt = {}
        tip0 = bm.verts.new(self.centre(0.0))
        vt[tip0] = (0.0, 0.0, True)
        rings = [[tip0]]
        for t in ts:
            ring = []
            for xr, top in params:
                v = bm.verts.new(self.point(t, xr, top))
                vt[v] = (t, xr, top)
                ring.append(v)
            rings.append(ring)
        tip1 = bm.verts.new(self.centre(1.0))
        vt[tip1] = (1.0, 0.0, True)
        rings.append([tip1])
        n = len(params)
        for a, b in zip(rings, rings[1:]):
            for k in range(n):
                j = (k + 1) % n
                if len(a) == 1:
                    bm.faces.new([a[0], b[j], b[k]])
                elif len(b) == 1:
                    bm.faces.new([a[k], a[j], b[0]])
                else:
                    bm.faces.new([a[k], a[j], b[j], b[k]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for f in bm.faces:
            f.smooth = True
            for l in f.loops:
                t, xr, top = vt[l.vert]
                c = s.paint(t, xr, top) if s.paint else (0.5, 0.5, 0.5)
                co = l.vert.co
                m = noise.noise(Vector((co.x, co.y, co.z)) * s.mottle_scale + Vector((5, 2, 9))) * s.mottle
                c = tuple(min(1.0, max(0.0, x * (1 + m))) for x in c)
                l[col] = (c[0], c[1], c[2], 1.0)
        return bm

    # ------------------------------------------------------------ extras
    def eye_spot(self, t, xr, r, col=(0.02, 0.02, 0.02), white=None, white_r=1.7):
        """A pigment-cup eye on the back: an optional pale halo (planarian 'whites') and a dark cup."""
        out = []
        p = self.point(t, xr, True)
        if white is not None:
            out.append((nh.uv_ellipsoid(tuple(p + Vector((0, 0, -r * 0.35))), (r * white_r, r * white_r * 1.1, r * 0.5),
                                        segments=10, rings=5), white))
        out.append((nh.uv_ellipsoid(tuple(p + Vector((0, 0, -r * 0.1))), (r, r * 1.1, r * 0.55), segments=8, rings=5), col))
        return out

    def sucker(self, t, r, top=False, depth=0.4, col=(0.8, 0.7, 0.6), rim=None, xr=0.0):
        """A cup-shaped sucker (a torus-like rim round a dark pit) on the sole or the back."""
        out = []
        p = self.point(t, xr, top)
        sgn = 1 if top else -1
        pts = []
        for k in range(17):
            a = k / 16 * math.tau
            pts.append(Vector((p.x + math.cos(a) * r, p.y + math.sin(a) * r, p.z - sgn * r * 0.05)))
        out.append((nh.tube(pts, [r * 0.35] * len(pts), sides=6, cap_start=False, cap_end=False), rim or col))
        out.append((nh.uv_ellipsoid(tuple(p + Vector((0, 0, sgn * r * 0.05))), (r * 0.75, r * 0.75, r * depth * 0.5),
                                    segments=10, rings=5), tuple(x * 0.45 for x in col)))
        return out


def ground(mb):
    """Shift everything so the lowest point sits at z = 0 (crawlers)."""
    zmin = min(v.co.z for v in mb.bm.verts)
    for v in mb.bm.verts:
        v.co.z -= zmin


def add_all(mb, parts):
    for bm, col in parts:
        mb.add(bm, col)


def band(x, centre, half, soft=0.02):
    """1 inside a band of half-width `half` round `centre`, 0 outside (soft edges)."""
    return 1 - nh.smoothstep(half - soft, half + soft, abs(x - centre))
