"""
Shared kit for the batch-3 fossil insects (tools/newspecies/batch3/insects_fossil.json).

Three body plans, all built from simple shells (fused body, crisp legs, antennae and wings):

  * Flier (Swarm / Soar): wings spread flat along X for the map's wing-beat shader (everything
    outboard of wingRoot x half-span beats), legs tucked under the thorax, pivot at the body
    centre. finish_flier(mb, name) centres the mesh.
  * Walker (Ground, mapLegs 3): the body sits above the hip line and only legs reach below it;
    each leg pair's lower part (knee -> foot) is kept inside its own third of the model's length
    (the map's leg animation groups the legs by thirds). Walker.leg() places a leg by the fraction
    of its third; finish_walker() grounds the model and prints the mapHip to use.
  * Swimmer (Swim): a flat water bug, pivot at the body centre (finish_flier as well).

Faces -Y, Z up, right side x > 0 (as nh_model). Colour functions for wings take (u, v): u from
the wing root (0) to the tip (1), v from the leading edge (0) to the trailing edge (1).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402

LIGHT = Vector((-0.45, -0.55, 0.70)).normalized()


def shade(col, gloss=0.35, power=10):
    """A colour fn with a soft baked highlight (the map shader is diffuse only)."""
    def fn(co, n):
        h = max(0.0, n.dot(LIGHT)) ** power
        return nh.lerp(col, (0.95, 0.92, 0.85), h * gloss)
    return fn


def segs(mb, parts, voxel, smooth=3, max_tris=3500):
    """Fuse a list of (bmesh, colour) body shells into one surface and add it to mb."""
    body = nh.MeshBuilder()
    for bm, col in parts:
        body.add(bm, col)
    mb.add(body.fuse(voxel=voxel, smooth=smooth, max_tris=max_tris))


def abdomen(y0, y1, r0, r1, z=0.0, n=8, flat=0.85, cols=((0.3, 0.2, 0.1), (0.4, 0.3, 0.2)), taper_pow=1.0,
            bulge=0.0, overlap=0.95):
    """Ringed abdomen from y0 (front) to y1 (tip): n overlapping ellipsoids, alternating colours."""
    out = []
    step = (y1 - y0) / n
    for i in range(n):
        t = i / max(n - 1, 1)
        r = r0 + (r1 - r0) * t ** taper_pow + bulge * math.sin(math.pi * t)
        out.append((nh.ellipsoid((0, y0 + step * (i + 0.5), z), (r, step * overlap, r * flat), 2), cols[i % 2]))
    return out


def tube_col(mb, pts, radii, col, sides=5, smooth=True):
    mb.add(nh.tube([Vector(p) for p in pts], radii, sides=sides), col, smooth=smooth)


def antenna(mb, root, direction, length, r, col, curl=0.25, n=8, beads=False, sides=4):
    """A thread-like antenna from root, heading along direction, curling up by `curl`."""
    root, d = Vector(root), Vector(direction).normalized()
    pts = [root + d * length * (k / n) + Vector((0, 0, curl * length * (k / n) ** 2)) for k in range(n + 1)]
    mb.add(nh.tube(pts, [r * (1 - 0.6 * k / n) for k in range(n)] + [r * 0.3], sides=sides), col)
    if beads:
        for p in pts[1:-1]:
            mb.add(nh.ellipsoid(tuple(p), (r * 1.4,) * 3, 1), col)


def wing(root, span, chord_fn, colour, lead_fn=None, nu=18, nv=6, th=0.005, lift=0.02, sx=1):
    """Flat wing along +X (sx=-1 mirrors it to the left). chord_fn(u) is the width at u, lead_fn(u)
    the leading edge's y offset from root (default 0). Returns a bmesh with its own Col layer."""
    bm = bmesh.new()
    col = bm.loops.layers.color.new("Col")
    grid = []
    for i in range(nu + 1):
        u = i / nu
        c = max(chord_fn(u), 1e-4)
        lead = root[1] + (lead_fn(u) if lead_fn else 0.0)
        x = root[0] + span * u
        z = root[2] + lift * span * u * u
        grid.append([bm.verts.new((sx * x, lead + c * j / nv, z)) for j in range(nv + 1)])
    for i in range(nu):
        for j in range(nv):
            q = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
            f = bm.faces.new(q if sx > 0 else list(reversed(q)))
            for l in f.loops:
                ii = next(a for a in range(nu + 1) if l.vert in grid[a])
                c = colour(ii / nu, grid[ii].index(l.vert) / nv)
                l[col] = (c[0], c[1], c[2], 1.0)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=th)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def round_chord(c0, cmax, peak=0.45, tip=0.25):
    """Chord profile: c0 at the root, cmax at `peak`, rounding to a tip of tip*cmax."""
    def fn(u):
        if u < peak:
            return c0 + (cmax - c0) * math.sin(u / peak * math.pi / 2)
        t = (u - peak) / (1 - peak)
        return cmax * (tip + (1 - tip) * math.sqrt(max(0.0, 1 - t ** 2.2)))
    return fn


