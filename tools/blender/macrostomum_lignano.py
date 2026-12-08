"""
Procedural Macrostomum lignano for map colonies (Swim style).

A tiny free-living flatworm about 1.5 mm long from the sand of the northern Adriatic shore and a
laboratory model of regeneration and stem cells: a slender, almost transparent whitish body,
rounded at the front with two small black eyes, a long gut tinted golden-brown by the diatoms it
eats, a pair of large developing eggs showing in mid-body, and a broadened, spatula-shaped
adhesive tail plate at the back. Built with nh_b3_flatworms_flat.py.

Usage:
  blender --background --python tools/blender/macrostomum_lignano.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Macrostomum.fbx
Pivot at the body centre, faces -Y.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_b3_flatworms_flat as fw  # noqa: E402

CLEAR = (0.70, 0.74, 0.72)
GUT = (0.70, 0.50, 0.20)
EGG = (1.0, 0.98, 0.92)
BRAIN = (0.80, 0.78, 0.74)


def paint(t, xr, top):
    c = CLEAR
    gut = fw.band(xr, 0.0, 0.42, 0.18) * fw.band(t, 0.50, 0.30, 0.06)
    c = nh.lerp(c, GUT, gut * (0.9 if top else 0.5))
    for tc in (0.58, 0.68):  # two large eggs either side of the gut
        for xc in (-0.55, 0.55):
            d = ((t - tc) / 0.045) ** 2 + ((xr - xc) / 0.30) ** 2
            c = nh.lerp(c, EGG, 1 - nh.smoothstep(0.6, 1.0, d))
    # translucent paler margin
    c = nh.lerp(c, (0.85, 0.88, 0.86), nh.smoothstep(0.75, 1.0, abs(xr)))
    return c


SPEC = fw.Spec(
    half_width=0.17,
    profile=[(0.0, 0.06), (0.015, 0.45), (0.05, 0.78), (0.12, 0.92), (0.40, 1.0), (0.75, 0.88),
             (0.84, 0.55), (0.90, 0.82), (0.975, 0.86), (1.0, 0.12)],
    top=0.55, belly=0.35, dome=2.0, mottle=0.03, paint=paint,
    thick_profile=[(0.0, 0.8), (0.3, 1.0), (0.82, 0.8), (0.9, 0.35), (1.0, 0.3)],
)


def build():
    f = fw.Flat(SPEC)
    mb = nh.MeshBuilder()
    mb.add(f.body(), None)
    for sd in (-1, 1):
        fw.add_all(mb, f.eye_spot(0.07, sd * 0.32, 0.018))
    return mb.to_object("Macrostomum", roughness=0.35)


if __name__ == "__main__":
    nh.run(build, "Macrostomum", background=(0.05, 0.15, 0.18),
           views=((35, 35), (0, 90), (-90, 8)))
