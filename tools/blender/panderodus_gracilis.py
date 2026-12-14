"""
Procedural Panderodus gracilis (Branson & Mehl, 1933) (Middle Ordovician-Silurian conodont, one
of the longest-lived and most widespread conodonts) for map colonies (Swim style).

A small, slender conodont a few centimetres long. Its soft body is known from Panderodus fossils
of the Silurian Waukesha beds: a dorsoventrally flattened, eel-like trunk with transverse muscle
blocks, a short head with big eyes and a fin round the tail. Its feeding apparatus was a pair of
rows of long, slender, fang-like cones, each with a deep groove along its side that may have
delivered venom - perhaps the oldest venomous vertebrate. Here: a wide, flattened, dark-backed
body (colour conjectural) and a crescent of pale fangs at the mouth. Built
with nh_ord_agnathan.build_conodont plus the fangs.

Usage:
  blender --background --python tools/blender/panderodus_gracilis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PanderodusGracilis.fbx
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
    name="PanderodusGracilis", length=1.7, depth=0.062, width=0.036, eye_r=0.03,
    body=(0.74, 0.62, 0.44), body_dark=(0.34, 0.20, 0.12), belly=(0.90, 0.84, 0.70),
    fin=(0.80, 0.70, 0.54), ray=(0.50, 0.36, 0.24), eye_rim=(0.12, 0.08, 0.06),
)
FANG = (0.97, 0.92, 0.80)


FIN = 0.55        # fin height scale relative to the shared builder (0.09 / 0.07)
FIN_LEN = 0.42    # fin length along the tail (builder: 0.62)


def build_conodont(s):
    """Copy of iowagnathus_grandis.build_conodont (itself nh_ord_agnathan.build_conodont) with a rounded head, eyes set into the head and
    scaled-down caudal fins."""
    L = s.length
    y0, y1 = -L / 2, L / 2
    rows = [
        (y0, 0.008, 0.008, 0.008, 0.0),
        (y0 + 0.03, s.width * 0.85, s.depth * 0.7, s.depth * 0.65, 0.0),
        (y0 + 0.09, s.width * 1.05, s.depth * 0.95, s.depth * 0.85, 0.0),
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
        return c

    mb.add(ef.loft(prof, y0, y1, 64, 16, cap0=True, cap1=True), col)
    for sx in (1, -1):
        p = prof.point(y0 + 0.055, 0.2, 0.0)
        p.x *= sx
        ef.eye(mb, p - Vector((sx * 0.006, 0, 0)), (sx * 0.85, -0.35, 0.15), s.eye_r,
               iris=(0.30, 0.26, 0.22), pupil=(0.02, 0.02, 0.03), rim=s.eye_rim)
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


def build():
    """Slender conodont body (Promissum/Clydagnathus plan, like Iowagnathus) plus a small
    crescent of slender, curved, fang-like coniform elements just protruding at the mouth."""
    y0 = -SPEC.length / 2
    orig = nh.MeshBuilder.to_object

    def to_object(self, name, roughness=0.6):
        for k in range(6):
            a = math.radians(-55 + 22 * k)
            base = Vector((math.sin(a) * 0.016, y0 + 0.02, -0.004 + math.cos(a) * 0.003))
            tip = base + Vector((math.sin(a) * 0.012, -0.035, -0.06 + 0.012 * (k % 2)))
            self.add(nh.tube([base, base.lerp(tip, 0.5) + Vector((0, -0.022, 0.006)), tip],
                             [0.0065, 0.004, 0.0], sides=6), FANG)
        return orig(self, name, roughness)

    nh.MeshBuilder.to_object = to_object
    try:
        return build_conodont(SPEC)
    finally:
        nh.MeshBuilder.to_object = orig


if __name__ == "__main__":
    nh.run(build, SPEC.name, **ag.PREVIEW)
