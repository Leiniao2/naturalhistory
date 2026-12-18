"""
Shared insect kit for the batch-3 living insects (tools/newspecies/batch3, clade insects_living).

Builds on nh_model and nh_jur_kit. Provides:
  * shade(base): glossy chitin colour with a darker underside and a baked highlight (the map
    shader is diffuse only).
  * body(rows): a smooth segment loft through rings (x, y, z, half width, half height), head
    to tail along +y (the animals face -Y).
  * leg(): a jointed insect leg (coxa, femur, tibia, beaded tarsus, claws) through 4 points.
  * antenna(): a thread / beaded / clubbed antenna along a bent path.
  * compound_eye(): a glossy eye with a sheen.
  * wing(): a membrane as a span x chord grid (clean triangles, colour painted by (u, v) on
    the wing: u 0 root .. 1 tip, v 0 leading .. 1 trailing edge), with optional vein ribbons,
    placed on the body by place_wing() (sweep back, lift up, mirrored for the left side).
  * ground_finish() / flier_finish(): pivots as nh_model wants, printing mapHip for walkers.

Ground walkers follow MapFeatureFlap's stride: everything below the hip line swings as legs in
three pairs by thirds of the length, so keep the body above the hip line and each pair's feet
in its own third (check_thirds() warns).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402

LIGHT_DIR = Vector((-0.45, -0.55, 0.70)).normalized()
EYE = (0.05, 0.04, 0.03)


def darker(c, k):
    return tuple(max(0.0, min(1.0, x * k)) for x in c)


def shade(base, gloss=0.4, under=0.45, power=10, hi_col=None, mottle=0.0, mscale=30.0):
    """fn(co, n): base colour, darker underneath, a highlight toward LIGHT_DIR, optional noise."""
    hi = hi_col or nh.lerp(base, (1.0, 1.0, 1.0), 0.6)

    def col(co, n):
        c = base
        if mottle:
            c = darker(c, 1.0 + mottle * noise.noise(Vector(co) * mscale))
        c = nh.lerp(c, darker(c, 0.5), max(0.0, -n.z) * under)
        return nh.lerp(c, hi, max(0.0, n.dot(LIGHT_DIR)) ** power * gloss)
    return col


def body(rows, sides=16, power=2.0, steps=3):
    """Loft through rings (x, y, z, half width, half height); zero width = pointed end."""
    return kit.Spine(rows, steps=steps).mesh(sides=sides, power=power)


def leg(mb, pts, radii, col, joint=None, tarsi=3, tarsus_len=None, claw=True, sides=6, spines=0, spine_col=None):
    """pts: hip, knee, ankle, foot tip (4 points). The tarsus (ankle -> foot) is beaded into
    `tarsi` segments; radii for femur start, knee, ankle, tip. Optional spines on the tibia."""
    hip, knee, ankle, foot = [Vector(p) for p in pts]
    r0, r1, r2, r3 = radii
    fn = col if callable(col) else shade(col, 0.35)
    jc = joint or (darker(col, 0.7) if not callable(col) else (0.1, 0.08, 0.06))
    mb.add(nh.tube([hip, hip.lerp(knee, 0.5), knee], [r0, r0 * 1.08, r1], sides=sides), fn)
    mb.add(nh.tube([knee, knee.lerp(ankle, 0.5), ankle], [r1 * 0.9, r1 * 0.8, r2], sides=sides), fn)
    mb.add(nh.uv_ellipsoid(knee, (r1 * 1.05,) * 3, 6, 4), jc)
    p = ankle
    for k in range(tarsi):
        q = ankle.lerp(foot, (k + 1) / tarsi)
        mb.add(nh.tube([p, p.lerp(q, 0.5), q], [r2 * 0.8, r2, r2 * 0.7], sides=5), fn)
        p = q
    if claw:
        d = (foot - ankle).normalized()
        for s in (-1, 1):
            side = d.cross(Vector((0, 0, 1)))
            side = side.normalized() if side.length > 1e-5 else Vector((1, 0, 0))
            mb.add(kit.cone(foot, foot + d * r3 * 3 + side * s * r3 * 1.5 + Vector((0, 0, -r3 * 1.2)), r3 * 0.7, sides=4),
                   jc, smooth=False)
    if spines:
        sc = spine_col or jc
        for k in range(spines):
            t = (k + 0.5) / spines
            b = knee.lerp(ankle, t)
            out = (ankle - knee).cross(Vector((0, 0, 1)))
            out = out.normalized() if out.length > 1e-5 else Vector((1, 0, 0))
            if out.x * (b.x or 1) < 0:
                out = -out
            mb.add(kit.cone(b, b + (out * 0.6 + Vector((0, 0, -0.8))).normalized() * r1 * 2.2, r1 * 0.35, sides=4), sc, smooth=False)


def antenna(mb, pts, r0, r1, col, segs=12, club=0, club_r=None, sides=5):
    """Antenna along a smooth path through pts: `segs` beads tapering r0 -> r1; the last `club`
    segments swell to club_r (clubbed or lamellate antennae)."""
    vals = [tuple(p) for p in pts]
    path = kit.catmull(vals, 6)
    P = [Vector(p) for p in path]
    cum = [0.0]
    for a, b in zip(P, P[1:]):
        cum.append(cum[-1] + (b - a).length)
    L = cum[-1]

    def at(t):
        d = t * L
        for i in range(len(cum) - 1):
            if cum[i + 1] >= d:
                s = 0 if cum[i + 1] == cum[i] else (d - cum[i]) / (cum[i + 1] - cum[i])
                return P[i].lerp(P[i + 1], s)
        return P[-1]
    fn = col if callable(col) else shade(col, 0.3)
    for k in range(segs):
        a, b = at(k / segs), at((k + 1) / segs)
        r = r0 + (r1 - r0) * k / max(1, segs - 1)
        if club and k >= segs - club:
            r = club_r or r0 * 2
        mb.add(nh.tube([a, a.lerp(b, 0.5), b], [r * 0.7, r, r * 0.75], sides=sides), fn)


def compound_eye(mb, c, radii, col=EYE, sheen=None, sub=2):
    sh = sheen or nh.lerp(col, (0.9, 0.9, 0.9), 0.35)

    def fn(co, n):
        return nh.lerp(col, sh, max(0.0, n.dot(LIGHT_DIR)) ** 6 * 0.9)
    mb.add(nh.ellipsoid(tuple(c), tuple(radii), subdivisions=sub), fn)


# ---------------------------------------------------------------- wings

def wing(span, chord, col, nu=14, nv=6, thickness=0.004, veins=(), vein_col=None, vein_w=0.004, bend=None,
         clear=False, venation=None, seed=1, solid=None):
    """A membrane grid in wing space: x 0..span outward, y = chord(u) -> (front y, back y) with
    the leading edge at the more negative y. col: rgb or fn(u, v) -> rgb. veins: lists of (u, v)
    points drawn as thin raised ribbons. bend(u, v) -> z offset (droop, camber). clear: a
    see-through membrane (nh_model.WING_ALPHA), for membranous wings (not tegmina or elytra).
    venation: a nh_venation preset name or dict of its keywords: an irregular network of veins
    (forking, uneven crossveins, small cells in wide fields) laid out for this wing, as fine
    ribbons through the membrane (the tip's margin gets a vein of its own); any `veins` given too
    are drawn the same way over it; seed varies it. solid(u, v) -> bool: patches of a clear membrane drawn opaque
    (a pterostigma, dark spots or bands), at the membrane grid's resolution. Returns a coloured bmesh in wing space (place it with place_wing)."""
    tmp = nh.MeshBuilder()
    bm = bmesh.new()
    grid = []
    zb = bend or (lambda u, v: 0.0)

    def pos(u, v):
        f, b = chord(u)
        return Vector((u * span, f + (b - f) * v, zb(u, v)))
    for i in range(nu + 1):
        u = i / nu
        row = []
        for j in range(nv + 1):
            v = j / nv
            p = pos(u, v)
            row.append((bm.verts.new(p + Vector((0, 0, thickness / 2))), bm.verts.new(p - Vector((0, 0, thickness / 2))), u, v))
        grid.append(row)
    for i in range(nu):
        for j in range(nv):
            a, b, c, d = grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]
            bm.faces.new([a[0], b[0], c[0], d[0]])
            bm.faces.new([d[1], c[1], b[1], a[1]])
    # rims so the edge isn't open
    edge = [grid[i][0] for i in range(nu + 1)] + [grid[nu][j] for j in range(1, nv + 1)] + \
           [grid[i][nv] for i in range(nu - 1, -1, -1)] + [grid[0][j] for j in range(nv - 1, 0, -1)]
    for a, b in zip(edge, edge[1:] + edge[:1]):
        try:
            bm.faces.new([a[0], a[1], b[1], b[0]])
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv = {}
    for row in grid:
        for t, b_, u, v in row:
            uv[t] = (u, v)
            uv[b_] = (u, v)
    cfn = col if callable(col) else (lambda u, v, c=col: c)

    # MeshBuilder.add colours by position: map positions back to (u, v)
    def by_pos(co, n):
        best = None
        x = co.x / span
        u = max(0.0, min(1.0, x))
        f, b = chord(u)
        v = max(0.0, min(1.0, (co.y - f) / (b - f) if abs(b - f) > 1e-6 else 0.0))
        return cfn(u, v)
    tmp.add(bm, by_pos, smooth=False, alpha=nh.WING_ALPHA if clear else 1.0)
    if clear and solid is not None:  # opaque patches: whole membrane faces, by their centre
        for f in tmp.bm.faces:
            co = f.calc_center_median()
            u = max(0.0, min(1.0, co.x / span))
            fr, bk = chord(u)
            v = max(0.0, min(1.0, (co.y - fr) / (bk - fr) if abs(bk - fr) > 1e-6 else 0.0))
            if solid(u, v):
                for lp in f.loops:
                    c = lp[tmp.col]
                    lp[tmp.col] = (c[0], c[1], c[2], 1.0)
    vc = vein_col or (0.15, 0.12, 0.08)
    if venation is not None:
        import nh_venation
        kw = {"preset": venation} if isinstance(venation, str) else dict(venation)
        if kw.get("preset"):  # a preset tuned by the keywords given with it (veins() lets the preset win)
            kw = dict(nh_venation.PRESETS[kw.pop("preset")], **kw)
        vpos, margin = _tip_morph(pos, chord, span, zb)
        lines = [(pts, w, vpos) for pts, w in nh_venation.veins(vpos, seed=seed, **kw)]
        if margin:  # the vein round the tip: the costa carried on round to the trailing edge
            lines.append((margin, 0.7, vpos))
        # hand-laid veins given as well: drawn the same way over the network (a species' own
        # peculiar veins, e.g. the diagonal vein of a tangle-veined fly), in plain wing (u, v)
        lines += [(vein, 0.9, pos) for vein in veins]
    else:
        lines = [(vein, 1.0, pos) for vein in veins]
    tol = max(vein_w * 0.5, span * 0.0015)
    for vein, w, vp in lines:
        vcol = vc if callable(vc) else nh.lerp(vc, nh.lerp(vc, (0.5, 0.5, 0.5), 0.3), 1.0 - min(1.0, w))
        if venation is None:  # the hand-laid veins, raised on both faces
            for side in (1, -1):
                pts = [pos(u, v) + Vector((0, 0, side * thickness * 0.55)) for u, v in vein]
                tmp.add(ribbon(pts, vein_w, thickness * 0.6), vcol, smooth=False)
            continue
        # one ribbon through the membrane, standing proud of both faces (it shows through it anyway)
        pts = [vp(u, v) for u, v in vein]
        if len(pts) == 3 and w < 0.5:  # a crossvein: kinked a little, not zigzagging across a big cell
            a, m, b = pts
            ab = b - a
            foot = a + ab * ((m - a).dot(ab) / max(ab.length_squared, 1e-12))
            d = m - foot
            if d.length > 0.15 * ab.length:
                pts[1] = foot + d * (0.15 * ab.length / d.length)
        pts = _simplify(pts, tol)
        tmp.add(ribbon(pts, vein_w * (0.35 + 0.65 * w), thickness * 1.8), vcol, smooth=False)
    return tmp.bm


