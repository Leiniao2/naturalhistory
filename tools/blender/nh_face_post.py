"""
Mammal face pass applied to a finished model (any builder), for species scripts.

    import nh_face_post as fp
    fp.hook(FACE)          # before calling the builder's main()/run()

hook() wraps nh_model.run so the object returned by the builder's build() goes through
apply(obj, FACE) before export. Builders are not changed; a species that doesn't call hook()
is untouched. All coordinates are model space after the build (x right, -y forward, z up);
every feature given for +x is mirrored to -x.

FACE keys (all optional):
  drop      [(centre, radius)]  delete detached shells lying wholly inside (old bead eyes, ball
                                noses, disc ears); mirrored.
  sculpt    [(centre, radii, d[, axis])]  push the skin inside an ellipsoid by d (+ out, - in)
                                along the vertex normal or along axis (for the +x copy); smooth
                                falloff. Shapes the brow, cheeks, nasal notch, jowls.
  res       [(centre, radius)]  extra subdivision sites (eyes, nostrils and the lip line are
                                added automatically); `res_times` (default 1).
  eye       dict(at, out, r, sink=0.45, lid=0.2, brow=0.0, iris, skin, rim=0, mirror=True)
                                at: a point near the skin where the eye sits; out: outward cast
                                direction (+x side). Carves the orbit and sets the eyeball
                                (iris, pupil, catchlight) with an upper and lower lid.
  nostrils  dict(at, out, r, depth=0.7, shape=(sx, sy, sz) of r)  carved pit + dark lining.
  lip       dict(path=[(y, z)], depth, width, x_min=0, col)  mouth-line groove + dark line.
  paint     [(centre, radii, colour[, strength])]  blends colour into the skin (nose pad,
                                face mask, muzzle); mirrored.
  ears      [dict(base, up, open, length, width, cup=0.5, shape="round", inner, coat)]
                                crisp cupped ear shells; `open` is the opening direction (+x).
  whiskers  [dict(at, n, length, r, col, out, fan, droop)]  fine whisker tubes from the muzzle.
  probe     True: print the shells near the head (for measuring) and do nothing else.
"""

import math

import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import nh_model as nh


def _mir(p):
    p = Vector(p)
    return [p] if abs(p.x) < 1e-6 else [p, Vector((-p.x, p.y, p.z))]


def _islands(bm):
    seen, out = set(), []
    for v0 in bm.verts:
        if v0 in seen:
            continue
        stack, isl = [v0], []
        seen.add(v0)
        while stack:
            v = stack.pop()
            isl.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        out.append(isl)
    return out


def _col_layer(bm):
    lay = bm.loops.layers.color.get("Col")
    if lay is None:
        lay = bm.loops.layers.float_color.get("Col")
    return lay


class _Skin:
    """Membership of the main skin shell, kept in an int vertex layer (survives subdivision:
    new vertices interpolate the flag)."""

    def __init__(self, bm):
        self.lay = bm.verts.layers.int.get("fp_skin") or bm.verts.layers.int.new("fp_skin")
        big = max(_islands(bm), key=len)
        for v in bm.verts:
            v[self.lay] = 0
        for v in big:
            v[self.lay] = 1

    def __contains__(self, v):
        return v[self.lay] > 0

    def add(self, v):
        v[self.lay] = 1


def _skin(bm):
    return _Skin(bm)


def _append(bm, col, src, colour):
    """Append the bmesh src into bm with one colour (or fn(co, n))."""
    src.normal_update()
    fn = colour if callable(colour) else (lambda co, n, c=colour: c)
    vmap = {v: bm.verts.new(v.co) for v in src.verts}
    for f in src.faces:
        try:
            nf = bm.faces.new([vmap[v] for v in f.verts])
        except ValueError:
            continue
        nf.smooth = True
        for loop, sl in zip(nf.loops, f.loops):
            c = fn(sl.vert.co, sl.vert.normal)
            loop[col] = (c[0], c[1], c[2], 1.0)
    src.free()


