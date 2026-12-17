"""
Shared spider pieces for the arachnids batch, set "fossil" (palaeothele_montceauensis.py,
rosamygale_grauvogeli.py, jurarchaea_zherikhini.py, chimerarachne_yingi.py).

Built on nh_dev_arthro (glossy cuticle, jointed tubes, finish_ground). A species script
composes the parts it needs:

  * cephalothorax(): the prosoma, optionally with a raised eye tubercle (mesotheles,
    mygalomorphs) and a radial pattern of dark grooves.
  * eyes(): a cluster of small glossy eyes on top / front of the head.
  * chelicerae(): "down" (araneomorph: short, hanging, fangs pointing in), "forward"
    (mygalomorph / mesothele: big swollen basal segments jutting forward, fangs folding
    down and back underneath) or a custom root/tip pair (pelican spiders' long jaws).
  * palps(): the pedipalps, optionally with the swollen male palpal bulb.
  * legs(): four pairs of walking legs from the prosoma rim to the ground: high knee,
    banded segments, optional bristles (setae) for hairy legs.
  * abdomen_smooth() / abdomen_segmented(): the opisthosoma, smooth and soft or with a row
    of dorsal tergite plates (mesotheles, uraraneids).
  * spinnerets(): finger-like spinnerets at the rear (or under the middle for mesotheles).
  * flagellum(): a long, jointed whip tail (Chimerarachne).

Ground style: faces -Y, pivot on the ground, about 1-1.6 units long.
"""

import math
import random

from mathutils import Vector

import nh_model as nh
import nh_dev_arthro as ar

glossy = ar.glossy
GROUND_VIEWS = ar.GROUND_VIEWS


def banded(p0, p1, light, dark, bands, light_frac, shine=0.25):
    """Colour fn for a leg segment: light/dark rings along p0->p1, with a soft highlight."""
    a, b = Vector(p0), Vector(p1)
    d = b - a
    L2 = max(d.length_squared, 1e-9)

    def color(co, n):
        t = max(0.0, min(1.0, (co - a).dot(d) / L2))
        c = light if ((t * bands) % 1.0) > 1.0 - light_frac else dark
        c = nh.lerp(tuple(x * 0.55 for x in c), c, nh.smoothstep(-0.6, 0.5, n.z))
        h = max(0.0, n.dot(ar.LIGHT_DIR)) ** 14
        return nh.lerp(c, (0.62, 0.58, 0.52), h * shine)
    return color


def cephalothorax(mb, c, radii, col, tubercle=0.0, grooves=None, front_narrow=0.15):
    """Prosoma centred at c (half sizes radii). tubercle: height of a raised eye mound at the
    front of the head (0 = none). grooves: colour of radial dark grooves (or None)."""
    cx, cy, cz = radii
    base = glossy(col)

    def color(co, n):
        k = base(co, n)
        if grooves is not None and n.z > 0.35:
            d = Vector((co.x - c.x, co.y - c.y))
            if d.length > 0.25 * cx:
                a = math.atan2(d.y / cy, d.x / cx)
                if abs(math.sin(a * 4)) < 0.22 or d.length < 0.32 * cx:
                    k = nh.lerp(k, grooves, 0.75)
        return k
    mb.add(nh.uv_ellipsoid(c, radii, 16, 9,
                           deform=lambda n: (0.7 if n.z < 0 else 1.0) * (1.0 - front_narrow * max(0.0, -n.y))),
           color)
    if tubercle > 0:
        t = c + Vector((0, -cy * 0.55, cz * 0.75))
        mb.add(nh.uv_ellipsoid(t, (cx * 0.30, cy * 0.24, tubercle), 10, 6), base)
        return t + Vector((0, 0, tubercle * 0.75))
    return c + Vector((0, -cy * 0.8, cz * 0.7))


