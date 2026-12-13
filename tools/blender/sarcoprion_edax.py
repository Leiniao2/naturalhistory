"""
Procedural Sarcoprion edax (Late Permian eugeneodont) for map colonies, swimming.

The "flesh-saw" of the Late Permian seas of East Greenland (Foldvik Creek Formation), a
helicoprionid relative of Helicoprion and, like it, closer to ratfishes than to sharks. Its skull
and jaws are nearly 90 cm long, with a greatly elongated, pointed rostrum overhanging the lower jaw
(Nielsen 1952; Wikipedia), and opposing midline rows of big teeth: a compact whorl of sharp,
blade-like crowns at the front of the lower jaw and a palatal row of backward-pointing triangular
teeth under the rostrum, which cut like a pair of scissors. Body sleek and fusiform (inferred
from caseodontid/eugeneodont body fossils), one tall swept dorsal fin, long sickle pectorals, no
pelvic or anal fins, a tall crescent tail with keels on the tail stock. Dark blue-grey above,
silvery below (inferred).
Built on helicoprion_bessonovi.py (its loft/fuse build, eyes, gill slits and aerofoil `foil` fin
helper); only this species' tables and functions are swapped in, in this process.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/sarcoprion_edax.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Sarcoprion.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_per_tetra as pt  # noqa: E402
import helicoprion_bessonovi as h  # noqa: E402
from mathutils import Vector as V, noise  # noqa: E402

h.NAME = "Sarcoprion"
h.BACK = (0.14, 0.19, 0.28)
h.FLANK = (0.40, 0.47, 0.55)
h.BELLY = (0.88, 0.89, 0.88)
h.FIN = (0.13, 0.17, 0.25)
foil = h.foil

# y, z, half width, half height: a long pointed rostrum (~0.16 of length to the eye), a slim,
# deeper-than-wide fusiform trunk (max depth ~0.15 of length) and a narrow tail stock
h.BODY = [
    (-1.20, -0.040, 0.0, 0.0),
    (-1.18, -0.039, 0.010, 0.009),
    (-1.10, -0.034, 0.020, 0.018),
    (-1.00, -0.026, 0.032, 0.030),
    (-0.90, -0.016, 0.050, 0.054),
    (-0.78, -0.006, 0.078, 0.090),
    (-0.62, 0.0, 0.108, 0.130),
    (-0.40, 0.0, 0.126, 0.152),
    (-0.12, 0.0, 0.116, 0.138),
    (0.18, 0.0, 0.084, 0.098),
    (0.44, 0.0, 0.048, 0.058),
    (0.64, 0.0, 0.026, 0.036),
    (0.76, 0.0, 0.019, 0.028),
]
# lower jaw: shorter than the rostrum, mouth nearly closed, deepest at the whorl
h.JAW = [(-0.54, -0.095, 0.085, 0.045), (-0.66, -0.125, 0.062, 0.036), (-0.78, -0.146, 0.040, 0.030),
         (-0.88, -0.158, 0.026, 0.028), (-0.94, -0.158, 0.014, 0.020), (-0.96, -0.156, 0.0, 0.0)]
h.GILLS = [-0.60 + 0.035 * k for k in range(5)]
WHORL_C = V((0.0, -0.895, -0.148))


def paint(co, n):
    c = nh.lerp(h.BELLY, h.FLANK, nh.smoothstep(-0.55, -0.05, n.z))
    c = nh.lerp(c, h.BACK, nh.smoothstep(0.05, 0.7, n.z))
    # a darker rostrum tip and a faint dark band along the flank (countershading, inferred)
    c = nh.lerp(c, h.BACK, 0.35 * nh.smoothstep(-1.0, -1.18, co.y))
    k = 1.0 + 0.05 * noise.noise(co * 18.0)
    return tuple(min(1.0, x * k) for x in c)


h.paint = paint


def fins(b):
    FIN = h.FIN
    # one tall, swept dorsal fin over the middle of the trunk
    b.add(foil([((0, -0.30, 0.12), (0, 0.06, 0.11), 0.055), ((0, -0.19, 0.24), (0, 0.04, 0.20), 0.038),
                ((0, -0.08, 0.34), (0, 0.03, 0.30), 0.024), ((0, 0.01, 0.42), (0, 0.05, 0.395), 0.013),
                ((0, 0.06, 0.455), (0, 0.075, 0.448), 0.006)]), FIN)
    # tall crescent (lunate) tail, lobes swept back to rounded points
    for sz in (1, -1):
        b.add(foil([((0, 0.68, 0.0), (0, 0.88, 0.0), 0.042),
                    ((0, 0.79, sz * 0.15), (0, 0.91, sz * 0.11), 0.028),
                    ((0, 0.89, sz * 0.28), (0, 0.97, sz * 0.245), 0.018),
                    ((0, 0.98, sz * 0.385), (0, 1.02, sz * 0.36), 0.010),
                    ((0, 1.035, sz * 0.43), (0, 1.05, sz * 0.425), 0.005)]), FIN)
    for sx in (1, -1):
        # long, narrow sickle pectorals swept back
        b.add(foil([((sx * 0.08, -0.50, -0.07), (sx * 0.08, -0.30, -0.09), 0.042),
                    ((sx * 0.18, -0.41, -0.11), (sx * 0.17, -0.25, -0.13), 0.030),
                    ((sx * 0.28, -0.30, -0.15), (sx * 0.27, -0.19, -0.165), 0.020),
                    ((sx * 0.37, -0.18, -0.18), (sx * 0.36, -0.12, -0.19), 0.011),
                    ((sx * 0.42, -0.09, -0.195), (sx * 0.415, -0.07, -0.198), 0.005)]), FIN)
        b.add(pt.oriented((sx * 0.020, 0.68, 0.0), (0.028, 0.14, 0.009)), h.FLANK)   # caudal keel


def whorl(mb):
    """Lower symphyseal whorl: a compact arc of tall, blade-like crowns standing up at the front of
    the lower jaw; a matching palatal row of backward-pointing triangular teeth under the rostrum."""
    c = WHORL_C
    n = 9
    for i in range(n):
        t = i / (n - 1)
        a = math.radians(165 - 125 * t)        # from behind, over the top, to the front
        r = 0.036 + 0.018 * t
        p = c + V((0, -math.cos(a) * r, math.sin(a) * r))
        out = V((0, -math.cos(a) * 0.6, 1.0)).normalized()
        hgt = 0.036 + 0.022 * math.sin(math.pi * (0.3 + 0.6 * t))
        mb.add(pt.cone(p - out * 0.004, p + out * hgt, 0.015, sides=4), h.TOOTH, smooth=False)
    mb.add(pt.oriented(c + V((0, -0.005, -0.004)), (0.015, 0.058, 0.034)), h.WHORL)
    # dark mouth lining seen through the slightly open jaws
    mb.add(pt.oriented(V((0, -0.74, -0.100)), (0.024, 0.15, 0.022), pitch=8), (0.20, 0.10, 0.11))
    # palatal row under the rostrum (midline), tips pointing down and back
    for i in range(9):
        y = -1.04 + 0.032 * i
        z = -0.046 - 0.004 * i
        mb.add(pt.cone(V((0, y, z + 0.008)), V((0, y + 0.014, z - 0.026 - 0.002 * i)), 0.010, sides=4),
               h.TOOTH, smooth=False)


h.fins = fins
h.whorl = whorl

if __name__ == "__main__":
    nh.run(h.build, h.NAME, background=(0.04, 0.10, 0.13), views=((35, 15), (-90, 4), (-60, 5)))