def _tip_morph(pos, chord, span, zb, keep=0.6):
    """The wing space nh_venation lays the veins out in, for a wing whose tip rounds off to a
    point (ellipse_chord): pos(u, v) with the u = 1 line not that point but the rounded margin
    round the tip, from where the chord has narrowed to `keep` of its widest round to the trailing
    edge there, so the veins reaching the tip end spread round its margin instead of bunching into
    a dark knot. Returns (pos, the margin round the tip as (u, v) points or None if the tip is square)."""
    us = [i / 60 for i in range(61)]
    ws = [chord(u)[1] - chord(u)[0] for u in us]
    wmax = max(ws)
    uc = 1.0
    for u, w in zip(us, ws):
        if u > 0.3 and w < keep * wmax:
            uc = u
            break
    if uc >= 0.999:
        return pos, None
    # the margin round the tip, arc-length parametrised: front edge from uc to the tip, back again
    k = 16
    outline = [Vector((u * span, chord(u)[0])) for u in (uc + (1 - uc) * i / k for i in range(k + 1))] + \
              [Vector((u * span, chord(u)[1])) for u in (1 - (1 - uc) * i / k for i in range(k + 1))]
    cum = [0.0]
    for a, b in zip(outline, outline[1:]):
        cum.append(cum[-1] + (b - a).length)
    L = max(cum[-1], 1e-9)

    def arc(v):
        d = max(0.0, min(1.0, v)) * L
        for i in range(len(cum) - 1):
            if cum[i + 1] >= d:
                t = 0.0 if cum[i + 1] - cum[i] < 1e-12 else (d - cum[i]) / (cum[i + 1] - cum[i])
                return outline[i].lerp(outline[i + 1], t)
        return outline[-1]

    def vpos(u, v):
        p = pos(u * uc, v)
        q = pos(uc, v)
        a = arc(v)
        t = nh.smoothstep(0.45, 1.0, u)
        x, y = p.x + (a.x - q.x) * t, p.y + (a.y - q.y) * t
        uu = max(0.0, min(1.0, x / span))
        f, b = chord(uu)
        return Vector((x, y, zb(uu, max(0.0, min(1.0, (y - f) / (b - f) if abs(b - f) > 1e-6 else 0.0)))))
    return vpos, [(1.0, i / 24) for i in range(25)]


