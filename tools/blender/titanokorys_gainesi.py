"""
Procedural Titanokorys gainesi (Burgess Shale hurdiid radiodont, ~50 cm).

Dominated by an enormous, flattened, oval head shield (the dorsal carapace) drawn out
into a short point at the front, with a pair of smaller lateral shields along its sides and
eyes peeping out at the rear corners. Behind it a short, tapering body with small swimming
flaps and a few setal blades; under the shield's front a pair of short frontal limbs bear
long, comb-like rakes of spines. Dark reddish brown shield with a paler rim. Swim style:
pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/titanokorys_gainesi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Titanokorys.fbx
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

SHIELD = (0.46, 0.22, 0.16)
RIM = (0.80, 0.56, 0.40)
BODY = (0.58, 0.32, 0.24)
DARK = (0.34, 0.16, 0.12)
BELLY = (0.80, 0.60, 0.50)
FLAP = (0.66, 0.40, 0.30)
RAKE = (0.92, 0.82, 0.66)
EYE = (0.04, 0.03, 0.03)

# head carapace (Caron & Moysiuk 2021 reconstruction): H-element ~0.62 of body length, narrow
# pointed front, broad rear with eye notches; P-elements as big as the H-element, hanging
# down the sides like the walls of a tent and meeting under the front point.
YF, YR, ZT = -0.80, 0.30, 0.05
HW = 0.27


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


def grid_shell(fn, nu, nv, thick, close_u=False):
    """Two-sided surface from fn(u, v) -> (Vector point, Vector outward normal), u, v in 0..1.
    thick(u, v) gives the thickness; rims are joined so the plate is closed and has a rounded edge."""
    bm = bmesh.new()
    top, bot = [], []
    for i in range(nu + 1):
        rt, rb = [], []
        for j in range(nv + 1):
            p, n = fn(i / nu, j / nv)
            t = thick(i / nu, j / nv) * 0.5
            rt.append(bm.verts.new(p + n * t))
            rb.append(bm.verts.new(p - n * t))
        top.append(rt)
        bot.append(rb)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new([top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]])
            bm.faces.new([bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j], bot[i][j]])
    for i in range(nu):  # rims along v = 0 and v = 1
        bm.faces.new([bot[i][0], bot[i + 1][0], top[i + 1][0], top[i][0]])
        bm.faces.new([top[i][nv], top[i + 1][nv], bot[i + 1][nv], bot[i][nv]])
    for j in range(nv):  # rims along u = 0 and u = 1
        bm.faces.new([top[0][j], top[0][j + 1], bot[0][j + 1], bot[0][j]])
        bm.faces.new([bot[nu][j], bot[nu][j + 1], top[nu][j + 1], top[nu][j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def hw(u):
    return HW * math.sin(math.pi * 0.5 * min(1.0, u / 0.6)) ** 0.85 * (1 - 0.12 * max(0.0, u - 0.8) / 0.2) + 0.01


def h_element(u, v):
    xn = v * 2 - 1
    x = xn * hw(u)
    notch = math.exp(-((abs(xn) - 0.62) / 0.16) ** 2) * nh.smoothstep(0.82, 1.0, u)
    y = YF + u * (YR - YF) - 0.09 * notch
    dome = 0.1 * max(0.0, 1 - xn * xn) ** 0.55 * (0.45 + 0.55 * math.sin(math.pi * min(1.0, u * 1.3) * 0.5))
    z = ZT + dome + 0.06 * (1 - u) ** 4
    n = Vector((xn * 0.5, -0.15 * (1 - u), 1.0)).normalized()
    return Vector((x, y, z)), n


def p_element(s):
    tilt = math.radians(22)

    def fn(u, v):
        y = YF + 0.05 + u * 0.95
        uh = (y - YF) / (YR - YF)
        top = Vector((s * hw(uh) * 0.97, y, ZT + 0.0))
        h = 0.3 * math.sin(math.pi * u) ** 0.55 * (1 - 0.3 * u) + 0.02
        d = Vector((s * math.sin(tilt), 0.0, -math.cos(tilt)))
        p = top + d * (v * h) + Vector((s * 0.22 * math.sin(math.pi * v) * h - s * 0.25 * v ** 3 * h, 0, 0))
        n = Vector((s * math.cos(tilt), 0, math.sin(tilt)))
        return p, n
    return fn


def build():
    mb = nh.MeshBuilder()
    Y0, Y1, SEG = 0.12, 0.86, 9
    seg = (Y1 - Y0) / SEG
    mb.add(ec.segmented_trunk(Y0, Y1, SEG, lambda t: 0.12 * (1 - 0.62 * t), flat=0.75, sides=14, tip=0.02),
           ec.banded(BODY, DARK, BELLY, Y0, seg, amount=0.5))
    for i in range(SEG):
        t = i / (SEG - 1)
        y = Y0 + (i + 0.5) * seg
        for s in (-1, 1):
            f = foil_flap(0.15 * (1 - 0.5 * t) + 0.03, seg * 1.5, 0.014, nu=6, nv=6, taper=0.7, sweep=0.04, droop=0.02)
            nh.transform(f, Matrix.Rotation(math.radians(30), 4, "Y"))
            ec.mirror(f, s)
            nh.transform(f, Matrix.Translation((s * 0.09 * (1 - 0.55 * t), y, -0.02)))
            mb.add(f, lambda co, n: nh.lerp(FLAP, RIM, nh.smoothstep(0.1, 0.22, abs(co.x))))
    # tail fan of three pairs of setal blades
    for s in (-1, 1):
        for k in range(3):
            b = foil_flap(0.15 - 0.02 * k, 0.035, 0.008, nu=5, nv=4, taper=0.6)
            nh.transform(b, Matrix.Rotation(math.radians(62 + 12 * k), 4, "Z"))
            ec.mirror(b, s)
            nh.transform(b, Matrix.Translation((s * 0.015, Y1 - 0.03 + 0.015 * k, 0.0)))
            mb.add(b, RIM)
    # head core and oral cone under the carapace
    mb.add(nh.uv_ellipsoid((0, -0.25, -0.04), (0.15, 0.45, 0.1), segments=16, rings=10), BELLY)
    mb.add(nh.uv_ellipsoid((0, -0.5, -0.13), (0.05, 0.05, 0.015), segments=12, rings=5), (0.85, 0.72, 0.6))
    shield = grid_shell(h_element, 22, 16, lambda u, v: 0.02 * (0.35 + 0.65 * math.sin(math.pi * v)))
    mb.add(shield, lambda co, n: nh.lerp(SHIELD, RIM, nh.smoothstep(0.75, 0.97, abs(co.x) / hw(max(0.0, min(1.0, (co.y - YF) / (YR - YF)))))))
    for s in (-1, 1):
        pe = grid_shell(p_element(s), 16, 8, lambda u, v: 0.016 * (0.4 + 0.6 * math.sin(math.pi * u)))
        mb.add(pe, lambda co, n: nh.lerp(nh.lerp(SHIELD, RIM, 0.25), RIM, nh.smoothstep(-0.12, -0.24, co.z)))
        # stalked eyes in the notches at the rear corners of the H-element
        e = Vector((s * 0.2, YR - 0.06, ZT + 0.05))
        mb.add(nh.tube([e - Vector((s * 0.05, -0.02, 0.02)), e], [0.022, 0.02], sides=8), BODY)
        mb.add(nh.uv_ellipsoid(e + Vector((s * 0.012, 0.01, 0)), (0.038, 0.034, 0.034), segments=12, rings=8), EYE)
        # frontal limbs: five long endites with dense auxiliary spines (a rake)
        b = Vector((s * 0.06, -0.6, -0.1))
        pts = kit.curve(b, b + Vector((s * 0.05, -0.1, -0.02)), b + Vector((0.0, -0.18, -0.1)), 5)
        mb.add(nh.tube(pts, [0.03, 0.026, 0.022, 0.018, 0.014, 0.01], sides=8), DARK)
        for k in range(1, 6):
            p = pts[k]
            tip = p + Vector((-s * 0.13, 0.04, -0.05))
            mb.add(ec.spike(p, tip, r=0.006, sides=4), RAKE)
            for q in range(6):
                c = p.lerp(tip, 0.2 + q * 0.13)
                mb.add(ec.spike(c, c + Vector((0, 0.035, -0.018)), r=0.0025, sides=3), RAKE, smooth=False)
    return ec.centre(mb.to_object("Titanokorys", roughness=0.4))


if __name__ == "__main__":
    ec.export(build, "Titanokorys")
