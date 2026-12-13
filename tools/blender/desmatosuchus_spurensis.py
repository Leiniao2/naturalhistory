"""
Procedural Desmatosuchus spurensis (Late Triassic aetosaur, ~4.5 m) for map colonies.

A heavily armoured plant-eating crocodile-line archosaur from Texas, Arizona and New
Mexico, about 220 million years ago: a broad, low body completely covered in rows of
rectangular bony plates, a small head with a blunt, shovel-like, upturned snout for
rooting, short sturdy legs and a long armoured tail. Its signature weapon is the pair
of huge, curved horn-like spikes at the shoulders, flanked by shorter spikes on the neck
and smaller ones along the flanks. Built with the shared Triassic tetrapod recipe
(nh_tri_tetrapod.py). Painted khaki-brown with darker plates and pale spikes
(speculative). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/desmatosuchus_spurensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Desmatosuchus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402
from mathutils import Vector  # noqa: E402

PLATE = (0.26, 0.20, 0.13)
PLATE_RIM = (0.40, 0.32, 0.20)
SPIKE = (0.30, 0.24, 0.17)
SPIKE_TIP = (0.82, 0.76, 0.62)


def sway(y):
    s = max(0.0, (y - 0.05) / 0.95)
    return 0.08 * s * s


# Proportions from the D. spurensis restoration with a human (Commons Desmatosuchus_spurensis,
# side, ~4.9 m) checked on the HMNS mount (front three-quarter) and the Michigan carapace +
# spikes (front/above): skull small, 0.08-0.10 L (37 cm, Wikipedia); short neck; trunk 0.32 L,
# broad and flat-topped; tail 0.50 L, long and armoured; top of the back 0.23 L at the hips,
# body 0.12 L deep, belly clearance 0.11 L; huge recurved lateral spikes at the neck/shoulder
# pointing out, up and back.
AXIS = [
    (-1.00, 0.230, 0.024, 0.016),
    (-0.975, 0.238, 0.030, 0.026),
    (-0.93, 0.255, 0.036, 0.040),
    (-0.87, 0.275, 0.046, 0.050),
    (-0.825, 0.288, 0.050, 0.052),
    (-0.78, 0.295, 0.058, 0.054),
    (-0.70, 0.305, 0.125, 0.076),
    (-0.60, 0.318, 0.165, 0.094),
    (-0.45, 0.328, 0.178, 0.105),
    (-0.28, 0.335, 0.182, 0.106),
    (-0.12, 0.335, 0.172, 0.100),
    (0.00, 0.325, 0.155, 0.086),
    (0.15, 0.300, 0.105, 0.066, sway(0.15)),
    (0.35, 0.265, 0.060, 0.046, sway(0.35)),
    (0.60, 0.225, 0.036, 0.030, sway(0.60)),
    (0.82, 0.195, 0.018, 0.016, sway(0.82)),
    (1.00, 0.170, 0.003, 0.003, sway(1.00)),
]

FORE = tt.Limb(pts=[(0.12, -0.62, 0.27), (0.165, -0.60, 0.15), (0.158, -0.64, 0.045), (0.158, -0.655, 0.013)],
               radii=[0.058, 0.046, 0.036, 0.029], toes=5, toe_len=0.03, toe_r=0.011, toe_spread=60,
               stride=10, claw_len=0.014)
HIND = tt.Limb(pts=[(0.12, -0.10, 0.28), (0.165, -0.16, 0.16), (0.158, -0.08, 0.05), (0.158, -0.11, 0.013)],
               radii=[0.070, 0.053, 0.038, 0.030], toes=4, toe_len=0.045, toe_r=0.012, toe_spread=50,
               stride=-10, claw_len=0.016)

# paramedian + lateral plate rows: (x offset as fraction of body half width)
PLATES = [dict(xs=(x, -x), y0=-0.80, y1=0.97, step=0.052, size=0.030, wide=w, taper=0.55, shrink=0.35,
               follow=sway, col=PLATE, keel_col=PLATE_RIM, height=0.6)
          for x, w in ((0.035, 1.15), (0.10, 1.05))]


def spikes(mb, surf, spec):
    def col(co, n, base, ln):
        return nh.lerp(SPIKE, SPIKE_TIP, nh.smoothstep(0.2, 1.0, (co - base).length / ln))
    # (y, height on the side as fraction, length, radius, up, back)
    rows = [(-0.765, 0.5, 0.07, 0.016, 0.5, 0.3), (-0.715, 0.45, 0.11, 0.020, 0.4, 0.4),
            (-0.655, 0.55, 0.26, 0.030, 0.60, 0.45)]
    y = -0.56
    while y < 0.75:
        rows.append((y, 0.2, 0.045 * (1.0 - 0.5 * max(0.0, y) / 0.75), 0.014, 0.1, 0.4))
        y += 0.075
    for y, hz, ln, r, up, back in rows:
        for sx in (1, -1):
            zc = tt.Vector((0, 0, 0))
            # find the body centre height at y from the spec axis
            zs = [row[1] for row in AXIS if abs(row[0] - y) < 0.12] or [0.3]
            z = sum(zs) / len(zs) + hz * 0.08
            loc, n = surf.hit((sx * 2.0 + sway(y), y, z), (-sx, 0, 0))
            if loc is None:
                continue
            d = Vector((sx, back, up))
            base = loc - Vector((sx, 0, 0)) * r * 0.4
            bend = Vector((0, 0.6, 0.15)) if ln > 0.2 else Vector((0, 0.3, 0))
            mb.add(tt.curved_spike(base, d, ln, r, bend=bend), lambda co, nn, b=base, l=ln: col(co, nn, b, l),
                   alpha=nh.HORN_ALPHA)     # keratin-sheathed spikes
            del zc


def snout(co, n, c, spec):
    return nh.lerp(c, (0.55, 0.42, 0.30), 0.5 * nh.smoothstep(-0.95, -0.99, co.y))


SPEC = tt.TetrapodSpec(
    name="Desmatosuchus",
    axis=AXIS, power=2.6,
    blobs=[((0.11, -0.09, 0.26), (0.065, 0.12, 0.09), 20)],
    limbs=[FORE, HIND],
    voxel=0.0095, max_tris=10000,
    mouth=(-1.0, -0.87, 0.226, 0.250, 0.004),
    eyes=(-0.855, 0.300, 0.010, (0.70, 0.50, 0.15)),
    nostrils=(-0.985, 0.240),
    plates=PLATES,
    back=(0.30, 0.24, 0.16), flank=(0.55, 0.47, 0.32), belly=(0.80, 0.72, 0.54),
    paint_extra=snout,
    post=spikes,
)

if __name__ == "__main__":
    tt.run(SPEC)
