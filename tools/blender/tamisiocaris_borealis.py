"""
Procedural Tamisiocaris borealis (Sirius Passet filter-feeding radiodont, Lower Cambrian).

A radiodont turned entirely to filter feeding: known mainly from its long, curling frontal
appendages, each carrying a dense comb of fine auxiliary spines spaced under a millimetre
apart, fine enough to sweep-net zooplankton down to half a millimetre. The rest of the
soft body was never preserved, so it follows the general radiodont plan here: a short,
flattened, segmented trunk with swimming flaps down each side and a small tail fan, a
rounded head with simple stalked eyes and no armoured carapace (unlike the predatory
hurdiids). Pale grey-green with darker banding. Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/TamisiocarisBorealis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b2_cambrian_kit as ck  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.56, 0.60, 0.52)
DARK = (0.34, 0.38, 0.32)
BELLY = (0.76, 0.78, 0.68)
FLAP = (0.64, 0.68, 0.58)
LIMB = (0.50, 0.54, 0.46)
SPINE = (0.86, 0.88, 0.78)
EYE = (0.04, 0.04, 0.04)

Y0, Y1, SEG = -0.05, 0.55, 8


def build():
    mb = nh.MeshBuilder()
    ck.radiodont_trunk(mb, Y0, Y1, SEG, 0.09, BODY, DARK, BELLY, FLAP,
                       flap_len=0.11, fan=3, fan_len=0.1, flat=0.62)
    # rounded head, no carapace
    mb.add(nh.uv_ellipsoid((0, -0.14, -0.01), (0.1, 0.17, 0.09), segments=16, rings=10), BELLY)
    # a pair of very long, curling frontal appendages densely fringed with fine comb spines
    for s in (-1, 1):
        ck.frontal_limb(mb, s, base=(s * 0.06, -0.22, -0.07), reach=0.46, drop=0.22, r=0.028,
                        limb=LIMB, spine=SPINE, n=9, spine_len=0.05, comb=9, hook=0.1, curl=0.18)
        ck.stalked_eye(mb, (s * 0.1, -0.12, 0.08), (s * 0.15, -0.1, 0.1), 0.013, LIMB, eye=EYE)
    # small ventral mouth
    mb.add(nh.uv_ellipsoid((0, -0.2, -0.1), (0.035, 0.035, 0.012), segments=12, rings=5), DARK)
    return ec.centre(mb.to_object("TamisiocarisBorealis", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "TamisiocarisBorealis")
