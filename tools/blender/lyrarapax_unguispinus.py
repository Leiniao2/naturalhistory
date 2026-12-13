"""
Procedural Lyrarapax unguispinus (early Cambrian amplectobeluid radiodont, Chengjiang,
~6-8 cm; Cong et al. 2014).

The body outline is the "lyre" of the name: from above it is a broad bell or triangle.
A small head with an oval dorsal sclerite and a pair of eyes on long sideways stalks
sits on a narrow neck of four short segments with tiny flaps; then the first trunk flap
pair is hypertrophied - long, broad paddles sweeping back and down - and the following
ten pairs shrink sharply towards the rear, all swept airfoil lobes with rounded tips.
The tail ends in a small fan of three pairs of blades and a pair of long, thin furcal
streamers. The short frontal appendages are held raised and forward like antlers: two
shaft podomeres and a curling distal part whose first podomere bears a large endite with
several spines, the following ones alternating short endites ("unguispinus": claw
spines). Oral cone under the head. Dusky reddish brown with paler flap edges and ivory
spines (colour inferred). Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/lyrarapax_unguispinus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Lyrarapax.fbx
"""

import math
import sys
from pathlib import Path

import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

BODY = (0.56, 0.28, 0.26)
DARK = (0.32, 0.14, 0.14)
BELLY = (0.80, 0.60, 0.52)
FLAP = (0.66, 0.36, 0.32)
FLAP_EDGE = (0.92, 0.72, 0.62)
CLAW = (0.95, 0.88, 0.72)
EYE = (0.04, 0.03, 0.04)
EYE_RIM = (0.72, 0.26, 0.30)

NECK0, Y0, Y1, SEG = -0.36, -0.22, 0.30, 11      # neck start, trunk start / end, trunk flap pairs
HEAD_Y = -0.42


def width(t):
    """Trunk half-width: broad behind the neck, tapering to the tail."""
    return 0.085 * (1 - 0.72 * t ** 1.1) + 0.012


def flap_len(i):
    if i == 0:
        return 0.50                       # hypertrophied first pair
    t = i / (SEG - 1)
    return 0.40 * (1 - t) ** 1.15 + 0.06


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
    """Short antler-like frontal appendage: 2 shaft podomeres then 8 distal ones curling
    up and inward; the first distal podomere has a large multi-spined endite."""
    b = Vector((s * 0.035, HEAD_Y - 0.06, 0.0))
    pts, rad, joints = [b.copy()], [0.024], []
    p = b
    n = 10
    for k in range(n):
        u = (k + 1) / n
        pitch = math.radians(28 + 70 * u ** 1.5)          # rises, then curls up and back
        yaw = s * (0.55 - 0.65 * u)                       # out, then curving inward
        d = Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch))).normalized()
        ln = 0.032 - 0.012 * u
        q = p + d * ln
        pts.append(q)
        rad.append(0.022 * (1 - 0.6 * u) + 0.004)
        joints.append((p.lerp(q, 0.5), d, k))
        p = q
    rad[-1] = 0.0

    def col(co, nrm):
        best = min(range(len(pts)), key=lambda i: (pts[i] - co).length_squared)
        return DARK if best % 2 else BODY
    mb.add(nh.tube(pts, rad, sides=8), col)
    for c, d, k in joints[2:]:
        inner = Vector((-s, 0, 0)) - d * Vector((-s, 0, 0)).dot(d)
        inner.normalize()
        fwd = (inner * 0.5 + Vector((0, -0.4, -0.5))).normalized()
        if k == 2:                                          # big first endite with several spines
            e = kit_curve(c, c + fwd * 0.07, c + fwd * 0.12 + d * 0.03, n=5)
            mb.add(nh.tube(e, [0.009, 0.008, 0.0065, 0.005, 0.003, 0.0], sides=5), CLAW, smooth=False)
            for q in range(1, 5):
                m = e[q]
                mb.add(ec.spike(m, m + (d * 0.8 - fwd * 0.2).normalized() * 0.03, r=0.003, sides=3), CLAW, smooth=False)
        else:
            L = 0.05 if k % 2 == 1 else 0.025
            mb.add(ec.spike(c, c + (fwd + d * 0.3).normalized() * L, r=0.005, sides=4), CLAW, smooth=False)