def _simplify(pts, tol):
    """Douglas-Peucker: drop the points of a polyline within tol of the line through its neighbours."""
    if len(pts) < 3:
        return pts
    a, b = pts[0], pts[-1]
    ab = b - a
    ll = ab.length_squared
    best, bi = -1.0, 0
    for i in range(1, len(pts) - 1):
        d = (pts[i] - a) if ll < 1e-18 else (pts[i] - a) - ab * ((pts[i] - a).dot(ab) / ll)
        if d.length > best:
            best, bi = d.length, i
    if best <= tol:
        return [a, b]
    return _simplify(pts[:bi + 1], tol)[:-1] + _simplify(pts[bi:], tol)


def ribbon(points, w, thickness):
    bm = bmesh.new()
    pts = [Vector(p) for p in points]
    rows = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
        d = Vector((d.x, d.y, 0)).normalized()
        nrm = Vector((-d.y, d.x, 0))
        rows.append([bm.verts.new(p + nrm * w * s + Vector((0, 0, z))) for s in (1, -1) for z in (thickness / 2, -thickness / 2)])
    for (lt, lb, rt, rb), (lt2, lb2, rt2, rb2) in zip(rows, rows[1:]):
        bm.faces.new([lt, rt, rt2, lt2])
        bm.faces.new([lb, lb2, rb2, rb])
        bm.faces.new([lt, lt2, lb2, lb])
        bm.faces.new([rt, rb, rb2, rt2])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def place_wing(mb, wing_fn, hinge, sweep=0.0, lift=0.0, pitch=0.0, both=True):
    """wing_fn() -> coloured bmesh in wing space (right wing). Rotated: sweep (deg, + tips back),
    lift (deg, + tips up), pitch (deg about the span, + leading edge up), moved to the hinge on
    the right side (+x); mirrored for the left."""
    for mirror in ((False, True) if both else (False,)):
        bm = wing_fn()
        m = (Matrix.Translation(Vector(hinge))
             @ Matrix.Rotation(math.radians(-lift), 4, "Y")
             @ Matrix.Rotation(math.radians(sweep), 4, "Z")
             @ Matrix.Rotation(math.radians(-pitch), 4, "X"))
        nh.transform(bm, m)
        if mirror:
            nh.transform(bm, Matrix.Scale(-1, 4, Vector((1, 0, 0))))
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        mb.add(bm, None, smooth=False)


