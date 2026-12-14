"""
Procedural hammerhead flatworm (Bipalium kewense) for map colonies (Ground style, Slither gait).

A land planarian 20-30 cm long and only about 5 mm wide: a long, slender ribbon of a body ending
in a half-moon head plate whose two pointed wings curve back like a hammerhead shark's, its rim
lined with tiny eye spots and sense pits. Ochre-yellow back with five dark longitudinal stripes
(a thin one on the midline, a broad pair beside it, a fainter outer pair), a dark collar band
across the neck and a darker head plate; pale sole. Built with nh_b3_flatworms_flat.py.
The body is left nearly straight: the shader bends it into a slither on the map.

Usage:
  blender --background --python tools/blender/bipalium_kewense.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HammerheadFlatworm.fbx
Pivot on the ground (sole at z = 0), faces -Y.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_b3_flatworms_flat as fw  # noqa: E402

OCHRE = (0.70, 0.52, 0.22)
STRIPE = (0.14, 0.09, 0.05)
HEAD = (0.24, 0.16, 0.10)
SOLE = (0.80, 0.70, 0.52)
HEAD_T = 0.05


def paint(t, xr, top):
    if not top:
        return SOLE
    c = OCHRE
    if t < HEAD_T:
        return nh.lerp(HEAD, OCHRE, nh.smoothstep(0.3, 1.0, abs(xr)) * 0.15)
    ax = abs(xr)
    k = max(fw.band(ax, 0.0, 0.05, 0.02), fw.band(ax, 0.30, 0.11, 0.03), 0.6 * fw.band(ax, 0.72, 0.07, 0.03))
    c = nh.lerp(c, STRIPE, k)
    # dark collar on the neck
    c = nh.lerp(c, STRIPE, fw.band(t, HEAD_T + 0.02, 0.02, 0.01) * 0.85)
    # stripes fade toward the tail tip
    return c


def deform(t, xr, top, p):
    if t < HEAD_T + 0.03:
        # sweep the wings of the head plate back into a crescent: the wider the ring, the more
        wide = fw.interp(PROFILE, t) / 3.4
        p = p + Vector((0, 0.06 * abs(xr) ** 2.0 * wide ** 2, 0))
    return p


# half-moon head plate (Commons "Bipalium kewense head.jpg", PeerJ 4672 fig. 3): convex front
# edge, rounded wing tips swept only slightly back, ~3x the body width; then a narrow neck.
PROFILE = [(0.0, 2.0), (0.006, 2.8), (0.016, 3.2), (0.026, 3.1), (0.036, 2.2), (0.046, 1.1), (0.07, 0.75),
           (0.12, 0.95), (0.5, 1.0), (0.85, 0.85), (1.0, 0.05)]


SPEC = fw.Spec(
    half_width=0.036,  # body ~0.04 of the length (real 5-8 mm x 20-30 cm, widened a little for the map)
    profile=PROFILE,
    top=0.55, belly=0.15, dome=2.2, thick_profile=[(0.0, 0.22), (0.05, 0.25), (0.09, 1.0)],
    rings=140, sides_top=28, sides_belly=8, mottle=0.06, paint=paint, deform=deform,
    bend=lambda t: 0.04 * math.sin(t * math.pi * 1.4),
)


def build():
    f = fw.Flat(SPEC)
    mb = nh.MeshBuilder()
    mb.add(f.body(), None)
    fw.ground(mb)
    return mb.to_object("HammerheadFlatworm")


if __name__ == "__main__":
    nh.run(build, "HammerheadFlatworm", background=(0.12, 0.12, 0.09),
           views=((35, 35), (0, 90), (-20, 40)))
