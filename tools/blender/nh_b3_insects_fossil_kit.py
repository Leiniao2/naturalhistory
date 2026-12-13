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


def wing(root, span, chord_fn, colour, lead_fn=None, nu=18, nv=6, th=0.005, lift=0.02, sx=1, clear=False,
         venation=None, seed=1, vein_col=None, vein_w=None, opaque=None, max_cross=None):
    """Flat wing along +X (sx=-1 mirrors it to the left). chord_fn(u) is the width at u, lead_fn(u)
    the leading edge's y offset from root (default 0). Returns a bmesh with its own Col layer.

    clear: a see-through membrane (nh_model.WING_ALPHA), for membranous wings (not tegmina).
    venation: a nh_venation preset name or dict of its keywords: an irregular vein network (forking
    veins, uneven crossveins, small cells in wide fields; seed varies it) drawn as fine ribbons
    standing proud of both faces, in vein_col (default: a darkened membrane colour), half width
    vein_w (default 0.0024 x span). opaque(u, v) > 0 marks pigmented patches (bands, spots, a
    stigma) that stay solid on a clear membrane, with smooth edges (see membrane())."""
    def pos(u, v):
        c = max(chord_fn(u), 1e-4)
        lead = root[1] + (lead_fn(u) if lead_fn else 0.0)
        return Vector((root[0] + span * u, lead + c * v, root[2] + lift * span * u * u))

    if clear or venation is not None or opaque is not None:
        bm = membrane(pos, nu, nv, colour, th, clear=clear, opaque=opaque)
        if venation is not None:
            bm = add_veins(bm, pos, venation, seed, vein_col or _vein_default(colour), vein_w or 0.0024 * span, th,
                           max_cross=max_cross, pale=None if clear else _darkish(vein_col or _vein_default(colour)))
        if sx < 0:
            mirror_x(bm)
        return bm
    bm = bmesh.new()
    col = bm.loops.layers.color.new("Col")
    grid = []
    for i in range(nu + 1):
        u = i / nu
        grid.append([bm.verts.new(pos(u, j / nv) * Vector((sx, 1, 1))) for j in range(nv + 1)])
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


# ---------------------------------------------------------------- membranes and veins
# Shared by wing() and nh_car_palaeodicty.wing_grid: a membrane sheet over a wing's (u, v) frame
# (pos(u, v) -> point, u root -> tip, v leading -> trailing edge), see-through where clear, with
# pigmented patches cut out along smooth contours, and an nh_venation vein network over it.

def _vein_default(colour):
    c = colour(0.5, 0.5)
    return tuple(x * 0.35 for x in c)


def _darkish(vein_col):
    """The fine veins' colour on an opaque (leathery) wing: a little lighter than the main ones,
    not the grey used over a clear membrane."""
    return tuple(min(1.0, c * 1.3) for c in vein_col)


def mirror_x(bm):
    for v in bm.verts:
        v.co.x = -v.co.x
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return bm


SUB = 2  # membrane(): how finely the cells a solid patch's outline crosses are split


