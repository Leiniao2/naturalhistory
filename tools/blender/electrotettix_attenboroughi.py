"""
Procedural Electrotettix attenboroughi (Early Miocene Dominican amber, about 18 million years old;
a pygmy grasshopper) for map colonies (Ground style, mapLegs 3, Hop gait).

A small, squat pygmy grasshopper: a boxy head with big eyes and short antennae, the typical
pygmy-grasshopper pronotum drawn out into a long, keeled shield over the back, small leathery
forewings showing at the sides (with vestigial hind wings, a trait lost in its living
relatives), short front and middle legs and big, thick-thighed jumping hind legs. Mottled
earthy brown. Faces -Y, pivot on the ground.

Output: Assets/Resources/Models/Species/Electrotettix.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_insects_fossil_kit as k  # noqa: E402

BODY = (0.40, 0.30, 0.18)
PRON = (0.48, 0.36, 0.22)
DARK = (0.18, 0.12, 0.07)
LEG = (0.46, 0.35, 0.22)
TEG = (0.34, 0.24, 0.14)


def mottle(base, amt=0.55):
    def fn(co, n):
        m = 0.5 + 0.5 * noise.noise(Vector((co.x * 25, co.y * 25, co.z * 25)))
        c = nh.lerp(base, DARK, amt * m)
        return nh.lerp(c, (0.9, 0.85, 0.75), max(0.0, n.dot(k.LIGHT)) ** 10 * 0.3)
    return fn


def build():
    B = 0.10
    y0, y1 = -0.551, 0.49
    w = k.Walker(B, y0, y1, LEG, DARK)
    zc = B + 0.06
    parts = [
        (nh.ellipsoid((0, -0.36, zc + 0.02), (0.065, 0.06, 0.075), 3), mottle(BODY)),          # boxy head
        (nh.uv_ellipsoid((0, -0.20, zc), (0.075, 0.12, 0.065), 12, 8), BODY),                  # thorax
    ] + k.abdomen(-0.08, 0.30, 0.075, 0.03, z=zc - 0.005, n=6, flat=0.85, cols=(BODY, DARK))
    k.segs(w.mb, parts, voxel=0.007, max_tris=3000)
    for s in (-1, 1):
        w.mb.add(nh.ellipsoid((s * 0.055, -0.38, zc + 0.05), (0.025, 0.028, 0.032), 2), k.shade((0.12, 0.09, 0.05), 0.6, 6))
        k.antenna(w.mb, (s * 0.02, -0.42, zc + 0.06), (s * 0.25, -1.0, 0.3), 0.14, 0.006, DARK, curl=0.1, beads=True)
        teg = [(s * 0.06, -0.15, zc + 0.03), (s * 0.085, -0.13, zc + 0.02), (s * 0.085, -0.05, zc + 0.0),
               (s * 0.065, -0.04, zc + 0.01)]
        w.mb.add(nh.flat_panel(teg if s > 0 else list(reversed(teg)), thickness=0.008), mottle(TEG))
    # the long pronotal shield: a keeled roof from behind the head to past the abdomen tip
    pron = nh.uv_ellipsoid((0, 0.06, zc + 0.045), (0.085, 0.42, 0.04), 16, 10,
                           deform=lambda n: 1.0 + 0.25 * max(0.0, n.z) * (1 - abs(n.x)) ** 4)
    for v in pron.verts:
        t = max(0.0, (v.co.y - 0.06) / 0.42)
        v.co.x *= 1.0 - 0.75 * t ** 1.5           # narrows to a point behind
        v.co.z -= 0.035 * t ** 2
    w.mb.add(pron, mottle(PRON, 0.4))
    k.tube_col(w.mb, [(0, -0.25, zc + 0.072), (0, -0.10, zc + 0.092), (0, 0.15, zc + 0.088), (0, 0.45, zc + 0.045)], [0.007, 0.008, 0.007, 0.002],
               DARK, sides=4)   # median keel
    w.leg(0, 0.04, -0.26, 0.09, 0.80, 0.03, 0.12, 0.60, r=0.010, tarsus=0.05)
    w.leg(1, 0.05, -0.16, 0.12, 0.40, 0.03, 0.16, 0.30, r=0.010, tarsus=0.05)
    # jumping hind legs: a thick femur angled up and back (above the hips), tibia folded down under it
    for s in (-1, 1):
        cox = Vector((s * 0.085, -0.08, zc - 0.02))
        knee = Vector((s * 0.14, w.third(2, 0.65), zc + 0.03))
        foot = Vector((s * 0.15, w.third(2, 0.20), 0.006))
        w.mb.add(nh.tube([cox, cox.lerp(knee, 0.35) + Vector((0, 0, 0.02)), knee], [0.022, 0.035, 0.012], sides=8,
                         scale_xy=(0.6, 1.0)), mottle(LEG))
        w.mb.add(nh.tube([knee, foot], [0.010, 0.007], sides=5), mottle(LEG))
        for j in range(3):
            p = knee.lerp(foot, 0.3 + 0.2 * j)
            k.tube_col(w.mb, [p, p + Vector((s * 0.01, 0.01, 0))], [0.004, 0.0], DARK, sides=3)
        k.tube_col(w.mb, [foot, foot + Vector((0, -0.04, -0.006))], [0.006, 0.003], DARK, sides=4)
    return w.finish("Electrotettix")


if __name__ == "__main__":
    nh.run(build, "Electrotettix", background=(0.36, 0.26, 0.10), views=((35, 30), (0, 80), (-90, 8)))
