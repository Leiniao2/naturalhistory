"""
Procedural Pollicipes pollicipes (goose barnacle, "percebe"): a clump of stalked barnacles on a
wave-washed rock - leathery, scaly black-brown fleshy stalks like a goose's neck, topped by a
claw-shaped head (capitulum) of grey-white plates ringed with many small plates.
Usage: blender --background --python tools/blender/pollicipes_pollicipes.py -- [--render out.png]
Output: Assets/Resources/Models/Species/PollicipesPollicipes.fbx
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_barnacle as nb  # noqa: E402
from mathutils import Vector  # noqa: E402

ROCK = (0.22, 0.22, 0.24)


def build():
    mb = nh.MeshBuilder()
    rock, _ = nb.lumpy_patch((0, 0, -0.08), (0.8, 0.7, 0.13), ROCK, seed=3.1, amp=0.12)
    mb.add(rock, ROCK)
    stalks = [((0.0, 0.0), 0.95, 0.04), ((0.28, 0.15), 0.78, 0.07), ((-0.28, 0.10), 0.82, -0.06),
              ((0.12, -0.28), 0.62, 0.05), ((-0.22, -0.25), 0.55, -0.04), ((0.42, -0.14), 0.45, 0.06)]
    for (x, y), h, lean in stalks:
        base = Vector((x, y, 0.0))
        tip = Vector((x + lean, y, h * 0.80))
        parts, cap_c, axis = nb.stalked(base, tip, 0.11 * h ** 0.5, 0.085 * h ** 0.5, h * 0.34, 0.11 * h ** 0.6,
                                        0.07 * h ** 0.6, plate_col=(0.80, 0.80, 0.76), seam_col=(0.25, 0.23, 0.22),
                                        stalk_col=(0.16, 0.12, 0.10), scales=True, curve=lean * 0.5)
        for p, c in parts:
            mb.add(p, c)
        for k in range(12):          # ring of small plates around the base of the head
            a = k / 12 * math.tau
            p = tip + Vector((math.cos(a) * 0.045 * h ** 0.5, math.sin(a) * 0.07 * h ** 0.5, 0.01))
            mb.add(nh.ellipsoid(tuple(p), (0.02, 0.025, 0.025), subdivisions=1), (0.62, 0.58, 0.52))
    return nb.finish(mb, "PollicipesPollicipes", pivot="ground", roughness=0.8)


if __name__ == "__main__":
    nh.run(build, "PollicipesPollicipes", background=(0.05, 0.12, 0.16), views=((35, 25), (-90, 5)))
