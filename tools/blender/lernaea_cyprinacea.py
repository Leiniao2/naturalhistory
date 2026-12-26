"""
Procedural Lernaea cyprinacea (anchor worm): a copepod that has lost its swimming shape - a
thin, pale, worm-like female about 1-2 cm long hanging from a fish's silvery flank, her head
and a four-pronged anchor buried under a scale, a red inflamed patch of skin around it, and
a pair of long coiled egg sacs trailing from the tail end.
Usage: blender --background --python tools/blender/lernaea_cyprinacea.py -- [--render out.png]
Output: Assets/Resources/Models/Species/LernaeaCyprinacea.fbx
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_barnacle as nb  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
from mathutils import Vector  # noqa: E402

SCALE = (0.72, 0.74, 0.70)
WORM = (0.88, 0.86, 0.74)


def build():
    mb = nh.MeshBuilder()
    # fish flank (vertical wall seen from the side): silvery scales with a red sore
    flank = nh.ellipsoid((0, 0.28, 0), (0.9, 0.10, 0.75), subdivisions=3)

    def fcol(co, n):
        sc = 0.5 + 0.5 * math.sin(co.x * 38 + (math.floor(co.z * 11) % 2) * 1.5) * math.sin(co.z * 22)
        c = nh.lerp(SCALE, (0.50, 0.55, 0.52), 0.5 * sc)
        d = math.hypot(co.x, co.z - 0.1)
        return nh.lerp((0.80, 0.18, 0.16), c, nh.smoothstep(0.08, 0.28, d))
    mb.add(flank, fcol)
    # worm: neck into the scale, swollen trunk hanging down, slight kink
    pts = [Vector((0, 0.22, 0.10)), Vector((0, 0.04, 0.06)), Vector((0.02, -0.10, -0.10)), Vector((0.0, -0.18, -0.40)),
           Vector((0.03, -0.20, -0.70)), Vector((0.02, -0.20, -0.84))]
    trunk = kit.limb(pts, [0.04, 0.045, 0.085, 0.09, 0.075, 0.045], sides=12, steps=4)
    mb.add(trunk, lambda co, n: nh.lerp(WORM, (0.70, 0.62, 0.45), 0.3 * (0.5 + 0.5 * math.sin(co.z * 70))))
    # head and anchor horns under the skin (shown as bulge with four prongs)
    mb.add(nh.ellipsoid((0, 0.17, 0.10), (0.07, 0.05, 0.06), subdivisions=2), (0.55, 0.12, 0.10))
    for sx in (1, -1):
        for sz in (1, -1):
            mb.add(nh.tube([Vector((0, 0.18, 0.10)), Vector((sx * 0.10, 0.20, 0.10 + sz * 0.08)),
                            Vector((sx * 0.17, 0.22, 0.10 + sz * 0.15))], [0.016, 0.012, 0.003], sides=5), (0.75, 0.3, 0.25))
    # two coiled egg sacs
    for sx in (1, -1):
        egg = [Vector((sx * 0.02, -0.20, -0.82 - 0.02 * i)) for i in range(0)]
        ptsx = []
        for i in range(14):
            t = i / 13
            ptsx.append(Vector((sx * (0.03 + 0.07 * math.sin(t * 9) * t), -0.20 - 0.03 * t - 0.05 * math.cos(t * 9) * t,
                                -0.80 - t * 0.36)))
        mb.add(kit.limb(ptsx, [0.03, 0.035, 0.035, 0.035, 0.035, 0.035, 0.03, 0.03, 0.03, 0.03, 0.025, 0.02, 0.015, 0.008],
                        sides=7, steps=1), (0.36, 0.30, 0.46))
    return nb.finish(mb, "LernaeaCyprinacea", pivot="center", roughness=0.5)


if __name__ == "__main__":
    nh.run(build, "LernaeaCyprinacea", background=(0.04, 0.12, 0.14), views=((35, 20), (-90, 5), (0, 0)))
