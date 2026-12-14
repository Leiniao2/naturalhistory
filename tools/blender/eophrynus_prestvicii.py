"""
Procedural Eophrynus prestvicii (Late Carboniferous coal measures of England, an armoured
trigonotarbid arachnid; the XMT-scanned specimen BU 699 is 30 mm long, typical ~2 cm) for
map colonies (Ground style).

Rebuilt after Dunlop & Garwood 2014 (Acta Palaeontol. Pol. 59: 443-454, XMT model and the
Fig. 4 reconstruction): a sub-triangular, lobed carapace drawn out in front into a pointed
clypeus, with a median eye tubercle; short leg-like pedipalps; four pairs of long, slender
walking legs; a broad, domed, oval opisthosoma (max width ~half the body length) of nine
tergites, each with a row of six large tubercles near its rear edge (quartets on the
midline) among smaller ones; upward-pointing spines on the lateral plates of the middle
tergites and two pairs of terminal spines at the rear (tergites 8 and 9), a small pygidium
below. Colour unknown: dark red-brown cuticle with ochre tubercles (after laniatorid
harvestmen, as in the paper's reconstruction).

Built with nh_dev_arthro pieces (like palaeocharinus_rhyniensis.py). Faces -Y, pivot on
the ground.

Usage:
  blender --background --python tools/blender/eophrynus_prestvicii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Eophrynus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Matrix, Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_dev_arthro as ar  # noqa: E402

NAME = "Eophrynus"

BODY = (0.24, 0.11, 0.06)
DARK = (0.08, 0.04, 0.025)
RIM = (0.40, 0.22, 0.11)
LEG = (0.38, 0.19, 0.08)
LEG_TIP = (0.48, 0.28, 0.13)
TUB = (0.72, 0.52, 0.18)
EYE = (0.62, 0.10, 0.06)

BASE = 0.12          # underside height of the body above the ground
N_TERG = 9


def build():
    mb = nh.MeshBuilder()
    body_col = ar.glossy(BODY, DARK)

    # --- carapace: sub-triangular, widest at the back, drawn into a forward clypeus point
    c = Vector((0, -0.25, BASE + 0.04))
    cr = (0.16, 0.17, 0.05)

    def cara(n):
        return 0.55 if n.z < 0 else 1.0
    bm = nh.uv_ellipsoid(c, cr, 24, 10, deform=cara)
    for v in bm.verts:
        f = max(0.0, (c.y + 0.10 - v.co.y) / (cr[1] + 0.10))   # 0 at the back .. 1 at the front
        v.co.x = c.x + (v.co.x - c.x) * (1.0 - 0.80 * f ** 1.2)
        v.co.y -= 0.06 * f ** 2.5                                  # pull the front into a point
        # three lateral lobes: a soft scallop of the edge
        if abs(v.co.x) > 0.02:
            ph = (v.co.y - (c.y - cr[1])) / (cr[1] * 2) * 3.0
            v.co.x *= 1.0 + 0.05 * abs(math.sin(math.pi * ph))
    mb.add(bm, body_col)
    # median ridge and eye tubercle
    mb.add(nh.tube([c + Vector((0, 0.13, 0.035)), c + Vector((0, -0.18, 0.012))], [0.022, 0.010], sides=8), body_col)
    t = c + Vector((0, -0.03, 0.05))
    mb.add(nh.uv_ellipsoid(t, (0.026, 0.028, 0.018), 10, 6), body_col)
    for s in (-1, 1):
        mb.add(nh.ellipsoid(t + Vector((s * 0.012, -0.012, 0.010)), (0.009,) * 3, 1), EYE)
        # tubercles on the carapace lobes
        for (dx, dy) in ((0.09, 0.08), (0.06, -0.02), (0.035, -0.10), (0.11, 0.02)):
            mb.add(nh.ellipsoid(c + Vector((s * dx, dy, 0.035 - 0.12 * dx)), (0.011, 0.011, 0.008), 1), TUB)
        # chelicerae hanging beneath the clypeus
        mb.add(nh.uv_ellipsoid(c + Vector((s * 0.025, -0.17, -0.04)), (0.020, 0.028, 0.026), 8, 5),
               ar.glossy(RIM))

    # --- opisthosoma: a broad, domed oval, widest just behind its middle
    oc = Vector((0, 0.17, BASE + 0.05))
    orad = (0.25, 0.32, 0.12)
    shield = nh.uv_ellipsoid((0, 0, 0), (orad[0], orad[2], orad[1]), 36, 48)
    nh.transform(shield, Matrix.Translation(oc) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
    y_front = oc.y - orad[1] * 0.95
    seg = orad[1] * 1.90 / N_TERG
    for v in shield.verts:
        u = (v.co.y - oc.y) / orad[1]
        v.co.x *= 1.0 + 0.10 * u - 0.06 * u * u           # egg: widest behind the middle
        if v.co.z < oc.z:                                   # flatter underside
            v.co.z = oc.z + (v.co.z - oc.z) * 0.45
        if v.co.z > oc.z:
            ph = (v.co.y - y_front) / seg
            if 0.0 < ph < N_TERG:
                v.co.z += 0.008 * (ph - math.floor(ph)) * min(1.0, (v.co.z - oc.z) / (orad[2] * 0.1))

    def half_w(y):
        u = (y - oc.y) / orad[1]
        return orad[0] * math.sqrt(max(0.0, 1.0 - u * u)) * (1.0 + 0.10 * u - 0.06 * u * u)

    def top_z(x, y):
        hw = max(half_w(y), 1e-4)
        k = max(0.0, 1.0 - (x / hw) ** 2)
        u = (y - oc.y) / orad[1]
        return oc.z + orad[2] * math.sqrt(max(0.0, 1.0 - u * u)) * math.sqrt(k)

    def shield_col(co, nn):
        k = body_col(co, nn)
        if nn.z > -0.2:
            ph = (co.y - y_front) / seg
            hw = max(half_w(co.y), 1e-6)
            g = 0.0
            if 0.0 < ph < N_TERG:
                g = max(g, 1.0 - nh.smoothstep(0.0, 0.12, ph - math.floor(ph)))
                g = max(g, 1.0 - nh.smoothstep(0.0, 0.04, abs(abs(co.x) - hw * 0.62)))
            k = nh.lerp(k, DARK, 0.7 * g)
            # fine pustules: a speckle of pale dots
            sp = math.sin(co.x * 210) * math.sin(co.y * 190 + co.x * 60)
            k = nh.lerp(k, RIM, 0.35 * nh.smoothstep(0.75, 0.95, sp))
        return k
    mb.add(shield, shield_col)
    # pedicel
    mb.add(nh.tube([c + Vector((0, 0.13, -0.01)), oc - Vector((0, orad[1] * 0.9, 0.0))], [0.07, 0.08], sides=10),
           body_col)

    # tergite tubercles: six large ones per tergite (2..9) near its rear edge
    for i in range(1, N_TERG):
        y = y_front + seg * (i + 0.72)
        hw = half_w(y)
        for xf, r in ((0.10, 0.024), (0.30, 0.022), (0.52, 0.023), (0.78, 0.016)):
            if xf == 0.78 and i < 3:
                continue
            for s in (-1, 1):
                x = s * xf * hw
                mb.add(nh.ellipsoid((x, y, top_z(x, y) - 0.002), (r, r, r * 0.8), 1), TUB)
        # smaller tubercles between the rows
        for xf in (0.20, 0.40, 0.65):
            for s in (-1, 1):
                x = s * xf * hw
                yy = y - seg * 0.45
                mb.add(nh.ellipsoid((x, yy, top_z(x, yy) - 0.002), (0.008, 0.008, 0.006), 1), TUB)

    # upward-pointing spines on the lateral plates of tergites 5-7
    for i in (4, 5, 6):
        y = y_front + seg * (i + 0.6)
        hw = half_w(y)
        for s in (-1, 1):
            x = s * hw * 0.80
            base = Vector((x, y, top_z(x, y) - 0.004))
            tip = base + Vector((s * 0.025, 0.015, 0.045))
            mb.add(nh.tube([base, tip], [0.014, 0.0], sides=6), TUB, smooth=False)
    # two pairs of terminal spines (tergites 8 and 9) pointing back and out
    for i, ang, ln in ((7, 55, 0.075), (8, 28, 0.085)):
        y = y_front + seg * (i + 0.5)
        hw = half_w(y)
        for s in (-1, 1):
            base = Vector((s * hw * 0.92, y, oc.z + 0.01))
            a = math.radians(ang)
            tip = base + Vector((s * math.sin(a) * ln, math.cos(a) * ln, 0.012))
            mb.add(nh.tube([base, tip], [0.017, 0.0], sides=6), RIM, smooth=False)
    # pygidium below the rear end
    mb.add(nh.uv_ellipsoid(oc + Vector((0, orad[1] * 0.97, -0.03)), (0.035, 0.03, 0.022), 8, 5), body_col)

    # --- pedipalps (short, leg-like) and four pairs of long, slender legs
    legc, tipc = ar.glossy(LEG), LEG_TIP
    for s in (-1, 1):
        root = Vector((s * 0.05, -0.36, BASE + 0.0))
        ar.jointed(mb, [root, root + Vector((s * 0.05, -0.05, 0.03)), root + Vector((s * 0.06, -0.12, 0.0)),
                        root + Vector((s * 0.06, -0.15, -0.06))],
                   [0.016, 0.014, 0.012, 0.007], legc, RIM)
        for hy, reach, splay, kh in ((-0.34, -0.44, 0.46, 0.17), (-0.29, -0.18, 0.66, 0.17),
                                     (-0.24, 0.18, 0.66, 0.16), (-0.19, 0.52, 0.52, 0.16)):
            ar.leg(mb, s, (0.10, hy, BASE + 0.02), reach, splay, BASE + kh, 0.020, legc, RIM, tipc)
    return ar.finish_ground(mb, NAME, BASE + 0.02)


if __name__ == "__main__":
    nh.run(build, NAME, **ar.GROUND_VIEWS)
