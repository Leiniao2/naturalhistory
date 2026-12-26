"""
Procedural Trypetesa lampas (burrowing barnacle of hermit-crab shells): a worn whelk shell
whorl, pale and chalky, with the narrow slit-shaped opening of a Trypetesa burrow cut into
its inner spiral, the lips of the burrow pink and the tips of tiny cirri showing in the slit.
Usage: blender --background --python tools/blender/trypetesa_lampas.py -- [--render out.png]
Output: Assets/Resources/Models/Species/TrypetesaLampas.fbx
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_barnacle as nb  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

SHELL = (0.88, 0.82, 0.68)


def build():
    mb = nh.MeshBuilder()
    # whelk shell, spire to +Y... built upright (spire up) then laid on its side so the aperture faces -Y
    def ridged(co, n):
        k = 0.5 + 0.5 * math.sin(co.z * 55 + math.atan2(co.y, co.x) * 3)
        return nh.lerp(SHELL, (0.62, 0.50, 0.36), 0.55 * k)
    whorls = [((0.0, 0.0, 0.0), (0.36, 0.34, 0.30)), ((0.04, 0.02, 0.27), (0.29, 0.27, 0.24)),
              ((0.0, 0.0, 0.48), (0.22, 0.21, 0.19)), ((-0.02, 0.0, 0.64), (0.15, 0.14, 0.13)),
              ((0.0, 0.0, 0.76), (0.09, 0.09, 0.09)), ((0.0, 0.0, 0.84), (0.05, 0.05, 0.05))]
    for c, r in whorls:
        mb.add(nh.ellipsoid(c, r, subdivisions=3), ridged)
    # siphonal canal at the base and the aperture
    mb.add(nh.tube([(0.0, -0.18, -0.12), (0.0, -0.26, -0.30), (0.0, -0.22, -0.42)], [0.14, 0.09, 0.02], sides=10), ridged)
    mb.add(nh.ellipsoid((0.0, -0.30, -0.03), (0.17, 0.08, 0.22), subdivisions=2), (0.86, 0.62, 0.55))
    mb.add(nh.ellipsoid((0.0, -0.335, -0.03), (0.12, 0.05, 0.17), subdivisions=2), (0.18, 0.10, 0.10))
    # the Trypetesa burrow: a long curved slit with pink lips in the inner lip of the whorl
    c = Vector((0.26, -0.20, 0.14))
    mb.add(nh.ellipsoid(tuple(c), (0.035, 0.05, 0.14), subdivisions=2, rotation=Matrix.Rotation(0.5, 3, "Z")), (0.88, 0.45, 0.50))
    mb.add(nh.ellipsoid(tuple(c + Vector((-0.012, -0.03, 0))), (0.018, 0.035, 0.12), subdivisions=2,
                        rotation=Matrix.Rotation(0.5, 3, "Z")), (0.04, 0.02, 0.02))
    for k in range(5):      # tips of the little cirri
        z = c.z + (k - 2) * 0.04
        mb.add(nh.tube([Vector((c.x - 0.02, c.y - 0.055, z)), Vector((c.x - 0.05, c.y - 0.11, z + 0.02))],
                       [0.008, 0.002], sides=4), (0.90, 0.85, 0.75))
    obj = nb.finish(mb, "TrypetesaLampas", pivot="center", roughness=0.75)
    return obj


if __name__ == "__main__":
    nh.run(build, "TrypetesaLampas", background=(0.05, 0.13, 0.16), views=((35, 30), (-90, 5), (0, 80)))
