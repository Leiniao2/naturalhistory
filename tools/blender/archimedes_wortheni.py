"""
Procedural Archimedes wortheni (Early Carboniferous fenestrate bryozoan colony, about 20 cm
tall) for map colonies (Fixed style).

The colony stands upright on a small holdfast on the sea floor: a thick, pale corkscrew
axis (a central column wound by a heavy screw thread, the part that fossilises as the famous
"Archimedes screw") from whose thread a thin, lacy frond spirals out as a stack of steep, upward-opening funnels
with frilled rims (NPS life restoration), the colony a slightly tapering column. The frond is
painted with radiating pale branches and darker window rows (the fine fenestrate mesh is left to
the baked normal map). Faces -Y,
pivot on the ground. Only the colony is modelled (no sea-floor patch).

Usage:
  blender --background --python tools/blender/archimedes_wortheni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Archimedes.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

NAME = "Archimedes"
AXIS = (0.86, 0.83, 0.74)
AXIS_DARK = (0.66, 0.62, 0.54)
STRAND = (0.88, 0.70, 0.62)
HOLE = (0.42, 0.26, 0.24)

H = 1.25          # axis height
Z0 = 0.06
PITCH = 0.17      # rise per turn
TURNS = (H - 0.12) / PITCH
R_AXIS = 0.045
R_THREAD = 0.095


def sheet(fn, nu, nv, th, colour):
    """Thin solid sheet from fn(u, v) -> (point, up) on a nu x nv grid."""
    bm = bmesh.new()
    top, bot = [], []
    for i in range(nu + 1):
        rt, rb = [], []
        for j in range(nv + 1):
            p, up = fn(i / nu, j / nv)
            rt.append(bm.verts.new(p + up * th * 0.5))
            rb.append(bm.verts.new(p - up * th * 0.5))
        top.append(rt)
        bot.append(rb)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new([top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]])
            bm.faces.new([bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j]])
    for i in range(nu):
        for j in (0, nv):
            bm.faces.new([top[i][j], bot[i][j], bot[i + 1][j], top[i + 1][j]])
    for j in range(nv):
        for i in (0, nu):
            bm.faces.new([top[i][j], top[i][j + 1], bot[i][j + 1], bot[i][j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def helix_point(a, r, rise=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, Z0 + 0.06 + a / math.tau * PITCH + rise))


def build():
    mb = nh.MeshBuilder()


    # holdfast roots and the central column
    for k in range(5):
        a = k * math.tau / 5
        mb.add(nh.tube([(0, 0, Z0 + 0.06), (math.cos(a) * 0.08, math.sin(a) * 0.08, Z0 + 0.01),
                        (math.cos(a) * 0.14, math.sin(a) * 0.14, Z0 - 0.01)], [0.025, 0.018, 0.008], sides=5), AXIS_DARK)
    mb.add(nh.tube([(0, 0, Z0 - 0.01), (0, 0, Z0 + H * 0.5), (0, 0, Z0 + H), (0, 0, Z0 + H + 0.03)],
                   [R_AXIS, R_AXIS, R_AXIS * 0.8, 0.0], sides=12), AXIS)

    amax = TURNS * math.tau

    # heavy screw thread
    def thread(u, v):
        a = u * amax
        r = R_AXIS * 0.8 + (R_THREAD - R_AXIS * 0.8) * v
        up = Vector((0, 0, 1))
        return helix_point(a, r, -0.01 * v), up
    nu = int(TURNS * 20)
    mb.add(sheet(thread, nu, 2, 0.05, AXIS),
           lambda co, n: nh.lerp(AXIS_DARK, AXIS, 0.5 + 0.5 * max(0.0, n.z)))

    # lacy frond spiralling out from the thread as a stack of steep, upward-opening funnels
    # (NPS life restoration; fronds ~55 deg off horizontal, each whorl overlapping the one above),
    # the colony a slightly tapering column, rims frilled
    def frond_r(a):
        t = a / amax
        return 0.30 * (1 - 0.28 * t) + 0.06

    def frond(u, v):
        a = u * amax
        frill = math.sin(a * 11.0) * v ** 3
        r = R_THREAD * 0.9 + (frond_r(a) - R_THREAD * 0.9) * v + 0.014 * frill
        rise = 0.24 * (frond_r(a) / 0.36) * (v ** 1.15) + 0.016 * frill
        tilt = Vector((-math.cos(a) * 0.8, -math.sin(a) * 0.8, 0.6)).normalized()
        return helix_point(a, r, rise - 0.015), tilt

    def net_col(co, n):
        """Fenestrate frond: pale strands (the branches radiate out from the axis) with darker
        window rows between them, kept coarse enough for vertex colours; the fine mesh is in the
        baked normal map. Inner frond near the thread a little darker (older, thicker)."""
        r = math.hypot(co.x, co.y)
        a = math.atan2(co.y, co.x)
        if r < R_THREAD * 1.05:
            return AXIS
        br = 0.5 + 0.5 * math.cos(a * 32.0)                      # radial branches
        rows = 0.5 + 0.5 * math.cos(r / 0.022 * math.tau)         # dissepiment rows
        hole = (1 - br) * (0.6 + 0.4 * rows)
        k = 0.92 + 0.08 * noise.noise(co * 25.0)
        c = nh.lerp(STRAND, HOLE, 0.55 * hole)
        c = nh.lerp(AXIS_DARK, c, nh.smoothstep(R_THREAD, R_THREAD * 2.2, r))
        return (c[0] * k, c[1] * k, c[2] * k)
    mb.add(sheet(frond, int(TURNS * 52), 9, 0.010, STRAND), net_col)

    obj = mb.to_object(NAME, roughness=0.65)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.25, 0.32, 0.30), views=((35, 20), (-90, 5), (10, 70)))
