"""
Procedural Onychopterella augusti (Late Ordovician eurypterid of the Soom Shale, South
Africa, known from exceptionally preserved soft parts) for map colonies (Swim style).

A slender, smooth sea scorpion about 15 cm long: a rounded-square prosoma with small
kidney-shaped eyes near the middle, three pairs of short, spiny front legs for grasping
prey, a long, plain walking leg (V), and a pair of large swimming paddles (VI) that end
in a claw-like spine (the "claw-wing" of its name); a narrow, tapering body of seven
preabdominal and five postabdominal segments and a long, spike-like telson. Dark olive-
brown. Built with nh_sil_eurypterid.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/onychopterella_augusti.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OnychopterellaAugusti.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_sil_eurypterid as eu  # noqa: E402

L = eu.LegSpec

SPEC = eu.Spec(
    name="OnychopterellaAugusti",
    # proportions from the Braddy et al. 1995 restoration (Wikipedia), fractions of the total
    # length incl. telson: horseshoe prosoma ~0.24 long and about as wide; broad preabdomen
    # (max width ~0.34 L); postabdomen ~0.21 L; short styliform telson ~0.16 L.
    y_front=-0.78, y_pro=-0.36, pro_wf=0.21, pro_wb=0.25, pro_round=0.45, pro_h=0.06,
    pre_len=0.64, pre_w=[0.26, 0.30, 0.32, 0.31, 0.28, 0.24, 0.20], pre_h=0.065,
    post_len=0.40, post_w=[0.16, 0.14, 0.125, 0.11, 0.10], telson="spike", telson_len=0.30, telson_w=0.045,
    eye="kidney", eye_x=0.55, eye_y=0.36, eye_size=0.9, chelicera="small",
    # II-IV short and spiny (grasping), V a longer walking leg, VI a narrow swimming paddle
    # tipped by a small claw-like distal podomere (the "clawed wing" of the name)
    legs=[L(0.18, 0.22, -45, 3, 0.04, 0.020), L(0.36, 0.26, -25, 3, 0.04, 0.021),
          L(0.54, 0.28, -5, 3, 0.04, 0.022), L(0.72, 0.40, 30, 1, 0.02, 0.022),
          L(0.88, 0.40, 40, 0, 0.0, 0.030, paddle=0.30, paddle_shape="oar", paddle_width=0.26)],
    shell=(0.30, 0.28, 0.17), shell_dark=(0.16, 0.15, 0.09), rim=(0.56, 0.52, 0.34),
    under=(0.58, 0.54, 0.38), leg=(0.40, 0.36, 0.22), leg_dark=(0.24, 0.21, 0.12), spine=(0.76, 0.70, 0.50),
)

if __name__ == "__main__":
    nh.run(lambda: eu.build(SPEC), SPEC.name, **eu.VIEWS)