def ellipse_chord(width, offset=0.3, tip_round=0.35, root=0.25, skew=0.0):
    """chord(u) for a rounded wing: full width `width`, leading edge at -width*offset,
    rounding off over the last tip_round of the span, root narrowed to `root` of the width.
    skew moves the tip back (+) or forward (-)."""
    def chord(u):
        w = width * (root + (1 - root) * nh.smoothstep(0.0, 0.35, u))
        if u > 1 - tip_round:
            t = (u - (1 - tip_round)) / tip_round
            w *= math.sqrt(max(0.0, 1 - t * t))
        w = max(w, width * 0.02)
        c = skew * width * u * u
        return (-w * offset + c, w * (1 - offset) + c)
    return chord


# ---------------------------------------------------------------- finishing

def check_thirds(obj, hip, feet):
    """feet: [(pair index 0 front..2 hind, foot point)] -> warns if a foot leaves its third."""
    ys = [v.co.y for v in obj.data.vertices]
    y0, L = min(ys), max(ys) - min(ys)
    ok = True
    for pair, f in feet:
        b = min(int((f.y - y0) / L * 3), 2)
        if b != pair:
            ok = False
            print(f"WARNING foot of pair {pair} at y={f.y:.3f} is in third {b}")
    print("feet in their thirds:", ok)