def eyes(mb, at, spread, r, col=(0.04, 0.04, 0.04), shine=(0.85, 0.85, 0.80), n_pairs=4, forward=0.0):
    """n_pairs of tiny eyes clustered round `at` (top of the head), plus a white glint on each."""
    at = Vector(at)
    offs = [(0.35, -0.55), (0.75, -0.25), (0.75, 0.30), (0.30, 0.45)][:n_pairs]
    for s in (-1, 1):
        for i, (ox, oy) in enumerate(offs):
            p = at + Vector((s * ox * spread, oy * spread - forward, 0.0))
            rr = r * (1.25 if i == 0 else 0.9)
            mb.add(nh.ellipsoid(p, (rr,) * 3, 1), col)
            mb.add(nh.ellipsoid(p + Vector((-0.3 * rr, -0.4 * rr, 0.75 * rr)), (rr * 0.35,) * 3, 0), shine)


def chelicerae(mb, c, radii, col, fang_col, style="down", size=1.0):
    """Chelicerae at the front of a prosoma (centre c, half sizes radii)."""
    cx, cy, cz = radii
    for s in (-1, 1):
        if style == "forward":
            # mygalomorph / mesothele: big swollen paraxial basal segments jutting forward
            root = c + Vector((s * cx * 0.28, -cy * 0.80, cz * 0.10))
            tip = root + Vector((s * 0.005, -cy * 0.55 * size, -cz * 0.25))
            mb.add(nh.tube([root, root.lerp(tip, 0.5), tip],
                           [cx * 0.26 * size, cx * 0.28 * size, cx * 0.20 * size], sides=8), glossy(col))
            mb.add(nh.ellipsoid(tip, (cx * 0.20 * size,) * 3, 1), glossy(col))
            # fang folded down and back under the jaw
            f0 = tip + Vector((0, -cx * 0.05, -cx * 0.12 * size))
            mb.add(nh.tube([f0, f0 + Vector((0, cy * 0.08, -cz * 0.35 * size)),
                            f0 + Vector((0, cy * 0.30 * size, -cz * 0.45 * size))],
                           [cx * 0.07 * size, cx * 0.05 * size, 0.0], sides=5), glossy(fang_col, gloss=0.8))
        else:
            root = c + Vector((s * cx * 0.30, -cy * 0.92, -cz * 0.05))
            tip = root + Vector((0, -cy * 0.18 * size, -cz * 0.75 * size))
            mb.add(nh.tube([root, tip], [cx * 0.22 * size, cx * 0.15 * size], sides=7), glossy(col))
            mb.add(nh.tube([tip, tip + Vector((-s * cx * 0.15 * size, -cy * 0.05, -cz * 0.20 * size))],
                           [cx * 0.07 * size, 0.0], sides=5), glossy(fang_col, gloss=0.8))


def palps(mb, c, radii, col, length=1.0, bulb=0.0, bulb_col=None, r=0.012, lift=0.03):
    """Pedipalps: short leg-like feelers held forward. bulb: radius of a swollen male tip."""
    cx, cy, cz = radii
    for s in (-1, 1):
        root = c + Vector((s * cx * 0.62, -cy * 0.82, -cz * 0.35))
        p1 = root + Vector((s * 0.035 * length, -0.05 * length, lift))
        p2 = p1 + Vector((s * 0.01 * length, -0.06 * length, 0.0))
        p3 = p2 + Vector((-s * 0.005, -0.04 * length, -lift * 1.2))
        ar.jointed(mb, [root, p1, p2, p3], [r, r * 0.9, r * 0.85, r * 0.7], glossy(col))
        if bulb > 0:
            mb.add(nh.ellipsoid(p3 + Vector((0, -bulb * 0.3, 0)), (bulb * 0.85, bulb * 1.1, bulb), 2),
                   glossy(bulb_col or col, gloss=0.6))


