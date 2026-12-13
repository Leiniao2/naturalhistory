"""
Procedural Stanleycaris hirpex (Burgess Shale / Stephen Formation hurdiid radiodont,
body 1-8.3 cm without the tail; Moysiuk & Caron 2022).

Unlike most hurdiids it is streamlined like Anomalocaris: a small head (~15% of the
body) with a small oval dorsal H-element and no lateral P-elements; a large median
(third) eye on top of the head behind the H-element; a pair of big compound eyes on
stalks at the rear corners of the head; under the head a tetraradial oral cone and a
pair of rake-like frontal appendages of 14 podomeres held forward-down and curling
under, podomeres 3-7 each with one long, forward-curved blade (endite) fringed with
small spines, short endites on podomeres 2 and 9, inward-facing forked gnathites along
the top and claw-like spines at the tip. The trunk has 17 segments with broad,
overlapping, swept-back lateroventral swimming flaps (airfoil section, rounded tips)
giving a lozenge/spindle top outline widest at about 40% of the trunk (span ~0.45 of
the body length), and ends in 4 long, thin caudal filaments (~1/4 of the body).
Golden tan with reddish-brown segment seams and darker appendages (after the
Commons restorations by Jun, @ni075). Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Stanleycaris.fbx
"""

import math
import sys
from pathlib import Path

import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

BODY = (0.80, 0.60, 0.34)
BODY_DARK = (0.50, 0.24, 0.18)
BELLY = (0.92, 0.80, 0.60)
FLAP = (0.82, 0.62, 0.36)
FLAP_EDGE = (0.94, 0.82, 0.58)
APP = (0.56, 0.24, 0.24)
APP_DARK = (0.36, 0.13, 0.15)
SPINE = (0.86, 0.62, 0.56)
EYE = (0.05, 0.04, 0.05)
STALK = (0.66, 0.40, 0.28)
HEAD = (0.62, 0.30, 0.24)

Y0, Y1, SEG = -0.40, 0.56, 17      # trunk start / end, 17 flap-bearing segments
HEAD_Y = -0.50


def width(t):
    """Trunk half-width: spindle, widest at ~40%."""
    return 0.03 + 0.07 * math.exp(-((t - 0.32) / 0.42) ** 2)


def flap_len(t):
    return 0.05 + 0.23 * math.exp(-((t - 0.30) / 0.40) ** 2)


def foil_flap(length, chord_w, thick, nu=6, nv=5, taper=0.7, sweep=0.0, tip_round=2.2, droop=0.0):
    """Lobe-shaped flap in the XY plane, root at x = 0, tip at x = length, leading edge toward -Y,
    airfoil cross-section (thick rounded leading edge, thin trailing edge), rounded tip."""
    bm = bmesh.new()

    def chord(u):
        return chord_w * (taper + (1 - taper) * math.sin(math.pi * min(1.0, u * 1.25) * 0.5)) * \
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




def kit_curve(p0, p1, p2, n=6):
    return [p0 * (1 - i / n) ** 2 + p1 * 2 * (1 - i / n) * (i / n) + p2 * (i / n) ** 2 for i in range(n + 1)]


def appendage(mb, s):
    """14 podomeres: reaches forward and down, the distal half curling down and back like a rake."""
    n = 14
    p = Vector((s * 0.035, HEAD_Y - 0.08, -0.03))
    pts, rad, joints = [p.copy()], [0.026], []
    for k in range(n):
        u = (k + 1) / n
        a = math.radians(-8 - 150 * u ** 2.4)      # pitch (0 = straight forward)
        d = Vector((s * 0.25 * (1 - 1.6 * u), -math.cos(a), math.sin(a))).normalized()
        ln = 0.028 - 0.012 * u
        r = 0.024 * (1 - 0.6 * u) + 0.003
        mid = p + d * ln * 0.5
        p = p + d * ln
        pts += [mid, p]
        rad += [r, r * 0.84]
        joints.append((p - d * ln * 0.5, d, a, r, k))
    rad[-1] = 0.0

    def col(co, nrm):
        best = min(range(len(pts)), key=lambda i: (pts[i] - co).length_squared)
        c = APP_DARK if best % 2 == 0 else APP
        return nh.lerp(nh.lerp(c, SPINE, 0.2), c, nh.smoothstep(-0.5, 0.3, nrm.z))
    mb.add(nh.tube(pts, rad, sides=10, cap_start=True, cap_end=False), col)
    for c, d, a, r, k in joints:
        inner = Vector((0, -math.cos(a - math.pi / 2), math.sin(a - math.pi / 2)))   # ventral (concave) side
        outer = -inner
        # ventral endites: long rake blades on podomeres 3-7, short ones on 2 and 9
        if 2 <= k <= 6 or k in (1, 8):
            ln = (0.13 - 0.01 * (k - 2)) if 2 <= k <= 6 else 0.04
            dd = (inner - d * 0.1 + Vector((-s * 0.05, 0, 0))).normalized()
            base = c + dd * r * 0.7
            e = kit_curve(base, base + dd * ln * 0.6, base + dd * ln + d * ln * 0.35, n=5)
            mb.add(nh.tube(e, [0.009, 0.008, 0.0065, 0.005, 0.003, 0.0], sides=5), SPINE, smooth=False)
            if ln > 0.05:
                for q in range(4):
                    b = e[1 + q]
                    mb.add(ec.spike(b, b + d * ln * 0.16, r=0.0018, sides=3), SPINE, smooth=False)
        # dorsal gnathites: short inward-facing forked spines; claw spines distally
        if k <= 9:
            for o in (-1, 1):
                g0 = c + outer * r * 0.8
                mb.add(ec.spike(g0, g0 + (outer * 0.5 + Vector((-s * 0.8, 0, 0)) + d * 0.3 * o).normalized() * 0.016,
                                r=0.003, sides=3), SPINE, smooth=False)
        elif k < n - 1:
            g0 = c + outer * r * 0.8
            mb.add(ec.spike(g0, g0 + (outer * 0.6 + d * 0.8).normalized() * 0.025, r=0.0035, sides=4),
                   SPINE, smooth=False)
    tip = pts[-1]
    mb.add(ec.spike(tip - joints[-1][1] * 0.01, tip + joints[-1][1] * 0.03, r=0.004, sides=4), SPINE, smooth=False)