def ground_finish(mb, name, hip, roughness=0.4, feet=None):
    obj = mb.to_object(name, roughness=roughness)
    zmin = min(v.co.z for v in obj.data.vertices)
    zmax = max(v.co.z for v in obj.data.vertices)
    if feet:
        check_thirds(obj, hip, feet)
    nh.ground_to_zero(obj)
    print(f"height {zmax - zmin:.3f}, hip {hip - zmin:.3f} -> mapHip {(hip - zmin) / (zmax - zmin):.2f}")
    return obj


def flier_finish(mb, name, roughness=0.45, centre=None):
    obj = mb.to_object(name, roughness=roughness)
    vs = obj.data.vertices
    if centre is None:
        lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
        hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
        centre = (lo + hi) * 0.5
    for v in vs:
        v.co -= Vector(centre)
    xs = [abs(v.co.x) for v in vs]
    print(f"half span {max(xs):.3f}")
    return obj


GROUND_VIEWS = dict(ground=(0.40, 0.34, 0.24), views=((35, 25), (0, 80), (-90, 8)))
FLIER_VIEWS = dict(background=(0.22, 0.32, 0.20), views=((35, 25), (0, 80), (-90, 8)))
WATER_VIEWS = dict(background=(0.10, 0.22, 0.28), views=((35, 25), (0, 80), (-90, 8)))


# ---------------------------------------------------------------- larvae (opt-in, added 2026-12-17)

