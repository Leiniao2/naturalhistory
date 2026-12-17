"""
Procedural Pseudopulex jurassicus (Middle Jurassic giant flea-like insect, Daohugou beds,
Inner Mongolia, China) for map colonies.

One of the giant early fleas, females up to about 2 cm long, several times the size of a
modern flea: a wingless, flattened, broad oval body (flattened from top to bottom rather
than from side to side as in living fleas), a small head with short antennae and a very
long, saw-edged piercing siphon for driving through the skin of feathered dinosaurs or
pterosaurs, and long legs ending in long, strong claws for clinging to the host. Its legs
were not built for jumping. Painted glossy dark chestnut with paler segment margins and
legs. Built with nh_jur_kit. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/pseudopulex_jurassicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Pseudopulex.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.30, 0.14, 0.07)
MARGIN = (0.55, 0.34, 0.18)
LEG = (0.48, 0.28, 0.14)
SIPHON = (0.24, 0.12, 0.06)
CLAW = (0.10, 0.05, 0.03)

SEGS = [-0.26 + 0.07 * k for k in range(11)]


def shell(co, n):
    # dark tergites with paler hind margins, and a fake gloss on the upper surface
    c = BODY
    for y in SEGS:
        if 0.0 < co.y - y < 0.012:
            c = MARGIN
    g = nh.smoothstep(0.75, 0.98, n.z) * nh.smoothstep(0.1, -0.3, n.x)
    return nh.lerp(c, (0.85, 0.70, 0.55), 0.3 * g)


def build():
    """Head : thorax : abdomen after the fossils (Huang et al. 2012) and the Wikipedia life
    restoration: a rounded, distinct head about 1/6 of the body with tiny eyes and short
    segmented antennae; a short, narrower three-part thorax carrying all six legs; a big broad
    abdomen flattened top to bottom (Wikipedia: dorsoventrally flattened, unlike living fleas);
    a stout siphon (3.4 mm on a 17 mm body) hanging down and forward under the head; long
    legs with five-part tarsi and long paired claws, not jumping legs."""
    H = 0.15
    rows = [(0, 0.52, H + 0.005, 0.0, 0.0), (0, 0.49, H + 0.005, 0.08, 0.04), (0, 0.40, H + 0.01, 0.19, 0.075),
            (0, 0.22, H + 0.015, 0.25, 0.095), (0, 0.04, H + 0.015, 0.245, 0.095), (0, -0.10, H + 0.01, 0.19, 0.08),
            (0, -0.14, H + 0.005, 0.15, 0.07), (0, -0.20, H + 0.005, 0.145, 0.068), (0, -0.25, H, 0.13, 0.064),
            (0, -0.31, H, 0.115, 0.06), (0, -0.33, H, 0.0, 0.0)]
    spine = kit.Spine(rows)
    body = kit.fuse_parts([spine.mesh(sides=24)], 0.007, 7000, smooth=4)
    mb = nh.MeshBuilder()
    mb.add(body, shell)
    # head: rounded, a little narrower than the thorax, set slightly low
    hc = Vector((0, -0.41, H - 0.005))
    mb.add(nh.uv_ellipsoid(hc, (0.112, 0.095, 0.075), 16, 10), shell)
    kit.eyes(mb, (0.098, -0.435, H + 0.018), 0.009, iris=(0.05, 0.03, 0.02))
    # short segmented antennae, up and forward from the front of the head
    for sx in (1, -1):
        a0 = Vector((sx * 0.045, -0.465, H + 0.03))
        p = a0
        for k in range(6):
            q = a0 + Vector((sx * 0.012 * (k + 1), -0.016 * (k + 1), 0.018 * (k + 1)))
            mb.add(nh.tube([p, q], [0.011 - 0.001 * k, 0.010 - 0.001 * k], sides=6), LEG)
            mb.add(nh.uv_ellipsoid(q, (0.010 - 0.001 * k,) * 3, 6, 4), LEG)
            p = q
    # siphon: stout, hanging down and forward under the head, palps beside it
    b = Vector((0, -0.45, H - 0.05))
    tip = Vector((0, -0.53, 0.012))
    mb.add(kit.limb([b, b.lerp(tip, 0.5) + Vector((0, -0.01, 0)), tip], [0.016, 0.012, 0.004], sides=8), SIPHON)
    for sx in (1, -1):
        p0 = Vector((sx * 0.03, -0.45, H - 0.04))
        mb.add(kit.limb([p0, p0 + Vector((sx * 0.01, -0.04, -0.05)), p0 + Vector((sx * 0.012, -0.06, -0.09))],
                        [0.009, 0.007, 0.005], sides=6), LEG)
    # long legs from the thorax: coxa, femur out and up, tibia down, five-part tarsus to long claws
    for sx in (1, -1):
        for y, spread, ln in ((-0.29, -0.55, 0.95), (-0.22, 0.05, 1.05), (-0.15, 0.55, 1.25)):
            c = Vector((sx * 0.10, y, H - 0.04))
            d = Vector((sx * math.cos(spread * 0.6), math.sin(spread * 0.6) * 0.8, 0)).normalized()
            knee = c + d * 0.19 * ln + Vector((0, 0, 0.10))
            ankle = knee + d * 0.17 * ln + Vector((0, 0, -0.20))
            foot = ankle + d * 0.16 * ln + Vector((0, 0, -ankle.z + 0.008))
            mb.add(kit.limb([c, c.lerp(knee, 0.5) + Vector((0, 0, 0.02)), knee], [0.024, 0.022, 0.016], sides=8), LEG)
            mb.add(kit.limb([knee, knee.lerp(ankle, 0.5), ankle], [0.015, 0.013, 0.011], sides=8), LEG)
            p = ankle
            for k in range(5):
                q = ankle.lerp(foot, (k + 1) / 5)
                mb.add(nh.tube([p, p.lerp(q, 0.5), q], [0.009 - 0.0008 * k, 0.0085 - 0.0008 * k, 0.007 - 0.0008 * k],
                               sides=6), LEG)
                mb.add(nh.uv_ellipsoid(q, (0.0085 - 0.0008 * k,) * 3, 6, 4), CLAW if k == 4 else LEG)
                p = q
            for k in (-1, 1):
                t = foot + (d + Vector((-d.y * k * 0.5, d.x * k * 0.5, 0))).normalized() * 0.045 + Vector((0, 0, -0.006))
                mb.add(kit.cone(foot, t, 0.0055, sides=5), CLAW, smooth=False)
            for t in (0.25, 0.5, 0.75, 0.95):
                q = knee.lerp(ankle, t)
                mb.add(kit.cone(q, q + d * 0.022 + Vector((0, 0.01, 0.012)), 0.0035, sides=3), CLAW, smooth=False)
    return kit.finish(mb, "Pseudopulex", roughness=0.4)


if __name__ == "__main__":
    nh.run(build, "Pseudopulex", ground=(0.55, 0.50, 0.42), views=((35, 22), (-90, 6), (25, 65)))