def legs(mb, c, radii, base, spec, r, light, dark, light_frac=0.4, bands=(2, 3, 2), knob=None,
         hairs=0, hair_len=0.03, hair_col=None, seed=1, foot_col=None):
    """Four pairs of walking legs. spec: per pair (hip y factor -1..1 along the prosoma,
    foot reach in y (- = forward), foot splay in x, knee height above `base`)."""
    cx, cy, cz = radii
    rng = random.Random(seed)
    for s in (-1, 1):
        for hy_f, reach, splay, knee_h in spec:
            hip = Vector((s * cx * 0.85, c.y + hy_f * cy * 0.8, base + cz * 0.5))
            foot = Vector((s * splay, hip.y + reach, 0.0))
            knee = Vector((s * (cx + (splay - cx) * 0.38), hip.y + reach * 0.35, base + knee_h))
            ankle = Vector((s * (cx + (splay - cx) * 0.80), hip.y + reach * 0.78, base + knee_h * 0.38))
            segs = ((hip, knee, r, r * 0.95, bands[0]), (knee, ankle, r * 0.95, r * 0.72, bands[1]),
                    (ankle, foot, r * 0.72, r * 0.35, bands[2]))
            for i, (a, b, r0, r1, nb) in enumerate(segs):
                mb.add(nh.tube([a, b], [r0, r1], sides=6), banded(a, b, light, dark, nb, light_frac))
                if hairs:
                    d = (b - a)
                    for _ in range(hairs):
                        t = rng.uniform(0.08, 0.95)
                        p = a.lerp(b, t)
                        out = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.2, 1)))
                        out = (out - d.normalized() * out.dot(d.normalized())).normalized()
                        rr = r0 + (r1 - r0) * t
                        q = p + out * rr * 0.8
                        tipp = q + (out * 0.8 + d.normalized() * 0.6).normalized() * hair_len * rng.uniform(0.6, 1.2)
                        mb.add(nh.tube([q, tipp], [rr * 0.22, 0.0], sides=3), hair_col or dark)
            mb.add(nh.ellipsoid(knee, (r * 1.05,) * 3, 1), knob or dark)
            mb.add(nh.ellipsoid(ankle, (r * 0.78,) * 3, 1), knob or dark)
            if foot_col is not None:
                mb.add(nh.tube([foot.lerp(ankle, 0.18), foot], [r * 0.45, r * 0.3], sides=5), foot_col)


def abdomen_smooth(mb, c, radii, colorfn, segs=16, rings=12):
    mb.add(nh.uv_ellipsoid(c, radii, segs, rings, deform=lambda n: 0.85 if n.z < 0 else 1.0), colorfn)


def abdomen_segmented(mb, c, radii, n, col, band_col, rim_col=None, under_col=None, lift=0.0, overlap=0.72):
    """A soft oval opisthosoma under a row of n dorsal tergite plates (front to back)."""
    ax, ay, az = radii
    mb.add(nh.uv_ellipsoid(c, (ax * 0.92, ay, az * 0.88), 14, 10, deform=lambda n_: 0.85 if n_.z < 0 else 1.0),
           glossy(under_col or band_col))
    for i in range(n):
        t = (i + 0.5) / n                 # 0 front .. 1 rear
        y = c.y - ay * 0.92 + t * ay * 1.84
        prof = math.sqrt(max(0.0, 1.0 - (2 * t - 1) ** 2 * 0.92))
        w = ax * (0.25 + 0.8 * prof)
        h = c.z + az * (0.55 * prof) + lift * t
        rc = rim_col or tuple(min(1.0, x * 1.4) for x in col)

        def pcol(co, nn, cen=Vector((0, y, h)), w=w, base=col, rim=rc):
            k = glossy(base)(co, nn)
            edge = abs(co.x) / max(w, 1e-6)
            return nh.lerp(k, rim, nh.smoothstep(0.7, 1.0, edge) * 0.6)
        mb.add(nh.uv_ellipsoid((0, y, h), (w, ay / n * overlap, az * 0.42 * (0.5 + 0.5 * prof)), 12, 6,
                               deform=lambda n_: 0.4 if n_.z < 0 else 1.0), pcol)


def spinnerets(mb, root, pairs, length, r, col, spread=0.03, droop=-0.4):
    """Finger-like spinnerets from `root`, pointing back (+Y) and slightly down."""
    root = Vector(root)
    for k in range(pairs):
        for s in (-1, 1):
            p0 = root + Vector((s * spread * (k + 0.6), 0, -k * r))
            d = Vector((s * 0.25 * (k + 0.5), 1.0, droop)).normalized()
            L = length * (1.0 - 0.3 * k)
            mid = p0 + d * L * 0.5 + Vector((0, 0, 0.005))
            mb.add(nh.tube([p0, mid, p0 + d * L], [r, r * 0.8, r * 0.35], sides=5), glossy(col))


def flagellum(mb, start, n, seg, r0, col, knob, rise=0.012, curl=0.0016):
    pts = [Vector(start) + Vector((0, seg * k, rise * k - curl * k * k)) for k in range(n)]
    ar.jointed(mb, pts, [r0 * (1.0 - 0.75 * k / n) for k in range(n)], glossy(col), knob, sides=5)
    return pts[-1]


