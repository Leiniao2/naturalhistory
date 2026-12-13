"""
Procedural Stylonurus powriensis for the map: a large stylonurine eurypterid ("sea
scorpion") from the Early Devonian (Lochkovian, about 415 million years ago) of
Scotland, over a metre long.

Unlike the swimming pterygotids it had no swimming paddles: it was a stilt-legged
walker of the bottom. A raised, rounded, near-semicircular head shield with the eyes set
close together near its centre; small chelicerae; four pairs of long, slender, spineless
walking legs, the last two pairs enormously long and reaching far behind the body; a
slender segmented abdomen; and a long, thin, spike-like telson.

Built with nh_sil_eurypterid.py in its walking (ground) pose, then re-centred for the
Swim style. Colours are unknown: muted grey-brown with paler segment rims. Faces -Y,
pivot at the body centre.

Usage:
  blender --background --python tools/blender/stylonurus_powriensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Stylonurus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
import nh_sil_eurypterid as eu  # noqa: E402

# Proportions from Hall's dorsal restoration (Eurypterida of New York) and the
# S. powriensis fossils (Woodward 1866-78, Pl. XXI): prosoma ~17 % of the length to the
# telson tip, preabdomen ~38 %, postabdomen ~20 %, telson ~25 %; preabdomen up to ~1.45x
# as wide as the prosoma. Legs II-IV short, V long, VI longest, reaching the telson.
SPEC = eu.Spec(
    name="Stylonurus",
    mode="swim",
    y_front=-0.60, y_pro=-0.30, pro_wf=0.17, pro_wb=0.20, pro_round=0.50, pro_h=0.075,
    pre_len=0.66, pre_w=[0.215, 0.24, 0.255, 0.255, 0.24, 0.21, 0.165], pre_h=0.085,
    post_len=0.36, post_w=[0.11, 0.095, 0.085, 0.078, 0.072], post_round=0.85,
    telson="spike", telson_len=0.46, telson_w=0.030,
    eye="kidney", eye_x=0.30, eye_y=0.42, eye_size=0.85, chelicera="small",
    legs=[],
    shell=(0.34, 0.30, 0.25), shell_dark=(0.18, 0.16, 0.13), rim=(0.64, 0.58, 0.48),
    under=(0.56, 0.50, 0.40), leg=(0.40, 0.34, 0.27), leg_dark=(0.24, 0.20, 0.16), spine=(0.70, 0.62, 0.50),
)

FOOT_Z = -0.20     # ground level below the body axis: the body is carried well off the bottom


def round_segment(y0, y1, w0, w1, h0, h1, flat, rings=5, sides=20):
    """eu.segment with an elliptical (not superellipse) section and a small rear flare,
    so the abdomen reads round from the front, not slab-sided."""
    bm = bmesh.new()
    loops = []
    sides = max(sides, 24)
    y0 -= 0.025                          # more overlap: smooth, imbricating outline
    w0 = max(w0, w1 * 0.97)
    for i in range(rings + 1):
        t = i / rings
        y = y0 + (y1 - y0) * t
        ww = w0 + (w1 - w0) * nh.smoothstep(0.0, 1.0, t)
        hh = h0 + (h1 - h0) * t
        if t > 0.75:
            k = 1.0 + 0.03 * math.sin((t - 0.75) / 0.25 * math.pi * 0.5)
            ww *= k
            hh *= k
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            c, sn = math.cos(a), math.sin(a)
            x = ww * math.copysign(abs(c) ** 0.95, c)
            zz = hh * math.copysign(abs(sn) ** 0.95, sn) * (1.0 if sn > 0 else flat)
            ring.append(bm.verts.new((x, y, zz)))
        loops.append(ring)
    for a, bb in zip(loops, loops[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], bb[j], bb[k]])
    bm.faces.new(list(reversed(loops[0])))
    bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def leg(mb, s, pts, r0, spines=0, spine_len=0.03, sides=8):
    n = len(pts) - 1
    radii = [r0 * (1.0 - 0.55 * i / n) for i in range(n)] + [0.0]
    eu.jointed(mb, s, pts, radii, spines=spines, spine_len=spine_len, sides=sides)


def stylonurus_legs(mb, b):
    s = b.s
    for sx in (-1, 1):
        def P(x, y, z):
            return Vector((sx * x, y, z))
        # II-IV: short, slender, a few small spines, splayed forward and out
        for fy, length, yaw in ((0.30, 0.34, -50), (0.48, 0.40, -28), (0.66, 0.46, -6)):
            y = s.y_front + b.L * fy
            a = math.radians(yaw)
            d = Vector((math.cos(a), math.sin(a), 0.0))
            base = P(b.pro_w(y) * 0.45, y, -0.03)
            def at(f, z):
                return base + Vector((sx * d.x, d.y, 0)) * length * f + Vector((0, 0, z))
            leg(mb, s, [base, at(0.30, 0.05), at(0.62, 0.06), at(0.86, -0.06), at(1.0, FOOT_Z + 0.03 - base.z),
                        at(1.04, FOOT_Z - base.z)], 0.020, spines=1, spine_len=0.03)
        # V: long, out and back, knee high above the body
        y = s.y_front + b.L * 0.82
        base = P(0.08, y, -0.03)
        leg(mb, s, [base, P(0.20, y + 0.02, 0.10), P(0.38, y + 0.14, 0.21), P(0.54, y + 0.42, 0.06),
                    P(0.60, y + 0.62, -0.12), P(0.60, y + 0.74, FOOT_Z)], 0.027, sides=9)
        # VI: the longest, out then straight back alongside the abdomen to the telson
        y = s.y_front + b.L * 0.96
        base = P(0.07, y, -0.03)
        leg(mb, s, [base, P(0.20, y + 0.05, 0.12), P(0.34, y + 0.28, 0.25), P(0.43, y + 0.66, 0.15),
                    P(0.44, y + 1.00, -0.04), P(0.41, y + 1.26, FOOT_Z + 0.02), P(0.39, y + 1.34, FOOT_Z)],
            0.030, sides=9)


def build():
    eu.segment = round_segment          # local swap: only while this script runs
    s = SPEC
    b = eu.Body(s)
    mb = nh.MeshBuilder()
    bm, col = eu.prosoma(b)
    mb.add(bm, col)
    prev = eu.preabdomen(mb, b)
    mb.add(eu.tail(b, prev), None)
    mb.add(nh.uv_ellipsoid((0, s.y_pro - b.L * 0.2, -0.035), (0.06, b.L * 0.3, 0.018), 10, 6), s.under)
    stylonurus_legs(mb, b)
    eu.chelicerae(mb, b)
    eu.eyes(mb, b)
    obj = mb.to_object(s.name, roughness=0.5)
    vs = obj.data.vertices
    zs = [v.co.z for v in vs]
    xs = [v.co.x for v in vs]
    ys = [v.co.y for v in vs]
    off = Vector((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -(min(zs) + max(zs)) / 2))
    for v in vs:
        v.co += off
    return obj


if __name__ == "__main__":
    nh.run(build, SPEC.name, **eu.VIEWS)
