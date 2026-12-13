"""
Procedural Promissum pulchrum (Late Ordovician, Hirnantian, conodont animal from the
Soom Shale of South Africa; estimated about 40 cm long, the largest conodont known) for
map colonies (Swim style).

Conodonts were eel-like, jawless early vertebrates known mostly from their tiny tooth
elements. Soft-bodied Promissum specimens preserve a big feeding apparatus, the muscles
and sclerotic cartilages of large eyes, and V-shaped (chevron) trunk muscle blocks. The
model: a long, slim, laterally flattened body, two large eyes at the front, painted
chevron muscle blocks and a notochord line, and a rayed fin round the tail.
Pinkish-grey (colour conjectural). Built with nh_ord_agnathan.py.

Usage:
  blender --background --python tools/blender/promissum_pulchrum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PromissumPulchrum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_agnathan as ag  # noqa: E402

SPEC = ag.ConodontSpec(name="PromissumPulchrum", length=1.8, depth=0.072, width=0.034, eye_r=0.032,
                       body=(0.50, 0.44, 0.32), body_dark=(0.30, 0.25, 0.19), belly=(0.74, 0.68, 0.54),
                       fin=(0.56, 0.48, 0.38), ray=(0.34, 0.28, 0.22), eye_rim=(0.14, 0.11, 0.09))


def build(s=SPEC):
    """Species version of ag.build_conodont: a rounded head with the large eyes seated in it
    (not goggles), a slightly broader head region, mottled olive-brown body with visible chevron
    muscle blocks, and a rayed tail fin round only the last ~third of the body (Clydagnathus /
    Promissum restorations)."""
    from mathutils import Vector
    import math
    import nh_fish as fish
    import nh_early_fish as ef
    from mathutils import noise
    L = s.length
    y0, y1 = -L / 2, L / 2
    w, d = s.width, s.depth
    rows = [
        (y0, 0.010, 0.010, 0.010, 0.0),
        (y0 + 0.025, w * 0.95, d * 0.62, d * 0.58, 0.0),
        (y0 + 0.07, w * 1.25, d * 0.86, d * 0.78, 0.0),
        (y0 + 0.13, w * 1.15, d * 0.92, d * 0.86, 0.0),
        (y0 + 0.22, w * 0.98, d * 0.95, d * 0.92, 0.0),
        (y0 + 0.5, w, d, d, 0.0),
        (y1 - 0.6, w * 0.85, d * 0.88, d * 0.88, 0.0),
        (y1 - 0.25, w * 0.55, d * 0.6, d * 0.6, 0.0),
        (y1, 0.004, 0.004, 0.004, 0.0),
    ]
    prof = ef.Profile(rows, power=2.0)
    mb = nh.MeshBuilder()

    def col(co, n):
        u, v = prof.rel(co)
        c = ef.countershade(v, s.body_dark, s.body, s.belly)
        # mottling (inferred, as in modern lampreys / Tamura's restoration)
        m = noise.noise(Vector((co.x * 40, co.y * 40, co.z * 40)))
        c = nh.lerp(c, s.body_dark, 0.35 * nh.smoothstep(0.15, 0.45, m))
        on = nh.smoothstep(y0 + 0.16, y0 + 0.24, co.y)
        # V-shaped (chevron) muscle blocks pointing forward
        phase = (co.y - 0.9 * abs(co.z) + 0.2) * 30.0
        k = 0.5 + 0.5 * math.cos(phase * math.pi)
        c = nh.lerp(c, s.body_dark, 0.5 * nh.smoothstep(0.8, 1.0, k) * on)
        # notochord line
        c = nh.lerp(c, s.body_dark, 0.35 * math.exp(-(v / 0.1) ** 2) * on)
        return c

    mb.add(ef.loft(prof, y0, y1, 72, 20, cap0=True, cap1=True), col)
    # large lateral eyes set into the head (sclerotic cartilages preserved in Promissum)
    ef.surface_eye(mb, prof, y0 + 0.065, 0.2, s.eye_r, (0.85, -0.35, 0.2), sink=0.55,
                   iris=(0.42, 0.34, 0.20), pupil=(0.02, 0.02, 0.03), rim=s.eye_rim)
    # rayed caudal fin round the last third: dorsal lobe a little taller than ventral
    rays = ef.ray_color(s.fin, s.ray, s.fin, 14, ray_amount=0.6, edge_amount=0.2)
    n = ef.ray_cols(14)
    span = 0.38
    for sign in (1, -1):
        base, edge = [], []
        for i in range(n):
            u = i / (n - 1)
            y = y1 - span + span * u
            h = (0.062 if sign > 0 else 0.048) * math.sin(math.pi * min(1.0, 0.04 + 0.98 * u)) ** 0.8 + 0.003
            z = prof.top(y) if sign > 0 else prof.bot(y)
            base.append((0, y, z - sign * 0.004))
            edge.append((0, y + h * 0.5, z + sign * h))
        fish.fin(mb, base, edge, rays, rows=2, th0=0.008, th1=0.002, normal=(1, 0, 0))
    return ag._finish(mb, s.name)


if __name__ == "__main__":
    nh.run(build, SPEC.name, **ag.PREVIEW)
