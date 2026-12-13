"""
Procedural low-poly Amplectobelua symbrachiata (Chengjiang radiodont).

Streamlined radiodont: a small head with a pair of large stalked eyes, an
oval sclerite on top; under it a pair of frontal appendages whose third
segment carries one enormous forward spine that closes against the rest of
the appendage like pincers (shown half open); eleven pairs of overlapping
swimming flaps tapering to the rear; a long tail of three pairs of narrow,
fringed blades and a pair of long streamer-like furcae. Dusky reddish brown
with pale flap margins. Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Amplectobelua.fbx
"""

import math
import sys

import bmesh
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

BODY = (0.56, 0.30, 0.24)
BODY_DARK = (0.36, 0.18, 0.15)
BELLY = (0.80, 0.60, 0.50)
FLAP = (0.66, 0.38, 0.30)
FLAP_EDGE = (0.88, 0.70, 0.56)
APP = (0.70, 0.42, 0.26)
SPINE = (0.92, 0.80, 0.60)
EYE = (0.06, 0.04, 0.04)

Y0, Y1, SEG = -0.36, 0.48, 11


def foil_flap(length, width, thick, nu=8, nv=8, taper=0.7, sweep=0.0, tip_round=2.2, droop=0.0):
    """Lobe-shaped swimming flap in the XY plane, root at x = 0, tip at x = length, leading edge
    toward -Y. Cross-section is an airfoil (rounded, thick leading edge thinning to a sharp trailing
    edge) and it thins toward the rounded tip, so it never reads as a flat card.
    width: chord at the widest point; taper: root chord fraction; sweep: tip moved +Y by this;
    droop: tip moved -Z by this (curved down)."""
    bm = bmesh.new()

    def chord(u):
        return width * (taper + (1 - taper) * math.sin(math.pi * min(1.0, u * 1.25) * 0.5)) * \
            max(0.0, 1 - u ** tip_round) ** 0.5

    def prof(s):  # s 0 = leading edge, 1 = trailing edge
        return 2.6 * math.sqrt(max(s, 0.0)) * (1 - s) ** 1.1

    top, bot = [], []
    for i in range(nu + 1):
        u = i / nu * 0.999
        c = chord(u)
        rt, rb = [], []
        for j in range(nv + 1):
            s = j / nv
            x = u * length
            y = (s - 0.4) * c + sweep * u * u
            z0 = -droop * u * u
            h = thick * prof(s) * (1 - 0.7 * u) * 0.5
            if j in (0, nv):
                v = bm.verts.new((x, y, z0))
                rt.append(v)
                rb.append(v)
            else:
                rt.append(bm.verts.new((x, y, z0 + h)))
                rb.append(bm.verts.new((x, y, z0 - h * 0.8)))
        top.append(rt)
        bot.append(rb)
    tipv = bm.verts.new((length, sweep, -droop))
    for i in range(nu):
        for j in range(nv):
            for g, flip in ((top, False), (bot, True)):
                q = [g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]]
                if len(set(q)) < 3:
                    continue
                q = [v for k, v in enumerate(q) if v not in q[:k]]
                try:
                    bm.faces.new(list(reversed(q)) if flip else q)
                except ValueError:
                    pass
    for j in range(nv):
        for g, flip in ((top, False), (bot, True)):
            tri = [g[nu][j], tipv, g[nu][j + 1]]
            if len(set(tri)) == 3:
                try:
                    bm.faces.new(list(reversed(tri)) if flip else tri)
                except ValueError:
                    pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def width(t):
    return 0.115 * (0.85 + 0.15 * math.sin(math.pi * min(1.0, t * 2.0))) * (1 - 0.62 * t ** 1.4) + 0.008


def podomere_col(base, period):
    def col(co, n):
        d = (co - base).length / period
        band = 1.0 - nh.smoothstep(0.0, 0.25, min(d % 1.0, 1.0 - d % 1.0))
        return nh.lerp(nh.lerp(APP, BELLY, nh.smoothstep(-0.6, 0.0, -n.z) * 0.3), BODY_DARK, band * 0.6)
    return col


