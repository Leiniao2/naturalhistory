"""
Procedural Aspidella terranovica (Ediacaran disc) for the map, Fixed style.

A scatter of small, low, rounded discs, each with a raised rim, concentric rings,
short radial rays and a small central pimple, the buried holdfast-like bodies that crowd
Newfoundland's oldest seafloors. Nine discs of different sizes; grey-buff with darker rings and rays.
Pivot at the base (z = 0), faces -Y.

Output: Assets/Resources/Models/Species/Aspidella.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b2_ediacaran_plan as ep  # noqa: E402

LIGHT = (0.88, 0.80, 0.70)
BODY = (0.72, 0.62, 0.52)
DARK = (0.40, 0.36, 0.32)
RAYS = 24


def height(r, th):
    """Low, gently convex disc (relief ~0.12 of the diameter): a small rounded central pimple
    inside a ring groove, a raised inner ring, a flat-ish zone with short radial rays, and a
    rounded raised rim (Gehling et al. 2000; Wikipedia: concentric rings, centripetal rays)."""
    h = 0.085 * (1 - r * r) ** 0.5                         # low convex disc
    h += 0.035 * math.exp(-(r / 0.09) ** 2)                # rounded central pimple
    h -= 0.014 * math.exp(-((r - 0.17) / 0.04) ** 2)       # groove round the pimple
    h += 0.016 * math.exp(-((r - 0.30) / 0.045) ** 2)      # inner concentric ring
    h += 0.030 * math.exp(-((r - 0.86) / 0.075) ** 2)      # raised outer rim
    ray = nh.smoothstep(0.38, 0.5, r) * (1 - nh.smoothstep(0.74, 0.82, r))
    h += 0.007 * math.cos(th * RAYS) * ray
    return h + 0.012


def color(r, th, co):
    ray = nh.smoothstep(0.38, 0.5, r) * (1 - nh.smoothstep(0.74, 0.82, r))
    c = nh.lerp(BODY, DARK, (0.5 + 0.5 * math.cos(th * RAYS)) * 0.3 * ray)
    c = nh.lerp(c, LIGHT, 0.7 * (math.exp(-((r - 0.86) / 0.07) ** 2) + math.exp(-((r - 0.30) / 0.04) ** 2)
                                 + math.exp(-(r / 0.08) ** 2)))
    c = nh.lerp(c, DARK, 0.45 * (math.exp(-((r - 0.17) / 0.035) ** 2) + math.exp(-((r - 0.72) / 0.05) ** 2)))
    return ep.mottle(c, co)


def build():
    rng = random.Random(3)
    mb = nh.MeshBuilder()
    spots = [(0.0, 0.0, 0.26)]
    while len(spots) < 9:
        a, rr = rng.uniform(0, math.tau), rng.uniform(0.25, 0.66)
        R = rng.uniform(0.06, 0.17)
        x, y = math.cos(a) * rr, math.sin(a) * rr
        if all(math.hypot(x - p, y - q) > R + s + 0.03 for p, q, s in spots):
            spots.append((x, y, R))
    for x, y, R in spots:
        d = ep.polar_disc(R, lambda r, th, R=R: height(r, th) * R * 2.0, color, rings=11, segs=RAYS * 2)
        ep.place(d[0], x, y, rng.uniform(0, 360))
        ep.add(mb, d)
    return ep.finish(mb, "Aspidella")


if __name__ == "__main__":
    ep.export(build, "Aspidella")
