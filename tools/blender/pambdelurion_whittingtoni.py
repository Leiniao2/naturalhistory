"""
Procedural Pambdelurion whittingtoni (early Cambrian gilled lobopodian, Sirius Passet, Greenland).

A big (up to ~50 cm), soft, annulated, slightly flattened body; eleven pairs of broad lateral
swimming flaps overlapping along the sides, eleven pairs of short, stubby lobopod legs below
them, a small head with a ventral ring-shaped mouth of plates, and a pair of large, curved,
spiny frontal appendages held down and forward for grabbing prey. Pinkish brown with darker
annulations and paler flap edges. Swim style: pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/pambdelurion_whittingtoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Pambdelurion.fbx
"""

import math
import sys

import bmesh
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_edi_kit as kit  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

BODY = (0.66, 0.40, 0.34)
DARK = (0.42, 0.22, 0.20)
BELLY = (0.84, 0.66, 0.58)
FLAP = (0.72, 0.46, 0.38)
FLAP_EDGE = (0.92, 0.76, 0.64)
APP = (0.60, 0.32, 0.26)
SPINE = (0.95, 0.86, 0.70)
MOUTH = (0.30, 0.16, 0.12)
Y0, Y1, SEG = -0.5, 0.6, 11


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
    # narrow neck, widest in the front third, tapering to a blunt rear
    return 0.115 * (0.78 + 0.22 * math.sin(math.pi * min(1.0, t * 1.6))) * (1 - 0.6 * t ** 1.8) + 0.008


def build():
    mb = nh.MeshBuilder()
    trunk = ec.segmented_trunk(Y0, Y1, SEG * 2, width, z_fn=lambda y: 0.015 * math.cos((y - 0.05) * 2.6),
                               flat=1.0, sides=16, tip=0.02, pinch=0.92)
    mb.add(trunk, ec.banded(BODY, DARK, BELLY, Y0, (Y1 - Y0) / (SEG * 2), amount=0.45))
    # small head with the ventral oral cone (Omnidens-type ring of plates)
    mb.add(nh.uv_ellipsoid((0, Y0 - 0.04, -0.005), (0.075, 0.095, 0.06), segments=16, rings=10),
           lambda co, n: nh.lerp(BELLY, BODY, nh.smoothstep(-0.5, 0.2, n.z)))
    mb.add(nh.uv_ellipsoid((0, Y0 - 0.06, -0.05), (0.04, 0.04, 0.018), segments=14, rings=6), BELLY)
    mb.add(nh.uv_ellipsoid((0, Y0 - 0.06, -0.064), (0.024, 0.024, 0.008), segments=12, rings=5), MOUTH)
    seg = (Y1 - Y0) / SEG
    for i in range(SEG):
        t = i / (SEG - 1)
        y = Y0 + (i + 0.5) * seg
        w = width(t)
        ln = 0.2 * (1 - 0.5 * t) + 0.03
        for s in (-1, 1):
            f = foil_flap(ln, seg * 1.5, 0.018, nu=6, nv=6, taper=0.7, sweep=0.04, droop=0.03)
            nh.transform(f, Matrix.Rotation(math.radians(24), 4, "Y"))
            ec.mirror(f, s)
            nh.transform(f, Matrix.Translation((s * w * 0.8, y, -0.01)))
            mb.add(f, lambda co, n: nh.lerp(FLAP, FLAP_EDGE, nh.smoothstep(0.16, 0.3, abs(co.x))))
            kit.lobopod(mb, (s * w * 0.5, y, -w * 0.4), (s * 0.3, -0.1, -1), 0.065, 0.022, BELLY, claw=DARK, rings=3)
    # long, slender, annulated frontal appendages, paired spines on the inner (ventral) margin
    # and a few long terminal spines (Vinther et al. 2016; restorations by Nicholls and Jun)
    for s in (-1, 1):
        b = Vector((s * 0.04, Y0 - 0.1, 0.005))
        pts = kit.curve(b, b + Vector((s * 0.08, -0.32, 0.03)), b + Vector((s * 0.05, -0.46, -0.2)), 14)
        rad = [0.03 * (1 - 0.72 * k / 14) for k in range(15)]
        mb.add(nh.tube(pts, rad, sides=10), kit.ringed(APP, DARK, period=0.03, axis=1))
        for k in range(2, 14):
            p = pts[k]
            tan = (pts[k + 1] - pts[k - 1]).normalized()
            down = Vector((0, 0, -1))
            inward = Vector((-s, 0, 0))
            ln = 0.07 * (1 - 0.45 * k / 14)
            for a, r in ((0.55, 0.005), (-0.15, 0.004)):
                d = (down * 0.8 + inward * a - tan * 0.25).normalized()
                mb.add(ec.spike(p, p + d * ln, r=r, sides=4), SPINE)
        tip = pts[-1]
        tan = (pts[-1] - pts[-2]).normalized()
        for a, ln in ((-0.25, 0.17), (0.0, 0.22), (0.3, 0.15)):
            d = (tan + Vector((s * a, 0, 0))).normalized()
            q = kit.curve(tip, tip + d * ln * 0.5, tip + d * ln + Vector((0, 0.05, -0.04)), 5)
            mb.add(nh.tube(q, [0.006, 0.005, 0.004, 0.003, 0.002, 0.0], sides=4), SPINE)
        # the paired cluster of three short sensory spines between the appendages
        for a in (-0.4, 0.0, 0.4):
            r0 = Vector((s * 0.018, Y0 - 0.12, -0.02))
            mb.add(ec.spike(r0, r0 + Vector((s * 0.02 + a * 0.01, -0.05, -0.03 + a * 0.02)), r=0.004, sides=4), SPINE)
        # eyes unknown in Pambdelurion; small Kerygmachela-like eyes set into the head
        e = Vector((s * 0.05, Y0 - 0.085, 0.035))
        mb.add(nh.uv_ellipsoid(e, (0.009, 0.009, 0.008), segments=10, rings=6), (0.08, 0.05, 0.05))
    return ec.centre(mb.to_object("Pambdelurion", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Pambdelurion")
