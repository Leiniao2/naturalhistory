"""
Procedural Dinomischus isolatus (Burgess Shale stalked filter feeder, a few cm).

A goblet: a long, slender stalk rising from a small bulbous holdfast to a rounded,
conical cup (calyx); round the cup's rim stand about eighteen stiff, elongate, petal-like
bracts, spreading out and up like a flower. On top of the cup, the mouth and anus
openings. Pale pinkish cup, ochre bracts, darker stalk. Fixed: pivot on the seabed.

Output: Assets/Resources/Models/Species/Dinomischus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

STALK = (0.56, 0.40, 0.30)
CUP = (0.90, 0.70, 0.62)
BRACT = (0.86, 0.66, 0.32)
BRACT_TIP = (0.98, 0.88, 0.60)
HOLE = (0.52, 0.34, 0.30)


def build():
    """USNM 198735 / Conway Morris 1977: slender stalk ~45-50% of the height, an elongate
    conical calyx tapering into the stalk, and a crown of 18 short, nearly upright bracts about
    as long as the calyx is tall."""
    mb = nh.MeshBuilder()
    mb.add(nh.uv_ellipsoid((0, 0, 0.025), (0.045, 0.045, 0.03), segments=12, rings=6), STALK)
    mb.add(nh.tube([(0, 0, 0.02), (0.012, 0, 0.25), (0, 0.006, 0.5)], [0.018, 0.016, 0.02], sides=8), STALK)
    # calyx: a lathed goblet from the stalk top (z 0.48) widening to the bract ring (z 0.8)
    zs, rs = [], []
    for i in range(13):
        u = i / 12
        zs.append(0.48 + 0.32 * u)
        rs.append(0.02 + 0.1 * u ** 1.35)
    zs.append(0.81)
    rs.append(0.0)
    cup = nh.tube([(0, 0, z) for z in zs], rs, sides=20, cap_start=False)
    mb.add(cup, lambda co, n: nh.lerp(STALK, CUP, nh.smoothstep(0.5, 0.62, co.z)))
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid((s * 0.035, 0, 0.812), (0.010, 0.010, 0.004), segments=8, rings=3), HOLE)
    N = 18
    for k in range(N):
        a = k / N * math.tau
        out = Vector((math.cos(a), math.sin(a), 0))
        f = ec.paddle(0.27, 0.04, n=10, taper=0.25, thickness=0.01)
        nh.transform(f, Matrix.Rotation(math.radians(-76), 4, "Y"))
        nh.transform(f, Matrix.Rotation(a, 4, "Z"))
        nh.transform(f, Matrix.Translation(out * 0.112 + Vector((0, 0, 0.78))))
        mb.add(f, lambda co, n: nh.lerp(BRACT, BRACT_TIP, nh.smoothstep(0.92, 1.06, co.z)), smooth=False)
    return ec.ground(mb.to_object("Dinomischus", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Dinomischus", fixed=True)
