"""
Procedural Crassostrea gigantissima (giant oyster, Eocene coasts of the Gulf of Mexico and
Europe) for map colonies (Fixed).

Enormous oysters 30-40 cm long and a few kilograms each: long, narrow, tongue-shaped shells,
very thick and heavy, the deep lower valve built up of coarse stacked layers whose frilly edges
stand out all round as rough steps; the flatter upper valve rough too. Chalky grey-white and
buff with dull purple-brown and grey streaks, the old layer edges darker, a greenish film of
algae on the oldest parts. They grow cemented to one another into a small bank: big shells lying
across each other on the mud, younger ones fixed on top and rising steeply, a few dead valves
among them. Pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/crassostrea_gigantissima.py -- [--render out.png]
  (add --quality --detail shell for the LODs and normal map)

Output: Assets/Resources/Models/Species/CrassostreaGigantissima.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "CrassostreaGigantissima"
WHITE = (0.84, 0.81, 0.74)
BUFF = (0.70, 0.62, 0.48)
STREAK = (0.40, 0.30, 0.30)
EDGE = (0.32, 0.29, 0.25)
ALGAE = (0.42, 0.46, 0.32)
INSIDE = (0.88, 0.86, 0.82)
MUD = ((0.38, 0.35, 0.29), (0.50, 0.46, 0.38))

UMBO = (0.0, 0.62)


def make_outline(seed):
    """Long and narrow, tongue-shaped, a little irregular (hinge at +v)."""
    rnd = sh.seeded(seed)
    base = [(0.0, 0.66), (-0.12, 0.54), (-0.18, 0.20), (-0.21, -0.18), (-0.20, -0.50), (-0.10, -0.66),
            (0.04, -0.68), (0.17, -0.56), (0.21, -0.22), (0.18, 0.18), (0.12, 0.52)]
    bend = rnd.uniform(-0.08, 0.08)
    return sh.outline_from_pts([(x * rnd.uniform(0.85, 1.15) + bend * (0.6 - y) ** 2, y * rnd.uniform(0.95, 1.04))
                                for x, y in base])


LAYERS = 5.0
PEAK = (0.0, 0.35)


def layer(t, u, v):
    """0..1 within each growth layer, from its inner (older) side to its frilly outer edge."""
    x = t * LAYERS + 0.25 * noise.noise(Vector((u, v, 0)) * 4)
    return x - math.floor(x)


def sculpt(u, v, t):
    """Coarse stacked growth layers: a sawtooth in the ring parameter t, so each layer's edge
    falls on a ring of the mesh and steps out sharply over the next one."""
    return 0.05 * (1.0 - layer(t, u, v)) * nh.smoothstep(0.1, 0.3, t)


def warp(u, v):
    a = math.atan2(u - UMBO[0], -(v - UMBO[1]))
    return 0.03 * math.sin(a * 9 + v * 6) * nh.smoothstep(0.5, 1.1, sh.dist(u, v, UMBO))


def ring_param(outline, u, v):
    """The ring parameter t of point (u, v) on a valve (inverse of valve()'s mapping)."""
    pu, pv = PEAK
    target = math.atan2(v - pv, u - pu)
    a = target
    for _ in range(6):
        R = outline(a)
        g = math.atan2(R * math.sin(a) - pv, R * math.cos(a) - pu)
        a += (target - g + math.pi) % math.tau - math.pi
    R = outline(a)
    span = math.hypot(R * math.cos(a) - pu, R * math.sin(a) - pv)
    return min(1.0, math.hypot(u - pu, v - pv) / max(span, 1e-6))


def make_col(outline):
    def col(p, n):
        u, v = p.x, p.y
        t = ring_param(outline, u, v)
        c = nh.lerp(WHITE, BUFF, 0.5 + 0.6 * noise.noise(p * 4))
        streak = 0.5 + 0.5 * math.cos(math.atan2(u, -(v - UMBO[1])) * 24 + noise.noise(p * 5) * 2)
        c = nh.lerp(c, STREAK, 0.45 * nh.smoothstep(0.7, 0.95, streak) * nh.smoothstep(0.3, 0.6, t))
        c = nh.lerp(c, EDGE, 0.65 * nh.smoothstep(0.55, 0.95, layer(t, u, v)) * nh.smoothstep(0.1, 0.3, t))
        return nh.lerp(c, ALGAE, 0.55 * nh.smoothstep(0.4, 0.1, t) * (0.5 + 0.5 * noise.noise(p * 8)))
    return col


def oyster(mb, m, seed):
    out = make_outline(seed)
    sh.clam(mb, m, out, 0.07, make_col(out), infl2=0.20, peak=PEAK, power=0.5, sculpt=sculpt,
            kind="lay", warp=warp, n_r=15, n_a=26, inner=False)


def dead_valve(mb, m, seed):
    """An old single lower valve, hollow side up, pale and smooth inside."""
    out = make_outline(seed)
    col = make_col(out)
    inv = m.inverted()
    bm = sh.valve(out, 0.18, -1, peak=PEAK, power=0.5, kind="lay", n_r=8, n_a=24,
                  edge=0.03, warp=warp)
    nh.transform(bm, m)
    rot = m.to_3x3().inverted()

    def c(co, n):
        return nh.lerp(INSIDE, BUFF, 0.3 * nh.smoothstep(0.2, 0.6, noise.noise(co * 5))) if (rot @ n).z > 0.0 \
            else col(inv @ co, n)
    mb.add(bm, c)


def build():
    mb = nh.MeshBuilder()
    sh.mud(mb, 1.0, MUD, seed=6)
    # (x, y, z, yaw, pitch, roll, scale, seed): big old shells lying across each other, younger
    # ones cemented on top and rising steeply (hinge down, growing edge up)
    spots = [(-0.05, -0.20, 0.15, 70, 0, 4, 0.95, 1), (0.10, 0.18, 0.17, 105, -4, -6, 0.9, 2),
             (-0.30, 0.10, 0.22, 40, 8, 10, 0.75, 3), (0.42, -0.10, 0.15, 135, 4, 0, 0.7, 4),
             (-0.02, 0.02, 0.42, 160, -60, 10, 0.65, 5), (-0.20, -0.02, 0.40, 95, -55, -15, 0.6, 6),
             (0.20, -0.06, 0.38, 220, -50, 15, 0.55, 10), (-0.40, -0.40, 0.12, -10, 4, -4, 0.55, 7)]
    for x, y, z, yaw, pitch, roll, k, seed in spots:
        m = (Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(pitch), 4, "X") @ Matrix.Rotation(math.radians(roll), 4, "Y") @
             Matrix.Scale(k, 4))
        oyster(mb, m, seed)
    for x, y, yaw, k, seed in ((0.50, -0.50, -30, 0.5, 8), (0.52, 0.45, 110, 0.45, 9)):
        m = (Matrix.Translation((x, y, 0.10 * k + 0.02)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Scale(k, 4))
        dead_valve(mb, m, seed)
    return sh.finish_fixed(mb, NAME, roughness=0.8)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
