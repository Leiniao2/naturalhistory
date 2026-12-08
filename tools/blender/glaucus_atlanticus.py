"""
Procedural Glaucus atlanticus (blue sea dragon, blue glaucus; a pelagic nudibranch of warm
oceans, about 3 cm long) for the map (Float style).

A small, flattened, tapering sea slug that floats upside down at the surface, buoyed by a
swallowed air bubble: its upturned belly is bright blue (with a dark-blue band down the middle
and white edges), the back facing the deep silvery grey; both colours camouflage it. Along each
side four stubby arms end in fans of finger-like cerata, blue with dark tips, where it stores
the stinging cells of the man o' war and other siphonophores it eats. Small rhinophores at the
head, a long pointed tail. Shown belly up, as it floats. Faces -Y, pivot at the waterline.

Usage:
  blender --background --python tools/blender/glaucus_atlanticus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GlaucusAtlanticus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402

BLUE = (0.10, 0.35, 0.85)
DEEP = (0.03, 0.10, 0.40)
PALE = (0.75, 0.85, 0.95)
SILVER = (0.60, 0.65, 0.72)
TIP = (0.05, 0.10, 0.35)

# arms: (y along the body, arm length, number of cerata, ceras length)
ARMS = ((-0.32, 0.20, 9, 0.17), (-0.05, 0.13, 7, 0.13), (0.15, 0.09, 5, 0.10), (0.32, 0.05, 3, 0.07))


def body_col(co, n):
    if n.z < -0.3:
        return SILVER
    c = BLUE
    if abs(co.x) < 0.03:
        c = DEEP
    elif abs(co.x) > 0.075:
        c = nh.lerp(BLUE, PALE, nh.smoothstep(0.075, 0.10, abs(co.x)))
    return c


def build():
    mb = nh.MeshBuilder()
    pts = [(0, -0.52, 0.04), (0, -0.46, 0.05), (0, -0.30, 0.05), (0, -0.05, 0.05), (0, 0.20, 0.045),
           (0, 0.45, 0.035), (0, 0.70, 0.025), (0, 0.85, 0.02)]
    radii = [0.04, 0.08, 0.105, 0.11, 0.095, 0.065, 0.03, 0.0]
    mb.add(nh.tube(pts, radii, sides=16, scale_xy=(1.0, 0.45)), body_col)
    # rhinophores and oral tentacles at the head
    for sx in (-1, 1):
        b = Vector((sx * 0.03, -0.48, 0.06))
        mb.add(nh.tube([tuple(b), tuple(b + Vector((sx * 0.03, -0.07, 0.02)))], [0.012, 0.0], sides=6), BLUE)
    # arms with fans of cerata
    for y, arm, n_c, cl in ARMS:
        for sx in (-1, 1):
            base = Vector((sx * 0.08, y, 0.05))
            end = base + Vector((sx * arm, 0.03, 0.0))
            mb.add(nh.tube([tuple(base), tuple(end)], [0.03, 0.022], sides=8, scale_xy=(1.0, 0.6)), BLUE)
            for k in range(n_c):
                a = math.radians(-70 + 140 * k / max(1, n_c - 1))
                d = Vector((sx * math.cos(a), math.sin(a), 0.0))
                tip = end + d * cl + Vector((0, 0, 0.015 * math.cos(a)))

                def ceras(co, n, e=end, c=cl):
                    t = (Vector(co) - e).length / c
                    return nh.lerp(BLUE, TIP, nh.smoothstep(0.6, 0.95, t))
                mb.add(nh.tube([tuple(end), tuple(end + d * cl * 0.5), tuple(tip)], [0.011, 0.009, 0.0], sides=6),
                       ceras)
    obj = mb.to_object("GlaucusAtlanticus", roughness=0.3)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "GlaucusAtlanticus", ground=(0.02, 0.08, 0.16), background=(0.03, 0.10, 0.18),
           views=((35, 40), (-90, 10), (0, 85)))
