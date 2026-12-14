"""
Procedural Knightia eocaena (early Eocene, ~52-50 Ma, Green River Formation lakes,
Wyoming) for map colonies. Built with nh_fish.py.

A small extinct herring-relative (Clupeidae), usually 10-15 cm long and one of the
most common fossil fish in the world; whole schools are preserved in the Green River
lake beds. Laterally compressed silvery body with a single dorsal fin over the middle,
a deeply forked tail and a keel of scutes along the belly. It fed on plankton and was
food for gars, Diplomystus and birds. Colour: blue-green back, silver flanks.
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/knightia_eocaena.py -- [--render out.png]

Output: Assets/Resources/Models/Species/KnightiaEocaena.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_fish as fh  # noqa: E402
import nh_foil  # noqa: E402

BACK = (0.18, 0.32, 0.36)
SILVER = (0.80, 0.83, 0.85)
BELLY = (0.93, 0.93, 0.92)
FIN = (0.62, 0.66, 0.66)
EYE_RING = (0.85, 0.85, 0.80)

Y0, Y1 = -0.8, 0.55


def top(y):
    t = max(0.0, min(1.0, (y - Y0) / (Y1 - Y0)))
    return 0.02 + 0.19 * math.sin(min(1.0, t) * math.pi) ** 0.8 - 0.03 * t


def bot(y):
    t = max(0.0, min(1.0, (y - Y0) / (Y1 - Y0)))
    return -0.02 - 0.20 * math.sin(min(1.0, t) * math.pi) ** 0.7 + 0.04 * t


def width(y):
    t = max(0.0, min(1.0, (y - Y0) / (Y1 - Y0)))
    return 0.012 + 0.075 * math.sin(min(1.0, t) * math.pi) ** 0.9


def color(co):
    zt, zb = top(co.y), bot(co.y)
    u = (co.z - zb) / max(zt - zb, 1e-4)
    c = nh.lerp(BELLY, SILVER, nh.smoothstep(0.1, 0.45, u))
    return nh.lerp(c, BACK, nh.smoothstep(0.6, 0.85, u))


def build():
    mb = nh.MeshBuilder()
    fh.body(mb, top, bot, width, Y0, Y1, color, stations=40, ring=24)
    # fins as aerofoil sections with swept, round-tipped outlines (nh_foil), not flat slabs
    def fc(co, n):
        return nh.lerp(FIN, BACK, 0.25 * max(0.0, min(1.0, co.z * 3 + 0.5)))
    up, down = (0, 0, 1), (0, 0, -1)
    # deeply forked tail: two swept lobes with rounded tips, the notch between them
    lobe = [(0.0, -0.02, 0.11), (0.08, 0.03, 0.15), (0.17, 0.09, 0.21), (0.24, 0.16, 0.27), (0.28, 0.24, 0.30)]
    for d in (up, down):
        mb.add(nh_foil.foil((0, Y1 - 0.03, 0.0), (0, 1, 0), d, lobe, 0.022, rows=12, nc=8), fc)
    # dorsal fin over the middle of the back: high in front, concave rear edge
    mb.add(nh_foil.foil((0, -0.13, top(-0.08) - 0.015), (0, 1, 0), up,
                        [(0.0, 0.0, 0.18), (0.05, 0.02, 0.15), (0.1, 0.05, 0.11), (0.13, 0.08, 0.1)], 0.016), fc)
    # small anal fin near the tail
    mb.add(nh_foil.foil((0, 0.27, bot(0.31) + 0.012), (0, 1, 0), down,
                        [(0.0, 0.0, 0.15), (0.035, 0.03, 0.14), (0.06, 0.06, 0.12)], 0.012), fc)
    for sx in (-1, 1):
        # pelvic fins under the middle of the belly
        mb.add(nh_foil.foil((sx * 0.03, -0.04, bot(-0.02) + 0.02), (0, 1, 0), (sx * 0.5, 0.0, -0.85),
                            [(0.0, 0.0, 0.07), (0.05, 0.025, 0.08), (0.08, 0.05, 0.075)], 0.01), fc)
        # pectoral fins low behind the gill cover, swept back
        mb.add(nh_foil.foil((sx * 0.055, -0.47, -0.09), (0, 1, 0), (sx * 0.7, 0.0, -0.7),
                            [(0.0, 0.0, 0.07), (0.06, 0.04, 0.10), (0.1, 0.09, 0.11)], 0.01), fc)
    fh.eyes(mb, -0.62, 0.03, width(-0.62) * 0.95, 0.035, EYE_RING)
    obj = mb.to_object("KnightiaEocaena")
    vs = obj.data.vertices
    zc = (min(v.co.z for v in vs) + max(v.co.z for v in vs)) / 2
    yc = (min(v.co.y for v in vs) + max(v.co.y for v in vs)) / 2
    for v in vs:
        v.co.z -= zc
        v.co.y -= yc
    return obj


if __name__ == "__main__":
    nh.run(build, "KnightiaEocaena", background=(0.05, 0.22, 0.32), views=((35, 20), (-90, 5)))
