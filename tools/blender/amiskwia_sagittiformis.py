"""
Procedural Amiskwia sagittiformis (Burgess Shale problematic swimmer, ~3 cm).

A small, soft-bodied swimmer long classed variously as a worm, a mollusc relative or an
unsolved problem; recent finds place paired jaw elements in its head close to the
gnathiferans, near the root of today's arrow worms. A short, rounded head bearing a pair
of tentacle-like appendages, a smooth oval body, a flattened leaf-shaped tail fin and a
pair of small lateral fins. Translucent pale pink-grey. Swim style: pivot at the body
centre, faces -Y.

Output: Assets/Resources/Models/Species/AmiskwiaSagittiformis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.84, 0.74, 0.74)
GUT = (0.60, 0.46, 0.48)
FIN = (0.90, 0.82, 0.82)
TENTACLE = (0.72, 0.58, 0.58)
JAW = (0.40, 0.26, 0.26)
EYE = (0.05, 0.04, 0.04)


def build():
    mb = nh.MeshBuilder()
    pts = [(0, -0.46 + 0.92 * i / 14, 0) for i in range(15)]
    radii = [0.05, 0.065, 0.078, 0.086, 0.09, 0.088, 0.082, 0.072, 0.06, 0.047, 0.035, 0.024, 0.014, 0.006, 0.0]
    mb.add(nh.tube(pts, radii, sides=16, scale_xy=(1.0, 0.7)),
           lambda co, n: nh.lerp(GUT, BODY, nh.smoothstep(0.0, 0.03, abs(co.x)) * 0.5 + 0.5 * nh.smoothstep(-0.4, 0.4, n.z)))
    mb.add(nh.uv_ellipsoid((0, -0.47, 0.0), (0.05, 0.045, 0.04), segments=14, rings=8), BODY)
    # pair of lateral fins, modest
    for s in (-1, 1):
        out = []
        for k in range(13):
            u = k / 12
            y = 0.02 + 0.28 * u
            r = 0.08 - 0.045 * u
            out.append((r * 0.75, y, 0))
        for k in range(11, -1, -1):
            u = k / 12
            out.append((0.012, 0.02 + 0.28 * u, 0))
        f = nh.flat_panel(out, thickness=0.004)
        ec.mirror(f, s)
        mb.add(f, FIN)
    # flattened leaf-shaped tail fin
    tail = []
    for k in range(21):
        a = math.radians(-70 + 320 * k / 20)
        tail.append((0.05 * math.sin(a), 0.47 + 0.075 * math.cos(a) * (1 if math.cos(a) > 0 else 1.4), 0))
    mb.add(nh.flat_panel(tail, thickness=0.004), FIN)
    # pair of head tentacles
    for s in (-1, 1):
        ten = [(s * 0.005, -0.44, 0.005), (s * 0.02, -0.52, 0.008), (s * 0.035, -0.58, 0.004), (s * 0.045, -0.62, 0.0)]
        mb.add(nh.tube(ten, [0.007, 0.0055, 0.0035, 0.0], sides=6), TENTACLE)
    # tiny jaw dots and eyes near the mouth
    for s in (-1, 1):
        for k in range(4):
            a = math.radians(-35 + 70 * k / 3)
            root = Vector((s * 0.025, -0.455, 0)) + Vector((0, 0, math.sin(a) * 0.02))
            mb.add(nh.ellipsoid(tuple(root), (0.006, 0.006, 0.005), subdivisions=1), JAW)
        mb.add(nh.ellipsoid((s * 0.022, -0.4, 0.028), (0.007, 0.007, 0.006), subdivisions=1), EYE)
    return ec.centre(mb.to_object("AmiskwiaSagittiformis", roughness=0.35))


if __name__ == "__main__":
    ec.export(build, "AmiskwiaSagittiformis")
