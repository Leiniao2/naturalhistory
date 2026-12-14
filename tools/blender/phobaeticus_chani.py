"""
Procedural Phobaeticus chani (Chan's megastick, rainforest canopy of Borneo) walking, for
map colonies.

One of the longest insects known: the female's body is about 36 cm and, with the front legs
stretched forward, over 56 cm. A wingless, pencil-thin, twig-brown body of a very long
mesothorax and abdomen, the joints slightly swollen like nodes on a stick, lichen-green
blotches here and there; a small head with thread antennae; the forelegs held straight out
ahead, hiding the head, and the long thin middle and hind legs splayed, a few small spines on
the femora.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/phobaeticus_chani.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ChansMegastick.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

BARK = (0.42, 0.30, 0.17)
BARK_DARK = (0.24, 0.16, 0.09)
LICHEN = (0.48, 0.52, 0.30)
BASE = 0.07
HIP = BASE - 0.004


def bark(co, n):
    f = noise.noise(Vector(co) * 18.0)
    c = nh.lerp(BARK, BARK_DARK, 0.5 + 0.5 * f)
    if noise.noise(Vector(co) * 6.0 + Vector((4, 2, 1))) > 0.35:
        c = nh.lerp(c, LICHEN, 0.7)
    c = nh.lerp(c, ik.darker(c, 0.6), max(0.0, -n.z) * 0.5)
    return nh.lerp(c, (1, 0.95, 0.85), max(0.0, n.dot(ik.LIGHT_DIR)) ** 8 * 0.25)


def build():
    mb = nh.MeshBuilder()
    # the stick: head, prothorax, long mesothorax, metathorax, abdomen with node-like joints
    rows = [(0, -0.66, BASE + 0.03, 0.0, 0.0), (0, -0.65, BASE + 0.03, 0.022, 0.022), (0, -0.60, BASE + 0.03, 0.026, 0.026),
            (0, -0.56, BASE + 0.03, 0.018, 0.018), (0, -0.50, BASE + 0.03, 0.022, 0.022), (0, -0.30, BASE + 0.03, 0.02, 0.02),
            (0, -0.10, BASE + 0.03, 0.026, 0.024), (0, 0.00, BASE + 0.03, 0.024, 0.022)]
    for k in range(8):
        y = 0.08 + k * 0.105
        rows.append((0, y - 0.04, BASE + 0.03 + 0.004 * k, 0.02 - 0.0008 * k, 0.02 - 0.0008 * k))
        rows.append((0, y, BASE + 0.03 + 0.004 * k, 0.024 - 0.001 * k, 0.023 - 0.001 * k))
    rows += [(0, 0.92, BASE + 0.065, 0.01, 0.01), (0, 0.98, BASE + 0.07, 0.0, 0.0)]
    mb.add(ik.body(rows, sides=8, steps=2), bark)
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.018, -0.625, BASE + 0.038), (0.01, 0.012, 0.01), (0.15, 0.10, 0.05))
        ik.antenna(mb, [(s * 0.01, -0.66, BASE + 0.04), (s * 0.03, -0.80, BASE + 0.03), (s * 0.04, -1.00, BASE + 0.02)],
                   0.004, 0.003, BARK_DARK, segs=14)
        mb.add(kit.cone((s * 0.01, 0.95, BASE + 0.065), (s * 0.025, 1.02, BASE + 0.07), 0.006, sides=4), BARK_DARK)  # cerci
    # forelegs: stretched straight ahead along the antennae
    feet = []
    for s in (-1, 1):
        hip = Vector((s * 0.02, -0.55, HIP))
        # (body 36 cm, 56.7 cm with the forelegs stretched: they reach ~0.57 body lengths ahead)
        knee = Vector((s * 0.05, -0.95, BASE + 0.025))
        ankle = Vector((s * 0.06, -1.42, 0.01))
        foot = Vector((s * 0.065, -1.52, 0.0))
        ik.leg(mb, [hip, knee, ankle, foot], [0.011, 0.009, 0.006, 0.003], bark, tarsi=3)
        feet.append((0, foot))
        # middle legs splayed out and forward
        hip = Vector((s * 0.02, -0.12, HIP))
        # middle and hind legs very long and thin (each about half the body length)
        knee = Vector((s * 0.40, -0.30, BASE + 0.17))
        ankle = Vector((s * 0.66, -0.48, 0.02))
        foot = Vector((s * 0.70, -0.53, 0.0))
        ik.leg(mb, [hip, knee, ankle, foot], [0.011, 0.009, 0.006, 0.003], bark, tarsi=3, spines=2)
        feet.append((1, foot))
        # hind legs splayed out and back
        hip = Vector((s * 0.02, 0.0, HIP))
        knee = Vector((s * 0.40, 0.20, BASE + 0.18))
        ankle = Vector((s * 0.62, 0.60, 0.02))
        foot = Vector((s * 0.65, 0.67, 0.0))
        ik.leg(mb, [hip, knee, ankle, foot], [0.011, 0.009, 0.006, 0.003], bark, tarsi=3, spines=2)
        feet.append((2, foot))
    return ik.ground_finish(mb, "ChansMegastick", HIP, roughness=0.7, feet=feet)


if __name__ == "__main__":
    nh.run(build, "ChansMegastick", **ik.GROUND_VIEWS)
