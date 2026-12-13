"""
Procedural Slimonia acuminata (Silurian slimonid sea scorpion from Lesmahagow,
Scotland, up to about 1 m long) for map colonies (Swim style).

A long, rectangular prosoma, longer than wide, with small compound eyes on its front
corners; small chelicerae; slender spiny walking legs and swimming paddles; a long
tapering opisthosoma; and its hallmark, a long, flattened, blade-like telson with
finely serrated edges ending in a short point. Mottled grey-brown. Built with
nh_sil_eurypterid.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/slimonia_acuminata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SlimoniaAcuminata.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_sil_eurypterid as eu  # noqa: E402

L = eu.LegSpec
SPEC = eu.Spec(
    name="SlimoniaAcuminata",
    y_front=-0.85, y_pro=-0.45, pro_wf=0.14, pro_wb=0.16, pro_round=0.12, pro_h=0.05,
    pre_len=0.72, pre_w=[0.17, 0.19, 0.20, 0.20, 0.19, 0.17, 0.14], pre_h=0.055,
    post_len=0.42, post_w=[0.09, 0.08, 0.072, 0.066, 0.062], telson="paddle", telson_len=0.30, telson_w=0.085,
    eye="marginal", eye_x=0.85, eye_y=0.06, eye_size=0.75, chelicera="small",
    legs=[L(0.12, 0.18, -45, 2, 0.03, 0.016), L(0.32, 0.22, -25, 2, 0.03, 0.017),
          L(0.52, 0.25, 0, 2, 0.03, 0.018), L(0.72, 0.27, 20, 1, 0.03, 0.019),
          L(0.90, 0.22, 5, 0, 0.0, 0.028, paddle=0.30, paddle_shape="oar", paddle_width=0.24)],
    shell=(0.40, 0.36, 0.30), shell_dark=(0.22, 0.20, 0.17), rim=(0.66, 0.60, 0.50), pattern="spots",
    under=(0.62, 0.58, 0.48), leg=(0.46, 0.40, 0.32), leg_dark=(0.28, 0.24, 0.19),
)

SPIKE = 0.22   # long terminal spine beyond the broad, serrated telson blade


def _eyes_and_spike(mb, b, _orig=eu.eyes):
    """Slimonia's telson is a broad, serrated leaf ending in a long thin spine (Woodward
    1866-78 pl. XVII; NMS specimens): add the spine to the builder's paddle telson."""
    _orig(mb, b)
    s = b.s
    yT = b.y_post + s.telson_len
    mb.add(nh.tube([(0, yT - 0.06, 0.0), (0, yT + SPIKE * 0.4, -0.002), (0, yT + SPIKE, -0.006)],
                   [0.014, 0.007, 0.0], sides=6, scale_xy=(1.0, 0.6)), s.rim)
    # serrations along the blade margin
    for k in range(6):
        t = 0.25 + 0.6 * k / 5
        y = b.y_post + s.telson_len * t
        w = s.telson_w * math.sin(math.pi * min(1.0, t ** 0.8)) ** 0.7 * (1.0 - 0.15 * t) + 0.035 * (1 - t) ** 3
        for sx in (-1, 1):
            mb.add(nh.tube([(sx * (w - 0.004), y, 0.0), (sx * (w + 0.012), y + 0.014, 0.0)], [0.004, 0.0], sides=3),
                   s.rim, smooth=False)


eu.eyes = _eyes_and_spike

if __name__ == "__main__":
    nh.run(lambda: eu.build(SPEC), SPEC.name, **eu.VIEWS)
