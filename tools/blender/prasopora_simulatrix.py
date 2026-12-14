"""
Procedural Prasopora simulatrix (Late Ordovician trepostome bryozoan, eastern North
America) for the map (Fixed style).

A colonial "moss animal": a hemispherical to gumdrop-shaped calcareous colony a few
centimetres across, flat underneath where it rested on the sea floor, its surface
pitted with thousands of tiny tubes (zooecia), each home to a filter-feeding zooid,
and dotted with low, regularly spaced bumps (monticules). Several colonies side by
side. Tan-orange (colour conjectural). Built with nh_ord_shells.py.

Usage:
  blender --background --python tools/blender/prasopora_simulatrix.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PrasoporaSimulatrix.fbx (pivot on the sea floor, z = 0)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_ord_echino as ec  # noqa: E402
import nh_ord_shells as sh  # noqa: E402

# (centre, radius, height): "chocolate drop" colonies, H/D ~0.4-0.55
COLONIES = (((0.05, -0.25), 0.40, 0.40), ((-0.55, 0.38), 0.27, 0.22), ((0.52, 0.42), 0.22, 0.23))
TAN, DARK, MONT = (0.76, 0.56, 0.34), (0.48, 0.32, 0.18), (0.84, 0.68, 0.48)


def colony(mb, centre, R, H, seed):
    """Chocolate-drop colony: rounded crown, concave flanks flaring into a thin brim, a
    slightly concave wrinkled underside, and low monticules raised in the surface itself
    (no stuck-on balls)."""
    cx, cy = centre
    bm = bmesh.new()
    n_r, n_a = 16, 44
    off = Vector((seed * 3.1, seed * 1.7, 0.0))
    mont_n = max(6, int(2 * math.pi * R / 0.075))

    def mont(s, a):
        # monticules on a staggered polar lattice, ~0.075 apart
        ring = s * R / 0.075
        k = ring - round(ring)
        m = max(1, round(2 * math.pi * s * R / 0.075))
        ph = a / math.tau * m + 0.5 * (round(ring) % 2)
        q = ph - round(ph)
        return math.exp(-(k * k + q * q) / 0.045) * (round(ring) >= 1)

    top, bot = [], []
    for i in range(1, n_r + 1):
        s_ = i / n_r
        rt, rb = [], []
        for j in range(n_a):
            a = j / n_a * math.tau
            wob = 1.0 + 0.04 * noise.noise(Vector((math.cos(a), math.sin(a), 0)) * 1.5 + off)
            r = R * s_ * wob
            z = H * (1 - s_ ** 2.2) ** 1.6 + 0.012 + 0.014 * mont(s_, a) * (1 - s_ ** 4)
            zb = 0.004 + 0.02 * (1 - s_ ** 2) * (R / 0.4)
            rt.append(bm.verts.new((cx + r * math.cos(a), cy + r * math.sin(a), max(z, zb + 0.006))))
            rb.append(bm.verts.new((cx + r * math.cos(a), cy + r * math.sin(a), zb)))
        top.append(rt)
        bot.append(rb)
    ct = bm.verts.new((cx, cy, H + 0.012))
    cb = bm.verts.new((cx, cy, 0.004 + 0.02 * R / 0.4))
    for j in range(n_a):
        jj = (j + 1) % n_a
        bm.faces.new([ct, top[0][j], top[0][jj]])
        bm.faces.new([cb, bot[0][jj], bot[0][j]])
        for i in range(n_r - 1):
            bm.faces.new([top[i][j], top[i + 1][j], top[i + 1][jj], top[i][jj]])
            bm.faces.new([bot[i][jj], bot[i + 1][jj], bot[i + 1][j], bot[i][j]])
        bm.faces.new([top[-1][j], bot[-1][j], bot[-1][jj], top[-1][jj]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def col(co, n):
        d = Vector((co.x - cx, co.y - cy, 0))
        s_ = min(1.0, d.length / R)
        if n.z < -0.2:   # underside: concentric wrinkled epitheca
            return nh.lerp(DARK, TAN, 0.5 + 0.5 * math.cos(s_ * 40))
        pit = 0.5 + 0.5 * noise.noise(co * 70.0)
        c = nh.lerp(TAN, DARK, 0.45 * nh.smoothstep(0.55, 0.75, pit))
        return nh.lerp(c, MONT, 0.7 * mont(s_, math.atan2(d.y, d.x) % math.tau))
    mb.add(bm, col)


def build():
    mb = nh.MeshBuilder()
    for k, (c, r, h) in enumerate(COLONIES):
        colony(mb, c, r, h, k)
    obj = mb.to_object("PrasoporaSimulatrix", roughness=0.7)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "PrasoporaSimulatrix", **ec.VIEWS)