def veined(base, root_col, vein, mark=None, mark_fn=None, cross=0.0, edge=0.08):
    """Wing colour: base membrane darkening to root_col at the root, a dark leading-edge vein band,
    optional longitudinal veins and cross-vein rhythm (cross > 0), and a mark painted where
    mark_fn(u, v) > 0 (0..1 blend)."""
    def fn(u, v):
        c = nh.lerp(root_col, base, nh.smoothstep(0.0, 0.18, u))
        if cross > 0 and abs(math.sin(u * cross)) > 0.93:
            c = nh.lerp(c, vein, 0.45)
        if v < edge:
            c = nh.lerp(c, vein, 0.75)
        if mark_fn is not None:
            c = nh.lerp(c, mark, max(0.0, min(1.0, mark_fn(u, v))))
        return c
    return fn


def gauss(u, v, u0, v0, su, sv):
    return math.exp(-(((u - u0) / su) ** 2 + ((v - v0) / sv) ** 2))


def eyes(mb, x, y, z, r, col=(0.08, 0.06, 0.05), shine=(0.55, 0.50, 0.45)):
    for s in (-1, 1):
        mb.add(nh.ellipsoid((s * x, y, z), (r, r * 0.95, r * 1.05), 2), shade(col, 0.6, 6))


def tucked_legs(mb, ys, x0, z0, reach, r, col, back=0.05):
    """Three pairs of legs folded under a flier's thorax (kept inside the wing root)."""
    for k, y in enumerate(ys):
        for s in (-1, 1):
            tube_col(mb, [(s * x0, y, z0), (s * (x0 + reach), y + back * (k - 1), z0 - reach * 0.6),
                          (s * (x0 + reach * 0.7), y + back * (k - 0.2) + reach * 0.5, z0 - reach * 1.2)],
                     [r, r * 0.8, r * 0.4], col, sides=4)


def centre(obj):
    vs = obj.data.vertices
    mn = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    mx = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (mn + mx) / 2
    for v in vs:
        v.co -= c
    return mx - mn


def finish_flier(mb, name, half_body=None):
    obj = mb.to_object(name, roughness=0.5)
    dims = centre(obj)
    msg = f"{name}: dims {dims.x:.3f} x {dims.y:.3f} x {dims.z:.3f}"
    if half_body:
        msg += f"; wingRoot ~ {half_body / (dims.x / 2):.2f}"
    print(msg)
    return obj


