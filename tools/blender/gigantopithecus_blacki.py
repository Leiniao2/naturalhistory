"""
Procedural Gigantopithecus blacki (Early to Middle Pleistocene of southern China, ~2.0-0.3 Ma):
the largest ape known, estimated 200-300 kg, an adult male knuckle- or fist-walking on all
fours.

Known only from four mandibles and ~2000 teeth (Guangxi caves), so the body is inferred. Enamel
proteins place it as the sister of the orangutans (Pongo; Welker et al. 2019), so the look follows
the orangutan rather than the gorilla: a long shaggy reddish-brown coat hanging from the arms,
fist-walking on curled fingers, a dished face with small close-set eyes and only a light brow,
a heavy projecting muzzle over an enormous, very deep jaw with flat grinding molars, small ears,
a sagittal crest in males, and broad cheek pads framing the face (as in flanged orangutan
males; inferred). Built with the great-ape body in gorilla_gorilla.py (run_ape), much bulkier
than a gorilla. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/gigantopithecus_blacki.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GigantopithecusBlacki.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gorilla_gorilla as G  # noqa: E402

G.run_ape(
    "GigantopithecusBlacki",
    torso_len=1.05, trunk=1.05, chest=(0.29, 0.27, 0.30), belly=(0.29, 0.32, 0.27), rump=(0.25, 0.18, 0.21), rump_z=0.66,
    hump=0.7, arm_r=0.110, arm_x=0.25, leg_r=0.115, hand=1.25,
    hsc=1.12, head_drop=0.02, head_pitch=10, crest=0.6, brow=0.35, muzzle=0.75, muzzle_w=1.05, nose="flat", ear=0.25,
    jaw=1.8, lips=1.0, flange=1.0, beard=1.0, eye_sink=0.2, eye=0.0080,
    fur=(0.16, 0.065, 0.025), fur_tip=(0.34, 0.15, 0.06), saddle=None, crown=None,
    face=(0.10, 0.075, 0.065), face_dark=(0.05, 0.038, 0.032), lip=(0.12, 0.085, 0.07),
    iris=(0.26, 0.13, 0.04), chest_bare=0.3, shag=1.7, max_tris=11000, head_tris=6500,
)
