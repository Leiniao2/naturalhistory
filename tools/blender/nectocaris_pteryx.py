"""
Procedural Nectocaris pteryx (Burgess Shale, ~5 cm; a possible early cephalopod relative).

After Smith & Caron 2010 (Nature 465:469) and the ROM restorations: a dorsoventrally flattened,
kite-shaped body, widest at the front third and tapering to a rounded point; a broad fin along
each side, continuous with the body (one lofted cross-section: lens-shaped body thinning into
the fins), its edge gently undulating, with fine transverse fin bars; a small head with a pair
of large eyes on short stalks, two long flexible tentacles reaching forward, and a short funnel
under the head. Pinkish purple with a pale dorsal midline and darker fin bars (colour inferred).
Swim style: pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/nectocaris_pteryx.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Nectocaris.fbx
"""

import math
import sys
from pathlib import Path

import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_edi_kit as kit  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.74, 0.40, 0.58)
STRIPE = (0.96, 0.78, 0.74)
FIN = (0.86, 0.56, 0.62)
RAY = (0.56, 0.26, 0.44)
TENT = (0.82, 0.48, 0.60)
EYE = (0.04, 0.03, 0.05)

Y_FRONT, Y_TAIL = -0.36, 0.52


def body_w(u):
    """Half-width of the fleshy body (no fins), u = 0 front .. 1 tail."""
    return 0.145 * (0.72 + 0.28 * math.sin(math.pi * min(1.0, u / 0.35) * 0.5)) * (1 - u ** 1.5) ** 0.85


def fin_w(u):
    """Width of each lateral fin beyond the body edge."""
    return 0.10 * math.sin(math.pi * min(1.0, (u + 0.04) / 1.04)) ** 0.7 * (1 - 0.35 * u)


def loft(stations, nx=26):
    """One closed lofted shell: each station a lens cross-section (body thinning into fins)."""
    bm = bmesh.new()
    loops = []
    for (y, hw, fw, th, wave) in stations:
        X = hw + fw
        top, bot = [], []
        for k in range(nx + 1):
            x = -X * math.cos(math.pi * k / nx)          # cosine spacing, dense at the fin edges
            ax = abs(x)
            if ax < hw:
                zb = th * math.sqrt(max(0.0, 1 - (ax / hw) ** 2)) ** 0.8
            else:
                zb = 0.0
            fin = th * 0.16 * max(0.0, 1 - (ax - hw * 0.7) / max(X - hw * 0.7, 1e-4)) if ax > hw * 0.7 else 0.0
            zt = max(zb, fin)
            und = wave * nh.smoothstep(hw * 0.8, X, ax)
            top.append((x, y, zt * 1.0 + und))
            bot.append((x, y, -zt * 0.75 + und))
        ring = top + list(reversed(bot[1:-1]))
        loops.append([bm.verts.new(p) for p in ring])
    n = len(loops[0])
    for a, b in zip(loops, loops[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new([a[k], a[j], b[j], b[k]])
    for ring, rev in ((loops[0], True), (loops[-1], False)):
        c = sum((v.co for v in ring), Vector()) / len(ring)
        cv = bm.verts.new(c)
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new([ring[j], ring[k], cv] if rev else [ring[k], ring[j], cv])
    return nh.outward(bm)


def colour(co, n):
    u = (co.y - Y_FRONT) / (Y_TAIL - Y_FRONT)
    hw = body_w(min(max(u, 0.0), 1.0))
    ax = abs(co.x)
    if ax > hw * 0.95:
        bar = nh.smoothstep(0.55, 1.0, math.sin(co.y * 150) * 0.5 + 0.5)
        return nh.lerp(FIN, RAY, 0.6 * bar)
    c = nh.lerp(STRIPE, BODY, nh.smoothstep(0.008, 0.03, ax))
    return c if n.z > -0.3 else nh.lerp(BODY, FIN, 0.4)


def build():
    mb = nh.MeshBuilder()
    st = []
    N = 40
    for i in range(N + 1):
        u = i / N
        y = Y_FRONT + (Y_TAIL - Y_FRONT) * u
        hw = max(body_w(u), 0.004)
        fw = max(fin_w(u), 0.0) if u > 0.015 else 0.0
        th = hw * 0.55
        wave = 0.02 * math.sin(u * math.tau * 2.2) * nh.smoothstep(0.0, 0.2, u)
        st.append((y, hw, fw, th, wave))
    mb.add(loft(st), colour)
    # small head in front of the body
    mb.add(nh.uv_ellipsoid((0, Y_FRONT - 0.04, 0.004), (0.065, 0.07, 0.048), segments=16, rings=10), BODY)
    for s in (-1, 1):
        # large eyes on short stalks, set out to the sides
        e0 = Vector((s * 0.035, Y_FRONT - 0.06, 0.018))
        e1 = e0 + Vector((s * 0.045, -0.015, 0.012))
        mb.add(nh.tube([e0, e1], [0.014, 0.011], sides=8), BODY)
        mb.add(nh.uv_ellipsoid(e1 + Vector((s * 0.018, -0.004, 0)), (0.026, 0.028, 0.025), segments=12, rings=8),
               lambda co, n, s=s: EYE if n.x * s > -0.2 else BODY)
        # two long, flexible tentacles (about half the body length), held forward and curving
        t0 = Vector((s * 0.022, Y_FRONT - 0.1, -0.006))
        pts = kit.curve(t0, t0 + Vector((s * 0.15, -0.2, 0.04)), t0 + Vector((s * 0.11, -0.44, -0.04)), 12)
        rad = [0.013 * (1 - 0.8 * k / 12) for k in range(13)]
        rad[-1] = 0.0
        mb.add(nh.tube(pts, rad, sides=7), TENT)
    # short funnel under the head, opening forward
    mb.add(nh.tube([(0, Y_FRONT + 0.08, -0.04), (0, Y_FRONT - 0.03, -0.045), (0, Y_FRONT - 0.08, -0.04)],
                   [0.018, 0.013, 0.011], sides=10, cap_end=False), RAY)
    return ec.centre(mb.to_object("Nectocaris", roughness=0.3))


if __name__ == "__main__":
    ec.export(build, "Nectocaris")
