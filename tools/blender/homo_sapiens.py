"""
Procedural modern human (Homo sapiens, Late Pleistocene to today) for map colonies.

A tall, slender human with long legs, a high, rounded skull over a small flat face, a faint
brow, a small projecting nose and a chin. Shown walking upright, with dark hair, brown skin
and a hide wrap round the waist. Built with nh_neo_hominin.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/homo_sapiens.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/HomoSapiens.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_hominin as q  # noqa: E402

FEMALE = "--female" in sys.argv   # the woman (HomoSapiensFemale.fbx, species.json femaleModel)

SPEC = q.Spec(
    name="HomoSapiensFemale" if FEMALE else "HomoSapiens",
    stature=1.72, leg=0.50, arm=0.43, shoulder=0.145, hip=0.11, chest=0.10, belly=1.0, bulk=1.05,
    head=0.062, muzzle=0.12, brow=0.2, forehead=1.0, stoop=1, toe_splay=0.0, fur=0.0,
    hair=(0.10, 0.07, 0.05), skin=(0.55, 0.38, 0.27), wrap=(0.50, 0.36, 0.22), shag=0.0,
    sclera=(0.92, 0.90, 0.86), eye=0.16, eye_sink=0.02, nose=0.8,
    # modelled face: high round vault, flat face, small brow, a chin; short beard; muscled body
    human_face=True, chin=1.0, midface=0.0, vault=1.0, beard=0.4, long_hair=0.3, muscles=True,
    human_body=True, max_tris=6500, voxel=0.010, fine_tris=4000,
)

if FEMALE:   # smaller and lighter-built, no beard, breasts, long hair
    SPEC.stature *= 0.93
    SPEC.bulk *= 0.88
    SPEC.shoulder *= 0.92
    SPEC.hip *= 1.05
    SPEC.brow *= 0.7
    SPEC.beard = 0.0
    SPEC.breasts = 1.0
    SPEC.long_hair = 0.9

if __name__ == "__main__":
    q.main(SPEC)
