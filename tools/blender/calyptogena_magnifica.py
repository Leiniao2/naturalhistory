"""
Procedural Calyptogena magnifica (giant vent clam, hydrothermal vents of the East Pacific Rise,
2,500 m down) for map colonies (Fixed).

A cluster of big, elongate-oval clams up to 26 cm long wedged in the cracks between dark, glassy
basalt pillows: thick, chalky white valves, fairly smooth but for fine concentric growth lines,
with a thin flaking yellow-brown skin left only at the margins and rusty sulphide stains, the
beak toward the front end. A few gape a little along the ventral margin with the big, blood-red
foot (red with haemoglobin) poking out into the crack.
Pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/calyptogena_magnifica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CalyptogenaMagnifica.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "CalyptogenaMagnifica"
WHITE = (0.92, 0.91, 0.86)
CHALK = (0.80, 0.78, 0.72)
SKIN = (0.52, 0.44, 0.30)
RUST = (0.56, 0.34, 0.18)
FOOT = (0.72, 0.04, 0.05)
FOOT_DARK = (0.45, 0.02, 0.04)
BASALT = (0.12, 0.12, 0.13)
BASALT_DARK = (0.04, 0.04, 0.05)

# elongate oval in a working space; v (height) squeezed by SQUEEZE afterwards. Beak at -u, dorsal +v.
OUT = sh.outline_from_pts([(0.62, 0.0), (0.55, 0.42), (0.30, 0.60), (-0.05, 0.64), (-0.35, 0.58),
                           (-0.58, 0.35), (-0.64, 0.0), (-0.55, -0.38), (-0.30, -0.58), (0.0, -0.57),
                           (0.30, -0.56), (0.55, -0.38)])
SQUEEZE = 0.46
UMBO = (-0.26, 0.62)


def sculpt(u, v, t):
    return 0.004 * sh.conc(u, v, UMBO, 55) * nh.smoothstep(0.3, 0.8, t)


def col(p, n):
    u, v = p.y, p.z
    d = sh.dist(u, v, UMBO)
    g = sh.conc(u, v, UMBO, 55, noise.noise(p * 5) * 2)
    c = nh.lerp(WHITE, CHALK, 0.4 * nh.smoothstep(0.6, 1.0, g) + 0.2 * (0.5 + 0.5 * noise.noise(p * 7)))
    rr = math.hypot(u, v) / OUT(math.atan2(v, u))
    c = nh.lerp(c, SKIN, 0.75 * nh.smoothstep(0.84, 0.97, rr) * (0.6 + 0.4 * noise.noise(p * 9)))
    c = nh.lerp(c, RUST, 0.35 * nh.smoothstep(0.3, 0.7, noise.noise(p * 3 + Vector((5, 1, 2)))))
    return nh.lerp(c, SKIN, nh.smoothstep(0.015, 0.006, abs(p.x)))


def clam(mb, m, foot=False):
    msq = m @ Matrix.Diagonal((1.0, 1.0, SQUEEZE, 1.0))
    sh.clam(mb, msq, OUT, 0.19, col, peak=(-0.1, 0.12), power=0.5, sculpt=sculpt, n_r=10, n_a=36,
            inner=False)
    if foot:   # the blood-red foot poking out of the ventral gape, curling down into the crack
        k = m.to_scale().x
        pts = [m @ Vector(q) for q in ((0.0, -0.28, -0.12), (0.0, -0.36, -0.34), (0.0, -0.34, -0.54),
                                       (0.0, -0.20, -0.66), (0.0, -0.04, -0.64))]
        mb.add(nh.tube(pts, [0.10 * k, 0.12 * k, 0.11 * k, 0.08 * k, 0.0], sides=10, scale_xy=(1.0, 0.65)),
               lambda co, n: nh.lerp(FOOT, FOOT_DARK, 0.5 + 0.5 * noise.noise(co * 9)))
        lips = [m @ Vector((0.0, u, -0.25)) for u in (-0.50, -0.38, -0.24, -0.10, 0.04)]
        mb.add(nh.tube(lips, [0.02 * k] * 5, sides=6), FOOT_DARK)


def build():
    mb = nh.MeshBuilder()
    sh.mud(mb, 1.0, ((0.16, 0.15, 0.14), (0.26, 0.24, 0.20)))
    # basalt pillows either side of a crack running along Y
    for c, r, seed in (((-0.62, 0.30, 0.0), (0.36, 0.42, 0.20), 4), ((-0.58, -0.40, 0.0), (0.34, 0.36, 0.17), 5),
                       ((0.62, 0.15, 0.0), (0.34, 0.50, 0.19), 11), ((0.56, -0.60, 0.0), (0.30, 0.30, 0.15), 6),
                       ((0.0, 0.82, 0.0), (0.26, 0.18, 0.12), 8)):
        sh.rock(mb, c, r, BASALT, BASALT_DARK, seed=seed)
    # clams in the crack, ventral margin (and foot) down
    spots = [(0.06, -0.36, 0.16, 8, -62, 0.62, True), (-0.10, 0.22, 0.17, 172, 10, 0.66, False),
             (0.12, 0.30, 0.20, -12, 55, 0.56, True), (-0.30, -0.02, 0.30, 190, -30, 0.50, False),
             (0.36, -0.12, 0.30, 15, 40, 0.48, False), (-0.22, -0.72, 0.12, 40, -70, 0.50, True),
             (0.34, 0.66, 0.22, 150, 25, 0.44, False)]
    for x, y, z, yaw, roll, k, foot in spots:
        m = (Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(roll), 4, "Y") @ Matrix.Scale(k, 4))
        clam(mb, m, foot)
    return sh.finish_buried(mb, NAME, roughness=0.6)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
