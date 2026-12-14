"""
Procedural Palmatolepis gigas for the map: a conodont, a small eel-like early vertebrate,
from the Late Devonian (Frasnian, about 375 million years ago) seas worldwide; the animal
was a few centimetres long. Palmatolepis, with its broad palm-shaped feeding elements, is
the classic index fossil of the Late Devonian and swarmed in the open sea until the end-
Frasnian extinction.

Only its tooth-like elements fossilised; the body follows the soft-bodied conodonts known
from other species: an eel-like trunk with chevron muscle blocks, a small head with very
large eyes and a rayed fin round the tail. Colours unknown: translucent blue-grey, darker
back. Built on the slender Clydagnathus/Promissum conodont plan (species copy of
nh_ord_agnathan.build_conodont, as in iowagnathus_grandis.py; model-iterate 2026-12): trunk
L/D ~17, big eyes set into a rounded head (not goggles), caudal fins scaled to the body, and the
feeding apparatus just showing at the mouth: a basket of pale comb-like ramiform S/M elements
(rows of small denticles) in front of the paired palm-shaped P1 platforms.

Usage:
  blender --background --python tools/blender/palmatolepis_gigas.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Palmatolepis.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_fish as fish  # noqa: E402
import nh_early_fish as ef  # noqa: E402
import nh_ord_agnathan as ag  # noqa: E402

SPEC = ag.ConodontSpec(
    name="Palmatolepis", length=1.7, depth=0.050, width=0.033, eye_r=0.030,
    body=(0.58, 0.66, 0.74), body_dark=(0.34, 0.42, 0.54), belly=(0.86, 0.88, 0.90),
    fin=(0.64, 0.72, 0.80), ray=(0.32, 0.40, 0.50), eye_rim=(0.06, 0.08, 0.12),
)
FIN = 0.6         # fin height scale relative to the shared builder (0.09 / 0.07)
FIN_LEN = 0.45    # fin length along the tail (builder: 0.62)
TOOTH = (0.93, 0.88, 0.76)
MOUTH = (0.16, 0.10, 0.10)


def build_conodont(s):
    """nh_ord_agnathan.build_conodont with a rounded head, eyes set into the head, scaled caudal
    fins, a mouth opening and the conodont elements."""
    L = s.length
    y0, y1 = -L / 2, L / 2
    rows = [
        (y0, 0.010, 0.008, 0.008, 0.0),
        (y0 + 0.03, s.width * 0.85, s.depth * 0.72, s.depth * 0.68, 0.0),
        (y0 + 0.09, s.width * 1.08, s.depth * 0.98, s.depth * 0.88, 0.0),
        (y0 + 0.3, s.width, s.depth, s.depth, 0.0),
        (y1 - 0.45, s.width * 0.9, s.depth * 0.95, s.depth * 0.95, 0.0),
        (y1 - 0.12, s.width * 0.45, s.depth * 0.5, s.depth * 0.5, 0.0),
        (y1, 0.004, 0.004, 0.004, 0.0),
    ]
    prof = ef.Profile(rows, power=2.0)
    mb = nh.MeshBuilder()

    def col(co, n):
        u, v = prof.rel(co)
        c = ef.countershade(v, s.body_dark, s.body, s.belly)
        phase = (co.y - 0.9 * abs(co.z) + 0.2) * 34.0
        k = 0.5 + 0.5 * math.cos(phase * math.pi)
        c = nh.lerp(c, s.body_dark, 0.35 * nh.smoothstep(0.85, 1.0, k) * nh.smoothstep(y0 + 0.14, y0 + 0.2, co.y))
        c = nh.lerp(c, s.body_dark, 0.3 * math.exp(-(v / 0.12) ** 2) * nh.smoothstep(y0 + 0.14, y0 + 0.2, co.y))
        # dark oral opening at the snout tip
        c = nh.lerp(c, MOUTH, 0.9 * nh.smoothstep(y0 + 0.012, y0 + 0.002, co.y) * nh.smoothstep(0.0, -0.4, v))
        return c

    mb.add(ef.loft(prof, y0, y1, 64, 16, cap0=True, cap1=True), col)
    for sx in (1, -1):
        p = prof.point(y0 + 0.055, 0.2, 0.0)
        p.x *= sx
        ef.eye(mb, p - Vector((sx * 0.006, 0, 0)), (sx * 0.85, -0.35, 0.15), s.eye_r,
               iris=(0.30, 0.26, 0.22), pupil=(0.02, 0.02, 0.03), rim=s.eye_rim)
    elements(mb, y0)
    rays = ef.ray_color(s.fin, s.ray, s.fin, 14, ray_amount=0.6, edge_amount=0.2)
    n = ef.ray_cols(14)
    for sign in (1, -1):
        base, edge = [], []
        for i in range(n):
            u = i / (n - 1)
            y = y1 - FIN_LEN + FIN_LEN * u
            h = FIN * (0.09 if sign > 0 else 0.07) * math.sin(math.pi * min(1.0, 0.1 + u)) ** 0.7 + 0.004
            z = prof.top(y) if sign > 0 else prof.bot(y)
            base.append((0, y, z - sign * 0.003))
            edge.append((0, y + h * 0.5, z + sign * h))
        fish.fin(mb, base, edge, rays, rows=2, th0=0.007, th1=0.0025, normal=(1, 0, 0))
    return ag._finish(mb, s.name)


def elements(mb, y0):
    """The feeding apparatus showing at the mouth (ozarkodinid plan, ~1/30 of body length):
    S/M elements as short arched bars with rows of small denticles forming a basket at the
    front, and the paired palm-shaped P1 platforms (Palmatolepis's index elements) behind."""
    for sx in (1, -1):
        for k in range(3):  # S/M ramiform combs, fanning down and forward
            a = math.radians(18 + 22 * k)
            b0 = Vector((sx * (0.004 + 0.003 * k), y0 + 0.016, -0.002 - 0.004 * k))
            d = Vector((sx * math.sin(a) * 0.55, -0.55, -math.cos(a))).normalized()
            b1 = b0 + d * 0.026
            mb.add(nh.tube([b0, b0.lerp(b1, 0.5) + Vector((0, -0.003, 0)), b1], [0.0028, 0.0024, 0.0016],
                           sides=5), TOOTH)
            for j in range(4):  # denticles along the bar, pointing forward
                p = b0.lerp(b1, 0.2 + 0.25 * j)
                mb.add(nh.tube([p, p + Vector((0, -0.010, -0.002))], [0.0016, 0.0], sides=4, cap_end=False),
                       TOOTH)
        # P1 platform: a small leaf-shaped plate inside the mouth corner
        mb.add(nh.ellipsoid((sx * 0.008, y0 + 0.024, -0.010), (0.006, 0.010, 0.0022), subdivisions=1), TOOTH)


if __name__ == "__main__":
    nh.run(lambda: build_conodont(SPEC), SPEC.name, **ag.PREVIEW)
