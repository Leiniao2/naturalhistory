"""
Procedural Leptolepis coryphaenoides (Early Jurassic, Toarcian, ~180 Ma; the Posidonia Shale of
Holzmaden and other Lias beds of Europe) for map colonies. Built with nh_fish.py.

One of the earliest teleosts, the group that now makes up almost all living fish: a small,
slender, herring-like fish usually 10-15 cm long, with thin round (cycloid) scales instead of
the heavy enamel scales of older ray-finned fish, a symmetrical forked tail and a single dorsal
fin over the middle of the back. It swam in great shoals in the open sea, eating plankton and
tiny prey, and was in turn food for ichthyosaurs, pterosaurs and larger fish.
Colour: blue-grey back, silvery flanks and belly.
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/leptolepis_coryphaenoides.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Leptolepis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_fish as fh  # noqa: E402
import nh_foil  # noqa: E402

BACK = (0.22, 0.30, 0.40)
SILVER = (0.82, 0.85, 0.88)
BELLY = (0.94, 0.94, 0.93)
FIN = (0.66, 0.70, 0.72)
EYE_RING = (0.88, 0.86, 0.78)

Y0, Y1 = -0.8, 0.55


def top(y):
    t = max(0.0, min(1.0, (y - Y0) / (Y1 - Y0)))
    return 0.015 + 0.14 * math.sin(min(1.0, t) * math.pi) ** 0.85 - 0.02 * t


def bot(y):
    t = max(0.0, min(1.0, (y - Y0) / (Y1 - Y0)))
    return -0.015 - 0.13 * math.sin(min(1.0, t) * math.pi) ** 0.8 + 0.025 * t


def width(y):
    t = max(0.0, min(1.0, (y - Y0) / (Y1 - Y0)))
    return 0.012 + 0.065 * math.sin(min(1.0, t) * math.pi) ** 0.9


def color(co):
    zt, zb = top(co.y), bot(co.y)
    u = (co.z - zb) / max(zt - zb, 1e-4)
    c = nh.lerp(BELLY, SILVER, nh.smoothstep(0.1, 0.45, u))
    c = nh.lerp(c, BACK, nh.smoothstep(0.62, 0.88, u))
    # a faint lateral line of darker scales
    return nh.lerp(c, (0.45, 0.52, 0.58), 0.35 * (1.0 - nh.smoothstep(0.0, 0.035, abs(u - 0.58))))


def build():
    mb = nh.MeshBuilder()
    fh.body(mb, top, bot, width, Y0, Y1, color, stations=40, ring=24)
    fc = lambda co, n: nh.lerp(FIN, BACK, 0.25 * nh.smoothstep(0.0, 0.15, co.z))
    # fins are aerofoil sections (nh_foil): round leading edge, thin trailing edge, rounded tips
    # deeply forked, symmetrical (homocercal) tail with pointed lobes
    lobe = [(0.0, -0.06, 0.07), (0.1, -0.02, 0.09), (0.2, 0.04, 0.12), (0.3, 0.11, 0.155), (0.38, 0.19, 0.205)]
    for d in ((0, 0.8, 1), (0, 0.8, -1)):
        mb.add(nh_foil.foil((0, Y1 - 0.02, 0.0), (0, 1, 0), d, lobe, 0.009, rows=12, nc=6), fc)
    # single dorsal fin mid-back, over the pelvics
    mb.add(nh_foil.foil((0, -0.11, top(-0.11) - 0.012), (0, 1, 0), (0, 0.35, 1),
                        [(0.0, 0.0, 0.16), (0.06, 0.03, 0.15), (0.12, 0.08, 0.14), (0.15, 0.12, 0.135)], 0.009, rows=8, nc=6), fc)
    # anal fin well back, short-based
    mb.add(nh_foil.foil((0, 0.25, bot(0.25) + 0.01), (0, 1, 0), (0, 0.4, -1),
                        [(0.0, 0.0, 0.12), (0.04, 0.025, 0.11), (0.065, 0.05, 0.095)], 0.008, rows=6, nc=5), fc)
    for sx in (-1, 1):
        # pelvic fins on the belly under the dorsal
        mb.add(nh_foil.foil((sx * 0.025, -0.04, bot(-0.04) + 0.02), (0, 1, 0), (sx * 0.4, 0.3, -0.85),
                            [(0.0, 0.0, 0.055), (0.04, 0.02, 0.065), (0.075, 0.05, 0.065)], 0.007, rows=6, nc=5), fc)
        # pectoral fins low behind the gill cover, swept back
        mb.add(nh_foil.foil((sx * 0.05, -0.5, -0.07), (0, 1, 0), (sx * 0.5, 0.35, -0.75),
                            [(0.0, 0.0, 0.05), (0.05, 0.02, 0.065), (0.10, 0.055, 0.08), (0.125, 0.08, 0.09)], 0.008, rows=6, nc=5), fc)
    # large eyes set flush into the head (not goggles)
    ex = fh.surface_x(top, bot, width, -0.64, 0.02)
    fh.eyes(mb, -0.64, 0.02, ex - 0.034 * 0.3, 0.034, EYE_RING)
    obj = mb.to_object("Leptolepis")
    vs = obj.data.vertices
    zc = (min(v.co.z for v in vs) + max(v.co.z for v in vs)) / 2
    yc = (min(v.co.y for v in vs) + max(v.co.y for v in vs)) / 2
    for v in vs:
        v.co.z -= zc
        v.co.y -= yc
    return obj


if __name__ == "__main__":
    nh.run(build, "Leptolepis", background=(0.05, 0.22, 0.32), views=((35, 20), (-90, 5)))
