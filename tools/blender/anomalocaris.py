"""
Procedural Anomalocaris canadensis (Burgess Shale radiodont) for map colonies (Swim style).

Following Daley & Edgecombe 2014 and the Commons restorations (Jun, @ni075):
a head with a laterally elongated oval dorsal shield (H-element), paired
lateral P-elements and a ventral oral cone; large oval compound eyes on
short stalks at the rear corners of the head; a pair of long frontal
appendages of 14 podomeres held forward-down and curling at the tip, each
distal podomere with a pair of ventral endites alternating long and short;
3 pairs of small neck flaps and 13 pairs of overlapping, swept-back
swimming flaps (airfoil cross-section) giving an oval, spindle-shaped top
outline widest at the 3rd-5th flap; rows of dorsal setal blades; a tail fan
of three pairs of long upturned blades and a small terminal lobe.
Reddish pink with darker segment seams. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/anomalocaris.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Anomalocaris.fbx
"""

import math
import sys
from pathlib import Path

import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

BODY = (0.80, 0.36, 0.28)       # reddish pink-orange
BODY_DARK = (0.50, 0.17, 0.14)  # segment seams
BELLY = (0.94, 0.66, 0.52)
FLAP = (0.86, 0.46, 0.34)
FLAP_EDGE = (0.97, 0.74, 0.58)
APP = (0.78, 0.34, 0.26)
APP_DARK = (0.48, 0.16, 0.13)
SPINE = (0.98, 0.84, 0.66)
EYE = (0.05, 0.04, 0.05)
STALK = (0.74, 0.34, 0.26)

Y0, Y1, SEG = -0.55, 0.60, 13      # trunk start / end, 13 flap-bearing segments
HEAD_Y = -0.66


def width(t):
    """Trunk half-width, widest between the 3rd and 5th flap (t ~ 0.28)."""
    return 0.035 + 0.10 * math.exp(-((t - 0.28) / 0.45) ** 2)


def flap_len(t):
    return 0.10 + 0.18 * math.exp(-((t - 0.25) / 0.42) ** 2)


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
    """14 podomeres: reaches forward and down, the distal third curling down and back."""
    n = 14
    p = Vector((s * 0.05, HEAD_Y - 0.11, -0.04))
    pts, rad, joints = [p.copy()], [0.036], []
    for k in range(n):
        u = (k + 1) / n
        a = math.radians(-24 - 170 * u ** 3.2)      # pitch of this podomere (0 = straight forward)
        d = Vector((s * 0.3 * (1 - 1.6 * u), -math.cos(a), math.sin(a))).normalized()
        ln = 0.058 - 0.026 * u
        r = 0.034 * (1 - 0.62 * u) + 0.004
        mid = p + d * ln * 0.5
        p = p + d * ln
        pts += [mid, p]
        rad += [r, r * 0.82]
        joints.append((p - d * ln * 0.5, d, a, r, k))
    rad[-1] = 0.0

    def col(co, nrm):
        best = min(range(len(pts)), key=lambda i: (pts[i] - co).length_squared)
        dark = best % 2 == 0
        c = APP_DARK if dark else APP
        return nh.lerp(nh.lerp(c, BELLY, 0.25), c, nh.smoothstep(-0.5, 0.3, nrm.z))
    mb.add(nh.tube(pts, rad, sides=10, cap_start=True, cap_end=False), col)
    # paired ventral endites on the concave side, long and short alternating, each long one
    # with a small auxiliary spine
    for c, d, a, r, k in joints[1:-1]:
        inner = Vector((0, -math.cos(a - math.pi / 2), math.sin(a - math.pi / 2)))
        ln = (0.1 if k % 2 == 1 else 0.05) * (1 - 0.45 * k / n)
        for o in (-1, 1):
            side = Vector((o * 0.32, 0, 0))
            dd = (inner + side + d * 0.25).normalized()
            base = c + dd * r * 0.8
            tip = base + dd * ln
            mb.add(ec.spike(base, tip, r=0.0065 if k % 2 else 0.005, sides=4), SPINE, smooth=False)
            if k % 2 == 1:
                m = base.lerp(tip, 0.55)
                mb.add(ec.spike(m, m + (d * 0.7 + dd * 0.3).normalized() * ln * 0.28, r=0.0025, sides=3),
                       SPINE, smooth=False)


