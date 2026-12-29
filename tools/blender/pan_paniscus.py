"""
Procedural bonobo (Pan paniscus, Congo basin south of the Congo River): an adult knuckle-walking
on all fours.

Built with the great-ape body in gorilla_gorilla.py (run_ape), re-proportioned from the
chimpanzee as the bonobo differs from it: a slighter build with narrower shoulders and chest and
longer legs (the rump nearly level with the withers), a smaller, rounder head with a higher
forehead and only a light brow, a less projecting muzzle, a black face from infancy with pink-red
lips, small ears half hidden in the hair, and long black crown hair parted down the middle and
standing out at the sides. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/pan_paniscus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Bonobo.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gorilla_gorilla as G  # noqa: E402

G.run_ape(
    "Bonobo",
    torso_len=1.0, trunk=0.80, chest=(0.20, 0.21, 0.23), belly=(0.17, 0.22, 0.16), rump=(0.18, 0.15, 0.16), belly_z=0.73, rump_z=0.78,
    hump=0.0, arm_r=0.070, arm_x=0.19, leg_r=0.080, hand=1.0,
    hsc=1.15, head_drop=0.02, crest=0.0, brow=0.35, muzzle=0.55, muzzle_w=0.80, nose="flat", ear=0.55, jaw=0.35,
    lips=0.45, part=0.6, eye_sink=0.2, eye=0.0080,
    fur=(0.018, 0.016, 0.015), fur_tip=(0.045, 0.040, 0.036), saddle=None, crown=None,
    face=(0.020, 0.016, 0.015), face_dark=(0.010, 0.008, 0.008), lip=(0.24, 0.10, 0.09),
    iris=(0.22, 0.11, 0.04), chest_bare=0.0, shag=1.0, max_tris=6000, head_tris=4300,
)
