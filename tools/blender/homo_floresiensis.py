"""
Procedural Homo floresiensis (Late Pleistocene, Flores, Indonesia): the 'hobbit', only about 1.1 m tall, with short legs, long feet, a very small chimpanzee-sized braincase, a sloping forehead and no chin.

Built with nh_neo_hominin.py (same anatomical human body as the Neanderthal and modern human
models) and the sculpted hominin head of homo_erectus.py (hominin_head) with LB1's proportions:
a small, low, long braincase (~426 cc) on a head that is large for the body, a moderate arched
brow, a broad flat nose, a prognathic mouth and no chin; feet ~25 % longer than a human's of the
same stature (LB1 foot ~20 cm, Jungers et al. 2009). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/homo_floresiensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HomoFloresiensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_hominin as q  # noqa: E402
import homo_erectus as he  # noqa: E402

REST = "--rest" in sys.argv   # seated, knapping a stone (HomoFloresiensisRest.fbx); the generic
                              # sit_knap pose of nh_neo_hominin.py, via homo_erectus.py's install()

SPEC = q.Spec(
    name="HomoFloresiensis",
    stature=1.06, leg=0.40, arm=0.45, shoulder=0.145, hip=0.125, chest=0.11, belly=1.1, bulk=1.0,
    head=0.062, muzzle=0.4, brow=0.8, forehead=0.0, stoop=4, toe_splay=0.0, fur=0.0,
    hair=(0.14, 0.09, 0.055), skin=(0.42, 0.28, 0.20), wrap=(0.38, 0.28, 0.17), shag=0.0,
    sclera=(0.86, 0.82, 0.76), eye=0.15, eye_sink=0.03, nose=0.8, forearm=0.84, shin=0.84,
    chin=0.0, midface=0.5, vault=0.2, bun=0.0, beard=0.0, long_hair=0.0, waist=1.02,
    human_face=True, human_body=True, muscles=True, max_tris=4200, voxel=0.010, fine_tris=3000,
)
if REST:
    SPEC.name += "Rest"
    SPEC.pose = "sit_knap"

HEAD = dict(scale=1.25, pitch=6, vault=0.82, length=0.92, breadth=0.95, brow=0.8, prog=1.0, nose=0.8, nose_w=1.25, chin=0.0,
            cheek=0.9, jaw=1.0, keel=0.0, occ=0.6, lips=1.1, hair=(0.10, 0.065, 0.045), skin=(0.42, 0.28, 0.20),
            lip=(0.33, 0.21, 0.17), beard=0.0, hairline=0.9)


def big_feet():
    """LB1's long feet: the builder's foot drawn ~25 % larger."""
    orig = q._foot

    def foot(b, fine, s, S, A, sx, SKIN, toe_out=7):
        return orig(b, fine, s, S * 1.25, A, sx, SKIN, toe_out)
    q._foot = foot


if __name__ == "__main__":
    he.install(SPEC, HEAD)
    big_feet()
    q.main(SPEC)
