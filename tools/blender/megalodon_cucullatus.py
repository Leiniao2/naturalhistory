"""
Procedural Megalodon cucullatus (Middle Devonian megalodontid clam, reef flats of Europe) for map
colonies (Fixed).

A heavy, very thick, swollen, heart-shaped clam 10-15 cm long: the two valves are so inflated
the shell is nearly as wide as it is long, and their beaks rise high above the hinge and curl
forward and down like a pair of ram's horns, set apart from each other. Smooth but for coarse
concentric growth steps; dull ivory-cream with grey-brown growth bands, the beaks worn chalky
white. They lie half buried in pale lime mud on the reef flat, beaks up and forward, among a few
lumps of coral rubble. Pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/megalodon_cucullatus.py -- [--render out.png]
  (add --quality --detail shell for the LODs and normal map)

Output: Assets/Resources/Models/Species/MegalodonCucullatus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "MegalodonCucullatus"
IVORY = (0.78, 0.68, 0.52)
BAND = (0.46, 0.34, 0.22)
CHALK = (0.94, 0.92, 0.86)
SEAM = (0.30, 0.26, 0.20)
MUD = ((0.80, 0.78, 0.68), (0.90, 0.88, 0.78))
RUBBLE = (0.74, 0.70, 0.60)
RUBBLE_DARK = (0.56, 0.52, 0.44)

UMBO = (-0.20, 0.30)
OUT = sh.outline_from_pts([(-0.24, 0.42), (-0.42, 0.22), (-0.48, -0.06), (-0.36, -0.34), (-0.06, -0.46),
                           (0.26, -0.40), (0.46, -0.16), (0.46, 0.12), (0.26, 0.34), (0.02, 0.42)])
INFL = 0.36


def sculpt(u, v, t):
    x = sh.dist(u, v, UMBO) * 9 + 0.3 * noise.noise(Vector((u, v, 0)) * 5)
    return 0.012 * (1.0 - (x - math.floor(x))) * nh.smoothstep(0.25, 0.6, t)   # growth steps


def col(p, n):
    d = sh.dist(p.y, p.z, UMBO)
    g = 0.5 + 0.5 * math.sin(d * 34 + noise.noise(p * 6) * 1.5)
    c = nh.lerp(IVORY, (0.66, 0.56, 0.42), 0.5 + 0.5 * noise.noise(p * 9))
    c = nh.lerp(c, BAND, 0.55 * nh.smoothstep(0.7, 1.0, g) * nh.smoothstep(0.15, 0.4, d))
    return nh.lerp(c, SEAM, nh.smoothstep(0.025, 0.01, abs(p.x)))


def megalodon(mb, m):
    inv = m.inverted()
    for side in (1, -1):
        bm = sh.valve(OUT, INFL, side, peak=UMBO, power=0.38, sculpt=sculpt, n_r=16, n_a=36, inner=False)
        nh.transform(bm, m)
        mb.add(bm, lambda co, n, inv=inv: col(inv @ co, n))
        # the beak itself: a tapering horn rising from the umbo and coiling forward and down
        path = [(side * 0.18, -0.06, 0.16), (side * 0.22, -0.15, 0.32), (side * 0.23, -0.22, 0.44), (side * 0.20, -0.32, 0.52),
                (side * 0.15, -0.42, 0.50), (side * 0.12, -0.47, 0.42), (side * 0.11, -0.46, 0.35)]
        horn = nh.tube(path, [0.08, 0.16, 0.14, 0.11, 0.07, 0.04, 0.0], sides=12)
        nh.transform(horn, m)
        base = Vector(path[1])
        mb.add(horn, lambda co, n, inv=inv, b=base: nh.lerp(col(inv @ co, n), CHALK,
                                                           0.7 * nh.smoothstep(0.12, 0.4, ((inv @ co) - b).length)))


def build():
    mb = nh.MeshBuilder()
    rnd = sh.seeded(11)
    sh.mud(mb, 1.0, MUD, seed=7)
    # half buried, ventral margin down in the mud, beaks up and toward the viewer
    for x, y, yaw, k in ((-0.05, -0.05, -15, 0.95), (0.52, 0.42, 140, 0.6)):
        m = (Matrix.Translation((x, y, 0.02)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(-8), 4, "Y") @ Matrix.Scale(k, 4))
        megalodon(mb, m)
    for i, (x, y, s) in enumerate(((-0.62, 0.35, 0.12), (0.55, -0.40, 0.09), (-0.45, -0.60, 0.07),
                                   (0.05, 0.62, 0.08))):
        sh.rock(mb, (x, y, 0.0), (s * 1.3, s, s * 0.7), RUBBLE, RUBBLE_DARK, seed=3 + i, sub=2)
    sh.gravel(mb, 0.9, (RUBBLE, (0.86, 0.84, 0.76), RUBBLE_DARK), rnd, n=14, size=(0.02, 0.04))
    return sh.finish_buried(mb, NAME, roughness=0.55)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
