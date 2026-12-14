"""
Procedural Pteraspis rostrata for the map: a pteraspid heterostracan, a jawless armoured
fish from the Early Devonian (Lochkovian-Pragian, about 415-410 million years ago) of
Britain and western Europe; about 20 cm long.

Built for active swimming rather than bottom grubbing: the front half of the body is
enclosed in a streamlined, spindle-shaped box of a few large plates, drawn out in front
into a long pointed rostrum overhanging the jawless mouth, with a stout dorsal spine at
the back of the shield and a pair of wing-like cornual plates sticking out sideways and
back from the flanks (perhaps acting as stabilisers, like the wings of a missile). The
small eyes are set in notches on the sides of the shield. Behind it a scale-covered
trunk ends in a hypocercal tail, whose body axis bends down into the lower lobe.

Lofted shield and trunk (nh_dev_fish / nh_early_fish); spine, cornua and tail lobes are
aerofoils / tapered spines (nh_foil, ef.spine). Colours are unknown: glossy
blue-grey dentine armour with fine growth ridges, a darker trunk.

Usage:
  blender --background --python tools/blender/pteraspis_rostrata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Pteraspis.fbx (Swim: pivot at the body centre,
facing -Y). About 1.6 units long.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_early_fish as ef  # noqa: E402
import nh_dev_fish as df  # noqa: E402
import nh_foil as nf  # noqa: E402

NAME = "Pteraspis"

PLATE = (0.48, 0.52, 0.56)
PLATE_DARK = (0.26, 0.29, 0.33)
RIDGE = (0.66, 0.70, 0.72)
SUTURE = (0.12, 0.13, 0.15)
BELLY = (0.78, 0.78, 0.74)
BACK = (0.20, 0.22, 0.25)
FLANK = (0.38, 0.40, 0.42)
BLOTCH = (0.14, 0.15, 0.17)
FIN = (0.30, 0.32, 0.35)
FIN_EDGE = (0.56, 0.58, 0.60)
RAY = (0.16, 0.17, 0.19)
MOUTH = (0.06, 0.05, 0.05)

# Shield (Agassiz/White restorations, AMNH and Paris models, dorsal-shield drawing
# Pteraspis_rostrata1.jpg): ~0.48 of the length, a conical pointed rostrum, widest at the back
# where the short cornua stick out; rounded section, a little wider than deep (front view).
PROF = ef.Profile([
    (-0.80, 0.005, 0.005, 0.005, -0.004),
    (-0.73, 0.042, 0.028, 0.024, -0.004),
    (-0.64, 0.082, 0.056, 0.048, -0.002),
    (-0.52, 0.116, 0.094, 0.072, 0.000),
    (-0.38, 0.136, 0.118, 0.088, 0.004),
    (-0.24, 0.146, 0.124, 0.092, 0.006),
    (-0.10, 0.142, 0.112, 0.084, 0.004),
    (0.02, 0.100, 0.088, 0.068, -0.004),
    (0.10, 0.072, 0.068, 0.056, -0.010),
    (0.20, 0.054, 0.052, 0.044, -0.020),
    (0.34, 0.036, 0.034, 0.030, -0.034),
    (0.50, 0.021, 0.020, 0.018, -0.055),
    (0.66, 0.010, 0.010, 0.009, -0.085),
    (0.80, 0.002, 0.002, 0.002, -0.115),
], power=lambda y: 2.2 if y < 0.0 else 2.0)

Y_SHIELD = -0.03


def shield_color(co, u, v):
    c = nh.lerp(PLATE, PLATE_DARK, 0.5 * nh.smoothstep(0.1, 0.9, v))
    c = nh.lerp(c, BELLY, 0.6 * nh.smoothstep(-0.2, -0.8, v))
    # fine growth ridges running along the plates
    r = 0.5 + 0.5 * math.sin((v * 1.0 + u * 0.2) * 70.0)
    c = nh.lerp(c, RIDGE, 0.25 * nh.smoothstep(0.7, 1.0, r))
    # plate boundaries: rostral, orbital/dorsal disc, branchial plates
    phi = ef.phi_of(PROF, co)
    seeds = [(-0.66, 0.5), (-0.30, 0.0), (-0.30, 1.4), (-0.30, 2.6)]
    return nh.lerp(c, SUTURE, 0.7 * ef.plates(seeds, co.y, phi, sy=1.0, sphi=0.08, width=0.012))


def scale_color(co, u, v):
    return ef.countershade(v, BACK, FLANK, BELLY, co, BLOTCH, 0.3)


def build():
    mb = nh.MeshBuilder()
    df.skin(mb, PROF, PROF.y0, Y_SHIELD, shield_color, ny=36, na=28, grow=0.003, cap1=False)
    ef.scale_shell(mb, PROF, Y_SHIELD - 0.01, 0.78, 32, 16, scale_color, lift=0.003, fade_y=(0.45, 0.75))
    # long dorsal spine rising from the back of the shield, swept back
    base = Vector((0.0, -0.16, PROF.top(-0.16) - 0.006))
    ef.spine(mb, base, base + Vector((0.0, 0.24, 0.12)), 0.026, PLATE, PLATE_DARK, sides=6,
             bend=(0.0, -0.01, 0.015))
    plate = lambda co, n: nh.lerp(PLATE, PLATE_DARK, 0.4 * nh.smoothstep(0.2, -0.6, n.z))  # noqa: E731
    # cornua: short, pointed, back-swept wings at the rear corners of the shield
    for s in (1, -1):
        y0 = -0.20
        root = Vector((s * PROF.W(y0) * 0.90, y0, PROF.CZ(y0) - PROF.HB(y0) * 0.15))
        mb.add(nf.foil(root, (0, 1, 0), (s * 1.0, 0.0, -0.05),
                       [(0.0, 0.0, 0.17), (0.04, 0.05, 0.17), (0.08, 0.11, 0.175), (0.11, 0.17, 0.19),
                        (0.12, 0.19, 0.20)], 0.018, rows=7, nc=7), plate)
    fin = lambda co, n: nh.lerp(FIN, FIN_EDGE, 0.5 + 0.5 * ef.mottle(co, 40.0))  # noqa: E731
    # hypocercal tail: the axis bends down into a long lower lobe, a shorter upper lobe
    y0 = 0.48
    mb.add(nf.foil((0, y0, PROF.bot(y0) + 0.006), (0, 1, -0.15), (0, 0.75, -1),
                   [(0.0, 0.0, 0.30), (0.06, 0.06, 0.30), (0.12, 0.15, 0.30), (0.16, 0.25, 0.31),
                    (0.175, 0.30, 0.32)], 0.018, rows=9, nc=8), fin)
    y0 = 0.52
    mb.add(nf.foil((0, y0, PROF.top(y0) - 0.006), (0, 1, -0.15), (0, 0.80, 1),
                   [(0.0, 0.0, 0.26), (0.04, 0.05, 0.25), (0.08, 0.13, 0.25), (0.11, 0.21, 0.26),
                    (0.12, 0.25, 0.27)], 0.014, rows=8, nc=8), fin)
    # mouth under the rostrum
    pts = [(x, -0.57 + 2.0 * x * x, PROF.bot(-0.57) + 0.004) for x in [-0.04 + 0.08 * k / 6 for k in range(7)]]
    mb.add(nh.tube(pts, [0.003] + [0.006] * 5 + [0.003], sides=5), MOUTH)
    ef.surface_eye(mb, PROF, -0.54, 0.12, 0.018, (0.95, -0.2, 0.15), iris=(0.60, 0.55, 0.35))
    return df.finish(mb, NAME, roughness=0.35)


if __name__ == "__main__":
    nh.run(build, NAME, **df.PREVIEW)
