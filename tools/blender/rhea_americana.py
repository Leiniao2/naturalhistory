"""
Procedural greater rhea (Rhea americana, today, the grasslands and marsh edges of eastern
South America) for map colonies.

The largest bird of the Americas, about 1.3-1.5 m tall, with loose, shaggy grey-brown
plumage darkening to blackish over the neck and back, no tail, larger and more visible
wings than an emu's or ostrich's (spread while running to help it turn sharply at speed),
and long legs with three forward toes. An omnivore that mostly grazes on broad-leaved
plants and seeds but also takes insects and small vertebrates; males alone incubate the
eggs, often from several females, in one shared nest.
Built with nh_neo_bigbird.py (shaggy "hair" plumage), standing (stride 0: the map's walk swings the legs).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/rhea_americana.py -- [--render out.png]

Output: Assets/Resources/Models/Species/RheaAmericana.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_bigbird as q  # noqa: E402

SPEC = q.Spec(
    name="RheaAmericana",
    detail=True,
    hip=0.68, body=(0.175, 0.315, 0.195), body_tilt=8, leg_r=0.048,
    neck=((0, -0.235, 0.175), (0, -0.335, 0.455), (0, -0.355, 0.69)), neck_r=(0.052, 0.036, 0.028),
    head_r=0.037, beak_len=0.082, beak_h=0.032, hook=0.0, wing=0.155, tail=0.0,
    feather=(0.42, 0.38, 0.32), dark=(0.12, 0.11, 0.11), pale=(0.68, 0.64, 0.56),
    head_col=(0.42, 0.38, 0.32), beak_col=(0.80, 0.66, 0.42), leg_col=(0.55, 0.48, 0.36),
    stride=0.0, shag=0.014, hair=0.5, hair_len=0.10, voxel=0.013, max_tris=11000,
)

if __name__ == "__main__":
    q.main(SPEC)
