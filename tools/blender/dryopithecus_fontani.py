"""
Procedural Dryopithecus fontani (Middle Miocene of Europe, ~12.5-11 Ma; France, Spain, Austria,
Hungary): a chimpanzee-sized forest ape (~35-45 kg), long-armed and climbing, walking on the
ground on flat palms (no evidence of knuckle-walking), with a short, moderately projecting
face, a light brow, small canines in females, thin-enamelled teeth for soft fruit.

Built with the great-ape body in gorilla_gorilla.py (run_ape): a lighter, longer-backed and
narrower-chested frame than a chimpanzee, palmigrade hands and feet, a modest muzzle and brow,
mid-sized ears and a reddish-brown coat (the coat colour is inferred - restorations follow the
orangutan / Hispanopithecus look). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/dryopithecus_fontani.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Dryopithecus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gorilla_gorilla as G  # noqa: E402

G.run_ape(
    "Dryopithecus",
    torso_len=1.05, trunk=0.74, chest=(0.19, 0.20, 0.22), belly=(0.16, 0.22, 0.15), rump=(0.17, 0.14, 0.15), belly_z=0.73, rump_z=0.70,
    hump=0.0, arm_r=0.066, arm_x=0.19, leg_r=0.075, hand=1.0, hand_style="palm", finger=1.15,
    hsc=1.15, head_drop=0.04, crest=0.0, brow=0.3, muzzle_w=0.82, eye_sink=0.2, eye=0.0080, muzzle=0.55, nose="flat", ear=0.65, jaw=0.35, lips=0.7,
    fur=(0.17, 0.075, 0.035), fur_tip=(0.32, 0.15, 0.07), saddle=None, crown=None,
    face=(0.20, 0.13, 0.10), face_dark=(0.09, 0.06, 0.05), lip=(0.16, 0.10, 0.08),
    iris=(0.30, 0.15, 0.05), chest_bare=0.0, shag=0.8, max_tris=6000, head_tris=4300,
)
