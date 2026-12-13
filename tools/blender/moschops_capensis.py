"""
Procedural Moschops capensis (Middle Permian tapinocephalid dinocephalian, ~2.5-2.7 m) for map
colonies.

A massive plant-eater of the Karoo, the best-known tapinocephalid (AMNH and SAM mounts, 3D
reconstruction): a short, broad, deep head with the bone around the orbits and the skull roof
thickened up to ~10 cm for head-butting; a short, upcurved neck holding the head forward at
shoulder height with the face turned down; very high, powerful shoulders and a back that slopes
steeply down to the hips; sprawling forelimbs, more upright hind limbs, short broad feet and a
short tail. Interlocking talon-and-heel incisors, no canines.
Built on tapinocephalus_atherstonei.py (itself on estemmenosuchus_uralensis.py): the same family
body, with higher withers and a steeper back, a raised neck, a slightly shorter trunk, a
broader, shorter-snouted head and its own colours. Only this process is changed.
Greyish brown with a darker back, faint darker saddles and a pale belly (inferred).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/moschops_capensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Moschops.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import tapinocephalus_atherstonei as tp  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

base = tp.base
NAME = base.NAME = "Moschops"
base.HIDE = (0.46, 0.39, 0.32)        # greyish brown
base.HIDE_DARK = (0.29, 0.23, 0.18)
base.BELLY = (0.72, 0.65, 0.55)
base.MOTTLE = (0.24, 0.19, 0.15)
base.EYE = (0.55, 0.36, 0.12)
tp.DOME = (0.60, 0.53, 0.44)

# broader, slightly shorter-snouted skull than Tapinocephalus (y, top, lower edge, half width)
tp.SKULL = base.SKULL_ROWS = [
    (-0.54, 0.955, 0.615, 0.178),
    (-0.60, 0.995, 0.598, 0.198),
    (-0.66, 1.005, 0.588, 0.198),
    (-0.72, 0.978, 0.585, 0.178),
    (-0.775, 0.920, 0.590, 0.150),
    (-0.82, 0.855, 0.600, 0.122),
    (-0.85, 0.800, 0.612, 0.098),
    (-0.872, 0.748, 0.624, 0.074),
    (-0.884, 0.705, 0.634, 0.046),
    (-0.888, 0.672, 0.644, 0.012),
]
tp.DOMES[0] = ((0.0, -0.665, 0.98), (0.170, 0.140, 0.050))
tp.DOMES[1] = ((0.140, -0.700, 0.925), (0.064, 0.066, 0.054))      # thick circumorbital bone

# head forward and up on the short upcurved neck, face turned down
base.HEAD = (Matrix.Translation(base.HEAD_PIVOT + Vector((0.0, -0.10, 0.12)))
             @ Matrix.Rotation(math.radians(5.0), 4, "X")
             @ Matrix.Scale(0.98, 4) @ Matrix.Translation(-base.HEAD_PIVOT))
base.HEAD_INV = base.HEAD.inverted()

tp.SLOPE = 0.24        # steeper back from the high withers
tp.STRETCH = 1.18      # long trunk (3D model, AMNH mount: h/L ~0.5)


def body(b):
    """Tapinocephalid barrel with very high withers and a raised, upcurved neck."""
    HIDE, oriented, tube = base.HIDE, base.oriented, nh.tube
    b.add(oriented((0, -0.02, 0.640), (0.290, 0.500, 0.280), pitch=6, segments=32, rings=22), HIDE)   # barrel
    b.add(oriented((0, -0.34, 0.720), (0.270, 0.260, 0.280)), HIDE)          # shoulders, chest
    b.add(oriented((0, -0.30, 0.520), (0.200, 0.200, 0.160)), HIDE)          # deep brisket
    b.add(oriented((0, 0.34, 0.640), (0.230, 0.220, 0.220), pitch=-6), HIDE)  # hips
    b.add(tube([(0, 0.46, 0.64), (0, 0.60, 0.56), (0, 0.72, 0.47), (0, 0.82, 0.38)],
               [0.11, 0.075, 0.040, 0.0], sides=16), HIDE)                   # short tail
    b.add(tube([(0, -0.40, 0.80), (0, -0.52, 0.88), (0, -0.64, 0.93)], [0.19, 0.150, 0.135], sides=18), HIDE)  # neck
    b.add(oriented((0, -0.60, 0.80), (0.11, 0.10, 0.08)), HIDE)               # throat
    b.add(oriented((0, 0.0, 0.505), (0.275, 0.46, 0.220), pitch=3, segments=28, rings=18), HIDE)   # belly
    b.add(oriented((0, -0.32, 0.840), (0.225, 0.26, 0.180)), HIDE)           # high withers
    b.add(oriented((0, -0.12, 0.770), (0.245, 0.28, 0.170)), HIDE)           # back slope


base.body = body


if __name__ == "__main__":
    nh.run(base.build, NAME, ground=(0.44, 0.38, 0.27), views=((35, 22), (-90, 6), (25, 65)))
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render" in argv:
        base.render_head(argv[argv.index("--render") + 1])
