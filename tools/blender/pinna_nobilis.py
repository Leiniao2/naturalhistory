"""
Procedural Pinna nobilis (noble pen shell, Mediterranean; the largest bivalve of the region,
up to 1.2 m) for map colonies (Fixed).

Three tall, narrow, wedge- or ham-shaped shells standing upright with the pointed beak end
buried in the sand among a few long ribbon blades of Posidonia seagrass: thin, translucent
brownish-amber valves, darker toward the buried beak, the straight dorsal margin on one side
and the convex ventral margin on the other, the broad rounded upper end carrying radial rows
of fluted, spoon-like scales and fine growth lines; a few golden byssus threads at the base.
Pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/pinna_nobilis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PinnaNobilis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "PinnaNobilis"
DARK = (0.26, 0.14, 0.07)
AMBER = (0.56, 0.31, 0.12)
LIGHT = (0.80, 0.56, 0.28)
SCALE = (0.86, 0.66, 0.40)
GRASS = (0.22, 0.40, 0.14)
GRASS_TIP = (0.50, 0.52, 0.24)
BYSSUS = (0.78, 0.60, 0.26)

# outline in a "round" working space (u is squeezed by SQUEEZE afterwards): beak at the bottom,
# straight dorsal margin at -u, convex ventral margin at +u, broad rounded top
OUT = sh.outline_from_pts([(0.0, -0.66), (0.12, -0.46), (0.28, -0.12), (0.46, 0.26), (0.56, 0.50),
                           (0.44, 0.63), (0.12, 0.67), (-0.20, 0.63), (-0.38, 0.46), (-0.32, 0.10),
                           (-0.17, -0.30), (-0.06, -0.55)])
UMBO = (0.0, -0.66)
PEAK = (0.04, 0.05)
INFL, POWER = 0.085, 0.55
SQUEEZE = 0.50
RIBS = 26.0


def sculpt(u, v, t):
    rib = sh.radial(u, v, UMBO, RIBS)
    return 0.008 * rib * nh.smoothstep(-0.2, 0.3, v)


def col(p, n):
    u, v = p.y, p.z
    d = sh.dist(u, v, UMBO)
    g = 0.5 + 0.5 * math.sin(d * 70 + noise.noise(p * 6) * 2.0)
    c = nh.lerp(DARK, AMBER, nh.smoothstep(0.1, 0.7, d))
    c = nh.lerp(c, LIGHT, 0.6 * nh.smoothstep(0.75, 1.2, d))
    c = nh.lerp(c, SCALE, 0.35 * nh.smoothstep(0.7, 1.0, sh.radial(u, v, UMBO, RIBS)) * nh.smoothstep(0.0, 0.4, v))
    c = nh.lerp(c, DARK, 0.25 * nh.smoothstep(0.75, 1.0, g))
    return nh.lerp(c, DARK, nh.smoothstep(0.02, 0.006, abs(p.x)))


def surface(a, t, side):
    """A point on the valve (local frame, before the squeeze) at polar angle a, fraction t."""
    R = OUT(a)
    u = (1 - t) * PEAK[0] + t * R * math.cos(a)
    v = (1 - t) * PEAK[1] + t * R * math.sin(a)
    w = INFL * (1.0 - t ** 2) ** POWER + sculpt(u, v, t) * min(1.0, (1.0 - t) * 6 + 0.25)
    return Vector((side * w, u, v))


def scales(mb, m):
    """Radial rows of fluted, upward-pointing spoon scales on the broad upper end."""
    rot = m.to_3x3()
    up = (rot @ Vector((0, 0, 1))).normalized()
    k = m.to_scale().z
    for side in (1, -1):
        out = (rot @ Vector((side, 0, 0))).normalized()
        for j in range(9):
            a = math.radians(22 + j * 17)
            for i, t in enumerate((0.55, 0.68, 0.80, 0.91)):
                if (i + j) % 2 and t < 0.7:
                    continue
                p = m @ surface(a, t, side)
                L = (0.03 + 0.015 * t) * k
                tip = p + up * L + out * L * 0.8
                mid = p.lerp(tip, 0.5) + out * L * 0.1
                mb.add(nh.tube([p - out * 0.004, mid, tip], [0.016 * k, 0.017 * k, 0.008 * k], sides=5,
                               scale_xy=(1.0, 0.35)), SCALE)


def pen(mb, m):
    msq = m @ Matrix.Diagonal((1.0, SQUEEZE, 1.0, 1.0))
    sh.clam(mb, msq, OUT, INFL, col, peak=PEAK, power=POWER, sculpt=sculpt, n_r=14, n_a=40, inner=False)
    scales(mb, msq)


def blade(mb, base, yaw, lean, length, rnd):
    d = Vector((math.cos(yaw) * lean, math.sin(yaw) * lean, 1.0)).normalized()
    side = Vector((-math.sin(yaw), math.cos(yaw), 0))
    pts, radii = [], []
    p = Vector(base)
    for i in range(7):
        t = i / 6
        pts.append(p.copy())
        radii.append(0.022 * (1.0 - 0.6 * t ** 3))
        d = (d + Vector((math.cos(yaw), math.sin(yaw), 0)) * 0.12 * t + side * rnd.uniform(-0.05, 0.05)).normalized()
        p = p + d * length / 6
    radii[-1] = 0.004
    mb.add(nh.tube(pts, radii, sides=4, scale_xy=(1.0, 0.12)),
           lambda co, n, z0=base[2], L=length: nh.lerp(GRASS, GRASS_TIP, nh.smoothstep(0.4, 1.0, (co.z - z0) / L)))


def build():
    mb = nh.MeshBuilder()
    rnd = sh.seeded(11)
    sh.sand(mb, 1.0, ((0.66, 0.60, 0.46), (0.78, 0.72, 0.58)))
    # beak buried: centre of the outline lifted so about a fifth of the shell is under the sand
    for x, y, yaw, tilt, k in ((-0.05, -0.12, 25, 6, 1.0), (0.42, 0.30, -40, -9, 0.82), (-0.45, 0.32, 140, 10, 0.72)):
        m = (Matrix.Translation((x, y, 0.56 * k)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(tilt), 4, "Y") @ Matrix.Scale(k, 4))
        pen(mb, m)
        sh.byssus(mb, (x, y, 0.05), rnd, n=5, reach=0.05, spread=0.10, col=BYSSUS, z=0.022)
    # Posidonia tufts: a few long ribbon blades
    for bx, by, nb in ((0.30, -0.45, 4), (-0.55, -0.30, 3), (0.65, -0.05, 3), (-0.10, 0.62, 4), (0.05, 0.25, 2)):
        for q in range(nb):
            blade(mb, (bx + rnd.uniform(-0.04, 0.04), by + rnd.uniform(-0.04, 0.04), 0.0),
                  rnd.uniform(0, math.tau), rnd.uniform(0.1, 0.35), rnd.uniform(0.55, 0.95), rnd)
    return sh.finish_buried(mb, NAME, roughness=0.45)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