def build():
    mb = nh.MeshBuilder()
    seg = (Y1 - Y0) / SEG
    # neck (4 short segments) + trunk as one segmented tube
    neck_w = lambda t: 0.052 + 0.035 * t       # noqa: E731
    mb.add(ec.segmented_trunk(NECK0, Y0, 4, neck_w, flat=0.7, sides=14, pinch=0.86),
           ec.banded(BODY, DARK, BELLY, NECK0, (Y0 - NECK0) / 4, amount=0.6))
    mb.add(ec.segmented_trunk(Y0 - 0.01, Y1, SEG, width, flat=0.6, sides=16, tip=0.012, pinch=0.9),
           ec.banded(BODY, DARK, BELLY, Y0, seg, amount=0.55))
    # head with oval dorsal sclerite and oral cone
    mb.add(nh.uv_ellipsoid((0, HEAD_Y, 0.0), (0.06, 0.07, 0.048), segments=16, rings=10),
           lambda co, n: nh.lerp(BELLY, BODY, nh.smoothstep(-0.5, 0.2, n.z)))
    mb.add(nh.uv_ellipsoid((0, HEAD_Y - 0.01, 0.034), (0.055, 0.06, 0.02), segments=16, rings=8),
           lambda co, n: nh.lerp(DARK, FLAP_EDGE, nh.smoothstep(0.75, 1.0, abs(co.x) / 0.055)))
    mb.add(nh.uv_ellipsoid((0, HEAD_Y + 0.005, -0.045), (0.03, 0.03, 0.01), segments=12, rings=5), (0.86, 0.74, 0.62))

    # tiny neck flaps
    for k in range(4):
        y = NECK0 + (k + 0.5) * (Y0 - NECK0) / 4
        for s in (-1, 1):
            f = foil_flap(0.05 + 0.008 * k, 0.03, 0.007, nu=4, nv=3, taper=0.7, sweep=0.02)
            nh.transform(f, Matrix.Rotation(math.radians(25), 4, "Z") @ Matrix.Rotation(math.radians(25), 4, "Y"))
            ec.mirror(f, s)
            nh.transform(f, Matrix.Translation((s * neck_w(k / 3) * 0.8, y, -0.015)))
            mb.add(f, FLAP)
    # 11 trunk flap pairs: hypertrophied first pair, then sharply decreasing
    for i in range(SEG):
        t = i / (SEG - 1)
        y = Y0 + (i + 0.5) * seg
        w = width(t)
        ln = flap_len(i)
        chord = seg * (2.8 if i == 0 else 2.3 * (1 - 0.25 * t))
        back = 32 + 26 * t ** 0.8 + (4 if i == 0 else 0)
        for s in (-1, 1):
            f = foil_flap(ln, chord, 0.016, nu=8, nv=6, taper=0.8, sweep=0.17 * ln / 0.4, droop=0.05 * ln / 0.4)
            nh.transform(f, Matrix.Rotation(math.radians(back), 4, "Z") @ Matrix.Rotation(math.radians(14), 4, "Y"))
            ec.mirror(f, s)
            nh.transform(f, Matrix.Translation((s * w * 0.8, y, -0.012 + 0.004 * i)))
            mb.add(f, lambda co, n: nh.lerp(FLAP, FLAP_EDGE, nh.smoothstep(0.18, 0.40, abs(co.x))))
    # tail fan (three pairs of small blades) and a pair of long thin furcae
    for s in (-1, 1):
        for k in range(3):
            b = foil_flap(0.08 + 0.015 * k, 0.03, 0.008, nu=5, nv=4, taper=0.6)
            nh.transform(b, Matrix.Rotation(math.radians(50 + 14 * k), 4, "Z") @ Matrix.Rotation(math.radians(-6), 4, "Y"))
            ec.mirror(b, s)
            nh.transform(b, Matrix.Translation((s * 0.012, Y1 - 0.03 + 0.017 * k, 0.0)))
            mb.add(b, FLAP_EDGE)
        f0 = Vector((s * 0.008, Y1 + 0.01, 0.0))
        pts = kit_curve(f0, f0 + Vector((s * 0.03, 0.2, 0.01)), f0 + Vector((s * 0.08, 0.4, 0.06)), 8)
        mb.add(nh.tube(pts, [0.008 * (1 - k / 8) ** 0.8 + 0.001 for k in range(8)] + [0.0], sides=5), DARK)

    for s in (-1, 1):
        appendage(mb, s)
        # eyes on long sideways stalks
        e0 = Vector((s * 0.045, HEAD_Y + 0.03, 0.02))
        e1 = e0 + Vector((s * 0.11, -0.01, 0.02))
        mb.add(nh.tube([e0, e0.lerp(e1, 0.5) + Vector((0, 0, 0.006)), e1], [0.014, 0.012, 0.012], sides=8), BODY)
        c = e1 + Vector((s * 0.02, -0.004, 0.002))
        mb.add(nh.uv_ellipsoid(c, (0.03, 0.036, 0.03), segments=14, rings=8),
               lambda co, n, s=s: EYE if n.x * s > 0.1 or n.y < -0.5 else EYE_RIM)
    return ec.centre(mb.to_object("Lyrarapax", roughness=0.45))


if __name__ == "__main__":
    ec.export(build, "Lyrarapax")
