"""
Shared helpers for the freshwater teleosts of tools/newspecies/teleosts (set "fresh": European
eel, northern pike, arapaima, freshwater angelfish, Siamese fighting fish, Atlantic mudskipper).

Builds on nh_vg_fish.py (table-driven body, median and paired fins, eyes) and nh_fish.py.
Adds: fins from any outline with a ruffled (wavy) edge for flowing fins, fin rays painted as
streaks, thin filaments (the angelfish's pelvic threads), spot and bar paint helpers, and
domed eyes set on top of the head (the mudskipper). Coordinates as in nh_vg_fish: total length
1 along Y, snout at y = -0.5, faces -Y, dorsal up (+Z), pivot at the body centre.
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_fish as fish  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_vg_fish as vg  # noqa: E402


def spots(co, scale, r0, r1, seed=0.0, flat=0.3):
    """1 inside round spots of a voronoi pattern on the flank, 0 outside (soft edge r0..r1)."""
    dist, _p = noise.voronoi(Vector((co.x * scale * flat + seed, co.y * scale, co.z * scale)),
                             distance_metric="DISTANCE")
    return 1.0 - nh.smoothstep(r0, r1, dist[0])


def mottle(co, scale=20.0, seed=0.0):
    """-1..1 smooth noise for marbling."""
    return noise.noise(Vector((co.x * scale * 0.6, co.y * scale, co.z * scale + seed)))


def band(x, center, half, soft=0.006):
    """1 inside a band |x - center| < half, with soft edges."""
    return 1.0 - nh.smoothstep(half - soft, half + soft, abs(x - center))


def outline_fin(mb, base, edge, color, rows=6, th0=0.010, th1=0.002, wave=None, normal=None):
    """Fin slab between base and edge point lists (as nh_fish.fin), optionally ruffled:
    wave = (amplitude, cycles along the fin, phase): the membrane bends out of its plane more and
    more toward the edge, like the flowing fins of a betta. color(u, v, co) -> rgb."""
    base = [Vector(p) for p in base]
    edge = [Vector(p) for p in edge]
    n_cols = len(base)
    if normal is None:
        n = Vector()
        for c in range(n_cols):
            along = base[min(c + 1, n_cols - 1)] - base[max(c - 1, 0)]
            n += along.cross(edge[c] - base[c])
        normal = n.normalized() if n.length > 1e-9 else Vector((1, 0, 0))
    normal = Vector(normal).normalized()
    bm = bmesh.new()
    vcol, top, bot = {}, {}, {}
    for c in range(n_cols):
        u = c / (n_cols - 1)
        for r in range(rows + 1):
            v = r / rows
            p = base[c].lerp(edge[c], v)
            if wave:
                amp, cyc, ph = wave
                p = p + normal * amp * (v ** 1.4) * math.sin(math.tau * cyc * u + ph + 2.0 * v)
            th = th0 + (th1 - th0) * v
            col = color(u, v, p)
            vt = bm.verts.new(p + normal * th * 0.5)
            vb = bm.verts.new(p - normal * th * 0.5)
            vcol[vt] = vcol[vb] = col
            top[c, r], bot[c, r] = vt, vb
    for c in range(n_cols - 1):
        for r in range(rows):
            q = [(c, r), (c + 1, r), (c + 1, r + 1), (c, r + 1)]
            for face in ([top[k] for k in q], [bot[k] for k in reversed(q)]):
                try:
                    bm.faces.new(face)
                except ValueError:
                    pass
    perim = [(c, 0) for c in range(n_cols)] + [(n_cols - 1, r) for r in range(1, rows + 1)] \
        + [(c, rows) for c in range(n_cols - 2, -1, -1)] + [(0, r) for r in range(rows - 1, 0, -1)]
    for a, b in zip(perim, perim[1:] + perim[:1]):
        try:
            bm.faces.new([top[a], top[b], bot[b], bot[a]])
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    fish.add_colored(mb, bm, vcol, smooth=bool(wave))


def polar_fin(mb, root, lengths, angles, color, root_len=0.04, plane="yz", side=0.0, **kw):
    """A fan fin from a short root segment: `angles` (degrees, 0 = straight back +Y, 90 = up +Z)
    and `lengths` per column give the outer edge. plane "yz" for median fins (x = side offset)."""
    root = Vector(root)
    n = len(angles)
    base, edge = [], []
    for i, (a, ln) in enumerate(zip(angles, lengths)):
        u = i / (n - 1)
        r = math.radians(a)
        b = root + Vector((side, root_len * (u - 0.5), 0.0))
        base.append(b)
        edge.append(b + Vector((0.0, math.cos(r) * ln, math.sin(r) * ln)))
    outline_fin(mb, base, edge, color, **kw)


def filament(mb, pts, r0, r1, col, sides=5):
    radii = [r0 + (r1 - r0) * i / (len(pts) - 1) for i in range(len(pts))]
    mb.add(nh.tube(pts, radii, sides=sides), col)


def ray_streaks(base_col, ray_col, n_rays, strength=0.5, sharp=6.0):
    """Fin colour with radial ray streaks: color(u, v, co)."""
    def color(u, v, co):
        k = (0.5 + 0.5 * math.cos(math.tau * n_rays * u)) ** sharp
        return nh.lerp(base_col, ray_col, strength * k * min(1.0, v * 3.0))
    return color


def top_eyes(mb, y, z, x, r, iris, pupil=(0.03, 0.03, 0.04), raise_=0.0):
    """Bulging eyes on top of the head (mudskipper): a domed eyeball on each side of the
    midline looking up and out, with an iris ring, pupil and catchlight."""
    for sx in (1, -1):
        c = Vector((sx * x, y, z + raise_))
        mb.add(nh.ellipsoid(tuple(c), (r * 0.95, r * 1.05, r * 0.95), subdivisions=2), iris)
        d = Vector((sx * 0.55, -0.25, 0.80)).normalized()
        mb.add(nh.ellipsoid(tuple(c + d * r * 0.62), (r * 0.55, r * 0.55, r * 0.55), subdivisions=2), pupil)
        mb.add(nh.ellipsoid(tuple(c + d * r * 0.98 + Vector((0, -r * 0.2, r * 0.1))),
                            (r * 0.14, r * 0.14, r * 0.14), subdivisions=1), (0.95, 0.95, 0.95))


def run(spec, name):
    vg.run(spec, name)
