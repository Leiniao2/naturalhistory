"""
Procedural Cupressocrinites crassus (Middle Devonian crinoid, Eifel, Germany) for the map
(Fixed style).

A stalked sea lily about 30 cm tall whose crown looks like a cypress cone (hence the name):
a long, round stem of short columnals rising from a root-like holdfast, a small, low cup of
a few large plates, and only five very broad, thick, undivided arms of stout block-like
brachial plates. Closed, the arms fit together edge to edge into a tight, pointed cone; the
fine pinnules folded inside were spread to filter food from the water. Built after
nh_ord_echino.crinoid. Purplish grey with a paler crown (colour conjectural).

Usage:
  blender --background --python tools/blender/cupressocrinites_crassus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Cupressocrinites.fbx (pivot on the sea floor, z = 0)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_ord_echino as ec  # noqa: E402
import nh_early_fish as ef  # noqa: E402
import bmesh  # noqa: E402

STEM = (0.50, 0.42, 0.46)
DARK = (0.30, 0.24, 0.28)
CUP = (0.62, 0.50, 0.52)
ARM = (0.70, 0.58, 0.50)
ARM_DARK = (0.50, 0.39, 0.35)

STEM_H, STEM_R = 1.0, 0.045
CROWN_H, CROWN_R = 0.62, 0.20


def crown_radius(v):
    """Radius of the closed crown cone at height fraction v (0 = cup rim, 1 = tip)."""
    return CROWN_R * (0.75 + 0.9 * v) * (1.0 - v) ** 0.8 + 0.004


# The cup and the closed crown as ONE smooth loft (after the Cupressocrinites crowns on Commons:
# "Cupressocrinites elongatus 2" and the Asturian "Cupressocrinus sp" crowns): a rounded bowl of
# large cup plates flowing into five broad arms whose flat-convex outer faces meet edge to edge
# along fine sutures, widest about 40% up, closing to a blunt point; each arm is a stack of
# ~13 short, wide brachials with a faint median keel. Height fractions t (0 = cup base, 1 = tip).
CUP_T = 0.16
CROWN_TOTAL = 0.76
CROWN_PROFILE = [(0.0, 0.055), (0.05, 0.112), (0.11, 0.150), (CUP_T, 0.170), (0.30, 0.196),
                 (0.42, 0.202), (0.58, 0.186), (0.74, 0.145), (0.87, 0.090), (0.95, 0.042), (1.0, 0.0)]
N_BRACH = 13


def _crown_r(t, ang):
    r = ef.pchip(CROWN_PROFILE, t)
    sec = ang * 5 / math.tau          # arm sector coordinate, arm centre at integer + 0.5
    f = sec - math.floor(sec)         # 0..1 across one arm
    edge = min(f, 1 - f)              # 0 at the suture, 0.5 at the arm's midline
    arm_w = nh.smoothstep(CUP_T - 0.03, CUP_T + 0.02, t)
    groove = 1 - 0.10 * (1 - nh.smoothstep(0.0, 0.05, edge))           # suture between arms
    keel = 1 + 0.018 * (1 - nh.smoothstep(0.0, 0.07, 0.5 - edge))      # faint median keel
    ta = (t - CUP_T) / (1 - CUP_T) * N_BRACH
    brach = 1 - 0.022 * (1 - nh.smoothstep(0.0, 0.12, min(ta - math.floor(ta), 1 - (ta - math.floor(ta)))))
    cup_sut = 1 - 0.05 * (1 - nh.smoothstep(0.0, 0.015, abs(t - CUP_T)))
    k = (1.0 + (groove * keel * brach - 1.0) * arm_w) * cup_sut
    if t < CUP_T:  # radial plates of the cup: shallow sutures in line with the arm sutures
        k *= 1 - 0.04 * (1 - nh.smoothstep(0.0, 0.04, edge)) * nh.smoothstep(0.03, 0.08, t)
    return r * k


def crown(mb, base, rows=70, sides=60):
    bm = bmesh.new()
    rings = []
    for i in range(rows + 1):
        t = i / rows
        t = t ** 0.95
        z = base.z + CROWN_TOTAL * t
        if i == rows:
            rings.append([bm.verts.new((base.x, base.y, z))])
            continue
        ring = []
        for k in range(sides):
            a = k / sides * math.tau + math.pi / 2 - math.pi / 5
            r = _crown_r(t, k / sides * math.tau)
            ring.append(bm.verts.new((base.x + math.cos(a) * r, base.y + math.sin(a) * r, z)))
        rings.append(ring)
    for ra, rb in zip(rings, rings[1:]):
        if len(rb) == 1:
            for k in range(sides):
                bm.faces.new([ra[k], ra[(k + 1) % sides], rb[0]])
        else:
            for k in range(sides):
                j = (k + 1) % sides
                bm.faces.new([ra[k], ra[j], rb[j], rb[k]])
    bm.faces.new(list(reversed(rings[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def col(co, n):
        t = (co.z - base.z) / CROWN_TOTAL
        ang = math.atan2(co.y - base.y, co.x - base.x) - (math.pi / 2 - math.pi / 5)
        r0 = ef.pchip(CROWN_PROFILE, max(0.0, min(1.0, t)))
        dent = 1 - math.hypot(co.x - base.x, co.y - base.y) / max(r0, 1e-6)
        if t < CUP_T:
            c = nh.lerp(DARK, CUP, nh.smoothstep(0.0, 0.08, t))
        else:
            c = nh.lerp(ARM, ARM_DARK, 0.25 * nh.smoothstep(0.5, 1.0, t))
        return nh.lerp(c, DARK, nh.smoothstep(0.012, 0.05, dent))
    mb.add(bm, col)


def build():
    mb = nh.MeshBuilder()
    for k in range(5):
        a = k / 5 * math.tau + 0.3
        mb.add(nh.tube([(0, 0, 0.03), (math.cos(a) * 0.12, math.sin(a) * 0.12, 0.02),
                        (math.cos(a + 0.3) * 0.24, math.sin(a + 0.3) * 0.24, 0.01)], [0.035, 0.02, 0.0], sides=5), DARK)
    n = 16
    pts = [Vector((0.06 * math.sin(t * 2.0) * t, 0.0, 0.02 + STEM_H * t)) for t in [i / n for i in range(n + 1)]]
    mb.add(nh.tube(pts, [STEM_R * (1.1 - 0.15 * i / n) for i in range(n + 1)], sides=10),
           ec._columnal_color(STEM, DARK))
    top = pts[-1]
    crown(mb, top - Vector((0, 0, 0.01)))
    return ec._finish(mb, "Cupressocrinites")


if __name__ == "__main__":
    nh.run(build, "Cupressocrinites", **ec.VIEWS)