def build():
    mb = nh.MeshBuilder()
    seg = (Y1 - Y0) / SEG
    mb.add(ec.segmented_trunk(Y0 - 0.02, Y1, SEG, width, flat=0.5, sides=18, tip=0.02, pinch=0.9),
           ec.banded(BODY, BODY_DARK, BELLY, Y0, seg, amount=0.6))

    # head: rounded, wider than long; H-element shield on top, P-elements and oral cone below
    mb.add(nh.uv_ellipsoid((0, HEAD_Y, -0.005), (0.11, 0.12, 0.06), segments=18, rings=10),
           lambda co, n: nh.lerp(BELLY, BODY, nh.smoothstep(-0.5, 0.2, n.z)))
    mb.add(nh.uv_ellipsoid((0, HEAD_Y - 0.06, 0.035), (0.095, 0.06, 0.025), segments=16, rings=8),
           lambda co, n: nh.lerp(BODY, BODY_DARK, nh.smoothstep(0.75, 1.0, (co.x / 0.095) ** 2 + ((co.y - HEAD_Y + 0.06) / 0.06) ** 2)))
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid((s * 0.055, HEAD_Y - 0.06, -0.045), (0.032, 0.06, 0.016), segments=10, rings=6), BODY)
    mb.add(nh.uv_ellipsoid((0, HEAD_Y + 0.0, -0.06), (0.042, 0.042, 0.014), segments=14, rings=5),
           lambda co, n: nh.lerp(SPINE, BODY_DARK, nh.smoothstep(0.02, 0.04, (Vector((co.x, co.y - HEAD_Y, 0))).length)))

    # 3 pairs of small neck flaps under the head
    for k in range(3):
        for s in (-1, 1):
            f = foil_flap(0.075 + 0.012 * k, 0.04, 0.008, nu=4, nv=4, taper=0.7, sweep=0.02)
            nh.transform(f, Matrix.Rotation(math.radians(22), 4, "Z") @ Matrix.Rotation(math.radians(18), 4, "Y"))
            ec.mirror(f, s)
            nh.transform(f, Matrix.Translation((s * 0.08, HEAD_Y - 0.03 + k * 0.045, -0.035)))
            mb.add(f, FLAP)

    # 13 pairs of overlapping swimming flaps + dorsal setal blades
    for i in range(SEG):
        t = i / (SEG - 1)
        y = Y0 + (i + 0.5) * seg
        w = width(t)
        ln = flap_len(t)
        ripple = 6 * math.sin(i * 0.9)
        for s in (-1, 1):
            f = foil_flap(ln, seg * 1.9 * (1 - 0.2 * t), 0.018, nu=6, nv=5, taper=0.75,
                          sweep=0.05 * ln / 0.28, droop=0.012)
            nh.transform(f, Matrix.Rotation(math.radians(24 + 10 * t), 4, "Z") @
                         Matrix.Rotation(math.radians(10 + ripple), 4, "Y"))
            ec.mirror(f, s)
            nh.transform(f, Matrix.Translation((s * w * 0.85, y, -0.012)))
            mb.add(f, lambda co, n: nh.lerp(FLAP, FLAP_EDGE, nh.smoothstep(0.18, 0.38, abs(co.x))))
            b = foil_flap(ln * 0.42, 0.02, 0.005, nu=4, nv=3, taper=0.8, sweep=0.04)
            nh.transform(b, Matrix.Rotation(math.radians(48), 4, "Z") @ Matrix.Rotation(math.radians(-28), 4, "Y"))
            ec.mirror(b, s)
            nh.transform(b, Matrix.Translation((s * w * 0.4, y, w * 0.36)))
            mb.add(b, nh.lerp(BODY, FLAP, 0.5))

    # tail fan: three pairs of long blades spreading back and tilted up, small terminal lobe
    for s in (-1, 1):
        for k in range(3):
            b = foil_flap(0.25 - 0.02 * k, 0.075, 0.012, nu=6, nv=4, taper=0.4, sweep=0.03)
            nh.transform(b, Matrix.Rotation(math.radians(28 + 20 * k), 4, "Z") @ Matrix.Rotation(math.radians(-18 - 6 * k), 4, "Y"))
            ec.mirror(b, s)
            nh.transform(b, Matrix.Translation((s * 0.018, Y1 - 0.05 + 0.02 * k, 0.005)))
            mb.add(b, lambda co, n: nh.lerp(FLAP, FLAP_EDGE, nh.smoothstep(Y1 + 0.05, Y1 + 0.2, co.y)))
    t = foil_flap(0.08, 0.05, 0.01, nu=4, nv=4, taper=0.6)
    nh.transform(t, Matrix.Rotation(math.radians(90), 4, "Z") @ Matrix.Rotation(math.radians(-15), 4, "Y"))
    nh.transform(t, Matrix.Translation((0, Y1 - 0.01, 0.005)))
    mb.add(t, FLAP)

    for s in (-1, 1):
        appendage(mb, s)
        # large oval eyes on short stalks at the rear corners of the head
        e0 = Vector((s * 0.08, HEAD_Y + 0.05, 0.03))
        e1 = e0 + Vector((s * 0.08, -0.015, 0.03))
        mb.add(nh.tube([e0, e0.lerp(e1, 0.5) + Vector((0, 0, 0.008)), e1], [0.02, 0.017, 0.016], sides=8), STALK)
        mb.add(nh.uv_ellipsoid(e1 + Vector((s * 0.03, -0.005, 0.004)), (0.036, 0.052, 0.034), segments=14, rings=8), EYE)

    return ec.centre(mb.to_object("Anomalocaris", roughness=0.45))


if __name__ == "__main__":
    ec.export(build, "Anomalocaris")
