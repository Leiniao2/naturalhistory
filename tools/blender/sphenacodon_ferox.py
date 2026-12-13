"""
Procedural Sphenacodon ferox (Early Permian sphenacodontid synapsid, ~2 m) for map colonies.

Dimetrodon's close relative without the tall sail: the same deep, narrow skull with a notch in
the upper jaw line in front of big stabbing caniniform teeth, a long body on fairly short,
sprawling ("high walk") limbs, a tail about half the total length, and only a low crest along
the back made by blade-like neural spines (FMNH skeleton; Wikipedia).
Built on dimetrodon_grandis.py (loft, skull, teeth, limbs, sculpt and the spine/membrane helpers
reused in this process only; D. grandis and D. borealis are unchanged): the tall sail is
replaced by a low skin-covered ridge over the spine tips, the trunk a touch slimmer. Reddish-brown with darker blotchy bands and a pale belly (inferred).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/sphenacodon_ferox.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Sphenacodon.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import dimetrodon_grandis as base  # noqa: E402

base.NAME = NAME = "Sphenacodon"
base.BACK = (0.38, 0.22, 0.14)
base.FLANK = (0.56, 0.35, 0.22)
base.BELLY = (0.82, 0.71, 0.55)
base.BAND = (0.21, 0.12, 0.08)
base.LEG = (0.44, 0.27, 0.17)
# the crest is skin over the spine blades: same colours as the back
base.SAIL = (0.40, 0.23, 0.15)
base.SAIL_LOW = (0.38, 0.22, 0.14)
base.SAIL_TOP = (0.30, 0.17, 0.11)
base.SPINE = (0.30, 0.18, 0.12)

# a little slimmer trunk than D. grandis (narrower more than shallower)
base.TORSO = [(c, a * (0.92 if c[1] < 0.5 else 0.95), b * 0.97) for c, a, b in base.TORSO]


# low crest of blade-like spines from the shoulders to the hips (no sail)
base.SAIL_Y0, base.SAIL_Y1 = -0.50, 0.30
base.N_SPINES = 26


def sail_height(y):
    t = (y - base.SAIL_Y0) / (base.SAIL_Y1 - base.SAIL_Y0)
    if t <= 0.0 or t >= 1.0:
        return 0.0
    return 0.075 * math.sin(math.pi * t ** 0.9) ** 0.6


base.sail_height = sail_height
_membrane = base.sail_membrane


def spine_tip(i):
    """Spine blades end inside the crest's skin rather than standing proud of it."""
    y = base.spine_y(i)
    h = sail_height(y)
    return base.Vector((0.0, y + 0.06 * h, base.back_z(y) + h - 0.004))


base.spine_tip = spine_tip
base.sail_membrane = lambda: _membrane(cols=80, rows=3)   # a low ridge needs few rows


if __name__ == "__main__":
    nh.run(base.build, NAME, ground=(0.46, 0.38, 0.26), views=((35, 22), (-90, 6), (25, 65)))
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render" in argv:
        base.render_head(argv[argv.index("--render") + 1])
