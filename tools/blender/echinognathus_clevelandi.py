"""
Procedural Echinognathus clevelandi Walcott, 1882 (Late Ordovician megalograptid eurypterid
from the Utica Shale near Utica, New York) for map colonies (Swim style).

A medium-sized sea scorpion, about 45 cm long, a close relative of Megalograptus. Known from
fragments, so the body follows Megalograptus: a squarish prosoma with small crescent eyes, a
broad preabdomen, a narrow postabdomen and a spine-like telson. What sets it apart (its name
means "spiny jaw") is the heavy armament of the front limbs: robust grasping legs bristling
with many long, sharp, paired spines, used to seize and hold prey. Dark olive-brown with a
paler rim (colour conjectural). Built with nh_ord_eurypterid.py via the Megalo class of megalograptus_ohioensis.py (slender
megalograptid proportions, spiny appendage III held forward as a cage, three spine pairs per
distal podomere for the comb of blade-like spines seen in the type appendage); the telson is the
plain spine (cercal blades unknown). Faces -Y, pivot at the centre.

Usage:
  blender --background --python tools/blender/echinognathus_clevelandi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EchinognathusClevelandi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_eurypterid as eu  # noqa: E402
from megalograptus_ohioensis import Megalo  # noqa: E402


class Echino(Megalo):
    def telson(self, mb):
        eu.Eury.telson(self, mb)      # plain spine; cercal blades are not known for Echinognathus


SPEC = eu.Spec(
    name="EchinognathusClevelandi",
    y_front=-0.80, y_pro=-0.46, y_pre=0.12, y_post=0.70, telson_len=0.42,
    pro_w=0.175, pro_front=0.84, pro_corner=0.28, eye_x=0.115, eye_y=0.28,
    pre_w=(0.17, 0.18, 0.18, 0.175, 0.165, 0.145, 0.12),
    post_w=(0.085, 0.08, 0.076, 0.072, 0.068),
    legs=(0.28, 0.90, 0.40), leg_spines=7, spine_len=0.26, leg_v=0.22, paddle=0.14,
    cercal=0.0, telson_w=0.028,
    shell=(0.34, 0.33, 0.20), shell_dark=(0.18, 0.18, 0.10), rim=(0.64, 0.60, 0.40),
    under=(0.66, 0.60, 0.44), leg=(0.42, 0.38, 0.22), leg_dark=(0.24, 0.22, 0.12),
    spine=(0.92, 0.86, 0.64), pattern=0.4,
)
SPEC.leg_yaw = (12, 34, 70)
SPEC.leg_drop = 0.08
SPEC.leg_r = 1.25


def build():
    return Echino(SPEC).build()


if __name__ == "__main__":
    nh.run(build, SPEC.name, **eu.VIEWS)
