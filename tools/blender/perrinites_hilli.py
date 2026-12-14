"""
Procedural Perrinites hilli (Early Permian cyclolobid ammonoid, ~10 cm) for map colonies.

A tightly coiled (involute), smooth, disc-shaped shell from the Permian seas of west Texas
and Mexico: each whorl wraps almost completely over the one before, leaving only a small
navel (umbilicus), the flanks are smooth apart from fine growth lines, and the venter is
broadly rounded. Its fossils are known for very complex, finely frilled suture lines.
Pale buff with faint radial growth bands and darker zig-zag colour bands; the living animal
sits in the aperture (shared soft body from nh_ammonite). The coil stands upright with the
aperture at the bottom; faces -Y, pivot at the body centre (Swim style).

Usage:
  blender --background --python tools/blender/perrinites_hilli.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Perrinites.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ammonite as am  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "Perrinites"
CREAM = (0.88, 0.80, 0.64)
TAN = (0.72, 0.60, 0.42)
BAND = (0.44, 0.30, 0.18)
LINE = (0.55, 0.42, 0.28)
DORSUM = (0.50, 0.38, 0.26)
INSIDE = (0.22, 0.12, 0.10)

W = 3.0                        # fast-expanding whorls
K = math.log(W) / math.tau
WHORLS = 3.0
A_END = -math.pi / 2
OVERLAP = 0.30                 # dorsum tucked deep inside the previous whorl: involute, umbilicus ~0.1 D
N_PHI = 36
PHI = [(-math.pi + (i + 0.5) / N_PHI * math.tau) for i in range(N_PHI)]
U0 = -0.32                     # widest point of the section, low on the flank near the umbilical shoulder
HW = 0.62                      # half width / half whorl height: thickly discoidal (pachyconic), W/D ~0.37


def outer(a):
    return math.exp(K * (a - A_END))


def radial(a):
    return Vector((0.0, -math.cos(a), math.sin(a)))


def section(phi):
    """(u, v): u radial (+1 venter), v lateral (in half-widths). Ovate whorl: flanks converge
    gently to a broadly rounded venter, the widest point sits low near a rounded umbilical
    shoulder, and a steep inner wall drops to the dorsum (which is hidden in the previous whorl)."""
    c, s = math.cos(phi), math.sin(phi)
    if c >= 0:
        n, r = 2.3, 1.0 - U0
    else:
        n, r = 3.4, 1.0 + U0
    u = U0 + r * math.copysign(abs(c) ** (2 / n), c)
    v = math.copysign(abs(s) ** (2 / n), s)
    return u, v


def shell():
    rings, colors = [], []
    a0 = A_END - WHORLS * math.tau
    a = a0
    while True:
        w = (a - a0) / (WHORLS * math.tau)
        ro = outer(a)
        rd = outer(a - math.tau) * OVERLAP
        rc, hh = (ro + rd) / 2, (ro - rd) / 2
        hw = HW * hh
        e = radial(a)
        lip = 1.0 + 0.04 * nh.smoothstep(0.988, 1.0, w)      # slightly thickened apertural rim
        zig = nh.smoothstep(0.55, 0.9, math.sin(a * 3.0 + 1.0))
        ring, cols = [], []
        for phi in PHI:
            u, v = section(phi)
            ap = abs(phi)
            ring.append(e * (rc + u * hh * lip) + Vector((v * hw * lip, 0, 0)))
            # fine growth lines, gently sinuous (forward on the flank, back over the venter)
            sw = 0.10 * nh.smoothstep(0.3, 1.3, ap) - 0.14 * math.exp(-(ap / 0.5) ** 2)
            gl = 0.5 + 0.5 * math.cos((a - sw) * 26.0)
            col = nh.lerp(CREAM, TAN, 0.25 + 0.35 * nh.smoothstep(0.2, 1.4, ap))
            col = nh.lerp(col, LINE, 0.3 * nh.smoothstep(0.75, 1.0, gl))
            col = nh.lerp(col, BAND, 0.45 * zig * nh.smoothstep(0.3, 1.0, ap) * (1 - nh.smoothstep(1.9, 2.4, ap)))
            col = nh.lerp(col, DORSUM, nh.smoothstep(2.3, 2.9, ap))
            cols.append(col)
        rings.append(ring)
        colors.append(cols)
        if a >= A_END - 1e-6:
            break
        visible = a > A_END - 1.2 * math.tau
        a = min(A_END, a + math.tau / (96 if visible else 32))
    # open aperture: the rim turns inward (shell ~6% thick) and runs back into a dark
    # living chamber instead of ending in a flat cap
    for da, sc, dark in ((0.0, 0.9, 0.2), (0.12, 0.88, 0.55), (0.45, 0.84, 0.85)):
        a = A_END - da
        ro = outer(a)
        rd = outer(a - math.tau) * OVERLAP
        rc, hh = (ro + rd) / 2, (ro - rd) / 2
        e = radial(a)
        ring, cols = [], []
        for phi in PHI:
            u, v = section(phi)
            ring.append(e * (rc + u * hh * sc) + Vector((v * HW * hh * sc, 0, 0)))
            cols.append(nh.lerp(CREAM, INSIDE, dark))
        rings.append(ring)
        colors.append(cols)
    ap = radial(A_END) * (outer(A_END) + outer(A_END - math.tau) * OVERLAP) / 2
    return am.grid_mesh(rings, colors), ap, (outer(A_END) - outer(A_END - math.tau) * OVERLAP) / 2


def build():
    mb = nh.MeshBuilder()
    bm, aperture, hh = shell()
    mb.add(bm, None)
    am.soft_body(mb, aperture, (0, -1, 0), (0, 0, 1), hh * 0.62, arm_len=1.8, droop=0.45)
    obj = mb.to_object(NAME, roughness=0.45)
    corners = [Vector(c) for c in obj.bound_box]
    centre = sum(corners, Vector()) / 8
    for v in obj.data.vertices:
        v.co -= centre
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, views=((35, 20), (-90, 5), (0, 10)))
