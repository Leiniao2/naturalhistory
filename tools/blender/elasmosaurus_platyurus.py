"""
Procedural Elasmosaurus platyurus (Late Cretaceous elasmosaurid plesiosaur, Kansas).

The classic long-necked plesiosaur, about 10-11 metres long, of which some 7 metres was neck
(72 vertebrae, more than any other known animal). A small head with long interlocking teeth
for snaring fish, a broad, flat, compact body, four long wing-like flippers and a short tail.
Brown-grey above with pale spots, cream below.
Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/elasmosaurus_platyurus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Elasmosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_cre_marine as mr  # noqa: E402

BACK = (0.30, 0.26, 0.22)
FLANK = (0.46, 0.41, 0.35)
BELLY = (0.86, 0.82, 0.72)


def extra(co, n, c):
    # small soft pale spots on the back (perlin blobs; cc.spots uses blocky cell noise)
    sp = nh.smoothstep(0.32, 0.45, noise.noise(Vector(co) * 38.0))
    return nh.lerp(c, (0.70, 0.64, 0.54), 0.55 * sp * nh.smoothstep(0.2, 0.7, n.z))


def make():
    # 10.3 m total (1 unit = 5.5 m): neck 7.1 m (1.3 units, 72 vertebrae), head ~0.35 m, compact
    # broad trunk + short tail ~2.9 m (Wikipedia; Sachs et al. 2013)
    axis = [(0.55, -0.01, 0.0, 0.0), (0.50, 0.0, 0.018, 0.016), (0.40, 0.0, 0.05, 0.036),
            (0.28, 0.0, 0.11, 0.065), (0.14, 0.0, 0.13, 0.075), (0.00, 0.0, 0.115, 0.07),
            (-0.10, 0.01, 0.065, 0.05), (-0.22, 0.03, 0.042, 0.036), (-0.50, 0.07, 0.032, 0.029),
            (-0.80, 0.10, 0.026, 0.024), (-1.10, 0.115, 0.022, 0.021), (-1.30, 0.12, 0.020, 0.019),
            (-1.36, 0.12, 0.026, 0.024), (-1.40, 0.115, 0.018, 0.016), (-1.43, 0.11, 0.0, 0.0)]
    s = tp.Spec(name="Elasmosaurus", axis=axis, paint=mr.fish_paint(BACK, FLANK, BELLY, extra=extra, mottle=0.08),
                pivot="centre", eye=(0.021, -1.35, 0.133, 0.008), eye_col=(0.7, 0.5, 0.2),
                disp=cc.scales_disp(0.0012, 50.0), voxel=0.009, max_tris=11000)
    # long wing-like flippers (fore ~1.9 m > hind ~1.6 m), swept back, broadest at a third, tips rounded
    s.limbs = [mr.flipper([(0.09, -0.02, -0.03), (0.20, 0.0, -0.05), (0.31, 0.05, -0.06), (0.39, 0.11, -0.065),
                           (0.43, 0.16, -0.065)], [0.04, 0.06, 0.05, 0.03, 0.008], flat=0.18),
               mr.flipper([(0.08, 0.24, -0.03), (0.17, 0.27, -0.045), (0.26, 0.32, -0.055), (0.32, 0.37, -0.058),
                           (0.35, 0.41, -0.058)], [0.035, 0.05, 0.042, 0.025, 0.007], flat=0.18)]

    def crisp(mb, s):
        teeth = [(sx * 0.012, -1.385 - 0.01 * k, 0.10) for k in range(4) for sx in (1, -1)]
        cc.teeth_row(mb, teeth, 0.018, 0.003, down=True)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    mr.run(make, "Elasmosaurus")