def membrane(pos, nu, nv, colour, th, clear=True, opaque=None):
    """A two-sided membrane sheet (top and bottom faces th apart, rimmed) on an nu x nv grid of the
    wing's (u, v) frame, coloured colour(u, v). clear: its vertex alpha is nh_model.WING_ALPHA
    (the map shader draws it see-through). opaque(u, v) -> float: where > 0 the membrane stays
    solid (alpha 1): each grid cell the contour crosses is subdivided SUB x SUB and split along
    it (marching squares), so a band or spot gets a smooth outline without a finer grid
    everywhere. Returns a bmesh with a Col layer."""
    bm = bmesh.new()
    col = bm.loops.layers.color.new("Col")
    up = Vector((0, 0, th / 2))
    A = nh.WING_ALPHA if clear else 1.0
    cache = {}
    bottom = {}

    def vert(u, v):
        key = (round(u, 5), round(v, 5))
        if key not in cache:
            p = pos(u, v)
            t, b = bm.verts.new(p + up), bm.verts.new(p - up)
            cache[key] = (t, b)
            bottom[t] = b
            uvs[t] = uvs[b] = (u, v)
        return cache[key]

    uvs = {}
    faces = []  # (list of cache entries, alpha)
    if opaque is None:
        for i in range(nu):
            for j in range(nv):
                faces.append(([vert(a / nu, b / nv) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], A))
    else:
        val = {}

        def at(u, v):
            key = (round(u, 5), round(v, 5))
            if key not in val:
                val[key] = opaque(u, v)
            return val[key]

        def cell(u0, v0, du, dv, refine):
            cs = [(u0, v0), (u0 + du, v0), (u0 + du, v0 + dv), (u0, v0 + dv)]
            vv = [at(*c) for c in cs]
            ins = [x > 0 for x in vv]
            if all(ins) or not any(ins):
                faces.append(([vert(*c) for c in cs], 1.0 if ins[0] else A))
                return
            if refine:  # the contour crosses this cell: split it finer first, for a smoother outline
                for a in range(SUB):
                    for b in range(SUB):
                        cell(u0 + du * a / SUB, v0 + dv * b / SUB, du / SUB, dv / SUB, False)
                return
            for want, alpha in ((True, 1.0), (False, A)):
                poly = []
                for k in range(4):
                    (ua, va), (ub, vb) = cs[k], cs[(k + 1) % 4]
                    if ins[k] == want:
                        poly.append(vert(ua, va))
                    if ins[k] != ins[(k + 1) % 4]:
                        t = min(0.97, max(0.03, vv[k] / (vv[k] - vv[(k + 1) % 4])))
                        poly.append(vert(ua + (ub - ua) * t, va + (vb - va) * t))
                if len(poly) >= 3:
                    faces.append((poly, alpha))

        for i in range(nu):
            for j in range(nv):
                cell(i / nu, j / nv, 1 / nu, 1 / nv, True)
    for poly, alpha in faces:
        for side in (0, 1):
            vs = [e[side] for e in poly]
            if side:
                vs = vs[::-1]
            try:
                f = bm.faces.new(vs)
            except ValueError:
                continue
            for l in f.loops:
                c = colour(*uvs[l.vert])
                l[col] = (c[0], c[1], c[2], alpha)
    # rims round the outline
    tops = set(bottom)
    for e in [e for e in bm.edges if e.is_boundary and all(v in tops for v in e.verts)]:
        f0 = e.link_faces[0]
        a, b = e.verts
        # keep the rim's winding opposite to the top face's use of the edge
        la = next(l for l in f0.loops if l.vert is a)
        if la.link_loop_next.vert is not b:
            a, b = b, a
        try:
            f = bm.faces.new([b, a, bottom[a], bottom[b]])
        except ValueError:
            continue
        alpha = f0.loops[0][col][3]
        for l in f.loops:
            c = f0.loops[0][col]
            l[col] = (c[0], c[1], c[2], alpha)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def outline_frame(outline):
    """A wing (u, v) frame over a folded wing lying along the body, given its outline (a closed
    list of (x, y, z), x >= 0): u from the outline's front (least y) to its back, v from the outer
    edge (the costa of a folded wing, v 0) in to the inner edge (v 1); z from a plane fitted
    through the outline. Returns pos(u, v) -> Vector, for add_veins / veins_over."""
    pts = [Vector(p) for p in outline]
    y0, y1 = min(p.y for p in pts), max(p.y for p in pts)
    # least-squares plane z = a + b x + c y
    n = len(pts)
    sx, sy, sz = sum(p.x for p in pts), sum(p.y for p in pts), sum(p.z for p in pts)
    sxx, syy, sxy = sum(p.x * p.x for p in pts), sum(p.y * p.y for p in pts), sum(p.x * p.y for p in pts)
    sxz, syz = sum(p.x * p.z for p in pts), sum(p.y * p.z for p in pts)
    from mathutils import Matrix
    m = Matrix(((n, sx, sy), (sx, sxx, sxy), (sy, sxy, syy)))
    try:
        a, b, c = m.inverted() @ Vector((sz, sxz, syz))
    except ValueError:
        a, b, c = sz / n, 0.0, 0.0

    def span_at(y):
        xs = []
        for i in range(n):
            p, q = pts[i], pts[(i + 1) % n]
            if (p.y - y) * (q.y - y) <= 0 and p.y != q.y:
                xs.append(p.x + (q.x - p.x) * (y - p.y) / (q.y - p.y))
        return (min(xs), max(xs)) if len(xs) >= 2 else (0.0, 0.0)

    def pos(u, v):
        y = y0 + (y1 - y0) * min(0.995, max(0.005, u))
        xi, xo = span_at(y)
        x = xo + (xi - xo) * v
        return Vector((x, y, a + b * x + c * y))
    return pos


def veins_over(mb, pos, venation, seed, vein_col, vein_w, th, mirror=False, max_cross=None):
    """Adds an nh_venation vein network in pos's (u, v) frame to mb as raised ribbons th thick
    (thicker than the wing panel under them, so they stand proud of both faces); mirror: x -> -x
    (the left wing)."""
    bm = bmesh.new()
    bm.loops.layers.color.new("Col")
    bm = add_veins(bm, pos, venation, seed, vein_col, vein_w, th / 1.7, max_cross=max_cross, pale=_darkish(vein_col))
    if mirror:
        mirror_x(bm)
    mb.add(bm, None, smooth=False)


