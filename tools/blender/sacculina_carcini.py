"""
Procedural Sacculina carcini (parasitic barnacle of crabs, the "crab hacker"): the yellow-
orange, bean-shaped reproductive sac (externa), about 1-2 cm, sitting under the folded abdomen
of a green shore crab, with pale root threads spreading from its stalk through the crab.
Usage: blender --background --python tools/blender/sacculina_carcini.py -- [--render out.png]
Output: Assets/Resources/Models/Species/SacculinaCarcini.fbx
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_barnacle as nb  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
from mathutils import Vector  # noqa: E402

SHELL = (0.28, 0.38, 0.18)
BELLY = (0.78, 0.72, 0.50)
SAC = (0.93, 0.62, 0.16)


def build():
    mb = nh.MeshBuilder()
    # underside of a crab's body: a pale plastron and the broad abdomen flap, viewed lying flat
    plastron = nh.ellipsoid((0, 0.18, -0.05), (0.95, 0.70, 0.13), subdivisions=3)
    mb.add(plastron, BELLY)
    rim = nh.ellipsoid((0, 0.18, -0.12), (1.0, 0.76, 0.07), subdivisions=3)
    mb.add(rim, SHELL)
    # stubby legs
    for sx in (1, -1):
        for k in range(4):
            y = -0.15 + k * 0.28
            mb.add(kit.limb([(sx * 0.85, y + 0.1, -0.05), (sx * 1.25, y, -0.02), (sx * 1.45, y - 0.12, -0.12)],
                            [0.06, 0.045, 0.012], sides=6), SHELL)
    # abdomen flap lifted by the parasite: broad, rounded (a female-like shape on a male too)
    flap = nh.ellipsoid((0, -0.15, 0.10), (0.34, 0.40, 0.045), subdivisions=3)
    mb.add(flap, (0.60, 0.55, 0.38))
    # the externa: a plump kidney-shaped sac under the flap, with the mantle opening on its face
    sac = nh.ellipsoid((0, -0.14, 0.22), (0.30, 0.36, 0.16), subdivisions=3,
                       deform=lambda n: 1.0 - 0.18 * math.exp(-((n.x) / 0.35) ** 2) * max(0.0, n.y))

    def scol(co, n):
        c = SAC
        if abs(co.x) < 0.09 and co.y < -0.30 and co.z > 0.18:
            c = (0.45, 0.22, 0.08)
        return nh.lerp(c, (1.0, 0.82, 0.40), 0.4 * nh.smoothstep(0.1, 0.9, n.z))
    mb.add(sac, scol)
    # root threads spreading across the crab's underside
    for k in range(9):
        a = (k + 0.5) / 9 * math.tau
        L = 0.55 + 0.3 * ((k * 5) % 3) / 2
        mb.add(nh.tube([Vector((0, -0.10, 0.10)), Vector((math.cos(a) * L * 0.5, -0.10 + math.sin(a) * L * 0.5, 0.06)),
                        Vector((math.cos(a) * L, -0.10 + math.sin(a) * L * 0.8, 0.0))],
                       [0.025, 0.014, 0.0], sides=4), (0.90, 0.85, 0.70))
    return nb.finish(mb, "SacculinaCarcini", pivot="ground", roughness=0.6)


if __name__ == "__main__":
    nh.run(build, "SacculinaCarcini", background=(0.05, 0.13, 0.16), views=((35, 35), (-90, 20)))
