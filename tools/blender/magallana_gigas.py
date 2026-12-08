"""
Procedural Magallana gigas (Pacific oyster, native to Japan and Korea, now farmed and invasive
worldwide) for map colonies (Fixed).

A clump of elongate, irregular oysters 10-25 cm long cemented to each other and to a rock: the
deep, cupped left valve below, the flatter right valve on top, both rough with stacked, frilly
growth flakes and a few coarse radial flutes that make the margin wavy; chalky grey-white with
purple-brown streaks. Pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/magallana_gigas.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MagallanaGigas.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "MagallanaGigas"
WHITE = (0.86, 0.84, 0.80)
GREY = (0.60, 0.58, 0.56)
PURPLE = (0.30, 0.18, 0.24)
FLESH = (0.80, 0.74, 0.62)

UMBO = (0.0, 0.52)


def make_outline(seed):
    rnd = sh.seeded(seed)
    base = [(0.0, 0.55), (-0.14, 0.42), (-0.22, 0.10), (-0.26, -0.22), (-0.18, -0.45), (0.0, -0.52),
            (0.20, -0.44), (0.27, -0.16), (0.22, 0.14), (0.12, 0.42)]
    return sh.outline_from_pts([(x * rnd.uniform(0.85, 1.15), y * rnd.uniform(0.92, 1.05)) for x, y in base])


def sculpt(u, v, t):
    a = math.atan2(u - UMBO[0], -(v - UMBO[1]))
    flute = 0.5 + 0.5 * math.cos(a * 22)
    x = sh.dist(u, v, UMBO) * 7 + 0.3 * noise.noise(Vector((u, v, 0)) * 6)
    shelf = 1.0 - (x - math.floor(x))          # sawtooth: stacked growth flakes
    return 0.03 * flute * nh.smoothstep(0.3, 0.9, t) + 0.03 * shelf * nh.smoothstep(0.1, 0.4, t)


def warp(u, v):
    a = math.atan2(u - UMBO[0], -(v - UMBO[1]))
    return 0.03 * math.sin(a * 11) * nh.smoothstep(0.4, 0.9, sh.dist(u, v, UMBO))


def col(p, n):
    u, v = p.x, p.y
    a = math.atan2(u - UMBO[0], -(v - UMBO[1]))
    d = sh.dist(u, v, UMBO)
    streak = 0.5 + 0.5 * math.cos(a * 22 + noise.noise(p * 5) * 2)
    c = nh.lerp(WHITE, GREY, 0.5 + 0.5 * noise.noise(p * 9))
    c = nh.lerp(c, PURPLE, 0.75 * nh.smoothstep(0.6, 0.95, streak) * nh.smoothstep(0.15, 0.4, d))
    x = d * 7 + 0.3 * noise.noise(Vector((u, v, 0)) * 6)
    c = nh.lerp(c, (0.36, 0.30, 0.30), 0.6 * nh.smoothstep(0.8, 1.0, x - math.floor(x)))   # flake edges
    return c


def oyster(mb, m, seed):
    sh.clam(mb, m, make_outline(seed), 0.05, col, infl2=0.16, peak=(0.0, 0.25), power=0.5, sculpt=sculpt,
            kind="lay", gape=math.radians(3), hinge=(0.0, 0.5), warp=warp, n_r=10, n_a=30)
    mb.add(nh.ellipsoid(tuple(m @ Vector((0.0, -0.40, 0.0))), (0.10 * m.to_scale().x, 0.03 * m.to_scale().x,
                                                                  0.012 * m.to_scale().x), subdivisions=2), FLESH)


def build():
    mb = nh.MeshBuilder()
    sh.mud(mb, 1.0, ((0.34, 0.32, 0.27), (0.46, 0.43, 0.36)))
    sh.rock(mb, (0.0, 0.05, 0.0), (0.45, 0.40, 0.18), (0.42, 0.40, 0.36), (0.28, 0.27, 0.25), seed=5)
    spots = [(0.0, -0.15, 0.22, 10, 25, 0, 0.75, 1), (0.30, 0.25, 0.22, -70, 35, 10, 0.65, 2),
             (-0.32, 0.22, 0.20, 75, 40, -15, 0.6, 3), (-0.20, -0.45, 0.06, -30, 10, 0, 0.55, 4),
             (0.42, -0.35, 0.07, 40, 15, 5, 0.5, 5), (0.05, 0.40, 0.30, 175, 55, 0, 0.55, 6)]
    for x, y, z, yaw, pitch, roll, k, seed in spots:
        m = (Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(pitch), 4, "X") @ Matrix.Rotation(math.radians(roll), 4, "Y") @
             Matrix.Scale(k, 4))
        oyster(mb, m, seed)
    return sh.finish_fixed(mb, NAME, roughness=0.75)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
