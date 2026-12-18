"""
Procedural New Guinea flatworm (Platydemus manokwari) for map colonies (Ground style, Slither gait).

An invasive land planarian 4-6 cm long and 5-7 mm wide that hunts land snails: a flattened,
lance-shaped body, the front end tapering to a pointed, slightly raised head that it lifts as it
searches, with two conspicuous eyes close behind the tip. Velvety dark olive-brown to black back
with a thin cream stripe along the midline, a paler grey margin and a pale grey sole.
Built with nh_b3_flatworms_flat.py.

Usage:
  blender --background --python tools/blender/platydemus_manokwari.py -- [--render out.png]

Output: Assets/Resources/Models/Species/NewGuineaFlatworm.fbx
Pivot on the ground (sole at z = 0), faces -Y.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_b3_flatworms_flat as fw  # noqa: E402

BLACK = (0.07, 0.06, 0.04)
OLIVE = (0.16, 0.14, 0.08)
CREAM = (0.62, 0.56, 0.42)   # dull pale stripe (photos: PeerJ 2015 figs 1-4)
GREY = (0.45, 0.42, 0.38)
SOLE = (0.62, 0.60, 0.56)


def paint(t, xr, top):
    if not top:
        return SOLE
    c = nh.lerp(BLACK, OLIVE, 0.5 + 0.5 * math.cos(abs(xr) * math.pi))
    c = nh.lerp(c, CREAM, fw.band(xr, 0.0, 0.05, 0.02) * nh.smoothstep(0.02, 0.10, t) * (1 - nh.smoothstep(0.92, 1.0, t)))
    c = nh.lerp(c, GREY, nh.smoothstep(0.86, 1.0, abs(xr)) * 0.6)
    return c


SPEC = fw.Spec(
    half_width=0.10,
    profile=[(0.0, 0.05), (0.05, 0.35), (0.15, 0.62), (0.35, 0.92), (0.6, 1.0), (0.85, 0.85), (1.0, 0.12)],
    top=0.42, belly=0.12, dome=2.6, rings=110, sides_top=28, sides_belly=8, mottle=0.05,
    paint=paint,
    lift=lambda t: 0.05 * (1 - nh.smoothstep(0.0, 0.14, t)) ** 2,   # head raised, searching
    bend=lambda t: 0.05 * math.sin(t * math.pi * 1.2 + 0.4),
)


def build():
    f = fw.Flat(SPEC)
    mb = nh.MeshBuilder()
    mb.add(f.body(), None)
    for sd in (-1, 1):
        fw.add_all(mb, f.eye_spot(0.045, sd * 0.42, 0.006, white=(0.20, 0.18, 0.12), white_r=1.2))
    fw.ground(mb)
    return mb.to_object("NewGuineaFlatworm")


if __name__ == "__main__":
    nh.run(build, "NewGuineaFlatworm", background=(0.20, 0.22, 0.17),
           views=((35, 35), (0, 90), (-20, 25)))
