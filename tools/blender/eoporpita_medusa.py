"""
Procedural Eoporpita medusa (Ediacaran, South Australia), shown as the floating, Porpita-like
colony it was first described as: a round, flat disc with concentric rings and fine radial
ridges, a raised central boss, and a dense fringe of short radiating tentacles round the rim
with a second ring of shorter ones beneath. Blue-violet like the living blue button.
Float style: the disc sits on the water line (z = 0), tentacles spread just below.

Usage:
  blender --background --python tools/blender/eoporpita_medusa.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Eoporpita.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

DISC = (0.36, 0.46, 0.78)
RIDGE = (0.22, 0.28, 0.58)
BOSS = (0.62, 0.70, 0.90)
TENT = (0.30, 0.52, 0.92)
TENT2 = (0.46, 0.44, 0.86)
CLUB = (0.62, 0.74, 0.98)
R = 0.30          # central disc; the club fringe reaches to about 2x this (fossil: Wade 1972)
RINGS = 5         # concentric ring-like chambers between the dome and the fringe
DOME = 0.36       # raised central dome, fraction of R


def disc_color(co, n):
    rr = math.hypot(co.x, co.y) / R
    ring = math.cos(max(0.0, rr - DOME) / (1.0 - DOME) * RINGS * math.tau) * 0.5 + 0.5
    rad = math.sin(math.atan2(co.y, co.x) * 40) * 0.5 + 0.5
    c = nh.lerp(DISC, RIDGE, 0.55 * nh.smoothstep(0.75, 1.0, 1.0 - ring) + 0.25 * nh.smoothstep(0.7, 1.0, rad) * rr)
    return nh.lerp(BOSS, c, nh.smoothstep(DOME * 0.8, DOME * 1.1, rr))


def club(mb, ang, r0, length, thick, z0, lift, color, seed):
    """One club-shaped radial structure: slender at the disc, swelling to a rounded tip."""
    import random
    rng = random.Random(seed)
    d = Vector((math.cos(ang), math.sin(ang), 0.0))
    side = Vector((-d.y, d.x, 0.0))
    wob = (rng.random() - 0.5) * 0.10 * length
    pts, rad = [], []
    for k, (f, w) in enumerate(((0.0, 0.45), (0.35, 0.55), (0.65, 0.85), (0.85, 1.0), (0.97, 0.75), (1.0, 0.0))):
        p = d * (r0 + f * length) + side * (wob * f * f)
        p.z = z0 + lift * f - 0.05 * length * f * f
        pts.append(p)
        rad.append(thick * w)
    mb.add(nh.tube(pts, rad, sides=5, scale_xy=(1.0, 0.6)), color)


def build():
    mb = nh.MeshBuilder()

    def deform(n):
        rr = math.hypot(n.x, n.y)
        # raised central dome, then ridged concentric chambers falling to a thin rim
        ring = math.cos(max(0.0, rr - DOME) / (1.0 - DOME) * RINGS * math.tau)
        return 1.0 + 0.10 * ring * nh.smoothstep(DOME * 0.9, DOME * 1.2, rr)
    disc = nh.uv_ellipsoid((0, 0, 0), (R, R, 0.045), segments=48, rings=28, deform=deform)
    mb.add(disc, disc_color)
    mb.add(nh.ellipsoid((0, 0, 0.03), (R * DOME, R * DOME, 0.05), subdivisions=3), BOSS)
    # low ridges between the concentric chambers
    for j in range(1, 4):
        rr = R * (DOME + (0.86 - DOME) * j / 3.5)
        z = 0.045 * math.sqrt(max(0.0, 1.0 - (rr / R) ** 2)) - 0.002
        ring = [Vector((rr * math.cos(a), rr * math.sin(a), z))
                for a in (k / 40 * math.tau for k in range(41))]
        mb.add(nh.tube(ring, [0.010] * len(ring), sides=5, cap_start=False, cap_end=False,
                       scale_xy=(1.0, 0.7)), RIDGE)
    # two series of club-shaped structures (Wikipedia / Wade 1972): an outer series of fairly
    # uniform length, and an inner series of shorter, variable ones lying over them
    n_out, n_in = 64, 48
    for k in range(n_out):
        a = k / n_out * math.tau
        club(mb, a, R * 0.86, 0.27, 0.030, -0.012, -0.02, TENT, 100 + k)
    for k in range(n_in):
        a = (k + 0.5) / n_in * math.tau
        ln = 0.12 + 0.06 * ((k * 37) % 7) / 6.0
        club(mb, a, R * 0.80, ln, 0.030, 0.012, 0.01, TENT2, 300 + k)
    obj = mb.to_object("Eoporpita", roughness=0.35)
    return obj


if __name__ == "__main__":
    ec.export(build, "Eoporpita", views=((35, 30), (-90, 6), (0, 80)))
