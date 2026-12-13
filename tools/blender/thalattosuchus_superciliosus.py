"""
Procedural Thalattosuchus superciliosus (long known as Metriorhynchus superciliosus; Middle-Late Jurassic metriorhynchid, Europe) for map colonies.

A fully marine relative of crocodiles about 3 m long, which had lost the bony armour of
its land cousins: smooth, streamlined body, a long, narrow snout full of conical teeth
for catching fish and cephalopods, small paddle-like forelimbs, larger hind paddles, and a
downturned tail tip carrying a shark-like fluke with the larger lobe below. Grey-green
back with a pale belly. Built with nh_jur_marine. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/thalattosuchus_superciliosus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Thalattosuchus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_marine as mr  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import math  # noqa: E402
from mathutils import Vector  # noqa: E402

PAINT = kit.paint(back=(0.26, 0.31, 0.27), flank=(0.44, 0.48, 0.42), belly=(0.86, 0.85, 0.78))
FIN = (0.28, 0.32, 0.28)


def bez(p0, c, p1, n=14):
    p0, c, p1 = Vector(p0), Vector(c), Vector(p1)
    return [p0 * (1 - t) ** 2 + c * (2 * t * (1 - t)) + p1 * t * t for t in [k / (n - 1) for k in range(n)]]


def foil(lead, trail, th, hint):
    # aerofoil sheet: thick rounded leading edge thinning to the trailing edge, narrow rounded tip
    return cc.membrane(lead, trail, nv=7, thickness=th, normal_hint=Vector(hint))


def paddle(root, length, chord, sweep, droop, sx, th):
    # leaf-shaped paddle: convex leading edge, gently convex trailing edge, rounded tip
    sw, dr = math.radians(sweep), math.radians(droop)
    r = Vector((sx * root[0], root[1], root[2]))
    s = Vector((sx * math.cos(dr) * math.cos(sw), math.sin(sw) * math.cos(dr), -math.sin(dr)))
    c = Vector((0, 1, 0))
    tip = r + s * length
    lead = bez(r - c * chord * 0.45, r + s * length * 0.55 - c * chord * 0.62, tip)
    trail = bez(r + c * chord * 0.55, r + s * length * 0.6 + c * chord * 0.6, tip + c * chord * 0.1)
    return foil(lead, trail, th, (0, 0, 1))


FLIPPERS = [((0.1, -0.22, -0.06), 0.19, 0.11, 32, 18), ((0.08, 0.3, -0.05), 0.3, 0.15, 40, 18)]


def extras(spine):
    fused = [(nh.ellipsoid((sx * x * 0.8, y + ch * 0.05, z), (ch * 0.35, ch * 0.45, ch * 0.18), subdivisions=2), (0.5,) * 3)
             for (x, y, z), ln, ch, sw, dr in FLIPPERS for sx in (1, -1)]
    crisp = [(paddle(root, ln, ch, sw, dr, sx, 0.02), FIN) for root, ln, ch, sw, dr in FLIPPERS for sx in (1, -1)]
    # hypocercal tail fin: the vertebrae turn down into the larger lower lobe; a fleshy upper lobe
    crisp.append((foil(bez((0, 0.8, -0.06), (0, 0.9, -0.15), (0, 1.0, -0.27)),
                       bez((0, 0.92, -0.03), (0, 0.99, -0.12), (0, 1.018, -0.262)), 0.022, (1, 0, 0)), FIN))
    crisp.append((foil(bez((0, 0.8, 0.0), (0, 0.93, 0.08), (0, 1.04, 0.17)),
                       bez((0, 0.95, -0.1), (0, 0.98, 0.04), (0, 1.052, 0.16)), 0.02, (1, 0, 0)), FIN))
    return fused, crisp

SPEC = mr.Spec(
    name="Thalattosuchus",
    rows=[(0, 1.0, -0.2, 0, 0), (0, 0.95, -0.13, 0.01, 0.014), (0, 0.88, -0.055, 0.02, 0.028), (0, 0.78, -0.015, 0.032, 0.042), (0, 0.55, 0.0, 0.06, 0.07),
          (0, 0.3, 0.0, 0.1, 0.1), (0, 0.05, 0.0, 0.13, 0.12), (0, -0.2, 0.0, 0.12, 0.11), (0, -0.38, 0.01, 0.08, 0.075),
          (0, -0.5, 0.02, 0.07, 0.06), (0, -0.6, 0.02, 0.055, 0.045), (0, -0.7, 0.01, 0.03, 0.03),
          (0, -0.85, 0.0, 0.02, 0.02), (0, -0.98, -0.005, 0.014, 0.014), (0, -1.02, -0.006, 0, 0)],
    paint=PAINT,
    extras=extras,
    teeth=[(-0.68, -0.97, 12, 0.015, 0.0, None, 0.011)],
    eye=(0.045, -0.58, 0.05), eye_r=0.013,
    jaw_line=(-0.6, -1.0, -0.004, 0.03),
)

if __name__ == "__main__":
    nh.run(lambda: mr.build(SPEC), "Thalattosuchus", **mr.PREVIEW)
