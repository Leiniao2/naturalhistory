"""
Procedural Typothorax coccinarum (Late Triassic aetosaur, ~3.5 m) for map colonies.

A plant-eating crocodile-line archosaur from New Mexico, Arizona and Texas, about 215
million years ago, and the widest, flattest aetosaur: its trunk was almost as broad as
it was long, roofed by a pancake-shaped carapace of many rows of interlocking bony
plates, edged by lateral plates carrying small backward-hooked spikes. A small head with
a blunt, upturned, pig-like snout for rooting, short sturdy sprawled legs and a long
armoured tail. Built with the shared Triassic tetrapod recipe (nh_tri_tetrapod.py).
Painted sandy khaki with dark plate rows and pale spike tips (speculative). Faces -Y,
pivot on the ground.

Usage:
  blender --background --python tools/blender/typothorax_coccinarum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Typothorax.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402
from mathutils import Vector  # noqa: E402

PLATE = (0.28, 0.22, 0.14)
PLATE_RIM = (0.50, 0.42, 0.28)
SPIKE = (0.32, 0.26, 0.18)
SPIKE_TIP = (0.85, 0.80, 0.66)


def sway(y):
    s = max(0.0, (y - 0.1) / 0.9)
    return 0.06 * s * s


# Proportions from the Wikipedia scale silhouette (~2.5 m, Heckert et al. 2010 Badlands
# Ranch / NMMNH P-56299 skeletons) and the life restoration: head + neck ~0.19 L, trunk
# (shoulder-hip) ~0.31 L, tail ~0.49 L; height ~0.24 L under a high, arched carapace that is
# almost as wide as the trunk is long; belly ~0.3 H.
AXIS = [
    (-1.00, 0.170, 0.024, 0.019),
    (-0.965, 0.178, 0.032, 0.029),
    (-0.91, 0.192, 0.038, 0.040),
    (-0.85, 0.206, 0.045, 0.047),
    (-0.79, 0.220, 0.055, 0.055),
    (-0.72, 0.240, 0.105, 0.085),
    (-0.60, 0.258, 0.180, 0.100),
    (-0.45, 0.268, 0.235, 0.120),
    (-0.30, 0.270, 0.245, 0.122),
    (-0.15, 0.264, 0.225, 0.116),
    (-0.02, 0.252, 0.165, 0.096),
    (0.10, 0.242, 0.165, 0.090, sway(0.10)),
    (0.20, 0.226, 0.120, 0.070, sway(0.20)),
    (0.32, 0.204, 0.080, 0.052, sway(0.32)),
    (0.52, 0.176, 0.040, 0.032, sway(0.52)),
    (0.76, 0.150, 0.022, 0.018, sway(0.76)),
    (0.98, 0.130, 0.004, 0.004, sway(0.98)),
]

# carapace: (centre y, z, half width, half length, top rise, under depth, plan power)
CARA = (-0.30, 0.272, 0.300, 0.400, 0.185, 0.075, 2.25)

FORE = tt.Limb(pts=[(0.15, -0.53, 0.20), (0.23, -0.51, 0.12), (0.235, -0.55, 0.035), (0.24, -0.565, 0.012)],
               radii=[0.052, 0.042, 0.032, 0.027], toes=5, toe_len=0.03, toe_r=0.011, toe_spread=60,
               toe_yaw=15, stride=10, claw_len=0.014)
HIND = tt.Limb(pts=[(0.15, -0.06, 0.21), (0.21, -0.10, 0.12), (0.215, -0.04, 0.035), (0.22, -0.06, 0.012)],
               radii=[0.062, 0.048, 0.035, 0.028], toes=4, toe_len=0.04, toe_r=0.012, toe_spread=50,
               toe_yaw=15, stride=-10, claw_len=0.016)

# many paramedian plate rows across the broad carapace, two rows down the tail
PLATES = [dict(xs=(x, -x), y0=-0.68, y1=0.06, step=0.052, size=0.029, wide=1.15, taper=0.15, shrink=0.0,
               col=PLATE, keel_col=PLATE_RIM, height=0.45)
          for x in (0.034, 0.100, 0.166, 0.228)]
PLATES += [dict(xs=(x, -x), y0=0.11, y1=0.95, step=0.055, size=0.027, wide=1.1, taper=0.55, shrink=0.3,
                follow=sway, col=PLATE, keel_col=PLATE_RIM, height=0.5)
           for x in (0.026, 0.078)]


def carapace(b, spec):
    cy, cz, rx, ry, top, bot, pw = CARA
    b.add(tt.dome((0.0, cy, cz), rx, ry, top, bot, power=pw, segments=48, rings=24), spec.flank)


def rim_x(y):
    cy, _cz, rx, ry, _t, _b, pw = CARA
    u = abs(y - cy) / ry
    return rx * max(0.0, 1.0 - u ** pw) ** (1.0 / pw) if u < 1 else 0.0


def hw_at(y):
    for (y0, _z0, w0, _h0, *_), (y1, _z1, w1, _h1, *_) in zip(AXIS, AXIS[1:]):
        if y0 <= y <= y1:
            return w0 + (w1 - w0) * (y - y0) / (y1 - y0)
    return 0.0


def spike(mb, base, sx, ln):
    d = Vector((sx * 0.75, 0.6, 0.15))
    mb.add(tt.curved_spike(base, d, ln, ln * 0.33, bend=Vector((0, 0.6, 0))),
           lambda co, nn, b=base, l=ln: nh.lerp(SPIKE, SPIKE_TIP, nh.smoothstep(0.2, 1.0, (co - b).length / l)))


def spikes(mb, surf, spec):
    cz = CARA[1]
    y = -0.64
    while y < 0.06:          # small backward-hooked spikes on the lateral carapace plates
        x = rim_x(y)
        for sx in (1, -1):
            loc, _n = surf.nearest(Vector((sx * (x + 0.02), y, cz)))
            spike(mb, loc - Vector((sx * 0.004, 0, 0)), sx, 0.034 if y < -0.5 else 0.026)
        y += 0.052
    y = 0.12
    while y < 0.70:         # smaller ones down the tail
        w = hw_at(y)
        for sx in (1, -1):
            loc, _n = surf.hit((sx * (w * 0.92) + sway(y), y, 2.0), (0, 0, -1))
            if loc is not None:
                spike(mb, loc - Vector((0, 0, 0.004)), sx, 0.020 * (1.0 - 0.5 * y))
        y += 0.06


def snout(co, n, c, spec):
    return nh.lerp(c, (0.58, 0.44, 0.32), 0.5 * nh.smoothstep(-0.94, -0.99, co.y))


SPEC = tt.TetrapodSpec(
    name="Typothorax",
    axis=AXIS, power=3.2,
    limbs=[FORE, HIND],
    voxel=0.0095, max_tris=8000,
    mouth=(-1.0, -0.85, 0.163, 0.190, 0.004),
    eyes=(-0.83, 0.232, 0.011, (0.70, 0.50, 0.15)),
    nostrils=(-0.985, 0.178),
    plates=PLATES,
    back=(0.36, 0.30, 0.20), flank=(0.60, 0.52, 0.36), belly=(0.82, 0.74, 0.56),
    paint_extra=snout,
    pre=carapace,
    post=spikes,
)

if __name__ == "__main__":
    tt.run(SPEC)
