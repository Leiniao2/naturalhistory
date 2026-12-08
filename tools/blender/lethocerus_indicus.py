"""
Procedural Lethocerus indicus (giant water bug, South and Southeast Asia) swimming, for map
colonies.

A huge true bug up to about 8 cm long: a broad, flat, oval, olive-brown body, the folded
wings forming a leathery shield over the back; a small pointed head with big dark eyes and a
short, stout, piercing beak. The thick raptorial front legs end in curved hooks and are held
open ahead to seize fish, frogs and tadpoles; the middle and hind legs are flattened oars
fringed with swimming hairs. Two short breathing straps at the tail tip.
Faces -Y, pivot at the body centre (swimmer).

Usage:
  blender --background --python tools/blender/lethocerus_indicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GiantWaterBug.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

OLIVE = (0.40, 0.32, 0.16)
OLIVE_DARK = (0.24, 0.18, 0.08)
PALE = (0.62, 0.52, 0.30)
LEG = (0.46, 0.36, 0.18)
HAIR = (0.66, 0.56, 0.34)
EYE = (0.12, 0.08, 0.05)


def body_col(co, n):
    c = nh.lerp(OLIVE, OLIVE_DARK, 0.5 + 0.5 * noise.noise(Vector(co) * 10.0))
    if co.y > -0.02 and abs(co.x) < 0.01 and n.z > 0.5:
        c = OLIVE_DARK
    if n.z < -0.2:
        c = nh.lerp(PALE, OLIVE, 0.3)
    return nh.lerp(c, (0.9, 0.85, 0.7), max(0.0, n.dot(ik.LIGHT_DIR)) ** 10 * 0.3)


def oar(mb, s, pts, width):
    """A flattened swimming leg with a pale hair fringe along its back edge."""
    hip, knee, ankle, tip = [Vector(p) for p in pts]
    mb.add(nh.tube([hip, knee], [0.022, 0.02], sides=6, scale_xy=(1.0, 0.5)), ik.shade(LEG, 0.3))
    mb.add(nh.tube([knee, ankle, tip], [0.024, width, 0.012], sides=8, scale_xy=(1.0, 0.3)), ik.shade(LEG, 0.3))
    d = (tip - knee)
    back = Vector((-d.y, d.x, 0)).normalized()
    if back.y < 0:
        back = -back
    fr = [knee.lerp(tip, t) + back * width * 1.2 for t in (0.15, 0.5, 0.95)]
    mb.add(nh.tube(fr, [0.008, 0.012, 0.004], sides=5, scale_xy=(1.0, 0.25)), HAIR)


def build():
    mb = nh.MeshBuilder()
    rows = [(0, -0.40, 0.0, 0.0, 0.0), (0, -0.39, 0.0, 0.04, 0.025), (0, -0.33, 0.005, 0.07, 0.035),
            (0, -0.26, 0.01, 0.15, 0.05), (0, -0.14, 0.015, 0.22, 0.06), (0, 0.05, 0.015, 0.24, 0.06),
            (0, 0.25, 0.01, 0.20, 0.05), (0, 0.38, 0.0, 0.11, 0.035), (0, 0.43, -0.005, 0.0, 0.0)]
    mb.add(ik.body(rows, sides=22, power=2.4), body_col)
    # wing shield seam and pronotum edge
    mb.add(nh.tube([(-0.2, -0.13, 0.068), (0, -0.15, 0.076), (0.2, -0.13, 0.068)], [0.006] * 3, sides=4), OLIVE_DARK)
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.06, -0.34, 0.025), (0.03, 0.035, 0.025), EYE)
    mb.add(kit.cone((0, -0.39, -0.005), (0, -0.46, -0.03), 0.014, sides=6), ik.shade(OLIVE_DARK, 0.3))  # beak
    for s in (-1, 1):
        mb.add(nh.tube([(s * 0.015, 0.42, 0.0), (s * 0.02, 0.50, 0.01)], [0.008, 0.005], sides=5), OLIVE_DARK)  # breathing straps
        # raptorial forelegs: thick femur forward, tibia folded back like a jackknife, hook claw
        hip = Vector((s * 0.06, -0.26, -0.04))
        knee = Vector((s * 0.20, -0.50, -0.03))
        wrist = Vector((s * 0.14, -0.38, -0.02))
        mb.add(kit.limb([hip, hip.lerp(knee, 0.5) + Vector((s * 0.02, 0, 0)), knee], [0.03, 0.04, 0.022], sides=8),
               ik.shade(LEG, 0.35))
        mb.add(nh.tube([knee, wrist], [0.018, 0.014], sides=6), ik.shade(LEG, 0.3))
        mb.add(kit.limb([wrist, wrist + Vector((-s * 0.02, -0.03, 0)), wrist + Vector((-s * 0.03, -0.06, 0.0))],
                        [0.01, 0.007, 0.0], sides=5), OLIVE_DARK)
        # oars: middle and hind legs
        oar(mb, s, [(s * 0.10, -0.02, -0.04), (s * 0.30, 0.02, -0.04), (s * 0.44, 0.14, -0.04), (s * 0.52, 0.22, -0.04)], 0.03)
        oar(mb, s, [(s * 0.10, 0.10, -0.04), (s * 0.30, 0.22, -0.04), (s * 0.42, 0.40, -0.04), (s * 0.46, 0.52, -0.04)], 0.04)
    return ik.flier_finish(mb, "GiantWaterBug", roughness=0.55)


if __name__ == "__main__":
    nh.run(build, "GiantWaterBug", **ik.WATER_VIEWS)
