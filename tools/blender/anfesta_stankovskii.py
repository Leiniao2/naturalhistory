"""
Procedural Anfesta stankovskii (Ediacaran trilobozoan) for the map, Fixed style.

A domed disc with three-fold symmetry: three broad, gently curved tubular lobes radiate from
the centre, each crossed by fine ridges, separated by smoother sectors with a small swelling,
all inside a narrow, plain margin. Three individuals; olive-buff with pale lobes.
Pivot at the base (z = 0), faces -Y.

Output: Assets/Resources/Models/Species/Anfesta.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b2_ediacaran_plan as ep  # noqa: E402

BODY = (0.72, 0.52, 0.42)
LOBE = (0.95, 0.82, 0.66)
STRIPE = (0.60, 0.42, 0.32)
RIM = (0.84, 0.68, 0.56)


def lobe(r, th):
    best = 0.0
    for k in range(3):
        c = k * math.tau / 3 + 0.35 * r     # sausage-like lobes, only gently curved
        d = math.atan2(math.sin(th - c), math.cos(th - c))
        x = abs(d) * max(r, 0.05) / 0.10           # constant width across: a sausage, not a wedge
        best = max(best, max(0.0, 1.0 - x * x) ** 1.3 if abs(d) < math.pi / 2 else 0.0)
    return best * nh.smoothstep(0.04, 0.16, r) * (1 - nh.smoothstep(0.50, 0.62, r))


def adist(a, b):
    return abs(math.atan2(math.sin(a - b), math.cos(a - b)))


def furrows(r, th):
    """Branched furrows across the outer disc (once read as tentacles): from beyond each lobe end
    and midway between the lobes, a furrow forks twice on its way to the margin."""
    if r < 0.5 or r > 0.86:
        return 0.0
    best = 0.0
    for k in range(6):
        c = k * math.tau / 6 + (0.35 * 0.55 if k % 2 == 0 else 0.0)
        w = 0.035 / max(r, 0.3)
        if r < 0.62:
            angs = [c]
        elif r < 0.73:
            sp = 0.16 * nh.smoothstep(0.60, 0.70, r)
            angs = [c - sp, c + sp]
        else:
            sp = 0.16
            sp2 = 0.08 * nh.smoothstep(0.71, 0.80, r)
            angs = [c - sp - sp2, c - sp + sp2, c + sp - sp2, c + sp + sp2]
        for a in angs:
            best = max(best, math.exp(-(adist(th, a) / w) ** 2))
    return best * nh.smoothstep(0.5, 0.56, r) * (1 - nh.smoothstep(0.80, 0.86, r))


def height(r, th):
    h = 0.16 * (1 - r ** 2) ** 0.6 + 0.02
    h += 0.05 * lobe(r, th)
    h -= 0.012 * furrows(r, th)
    h -= 0.012 * math.exp(-((r - 0.84) / 0.04) ** 2)
    return h


def color(r, th, co):
    lb = lobe(r, th)
    stripes = 0.5 + 0.5 * math.cos(r * 22 * math.pi)
    c = nh.lerp(BODY, nh.lerp(LOBE, STRIPE, stripes * 0.45), nh.smoothstep(0.2, 0.7, lb))
    c = nh.lerp(c, STRIPE, furrows(r, th) * 0.6)
    c = nh.lerp(c, RIM, nh.smoothstep(0.82, 0.9, r))
    return ep.mottle(c, co)


def build():
    mb = nh.MeshBuilder()
    # the animals only: no mat or sand patch under them
    for x, y, R, yaw in [(-0.1, 0.05, 0.38, 0), (0.42, -0.28, 0.22, 50), (-0.45, -0.38, 0.17, 100)]:
        d = ep.polar_disc(R, lambda r, th, R=R: height(r, th) * R / 0.38, color, rings=26 if R > 0.3 else 14, segs=104 if R > 0.3 else 56)
        ep.place(d[0], x, y, yaw)
        ep.add(mb, d)
    return ep.finish(mb, "Anfesta")


if __name__ == "__main__":
    ep.export(build, "Anfesta")
