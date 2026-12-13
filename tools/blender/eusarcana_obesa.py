"""
Procedural Eusarcana obesa (Woodward, 1868; mid-Silurian, Wenlock, of Scotland; possibly a
juvenile of Cruinnopterus scorpioides, Lamsdell 2014/2025) for map colonies (Swim style).

The most scorpion-like of the eurypterids: a small triangular head shield, a very broad,
bulging preabdomen ("obesa": the 4th segment is as wide as the first eight are long), a
short, narrow postabdomen held curled up over the back and a curved, sting-like telson.
Unlike the larger Eusarcana species its legs lack spines; the last pair are broad swimming
paddles. Built with nh_sil_eurypterid.py. Faces -Y, pivot at the
body centre.

Usage:
  blender --background --python tools/blender/eusarcana_obesa.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EusarcanaObesa.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_sil_eurypterid as eu  # noqa: E402

L = eu.LegSpec
SPEC = eu.Spec(
    name="EusarcanaObesa",
    y_front=-0.71, y_pro=-0.44, pro_wf=0.05, pro_wb=0.21, pro_round=0.22, pro_h=0.060,
    pre_len=0.52, pre_w=[0.27, 0.31, 0.32, 0.31, 0.27, 0.20, 0.13], pre_h=0.10, seg_smooth=1.0,
    post_len=0.40, post_w=[0.10, 0.085, 0.076, 0.068, 0.062], post_round=1.0,
    curl=150, curl_start=0.05, telson="sting", telson_len=0.18, telson_w=0.05,
    eye="kidney", eye_x=0.50, eye_y=0.22, eye_size=0.85, chelicera="small",
    # E. obesus appendages lack spines (Wikipedia, after Woodward 1868 / Lamsdell 2014)
    legs=[L(0.12, 0.30, -60, 0, 0.0, 0.020), L(0.30, 0.34, -42, 0, 0.0, 0.021),
          L(0.52, 0.24, -10, 0, 0.0, 0.019), L(0.72, 0.24, 20, 0, 0.0, 0.019),
          L(0.90, 0.20, 10, 0, 0.0, 0.030, paddle=0.27)],
    shell=(0.36, 0.26, 0.18), shell_dark=(0.18, 0.12, 0.08), rim=(0.66, 0.54, 0.40), pattern="bands",
    leg=(0.48, 0.36, 0.24), leg_dark=(0.26, 0.18, 0.11), spine=(0.88, 0.78, 0.60),
)

if __name__ == "__main__":
    nh.run(lambda: eu.build(SPEC), SPEC.name, **eu.VIEWS)