class Walker:
    """Ground insect. Build the body shells first (add_part / fuse_parts / detail), with the body's
    underside at `base` or higher; call legs() last. y0, y1: the model's full length (antenna tip to
    cerci tip) so the leg thirds are known before the legs exist."""

    def __init__(self, base, y0, y1, leg_col, joint_col=None):
        self.mb = nh.MeshBuilder()
        self.base = base
        self.hip = base - 0.004
        self.y0, self.y1 = y0, y1
        self.L = y1 - y0
        self.leg_col = leg_col
        self.joint_col = joint_col or tuple(c * 0.6 for c in leg_col)
        self.lows = []

    def third(self, pair, f):
        """y at fraction f (0..1) of leg pair `pair`'s third (0 = front)."""
        f = min(0.95, max(0.05, f))
        return self.y0 + self.L * (pair + f) / 3.0

    def leg(self, pair, hip_x, hip_y, knee_x, knee_f, knee_up, foot_x, foot_f, r=0.012, spines=0,
            tarsus=0.05, femur_thick=1.0, side=(1, -1)):
        for s in side:
            coxa = Vector((s * hip_x, hip_y, self.base + 0.01))
            knee = Vector((s * knee_x, self.third(pair, knee_f), self.hip + knee_up))
            foot = Vector((s * foot_x, self.third(pair, foot_f), 0.006))
            mid = coxa.lerp(knee, 0.5) + Vector((0, 0, 0.01))
            self.mb.add(nh.tube([coxa, mid, knee], [r * 1.25 * femur_thick, r * 1.35 * femur_thick, r], sides=6),
                        shade(self.leg_col, 0.3))
            self.mb.add(nh.ellipsoid(tuple(knee), (r * 1.05,) * 3, 1), self.joint_col)
            self.mb.add(nh.tube([knee, foot], [r * 0.85, r * 0.6], sides=5), shade(self.leg_col, 0.3))
            d = Vector((foot.x - knee.x, foot.y - knee.y, 0))
            d = d.normalized() if d.length > 1e-6 else Vector((s, 0, 0))
            toe = foot + d * tarsus * 0.5
            toe.z = 0.0
            # the tarsus stays in the third too
            toe.y = min(max(toe.y, self.third(pair, 0.0)), self.third(pair, 1.0))
            self.mb.add(nh.tube([foot, toe], [r * 0.5, r * 0.25], sides=4), self.joint_col)
            for j in range(spines):
                p = knee.lerp(foot, (j + 0.8) / (spines + 0.6))
                self.mb.add(nh.tube([p, p + Vector((s * 0.012, 0.006, 0.006))], [r * 0.35, 0.0], sides=3),
                            self.joint_col)

    def finish(self, name, roughness=0.45):
        obj = self.mb.to_object(name, roughness=roughness)
        vs = obj.data.vertices
        zmin = min(v.co.z for v in vs)
        nh.ground_to_zero(obj)
        ys = [v.co.y for v in vs]
        zs = [v.co.z for v in vs]
        h = max(zs)
        hip = self.hip - zmin
        print(f"{name}: length {max(ys) - min(ys):.3f} (planned {self.L:.3f}, y {min(ys):.3f}..{max(ys):.3f}), "
              f"height {h:.3f}, hip {hip:.3f} -> mapHip {hip / h:.2f}")
        return obj


