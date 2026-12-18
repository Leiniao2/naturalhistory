"""
Procedural kakapo (Strigops habroptilus, Holocene to today; New Zealand) for map colonies.

The world's heaviest parrot (up to 4 kg, about 60 cm long), flightless and nocturnal: a plump,
round body of soft moss-green plumage finely barred and mottled with black and yellow, a paler
yellowish-green breast, an owl-like face with a disc of fine, whisker-like feathers round a
short, heavy, hooked grey bill, short folded wings it uses only to break a fall, a short tail
often worn ragged, and short, stout grey legs for walking and climbing.
Built as one lofted shell (nh_b2_quaternary_kit.loft): the broad, round-faced head runs into
the body through a neck as wide as itself. Faces -Y, pivot on
the ground.

Usage:
  blender --background --python tools/blender/strigops_habroptilus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/StrigopsHabroptilus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_b2_quaternary_kit as qk  # noqa: E402

NAME = "StrigopsHabroptilus"
MOSS = (0.42, 0.50, 0.17)
MOSS_DARK = (0.24, 0.30, 0.09)
YELLOW = (0.72, 0.70, 0.30)
BAR = (0.08, 0.09, 0.04)
FACE = (0.70, 0.64, 0.42)
BILL = (0.82, 0.80, 0.72)
CERE = (0.55, 0.53, 0.50)
LEG = (0.50, 0.48, 0.50)

# crouching walk: (y, centre z, half width, up, down). The face is broad and flat (an owl-like
# disc), the head as wide as the thick neck, the body a heavy oval held nearly level.
TRUNK = [
    (-0.248, 0.186, 0.040, 0.040, 0.040),
    (-0.241, 0.189, 0.062, 0.058, 0.060),
    (-0.226, 0.191, 0.076, 0.071, 0.073),
    (-0.200, 0.191, 0.082, 0.077, 0.082),
    (-0.166, 0.185, 0.086, 0.080, 0.094),
    (-0.118, 0.172, 0.108, 0.098, 0.112),
    (-0.050, 0.162, 0.128, 0.115, 0.118),
    (0.030, 0.162, 0.128, 0.110, 0.110),
    (0.105, 0.170, 0.104, 0.090, 0.088),
    (0.160, 0.184, 0.064, 0.056, 0.054),
    (0.195, 0.192, 0.028, 0.024, 0.024),
    (0.205, 0.194, 0.0, 0.0, 0.0),
]


def trunk():
    return qk.loft([((0, y, z), w, u, d) for y, z, w, u, d in TRUNK], sides=30, sub=4)


def plumage(co, n):
    # moss green above, finely barred black and yellow; paler yellowish green below; a pale,
    # buff facial disc of fine whisker-like feathers facing forward round the bill
    col = nh.lerp(MOSS, MOSS_DARK, 0.4 * nh.smoothstep(0.2, 0.9, n.z))
    col = nh.lerp(col, nh.lerp(MOSS, YELLOW, 0.55), nh.smoothstep(0.0, -0.7, n.z) * 0.8)
    bars = noise.noise(Vector((co.x * 50, co.y * 110, co.z * 110)))
    mott = noise.noise(co * 70)
    col = nh.lerp(col, BAR, 0.55 * nh.smoothstep(0.15, 0.45, bars))
    col = nh.lerp(col, YELLOW, 0.35 * nh.smoothstep(0.2, 0.5, mott))
    disc = nh.smoothstep(-0.16, -0.225, co.y) * nh.smoothstep(0.1, -0.6, n.y)
    face = nh.lerp(FACE, (0.55, 0.50, 0.30), 0.4 * max(0.0, noise.noise(co * 120)))
    return nh.lerp(col, face, disc)


def wing_color(co, n):
    c = plumage(co, n)
    return nh.lerp(c, MOSS_DARK, 0.35)


def leg(mb, sx):
    """Short, stout grey legs; zygodactyl feet (two toes forward, two back)."""
    hip = Vector((sx * 0.066, 0.000, 0.090))
    ank = Vector((sx * 0.070, -0.020, 0.022))
    mb.add(nh.tube([tuple(hip), tuple(hip.lerp(ank, 0.5)), tuple(ank)], [0.030, 0.024, 0.019], sides=12), LEG)
    for dx, dy in ((-0.016, -1), (0.016, -1), (-0.012, 1), (0.016, 1)):
        d = Vector((sx * dx * 3, dy * 0.055, 0)).normalized()
        tip = ank + Vector((0, 0, -0.014)) + d * 0.05
        mb.add(nh.tube([tuple(ank + Vector((0, 0, -0.008))), tuple(tip)], [0.011, 0.008], sides=8), LEG)
        mb.add(nh.tube([tuple(tip), tuple(tip + d * 0.016 + Vector((0, 0, -0.006)))], [0.006, 0.0], sides=6),
               (0.25, 0.24, 0.24))


def build():
    parts = nh.MeshBuilder()
    parts.add(trunk(), plumage)
    # folded wings lying along the flanks, and the long, often ragged tail
    for sx in (-1, 1):
        parts.add(nh.ellipsoid((sx * 0.090, 0.05, 0.195), (0.026, 0.13, 0.068), subdivisions=3), wing_color)
    parts.add(nh.tube([(0, 0.13, 0.192), (0, 0.23, 0.172), (0, 0.30, 0.160)], [0.046, 0.056, 0.036], sides=12,
                      scale_xy=(1.0, 0.24)), wing_color)
    mb = nh.MeshBuilder()
    mb.add(parts.fuse(voxel=0.006, smooth=4, smooth_factor=0.5, max_tris=8500), plumage)
    # short, heavy, strongly hooked ivory-grey parrot bill with a grey cere at its base
    mb.add(qk.bill((0, -0.238, 0.176), 0.040, 0.060, 0.038, hook=0.55, droop=0.006, ridge=0.45, keel=0.3, taper=0.55),
           BILL, alpha=nh.HORN_ALPHA)
    mb.add(nh.ellipsoid((0, -0.247, 0.202), (0.019, 0.010, 0.009), subdivisions=2), CERE)
    ref = trunk()
    qk.fix_eyes(mb, ref, (0.2, -0.222, 0.212), 0.009, FACE, (0.06, 0.04, 0.03), ring=(0.30, 0.27, 0.18), ring_r=1.2)
    ref.free()
    for sx in (-1, 1):
        leg(mb, sx)
    obj = mb.to_object(NAME, roughness=0.8)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.28, 0.32, 0.18), views=((35, 20), (-90, 5), (150, 35)))
