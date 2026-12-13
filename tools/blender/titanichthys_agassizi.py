"""
Procedural Titanichthys agassizi for the map: a giant arthrodire placoderm from the Late
Devonian (Famennian, about 372-359 million years ago) seas of Ohio and Morocco; one of the
largest animals of its time (dossier: tools/dossiers/animals/titanichthys_agassizi.md).

Built like its relative Dunkleosteus but a gentle giant: a long, low, rounded head shield
joined to a short thoracic shield, small eyes far forward, and long, slender lower jaws
with no cutting blades or fangs. It probably cruised slowly through open water with its
mouth open, filtering small prey like a basking shark. Behind the armour the body was
naked and shark-like (modern restorations: Commons "Titanichthys_clarki_(2024).png",
"Titanichthys.jpg", "Titanichthys_clarkii_reconstruction.png"): a fusiform trunk, long
swept scythe-shaped pectoral fins behind the armour, a tall swept first dorsal fin, small
pelvic and anal fins, and a large forked tail whose upper lobe carries the upturned axis.

Fins are real aerofoils (rounded thick leading edge, thin trailing edge) with swept,
tapering, rounded-tip outlines, built by foil() below. The armour is a slightly proud
second shell whose back edge is a smooth curve (no stepped faces), painted with sutures.
Colours are unknown: dark slate-blue body, paler belly, grey armour.

Usage:
  blender --background --python tools/blender/titanichthys_agassizi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Titanichthys.fbx (Swim: pivot at the body centre,
facing -Y). About 1.7 units long.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_early_fish as ef  # noqa: E402
import nh_dev_fish as df  # noqa: E402

NAME = "Titanichthys"

ARMOUR = (0.36, 0.41, 0.47)
ARMOUR_DARK = (0.20, 0.24, 0.30)
SUTURE = (0.10, 0.11, 0.13)
BACK = (0.13, 0.17, 0.24)
FLANK = (0.26, 0.32, 0.42)
BELLY = (0.78, 0.80, 0.82)
BLOTCH = (0.08, 0.10, 0.15)
FIN = (0.15, 0.19, 0.26)
FIN_EDGE = (0.10, 0.12, 0.17)
FIN_BELLY = (0.62, 0.65, 0.70)
LIP = (0.62, 0.62, 0.58)
MOUTH = (0.05, 0.04, 0.05)

# (y, half width, top height, bottom height, centre z); snout at -Y
PROF = ef.Profile([
    (-0.80, 0.040, 0.030, 0.040, -0.020),
    (-0.77, 0.100, 0.068, 0.078, -0.020),
    (-0.68, 0.148, 0.108, 0.115, -0.012),
    (-0.54, 0.180, 0.150, 0.152, -0.002),
    (-0.38, 0.190, 0.185, 0.178, 0.005),
    (-0.20, 0.176, 0.186, 0.168, 0.010),
    (-0.02, 0.140, 0.155, 0.135, 0.012),
    (0.18, 0.090, 0.102, 0.086, 0.015),
    (0.34, 0.054, 0.060, 0.050, 0.019),
    (0.46, 0.033, 0.040, 0.031, 0.024),
    (0.55, 0.019, 0.025, 0.017, 0.040),
    (0.61, 0.007, 0.011, 0.006, 0.066),
    (0.64, 0.001, 0.002, 0.001, 0.080),
], power=lambda y: 2.35 if y < -0.45 else 2.0)

Y_NECK = -0.52          # cranio-thoracic joint (painted suture)


def mouth_z(y):
    return PROF.CZ(y) - PROF.HB(y) * 0.15


def armour_end(a):
    """Back edge of the head + thoracic armour at body angle a: a smooth curve sweeping
    back and down from the nape to the ventral plates."""
    s = math.sin(a)
    return -0.345 - 0.065 * (1.0 - s) - 0.012 * math.cos(2 * a)


def armour_color(co, n):
    u, v = PROF.rel(co)
    c = nh.lerp(ARMOUR, ARMOUR_DARK, 0.5 * nh.smoothstep(-0.2, -0.9, v) + 0.25 * nh.smoothstep(0.2, 0.9, v))
    c = nh.lerp(c, ARMOUR_DARK, 0.3 * nh.smoothstep(0.1, 0.45, ef.mottle(co, 25.0, 3.0)))
    phi = ef.phi_of(PROF, co)
    seeds = [(-0.75, 0.3), (-0.66, 0.0), (-0.64, 0.7), (-0.72, 1.3), (-0.60, 1.7),
             (-0.44, 0.0), (-0.42, 0.9), (-0.44, 1.7), (-0.40, 2.4)]
    c = nh.lerp(c, SUTURE, 0.7 * ef.plates(seeds, co.y, phi, sy=1.0, sphi=0.06, width=0.010))
    c = nh.lerp(c, SUTURE, 0.9 * (1.0 - nh.smoothstep(0.004, 0.012, abs(co.y - (Y_NECK + 0.03 * abs(u))))))
    return c


def skin_color(co, u, v):
    return ef.countershade(v, BACK, FLANK, BELLY, co, BLOTCH, 0.35)


def armour_shell(mb, ny=20, na=32, grow=0.007):
    """Armour loft from the snout to a smooth per-angle back edge (open behind)."""
    bm = bmesh.new()
    rings = []
    for i in range(ny):
        t = 0.5 - 0.5 * math.cos(i / (ny - 1) * math.pi)
        if i == 0:
            rings.append([bm.verts.new(Vector((0, PROF.y0 - grow, PROF.CZ(PROF.y0))))])
            continue
        ring = []
        for k in range(na):
            a = k / na * math.tau
            y = PROF.y0 + (armour_end(a) - PROF.y0) * t
            ring.append(bm.verts.new(PROF.point(y, a, grow)))
        rings.append(ring)
    for ra, rb in zip(rings, rings[1:]):
        if len(ra) == 1:
            for k in range(na):
                bm.faces.new([ra[0], rb[(k + 1) % na], rb[k]])
        else:
            for k in range(na):
                j = (k + 1) % na
                bm.faces.new([ra[k], ra[j], rb[j], rb[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mb.add(bm, armour_color)


# ---------------------------------------------------------------- aerofoil fins

def _foil_half(c):
    """Half thickness (max 1 near c=0.3) of a NACA-style section, c from leading edge."""
    t = 0.2969 * math.sqrt(c) - 0.1260 * c - 0.3516 * c ** 2 + 0.2843 * c ** 3 - 0.1036 * c ** 4
    return max(t / 0.1003, 0.0) + 0.04


def _bez(p0, p1, p2, s):
    return tuple((1 - s) ** 2 * a + 2 * (1 - s) * s * b + s * s * c for a, b, c in zip(p0, p1, p2))


def foil(mb, root, e1, e2, lead, trail, thick, color, ns=10, nc=8):
    """Aerofoil fin. root: 3D origin; e1 = chord direction (leading -> trailing), e2 = span
    direction; lead(s), trail(s) -> (a, b) in that plane (a along e1, b along e2) for span
    s in 0..1 (both meet at the rounded tip, s=1). thick(s): max thickness there.
    color(s, c, co) -> rgb."""
    root, e1 = Vector(root), Vector(e1).normalized()
    e2 = Vector(e2)
    e2 = (e2 - e1 * e2.dot(e1)).normalized()
    nrm = e1.cross(e2)
    cs = [0.5 - 0.5 * math.cos(j / nc * math.pi) for j in range(nc + 1)]
    bm = bmesh.new()
    vcol = {}
    rings = []
    for i in range(ns + 1):
        s = i / ns
        s = 1 - (1 - s) ** 1.4       # more stations toward the tip
        la, lb = lead(s)
        ta, tb = trail(s)
        th = thick(s)
        ring = []
        loop = [(c, 1) for c in cs] + [(c, -1) for c in reversed(cs[1:-1])]
        for c, side in loop:
            a = la + (ta - la) * c
            b = lb + (tb - lb) * c
            p = root + e1 * a + e2 * b + nrm * side * 0.5 * th * _foil_half(c) * (1.0 - 0.9 * c ** 3)
            v = bm.verts.new(p)
            vcol[v] = color(s, c, p)
            ring.append(v)
        rings.append(ring)
    m = len(rings[0])
    for ra, rb in zip(rings, rings[1:]):
        for k in range(m):
            j = (k + 1) % m
            bm.faces.new([ra[k], ra[j], rb[j], rb[k]])
    # tip: a single point closes the last (tiny) section
    tip = bm.verts.new(sum((v.co for v in rings[-1]), Vector()) / m)
    vcol[tip] = vcol[rings[-1][0]]
    for k in range(m):
        bm.faces.new([rings[-1][k], rings[-1][(k + 1) % m], tip])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    table = {_key(v.co): c for v, c in vcol.items()}
    mb.add(bm, lambda co, n: table.get(_key(co), FIN))


def _key(co):
    return (round(co.x, 5), round(co.y, 5), round(co.z, 5))


def fin_paint(base=FIN, edge=FIN_EDGE, under=None):
    def fn(s, c, co):
        col = nh.lerp(base, edge, 0.6 * nh.smoothstep(0.55, 1.0, max(s, c)))
        if under is not None:
            col = nh.lerp(col, under, 0.5 * nh.smoothstep(0.0, -0.15, co.z))
        return col
    return fn


def crescent(span_len, lead_bow, trail_bow, chord0, sweep):
    """Swept, tapering fin outline: lead/trail functions in (chord, span) space.
    chord0: root chord; sweep: chordwise position of the tip; bows bend the edges
    (lead_bow > 0: convex leading edge; trail_bow > 0: concave trailing edge)."""
    tip = (sweep, span_len)

    def lead(s):
        a, b = _bez((0.0, 0.0), (sweep * 0.35 - lead_bow, span_len * 0.55), tip, s)
        return a, b

    def trail(s):
        return _bez((chord0, 0.0), (chord0 * 0.55 + sweep * 0.6 - trail_bow, span_len * 0.45), tip, s)
    return lead, trail


def build_fins(mb):
    up, back = Vector((0, 0, 1)), Vector((0, 1, 0))
    body = fin_paint()

    # tall, swept first dorsal fin (shark-like), base y -0.24 .. -0.02
    y0, y1 = -0.24, -0.02
    r = Vector((0, y0, PROF.top(y0) - 0.018))
    e1 = Vector((0, y1 - y0, PROF.top(y1) - PROF.top(y0)))
    lead, trail = crescent(0.25, 0.035, 0.07, y1 - y0, 0.27)
    foil(mb, r, e1, up, lead, trail, lambda s: 0.040 * (1 - s) + 0.006, body, ns=10, nc=8)

    # small second dorsal and anal fins near the tail
    y0, y1 = 0.30, 0.38
    r = Vector((0, y0, PROF.top(y0) - 0.010))
    lead, trail = crescent(0.045, 0.01, 0.01, y1 - y0, 0.08)
    foil(mb, r, Vector((0, 1, -0.10)), up, lead, trail, lambda s: 0.016 * (1 - s) + 0.004, body, ns=5, nc=6)
    y0, y1 = 0.27, 0.36
    r = Vector((0, y0, PROF.bot(y0) + 0.010))
    lead, trail = crescent(0.055, 0.01, 0.01, y1 - y0, 0.09)
    foil(mb, r, Vector((0, 1, 0.08)), -up, lead, trail, lambda s: 0.016 * (1 - s) + 0.004,
         fin_paint(FIN, FIN_EDGE), ns=5, nc=6)

    # forked tail: the upturned axis runs into the longer upper lobe
    yr = 0.44
    r = Vector((0, yr, PROF.top(yr) - 0.012))
    e1 = Vector((0, 1, 0.10))
    lead, trail = crescent(0.40, 0.04, 0.12, 0.26, 0.40)
    foil(mb, r, e1, Vector((0, 0.95, 1)), lead, trail, lambda s: 0.045 * (1 - s) ** 1.3 + 0.006, body,
         ns=12, nc=8)
    yr = 0.50
    r = Vector((0, yr, PROF.bot(yr) + 0.010))
    lead, trail = crescent(0.28, 0.03, 0.10, 0.20, 0.28)
    foil(mb, r, Vector((0, 1, -0.10)), Vector((0, 0.85, -1)), lead, trail,
         lambda s: 0.038 * (1 - s) ** 1.3 + 0.005, body, ns=10, nc=8)

    for s in (1, -1):
        # long scythe-shaped pectoral fins just behind the thoracic armour, low on the flank
        y = -0.40
        r = PROF.point(y, -0.62, -0.010)
        r.x *= s
        span = Vector((s * 0.75, 0.62, -0.55))
        lead, trail = crescent(0.38, 0.05, 0.08, 0.18, 0.30)
        foil(mb, r, Vector((s * 0.15, 1, 0.05)), span, lead, trail,
             lambda q: 0.045 * (1 - q) ** 1.2 + 0.006, fin_paint(FIN, FIN_EDGE, FIN_BELLY), ns=12, nc=8)
        # small pelvic fins
        y = 0.16
        r = PROF.point(y, -1.05, -0.006)
        r.x *= s
        lead, trail = crescent(0.085, 0.015, 0.02, 0.075, 0.10)
        foil(mb, r, Vector((s * 0.1, 1, 0.0)), Vector((s * 0.7, 0.6, -0.7)), lead, trail,
             lambda q: 0.020 * (1 - q) + 0.004, fin_paint(FIN, FIN_EDGE, FIN_BELLY), ns=6, nc=6)


def build():
    mb = nh.MeshBuilder()
    df.skin(mb, PROF, PROF.y0, PROF.y1, skin_color, ny=60, na=32)
    armour_shell(mb)
    build_fins(mb)
    for s in (1, -1):
        # long, smooth, bladeless jaw edge: a pale blunt lip running far back
        pts = []
        for k in range(8):
            y = -0.795 + 0.26 * k / 7
            z = mouth_z(y)
            best = min((abs(PROF.point(y, a).z - z), a) for a in [-math.pi / 2 + q / 80 * math.pi for q in range(81)])[1]
            p = PROF.point(y, best, 0.008)
            p.x *= s
            pts.append(p)
        mb.add(nh.tube(pts, [0.004, 0.008, 0.008, 0.008, 0.008, 0.007, 0.006, 0.003], sides=5,
                       scale_xy=(0.6, 1.0)), LIP)
    ef.mouth_line(mb, PROF, -0.795, -0.53, lambda y: mouth_z(y) + 0.012, MOUTH, r=0.005, grow=0.009)
    # small eyes, far forward
    ef.surface_eye(mb, PROF, -0.72, 0.45, 0.018, (0.85, -0.3, 0.4), iris=(0.60, 0.55, 0.35), ring=ARMOUR_DARK)
    return df.finish(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **df.PREVIEW)
