"""
Procedural Mawsonia gigas (Early Cretaceous coelacanth, Brazil and North Africa).

A giant coelacanth about 4 metres long: a deep, heavy body covered in thick, rough, bony
scales, a big, broad head with a wide mouth and large eyes, paired lobed fins (fleshy,
scaly stalks fringed with rays) carried like limbs, a lobed second dorsal and anal fin,
a spiny first dorsal fin and the coelacanth's three-lobed tail with a small middle tuft.
Dark blue-grey with irregular pale spots like the living coelacanth (colours conjectural).
Swim style: faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/mawsonia_gigas.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Mawsonia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_cre_marine as mr  # noqa: E402

BACK = (0.13, 0.17, 0.24)
FLANK = (0.22, 0.27, 0.36)
BELLY = (0.42, 0.46, 0.52)
SPOT = (0.82, 0.84, 0.82)
FIN = (0.18, 0.22, 0.30)
LOBE = (0.24, 0.29, 0.38)


def paint_extra(co, n, c):
    m = noise.noise(Vector(co) * 22.0)
    return nh.lerp(c, SPOT, 0.8 * nh.smoothstep(0.32, 0.42, m) * nh.smoothstep(-0.5, 0.0, n.z))


def lobe_fin(mb, s, root, d, length, chord, color):
    """A fleshy scaly stalk with a rounded fan of fin rays at its end (a coelacanth lobe fin):
    the rays spread from the stalk tip into a leaf-shaped paddle, not a triangle."""
    root, d = Vector(root), Vector(d).normalized()
    end = root + d * length * 0.5
    mb.add(nh.tube([root, root + d * length * 0.3, end + d * length * 0.08],
                   [chord * 0.45, chord * 0.38, chord * 0.22], sides=10), LOBE)
    if abs(d.x) < 0.1:
        # median fin (second dorsal, anal): the fan spreads in the body's mid-plane
        side = d.cross(Vector((1, 0, 0))).normalized()
        if side.y < 0:
            side = -side   # +side = toward the tail
    else:
        side = d.cross(Vector((0, 0, 1)))
        if side.length < 1e-3:
            side = Vector((1, 0, 0))
        side.normalize()
        side = (side + Vector((0, 0.35, 0)) * (1 if side.y >= 0 else -1)).normalized()
    # the ray fan starts low on the lobe and fans out mostly backward (swept, leaf-like)
    fb = root + d * length * 0.18
    n = 11
    base = cc.polyline([fb - side * chord * 0.25, fb + side * chord * 0.40], n)
    arc = []
    for i in range(n):
        t = i / (n - 1)
        th = math.radians(-35 + 125 * t)
        r = length * (0.78 - 0.30 * t ** 1.5) * (1.0 - 0.25 * (2 * t - 0.6) ** 2)
        arc.append(fb + (d * math.cos(th) + side * math.sin(th) * 0.8) * r)
    mb.add(cc.membrane(base, arc, nv=5, thickness=0.01, normal_hint=d.cross(side).normalized()), color)


def make():
    axis = [(0.80, 0.0, 0.0, 0.0), (0.74, 0.0, 0.02, 0.035), (0.60, 0.0, 0.05, 0.08),
            (0.35, 0.0, 0.10, 0.17), (0.05, 0.0, 0.13, 0.22), (-0.25, 0.0, 0.13, 0.21),
            (-0.45, -0.005, 0.12, 0.175), (-0.64, -0.02, 0.105, 0.14), (-0.76, -0.03, 0.075, 0.09),
            (-0.83, -0.035, 0.0, 0.0)]
    jaw = [(-0.45, -0.14, 0.10, 0.032), (-0.64, -0.11, 0.085, 0.027), (-0.78, -0.075, 0.045, 0.02),
           (-0.835, -0.06, 0.0, 0.0)]
    s = tp.Spec(name="Mawsonia", axis=axis, paint=mr.fish_paint(BACK, FLANK, BELLY, extra=paint_extra, mottle=0.1),
                power=2.0, jaw=jaw, hinge=(-0.45, -0.10), jaw_open=8, pivot="centre",
                eye=(0.095, -0.63, 0.045, 0.032), eye_col=(0.45, 0.55, 0.45), voxel=0.01, max_tris=11000,
                disp=cc.scales_disp(0.004, 22.0))

    def crisp(mb, s):
        # diphycercal three-lobed tail: broad rounded upper and lower lobes with long bases
        # along the back and belly (a spade-shaped paddle), plus the small middle tuft
        for sz in (1, -1):
            n = 12
            base, tip = [], []
            for i in range(n):
                t = i / (n - 1)
                yb = 0.50 + 0.30 * t
                base.append((0, yb, sz * (0.085 - 0.065 * t)))
                # outer edge: a backward-skewed rounded arc (rays lengthen to a peak ~60 % back)
                yt = 0.52 + 0.38 * t ** 0.9
                h = 0.08 + 0.19 * math.sin(math.pi * min(1.0, t ** 0.75)) ** 0.8
                tip.append((0, yt, sz * (0.085 - 0.065 * t + h)))
            mr.fin(mb, base, tip, FIN)
        mr.fin(mb, [(0, 0.79, 0.03), (0, 0.79, -0.03)], [(0, 0.93, 0.045), (0, 0.93, -0.045)], FIN)
        # first dorsal: a fan of stout spines, rounded
        mr.fin(mb, [(0, -0.12, 0.21), (0, -0.04, 0.215), (0, 0.04, 0.215), (0, 0.09, 0.21)],
               [(0, -0.09, 0.34), (0, -0.03, 0.385), (0, 0.06, 0.33), (0, 0.11, 0.24)], FIN)
        # lobed second dorsal and anal fins
        lobe_fin(mb, s, (0, 0.30, 0.15), (0, 1.0, 0.85), 0.24, 0.12, FIN)
        lobe_fin(mb, s, (0, 0.30, -0.15), (0, 1.0, -0.85), 0.24, 0.12, FIN)
        for sx in (1, -1):
            lobe_fin(mb, s, (sx * 0.10, -0.32, -0.10), (sx * 0.6, 0.8, -0.45), 0.28, 0.12, FIN)   # pectoral
            lobe_fin(mb, s, (sx * 0.08, 0.08, -0.18), (sx * 0.45, 0.8, -0.7), 0.22, 0.11, FIN)    # pelvic
    s.crisp = crisp
    return s


if __name__ == "__main__":
    mr.run(make, "Mawsonia")
