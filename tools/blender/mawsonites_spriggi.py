"""
Procedural Mawsonites spriggi (Ediacaran disc) for the map, Fixed style.

A large, flower-like disc: a smooth central dome surrounded by rings of rounded lobes that
grow bigger and more numerous toward the margin, so the whole looks like a rosette or a
cauliflower seen from above. One big individual and a young one. Warm sandy-pink, the lobes
picked out by darker furrows. Pivot at the base (z = 0), faces -Y.

Output: Assets/Resources/Models/Species/Mawsonites.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b2_ediacaran_plan as ep  # noqa: E402

LOBE = (0.88, 0.70, 0.56)
BODY = (0.74, 0.55, 0.42)
FURROW = (0.42, 0.28, 0.20)
CORE = (0.92, 0.80, 0.64)
# inner rings of small round bosses that grow larger outward: (radius fraction, count)
RINGS = [(0.24, 9), (0.34, 12), (0.45, 15)]
OUTER = 13            # large, irregular, radially elongate peripheral lobes


def jit(i, k):
    """Fixed pseudo-random 0..1 per (i, k) so the lobes are irregular but repeatable."""
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def field(r, th):
    """(boss 0..1, cleft 0..1, ring groove 0..1) at polar (r fraction, th)."""
    boss = 0.0
    for i, (rc, n) in enumerate(RINGS):
        w = 0.035 + 0.012 * i
        k = round((th * n / math.tau) - i * 0.3)
        a = (k + i * 0.3) * math.tau / n + (jit(i, k) - 0.5) * 0.25
        d = math.atan2(math.sin(th - a), math.cos(th - a)) * r
        rr = rc + (jit(k, i) - 0.5) * 0.03
        boss = max(boss, math.exp(-((r - rr) / w) ** 2 - (d / (w * 1.1)) ** 2))
    # peripheral zone: big, irregular, radially elongate lobes (teardrops widening outward)
    # separated by deep clefts
    k = round(th * OUTER / math.tau)
    kk = k % OUTER
    a = k * math.tau / OUTER + (jit(7, kk) - 0.5) * 0.22
    r0 = 0.50 + 0.10 * jit(kk, 1)
    r1 = 0.90 + 0.08 * jit(kk, 2)
    t = (r - r0) / (r1 - r0)
    half = math.pi / OUTER * (0.85 + 0.35 * max(0.0, min(1.0, t))) * (0.9 + 0.25 * jit(kk, 3))
    d = abs(math.atan2(math.sin(th - a), math.cos(th - a))) / half
    rad = math.sin(math.pi * max(0.0, min(1.0, t))) ** 0.7 if 0.0 < t < 1.0 else 0.0
    lobe = rad * max(0.0, 1.0 - d * d) * (0.75 + 0.25 * jit(kk, 5))
    zone = nh.smoothstep(0.48, 0.58, r)
    cleft = zone * nh.smoothstep(0.80, 1.0, d) * nh.smoothstep(1.5, 1.1, d) * rad
    boss = max(boss, lobe)
    groove = math.exp(-((r - 0.155) / 0.02) ** 2)        # annular groove round the centre
    return boss, cleft, groove


def height(r, th):
    boss, cleft, groove = field(r, th)
    h = 0.075 * (1 - r * r) ** 0.6 + 0.008                      # low dome (fractions of R)
    h += 0.10 * math.exp(-(r / 0.13) ** 1.4)                    # steeply conical centre
    h += 0.008 * math.cos(r * 2 * math.pi / 0.045) * nh.smoothstep(0.14, 0.05, r)  # fine rings on the cone
    h += 0.045 * boss - 0.02 * cleft - 0.025 * groove
    h -= 0.008 * (0.5 + 0.5 * math.cos(th * 34)) * nh.smoothstep(0.5, 0.7, r)  # radial furrows, outer half
    return h * R_DISC


def color(r, th, co):
    boss, cleft, groove = field(r, th)
    c = nh.lerp(FURROW, LOBE, nh.smoothstep(0.1, 0.7, boss))
    c = nh.lerp(c, BODY, 0.3 * (1 - boss))
    c = nh.lerp(c, CORE, math.exp(-(r / 0.13) ** 2))
    c = nh.lerp(c, FURROW, max(cleft * 0.8, groove * 0.7))
    return ep.mottle(c, co, 0.06, scale=140.0)


R_DISC = 0.062        # 12.4 cm across (sizeCm 12)


def build():
    global R_DISC
    mb = nh.MeshBuilder()
    R_DISC = 0.062
    d = ep.polar_disc(R_DISC, height, color, rings=36, segs=100)
    ep.place(d[0], -0.010, 0.005)
    ep.add(mb, d)
    R_DISC = 0.030                                           # a younger, smaller one nearby
    d = ep.polar_disc(R_DISC, height, color, rings=22, segs=64)
    ep.place(d[0], 0.070, -0.045, 40)
    ep.add(mb, d)
    return ep.finish(mb, "Mawsonites")


if __name__ == "__main__":
    ep.export(build, "Mawsonites")
