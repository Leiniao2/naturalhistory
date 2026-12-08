"""
Shared helpers for the batch-3 bivalve species (tag "b3 bivalves"): two-valved shells of any
outline, standing on edge or lying flat, with relief sculpture (radial ribs, concentric rugae),
plus the bits round them (siphons, byssus threads, mantle edge, rocks, gravel, wood).

  * outline_from_pts(): a smooth closed margin through a few (u, v) control points, returned as
    a polar radius function r(a) about the origin (the shell outline must be star-shaped).
  * valve(): one valve as a lens half, bulged out to `side` with maximum inflation at `peak`,
    optional sculpt(u, v, t) -> extra bulge (ribs, rugae) and frame "stand" (commissure plane
    y-z, valves bulge +-x, anterior toward -Y) or "lay" (commissure plane x-y, bulge +-z).
  * clam(): both valves (inflations may differ), optional gape angle of the +side valve about
    the hinge line, painted with col(p_local, n); placed by a 4x4 matrix.
  * radial(), conc(), dist(): sculpture / colour waves about the umbo.
  * siphons(), byssus(), mantle_edge(), rock(), gravel(), sand(): surroundings and soft parts.
  * finish_fixed / finish_swim / VIEWS: from nh_b2_ordovician_kit.
"""

import math
import random

import bmesh
from mathutils import Matrix, Vector, noise

import nh_model as nh
import nh_b2_ordovician_kit as kit

mud = kit.mud
finish_fixed = kit.finish_fixed
finish_swim = kit.finish_swim
VIEWS = kit.VIEWS
SWIM_VIEWS = kit.SWIM_VIEWS


def seeded(seed):
    return random.Random(seed)