def hymenopteran(name, p):
    """A flying sawfly, wasp or bee: head with eyes and antennae, mesosoma, an optional narrow waist
    (petiole) and a banded gaster, legs hanging below, two pairs of wings spread (forewing much
    larger, with a dark stigma). p: dict of the keys used below."""
    mb = nh.MeshBuilder()
    head_r, th_r, g_r = p["head_r"], p["thorax_r"], p["gaster_r"]
    hy, ty = -0.30, -0.17
    parts = [
        (nh.ellipsoid((0, hy, 0.01), (head_r * 1.15, head_r * 0.8, head_r), 3), k_shade(p["head"])),
        (nh.uv_ellipsoid((0, ty, 0.0), (th_r, th_r * 1.35, th_r * 1.05), 14, 10), k_shade(p["thorax"])),
    ]
    gy0 = ty + th_r * 1.2
    if p.get("waist"):
        parts.append((nh.tube([(0, gy0 - 0.01, 0.0), (0, gy0 + p["waist"], -0.005)], [th_r * 0.28, th_r * 0.25], sides=8),
                      p["thorax"]))
        gy0 += p["waist"]
    parts += abdomen(gy0, gy0 + p["gaster_len"], g_r * p.get("g_start", 0.85), g_r * 0.25, n=p.get("rings", 6),
                     flat=0.9, cols=(k_shade(p["gaster"]), k_shade(p["band"])), bulge=g_r * 0.25, overlap=1.05)
    segs(mb, parts, voxel=p.get("voxel", 0.007), max_tris=3500)
    for s in (-1, 1):
        mb.add(nh.ellipsoid((s * head_r * 0.85, hy - head_r * 0.15, 0.015), (head_r * 0.42, head_r * 0.55, head_r * 0.7), 2),
               shade(p.get("eye", (0.06, 0.05, 0.04)), 0.6, 6))
        antenna(mb, (s * head_r * 0.3, hy - head_r * 0.7, head_r * 0.5), (s * 0.45, -1.0, 0.45), p["ant_len"],
                head_r * 0.10, p["antenna"], curl=p.get("ant_curl", 0.1), beads=p.get("ant_beads", False))
        if p.get("mandibles"):
            tube_col(mb, [(s * head_r * 0.5, hy - head_r * 0.6, -head_r * 0.6), (s * head_r * 0.15, hy - head_r * 0.95,
                                                                                  -head_r * 0.75)],
                     [head_r * 0.16, 0.0], p["antenna"])
        # legs hanging below the body
        for j, (y, back) in enumerate(((ty - th_r * 0.8, -0.03), (ty, 0.03), (ty + th_r * 0.8, 0.10))):
            r = p.get("leg_r", 0.008) * (1.3 if j == 2 else 1.0)
            tube_col(mb, [(s * th_r * 0.5, y, -th_r * 0.7), (s * th_r * 1.3, y + back * 0.4, -th_r * 1.3),
                          (s * th_r * 1.1, y + back, -th_r * 2.4)], [r, r * 0.9, r * 0.5], p["leg"], sides=5)
            if j == 2 and p.get("pollen"):
                mb.add(nh.ellipsoid((s * th_r * 1.25, y + back * 0.6, -th_r * 1.75), (r * 2.6, r * 3.4, r * 2.2), 2),
                       p["pollen"])
        if p.get("ovipositor"):
            gy1 = gy0 + p["gaster_len"]
            tube_col(mb, [(0, gy1 - 0.02, -0.01), (0, gy1 + p["ovipositor"], -0.03)], [0.006, 0.0], p["antenna"], sides=4)
        fw, hw = p["fore"], p["hind"]
        mb.add(wing((th_r * 0.6, ty - th_r * 0.55, th_r * 0.6), fw[0], round_chord(fw[1] * 0.3, fw[1], 0.5, 0.35),
                    p["fore_col"], lead_fn=lambda u: fw[2] * u, nu=16, nv=5, sx=s), smooth=False)
        mb.add(wing((th_r * 0.6, ty + th_r * 0.35, th_r * 0.5), hw[0], round_chord(hw[1] * 0.3, hw[1], 0.5, 0.35),
                    p["hind_col"], lead_fn=lambda u: hw[2] * u, nu=14, nv=4, sx=s), smooth=False)
    return finish_flier(mb, name, half_body=th_r * 1.2)


def hymen_wing(membrane, vein, stigma, smoke=0.0, smoke_col=(0.25, 0.2, 0.15)):
    def fn(u, v):
        c = nh.lerp(vein, membrane, nh.smoothstep(0.0, 0.15, u))
        if v < 0.1:
            c = nh.lerp(c, vein, 0.8)
        c = nh.lerp(c, stigma, min(1.0, 1.5 * gauss(u, v, 0.62, 0.05, 0.07, 0.12)))
        if smoke:
            c = nh.lerp(c, smoke_col, smoke * nh.smoothstep(0.4, 0.9, u))
        return c
    return fn


def k_shade(col):
    return shade(col, 0.35)
