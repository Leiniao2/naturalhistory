"""
New World hookworm (Necator americanus), a male: a small, pinkish-red nematode (coloured by
the blood it drinks) whose front end bends sharply back over the body into the 'hook' of its
name, ending in a wide, dark mouth capsule armed with a pair of cutting plates. The tail ends
in the umbrella-like copulatory bursa supported by fleshy rays. Drift style: pivot at the
centre, faces -Y (the head end).

Output: Assets/Resources/Models/Species/Hookworm.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b3_nematodes_minor_worm as wm  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.86, 0.58, 0.54)
GUT = (0.58, 0.20, 0.20)
CAPSULE = (0.62, 0.46, 0.30)
DARK = (0.22, 0.08, 0.08)
PLATE = (0.92, 0.84, 0.62)
BURSA = (0.90, 0.64, 0.60)
R = 0.042   # L/W ~20 (whole-worm photo YPM IZ 095224; 1 cm x 0.4-0.5 mm)


def build():
    mb = nh.MeshBuilder()
    # head first: the mouth points up and back, the neck bends hard (the 'hook')
    # a short dorsal hook at the front end, not a tall cane
    ctrl = [Vector((0, -0.66, 0.17)), Vector((0, -0.75, 0.11)), Vector((0, -0.74, 0.04)),
            Vector((0, -0.64, 0.01)), Vector((0.05, -0.35, 0.0)), Vector((0.0, 0.0, 0.0)),
            Vector((-0.06, 0.35, 0.0)), Vector((0.0, 0.66, 0.02))]

    def col(t, co, n, k):
        c = nh.lerp(BODY, GUT, 0.45 * max(0.0, n.z) if 0.15 < t < 0.9 else 0.0)
        return wm.annuli(c, k, every=2, k=0.94)
    pts, fr = wm.worm(mb, ctrl, lambda t: R * wm.taper(t, 0.03, 0.06, 0.8, 0.7), col, rings=140, sides=12)
    # mouth capsule: a wide cup with a dark opening and two cutting plates
    c, d, side, up = fr(0.0)
    tip = c - d * 0.02
    mb.add(nh.tube([c + d * 0.03, tip - d * 0.04], [R * 0.95, R * 1.15], sides=12, cap_start=False), CAPSULE)
    mb.add(nh.ellipsoid(tip - d * 0.03, (R * 0.75, R * 0.75, R * 0.75), subdivisions=2), DARK)
    for s in (-1, 1):
        p = tip - d * 0.05 + side * s * R * 0.35 + up * R * 0.35
        mb.add(nh.ellipsoid(p, (R * 0.35, R * 0.35, R * 0.35), subdivisions=1), PLATE)
    # copulatory bursa: a fan of fleshy rays webbed into a bell at the tail
    c, d, side, up = fr(1.0)
    base = c - d * 0.02
    rays = []
    for k in range(9):
        a = math.radians(-80 + k * 20)
        o = (side * math.sin(a) + up * math.cos(a) * 0.55 - up * 0.15)
        rays.append(base + d * 0.09 + o * 0.08)
        mb.add(nh.tube([base, base + d * 0.045 + o * 0.04, base + d * 0.09 + o * 0.08],
                       [R * 0.35, R * 0.28, R * 0.15], sides=5), BURSA)
    mb.add(nh.tube([base, base + d * 0.03, base + d * 0.06 - up * 0.01],
                   [R * 0.7, R * 1.05, R * 1.45], sides=14, cap_start=True, cap_end=False), BURSA)
    return ec.centre(mb.to_object("Hookworm", roughness=0.35))


if __name__ == "__main__":
    nh.run(build, "Hookworm", background=(0.20, 0.10, 0.10), views=((90, 10), (35, 30)))
