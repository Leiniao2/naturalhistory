"""
Procedural Linnaeus's two-toed sloth (Choloepus didactylus) for map colonies.

A tree sloth of the rainforests of northern South America, larger and a little
more active than the three-toed sloths and not closely related to them (the two
groups evolved tree-hanging habits separately). Shown crawling on the ground the
way sloths move between trees: belly low, the long arms splayed and reaching forward
with two long hooked claws on each hand (three on the feet), the hind legs splayed
behind and the head held up. Built with the fine sloth recipe of bradypus_tridactylus.py
(build_fine: sculpted face kept dense, coat locks along the hair flow) and set apart from the three-toed sloth by a longer, more
pointed muzzle with a big bare nose, a slightly larger head, no visible tail, two
claws on the forelimbs and arms only a little longer than the legs.

Long, shaggy buff-to-tan coat with darker brown limbs and paler, creamy fur on
the face, no eye stripe but dark rings round the small eyes, a large bare brown-black nose pad at
the end of a tapering muzzle. Crisp claws.

Usage:
  blender --background --python tools/blender/choloepus_didactylus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TwoToedSloth.fbx
Faces -Y, pivot on the ground. About 1.3 units long.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import bradypus_tridactylus as bt  # noqa: E402

SPEC = bt.FineSlothSpec(
    name="TwoToedSloth",
    voxel=0.009, max_tris=8500,
    head_r=0.095, snout_len=0.065, snout_r=0.050, neck_len=0.10, arm_len=1.0,
    fore_claws=2, hind_claws=3, claw_len=0.11, tail=0.0, hair_len=0.030,
    coat=(0.62, 0.50, 0.34), coat_tip=(0.84, 0.74, 0.56), underfur=(0.30, 0.22, 0.14),
    algae_k=0.0, limbs=(0.40, 0.29, 0.18),
    face=(0.76, 0.66, 0.50), mask=None, throat=None,
    hood=(0.30, 0.20, 0.12),   # darker brown hair framing the pale face
    face_flat=0.92, muzzle_len=0.55, nose_w=0.36, lock_k=0.45, skin=(0.15, 0.10, 0.08),
    eye_r=0.12, eye_lid=False, eye_fwd=0.80, eye_x=0.42,
)


def build():
    return bt.build_fine(SPEC)


if __name__ == "__main__":
    nh.run(build, "TwoToedSloth", ground=(0.36, 0.44, 0.26),
           views=((35, 20), (-90, 6), (0, 12), (20, 60)))
