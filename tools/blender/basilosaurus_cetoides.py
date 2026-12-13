"""
Procedural Basilosaurus cetoides (late Eocene, ~41-34 Ma, warm
seas over today's south-eastern USA) for map colonies.

A fully marine archaeocete whale 15-18 m long with a very long, slender, almost
eel-like body of elongated vertebrae, a comparatively small 1.5 m head with long
jaws full of large shearing teeth, small paddle flippers, tiny but complete hind
legs useless for walking, and probably a small tail fluke. Colour: dark grey
above, pale below (unknown). Built with nh_pal_whale.py (smooth profile, 32-sided body).
Dossier: tools/dossiers/animals/basilosaurus_cetoides.md.
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/basilosaurus_cetoides.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BasilosaurusCetoides.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_whale as w  # noqa: E402

SPEC = w.Spec(
    name="BasilosaurusCetoides",
    length=2.6, flat=0.85, head_end=0.085, teeth=8, tooth_len=0.024,
    # skull ~1.5 m of 17-18 m (0.085), long narrow rostrum; trunk deepest at the thorax (depth
    # ~0.085 of length, Gidley 1913 skeleton / life restorations), then a very long, slowly
    # tapering lumbar-caudal body (eel-like elongated vertebrae) to a small fluke
    profile=((0.0, 0.010), (0.03, 0.026), (0.06, 0.045), (0.085, 0.068), (0.11, 0.080), (0.20, 0.104),
             (0.30, 0.110), (0.50, 0.100), (0.70, 0.080), (0.85, 0.055), (0.95, 0.030), (1.0, 0.018)),
    flipper=(0.14, 0.17, 0.05), hind=(0.58, 0.06, 0.015), fluke=0.11, sag=0.02,
    back=(0.20, 0.22, 0.24), belly=(0.70, 0.68, 0.64), pattern=0.15, eye_r=0.012,
    voxel=0.009, max_tris=16000, sides=32, rings=100, smooth_profile=True,
)

if __name__ == "__main__":
    w.main(SPEC)