def _hit(tree, at, out):
    out = Vector(out).normalized()
    loc, n, _i, _d = tree.ray_cast(Vector(at) + out * 1.0, -out)
    if loc is None:
        loc, n, _i, _d = tree.find_nearest(Vector(at))
    return loc, n


def _frame(n, up=Vector((0, 0, 1))):
    a = n.cross(up)
    a = a.normalized() if a.length > 1e-6 else Vector((1, 0, 0))
    u2 = a.cross(n).normalized()
    return a, (u2 if u2.dot(up) >= 0 else -u2)


def _lid_cap(at, n, side, rad, cut):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    gone = [v for v in bm.verts if v.co.normalized().dot(side) < cut or v.co.normalized().dot(n) < -0.1]
    bmesh.ops.delete(bm, geom=gone, context="VERTS")
    for v in bm.verts:
        v.co = Vector(at) + v.co.normalized() * rad
    return bm


def _seg_dist(q, pts):
    best = 1e9
    for a, b in zip(pts, pts[1:]):
        ab = b - a
        t = max(0.0, min(1.0, (q - a).dot(ab) / max(ab.length_squared, 1e-12)))
        best = min(best, (q - (a + ab * t)).length)
    return best


def _subdivide(bm, skin, sites, times):
    for _ in range(times):
        def near(co):
            return any((co - c).length < r for c, r in sites)
        edges = [e for e in bm.edges if e.verts[0] in skin and e.verts[1] in skin
                 and near(e.verts[0].co) and near(e.verts[1].co)]
        if not edges:
            break
        res = bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True, smooth=0.0)
        for g in res["geom_inner"] + res["geom_split"]:
            if isinstance(g, bmesh.types.BMVert):
                skin.add(g)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    hv = [v for v in bm.verts if v in skin and any((v.co - c).length < r for c, r in sites)]
    for _ in range(3):
        bmesh.ops.smooth_vert(bm, verts=hv, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()


def probe(bm):
    col = _col_layer(bm)
    isl = _islands(bm)
    ys = [v.co.y for v in bm.verts]
    y0, y1 = min(ys), max(ys)
    print("PROBE y range", round(y0, 4), round(y1, 4), "z max", round(max(v.co.z for v in bm.verts), 4))
    for i in sorted(isl, key=len, reverse=True)[:40]:
        lo = Vector([min(v.co[k] for v in i) for k in range(3)])
        hi = Vector([max(v.co[k] for v in i) for k in range(3)])
        if lo.y > y0 + (y1 - y0) * 0.35 and len(i) < 200:
            continue
        c = [0, 0, 0]
        n = 0
        for v in i:
            for l in v.link_loops[:1]:
                for k in range(3):
                    c[k] += l[col][k]
                n += 1
        c = tuple(round(x / max(n, 1), 2) for x in c)
        print("PROBE isl", len(i), "lo", tuple(round(x, 4) for x in lo), "hi", tuple(round(x, 4) for x in hi), "col", c)
    # head cross-sections of the biggest shell
    big = max(isl, key=len)
    for f in (0.0, 0.02, 0.05, 0.08, 0.12, 0.16, 0.2, 0.25):
        y = y0 + (y1 - y0) * f
        sl = [v.co for v in big if abs(v.co.y - y) < (y1 - y0) * 0.008]
        if sl:
            print("PROBE slice y", round(y, 4), "x", round(max(abs(p.x) for p in sl), 4),
                  "z", round(min(p.z for p in sl), 4), round(max(p.z for p in sl), 4))


def apply(obj, F):
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.normal_update()
    if F.get("probe"):
        probe(bm)
        bm.free()
        return obj
    col = _col_layer(bm)

    # 1. drop old shells
    for c0, rad in F.get("drop", []):
        for c in _mir(c0):
            for isl in _islands(bm):
                if all((v.co - c).length < rad for v in isl):
                    bmesh.ops.delete(bm, geom=isl, context="VERTS")
    skin = _skin(bm)
    tree = BVHTree.FromBMesh(bm)

    eyeF = F.get("eye")
    eyes = []
    if eyeF:
        for c in _mir(eyeF["at"]) if eyeF.get("mirror", True) else [Vector(eyeF["at"])]:
            o = Vector(eyeF["out"])
            if c.x < 0:
                o.x = -o.x
            p, n = _hit(tree, c, o)
            n = (n.normalized() + o.normalized()).normalized()
            eyes.append((p, n))
    nosF = F.get("nostrils")
    nos = []
    if nosF:
        for c in _mir(nosF["at"]):
            o = Vector(nosF["out"])
            if c.x < 0:
                o.x = -o.x
            p, n = _hit(tree, c, o)
            nos.append((p, (n.normalized() + o.normalized()).normalized()))
    lipF = F.get("lip")

    # 2. more geometry where the face is carved
    sites = [(Vector(c), r) for c0, r in F.get("res", []) for c in _mir(c0)]
    if eyeF:
        sites += [(p, eyeF["r"] * 2.8) for p, _n in eyes]
    if nosF:
        sites += [(p, nosF["r"] * 3.0) for p, _n in nos]
    if F.get("res_times", 1) and sites:
        _subdivide(bm, skin, sites, F.get("res_times", 1))
    if lipF and lipF.get("res", True):
        pts = [Vector(p) for p in lipF["path"]]
        w = lipF["width"] * 3
        for _ in range(F.get("res_times", 1)):
            edges = [e for e in bm.edges if e.verts[0] in skin and e.verts[1] in skin and all(
                abs(v.co.x) >= lipF.get("x_min", 0) * 0.8 and _seg_dist(Vector((v.co.y, v.co.z)), pts) < w
                for v in e.verts)]
            if edges:
                res = bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True, smooth=0.0)
                for g in res["geom_inner"] + res["geom_split"]:
                    if isinstance(g, bmesh.types.BMVert):
                        skin.add(g)
                bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bm.normal_update()
    sv = [v for v in bm.verts if v in skin]

    # 3. sculpt (fused shape changes)
    for it in F.get("sculpt", []):
        c0, r, d = it[0], it[1], it[2]
        axis = it[3] if len(it) > 3 else None
        bm.normal_update()
        for c in _mir(c0):
            ax = None
            if axis is not None:
                ax = Vector(axis)
                if c.x < 0:
                    ax.x = -ax.x
                ax.normalize()
            R = max(r) * 1.01
            moves = []
            for v in sv:
                q = v.co - c
                if abs(q.x) > R or abs(q.y) > R or abs(q.z) > R:
                    continue
                t = (q.x / r[0]) ** 2 + (q.y / r[1]) ** 2 + (q.z / r[2]) ** 2
                if t < 1.0:
                    moves.append((v, (ax if ax is not None else v.normal.copy()) * d * (1.0 - t) ** 2))
            for v, m in moves:
                v.co += m
    bm.normal_update()

    # brows: fused bumps over the eyes
    if eyeF and eyeF.get("brow", 0) > 0:
        r = eyeF["r"]
        for p, n in eyes:
            a, u2 = _frame(n)
            c = p + u2 * r * 1.25 - n * r * 0.2
            moves = []
            for v in sv:
                q = v.co - c
                if q.length > r * 2.2:
                    continue
                qa, qu = q.dot(a), q.dot(u2)
                t = (qa / (r * 1.9)) ** 2 + (qu / (r * 0.9)) ** 2 + (q.dot(n) / (r * 1.6)) ** 2
                if t < 1:
                    moves.append((v, v.normal * eyeF["brow"] * r * (1 - t) ** 2))
            for v, m in moves:
                v.co += m
        bm.normal_update()

    # 4. carve orbits, nostrils, the mouth line
    if eyeF:
        r = eyeF["r"]
        for p, n in eyes:
            rad, depth = r * eyeF.get("orbit", 1.45), r * eyeF.get("sink", 0.45)
            for v in sv:
                d = (v.co - p).length
                if d < rad:
                    v.co -= n * depth * (1 - (d / rad) ** 3) ** 1.5   # a bowl, not a dimple
    if nosF:
        rn = nosF["r"]
        for p, n in nos:
            rad = rn * 1.5
            for v in sv:
                d = (v.co - p).length
                if d < rad:
                    v.co -= n * rn * nosF.get("depth", 0.7) * (1 - (d / rad) ** 2) ** 2
    bm.normal_update()
    lipv = {}
    if lipF:
        pts = [Vector(p) for p in lipF["path"]]
        w = lipF["width"]
        xm = lipF.get("x_min", 0.0)
        for v in sv:
            if abs(v.co.x) < xm:
                continue
            dd = _seg_dist(Vector((v.co.y, v.co.z)), pts)
            if dd < w * 2.5:
                k = math.exp(-(dd / w) ** 2)
                v.co -= v.normal * lipF["depth"] * k
                lipv[v] = k
    bm.normal_update()

    # 5. paint
    paints = []
    for it in F.get("paint", []):
        c0, r, colr = it[0], it[1], it[2]
        st = it[3] if len(it) > 3 else 1.0
        for c in _mir(c0):
            paints.append((c, Vector(r), colr, st))
    eyeskin = []
    if eyeF and eyeF.get("ring"):
        eyeskin = [(p, eyeF["r"] * eyeF.get("ring_r", 2.4), eyeF["ring"]) for p, _n in eyes]
    for v in sv:
        ws = []
        for c, r, colr, st in paints:
            q = v.co - c
            t = (q.x / r.x) ** 2 + (q.y / r.y) ** 2 + (q.z / r.z) ** 2
            if t < 1:
                ws.append((colr, st * nh.smoothstep(1.0, 0.55, t)))
        for p, rr, colr in eyeskin:
            d = (v.co - p).length
            if d < rr:
                ws.append((colr, nh.smoothstep(rr, rr * 0.8, d)))
        if v in lipv:
            ws.append((lipF.get("col", (0.08, 0.06, 0.05)), min(1.0, lipv[v] * 1.2)))
        if not ws:
            continue
        for l in v.link_loops:
            c = list(l[col])
            for colr, k in ws:
                for i in range(3):
                    c[i] = c[i] * (1 - k) + colr[i] * k
            l[col] = c

    # 6. crisp parts: eyes and lids, nostril linings, ears
    if eyeF:
        r = eyeF["r"]
        skinc = eyeF.get("skin", (0.3, 0.25, 0.2))
        iris = eyeF.get("iris", (0.08, 0.05, 0.04))
        fwd = Vector((0, -1, 0))
        for p, n in eyes:
            # eyeball front `bulge` eye radii proud of the uncarved skin (the orbit is carved round it)
            at = p - n * r * (0.9 - eyeF.get("bulge", 0.1))
            a, u2 = _frame(n)
            rot = Matrix((a, n, u2)).transposed()
            _append(bm, col, nh.ellipsoid(tuple(at - n * r * 0.35), (r * 1.3, r * 0.4, r * 1.15), subdivisions=2,
                                          rotation=rot), tuple(x * 0.45 for x in skinc))
            _append(bm, col, nh.ellipsoid(tuple(at), (r, r * 0.9, r), subdivisions=3, rotation=rot), iris)
            pr = eyeF.get("pupil", 0.42)
            _append(bm, col, nh.ellipsoid(tuple(at + n * r * 0.62), (r * pr, r * 0.3, r * pr), subdivisions=2,
                                          rotation=rot), (0.01, 0.01, 0.01))
            _append(bm, col, nh.ellipsoid(tuple(at + (n * 0.85 + u2 * 0.4 + fwd * 0.15).normalized() * r * 0.92),
                                          (r * 0.15,) * 3, subdivisions=1), (0.95, 0.95, 0.92))
            lidc = eyeF.get("lid_col", tuple(x * 0.85 for x in (eyeF.get("ring") or skinc)))
            _append(bm, col, _lid_cap(at, n, u2, r * 1.08, eyeF.get("upper", 0.3)), lidc)
            if eyeF.get("lid", 0.2) > 0:
                _append(bm, col, _lid_cap(at, n, -u2, r * 1.06, 1.0 - eyeF.get("lid", 0.2) * 1.6), lidc)
    if nosF:
        rn = nosF["r"]
        sh = nosF.get("shape", (0.6, 0.6, 0.8))
        for p, n in nos:
            a, u2 = _frame(n)
            rot = None if nosF.get("world") else Matrix((a, n, u2)).transposed()   # world: shape in x, y, z
            _append(bm, col, nh.ellipsoid(tuple(p - n * rn * 0.55), (rn * sh[0], rn * sh[1], rn * sh[2]),
                                          subdivisions=2, rotation=rot), nosF.get("col", (0.03, 0.02, 0.02)))
    for W in F.get("whiskers", []):
        _whiskers(bm, col, W)
    for E in F.get("ears", []):
        for sx in (1, -1):
            _ear(bm, col, E, sx)
    bm.normal_update()
    for f in bm.faces:
        f.smooth = True
    bm.verts.layers.int.remove(skin.lay)
    bm.to_mesh(me)
    bm.free()
    me.update()
    return obj


