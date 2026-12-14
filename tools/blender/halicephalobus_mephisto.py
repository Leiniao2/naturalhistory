"""
The devil's worm (Halicephalobus mephisto), a half-millimetre nematode from hot water in
fractures deep in South African gold mines: a slender (length 33-35x width), glassy worm with a
head tapering to narrow lips and a long filiform tail, lying in a loose swirl (it grazes the bacterial film on quartz rock;
only the worm is modelled). Drift style: pivot at the centre, faces -Y.

Output: Assets/Resources/Models/Species/DevilsWorm.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b3_nematodes_minor_worm as wm  # noqa: E402
from mathutils import Vector  # noqa: E402

WORM = (0.90, 0.89, 0.84)      # glassy, faintly grey cuticle
GUT = (0.50, 0.42, 0.30)       # granular intestine seen through the body wall
PHAR = (0.78, 0.74, 0.64)      # muscular pharynx and its basal bulb
GONAD = (0.80, 0.76, 0.66)

# Borgonie et al. 2011 (Nature 474:79, Fig. 1): L 0.52-0.56 mm, a = L/width 33-35,
# b = L/pharynx 5.4-5.6, c = L/tail 4.3-4.7 (tail 110-130 um, filiform tip), V 53-57 %.
A_RATIO = 33.0
PHARYNX = 0.18
BULB = 0.165
TAIL = 0.22
VULVA = 0.55


def radius(t):
    """Max width mid-body; head narrows over the pharynx to a truncate lip region ~45 % of
    max; the tail is conoid then filiform to a hair-fine straight tip."""
    if t < 0.15:
        u = t / 0.15
        r = 0.42 + 0.58 * math.sin(u * math.pi / 2) ** 0.8
        if t < 0.012:  # rounded lip cap
            r *= math.sqrt(max(0.0, 1 - ((0.012 - t) / 0.012) ** 2)) * 0.85 + 0.15
    elif t < 1 - TAIL:
        r = 1.0 - 0.10 * max(0.0, (t - 0.62) / (1 - TAIL - 0.62))  # anal body width ~0.9
    else:
        u = (t - (1 - TAIL)) / TAIL
        r = 0.9 * (0.025 + 0.975 * (1 - u) ** 1.9)
    return r


def midline(length, n=26):
    """A loose swirl: integrate a curvature profile (a gentle S, as live worms lie on agar)."""
    pts, ang, p = [], 0.0, Vector((0.0, 0.0, 0.0))
    ds = length / n
    for k in range(n + 1):
        pts.append(p.copy())
        s = k / n
        kappa = 2.4 * math.cos(math.pi * s * 1.15) + 0.5
        ang += kappa * ds
        p = p + Vector((math.cos(ang), math.sin(ang), 0.0)) * ds
    return pts


def build():
    mb = nh.MeshBuilder()
    L = 2.0
    R = L / A_RATIO / 2
    ctrl = midline(L)

    def col(t, co, n, k):
        c = WORM
        if 0.02 < t < PHARYNX:  # pharynx: corpus, isthmus, valved basal bulb
            w = 0.55 if t < 0.11 else 0.3
            if abs(t - BULB) < 0.018:
                w = 0.8
            c = nh.lerp(WORM, PHAR, w * (0.6 + 0.4 * max(0.0, n.z)))
        elif PHARYNX < t < 1 - TAIL - 0.01:
            h = math.sin(co.x * 1271.3 + co.y * 3117.7 + co.z * 911.1) * 43758.5453
            g = 0.5 + 0.3 * (h - math.floor(h))  # granular, per vertex (not banded)
            c = nh.lerp(WORM, GUT, g * (0.7 + 0.3 * max(0.0, n.z)))
            if 0.40 < t < 0.72 and abs(t - VULVA) > 0.012:  # ovary/eggs alongside the gut
                c = nh.lerp(c, GONAD, 0.25)
        return wm.annuli(c, k, 2, 0.985)  # fine annulation; real annuli ~1 um
    wm.worm(mb, ctrl, lambda t: R * radius(t), col, rings=220, sides=12)
    return ec.centre(mb.to_object("DevilsWorm", roughness=0.3))


if __name__ == "__main__":
    nh.run(build, "DevilsWorm", background=(0.08, 0.06, 0.05), views=((35, 45), (0, 85)))
