"""
Procedural Albumares brunsae (Ediacaran trilobozoan) for the map, Fixed style.

A small, low disc with three-fold symmetry: three short grooves meet in the middle like a
three-pointed star, and from them fine branching channels run out to a fringe of many slender
marginal rays. Two individuals. Pale fawn with darker channels. Pivot at the base (z = 0),
faces -Y.

Output: Assets/Resources/Models/Species/Albumares.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b2_ediacaran_plan as ep  # noqa: E402

BODY = (0.74, 0.58, 0.42)
CHANNEL = (0.42, 0.30, 0.22)
LOBE = (0.94, 0.86, 0.56)
FRINGE = (0.88, 0.76, 0.60)
TWIST = 0.7          # the three lobes are twisted into a weak spiral


def field(r, th):
    """Three raised oval lobes radiating from the centre and twisted into a weak spiral, and
    between them dendritic furrows that branch outward to the margin (Fedonkin 1976; Wikipedia:
    'three dendritic-branched furrows and three oval lobes ... twisted into weak spirals')."""
    lobe = 0.0
    for k in range(3):
        d = (th - (k * math.tau / 3 + TWIST * r) + math.pi) % math.tau - math.pi
        side = r * math.sin(d)
        along = r * math.cos(d)
        # oval: rounded at both ends, widest in the middle of its run
        env = nh.smoothstep(0.0, 0.16, along) * (1 - nh.smoothstep(0.58, 0.80, along))
        w = 0.05 + 0.08 * env
        lobe = max(lobe, math.exp(-(side / w) ** 2) * env)
    ths = th - 0.5 * TWIST * r
    inner = (0.5 + 0.5 * math.cos(ths * 15)) ** 4                   # 15 furrows mid-disc
    outer = (0.5 + 0.5 * math.cos(ths * 30 + 0.8)) ** 4               # branch to 30 at the edge
    m = nh.smoothstep(0.55, 0.72, r)
    ch = (inner * (1 - m) + outer * m) * nh.smoothstep(0.12, 0.3, r) * (1 - nh.smoothstep(0.86, 0.93, r))
    ch *= 1 - lobe
    rays = (0.5 + 0.5 * math.cos(ths * 30 + 0.8)) * nh.smoothstep(0.88, 0.95, r)
    return lobe, ch, rays


def height(r, th):
    lobe, ch, rays = field(r, th)
    h = 0.09 * (1 - r ** 2) ** 0.7 + 0.025
    h += 0.05 * lobe - 0.018 * ch + 0.008 * rays
    return h


def color(r, th, co):
    lobe, ch, rays = field(r, th)
    c = nh.lerp(BODY, CHANNEL, min(1.0, ch * 0.8))
    c = nh.lerp(c, LOBE, lobe)
    c = nh.lerp(c, nh.lerp(CHANNEL, FRINGE, rays), nh.smoothstep(0.88, 0.95, r) * 0.6)
    return ep.mottle(c, co)


def build():
    mb = nh.MeshBuilder()
    d = ep.polar_disc(0.45, height, color, rings=32, segs=96, base_inset=0.98)
    ep.place(d[0], -0.1, 0.05, 15)
    ep.add(mb, d)
    d = ep.polar_disc(0.25, lambda r, th: height(r, th) * 0.7, color, rings=16, segs=96, base_inset=0.98)
    ep.place(d[0], 0.48, -0.3, -50)
    ep.add(mb, d)
    return ep.finish(mb, "Albumares")


if __name__ == "__main__":
    ep.export(build, "Albumares")