LARVA = dict(
    length=1.0,            # head tip to tail tip
    segs=12,               # visible body segments behind the head (3 thoracic + abdominal)
    width=((0.0, 0.45), (0.15, 0.80), (0.5, 1.0), (0.8, 0.85), (1.0, 0.25)),  # (t, rel half-width)
    half_w=0.09,           # widest half-width
    height=0.75,           # half-height / half-width (flattened < 1)
    groove=0.88,           # segment groove scale
    col=(0.9, 0.85, 0.7), band=None, belly=None,
    spots=(),              # ((x across the back -1..1, colour, radius as a fraction of half_w), ...)
    spot_segs=(0, 99),     # segments carrying the spots
    stripe=None,           # (colour, half-width as a fraction of half_w): a dorsal midline stripe
    head_r=0.05, head_col=(0.3, 0.2, 0.1), head_ratio=(1.0, 1.0, 0.85),
    mandibles=0.0, mandible_col=(0.3, 0.15, 0.05), mandible_spread=0.5,  # sickle jaws (lacewing)
    antennae=0.0,
    legs=0.0,              # length of the 3 thoracic leg pairs (0 = legless)
    leg_col=None,
    prolegs=(),            # abdominal segments with stubby prolegs (caterpillars)
    horn=0.0, horn_col=None,  # dorsal horn on the last segment (silkworm, hornworms)
    setae=0, seta_len=0.03, seta_col=(0.9, 0.9, 0.85),  # bristles per segment per side
    tubercles=False,       # setae on little lateral knobs (lacewing larvae)
    tail_spots=None,       # colour of two spots under the second-last segment (firefly lantern)
    gloss=0.3,
    rings_per_seg=4,       # body rings per segment (raise for fine bands)
    bands=(),              # ((phase from, phase to, colour), ...): transverse bands within each segment (monarch)
    band_segs=(0, 99),     # segments carrying the bands
    filaments=(),          # ((segment, length, colour), ...): a pair of fleshy dorsal filaments (monarch)
    head_bands=None,       # (colour, count): pale stripes across the head capsule (monarch)
    crescents=None,        # (segment, colour, dark colour): a pair of eyespot crescents on the back (silkworm)
    spot_seg_list=None,    # exact segments carrying the spots (overrides spot_segs; ladybird larva)
)