def outline_from_pts(pts, samples=360):
    """Closed Catmull-Rom curve through pts [(u, v), ...] (counter-clockwise round the origin)
    -> fn(a) giving the margin radius at polar angle a."""
    n = len(pts)
    P = [Vector((p[0], p[1])) for p in pts]
    dense = []
    for i in range(n):
        p0, p1, p2, p3 = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]
        for k in range(24):
            t = k / 24
            t2, t3 = t * t, t * t * t
            q = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 +
                       (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
            dense.append(q)
    polar = sorted(((math.atan2(q.y, q.x) % math.tau, q.length) for q in dense))
    table = []
    for s in range(samples):
        a = s / samples * math.tau
        # nearest-angle lookup with linear blend
        best = min(polar, key=lambda pr: min(abs(pr[0] - a), math.tau - abs(pr[0] - a)))
        table.append(best[1])
    # light smoothing of the table
    sm = [(table[i - 1] + 2 * table[i] + table[(i + 1) % samples]) / 4 for i in range(samples)]

    def fn(a):
        x = (a % math.tau) / math.tau * samples
        i = int(x)
        f = x - i
        return sm[i % samples] * (1 - f) + sm[(i + 1) % samples] * f
    return fn


def _frame(kind):
    if kind == "lay":
        return lambda u, v, w: Vector((u, v, w))
    return lambda u, v, w: Vector((w, u, v))


def valve(outline, infl, side=1, peak=(0.0, 0.3), power=0.6, sculpt=None, kind="stand",
          n_r=7, n_a=28, edge=0.012, warp=None, inner=True):
    """One valve with a thickness: an inner surface following the outer one, joined at the margin
    by a rim, so a gaping valve does not look like paper. inner=False: outer surface only (for
    closed shells; the two valves then meet at the margin)."""
    keep_inside = inner
    frame = _frame(kind)
    bm = bmesh.new()
    pu, pv = peak
    outer, inner = [], []
    for i in range(1, n_r + 1):
        t = i / n_r
        ro, ri = [], []
        for j in range(n_a):
            a = j / n_a * math.tau
            R = outline(a)
            u = (1 - t) * pu + t * R * math.cos(a)
            v = (1 - t) * pv + t * R * math.sin(a)
            w = infl * (1.0 - t ** 2) ** power
            if sculpt is not None:
                w += sculpt(u, v, t) * min(1.0, (1.0 - t) * 6 + 0.25)
            wi = max(w - edge * 1.5, 0.0)       # the inside follows the outside, a shell's thickness in
            w = max(w, edge if keep_inside else 0.0)
            wo = warp(u, v) if warp is not None else 0.0  # shared by both valves (zigzag margins)
            ro.append(bm.verts.new(frame(u, v, side * w + wo)))
            ri.append(bm.verts.new(frame(u, v, side * wi + wo)))
        outer.append(ro)
        inner.append(ri)
    w0 = warp(pu, pv) if warp is not None else 0.0
    c_o = bm.verts.new(frame(pu, pv, side * (infl + (sculpt(pu, pv, 0.0) if sculpt else 0.0)) + w0))
    c_i = bm.verts.new(frame(pu, pv, side * max(infl - edge * 1.5, 0.0) + w0))
    inner_set = set(v for r in inner for v in r) | {c_i}
    faces = []
    for j in range(n_a):
        jj = (j + 1) % n_a
        faces.append([c_o, outer[0][j], outer[0][jj]])
        faces.append([c_i, inner[0][jj], inner[0][j]])
    for i in range(n_r - 1):
        for j in range(n_a):
            jj = (j + 1) % n_a
            faces.append([outer[i][j], outer[i + 1][j], outer[i + 1][jj], outer[i][jj]])
            faces.append([inner[i][jj], inner[i + 1][jj], inner[i + 1][j], inner[i][j]])
    for j in range(n_a):  # rim joining outer and inner margin
        jj = (j + 1) % n_a
        faces.append([outer[-1][j], inner[-1][j], inner[-1][jj], outer[-1][jj]])
    if not keep_inside:  # a closed shell: drop the inside (never seen), keep only the outer surface
        faces = [f for f in faces if all(v not in inner_set for v in f)]
    for f in faces:
        bm.faces.new(f if side > 0 else list(reversed(f)))
    if not keep_inside:
        bmesh.ops.delete(bm, geom=list(inner_set), context="VERTS")
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def clam(mb, m, outline, infl, col, infl2=None, peak=(0.0, 0.3), power=0.6, sculpt=None,
         sculpt2=None, kind="stand", gape=0.0, hinge=None, n_r=7, n_a=28, warp=None, col2=None, inner=True):
    """Both valves. infl: the +side valve (+x when standing, upper when lying); infl2: the other.
    gape (radians) opens the +side valve about the hinge line through point hinge=(u, v) running
    along u (standing: along y at height v; lying: along x at y = v). col(p_local, n)."""
    inv = m.inverted()
    for side in (1, -1):
        bm = valve(outline, infl if side > 0 else (infl2 if infl2 is not None else infl), side, peak,
                   power, sculpt if side > 0 or sculpt2 is None else sculpt2, kind, n_r, n_a, warp=warp, inner=inner)
        if gape and side > 0 and hinge is not None:
            hu, hv = hinge
            if kind == "lay":
                r = Matrix.Translation((0, hv, 0)) @ Matrix.Rotation(-gape, 4, "X") @ Matrix.Translation((0, -hv, 0))
            else:
                r = Matrix.Translation((0, 0, hv)) @ Matrix.Rotation(gape, 4, "Y") @ Matrix.Translation((0, 0, -hv))
            nh.transform(bm, r)
        nh.transform(bm, m)
        c = col if side > 0 or col2 is None else col2
        mb.add(bm, (lambda co, n, inv=inv, c=c: c(inv @ co, n)))


def radial(u, v, centre, count):
    """0..1 radial rib wave around centre (u, v): `count` ribs per radian of fan angle."""
    ang = math.atan2(u - centre[0], -(v - centre[1]))
    return 0.5 + 0.5 * math.cos(ang * count)


def conc(u, v, centre, freq, phase=0.0):
    """0..1 concentric wave (growth lines, rugae) about centre."""
    return 0.5 + 0.5 * math.cos(math.hypot(u - centre[0], v - centre[1]) * freq + phase)


def dist(u, v, centre):
    return math.hypot(u - centre[0], v - centre[1])


def siphons(mb, base, direction, length, r, col, tip_col=None, twin=True, gap=None, sides=10, fringe=True):
    """A pair of fused siphon tubes (or one) from base along direction, tips darker and fringed."""
    d = Vector(direction).normalized()
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-3:
        side = Vector((1, 0, 0))
    side.normalize()
    gap = r * 0.9 if gap is None else gap
    tips = []
    for k in ((-1, 1) if twin else (0,)):
        b = Vector(base) + side * k * gap * 0.5
        e = b + d * length * (1.0 if k <= 0 else 0.85)
        mid = b.lerp(e, 0.5) + side * k * r * 0.2
        mb.add(nh.tube([b, mid, e], [r, r * 0.95, r * 0.85], sides=sides), col)
        tips.append((e, r * 0.85))
    tc = tip_col or tuple(c * 0.6 for c in col)
    for e, rr in tips:
        mb.add(nh.ellipsoid(tuple(e), (rr * 1.05, rr * 1.05, rr * 1.05), subdivisions=2,
                            deform=lambda n: 1.0 - 0.6 * max(0.0, n.dot(d)) ** 3), tc)
        if fringe:
            for q in range(8):
                a = q / 8 * math.tau
                o = (side * math.cos(a) + d.cross(side) * math.sin(a)) * rr
                mb.add(nh.tube([e + o, e + o * 1.25 + d * rr * 0.7], [rr * 0.18, 0.0], sides=4), tc)


def byssus(mb, root, rnd, n=7, reach=0.2, spread=0.12, col=(0.55, 0.45, 0.25), z=0.02):
    root = Vector(root)
    for _ in range(n):
        a = rnd.uniform(0, math.tau)
        tip = Vector((root.x + math.cos(a) * rnd.uniform(0.3, 1) * spread,
                      root.y + math.sin(a) * rnd.uniform(0.3, 1) * spread - reach * 0.3, z))
        mid = root.lerp(tip, 0.5) + Vector((0, 0, 0.02))
        mb.add(nh.tube([root, mid, tip], [0.007, 0.005, 0.003], sides=4), col)


def mantle_edge(mb, pts, r, col, tentacles=0, tcol=None, eye_col=None, every=0):
    """A soft frilly mantle lip along a polyline of points (between gaping valves)."""
    P = [Vector(p) for p in pts]
    mb.add(nh.tube(P, [r] * len(P), sides=6), col)
    for i, p in enumerate(P):
        if eye_col is not None and every and i % every == 0:
            mb.add(nh.ellipsoid(tuple(p + Vector((0, 0, r * 0.9))), (r * 0.55,) * 3, subdivisions=1), eye_col)


def rock(mb, centre, radii, col, dark, seed=1, sub=3):
    sv = Vector((seed * 1.3, seed * 0.7, seed * 0.2))

    def deform(n):
        return 1.0 + 0.18 * noise.noise(n * 1.7 + sv) + 0.06 * noise.noise(n * 5 + sv)
    bm = nh.ellipsoid(centre, radii, subdivisions=sub, deform=deform)
    for v in bm.verts:
        if v.co.z < 0:
            v.co.z = 0.0
    mb.add(bm, lambda co, n: nh.lerp(col, dark, 0.5 + 0.5 * noise.noise(co * 7 + sv)))


def gravel(mb, radius, colors, rnd, n=40, size=(0.03, 0.07), area=None):
    """Scattered pebbles on a patch."""
    for _ in range(n):
        a = rnd.uniform(0, math.tau)
        r = radius * math.sqrt(rnd.random()) * 0.92
        s = rnd.uniform(*size)
        c = colors[rnd.randrange(len(colors))]
        mb.add(nh.ellipsoid((r * math.cos(a), r * math.sin(a), 0.015),
                            (s, s * rnd.uniform(0.6, 1.0), s * 0.5), subdivisions=1), c)


def finish_buried(mb, name, roughness=0.6, floor=0.012):
    """Like finish_fixed, for shells sunk into the sediment: everything below the sea floor is
    flattened to just under the mud's surface (hidden), so the model's pivot stays on the floor."""
    obj = mb.to_object(name, roughness=roughness)
    for v in obj.data.vertices:
        if v.co.z < 0.0:
            v.co.z = floor * 0.5
    nh.ground_to_zero(obj)
    vs = obj.data.vertices
    xs, ys = [v.co.x for v in vs], [v.co.y for v in vs]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    for v in vs:
        v.co.x -= cx
        v.co.y -= cy
    return obj


def sand(mb, radius, colors=((0.70, 0.64, 0.50), (0.80, 0.74, 0.60)), seed=5):
    kit.mud(mb, radius, colors, seed=seed)
