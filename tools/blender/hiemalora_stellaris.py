"""
Procedural Hiemalora stellaris (Ediacaran disc) for the map, Fixed style.

A small domed disc ringed by a starburst of long, thin, tentacle-like rays lying out over the
sea floor, like a little sea anemone or the holdfast of a frond. Three individuals; pale amber body,
rosy rays. Pivot at the base (z = 0), faces -Y.

Output: Assets/Resources/Models/Species/Hiemalora.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b2_ediacaran_plan as ep  # noqa: E402

BODY = (0.84, 0.66, 0.46)
DARK = (0.50, 0.36, 0.26)
RAY = (0.82, 0.56, 0.48)
RAY_TIP = (0.92, 0.78, 0.70)


def one(mb, x, y, R, rng):
    # Low sack-like disc (relief ~0.12 D) with a raised central boss inside a ring groove
    # (Wikipedia diagram: a = central protrusion, c = ring), faint radial lines.
    def height(r, th):
        h = R * (0.26 * (1 - r * r) ** 0.6 + 0.04)
        h += R * 0.10 * math.exp(-(r / 0.16) ** 2)           # central boss
        h -= R * 0.035 * math.exp(-((r - 0.30) / 0.06) ** 2)  # ring groove
        return h + R * 0.012 * math.cos(th * 20) * r

    def color(r, th, co):
        c = nh.lerp((0.92, 0.78, 0.58), BODY, nh.smoothstep(0.0, 0.5, r))
        c = nh.lerp(c, DARK, 0.45 * math.exp(-((r - 0.30) / 0.07) ** 2))
        c = nh.lerp(c, DARK, (0.5 + 0.5 * math.cos(th * 20)) * 0.25 * nh.smoothstep(0.4, 0.95, r))
        return ep.mottle(c, co)

    d = ep.polar_disc(R, height, color, rings=14, segs=40)
    ep.place(d[0], x, y)
    ep.add(mb, d)
    # 16-18 long, thin, sinuous rod-like rays lying on the floor, 2-3.2 R long (diagram, slab photo)
    n = rng.randint(16, 18)
    for k in range(n):
        a = k / n * math.tau + rng.uniform(-0.12, 0.12)
        L = R * rng.uniform(2.0, 3.2)
        amp = rng.uniform(0.10, 0.22) * L
        ph = rng.uniform(0, math.tau)
        bend = rng.uniform(-0.35, 0.35)
        pts, rad = [], []
        m = 9
        r0 = R * 0.07
        for i in range(m + 1):
            t = i / m
            d0 = R * 0.9 + L * t
            ang = a + bend * t * t
            off = amp * math.sin(ph + t * 5.0) * t
            px = x + math.cos(ang) * d0 - math.sin(ang) * off
            py = y + math.sin(ang) * d0 + math.cos(ang) * off
            pz = R * (0.10 * (1 - t) + 0.035)
            pts.append((px, py, pz))
            rad.append(r0 * (1 - 0.55 * t) if i < m else 0.0)
        mb.add(nh.tube(pts, rad, sides=6),
               lambda co, n, x=x, y=y, R=R, L=L: nh.lerp(RAY, RAY_TIP, nh.smoothstep(R, R + L, math.hypot(co.x - x, co.y - y))))


def build():
    rng = random.Random(6)
    mb = nh.MeshBuilder()
    one(mb, -0.05, 0.05, 0.16, rng)
    one(mb, 0.62, -0.32, 0.10, rng)
    one(mb, -0.55, -0.55, 0.08, rng)
    return ep.finish(mb, "Hiemalora")


if __name__ == "__main__":
    ep.export(build, "Hiemalora")
