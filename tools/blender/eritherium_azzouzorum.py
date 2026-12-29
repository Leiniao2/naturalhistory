"""
Procedural Eritherium azzouzorum (late Paleocene, early Thanetian, ~60 Ma, Ouled Abdoun,
Morocco) for map colonies.

The oldest known proboscidean (or a stem paenungulate), cat-sized: ~20 cm at the shoulder and
5-6 kg, known from skull fragments, jaws and teeth only. Reconstructed after its close
relative Phosphatherium (skull) and small living paenungulates (hyraxes): a compact,
long-bodied little herbivore on short legs with small hoofed toes, a short tail, a short,
deep, rounded head with a blunt, mobile-lipped snout (no trunk, no tusks), fairly large eyes
set well forward, and small rounded ears; a short, dense coat of brown, grizzled fur
(inferred).
Built with the proboscidean kit in elephas_maximus.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/eritherium_azzouzorum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EritheriumAzzouzorum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
import elephas_maximus as kit  # noqa: E402

FUR = (0.40, 0.31, 0.22)
FUR_TIP = (0.55, 0.45, 0.33)
BELLY = (0.62, 0.53, 0.42)

# units: shoulder height = 1 (~0.2 m); hyrax-like: body chest-rump ~1.5 H, belly ~0.3 H
BODY = [
    (-0.66, 0.14, 0.86, 0.50, 0.50),
    (-0.56, 0.26, 0.97, 0.36, 0.50),
    (-0.40, 0.31, 1.00, 0.30, 0.46),
    (-0.18, 0.33, 1.02, 0.28, 0.42),
    (0.06, 0.34, 1.05, 0.28, 0.42),
    (0.28, 0.34, 1.08, 0.30, 0.44),
    (0.46, 0.31, 1.07, 0.34, 0.47),
    (0.60, 0.25, 1.01, 0.40, 0.50),
    (0.70, 0.17, 0.90, 0.47, 0.50),
    (0.76, 0.08, 0.76, 0.55, 0.50),
]

LEGS = {"lf": (-0.19, -0.44, -0.08), "rf": (0.19, -0.44, 0.06),
        "lh": (-0.19, 0.55, 0.06), "rh": (0.19, 0.55, -0.08)}


def head(b, P):
    O = kit.oriented
    # short, deep, rounded head; blunt snout with a soft, slightly overhanging upper lip
    b.add(O((0, -0.78, 0.84), (0.25, 0.24, 0.22), pitch=-10, segments=26, rings=18))       # braincase / cheeks
    b.add(kit.smooth_tube([(0, -0.82, 0.80), (0, -0.98, 0.74), (0, -1.10, 0.68), (0, -1.16, 0.64)],
                          [0.20, 0.16, 0.12, 0.10], steps=3, sides=20, scale_xy=(0.95, 1.0)))   # snout
    b.add(O((0, -1.17, 0.64), (0.10, 0.06, 0.085)))                                         # blunt nose / lip pad
    b.add(kit.smooth_tube([(0, -0.78, 0.66), (0, -0.96, 0.62), (0, -1.10, 0.58)], [0.15, 0.11, 0.075],
                          steps=3, sides=18, scale_xy=(1.1, 0.8)))                          # lower jaw
    b.add(kit.smooth_tube([(0, -0.52, 0.80), (0, -0.70, 0.82)], [0.27, 0.23], steps=1, sides=18,
                          scale_xy=(0.95, 1.0)))                                            # short neck


def paint(p, n, c):
    # grizzled fur, paler belly and throat, darker nose
    tick = noise.noise(p * 60.0)
    c = nh.lerp(c, FUR_TIP, 0.3 * nh.smoothstep(0.1, 0.6, tick))
    c = nh.lerp(c, BELLY, 0.7 * nh.smoothstep(-0.2, -0.7, n.z) * nh.smoothstep(0.2, 0.4, p.z))
    if p.y < -1.1:
        c = nh.lerp(c, (0.22, 0.17, 0.15), 0.8 * nh.smoothstep(-1.13, -1.19, p.y))
    return c


SPEC = dict(
    name="EritheriumAzzouzorum",
    body=BODY, legs=LEGS,
    blades=((0.19, -0.44, 0.70), (0.11, 0.17, 0.2)), haunch=((0.19, 0.53, 0.74), (0.12, 0.18, 0.24)),
    leg_top=(0.62, 0.66), knee=(0.30, 0.32), leg_r=((0.09, 0.07, 0.07), (0.11, 0.07, 0.07)),
    knee_back=(0.0, -0.04), pad=1.0, toes=(4, 3), nail=0.022, nail_col=(0.18, 0.15, 0.13),
    head=head, trunk=None, trunk_r=None,
    eye=(0.16, -0.96, 0.87), eye_size=3.4, eye_wrinkle=0.0, hollow=None, mouth=((0.09, -1.13, 0.61), (0.13, -1.0, 0.63)),
    ears=dict(outline=[(0.0, 0.0), (0.04, 0.08), (0.10, 0.12), (0.15, 0.10), (0.17, 0.03), (0.14, -0.04),
                       (0.08, -0.06), (0.02, -0.05)],
              scale=1.1, at=(0.18, -0.66, 0.99), yaw=65, pitch=0, roll=-20, thick=0.02, cup=0.03, curl=0.0,
              inner=(0.55, 0.42, 0.38), outer=FUR),
    tusks=[],
    tail=[(0, 0.75, 0.80), (0, 0.80, 0.74), (0, 0.83, 0.66), (0, 0.84, 0.60)],
    tail_r=(0.05, 0.04, 0.03, 0.02), tuft=0,
    skin=FUR, dark=(0.22, 0.17, 0.12), dust=FUR,
    hair=dict(len=0.018, col=FUR, tip=FUR_TIP),
    folds=False, leg_rings=0.0, crack=0.0, wrinkle_depth=0.0,
    paint=paint, voxel=0.0075, tris=8500,
)


def build():
    return kit.build_proboscid(SPEC)


if __name__ == "__main__":
    nh.run(build, "EritheriumAzzouzorum", ground=(0.40, 0.42, 0.28), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