def vein_ribbon(pts, w0, w1, th):
    """A tapered flat strip along a 3D polyline lying in a wing (top and bottom sheets th apart, no
    side walls: cheap)."""
    bm = bmesh.new()
    pts = [Vector(p) for p in pts]
    rows = []
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        d = Vector((d.x, d.y, 0.0))
        d = d.normalized() if d.length > 1e-9 else Vector((1, 0, 0))
        n = Vector((-d.y, d.x, 0.0))
        w = w0 + (w1 - w0) * i / max(len(pts) - 1, 1)
        rows.append([bm.verts.new(p + n * w * s + Vector((0, 0, z))) for s in (1, -1) for z in (th / 2, -th / 2)])
    for (lt, lb, rt, rb), (lt2, lb2, rt2, rb2) in zip(rows, rows[1:]):
        bm.faces.new([lt, rt, rt2, lt2])
        bm.faces.new([lb, lb2, rb2, rb])
    return bm


def add_veins(bm, pos, venation, seed, vein_col, vein_w, th, max_cross=None, pale=None):
    """bm (a membrane, Col layer kept) plus an nh_venation network laid out in pos's (u, v) frame:
    main veins vein_col, the finer branches, intercalaries and crossveins thinner and greyer
    (toward `pale`, default a grey of vein_col). venation: a preset name, or a dict of keywords,
    which may name a "preset" for the defaults. Long veins are thinned to every sixth sample
    (shorter ones every third), crossveins drawn straight.
    Returns a new bmesh (bm is consumed)."""
    import nh_venation
    kw = {"preset": venation} if isinstance(venation, str) else dict(venation)
    if "preset" in kw:  # nh_venation lets a preset override the keywords: apply them on top here
        kw = dict(nh_venation.PRESETS[kw.pop("preset")], **kw)
    if max_cross is not None:
        kw["max_cross"] = max_cross
    pale = pale or nh.lerp(vein_col, (0.42, 0.42, 0.40), 0.45)
    out = nh.MeshBuilder()
    out.add(bm, None, smooth=False)
    for pts, w in nh_venation.veins(pos, seed=seed, **kw):
        if len(pts) > 6:
            k = 6 if len(pts) > 30 else 3
            pts = pts[::k] + ([pts[-1]] if (len(pts) - 1) % k else [])
        elif len(pts) == 3 and w < 0.4:  # a crossvein: straight is enough (2 rows, not 3)
            pts = [pts[0], pts[2]]
        width = vein_w * (0.3 + 0.7 * min(w, 1.25))
        c = nh.lerp(pale, vein_col, min(1.0, max(0.0, (w - 0.3) / 0.5)))
        out.add(vein_ribbon([pos(u, v) for u, v in pts], width, width * 0.75, th * 1.7), c, smooth=False)
    return out.bm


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
    larger, with a dark stigma). p: dict of the keys used below; for see-through wings with real
    veins: clear=True, fore_ven / hind_ven (nh_venation presets or keyword dicts, e.g. "sparse"),
    vein (colour), vein_w (half width), and the forewing's stigma stays solid. Or a vein plan laid
    by hand for either pair (fore_laid / hind_laid: apis_mellifera.build_wing's keywords, with its
    outline and lines; the wing then takes the pair's length and sweep from fore / hind)."""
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
        kw = {}
        if p.get("clear"):
            kw = dict(clear=True, vein_col=p.get("vein", (0.18, 0.13, 0.08)), th=0.0035)
        fkw = dict(kw, venation=p.get("fore_ven"), seed=1 + 2 * (s > 0), vein_w=p.get("vein_w", 0.0024) * fw[0] / 0.6)
        hkw = dict(kw, venation=p.get("hind_ven"), seed=2 + 2 * (s > 0), vein_w=p.get("vein_w", 0.0024) * 0.8 * hw[0] / 0.6)
        if p.get("clear"):
            fkw["opaque"] = lambda u, v: gauss(u, v, 0.62, 0.05, 0.07, 0.12) - 0.4  # the pigmented stigma
        for key, w, root, col, wkw in (("fore_laid", fw, (th_r * 0.6, ty - th_r * 0.55, th_r * 0.6), p["fore_col"], fkw),
                                       ("hind_laid", hw, (th_r * 0.6, ty + th_r * 0.35, th_r * 0.5), p["hind_col"], hkw)):
            if p.get(key):  # the species' own vein plan laid by hand (apis_mellifera.build_wing): outline, lines, ...
                import apis_mellifera as bee
                laid = dict(p[key])
                parts = bee.build_wing(w[0], laid.pop("outline"), laid.pop("lines"), wkw["seed"], **laid)
                bee.place(parts, mb, s < 0, (root[0], root[1] + w[1] * 0.15, root[2]),
                          math.degrees(math.atan2(w[2], w[0])), 2.0)
                continue
            mb.add(wing(root, w[0], round_chord(w[1] * 0.3, w[1], 0.5, 0.35), col, lead_fn=lambda u, w=w: w[2] * u,
                        nu=16 if key == "fore_laid" else 14, nv=5 if key == "fore_laid" else 4, sx=s, **wkw),
                   smooth=False)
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
