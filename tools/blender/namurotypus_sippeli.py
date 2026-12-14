"""
Procedural Namurotypus sippeli (Late Carboniferous of Hagen-Vorhalle, Germany, one of the
oldest known griffinflies, wingspan about 32 cm) in level flight, for map colonies.

Uses the griffinfly body of meganeura_monyi.py (huge compound eyes, boxy forward-tilted
thorax, long ringed abdomen with cerci, four long narrow veined wings held flat, spiny legs
folded into a catching basket) repainted for Namurotypus: a dark metallic green-bronze body
ringed with pale yellow, red-brown eyes and smoky-tinted wings with dark veins.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/namurotypus_sippeli.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Namurotypus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import meganeura_monyi as mm  # noqa: E402

mm.BODY = (0.08, 0.16, 0.11)
mm.BODY_DARK = (0.03, 0.06, 0.04)
mm.STRIPE = (0.86, 0.80, 0.36)
mm.EYE = (0.20, 0.10, 0.06)
mm.EYE_SHEEN = (0.46, 0.30, 0.16)
mm.LEG = (0.05, 0.06, 0.04)
mm.MEMBRANE = (0.58, 0.56, 0.48)
mm.MEMBRANE_ROOT = (0.30, 0.24, 0.14)
mm.VEIN = (0.10, 0.08, 0.05)
# local shape (meganeura_monyi.py itself is untouched): the compound eyes form one cap meeting on
# the crown, as in W. Kraus's restorations, not two separate goggles; forewing ~15 cm long and
# about 6.5x as long as broad (Brauckmann & Zessin 1989), the hindwing with a broader anal lobe
mm.EYE_R = (0.041, 0.045, 0.046)
mm.EYE_C = (0.030, -0.002, 0.016)
mm.HEAD_R = (0.046, 0.042, 0.042)
mm.WINGS = ((0.80, 0.124, 0.124, 6, 22, 1), (0.76, 0.130, 0.205, 6, 22, 2))

if __name__ == "__main__":
    nh.run(mm.build, "Namurotypus", background=(0.20, 0.28, 0.18), views=((35, 30), (0, 80), (-90, 8)))
