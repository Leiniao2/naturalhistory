"""
Procedural Ceratites nodosus (Middle Triassic ceratitid ammonoid, ~10 cm) for map
colonies (Swim style).

The classic ammonoid of the Upper Muschelkalk sea of Germany, about 240 million years
ago, and the namesake of the 'ceratitic' suture with its rounded saddles and toothed
lobes. Rework 2026-12-13: moderately involute coil (umbilicus ~0.18 D), broad low ribs swelling
into ventrolateral nodes, ceratitic sutures painted on the phragmocone (rounded saddles,
serrated lobes), smaller inferred soft body.
A moderately involute, planispiral shell with flat, slightly converging flanks
and a broad, flat venter, crossed by strong, widely spaced ribs that swell into knobby
nodes at the shoulder of the venter (hence nodosus). The living animal sits in the
aperture: a fleshy head with big eyes and ten arms (nh_ammonite.soft_body). Shell
whorls swept along a logarithmic spiral as in asteroceras.py; cream with brown bands.
The coil stands upright with the aperture at the bottom; faces -Y, pivot at the body
centre.

Usage:
  blender --background --python tools/blender/ceratites_nodosus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Ceratites.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ammonite as am  # noqa: E402
from mathutils import Vector  # noqa: E402

CREAM = (0.88, 0.80, 0.64)
TAN = (0.70, 0.56, 0.38)
BAND = (0.42, 0.28, 0.16)
DORSUM = (0.50, 0.38, 0.26)
NODE = (0.95, 0.90, 0.78)

SUTURE = (0.38, 0.24, 0.14)

W = 2.6                        # whorl expansion rate per turn
K = math.log(W) / math.tau
WHORLS = 3.4
A_END = -math.pi / 2
OVERLAP = 0.50                 # moderately involute: umbilicus ~0.18 of the diameter (Commons specimen photos)
N_PHI = 32
PHI = [(-math.pi + (i + 0.5) / N_PHI * math.tau) for i in range(N_PHI)]
BODY_CHAMBER = 1.1 * math.pi   # last ~0.55 whorl without sutures
SUTURE_STEP = math.tau / 14


def outer(a):
    return math.exp(K * (a - A_END))


def radial(a):
    return Vector((0.0, -math.cos(a), math.sin(a)))


def section(phi):
    """(u, v) of the whorl section: u radial (+1 venter), v lateral. Flat venter, flat flanks."""
    c, s = math.cos(phi), math.sin(phi)
    n = 4.0
    u = math.copysign(abs(c) ** (2 / n), c)
    v = math.copysign(abs(s) ** (2 / n), s) * (0.85 + 0.15 * max(0.0, -c))   # flanks converge outward
    return u, v


def rib_profile(a, w):
    """Broad, low, widely spaced ribs (~13 per whorl on the outer whorl), as rounded swells."""
    n = 11 + 3 * w
    x = 0.5 + 0.5 * math.cos(a * n)
    return x ** 2.2


def suture_shift(phi):
    """Ceratitic suture (offset toward the apex is negative): smooth rounded saddles, lobes whose
    bottoms carry fine teeth (Ceratites' namesake suture). phi 0 = venter, pi = dorsum."""
    ap = abs(phi)
    f = math.sin(ap * 5.2 - 0.9)                                # ventral lobe, then ~3 saddles per flank
    if f > 0:
        return 0.17 * f ** 0.6                                  # rounded saddle
    lobe = -0.17 * abs(f) ** 0.8
    teeth = 0.035 * abs(math.sin(ap * 60.0)) * abs(f) ** 1.5           # serrated lobe bottom
    return lobe + teeth


def point(a, phi, w):
    """Shell surface point at coil angle a and section angle phi (w = growth fraction)."""
    ro = outer(a)
    rd = outer(a - math.tau) * OVERLAP
    rc, hh = (ro + rd) / 2, (ro - rd) / 2
    hw = 0.62 * hh
    rib = rib_profile(a, w) * (1.0 - 0.6 * nh.smoothstep(0.97, 1.0, w))
    u, v = section(phi)
    ap = abs(phi)
    flank = nh.smoothstep(0.45, 0.8, ap) * (1 - nh.smoothstep(2.0, 2.6, ap))
    node = math.exp(-((ap - 0.66) / 0.16) ** 2)
    umb = math.exp(-((ap - 2.05) / 0.25) ** 2)
    k = 1.0 + rib * (0.035 * flank + 0.30 * node + 0.06 * umb)
    return radial(a) * (rc + u * hh * (1.0 + rib * 0.07 * node)) + Vector((v * hw * k, 0, 0))


def sutures(mb):
    """Ceratitic suture lines as fine raised threads on the visible outer whorl of the
    phragmocone (vertex paint on the coarse grid can't draw the serrated lobes)."""
    a0 = A_END - WHORLS * math.tau
    phis = [(-2.45 + 4.9 * i / 116) for i in range(117)]
    start = A_END - BODY_CHAMBER
    for k in range(1, 15):
        base = start - k * SUTURE_STEP
        if base < A_END - 1.05 * math.tau:
            break
        pts = []
        for phi in phis:
            a = base + suture_shift(phi)
            w = (a - a0) / (WHORLS * math.tau)
            p = point(a, phi, w)
            # lift a hair off the shell along the section's outward direction
            u, v = section(phi)
            out = (radial(a) * u + Vector((v, 0, 0))).normalized()
            pts.append(p + out * 0.004)
        mb.add(nh.tube(pts, [0.0034] * len(pts), sides=3), SUTURE, smooth=False)


def shell():
    rings, colors = [], []
    a0 = A_END - WHORLS * math.tau
    a = a0
    while True:
        w = (a - a0) / (WHORLS * math.tau)
        ro = outer(a)
        rd = outer(a - math.tau) * OVERLAP
        rc, hh = (ro + rd) / 2, (ro - rd) / 2
        hw = 0.62 * hh
        e = radial(a)
        rib = rib_profile(a, w) * (1.0 - 0.6 * nh.smoothstep(0.97, 1.0, w))
        band = nh.smoothstep(0.55, 0.9, math.sin(a * 2.5 + 0.4))
        ring, cols = [], []
        for phi in PHI:
            u, v = section(phi)
            ap = abs(phi)
            flank = nh.smoothstep(0.45, 0.8, ap) * (1 - nh.smoothstep(2.0, 2.6, ap))
            node = math.exp(-((ap - 0.66) / 0.16) ** 2)          # ventrolateral node at the venter shoulder
            umb = math.exp(-((ap - 2.05) / 0.25) ** 2)           # faint umbilical swelling of each rib
            k = 1.0 + rib * (0.035 * flank + 0.30 * node + 0.06 * umb)
            ring.append(e * (rc + u * hh * (1.0 + rib * 0.07 * node)) + Vector((v * hw * k, 0, 0)))
            col = nh.lerp(CREAM, TAN, nh.smoothstep(0.3, 1.2, ap))
            col = nh.lerp(col, BAND, 0.45 * band * (0.3 + 0.7 * flank))
            col = nh.lerp(col, NODE, 0.45 * rib * (node + 0.3 * flank))
            col = nh.lerp(col, DORSUM, nh.smoothstep(2.2, 2.9, ap))
            cols.append(tuple(min(1.0, x) for x in col))
        rings.append(ring)
        colors.append(cols)
        if a >= A_END - 1e-6:
            break
        visible = a > A_END - 1.3 * math.tau
        a = min(A_END, a + math.tau / (76 if visible else 30))
    ap = radial(A_END) * (outer(A_END) + outer(A_END - math.tau) * OVERLAP) / 2
    return am.grid_mesh(rings, colors), ap, (outer(A_END) - outer(A_END - math.tau) * OVERLAP) / 2


def build():
    mb = nh.MeshBuilder()
    bm, aperture, hh = shell()
    mb.add(bm, None)
    sutures(mb)
    am.soft_body(mb, aperture, (0, -1, 0), (0, 0, 1), hh * 0.45, arm_len=1.9, droop=0.45)   # soft body inferred (as in Nautilus/other ammonoids)
    obj = mb.to_object("Ceratites", roughness=0.45)
    corners = [Vector(c) for c in obj.bound_box]
    centre = sum(corners, Vector()) / 8
    for v in obj.data.vertices:
        v.co -= centre
    return obj


if __name__ == "__main__":
    nh.run(build, "Ceratites", views=((35, 20), (-90, 5), (0, 10)))
