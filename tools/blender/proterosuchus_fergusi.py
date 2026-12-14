"""
Procedural Proterosuchus fergusi (Early Triassic archosauriform, ~1.6 m) for map colonies.

One of the first archosauriforms, from the Karoo of South Africa just after the end-Permian
extinction: a low, crocodile-like predator with sprawling legs, a long tail and a long
skull whose upper jaw tip hooks down over the lower jaw. Built with nh_tri_tetrapod;
painted grey-brown with darker bands. Faces -Y, pivot on the ground.

Output: Assets/Resources/Models/Species/Proterosuchus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.0) / 1.0)
    return 0.10 * s * s


# Proportions from Broom's 1903 skull drawing, the BP/1/3993 skull photo, Tamura's restoration
# and the Chasmatosaurus yuani skeleton: skull ~0.19 L, long, deep behind (depth ~0.3 skull
# length) with a narrow snout ending in a down-hooked premaxilla; trunk low-slung on
# sprawling limbs (belly a hand's breadth off the ground); tail ~0.47 L, dragging low.
AXIS = [
    (-1.00, 0.098, 0.012, 0.022),
    (-0.97, 0.098, 0.020, 0.030),
    (-0.90, 0.104, 0.024, 0.035),
    (-0.80, 0.115, 0.034, 0.047),
    (-0.72, 0.126, 0.047, 0.060),
    (-0.66, 0.131, 0.056, 0.067),
    (-0.61, 0.130, 0.053, 0.062),
    (-0.55, 0.128, 0.052, 0.056),
    (-0.48, 0.128, 0.068, 0.066),
    (-0.36, 0.130, 0.092, 0.084),
    (-0.20, 0.130, 0.100, 0.090),
    (-0.06, 0.126, 0.090, 0.082),
    (0.06, 0.116, 0.068, 0.064),
    (0.24, 0.096, 0.048, 0.050, sway(0.24)),
    (0.48, 0.070, 0.030, 0.033, sway(0.48)),
    (0.74, 0.045, 0.014, 0.016, sway(0.74)),
    (1.00, 0.025, 0.003, 0.003, sway(1.00)),
]

FORE = tt.Limb(pts=[(0.08, -0.42, 0.11), (0.18, -0.41, 0.09), (0.20, -0.45, 0.022), (0.20, -0.47, 0.008)],
               radii=[0.028, 0.022, 0.017, 0.015], toes=5, toe_len=0.035, toe_r=0.007, toe_spread=70,
               toe_yaw=20, stride=14, claw_len=0.014)
HIND = tt.Limb(pts=[(0.075, 0.02, 0.11), (0.19, 0.00, 0.095), (0.21, 0.06, 0.022), (0.21, 0.04, 0.008)],
               radii=[0.036, 0.027, 0.019, 0.016], toes=5, toe_len=0.045, toe_r=0.008, toe_spread=65,
               toe_yaw=25, stride=-14, claw_len=0.016)


def hook(mb, surf, spec):
    # the down-turned premaxilla overhanging the lower jaw
    base = tt.Vector((0.0, -0.99, 0.104))
    mb.add(tt.curved_spike(base, (0, -0.35, -1.0), 0.048, 0.017, bend=(0, 0.5, 0)), spec.back)


SPEC = tt.TetrapodSpec(
    name="Proterosuchus",
    axis=AXIS,
    blobs=[((0.07, 0.03, 0.11), (0.05, 0.09, 0.055), 20)],
    limbs=[FORE, HIND],
    voxel=0.0075, max_tris=10000,
    mouth=(-0.99, -0.66, 0.088, 0.104, 0.004),
    teeth=(15, 0.012, 0.0035, -0.97, -0.68), lower_teeth=True,
    eyes=(-0.685, 0.166, 0.012, (0.80, 0.62, 0.20)),
    nostrils=(-0.95, 0.118),
    plates=[dict(xs=(0.0,), y0=-0.55, y1=0.35, step=0.03, size=0.010, kind="knob", height=0.7, taper=0.5,
                 follow=sway, col=(0.22, 0.20, 0.16))],
    back=(0.22, 0.28, 0.17), flank=(0.42, 0.48, 0.30), belly=(0.80, 0.78, 0.60),
    pattern=("bands", (0.17, 0.16, 0.13), 26.0, 0.8, -0.6, 1.0),
    post=hook,
)

if __name__ == "__main__":
    tt.run(SPEC)
