"""
Procedural Mesolimulus walchi (Late Jurassic horseshoe crab, Solnhofen) for map colonies.

A horseshoe crab very like the living Limulus, about 10-20 cm long including the tail:
a broad, domed, horseshoe-shaped head shield (prosoma) with a central ridge and two
crescent compound eyes, a hinged, hexagonal rear shield (opisthosoma) with a fringe of
movable spines along each side, and a long, spike-like tail (telson). Solnhofen is famous
for a Mesolimulus fossilised at the end of its own trackway. Olive-brown carapace, paler
margins. Faces -Y, pivot at the body centre (Swim, on the seabed).

Usage:
  blender --background --python tools/blender/mesolimulus_walchi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Mesolimulus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
from mathutils import Vector  # noqa: E402

SHELL = (0.36, 0.30, 0.18)
RIM = (0.62, 0.54, 0.36)
DARK = (0.14, 0.12, 0.08)
EYE = (0.08, 0.07, 0.06)


def shell_col(cy, ry):
    def fn(co, n):
        r = math.hypot(co.x / 0.4, (co.y - cy) / ry)  # rim colour towards the margin
        c = nh.lerp(SHELL, RIM, nh.smoothstep(0.75, 0.98, r))
        if abs(co.x) < 0.02:
            c = nh.lerp(c, DARK, 0.4)
        return c
    return fn


def shield(outline, centre, h, rim=0.86, ridges=(), rings=10, lip=0.006, hinge=None, lift=0.0):
    """Low domed carapace over a closed, star-shaped outline [(x, y), ...] (seen from above, round
    centre): an elliptic dome rising from a thin flat marginal flange (rim .. 1), plus raised
    ridges [(x0, width, height)] running fore-aft; a nearly flat underside. hinge (y0, half width):
    along that straight rear edge the dome stays high instead of dropping to the flange (the
    prosoma is tallest at its hinge); lift raises the front of a shield toward its hinge."""
    cx, cy = centre
    bm = bmesh.new()
    n = len(outline)
    top, bot = [], []
    for k in range(rings + 1):
        rho = k / rings
        rt, rb = [], []
        for x, y in outline:
            px, py = cx + (x - cx) * rho, cy + (y - cy) * rho
            u = min(rho / rim, 1.0)
            if hinge:
                w = nh.smoothstep(hinge[0] - 0.05, hinge[0], y) * (1.0 - nh.smoothstep(hinge[1] - 0.06, hinge[1] + 0.04, abs(x)))
                u *= 1.0 - 0.5 * w
            z = h * (1.0 - u * u) ** 0.6 + lip * (1.0 - nh.smoothstep(rim, 1.0, rho))
            z += lift * (1.0 - nh.smoothstep(cy - 0.12, cy + 0.12, py))
            for x0, w, rh in ridges:
                z += rh * math.exp(-((abs(px) - x0) / w) ** 2) * (1.0 - u * u) ** 0.5
            rt.append(bm.verts.new((px, py, z)))
            rb.append(bm.verts.new((px, py, -lip * 0.8 * (1.0 - rho * rho))))
        top.append(rt)
        bot.append(rb)
    for rows, flip in ((top, False), (bot, True)):
        for k in range(rings):
            for i in range(n):
                q = [rows[k][i], rows[k][(i + 1) % n], rows[k + 1][(i + 1) % n], rows[k + 1][i]]
                if k == 0:
                    q = [rows[0][0], rows[1][(i + 1) % n], rows[1][i]]
                    if i:
                        continue
                    q = None
                if q:
                    bm.faces.new(q[::-1] if flip else q)
        # centre fan
        for i in range(n):
            f = [rows[0][0], rows[1][i], rows[1][(i + 1) % n]]
            bm.faces.new(f[::-1] if flip else f)
    for i in range(n):
        bm.faces.new([top[-1][i], bot[-1][i], bot[-1][(i + 1) % n], top[-1][(i + 1) % n]])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def smooth_loop(pts, n=2):
    for _ in range(n):
        out = []
        for i in range(len(pts)):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
            out += [(0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1), (0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1)]
        pts = out
    return pts


def build():
    mb = nh.MeshBuilder()
    # prosoma: horseshoe-shaped head shield, broad rounded front, straight hinge behind,
    # rear corners drawn out into genal spines; median + two lateral (eye) ridges
    half = [(0.0, -0.46), (0.17, -0.43), (0.3, -0.35), (0.38, -0.23), (0.41, -0.1), (0.4, 0.0), (0.37, 0.05),
            (0.27, 0.0), (0.12, -0.01), (0.0, -0.01)]
    out = half + [(-x, y) for x, y in reversed(half[1:-1])]
    mb.add(shield(smooth_loop(out), (0, -0.15), 0.11, ridges=((0.0, 0.02, 0.012), (0.19, 0.025, 0.014)),
                  hinge=(-0.02, 0.27)),
           shell_col(-0.19, 0.28))
    for sx in (1, -1):  # genal spines
        b = Vector((sx * 0.37, 0.03, 0.004))
        mb.add(kit.cone(b, b + Vector((sx * 0.01, 0.13, -0.002)), 0.018, sides=5), RIM)
    # opisthosoma: hexagonal, tapering, notched behind for the telson
    oh = [(0.0, -0.01), (0.12, -0.01), (0.24, 0.01), (0.23, 0.1), (0.18, 0.19), (0.1, 0.25), (0.04, 0.27), (0.0, 0.25)]
    oo = oh + [(-x, y) for x, y in reversed(oh[1:-1])]
    mb.add(shield(smooth_loop(oo, 1), (0, 0.11), 0.06, ridges=((0.0, 0.018, 0.01), (0.12, 0.02, 0.008)),
                  lift=0.06),
           shell_col(0.11, 0.16))
    # movable marginal spines, six a side
    for i in range(6):
        t = (i + 0.5) / 6
        y = 0.03 + t * 0.2
        x = 0.235 - 0.13 * t ** 1.4
        for sx in (1, -1):
            b = Vector((sx * x, y, 0.004))
            mb.add(kit.cone(b, b + Vector((sx * 0.045, 0.035, -0.004)), 0.009, sides=4), RIM, smooth=False)
    # telson: a long spike ~0.75x the shields (Solnhofen fossils)
    mb.add(nh.tube([(0, 0.24, 0.012), (0, 0.45, 0.008), (0, 0.65, -0.005), (0, 0.79, -0.02)], [0.022, 0.016, 0.009, 0.0], sides=6), SHELL)
    # compound eyes on the lateral ridges, crescent-shaped and flush
    for sx in (1, -1):
        mb.add(nh.ellipsoid((sx * 0.19, -0.17, 0.095), (0.016, 0.04, 0.012), subdivisions=2), EYE)
    # walking legs under the head shield, barely showing past its rim
    for i in range(5):
        for sx in (1, -1):
            b = Vector((sx * 0.06, -0.3 + i * 0.055, -0.01))
            mb.add(nh.tube([b, b + Vector((sx * 0.09, -0.01, -0.02)), b + Vector((sx * 0.14, 0.01, -0.04))], [0.012, 0.009, 0.004], sides=5), (0.45, 0.36, 0.22))
    return kit.finish(mb, "Mesolimulus", pivot="center", roughness=0.4)


if __name__ == "__main__":
    nh.run(build, "Mesolimulus", background=(0.04, 0.10, 0.13), views=((35, 35), (-90, 5), (0, 89)))
