"""
Procedural Pennella balaenopterae (the largest copepod, up to 30 cm): a parasite of whales
with its head, a bulbous holdfast with horn-like arms, sunk deep into a patch of dark whale
skin and blubber; a long, thin red-brown neck, a swollen trunk and, at the far end, feathery
branched outgrowths and two long egg strings trailing behind it.
Usage: blender --background --python tools/blender/pennella_balaenopterae.py -- [--render out.png]
Output: Assets/Resources/Models/Species/PennellaBalaenopterae.fbx
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_barnacle as nb  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
from mathutils import Vector  # noqa: E402

SKIN = (0.26, 0.28, 0.32)
FLESH = (0.82, 0.55, 0.52)
WORM = (0.55, 0.12, 0.10)


def build():
    mb = nh.MeshBuilder()
    # whale skin with the blubber cut-away edge, seen from above and the side
    skin = nh.ellipsoid((-0.85, 0, -0.04), (0.45, 0.5, 0.12), subdivisions=3)
    mb.add(skin, lambda co, n: nh.lerp(SKIN, FLESH, nh.smoothstep(0.0, -0.1, co.z - (-0.04)) * 0.7))
    # holdfast: bulb and four horns buried in the skin, red inflamed collar
    mb.add(nh.ellipsoid((-0.68, 0, -0.04), (0.07, 0.07, 0.06), subdivisions=2), (0.65, 0.20, 0.18))
    for sy in (1, -1):
        for sz in (1, -1):
            mb.add(nh.tube([Vector((-0.70, 0, -0.04)), Vector((-0.78, sy * 0.08, -0.04 + sz * 0.05)),
                            Vector((-0.90, sy * 0.15, -0.04 + sz * 0.09))], [0.025, 0.018, 0.005], sides=5), (0.70, 0.25, 0.20))
    # neck and trunk
    pts = [Vector((-0.66, 0, 0.0)), Vector((-0.45, 0, 0.12)), Vector((-0.15, 0.02, 0.22)), Vector((0.12, 0.0, 0.24)),
           Vector((0.40, -0.02, 0.2)), Vector((0.62, 0.0, 0.14))]
    trunk = kit.limb(pts, [0.035, 0.028, 0.03, 0.06, 0.075, 0.06], sides=12, steps=4)
    mb.add(trunk, lambda co, n: nh.lerp(WORM, (0.80, 0.35, 0.25), 0.3 * nh.smoothstep(-0.1, 0.5, co.x)))
    # feathery branched outgrowths on the abdomen, swept back
    for k in range(9):
        t = 0.45 + 0.07 * k
        x = -0.66 + t * 1.28
        z = 0.14 + 0.1 * math.sin(t * 2.6)
        for sy in (1, -1):
            for lvl in (0.0, 0.5):
                base = Vector((x, sy * 0.05, z))
                mid = base + Vector((0.12, sy * (0.10 + 0.05 * lvl), 0.05 * lvl))
                end = mid + Vector((0.12, sy * 0.06, 0.02))
                mb.add(nh.tube([base, mid, end], [0.014, 0.010, 0.002], sides=4), (0.70, 0.22, 0.18))
    # two long egg strings
    for sy in (1, -1):
        eg = [Vector((0.62 + 0.04 * i, sy * (0.03 + 0.025 * math.sin(i * 0.9)), 0.14 - 0.012 * i)) for i in range(14)]
        mb.add(kit.limb(eg, [0.02] * 13 + [0.006], sides=6, steps=1), (0.88, 0.80, 0.70))
    return nb.finish(mb, "PennellaBalaenopterae", pivot="center", roughness=0.5)


if __name__ == "__main__":
    nh.run(build, "PennellaBalaenopterae", background=(0.03, 0.09, 0.16), views=((35, 25), (-90, 5), (0, 89)))
