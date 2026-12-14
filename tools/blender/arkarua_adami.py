"""
Procedural Arkarua adami (Ediacaran possible echinoderm) for the map, Fixed style.

A tiny, button-like domed disc with five-fold symmetry: a sunken five-rayed star in the middle,
a smooth raised dome around it and a rim of many short radial ridges, a body plan that hints at
the first echinoderms. A small group of five. Creamy grey with darker star and ridges.
Pivot at the base (z = 0), faces -Y.

Output: Assets/Resources/Models/Species/Arkarua.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b2_ediacaran_plan as ep  # noqa: E402

BODY = (0.82, 0.74, 0.60)
STAR = (0.40, 0.30, 0.22)
RIDGE = (0.64, 0.54, 0.40)


def star(r, th):
    # five broad sunken rays reaching ~2/3 of the way out, plus a central pit
    a = (0.5 + 0.5 * math.cos(5 * th)) ** 4
    return a * (1 - nh.smoothstep(0.45, 0.68, r)) + math.exp(-(r / 0.1) ** 2)


def dots(r, th):
    # rows of tiny pits along each ray (Gehling 1987)
    on = (0.5 + 0.5 * math.cos(5 * th)) ** 30 * (1 - nh.smoothstep(0.5, 0.62, r))
    return on * max(0.0, math.cos(r * 70)) ** 6


def height(r, th):
    # high dome with a rounded shoulder (height ~0.3 of diameter), pleated flanks
    h = 0.58 * (1 - r ** 3.2) ** 0.55 + 0.04
    h -= 0.09 * star(r, th) + 0.02 * dots(r, th)
    h += 0.022 * math.cos(th * 32) * nh.smoothstep(0.62, 0.8, r)
    return h


def color(r, th, co):
    c = nh.lerp(BODY, STAR, min(1.0, star(r, th) * 0.75 + dots(r, th)) * 0.85)
    c = nh.lerp(c, RIDGE, (0.5 - 0.5 * math.cos(th * 32)) * nh.smoothstep(0.62, 0.8, r))
    return ep.mottle(c, co, 0.05)


def build():
    rng = random.Random(2)
    mb = nh.MeshBuilder()
    # the animals only: no mat or sand patch under them
    for x, y, R in [(0, 0, 0.22), (0.4, 0.15, 0.16), (-0.36, 0.2, 0.15), (0.12, -0.42, 0.14), (-0.3, -0.32, 0.12)]:
        d = ep.polar_disc(R, lambda r, th, R=R: height(r, th) * R, color, rings=16, segs=60)
        ep.place(d[0], x, y, rng.uniform(0, 72))
        ep.add(mb, d)
    return ep.finish(mb, "Arkarua")


if __name__ == "__main__":
    ep.export(build, "Arkarua")
