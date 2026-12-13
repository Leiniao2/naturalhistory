"""
Procedural Aegirocassis benmoulai (Early Ordovician hurdiid radiodont from the Fezouata
Biota of Morocco, about 480 million years ago; around 2 m long, one of the largest
animals of its time) for map colonies (Swim style).

A giant filter-feeding radiodont: a long, blade-like dorsal head carapace (the central
H-element) jutting forward over the head, with a pair of lateral carapace plates; small
stalked eyes; a pair of frontal appendages whose long endites carry dense rows of fine
auxiliary spines, a comb for sieving plankton; a body of eleven segments, each with two
pairs of swimming flaps - large ventral ones and smaller dorsal ones (evidence that
arthropod limbs combine two branches) - and a short tail. Reddish-brown (colour
conjectural). Faces -Y, pivot at the body centre.

Rebuilt (model-iterate): proportions from Van Roy et al. 2015 and the Wikipedia size chart -
head carapace ~0.49 of length, airfoil flaps, short comb-like frontal appendages.

Usage:
  blender --background --python tools/blender/aegirocassis_benmoulai.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AegirocassisBenmoulai.fbx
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

SHIELD = (0.50, 0.27, 0.19)
RIM = (0.82, 0.60, 0.45)
BODY = (0.56, 0.30, 0.22)
DARK = (0.34, 0.16, 0.12)
BELLY = (0.80, 0.60, 0.50)
FLAP = (0.66, 0.40, 0.30)
SPINE = (0.92, 0.82, 0.66)
EYE = (0.05, 0.04, 0.04)

# Proportions from Van Roy et al. 2015 (Nature 522:77) reconstruction and the Wikipedia size
# chart: total ~2 m; head (H-element) ~0.49 of length, a pointed lance-shaped blade whose rear half
# is ~0.45 of the length wide with the P-elements; trunk of 11 segments, each with a large
# ventral flap and a smaller dorsal flap; width across the front ventral flaps ~0.65 of length.
YF, YR = -1.00, -0.02          # H-element front tip and rear edge
ZT = 0.05                      # H-element base height
HW = 0.215                     # H-element max half-width
SEGS = 11
T0, T1 = -0.08, 0.98           # trunk


def foil_flap(length, width, thick, nu=8, nv=8, taper=0.7, sweep=0.0, tip_round=2.2, droop=0.0):
    """Lobe-shaped flap in the XY plane (root x=0, tip x=length, leading edge -Y), airfoil section."""
    bm = bmesh.new()

    def chord(u):
        return width * (taper + (1 - taper) * math.sin(math.pi * min(1.0, u * 1.25) * 0.5)) * \
            max(0.0, 1 - u ** tip_round) ** 0.5

    def prof(s):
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
                q = [v for k, v in enumerate(q) if v not in q[:k]]
                if len(q) < 3:
                    continue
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


def grid_shell(fn, nu, nv, thick):
    """Closed two-sided plate from fn(u, v) -> (point, normal) with thickness thick(u, v)."""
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
    for i in range(nu):
        bm.faces.new([bot[i][0], bot[i + 1][0], top[i + 1][0], top[i][0]])
        bm.faces.new([top[i][nv], top[i + 1][nv], bot[i + 1][nv], bot[i][nv]])
    for j in range(nv):
        bm.faces.new([top[0][j], top[0][j + 1], bot[0][j + 1], bot[0][j]])
        bm.faces.new([bot[nu][j], bot[nu][j + 1], top[nu][j + 1], top[nu][j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def hw(u):
    """H-element half-width along u (0 = front tip, 1 = rear): a long pointed lance, widest at the
    rear third, slightly narrowed at the rear edge."""
    return HW * math.sin(math.pi * 0.5 * min(1.0, u / 0.55)) ** 1.15 * (1 - 0.15 * nh.smoothstep(0.85, 1.0, u)) + 0.004


def h_element(u, v):
    xn = v * 2 - 1
    x = xn * hw(u)
    y = YF + u * (YR - YF)
    keel = 0.055 * max(0.0, 1 - abs(xn)) ** 1.3 * (0.3 + 0.7 * math.sin(math.pi * min(1.0, u * 1.1) * 0.5))
    z = ZT + keel + 0.03 * u - 0.025 * xn * xn * u + 0.04 * (1 - u) ** 3
    n = Vector((xn * 0.4, 0, 1.0)).normalized()
    return Vector((x, y, z)), n


def p_element(s):
    """Lateral plate: an oval hanging down the side of the rear head, splayed out a little."""
    tilt = math.radians(36)
    ya, yb = -0.44, -0.04

    def fn(u, v):
        y = ya + u * (yb - ya)
        uh = (y - YF) / (YR - YF)
        top = Vector((s * hw(uh) * 0.86, y, ZT + 0.01))
        h = 0.2 * math.sin(math.pi * u) ** 0.6 + 0.012
        d = Vector((s * math.sin(tilt), 0.0, -math.cos(tilt)))
        p = top + d * (v * h) + Vector((s * 0.12 * math.sin(math.pi * v) * h, 0, 0))
        n = Vector((s * math.cos(tilt), 0, math.sin(tilt)))
        return p, n
    return fn


def build():
    mb = nh.MeshBuilder()
    seg = (T1 - T0) / SEGS
    wfn = lambda t: 0.105 * (1 - 0.72 * t ** 1.2)
    mb.add(ec.segmented_trunk(T0, T1, SEGS, wfn, z_fn=lambda y: 0.01 - 0.02 * (y - T0), flat=0.72, sides=16, tip=0.012),
           ec.banded(BODY, DARK, BELLY, T0, seg, amount=0.5))
    for i in range(SEGS):
        t = i / (SEGS - 1)
        y = T0 + (i + 0.55) * seg
        r = wfn((i + 0.5) / SEGS)
        zc = 0.01 - 0.02 * (y - T0)
        for s in (-1, 1):
            # large ventral swimming flap, sloping down and swept back
            L = 0.24 * (1 - 0.68 * t ** 1.1) + 0.03
            f = foil_flap(L, seg * 1.55, 0.016, nu=7, nv=6, taper=0.75, sweep=0.06 * (L / 0.27), droop=0.015)
            nh.transform(f, Matrix.Rotation(math.radians(22), 4, "Y"))
            ec.mirror(f, s)
            nh.transform(f, Matrix.Translation((s * r * 0.85, y, zc - 0.02)))
            mb.add(f, lambda co, n: nh.lerp(FLAP, RIM, nh.smoothstep(0.12, 0.32, abs(co.x))))
            # smaller dorsal flap above it, raised a little
            Ld = L * 0.55
            fd = foil_flap(Ld, seg * 1.05, 0.012, nu=5, nv=5, taper=0.7, sweep=0.04 * (L / 0.27))
            nh.transform(fd, Matrix.Rotation(math.radians(-14), 4, "Y"))
            ec.mirror(fd, s)
            nh.transform(fd, Matrix.Translation((s * r * 0.7, y + 0.012, zc + 0.04)))
            mb.add(fd, lambda co, n: nh.lerp(BODY, FLAP, nh.smoothstep(0.08, 0.2, abs(co.x))))
    # head core under the carapace, and the oral cone
    mb.add(nh.uv_ellipsoid((0, -0.22, -0.02), (0.12, 0.26, 0.085), segments=16, rings=10), BELLY)
    mb.add(nh.uv_ellipsoid((0, -0.30, -0.10), (0.05, 0.05, 0.014), segments=12, rings=5), (0.85, 0.72, 0.6))
    shield = grid_shell(h_element, 26, 14, lambda u, v: 0.024 * (0.3 + 0.7 * math.sin(math.pi * v)) * (0.4 + 0.6 * u))
    mb.add(shield, lambda co, n: nh.lerp(SHIELD, RIM, nh.smoothstep(0.7, 0.97, abs(co.x) / hw(max(0.0, min(1.0, (co.y - YF) / (YR - YF)))))))
    for s in (-1, 1):
        pe = grid_shell(p_element(s), 14, 7, lambda u, v: 0.016 * (0.4 + 0.6 * math.sin(math.pi * u)))
        mb.add(pe, lambda co, n: nh.lerp(nh.lerp(SHIELD, RIM, 0.2), RIM, nh.smoothstep(-0.06, -0.18, co.z)))
        # stalked eyes behind the P-elements
        e = Vector((s * 0.165, -0.02, 0.03))
        mb.add(nh.tube([Vector((s * 0.10, -0.04, 0.02)), e], [0.022, 0.018], sides=8), BODY)
        mb.add(nh.uv_ellipsoid(e + Vector((s * 0.014, 0.004, 0)), (0.032, 0.03, 0.028), segments=12, rings=8), EYE)
        # frontal appendages: short shaft under the head, long endites hanging down as a comb
        b = Vector((s * 0.05, -0.36, -0.06))
        pts = kit.curve(b, b + Vector((s * 0.05, -0.07, -0.03)), b + Vector((s * 0.03, -0.15, -0.09)), 5)
        mb.add(nh.tube(pts, [0.026, 0.023, 0.02, 0.016, 0.012, 0.008], sides=8), DARK)
        for k in range(1, 6):
            p = pts[k]
            tip = p + Vector((-s * 0.03, 0.03, -0.17 * (1 - 0.1 * k)))
            mb.add(ec.spike(p, tip, r=0.006, sides=4), SPINE)
            for q in range(7):
                c = p.lerp(tip, 0.15 + q * 0.11)
                mb.add(ec.spike(c, c + Vector((0, 0.03, -0.01)), r=0.0022, sides=3), SPINE, smooth=False)
    # short pointed tail
    return ec.centre(mb.to_object("AegirocassisBenmoulai", roughness=0.45))


if __name__ == "__main__":
    ec.export(build, "AegirocassisBenmoulai")
