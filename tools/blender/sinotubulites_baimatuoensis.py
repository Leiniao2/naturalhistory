"""
Procedural Sinotubulites baimatuoensis (Ediacaran tubular animal) for the map, Fixed style.

A tangle of straight to gently curved, almost parallel-sided calcified tubes built from many
thin, irregular, wrinkled layers stacked one inside the next (not the flaring funnels of
Cloudina), some standing up from the mat and several lying toppled across it. Grey-white
mineral walls. Pivot at the base (z = 0), faces -Y.

Output: Assets/Resources/Models/Species/Sinotubulites.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_cloudina as cl  # noqa: E402

cl.CALCITE = (0.82, 0.78, 0.70)
cl.RIM = (0.92, 0.89, 0.82)
cl.SHADOW = (0.54, 0.50, 0.44)
cl.INSIDE = (0.18, 0.17, 0.16)

STYLE = cl.TubeStyle(
    radius=0.045, growth=1.003, collars=(26, 36), height=0.45, flare=0.06, sink=0.10,
    ecc=0.02, curve=0.008, sides=12, mid_ring=False, bud_chance=0.0, bore_chance=0.0,
)


def build():
    # procumbent: tubes lay free on the seafloor, open at both ends (Wikipedia, after Cai et al.)
    return cl.cluster(STYLE, 5, count=0, radius=0.42, lying=6, fragments=1,
                      name="Sinotubulites")


if __name__ == "__main__":
    nh.run(build, "Sinotubulites", ground=(0.30, 0.29, 0.22), background=(0.05, 0.14, 0.18),
           views=cl.VIEWS)
