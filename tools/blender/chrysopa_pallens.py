"""
Procedural green lacewing (Chrysopa pallens) in flight, for map swarms.

A delicate pale green insect: small head with big golden-copper compound eyes,
a row of tiny black spots on the face, long thread-like antennae swept forward,
a narrow thorax and a long slender abdomen. Four large oval wings are spread
flat, the forewings slightly longer and swept forward. Each wing is a clear,
faintly green see-through membrane (nh_model.WING_ALPHA) threaded with fine green
vein ribbons: an irregular net (nh_venation "net") of long veins forking toward the
margin, uneven crossveins and small cells, each wing its own. Thin pale legs hang
under the thorax.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/chrysopa_pallens.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GreenLacewing.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

BODY = (0.46, 0.74, 0.26)
BODY_PALE = (0.70, 0.86, 0.42)
STRIPE = (0.86, 0.90, 0.52)      # pale yellow dorsal line
SPOT = (0.04, 0.04, 0.03)
EYE = (0.78, 0.50, 0.14)
EYE_SHEEN = (0.96, 0.78, 0.38)
ANTENNA = (0.62, 0.66, 0.36)
LEG = (0.62, 0.80, 0.42)
MEMBRANE = (0.74, 0.82, 0.70)    # glassy, faintly green: see-through (nh_model.WING_ALPHA)
VEIN = (0.30, 0.52, 0.18)        # main veins: green, as in the living insect
VEIN_DARK = (0.30, 0.40, 0.22)   # crossveins: finer, duller

T_MEMBRANE, T_VEIN = 0.003, 0.006

HEAD = Vector((0.0, -0.255, 0.012))
THORAX = Vector((0.0, -0.165, 0.010))
ABD_START = Vector((0.0, -0.10, 0.004))
ABD_LEN = 0.28   # body : forewing about 0.8 (C. pallens body ~15 mm, forewing ~19 mm)


# ---------------------------------------------------------------- body

def build_head(mb):
    mb.add(nh.uv_ellipsoid(HEAD, (0.026, 0.026, 0.024), 10, 7), BODY_PALE)
    # small black facial spots
    for p in ((0.0, -0.022, 0.006), (0.010, -0.020, 0.012), (-0.010, -0.020, 0.012),
              (0.014, -0.016, -0.006), (-0.014, -0.016, -0.006), (0.006, -0.022, -0.012),
              (-0.006, -0.022, -0.012)):
        mb.add(nh.uv_ellipsoid(HEAD + Vector(p), (0.0042, 0.0042, 0.0042), 6, 4), SPOT)
    # mouthparts
    mb.add(nh.uv_ellipsoid(HEAD + Vector((0, -0.024, -0.014)), (0.010, 0.010, 0.008), 8, 6), BODY)
    # big hemispherical golden-copper eyes
    for s in (-1, 1):
        c = HEAD + Vector((s * 0.022, 0.0, 0.004))

        def eye_col(co, n, c=c):
            return nh.lerp(EYE, EYE_SHEEN, max(0.0, n.z) * 0.6 + max(0.0, -n.y) * 0.3)

        mb.add(nh.uv_ellipsoid(c, (0.017, 0.019, 0.019), 10, 7), eye_col)
    # long thread-like antennae, swept forward and out
    for s in (-1, 1):
        b = HEAD + Vector((s * 0.008, -0.018, 0.018))
        pts = [b, b + Vector((s * 0.03, -0.09, 0.035)), b + Vector((s * 0.075, -0.20, 0.05)),
               b + Vector((s * 0.12, -0.30, 0.045)), b + Vector((s * 0.15, -0.37, 0.03))]
        mb.add(nh.tube(pts, [0.0032, 0.0026, 0.0022, 0.0018, 0.0012], sides=4), ANTENNA)


def build_thorax(mb):
    def col(co, n):
        c = nh.lerp(BODY, BODY_PALE, max(0.0, -n.z) * 0.6)
        if n.z > 0.5 and abs(co.x) < 0.006:
            c = STRIPE
        return c

    # pronotum (narrow neck plate), then the deeper wing-bearing thorax
    mb.add(nh.uv_ellipsoid(HEAD.lerp(THORAX, 0.55), (0.019, 0.030, 0.018), 10, 8), col)
    mb.add(nh.uv_ellipsoid(THORAX + Vector((0, 0.02, 0.0)), (0.030, 0.060, 0.032), 14, 10), col)


def build_abdomen(mb):
    n_seg = 9
    steps = n_seg * 2
    pts, radii = [], []
    for i in range(steps + 1):
        t = i / steps
        pts.append(ABD_START + Vector((0.0, t * ABD_LEN, -0.02 * t * t)))
        phase = (t * n_seg) % 1.0
        pinch = 1.0 - 0.10 * (1.0 - min(phase, 1.0 - phase) * 2.0) ** 4
        r = 0.020 + 0.004 * math.sin(min(1.0, t / 0.6) * math.pi) - 0.010 * nh.smoothstep(0.7, 1.0, t)
        radii.append(r * pinch)
    radii[-1] = 0.004

    def col(co, n):
        c = nh.lerp(BODY, BODY_PALE, max(0.0, -n.z) * 0.7)
        if n.z > 0.6 and abs(co.x) < 0.005:
            c = STRIPE
        return c

    mb.add(nh.tube(pts, radii, sides=8, scale_xy=(1.0, 0.9)), col)


def build_legs(mb):
    for pair in range(3):
        for s in (-1, 1):
            hip = THORAX + Vector((s * 0.016, -0.025 + pair * 0.03, -0.026))
            knee = hip + Vector((s * 0.040, -0.010 + pair * 0.018, -0.030))
            foot = knee + Vector((s * 0.010, 0.010 + pair * 0.025, -0.055))
            mb.add(nh.tube([hip, knee], [0.0042, 0.0034], sides=4), LEG)
            mb.add(nh.tube([knee, foot], [0.0030, 0.0015], sides=4), LEG)


# ---------------------------------------------------------------- wings

def v2(p):
    return Vector((p[0], p[1]))


def slab(outline2d, thickness):
    return nh.flat_panel([(p[0], p[1], 0.0) for p in outline2d], thickness)


def ribbon(points, w0, w1, thickness):
    """Tapered flat strip along a 2D polyline (a wing vein): a top and a bottom sheet only."""
    pts = []
    for p in points:
        if not pts or (v2(p) - pts[-1]).length > 1e-6:
            pts.append(v2(p))
    bm = bmesh.new()
    rows = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        nrm = Vector((-d.y, d.x))
        w = w0 + (w1 - w0) * i / max(len(pts) - 1, 1)
        l, r = p + nrm * w, p - nrm * w
        rows.append([bm.verts.new((q.x, q.y, z)) for q in (l, r) for z in (thickness / 2, -thickness / 2)])
    for (lt, lb, rt, rb), (lt2, lb2, rt2, rb2) in zip(rows, rows[1:]):
        bm.faces.new([lt, rt, rt2, lt2])
        bm.faces.new([lb, lb2, rb2, rb])
    return bm


def wing_edges(length, chord, n=24):
    """Leading and trailing edges (x outward, -y forward) of a broad oval lacewing wing."""
    lead, trail = [], []
    for i in range(n + 1):
        t = i / n
        x = 0.012 + t * length
        # narrow base, broadest a little past the middle, round tip
        w = chord * (0.30 + 0.70 * math.sin(min(1.0, t / 0.55) * math.pi / 2))
        w *= math.sqrt(max(0.0, 1.0 - max(0.0, (t - 0.62) / 0.38) ** 2.2))
        lead.append((x, -w * 0.38 - 0.03 * t * t))
        trail.append((x, w * 0.62 - 0.03 * t * t))
    return lead, trail


def build_wing(length, chord, seed):
    """[(bmesh, colour, alpha)] for one right wing in wing space (root at the origin): a clear,
    faintly green see-through membrane (nh_model.WING_ALPHA) under an irregular net of fine green
    veins (nh_venation "net": the long veins forking toward the margin, uneven crossveins - the
    costal ladder, the stepped gradate rows - and small cells, not a ruled ladder)."""
    import nh_venation
    lead, trail = wing_edges(length, chord)
    outline = lead + trail[::-1][1:-1]
    back = trail[:-1] + [lead[-1]]

    def at(edge, x):
        for (x0, y0), (x1, y1) in zip(edge, edge[1:]):
            if x <= x1:
                t = 0.0 if x1 - x0 < 1e-9 else max(0.0, min(1.0, (x - x0) / (x1 - x0)))
                return y0 + (y1 - y0) * t
        return edge[-1][1]

    def pos(u, v):
        x = lead[0][0] + u * (lead[-1][0] - lead[0][0]) * 0.985
        f, b = at(lead, x), at(back, x)
        return (x, f + (b - f) * v)

    parts = [(slab(outline, T_MEMBRANE), MEMBRANE, nh.WING_ALPHA)]
    for pts, w in nh_venation.veins(pos, seed=seed, **dict(nh_venation.PRESETS["net"], cross=0.07), max_cross=400):
        if len(pts) > 6:  # long veins: every 6th sample is smooth enough, and keeps the swarm light
            pts = pts[:-1:6] + pts[-1:]
        width = 0.0021 * (0.35 + 0.65 * min(1.0, w))
        parts.append((ribbon([pos(u, v) for u, v in pts], width, width * 0.8, T_VEIN),
                      nh.lerp(VEIN_DARK, VEIN, min(1.0, w)), 1.0))
    return parts


def place(parts, mb, mirror, hinge, sweep_deg, dihedral_deg):
    m = (Matrix.Translation(Vector(hinge))
         @ Matrix.Rotation(math.radians(-dihedral_deg), 4, "Y")
         @ Matrix.Rotation(math.radians(sweep_deg), 4, "Z"))
    if mirror:
        m = Matrix.Scale(-1, 4, Vector((1, 0, 0))) @ m
    for bm, col, alpha in parts:
        nh.transform(bm, m)
        if mirror:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        mb.add(bm, col, smooth=False, alpha=alpha)


def build():
    mb = nh.MeshBuilder()
    build_head(mb)
    build_thorax(mb)
    build_abdomen(mb)
    build_legs(mb)
    for mirror in (False, True):  # each wing its own vein net
        place(build_wing(0.56, 0.20, 1 + 2 * mirror), mb, mirror,
              hinge=(0.018, -0.180, 0.030), sweep_deg=-12, dihedral_deg=8)
        place(build_wing(0.50, 0.17, 2 + 2 * mirror), mb, mirror,
              hinge=(0.018, -0.135, 0.026), sweep_deg=8, dihedral_deg=6)
    obj = mb.to_object("GreenLacewing", roughness=0.4)
    centre = Vector((0.0, (HEAD.y - 0.03 + ABD_START.y + ABD_LEN) / 2, 0.01))
    for v in obj.data.vertices:
        v.co -= centre
    return obj


# The larva ("aphid lion", species.json forms "larva"): about 8-10 mm, spindle-shaped and
# flattened, greyish-cream with paired reddish-brown dorsal bands, warty lateral tubercles
# carrying long bristles, a small head with long forward sickle jaws and three pairs of
# legs; the adult body is about 12-15 mm, so the larva is about 0.7 of the body (model body ~0.5).
LARVA = dict(length=0.38, segs=11, half_w=0.040, height=0.55,
             width=((0.0, 0.5), (0.25, 0.95), (0.45, 1.0), (0.8, 0.6), (1.0, 0.15)),
             col=(0.80, 0.74, 0.60), band=(0.62, 0.52, 0.40), belly=(0.85, 0.80, 0.68),
             spots=((-0.45, (0.55, 0.22, 0.14), 0.30), (0.45, (0.55, 0.22, 0.14), 0.30)),
             head_r=0.018, head_col=(0.72, 0.58, 0.38), mandibles=0.055, mandible_col=(0.50, 0.30, 0.15),
             mandible_spread=1.0, antennae=0.025, legs=0.05, leg_col=(0.78, 0.70, 0.55),
             setae=2, seta_len=0.022, seta_col=(0.85, 0.82, 0.74), tubercles=True, gloss=0.25)


if __name__ == "__main__" and "--larva" in sys.argv:
    import nh_b3_insects_living_kit as lk
    nh.run(lambda: lk.larva(LARVA, "GreenLacewingLarva"), "GreenLacewingLarva", **lk.GROUND_VIEWS)
elif __name__ == "__main__":
    nh.run(build, "GreenLacewing", background=(0.20, 0.28, 0.18), views=((35, 30), (0, 80), (-90, 8)))