def _ear(bm, col, E, sx):
    """A crisp cupped ear shell (like nh_pal_quad.cup_ear) in model space."""
    def m(v):
        v = Vector(v)
        return Vector((v.x * sx, v.y, v.z))
    base, u, t = m(E["base"]), m(E["up"]).normalized(), m(E["open"])
    t = (t - u * t.dot(u)).normalized()
    wa = u.cross(t).normalized()
    Lh = E["length"] * 0.5
    W = E["width"]
    T = W * E.get("thick", 0.14)
    cup = E.get("cup", 0.5)
    shape = E.get("shape", "round")
    src = bmesh.new()
    bmesh.ops.create_icosphere(src, subdivisions=3, radius=1.0)
    for v in src.verts:
        nx, ny, nz = v.co.normalized()
        s01 = (nz + 1) * 0.5
        if shape == "point":
            wf = 1.25 * (1.0 - 0.8 * s01 ** 1.3)
        elif shape == "primate":
            wf = 1.0 + 0.15 * (1 - s01)
        else:
            wf = 1.0
        X = nx * W * wf
        U = nz * Lh
        Tt = ny * T + cup * W * (nx * wf) ** 2 * (0.6 + 0.4 * s01)
        v.co = base + u * (Lh * 0.72 + U) + wa * X + t * Tt
    coat = E.get("coat", (0.4, 0.33, 0.27))
    inner = E.get("inner", nh.lerp(coat, (0.78, 0.55, 0.50), 0.45))
    _append(bm, col, src, lambda co, n: inner if n.dot(t) > 0.3 else coat)


