"""
Procedural low-poly Sanctacaris uniformis (Burgess Shale stem chelicerate).

A broad, almost circular head shield with a pair of small eyes at the front;
under its front edge five pairs of stout, spiny grasping limbs reach forward
and up in a basket (the raptorial head limbs of an early chelicerate). Behind
the shield a segmented trunk of eleven tergites narrows to a broad, rounded
paddle-like telson. Short walking legs show beneath the shield. Sandy brown
with darker segment edges and reddish spines.
Faces -Y, pivot at the body centre (Swim, a bottom-hunting predator).

Usage:
  blender --background --python tools/blender/sanctacaris_uniformis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Sanctacaris.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

SHELL = (0.58, 0.46, 0.30)
SHELL_DARK = (0.36, 0.27, 0.17)
SHELL_LIGHT = (0.70, 0.58, 0.40)
LIMB = (0.64, 0.44, 0.28)
SPINE = (0.52, 0.24, 0.14)
TELSON = (0.56, 0.42, 0.26)
EYE = (0.05, 0.04, 0.04)
GILL = (0.78, 0.62, 0.36)


# Dorsal outline after the ROM fossil (Commons SanctacarisUncata-ROM) and Briggs & Collins
# 1988: head shield ~1/3 of the length and barely wider than the trunk, 11 broad trunk
# tergites narrowing slowly, then a broad flat paddle telson; total width/length ~0.45.
HEAD0, HEAD1 = -0.50, -0.17
T0, T1, NT = -0.19, 0.30, 11


def build():
    mb = nh.MeshBuilder()
    # head shield: rounded front, deep drooping sides (a cap over the limb basket)
    hw, hl = 0.205, (HEAD1 - HEAD0) / 2 + 0.02
    yc = (HEAD0 + HEAD1) / 2
    arc = lambda y: -0.10 * y * y                       # gently arched back (restorations)
    mb.add(ec.plate(yc, hw, hl, 0.125, z=arc(yc) - 0.005, segments=28, rings=14, edge_droop=0.9),
           lambda co, n: nh.lerp(SHELL_LIGHT, SHELL_DARK, nh.smoothstep(0.7, 1.0, math.hypot(co.x / hw, (co.y - yc) / hl))))
    seg = (T1 - T0) / NT
    # trunk: one continuous oval-section tube, pinched at each of the 11 tergite joints
    wfn = lambda t: 0.205 - 0.09 * t ** 1.3
    mb.add(ec.segmented_trunk(T0 - 0.03, T1 + 0.01, NT, lambda t: wfn(t), z_fn=lambda y: arc(y) - 0.035,
                              flat=0.6, sides=22, pinch=0.88, tip=0.07),
           lambda co, n: nh.lerp(nh.lerp(SHELL, SHELL_LIGHT, nh.smoothstep(0.5, 1.0, n.z)), SHELL_DARK,
                                 0.6 * (1 - nh.smoothstep(0.0, 0.25, min(((co.y - T0) / seg) % 1.0, 1 - ((co.y - T0) / seg) % 1.0)))))
    for i in range(NT):
        t = i / (NT - 1)
        y = T0 + (i + 0.5) * seg
        w = 0.205 - 0.09 * t ** 1.3
        h = 0.09 - 0.03 * t
        # short backswept pleural tips
        for s in (-1, 1):
            p = Vector((s * w * 0.88, y + 0.012, arc(y) - 0.05))
            mb.add(ec.spike(p - Vector((s * 0.02, 0, 0)), p + Vector((s * 0.035, 0.035, -0.015)), r=0.016, sides=4), SHELL_DARK, smooth=False)
            # gill-bearing exopod flaps peeping out below the pleurae (first ten segments)
            if i < 10:
                f = ec.paddle(0.085 - 0.03 * t, 0.02, n=8, taper=0.6, thickness=0.004)
                nh.transform(f, Matrix.Rotation(math.radians(90 - s * 20), 4, "Y"))
                nh.transform(f, Matrix.Rotation(math.radians(-25), 4, "X"))
                nh.transform(f, Matrix.Translation((s * w * 0.6, y, arc(y) - 0.06)))
                mb.add(f, GILL)
    # broad flat paddle telson, a little wider at its fringed rear edge
    tel = []
    for k in range(17):
        a = k / 16
        y = T1 - 0.01 + 0.20 * a
        tel.append(((0.07 + 0.08 * math.sin(a * 2.2)) * (math.sqrt(max(0.0, 1 - ((a - 0.55) / 0.45) ** 2)) if a > 0.55 else 1.0), y))
    pts = [(x, y, 0.0) for x, y in tel] + [(-x, y, 0.0) for x, y in reversed(tel)]
    pan = nh.flat_panel(pts, thickness=0.026)
    nh.transform(pan, Matrix.Translation((0, 0, arc(T1) - 0.03)))
    mb.add(pan, TELSON)
    for k in range(9):
        x = -0.09 + k * 0.0225
        p = Vector((x, T1 + 0.17 + 0.02 * (1 - (x / 0.11) ** 2), arc(T1) - 0.03))
        mb.add(ec.spike(p, p + Vector((x * 0.15, 0.03, 0)), r=0.005, sides=3), SHELL_DARK, smooth=False)

    # five pairs of spiny grasping head limbs (endopods) curling forward and up in a basket
    # under the front of the shield, each with a slender whip-like exopod
    for i in range(5):
        for s in (-1, 1):
            base = Vector((s * (0.03 + 0.02 * i), -0.36 + 0.035 * i, -0.08))
            reach = 0.21 + 0.025 * i
            knee = base + Vector((s * (0.02 + 0.01 * i), -reach * 0.45, -0.02))
            wrist = knee + Vector((s * 0.0, -reach * 0.45, 0.05))
            tip = wrist + Vector((-s * 0.04, -reach * 0.12, 0.06))
            mb.add(ec.jointed_leg([base, knee, wrist, tip], 0.02, 0.006, sides=6), LIMB)
            for k in range(4):
                p = knee.lerp(wrist, (k + 0.5) / 4)
                mb.add(ec.spike(p, p + Vector((-s * 0.6, -0.2, 0.7)).normalized() * 0.04, r=0.005, sides=3),
                       SPINE, smooth=False)
            e0 = base + Vector((s * 0.03, 0.0, 0.01))
            mb.add(ec.jointed_leg([e0, e0 + Vector((s * 0.06, -0.10, 0.0)), e0 + Vector((s * 0.08, -0.2, 0.05))],
                                  0.006, 0.002, sides=4), SPINE)
    # short walking legs (trunk endopods) under the front trunk
    for i in range(8):
        y = T0 + (i + 0.5) * seg
        w = 0.205 - 0.075 * (i / 10) ** 1.4
        for s in (-1, 1):
            r = Vector((s * 0.05, y, arc(y) - 0.06))
            k = Vector((s * w * 0.6, y + 0.0, arc(y) - 0.09))
            f = Vector((s * w * 0.75, y + 0.03, arc(y) - 0.13))
            mb.add(ec.jointed_leg([r, k, f], 0.012, 0.005, sides=5), LIMB)

    # small eyes under the front margin of the shield
    for s in (-1, 1):
        mb.add(nh.ellipsoid((s * 0.07, -0.49, -0.035), (0.022, 0.022, 0.02), subdivisions=1), EYE)
    return ec.centre(mb.to_object("Sanctacaris", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Sanctacaris")
