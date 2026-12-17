"""
Procedural Scarabaeides deperditus (Late Jurassic Solnhofen limestone of Bavaria; a giant water
bug, formerly Mesobelostomum) for map colonies (Swim style).

A broad, flat, oval water bug up to 5 cm long: a small head with big eyes and a short
piercing beak, a wide trapezoid pronotum, a large triangular scutellum wedged between the
leathery forewings (whose tips are membranous and overlap), stout grasping forelegs held
forward, and two pairs of flattened, fringed swimming legs swept out to the sides.
Mottled olive-brown. Faces -Y, pivot at the body centre (swimmer).

Output: Assets/Resources/Models/Species/Scarabaeides.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_insects_fossil_kit as k  # noqa: E402

BODY = (0.36, 0.30, 0.18)
DARK = (0.16, 0.12, 0.07)
PRON = (0.52, 0.44, 0.27)
SCUT = (0.24, 0.18, 0.10)
MEMB = (0.60, 0.56, 0.44)
LEG = (0.40, 0.32, 0.18)
HAIR = (0.62, 0.55, 0.40)


def mottle(base):
    def fn(co, n):
        m = 0.5 + 0.5 * noise.noise(Vector((co.x * 18, co.y * 18, 0.4)))
        c = nh.lerp(base, DARK, 0.22 * m)
        h = max(0.0, n.dot(k.LIGHT)) ** 10
        return nh.lerp(c, (0.9, 0.88, 0.8), h * 0.3)
    return fn


def build():
    mb = nh.MeshBuilder()
    # the flat oval body: one squashed ellipsoid, slightly pointed behind
    body = nh.ellipsoid((0, 0.05, 0.0), (0.30, 0.48, 0.085), 5,
                        deform=lambda n: 1.0 - 0.10 * max(0.0, n.y) ** 2)

    def plates(co, n):
        x, y = abs(co.x), co.y
        if co.z < 0.0:
            c = LEG                                             # underside
        elif y < -0.22 and x < 0.13 + (y + 0.42) * -0.7 + 0.28:
            c = PRON                                            # pronotum
        elif y < 0.06 and x < 0.17 * (0.06 - y) / 0.28:
            c = SCUT                                            # scutellum
        elif y > 0.22 + x * 0.25:
            c = MEMB                                            # membranous wing tips
        else:
            c = BODY
        # dark seams: the pronotum's hind edge, the scutellum's sides, the membrane line, the midline
        if co.z > 0.0 and ((abs(y + 0.22) < 0.025) or (y < 0.06 and y > -0.22 and abs(x - 0.17 * (0.06 - y) / 0.28) < 0.025)
                           or abs(y - (0.22 + x * 0.25)) < 0.022 or (y > 0.06 and x < 0.015)):
            c = DARK
        return mottle(c)(co, n)
    mb.add(body, plates)
    # head with eyes and beak
    # small, flat triangular head tapering forward, its back as wide as the pronotum's front
    mb.add(nh.ellipsoid((0, -0.445, 0.012), (0.11, 0.085, 0.035), 4,
                        deform=lambda n: 1.0 - 0.45 * max(0.0, -n.y) * abs(n.x)), mottle(PRON))
    for s in (-1, 1):
        # big dark compound eyes set into the head's rear corners, flush with its surface (no beads)
        mb.add(nh.ellipsoid((s * 0.083, -0.43, 0.018), (0.034, 0.05, 0.026), 3,
                            rotation=__import__("mathutils").Matrix.Rotation(math.radians(-25 * s), 3, "Z")),
               k.shade((0.10, 0.08, 0.05), 0.6, 6))
    k.tube_col(mb, [(0, -0.51, -0.01), (0, -0.56, -0.04), (0, -0.55, -0.07)], [0.016, 0.012, 0.0], DARK)
    for s in (-1, 1):
        # raptorial forelegs: thick femur forward, tibia folded back like a jack-knife
        k.tube_col(mb, [(s * 0.12, -0.33, -0.03), (s * 0.24, -0.50, -0.02), (s * 0.28, -0.64, -0.02)],
                   [0.035, 0.04, 0.025], k.shade(LEG), sides=7)
        k.tube_col(mb, [(s * 0.28, -0.64, -0.02), (s * 0.18, -0.68, -0.02), (s * 0.09, -0.64, -0.025)],
                   [0.02, 0.016, 0.004], k.shade(DARK), sides=6)
        # swimming legs: flattened, swept out and back, fringed with hairs
        for hy, ang, L, wdt in ((-0.08, 35, 0.38, 0.030), (0.10, 60, 0.50, 0.040)):
            a = math.radians(ang)
            root = Vector((s * 0.24, hy, -0.02))
            knee = root + Vector((s * math.cos(a) * 0.45, math.sin(a) * 0.45, 0)) * L
            tip = knee + Vector((s * math.cos(a + 0.5) * 0.55, math.sin(a + 0.5) * 0.55, 0)) * L
            mb.add(nh.tube([root, knee, tip], [wdt, wdt * 0.9, wdt * 0.3], sides=8, scale_xy=(1.0, 0.35)),
                   k.shade(LEG))
            seg = tip - knee
            side = Vector((-seg.y, seg.x, 0)).normalized() * (1 if s > 0 else -1)
            for j in range(7):
                p = knee.lerp(tip, 0.1 + 0.12 * j)
                for sd in (1, -1):
                    k.tube_col(mb, [p, p + side * sd * 0.05 + seg.normalized() * 0.02], [0.006, 0.0], HAIR, sides=3)
    return k.finish_flier(mb, "Scarabaeides")


if __name__ == "__main__":
    nh.run(build, "Scarabaeides", background=(0.10, 0.22, 0.24), views=((35, 30), (0, 80), (-90, 8)))
