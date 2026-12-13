"""
Procedural Iowagnathus grandis Liu et al., 2017 (Middle Ordovician giant conodont from the
Winneshiek Shale, Iowa) for map colonies (Swim style).

A large, active predatory conodont: its feeding apparatus of fifteen big, robust tooth-like
elements (up to 1.6 cm each) points to a body several times longer than most conodonts and to
hunting larger prey. Soft parts are unknown, so the body follows Promissum and Clydagnathus: a
long, eel-like, muscular trunk with V-shaped muscle blocks, big eyes at the front and a
ray-supported fin round the tail, here deeper-bodied and darker, with a bluish back and silvery
belly for open water (colour conjectural). Built with a species copy of nh_ord_agnathan.build_conodont.

model-iterate: slimmed to the conodont-animal plan of Clydagnathus/Promissum (trunk L/D ~20
instead of ~9), eyes reduced so they sit in the head instead of bulging like goggles, and the
caudal fin scaled to the thinner body (the shared builder's fin heights are fixed, hence the
copy below).

Usage:
  blender --background --python tools/blender/iowagnathus_grandis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/IowagnathusGrandis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_fish as fish  # noqa: E402
import nh_early_fish as ef  # noqa: E402
import nh_ord_agnathan as ag  # noqa: E402

SPEC = ag.ConodontSpec(
    name="IowagnathusGrandis", length=1.8, depth=0.046, width=0.03, eye_r=0.026,
    body=(0.36, 0.42, 0.50), body_dark=(0.16, 0.20, 0.27), belly=(0.82, 0.84, 0.82),
    fin=(0.46, 0.52, 0.58), ray=(0.22, 0.26, 0.32), eye_rim=(0.06, 0.07, 0.09),
)
FIN = 0.55        # fin height scale relative to the shared builder (0.09 / 0.07)
FIN_LEN = 0.42    # fin length along the tail (builder: 0.62)


def build_conodont(s):
    """nh_ord_agnathan.build_conodont with a rounded head, eyes set into the head and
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


if __name__ == "__main__":
    nh.run(lambda: build_conodont(SPEC), SPEC.name, **ag.PREVIEW)
