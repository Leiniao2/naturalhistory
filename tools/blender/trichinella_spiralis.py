"""
Trichinella spiralis in its nurse cell: the tiny larva lies coiled like a spring inside a
pale, lemon-shaped capsule within a host's striated muscle (the host muscle is not modelled).
Shown as the capsule split open along its top, so the spiral larva is seen inside the
glassy cream wall. Drift style: pivot at the centre, faces -Y.

Output: Assets/Resources/Models/Species/TrichinellaCyst.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b3_nematodes_minor_worm as wm  # noqa: E402
from mathutils import Vector  # noqa: E402

WALL = (0.93, 0.88, 0.74)
WALL_IN = (0.80, 0.70, 0.52)
LARVA = (0.96, 0.93, 0.84)
TIP = (0.72, 0.60, 0.44)


def _capsule(L=0.40, W=0.24, wall=0.03, cut=0.065, nu=40, nphi=36):
    """Lemon-shaped nurse-cell capsule lathed about Y (pointed poles), sliced open by a level
    plane z = cut so the larva shows from above: outer skin, inner skin and a flat rim between.
    Both skins share one (row, column) grid; each row's ring is opened exactly at z = cut."""
    import bmesh

    def r_out(u):
        return W * max(0.0, 1 - u * u) ** 0.72 * (1 - 0.10 * u ** 4)

    Li = L - wall * 2.2

    def r_in(u):
        return max(r_out(u * Li / L) - wall, 0.0)

    us = [math.copysign(abs(-1 + 2 * i / nu) ** 0.85, -1 + 2 * i / nu) for i in range(nu + 1)]
    bm = bmesh.new()

    def grid(rf, length, inward):
        rows, opened = [], []
        for u in us:
            r = rf(u)
            p0 = math.acos(min(1.0, cut / r)) if r > 1e-6 else 0.0
            if inward:  # the cavity stays open to its ends: the wall thickens into the poles
                p0 = max(p0, 1.4 * max(0.0, 1 - r / (1.4 * cut)))
            opened.append(p0 > 1e-4)
            rows.append([bm.verts.new((r * math.sin(p0 + (math.tau - 2 * p0) * j / nphi), u * length,
                                       r * math.cos(p0 + (math.tau - 2 * p0) * j / nphi)))
                         for j in range(nphi + 1)])
        for i in range(nu):
            for j in range(nphi):
                q = [rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]]
                bm.faces.new(q[::-1] if inward else q)
        return rows, opened
    outer, op_o = grid(r_out, L, False)
    inner, _ = grid(r_in, Li, True)
    for i in range(nu):
        for j, flip in ((0, True), (nphi, False)):
            q = [outer[i][j], outer[i + 1][j], inner[i + 1][j], inner[i][j]]
            bm.faces.new(q[::-1] if flip else q)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
    bm.normal_update()
    return bm


def build():
    mb = nh.MeshBuilder()
    bm = _capsule()
    # outer skin pale cream, the inner cavity a warmer, darker glassy tone; tips slightly darker
    def wall_col(co, n):
        tip = max(0.0, abs(co.y) / 0.40 - 0.80) / 0.20
        inside = (n.x * co.x + n.z * co.z) < 0 or n.z > 0.9
        c = WALL_IN if inside else WALL
        return nh.lerp(c, TIP, min(1.0, tip))
    mb.add(bm, wall_col)
    # the larva: coiled flat like a watch spring (planispiral, ~2 turns) in the capsule's long
    # plane, the inner coils lifted a little where they press against the outer ones
    ctrl = []
    n = 40
    turns = 2.1
    for k in range(n + 1):
        t = k / n
        a = t * math.tau * turns
        s = 1.0 - 0.72 * t
        ctrl.append(Vector((math.cos(a) * 0.130 * s, math.sin(a) * 0.240 * s,
                            -0.035 + 0.035 * t)))
    wm.worm(mb, ctrl, lambda t: 0.029 * wm.taper(t, 0.04, 0.10, 0.55, 0.35),
            lambda t, co, n, k: wm.annuli(LARVA, k, 3, 0.93), rings=200, sides=10)
    return ec.centre(mb.to_object("TrichinellaCyst", roughness=0.3))


if __name__ == "__main__":
    nh.run(build, "TrichinellaCyst", background=(0.12, 0.08, 0.08), views=((35, 50), (-90, 10), (0, 85)))
