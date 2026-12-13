"""
Procedural Dorudon atrox (late Eocene, ~40-34 Ma, Tethys Sea, best
known from Egypt's Wadi Al-Hitan) for map colonies.

A dolphin-shaped archaeocete whale about 5 m long, with a long-snouted skull and
large shearing cheek teeth, short paddle flippers, a horizontal tail fluke and
tiny vestigial hind legs. Juveniles bitten by Basilosaurus are known from the
same rocks. Colour: dark grey above, pale below (unknown). Built with nh_pal_whale.py.
Dossier: tools/dossiers/animals/dorudon_atrox.md.
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/dorudon_atrox.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DorudonAtrox.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_whale as w  # noqa: E402

SPEC = w.Spec(
    name="DorudonAtrox",
    length=2.0, flat=0.88, head_end=0.17, teeth=9, tooth_len=0.022,
    # skull 0.85 m of 5 m (0.17; Uhen 2004) with a long narrow rostrum; trunk deepest over the
    # thorax ~0.35 back, depth ~0.175 of length (1-2.2 t at 5 m; mounted skeletons), long tail
    # tapering to a narrow stock and a fluke (Uhen 2004: caudally propelled swimmer)
    profile=((0.0, 0.012), (0.05, 0.03), (0.10, 0.05), (0.17, 0.09), (0.25, 0.145), (0.35, 0.175),
             (0.48, 0.17), (0.65, 0.12), (0.80, 0.07), (0.92, 0.038), (1.0, 0.025)),
    flipper=(0.28, 0.25, 0.07), hind=(0.68, 0.05, 0.012), fluke=0.23, dorsal=0.0,
    back=(0.22, 0.25, 0.30), belly=(0.78, 0.77, 0.74), eye_r=0.016,
    voxel=0.01, max_tris=14000, sides=32, rings=80, smooth_profile=True,
)

if __name__ == "__main__":
    w.main(SPEC)