def build():
    mb = nh.MeshBuilder()
    seg = (Y1 - Y0) / SEG
    mb.add(ec.segmented_trunk(Y0 - 0.03, Y1, SEG, width, flat=0.62, sides=18, tip=0.012, pinch=0.9),
           ec.banded(BODY, BODY_DARK, BELLY, Y0, seg, amount=0.6))

    # small head: rounded capsule with a small oval H-element in front, no P-elements
    mb.add(nh.uv_ellipsoid((0, HEAD_Y, -0.005), (0.068, 0.085, 0.055), segments=18, rings=10),
           lambda co, n: nh.lerp(BELLY, HEAD, nh.smoothstep(-0.5, 0.2, n.z)))
    mb.add(nh.uv_ellipsoid((0, HEAD_Y - 0.045, 0.03), (0.05, 0.045, 0.018), segments=16, rings=8),
           lambda co, n: nh.lerp(HEAD, BODY_DARK, nh.smoothstep(0.7, 1.0, (co.x / 0.05) ** 2 + ((co.y - HEAD_Y + 0.045) / 0.045) ** 2)))
    # large median eye on top, behind the H-element
    mb.add(nh.uv_ellipsoid((0, HEAD_Y + 0.01, 0.045), (0.028, 0.03, 0.022), segments=14, rings=8), EYE)
    # oral cone
    mb.add(nh.uv_ellipsoid((0, HEAD_Y + 0.005, -0.058), (0.03, 0.03, 0.01), segments=14, rings=5),
           lambda co, n: nh.lerp(SPINE, BODY_DARK, nh.smoothstep(0.012, 0.028, Vector((co.x, co.y - HEAD_Y, 0)).length)))

    # 17 pairs of overlapping swimming flaps, held out and a little down
    for i in range(SEG):
        t = i / (SEG - 1)
        y = Y0 + (i + 0.5) * seg
        w = width(t)
        ln = flap_len(t)
        ripple = 5 * math.sin(i * 0.9)
        for s in (-1, 1):
            f = foil_flap(ln, seg * 2.3 * (1 - 0.25 * t), 0.014, nu=6, nv=5, taper=0.75,
                          sweep=0.06 * ln / 0.22, droop=0.01)
            nh.transform(f, Matrix.Rotation(math.radians(18 + 22 * t), 4, "Z") @
                         Matrix.Rotation(math.radians(26 + ripple), 4, "Y"))
            ec.mirror(f, s)
            nh.transform(f, Matrix.Translation((s * w * 0.85, y, -0.015)))
            mb.add(f, lambda co, n: nh.lerp(FLAP, FLAP_EDGE, nh.smoothstep(0.12, 0.28, abs(co.x))))

    # 4 long, thin caudal filaments
    for s in (-1, 1):
        for k in range(2):
            b0 = Vector((s * (0.006 + 0.008 * k), Y1 - 0.02, 0.004))
            dirv = Vector((s * (0.06 + 0.10 * k), 1.0, 0.10)).normalized()
            L = 0.30 - 0.04 * k
            pts = kit_curve(b0, b0 + dirv * L * 0.5, b0 + dirv * L + Vector((0, 0, 0.03)), n=8)
            mb.add(nh.tube(pts, [0.008 * (1 - i / 8) ** 0.8 + 0.001 for i in range(8)] + [0.0], sides=5),
                   lambda co, n: nh.lerp(BODY_DARK, FLAP, 0.4))

    for s in (-1, 1):
        appendage(mb, s)
        # big compound eyes on stalks at the rear corners of the head
        e0 = Vector((s * 0.05, HEAD_Y + 0.04, 0.02))
        e1 = e0 + Vector((s * 0.07, -0.005, 0.035))
        mb.add(nh.tube([e0, e0.lerp(e1, 0.5) + Vector((0, 0, 0.006)), e1], [0.014, 0.012, 0.011], sides=8), STALK)
        mb.add(nh.uv_ellipsoid(e1 + Vector((s * 0.024, -0.004, 0.004)), (0.03, 0.038, 0.03), segments=14, rings=8), EYE)

    return ec.centre(mb.to_object("Stanleycaris", roughness=0.45))


if __name__ == "__main__":
    ec.export(build, "Stanleycaris")
