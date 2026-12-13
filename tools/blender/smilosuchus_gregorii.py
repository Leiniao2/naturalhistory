"""
Procedural Smilosuchus gregorii (Late Triassic phytosaur, ~7 m) for map colonies.

One of the largest phytosaurs, from the Chinle Formation of Arizona about 225 million
years ago: a huge crocodile-like ambush predator of rivers and lakes. Phytosaurs differ
from true crocodiles in having their nostrils high on a mound just in front of the eyes
rather than at the snout tip; Smilosuchus also had a long, deep, crested snout lined with
big teeth. Low, sprawling, heavily armoured body with several rows of thick bony scutes,
short legs and a long, deep, side-flattened swimming tail. Built with the shared
Triassic tetrapod recipe (nh_tri_tetrapod.py). Painted dark olive with a paler snout
crest and a cream belly (speculative). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/smilosuchus_gregorii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Smilosuchus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, (y + 0.05) / 1.05)
    return 0.10 * s * s


# Proportions from the Machaeroprosopus (Redondasaurus) gregorii skeletal and Martz's
# S. adamanensis restoration: skull ~0.20 of the length, neck 0.07, trunk 0.17, tail 0.56;
# back top 0.17 of the length, hip 0.105, belly clearance ~0.055; skull deep behind
# (~0.3 of its length) with a high rostral crest running up to the nostril mound.
AXIS = [
    (-1.00, 0.245, 0.022, 0.022),
    (-0.97, 0.246, 0.033, 0.030),
    (-0.92, 0.248, 0.020, 0.024),
    (-0.84, 0.252, 0.022, 0.030),
    (-0.76, 0.258, 0.027, 0.037),
    (-0.69, 0.266, 0.038, 0.046),
    (-0.64, 0.274, 0.058, 0.054),
    (-0.60, 0.280, 0.072, 0.058),
    (-0.56, 0.272, 0.070, 0.060),
    (-0.50, 0.255, 0.076, 0.072),
    (-0.44, 0.240, 0.098, 0.090),
    (-0.34, 0.228, 0.116, 0.104),
    (-0.22, 0.226, 0.122, 0.108),
    (-0.12, 0.228, 0.110, 0.102),
    (0.00, 0.222, 0.082, 0.090, sway(0.00)),
    (0.15, 0.205, 0.055, 0.074, sway(0.15)),
    (0.35, 0.180, 0.036, 0.058, sway(0.35)),
    (0.55, 0.155, 0.022, 0.042, sway(0.55)),
    (0.78, 0.130, 0.011, 0.024, sway(0.78)),
    (1.00, 0.110, 0.002, 0.004, sway(1.00)),
]

# rostral crest along the top of the snout and the raised nostril mound before the eyes
CREST = [(-0.94, 0.266, 0.010, 0.010), (-0.86, 0.284, 0.014, 0.020), (-0.78, 0.298, 0.016, 0.028),
         (-0.71, 0.310, 0.018, 0.030), (-0.675, 0.322, 0.020, 0.022), (-0.65, 0.314, 0.010, 0.008)]

FORE = tt.Limb(pts=[(0.09, -0.40, 0.19), (0.150, -0.38, 0.12), (0.155, -0.41, 0.04), (0.16, -0.425, 0.012)],
               radii=[0.040, 0.032, 0.025, 0.021], toes=5, toe_len=0.035, toe_r=0.010, toe_spread=70,
               toe_yaw=20, stride=10, claw_len=0.014)
HIND = tt.Limb(pts=[(0.09, -0.12, 0.21), (0.155, -0.17, 0.13), (0.16, -0.10, 0.04), (0.165, -0.12, 0.012)],
               radii=[0.052, 0.040, 0.029, 0.024], toes=4, toe_len=0.05, toe_r=0.011, toe_spread=60,
               toe_yaw=20, stride=-10, claw_len=0.016)

PLATE = (0.16, 0.17, 0.11)
PLATE_RIM = (0.30, 0.30, 0.20)


def crest_tint(co, n, c, spec):
    if co.y < -0.64 and co.z > 0.28:
        c = nh.lerp(c, (0.55, 0.50, 0.34), 0.55 * nh.smoothstep(0.28, 0.30, co.z))
    return c


def nostrils(mb, surf, spec):
    for sx in (1, -1):
        loc, n = surf.hit((sx * 0.010, -0.672, 1.0), (0, 0, -1))
        if loc is not None:
            mb.add(nh.ellipsoid(loc, (0.006, 0.010, 0.005), subdivisions=1), tt.PUPIL)


SPEC = tt.TetrapodSpec(
    name="Smilosuchus",
    axis=AXIS, power=2.4,
    lofts=[(CREST, 2.0)],
    blobs=[((0.09, -0.11, 0.20), (0.058, 0.10, 0.07), 15),
           ((0.0, -0.80, 0.218), (0.024, 0.20, 0.020), 2),        # lower jaw
           ((0.045, -0.61, 0.222), (0.034, 0.10, 0.044), 0, 8)],  # deep rear of the jaws / cheeks
    limbs=[FORE, HIND],
    voxel=0.0085, max_tris=12500,
    mouth=(-1.0, -0.56, 0.232, 0.236, 0.005),
    teeth=(18, 0.032, 0.007, -0.99, -0.63), lower_teeth=True,
    eyes=(-0.625, 0.33, 0.013, (0.85, 0.65, 0.15), 0.045),
    plates=[dict(xs=(x, -x), y0=-0.52, y1=0.92, step=0.05, size=0.022, wide=1.1, taper=0.55, shrink=0.35,
                 follow=sway, col=PLATE, keel_col=PLATE_RIM, height=1.0)
            for x in (0.022, 0.065, 0.105)],
    back=(0.20, 0.22, 0.14), flank=(0.38, 0.38, 0.25), belly=(0.80, 0.76, 0.58),
    pattern=("bands", (0.12, 0.13, 0.08), 22.0, 0.5, -0.5, 1.0),
    paint_extra=crest_tint,
    post=nostrils,
)

if __name__ == "__main__":
    tt.run(SPEC)
