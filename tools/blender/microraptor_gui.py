"""
Procedural Microraptor gui (Early Cretaceous dromaeosaurid, Jiufotang Formation, China), gliding.

A crow-sized 'four-winged' dinosaur: long flight feathers on the arms and also on the legs,
which it held out to the sides as a second pair of wings, and a long tail ending in a
diamond-shaped feather fan. Melanosomes show the plumage was glossy iridescent black like a
crow's. Small toothed head, sickle claw on each foot.
Pivot at the body centre, faces -Y, wings spread.

Usage:
  blender --background --python tools/blender/microraptor_gui.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Microraptor.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_flier as fl  # noqa: E402

BLACK = (0.05, 0.05, 0.07)
SHEEN = (0.10, 0.14, 0.24)


def gloss(co, n):
    c = nh.lerp(BLACK, SHEEN, max(0.0, n.z) * 0.8 * (0.5 + 0.5 * math.sin(co.x * 9.0 + co.y * 7.0)))
    return cc.mottle(c, co, 0.15, 8.0)


def feather_col(co, n):
    c = gloss(co, n)
    # faint quill lines along the span
    k = 0.5 + 0.5 * math.sin(abs(co.x) * 70.0)
    return tuple(v * (0.85 + 0.25 * k) for v in c)


def make():
    axis = [(0.80, 0.0, 0.0, 0.0), (0.70, 0.0, 0.008, 0.008), (0.45, 0.0, 0.015, 0.014),
            (0.20, 0.0, 0.03, 0.028), (0.08, 0.0, 0.06, 0.06), (-0.06, 0.0, 0.07, 0.07),
            (-0.17, 0.01, 0.055, 0.06), (-0.24, 0.04, 0.03, 0.03), (-0.30, 0.06, 0.03, 0.03),
            (-0.35, 0.07, 0.036, 0.040), (-0.42, 0.064, 0.028, 0.033), (-0.48, 0.057, 0.019, 0.024),
            (-0.52, 0.052, 0.010, 0.014), (-0.54, 0.05, 0.0, 0.0)]
    f = fl.Flier(name="Microraptor", axis=axis, paint=gloss, eye=(0.025, -0.38, 0.08, 0.009),
                 eye_col=(0.75, 0.55, 0.15), disp=cc.fuzz_disp(0.003, 60.0), voxel=0.008)
    # arms spread
    f.tubes.append(([(0.03, -0.12, 0.01), (0.22, -0.08, 0.03), (0.42, -0.14, 0.04), (0.55, -0.16, 0.04)],
                    [0.025, 0.018, 0.012, 0.006], True))
    # legs held out back and to the side
    f.tubes.append(([(0.04, 0.08, -0.02), (0.14, 0.13, -0.04), (0.26, 0.18, -0.05), (0.34, 0.22, -0.05)],
                    [0.03, 0.018, 0.01, 0.006], True))
    def vane(mb, root, tip, w, hint, col=None):
        """one flight feather: a narrow leaf-shaped vane along its rachis (not a slab)"""
        root, tip = Vector(root), Vector(tip)
        ax = tip - root
        side = ax.cross(hint).normalized()
        pairs = []
        for i in range(6):
            t = i / 5
            c = root + ax * t + hint * (-0.04 * ax.length * math.sin(math.pi * t))  # slight camber
            hw = w * (0.55 + 0.45 * math.sin(math.pi * min(1.0, 0.2 + 0.85 * t))) * (1 - 0.65 * t ** 3)
            pairs.append((c - side * hw * 0.35, c + side * hw))
        mb.add(cc.ribbon(pairs, 0.004, normal_hint=hint), col or feather_col)

    def fan(mb, pts, dirs, lens, hint, rag=0.93):
        """ragged fan of overlapping feathers trailing from a limb (wing or leg)"""
        pairs = []
        for i, (p, d, k) in enumerate(zip(pts, dirs, lens)):
            k *= 1.0 if i % 2 == 0 else rag
            pairs.append((p, p + d.normalized() * k + hint * (-0.06 * k)))
        mb.add(cc.ribbon(pairs, 0.006, normal_hint=hint), feather_col)

    up = Vector((0, 0, 1))

    def crisp(mb, f):
        for sx in (1, -1):
            # forewing: coverts + secondaries along the arm, longest at the wrist (10-20 cm)
            arm = cc.polyline([(sx * 0.03, -0.12, 0.012), (sx * 0.22, -0.085, 0.03), (sx * 0.42, -0.14, 0.04),
                               (sx * 0.55, -0.16, 0.04)], 34)
            dirs, lens = [], []
            for i, p in enumerate(arm):
                t = i / (len(arm) - 1)
                dirs.append(Vector((sx * (0.05 + 1.3 * max(0.0, t - 0.55) ** 1.2), 1.0, 0.0)))
                lens.append(0.17 + 0.10 * math.sin(math.pi * min(1.0, t * 0.9)) ** 0.8)
            fan(mb, arm, dirs, lens, up)
            # primaries: separate long feathers fanning from the hand, slotted tips
            for j in range(7):
                u = j / 6
                root = Vector((sx * (0.40 + 0.15 * u), -0.135 - 0.025 * u, 0.04))
                d = Vector((sx * (0.35 + 1.4 * u), 1.0 - 0.75 * u, 0.0)).normalized()
                L = 0.30 - 0.05 * u ** 2
                vane(mb, root, root + d * L, 0.028 - 0.006 * u, up)
            # hindwing: long feathers on the tibia and metatarsus (11-15 cm), legs held out and back
            leg = cc.polyline([(sx * 0.06, 0.09, -0.02), (sx * 0.14, 0.13, -0.04), (sx * 0.26, 0.18, -0.05),
                               (sx * 0.34, 0.22, -0.05)], 22)
            dirs, lens = [], []
            for i, p in enumerate(leg):
                t = i / (len(leg) - 1)
                dirs.append(Vector((sx * (0.05 + 0.35 * t), 1.0, 0.0)))
                lens.append(0.09 + 0.12 * t)
            fan(mb, leg, dirs, lens, up)
            for j in range(4):
                u = j / 3
                root = Vector((sx * (0.25 + 0.09 * u), 0.175 + 0.045 * u, -0.05))
                d = Vector((sx * (0.12 + 0.5 * u), 1.0, 0.0)).normalized()
                vane(mb, root, root + d * (0.25 - 0.03 * u), 0.026, up)
            # tail frond: diamond fan over the distal half of the tail
            pairs = []
            for i in range(26):
                t = i / 25
                y = 0.40 + 0.40 * t
                w = 0.10 * math.sin(math.pi * min(1.0, 0.06 + 1.0 * t ** 1.25)) ** 0.8 + 0.006
                w *= 1.0 if i % 2 == 0 else 0.93
                pairs.append(((sx * 0.006, y, 0.0), (sx * w, y + w * 0.9, -0.004)))
            mb.add(cc.ribbon(pairs, 0.005, normal_hint=up), feather_col)
        # pair of long, narrow central tail feathers
        for sx in (1, -1):
            vane(mb, (sx * 0.008, 0.70, 0.0), (sx * 0.03, 0.96, -0.004), 0.016, up)
        for sx in (1, -1):
            for k in range(3):
                base = Vector((sx * 0.55, -0.16 + 0.01 * k, 0.04))
                mb.add(cc.cone(base, base + Vector((sx * 0.02, -0.025, -0.01)), 0.004, sides=4), cc.CLAW)
    f.crisp = crisp
    return f


if __name__ == "__main__":
    fl.run(make, "Microraptor")
