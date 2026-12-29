"""
Procedural Neanderthal (Homo neanderthalensis, Middle-Late Pleistocene of
Europe and western Asia) for map colonies.

A stocky, barrel-chested human with short forearms and shins (a cold-adapted
build), a long, low skull with a large brain, a strong double-arched brow
ridge, a big projecting nose and midface and no chin. Shown walking, with
reddish-brown head hair, light skin and a hide wrap round the waist.
Built with nh_neo_hominin.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/homo_neanderthalensis.py -- [--female] [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/HomoNeanderthalensis.fbx
  --female  the woman (HomoNeanderthalensisFemale.fbx)
  --rest    the resting pose: the same person seated on the ground knapping a flint core with a
            hammerstone (HomoNeanderthalensisRest.fbx / HomoNeanderthalensisFemaleRest.fbx; not
            leg-animated). Build with --lods --bake --map-size 1024 like the walker.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_hominin as q  # noqa: E402
import homo_sapiens as hs  # noqa: E402  (its modelled metaball head; shaped by this Spec)

FEMALE = "--female" in sys.argv   # the woman (HomoNeanderthalensisFemale.fbx, species.json femaleModel)
REST = "--rest" in sys.argv       # seated, knapping a stone (…Rest.fbx)

SPEC = q.Spec(
    name="HomoNeanderthalensisFemale" if FEMALE else "HomoNeanderthalensis",
    stature=1.65, leg=0.46, arm=0.42, shoulder=0.16, hip=0.125, chest=0.12, belly=1.1, bulk=1.15,
    head=0.067, muzzle=0.35, brow=0.8, stoop=3, toe_splay=0.0, fur=0.0,
    hair=(0.30, 0.15, 0.07), skin=(0.60, 0.40, 0.28), wrap=(0.42, 0.30, 0.18), shag=0.0,
    sclera=(0.86, 0.82, 0.76), eye=0.15, eye_sink=0.03, nose=1.35,
    # modelled face: long low vault with a bun, heavy double-arched brow, big nose on a forward
    # midface, no chin, full beard; muscled body
    human_face=True, chin=0.0, midface=1.0, vault=0.65, bun=1.0, beard=1.0, long_hair=0.5, muscles=True,
    human_body=True, max_tris=5000, voxel=0.010, fine_tris=3400,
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

if REST:
    SPEC.name += "Rest"
    SPEC.pose = "sit_knap"

if __name__ == "__main__":
    hs.use_modelled_head(SPEC)
    q.main(SPEC)
