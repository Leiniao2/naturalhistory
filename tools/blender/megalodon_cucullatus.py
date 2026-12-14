"""
Procedural Megalodon cucullatus (Middle Devonian megalodontid clam, reef flats of Europe) for map
colonies (Fixed).

A heavy, very thick, swollen, heart-shaped clam 10-15 cm long: the two valves are so inflated
the shell is nearly as wide as it is long, and their beaks rise high above the hinge and curl
forward and down like a pair of ram's horns, set apart from each other. Smooth but for coarse
concentric growth steps; dull ivory-cream with grey-brown growth bands, the beaks worn chalky
white. They lie half buried in the reef-flat mud, beaks up and forward (cut flat at the sea-floor
level; no mud or rubble modelled, only the animals). Pivot on the sea floor, facing -Y.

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

# lateral outline (u: anterior -, posterior +; v: dorsal +): an oblique teardrop narrowing to the
# terminal anterior beak (M. cucullatus, Devon/Paffrath specimens: L : H : W ~ 1 : 0.66 : 0.58)
UMBO = (-0.34, 0.15)
OUT = sh.outline_from_pts([(-0.50, 0.15), (-0.40, 0.27), (-0.14, 0.33), (0.16, 0.32), (0.38, 0.20), (0.48, 0.00),
                           (0.42, -0.20), (0.22, -0.32), (-0.06, -0.33), (-0.30, -0.22), (-0.46, -0.02)])
INFL = 0.29


def sculpt(u, v, t):
    x = sh.dist(u, v, UMBO) * 11 + 0.12 * noise.noise(Vector((u, v, 0)) * 4)
    return 0.006 * (1.0 - (x - math.floor(x))) * nh.smoothstep(0.25, 0.6, t)   # growth steps


def col(p, n):
    d = sh.dist(p.y, p.z, UMBO)
    g = 0.5 + 0.5 * math.sin(d * 34 + noise.noise(p * 6) * 1.5)
    c = nh.lerp(IVORY, (0.66, 0.56, 0.42), 0.5 + 0.5 * noise.noise(p * 9))
    c = nh.lerp(c, BAND, 0.30 * nh.smoothstep(0.7, 1.0, g) * nh.smoothstep(0.15, 0.4, d))
    return nh.lerp(c, SEAM, nh.smoothstep(0.025, 0.01, abs(p.x)))


def megalodon(mb, m):
    inv = m.inverted()
    for side in (1, -1):
        bm = sh.valve(OUT, INFL, side=side, peak=UMBO, power=0.62, sculpt=sculpt, n_r=22, n_a=56, inner=False)
        nh.transform(bm, m)
        mb.add(bm, lambda co, n, inv=inv: col(inv @ co, n))
        # the beak: grows out of the umbo, coils forward, down and in toward its partner
        # (prosogyrate, tightly enrolled; the two beaks nearly touch in front)
        path = [(side * 0.15, -0.30, 0.16), (side * 0.17, -0.42, 0.20), (side * 0.14, -0.52, 0.19),
                (side * 0.09, -0.57, 0.12), (side * 0.05, -0.55, 0.05), (side * 0.035, -0.49, 0.03), (side * 0.035, -0.45, 0.06)]
        horn = nh.tube(path, [0.13, 0.105, 0.08, 0.06, 0.04, 0.022, 0.0], sides=16)
        nh.transform(horn, m)
        base = Vector(path[0])
        mb.add(horn, lambda co, n, inv=inv, b=base: nh.lerp(col(inv @ co, n), CHALK,
                                                           0.35 * nh.smoothstep(0.15, 0.35, ((inv @ co) - b).length)))


def build():
    mb = nh.MeshBuilder()
    # half buried, ventral margin down below the sea floor, beaks up and toward the viewer
    for x, y, yaw, k in ((-0.05, -0.05, -15, 1.0), (0.60, 0.50, 150, 0.7)):
        m = (Matrix.Translation((x, y, 0.20 * k)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(-6), 4, "Y") @ Matrix.Scale(k, 4))
        megalodon(mb, m)
    return sh.finish_buried(mb, NAME, roughness=0.55)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
