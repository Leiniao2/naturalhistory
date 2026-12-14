"""
Procedural Attenborites janeae (Ediacaran problematic animal) for the map, Fixed style.

Tiny, plump ovals, under a centimetre long, lying in small groups on the mat, their surface
wrinkled by irregular lengthwise grooves and ridges like a raisin. What they were remains a
mystery. A cluster of eight. Plum-brown with darker grooves. Pivot at the base (z = 0),
faces -Y.

Output: Assets/Resources/Models/Species/Attenborites.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b2_ediacaran_plan as ep  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

SKIN = (0.58, 0.36, 0.30)
LIGHT = (0.78, 0.54, 0.44)
GROOVE = (0.30, 0.16, 0.14)


STRETCH = 1.39   # length / width of the oval (fossil ~1.3-1.5)


def wrinkle(x, y, sd):
    # dense, irregular, roughly parallel furrows running lengthwise and a little obliquely
    # (Droser et al. 2018: the "raisin"); x, y in -1..1 of the oval
    p = Vector((x * 1.3 + sd.x, y * 1.3 + sd.y, sd.z))
    warp = 0.5 * noise.noise(p) + 0.25 * noise.noise(p * 2.3)
    t = (x * 0.92 + y * 0.25) * 26.0 + warp * 5.0
    return math.cos(t) * (0.7 + 0.3 * noise.noise(p * 1.7 + Vector((3, 1, 2))))


def raisin(rng, L):
    sd = Vector((rng.uniform(0, 50), rng.uniform(0, 50), rng.uniform(0, 50)))
    R, H = L * 0.5 / STRETCH, L * 0.25

    def xy(r, th):
        return r * math.cos(th), r * math.sin(th)

    def height(r, th):
        x, y = xy(r, th)
        dome = (1 - r ** 2.0) ** 0.6
        return H * (dome * (1 + 0.10 * wrinkle(x, y, sd) * nh.smoothstep(0.0, 0.25, dome))) + L * 0.01

    def color(r, th, co):
        w = wrinkle(*xy(r, th), sd)
        c = nh.lerp(SKIN, LIGHT, nh.smoothstep(0.2, 1.0, w))
        return ep.mottle(nh.lerp(c, GROOVE, nh.smoothstep(-0.4, -1.0, w) * 0.8), co, 0.04)

    bm, vcol = ep.polar_disc(R, height, color, rings=22, segs=44)
    for v in bm.verts:
        v.co.y *= STRETCH
    return bm, vcol


def build():
    rng = random.Random(12)
    mb = nh.MeshBuilder()
    # the animals only: no mat or sand patch under them
    spots = []
    while len(spots) < 5:
        a, rr = rng.uniform(0, math.tau), rng.uniform(0, 0.45)
        L = rng.uniform(0.25, 0.42)
        x, y = math.cos(a) * rr, math.sin(a) * rr
        if all(math.hypot(x - p, y - q) > (L + s) * 0.5 for p, q, s in spots):
            spots.append((x, y, L))
    for x, y, L in spots:
        part = raisin(rng, L)
        ep.place(part[0], x, y, rng.uniform(0, 180))
        ep.add(mb, part)
    return ep.finish(mb, "Attenborites")


if __name__ == "__main__":
    ep.export(build, "Attenborites")