def _whiskers(bm, col, W):
    """Fine whiskers from a muzzle pad: W = dict(at, n=count, length, r, col, out, droop)."""
    for sx in (1, -1):
        at = Vector(W["at"])
        at.x *= sx
        for i in range(W.get("n", 5)):
            t = i / max(W.get("n", 5) - 1, 1) - 0.5
            d = Vector((sx * W.get("out", 1.0), 0.55, W.get("rise", 0.15) + t * W.get("fan", 0.9))).normalized()
            L = W["length"] * (1 - 0.3 * abs(t))
            p0 = at + Vector((0, t * W.get("row", 0.0), t * W.get("row", 0.0)))
            mid = p0 + d * L * 0.5 + Vector((0, 0, -W.get("droop", 0.1) * L * 0.2))
            end = p0 + d * L + Vector((0, 0, -W.get("droop", 0.1) * L))
            _append(bm, col, nh.tube([tuple(p0), tuple(mid), tuple(end)], [W["r"], W["r"] * 0.6, W["r"] * 0.2], sides=4),
                    W.get("col", (0.85, 0.82, 0.75)))


def hook(F):
    """Wrap nh_model.run so the builder's object gets apply(obj, F) before export."""
    orig = nh.run

    def run(build, name, **kw):
        return orig(lambda: apply(build(), F), name, **kw)
    nh.run = run
