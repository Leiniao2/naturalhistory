"""
Procedural Hapalops elongatus (Early-Middle Miocene, ~18-16 Ma, Santa Cruz Formation, Patagonia)
for map colonies: a small megatherioid sloth about 1.2 m long with the tail and 40-80 kg,
an early relative of the giant ground sloths, able to climb as well as walk.

Built with the ground-sloth body in glossotherium_robustum.py (run_sloth), much lighter: a slim
trunk with only a moderately wide pelvis, slender limbs (the forelimbs long), the hands and feet
walking on their outer edges with long, curved claws folded in, a relatively big head with a
short, deep face, a deep lower jaw and a forward-pointing spout, small eyes and ears, and a
long, thin tail nearly as long as the trunk; the back arches up over the loins and the small head
is carried low (the Santa Cruz skeletons, Scott 1903-04; the AMNH and FMNH mounts). The coat is inferred (a reddish-brown
shag like living sloths). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hapalops_elongatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HapalopsElongatus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glossotherium_robustum as G  # noqa: E402

SPEC = G.SlothSpec(
    name="HapalopsElongatus",
    voxel=0.0085, max_tris=11000,
    bulk=0.64, hip_w=0.88, chest=1.0, length=0.95, leg=1.12, fore_len=1.10, hind_thick=0.60, fore_thick=0.60,
    head_k=0.88, snout_len=0.85, snout_w=0.95, snout_d=1.10, jaw_d=1.15, head_y=-0.74, head_z=0.62, head_pitch=6,
    tail_k=0.42, tail_len=1.9, tail_sag=1.0, hair_len=0.8, claw_k=1.15, big_claws=1.0, ossicles=0.0, stride=1.1,
    coat=(0.36, 0.22, 0.12), coat_tip=(0.55, 0.38, 0.22), underfur=(0.18, 0.11, 0.06),
    face=(0.26, 0.17, 0.10), skin=(0.24, 0.20, 0.18),
)

if __name__ == "__main__":
    G.run_sloth(SPEC)