def larva(spec, name):
    """A generic segmented insect larva lying on the ground, head at -Y: grub, maggot,
    campodeiform (lacewing, ladybird, firefly) or caterpillar, from LARVA-style settings.
    Returns the object, pivot on the ground; prints mapHip (about 0.01 for legless ones)."""
    s = dict(LARVA)
    s.update(spec)
    mb = nh.MeshBuilder()
    L, n, hw = s["length"], s["segs"], s["half_w"]
    head_len = s["head_r"] * 2 * s["head_ratio"][1]
    y0, y1 = -L * 0.5 + head_len * 0.8, L * 0.5
    prof = s["width"]

    def wfun(t):
        for (ta, wa), (tb, wb) in zip(prof, prof[1:]):
            if ta <= t <= tb:
                u = (t - ta) / max(tb - ta, 1e-6)
                return wa + (wb - wa) * (0.5 - 0.5 * math.cos(math.pi * u))
        return prof[-1][1]
    rows = []
    steps = n * s["rings_per_seg"]
    for i in range(steps + 1):
        t = i / steps
        ph = (t * n) % 1.0
        g = s["groove"] if (ph < 0.12 or ph > 0.88) and 0 < i < steps else 1.0
        w = hw * wfun(t) * g
        h = w * s["height"]
        rows.append((0.0, y0 + (y1 - y0) * t, h, w, h))
    zc = max(r[2] for r in rows)   # every ring rests on the ground (z = its half-height)
    band = s["band"] or darker(s["col"], 0.7)
    belly = s["belly"] or nh.lerp(s["col"], (1.0, 1.0, 1.0), 0.25)

    def bcol(co, nn):
        t = (co.y - y0) / (y1 - y0)
        seg = int(max(0.0, min(0.9999, t)) * n)
        ph = (t * n) % 1.0
        c = s["col"]
        if ph < 0.16 or ph > 0.9:
            c = band
        if s["bands"] and s["band_segs"][0] <= seg <= s["band_segs"][1]:
            for a, b, bc in s["bands"]:
                if a <= ph < b:
                    c = bc
        wl = hw * wfun(max(0.0, min(1.0, t)))
        xr = co.x / max(wl, 1e-6)
        if s["stripe"] and abs(co.x) < hw * s["stripe"][1] and nn.z > 0.3:
            c = s["stripe"][0]
        on = seg in s["spot_seg_list"] if s["spot_seg_list"] is not None else s["spot_segs"][0] <= seg <= s["spot_segs"][1]
        if on and nn.z > -0.1:
            for sx, sc, sr in s["spots"]:
                dx = (xr - sx) * wl
                dy = (ph - 0.5) * (y1 - y0) / n
                if dx * dx + dy * dy < (sr * hw) ** 2:
                    c = sc
        if s["crescents"] and seg == s["crescents"][0] and nn.z > 0.2:
            r0 = math.hypot(abs(xr) - 0.4, (ph - 0.5) * 2.0)
            if r0 < 0.32:
                c = s["crescents"][2] if (ph - 0.5) > 0.05 and r0 > 0.12 else s["crescents"][1]
        c = nh.lerp(c, belly, nh.smoothstep(-0.2, -0.7, nn.z))
        return shade(c, s["gloss"])(co, nn)
    bm = body([(x, y, z, w, h) for x, y, z, w, h in rows], sides=18)
    mb.add(bm, bcol)

    # head capsule
    hr = s["head_r"]
    hc = Vector((0.0, y0 - head_len * 0.35, hr * s["head_ratio"][2] * 1.02))
    rx, ry, rz = (hr * k for k in s["head_ratio"])
    if s["head_bands"]:
        hb_col, hb_n = s["head_bands"]

        def hcol(co, nn, hb_col=hb_col, hb_n=hb_n):
            u = (co.z - (hc.z - rz)) / (2 * rz) + 0.15 * abs(co.x) / rx
            return hb_col if (u * hb_n * 2) % 2.0 < 0.7 else s["head_col"]
        mb.add(nh.uv_ellipsoid(hc, (rx, ry, rz), 14, 8), hcol)
    else:
        mb.add(nh.uv_ellipsoid(hc, (rx, ry, rz), 14, 8), shade(s["head_col"], 0.5))
    for sx in (-1, 1):
        mb.add(nh.uv_ellipsoid(hc + Vector((sx * rx * 0.6, -ry * 0.55, rz * 0.35)), (hr * 0.12,) * 3, 6, 4),
               (0.03, 0.03, 0.03))
        if s["mandibles"]:
            m = s["mandibles"]
            b = hc + Vector((sx * rx * 0.45, -ry * 0.8, -rz * 0.1))
            pts = [b, b + Vector((sx * m * 0.25 * s["mandible_spread"], -m * 0.5, 0.0)),
                   b + Vector((sx * m * 0.05, -m * 0.95, 0.0)), b + Vector((-sx * m * 0.18, -m * 1.1, 0.0))]
            mb.add(nh.tube(pts, [hr * 0.16, hr * 0.13, hr * 0.09, 0.0], sides=6), shade(s["mandible_col"], 0.5))
        if s["antennae"]:
            a = s["antennae"]
            b = hc + Vector((sx * rx * 0.7, -ry * 0.6, rz * 0.3))
            mb.add(nh.tube([b, b + Vector((sx * a * 0.4, -a * 0.9, a * 0.2))], [hr * 0.08, hr * 0.04], sides=4),
                   shade(s["head_col"], 0.3))
    # thoracic legs
    lc = s["leg_col"] or darker(s["col"], 0.8)
    feet = []
    if s["legs"]:
        for k in range(3):
            t = (k + 0.5) / n
            y = y0 + (y1 - y0) * t
            w = hw * wfun(t)
            for sx in (-1, 1):
                hip = Vector((sx * w * 0.6, y, w * s["height"] * 0.6))
                knee = hip + Vector((sx * s["legs"] * 0.55, (k - 1) * s["legs"] * 0.15, s["legs"] * 0.1))
                foot = Vector((sx * (w * 0.6 + s["legs"] * 0.75), y + (k - 1) * s["legs"] * 0.25, 0.0))
                ankle = knee.lerp(foot, 0.6)
                leg(mb, [hip, knee, ankle, foot], (hr * 0.22, hr * 0.18, hr * 0.13, hr * 0.06), lc, tarsi=1)
                feet.append(foot)
    for seg in s["prolegs"]:
        t = (seg + 0.5) / n
        y = y0 + (y1 - y0) * t
        w = hw * wfun(t)
        for sx in (-1, 1):
            a = Vector((sx * w * 0.55, y, w * s["height"] * 0.6))
            b = Vector((sx * w * 0.6, y, 0.004))
            mb.add(nh.tube([a, b], [w * 0.28, w * 0.22], sides=8), shade(lc, 0.2))
    if s["horn"]:
        t = (n - 1.0) / n
        y = y0 + (y1 - y0) * t
        w = hw * wfun(t)
        b = Vector((0.0, y, w * s["height"] * 1.85))
        mb.add(kit.cone(b, b + Vector((0.0, s["horn"] * 0.6, s["horn"] * 0.8)), w * 0.18, sides=6),
               shade(s["horn_col"] or darker(s["col"], 0.6), 0.3))
    if s["setae"]:
        for seg in range(n):
            t = (seg + 0.5) / n
            y = y0 + (y1 - y0) * t
            w = hw * wfun(t)
            for sx in (-1, 1):
                for k in range(s["setae"]):
                    a = (k + 0.5) / s["setae"] * math.pi * 0.8 + 0.1
                    base = Vector((sx * math.cos(a) * w, y, w * s["height"] * (1.0 + math.sin(a))))
                    if s["tubercles"] and k == 0:
                        mb.add(nh.uv_ellipsoid(base, (w * 0.18,) * 3, 6, 4), shade(darker(s["col"], 0.9), 0.2))
                    d = Vector((sx * math.cos(a), 0.15, math.sin(a))).normalized()
                    mb.add(kit.cone(base, base + d * s["seta_len"], hr * 0.05, sides=3), s["seta_col"], smooth=False)
    for seg, flen, fcol in s["filaments"]:
        t = (seg + 0.5) / n
        y = y0 + (y1 - y0) * t
        w = hw * wfun(t)
        lean = -1.0 if seg < n / 2 else 1.0      # front pair leans forward, hind pair back
        for sx in (-1, 1):
            a = Vector((sx * w * 0.55, y, w * s["height"] * 1.85))
            b = a + Vector((sx * flen * 0.12, lean * flen * 0.30, flen * 0.55))
            c2 = b + Vector((sx * flen * 0.18, lean * flen * 0.45, flen * 0.02))
            c3 = c2 + Vector((sx * flen * 0.08, lean * flen * 0.20, -flen * 0.12))   # soft, drooping tip
            mb.add(nh.tube([a, b, c2, c3], [w * 0.12, w * 0.09, w * 0.06, w * 0.02], sides=5), shade(fcol, 0.4))
    if s["tail_spots"]:
        t = (n - 1.5) / n
        y = y0 + (y1 - y0) * t
        w = hw * wfun(t)
        for sx in (-1, 1):
            mb.add(nh.uv_ellipsoid(Vector((sx * w * 0.35, y, w * s["height"] * 0.25)), (w * 0.22, w * 0.25, w * 0.06), 8, 4),
                   s["tail_spots"])
    hip = hw * s["height"] * 0.6 if s["legs"] else 0.0
    return ground_finish(mb, name, hip if s["legs"] else 0.002, roughness=0.5)