LEG_FRACS = ((0.05, 0.30), (0.33, 1.00), (0.41, 0.97), (0.66, 0.55), (0.93, 0.08), (1.0, 0.0))
LEG_RADII = (1.10, 1.0, 0.88, 0.84, 0.66, 0.42, 0.24)


def fine_legs(mb, c, radii, base, spec, r, light, dark, light_frac=0.4, bands=(0, 2, 0, 2, 2, 0),
              tufts=(), tuft_col=None, spines=0, seed=1, sides=8):
    """Opt-in finer legs (new; legs() is unchanged): the seven real podomeres per leg -- coxa+
    trochanter, femur, patella, tibia, metatarsus, tarsus -- as tapered, slightly bowed tubes
    with jointed rings. spec as in legs(): per pair (hip y factor, foot reach y, foot splay x,
    knee height above base). bands: light rings per podomere (0 = plain dark). tufts: leg pair
    indices (0..3) carrying a brush of setae (a 'gaiter') round the distal tibia. spines: short
    bristles per femur/tibia/metatarsus."""
    cx, cy, cz = radii
    rng = random.Random(seed)
    tcol = tuft_col or dark
    for s in (-1, 1):
        for li, (hy_f, reach, splay, knee_h) in enumerate(spec):
            hip = Vector((s * cx * 0.82, c.y + hy_f * cy * 0.8, base + cz * 0.45))
            foot = Vector((s * splay, hip.y + reach, 0.0))
            d = Vector((foot.x - hip.x, foot.y - hip.y, 0.0))
            pts = [hip]
            for k, (t, h) in enumerate(LEG_FRACS):
                z = hip.z + 0.004 if k == 0 else (base + knee_h) * h
                pts.append(Vector((hip.x + d.x * t, hip.y + d.y * t, z)))
            for i in range(6):
                a, b = pts[i], pts[i + 1]
                r0, r1 = r * LEG_RADII[i], r * LEG_RADII[i + 1]
                seg = b - a
                bow = Vector((0, 0, seg.length * 0.04)) if i in (1, 3, 4) else Vector()
                nb = bands[i]
                fn = banded(a, b, light, dark, nb, light_frac) if nb else banded(a, b, dark, dark, 1, 0.0)
                mb.add(nh.tube([a, a.lerp(b, 0.5) + bow, b], [r0, (r0 + r1) * 0.52, r1], sides=sides), fn)
                if 0 < i < 6:
                    mb.add(nh.uv_ellipsoid(a, (r0 * 1.06, r0 * 1.06, r0 * 1.06), 6, 4), glossy(dark))
                if spines and i in (1, 3, 4):
                    dn = seg.normalized()
                    for _ in range(spines):
                        t = rng.uniform(0.1, 0.9)
                        p = a.lerp(b, t)
                        out = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0, 1)))
                        out = (out - dn * out.dot(dn)).normalized()
                        rr = r0 + (r1 - r0) * t
                        q = p + out * rr * 0.8
                        mb.add(nh.tube([q, q + (out + dn * 0.9).normalized() * rr * 2.2], [rr * 0.18, 0.0], sides=3),
                               dark)
                if i == 3 and li in tufts:
                    dn = seg.normalized()
                    ref = Vector((0, 0, 1)) if abs(dn.z) < 0.9 else Vector((1, 0, 0))
                    u = dn.cross(ref).normalized()
                    v = dn.cross(u).normalized()
                    for k in range(22):
                        t = 0.45 + 0.5 * (k % 11) / 10.0
                        ang = k * 2.39996
                        out = (u * math.cos(ang) + v * math.sin(ang))
                        p = a.lerp(b, t) + out * r0 * 0.7
                        L = r0 * rng.uniform(2.2, 3.2)
                        mb.add(nh.tube([p, p + (out * 0.9 + dn * 0.45).normalized() * L], [r0 * 0.22, 0.0], sides=3),
                               tcol)


def finish(mb, name, hip_z):
    return ar.finish_ground(mb, name, hip_z)


def run(build, name):
    nh.run(build, name, **GROUND_VIEWS)
