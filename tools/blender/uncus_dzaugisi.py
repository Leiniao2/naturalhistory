"""
Procedural Uncus dzaugisi (Ediacaran, South Australia; the oldest known ecdysozoan, a
roundworm-like burrower). A long, thin, smooth worm a few centimetres long, curved like a
hook (uncus) at its front end, with fine annulations, a slightly blunter head with a small
mouth and a tapering tail. Pale
pinkish cream. Swim style: pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/uncus_dzaugisi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Uncus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

SKIN = (0.90, 0.72, 0.64)
RING = (0.70, 0.50, 0.44)
MOUTH = (0.35, 0.18, 0.15)


def build():
    """Nematode-like worm: an even, round tube (length ~16x width) with both ends bluntly
    tapered, gently arched along its length and curled into a fishhook at the front end
    (Hughes et al. 2024: 'uncus' = hook; fossils mostly crescent or hook-shaped)."""
    mb = nh.MeshBuilder()
    pts, radii = [], []
    n = 72
    for i in range(n + 1):
        t = i / n
        if t < 0.28:   # the hook: a tight 160-degree curl at the head end (-Y)
            a = (0.28 - t) / 0.28 * math.radians(160)
            c = Vector((0.16, -0.5, 0))
            p = c + Vector((-0.16 * math.cos(a), -0.16 * math.sin(a), 0.02 * math.sin(a)))
        else:          # the shank: a long, gentle arc
            u = (t - 0.28) / 0.72
            p = Vector((-0.10 * math.sin(u * math.pi * 0.9), -0.5 + u * 1.15, 0))
        pts.append(p)
        head = nh.smoothstep(0.0, 0.07, t)
        tail = 1 - nh.smoothstep(0.86, 1.0, t)
        radii.append(0.042 * (0.35 + 0.65 * head) * (0.2 + 0.8 * tail ** 0.7))
    radii[0], radii[-1] = 0.012, 0.006
    rows = []

    def col(co, nrm):
        # faint transverse wrinkles (no clear annulation in the fossils); paler belly
        k = min(range(len(pts)), key=lambda j: (pts[j] - co).length_squared)
        c = nh.lerp(SKIN, RING, 0.18 * (0.5 + 0.5 * math.cos(k * math.pi)))
        return nh.lerp(c, (0.95, 0.82, 0.74), nh.smoothstep(-0.2, -0.9, nrm.z) * 0.5)
    mb.add(nh.tube(pts, radii, sides=14), col)
    return ec.centre(mb.to_object("Uncus", roughness=0.4))


if __name__ == "__main__":
    ec.export(build, "Uncus")