def build():
    mb = nh.MeshBuilder()
    seg = (Y1 - Y0) / SEG
    mb.add(ec.segmented_trunk(Y0, Y1, SEG, width, flat=0.62, sides=16, tip=0.015, pinch=0.9),
           ec.banded(BODY, BODY_DARK, BELLY, Y0, seg, amount=0.55))
    # head with an oval dorsal sclerite
    mb.add(nh.uv_ellipsoid((0, Y0 - 0.09, 0.0), (0.1, 0.13, 0.07), segments=16, rings=10),
           lambda co, n: nh.lerp(BELLY, BODY, nh.smoothstep(-0.5, 0.2, n.z)))
    mb.add(nh.uv_ellipsoid((0, Y0 - 0.1, 0.045), (0.085, 0.1, 0.03), segments=16, rings=8),
           lambda co, n: nh.lerp(BODY_DARK, FLAP_EDGE, nh.smoothstep(0.7, 1.0, abs(co.x) / 0.085)))
    mb.add(nh.uv_ellipsoid((0, Y0 - 0.12, -0.06), (0.045, 0.045, 0.015), segments=12, rings=5), (0.85, 0.72, 0.6))
    # three pairs of slender, reduced neck flaps
    for k in range(3):
        for s in (-1, 1):
            f = foil_flap(0.09, 0.03, 0.008, nu=5, nv=4, taper=0.7, sweep=0.03)
            nh.transform(f, Matrix.Rotation(math.radians(20), 4, "Z") @ Matrix.Rotation(math.radians(30), 4, "Y"))
            ec.mirror(f, s)
            nh.transform(f, Matrix.Translation((s * 0.07, Y0 - 0.16 + k * 0.05, -0.04)))
            mb.add(f, FLAP)
    # 11 pairs of long, straight, swept-back flaps with dorsal setal blades above them
    for i in range(SEG):
        t = i / (SEG - 1)
        y = Y0 + (i + 0.5) * seg
        w = width(t)
        ln = 0.33 * (1 - 0.6 * t) + 0.05
        for s in (-1, 1):
            f = foil_flap(ln, seg * 1.75 * (1 - 0.25 * t), 0.016, nu=7, nv=6, taper=0.8, sweep=0.06 * ln / 0.38, droop=0.015)
            nh.transform(f, Matrix.Rotation(math.radians(20), 4, "Z") @ Matrix.Rotation(math.radians(10), 4, "Y"))
            ec.mirror(f, s)
            nh.transform(f, Matrix.Translation((s * w * 0.8, y, -0.012)))
            mb.add(f, lambda co, n: nh.lerp(FLAP, FLAP_EDGE, nh.smoothstep(0.2, 0.42, abs(co.x))))
            b = foil_flap(ln * 0.55, 0.022, 0.006, nu=5, nv=3, taper=0.8, sweep=0.05)
            nh.transform(b, Matrix.Rotation(math.radians(38), 4, "Z") @ Matrix.Rotation(math.radians(-22), 4, "Y"))
            ec.mirror(b, s)
            nh.transform(b, Matrix.Translation((s * w * 0.45, y, w * 0.5)))
            mb.add(b, FLAP_EDGE)
    # tail fan (three pairs of blades) and two long furcae (streamers)
    for s in (-1, 1):
        for k in range(3):
            b = foil_flap(0.13 + 0.02 * k, 0.03, 0.008, nu=5, nv=4, taper=0.6)
            nh.transform(b, Matrix.Rotation(math.radians(48 + 16 * k), 4, "Z") @ Matrix.Rotation(math.radians(8), 4, "Y"))
            ec.mirror(b, s)
            nh.transform(b, Matrix.Translation((s * 0.02, Y1 - 0.03 + 0.02 * k, 0.0)))
            mb.add(b, FLAP_EDGE)
        f0 = Vector((s * 0.012, Y1 + 0.02, 0.0))
        pts = kit_curve(f0, f0 + Vector((s * 0.05, 0.3, 0.02)), f0 + Vector((s * 0.13, 0.6, 0.1)), 8)
        mb.add(nh.tube(pts, [0.011 * (1 - k / 8) ** 0.8 for k in range(9)], sides=5), BODY_DARK)
    # frontal appendages: 3-podomere shaft, then a 12-podomere distal part curling down;
    # the 4th podomere carries the big forward spine that closes against the tip like a pincer
    for s in (-1, 1):
        b = Vector((s * 0.045, Y0 - 0.19, -0.02))
        sh = [b, b + Vector((s * 0.035, -0.05, -0.01)), b + Vector((s * 0.07, -0.1, -0.02))]
        p0 = sh[-1]
        dist = kit_curve(p0, p0 + Vector((s * 0.04, -0.22, 0.01)), p0 + Vector((s * 0.02, -0.2, -0.19)), 12)
        pts = sh[:-1] + dist
        rad = [0.036, 0.034] + [0.032 * (1 - 0.65 * k / 12) for k in range(13)]
        mb.add(nh.tube(pts, rad, sides=10), podomere_col(b, 0.04))
        for k in range(2, 12):
            p = dist[k]
            tan = (dist[k + 1] - dist[k - 1]).normalized()
            inner = Vector((0, 0.35, -1)).normalized()
            inner = (inner - tan * inner.dot(tan)).normalized()
            for a in (-1, 1):
                d = (inner + Vector((a * 0.35, 0, 0))).normalized()
                mb.add(ec.spike(p, p + d * 0.045 * (1 - 0.4 * k / 12), r=0.005, sides=4), SPINE)
        q = dist[1]
        mb.add(nh.tube([q, q + Vector((0, -0.06, -0.08)), q + Vector((-s * 0.01, -0.1, -0.17)), q + Vector((-s * 0.01, -0.1, -0.2))],
                       [0.02, 0.014, 0.006, 0.0], sides=8), SPINE)
        # short-stalked eyes at the rear corners of the head sclerite
        e0 = Vector((s * 0.07, Y0 - 0.05, 0.04))
        e1 = e0 + Vector((s * 0.05, -0.01, 0.015))
        mb.add(nh.tube([e0, e1], [0.018, 0.015], sides=8), BODY)
        mb.add(nh.uv_ellipsoid(e1 + Vector((s * 0.018, 0, 0)), (0.026, 0.03, 0.025), segments=12, rings=8), EYE)
    return ec.centre(mb.to_object("Amplectobelua", roughness=0.45))


def kit_curve(p0, p1, p2, n=6):
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(p0 * (1 - t) ** 2 + p1 * 2 * (1 - t) * t + p2 * t * t)
    return out


if __name__ == "__main__":
    ec.export(build, "Amplectobelua")
