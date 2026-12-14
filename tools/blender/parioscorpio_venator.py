"""
Procedural Parioscorpio venator (Waukesha Biota, Brandon Bridge Formation, Wisconsin;
early Silurian, Telychian, about 437 million years ago; 1.6-4.5 cm long) for map
colonies (Swim).

First described as the oldest scorpion (Wendruff et al. 2020), but re-studied in 2021-2022
(Anderson et al. 2021; Lamsdell et al.) as a basal euarthropod of uncertain placement, not
a scorpion (nor a cheloniellid). Built after that reinterpretation: a trapezoidal head shield
with a pair of small eyes set antero-medially, a pair of large subchelate raptorial
appendages (the former "pedipalps", used like a water bug's forelegs) and a second small
pair; an oval trunk of 14 segments (the first under the head) whose thin pleurae end in
backswept points, the hind ones with longer lateral spines; 12 pairs of multiramous limbs
(setal fans and a slender endopod) and two fan-like hind pairs; three spines at the end.
Colours unknown: tan shell with darker appendages (after Jun's 2021 reconstruction).

Built with nh_edicam helpers, like kylinxia_zhangi.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/parioscorpio_venator.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ParioscorpioVenator.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

NAME = "ParioscorpioVenator"

SHELL = (0.74, 0.62, 0.36)
EDGE = (0.90, 0.80, 0.56)
SEAM = (0.42, 0.32, 0.18)
LIMB = (0.52, 0.32, 0.24)
LIMB_DARK = (0.30, 0.17, 0.12)
FRINGE = (0.82, 0.66, 0.44)
SPINE = (0.62, 0.48, 0.28)
EYE = (0.04, 0.03, 0.03)

NSEG = 13                       # visible trunk tergites (14th segment under the head)
Y_HEAD, Y0, Y1 = -0.44, -0.36, 0.44


def tw(t):
    """Trunk half-width: oval, broadest about 40 % back."""
    return 0.050 + 0.175 * math.sin(math.pi * (0.22 + 0.78 * t)) ** 0.8 * (1 - 0.25 * t)


def arch(t):
    return 0.030 * math.sin(math.pi * (0.1 + 0.9 * t))


def raptorial(mb, s):
    """Large subchelate raptorial appendage: a stout arm forward and out, a swollen palm and a
    hooked finger folding inward, with a row of spines on the palm's inner edge."""
    pts = [Vector((s * 0.07, -0.52, -0.020)), Vector((s * 0.13, -0.58, -0.008)),
           Vector((s * 0.17, -0.63, -0.008)), Vector((s * 0.185, -0.70, -0.014)),
           Vector((s * 0.175, -0.76, -0.022)), Vector((s * 0.145, -0.795, -0.030)),
           Vector((s * 0.110, -0.790, -0.036))]
    rad = [0.032, 0.030, 0.034, 0.030, 0.017, 0.010, 0.002]
    mb.add(nh.tube(pts, rad, sides=10),
           lambda co, n: nh.lerp(LIMB, LIMB_DARK, 0.6 * (1.0 if int((-co.y - 0.5) * 28) % 2 else 0.0)))
    for k in range(4):
        u = 0.2 + 0.2 * k
        c = pts[2].lerp(pts[3], u)
        mb.add(ec.spike(c, c + Vector((-s * 0.030, -0.012, -0.010)), r=0.005, sides=4), SPINE, smooth=False)


def build():
    mb = nh.MeshBuilder()
    seg = (Y1 - Y0) / NSEG
    # soft body core under the tergites
    mb.add(ec.segmented_trunk(Y_HEAD - 0.04, Y1 - 0.02, NSEG + 2, lambda t: 0.08 * (1 - 0.55 * t), flat=0.6,
                              sides=12, z_fn=lambda y: arch(max(0.0, (y - Y0) / (Y1 - Y0))) - 0.03), LIMB)
    # trapezoidal head shield: narrower in front, broad behind
    mb.add(ec.plate(-0.49, 0.150, 0.060, 0.050, z=0.005, segments=16, rings=7, edge_droop=0.9), SHELL)
    mb.add(ec.plate(Y_HEAD + 0.01, 0.200, 0.085, 0.064, z=0.010, segments=18, rings=7, edge_droop=1.1),
           lambda co, n: nh.lerp(SHELL, EDGE, nh.smoothstep(0.14, 0.195, abs(co.x))))
    # trunk tergites with thin pleurae ending in backswept points
    for i in range(NSEG):
        t = i / (NSEG - 1)
        y = Y0 + (i + 0.5) * seg
        w = tw(t)
        z = arch(t)
        mb.add(ec.plate(y, w, seg * 0.95, 0.060 * (1 - 0.35 * t), z=z, segments=16, rings=6, edge_droop=1.3),
               lambda co, n, w=w, y=y: nh.lerp(nh.lerp(SHELL, EDGE, nh.smoothstep(0.55, 1.0, abs(co.x) / w)),
                                               SEAM, 0.5 * nh.smoothstep(0.6, 1.0, (co.y - y) / (seg * 0.95))))
        L = 0.03 + 0.05 * t ** 2
        for s in (-1, 1):
            b = Vector((s * w * 0.88, y, z - 0.012))
            mb.add(ec.spike(b, b + Vector((s * (0.015 + 0.02 * t), seg * 0.5 + L, -0.006)), r=0.012, sides=5),
                   EDGE, smooth=False)
    # three terminal spines, the middle one longest
    zt = arch(1.0)
    for dx, L in ((-0.03, 0.10), (0.0, 0.15), (0.03, 0.10)):
        b = Vector((dx * 0.5, Y1 - 0.01, zt - 0.01))
        mb.add(ec.spike(b, b + Vector((dx * 1.6, L, 0.0)), r=0.012, sides=5), EDGE, smooth=False)
    for s in (-1, 1):
        # 12 pairs of multiramous limbs: setal fan + slender endopod; the last two plain fans
        for i in range(NSEG):
            t = i / (NSEG - 1)
            y = Y0 + (i + 0.4) * seg
            z = arch(t) - 0.05
            f = ec.paddle(0.10 * (1 - 0.3 * t), 0.026, n=8, taper=0.4, thickness=0.005, comb=1 if i < NSEG - 2 else 0)
            nh.transform(f, Matrix.Rotation(math.radians(22), 4, "Z") @ Matrix.Rotation(math.radians(50), 4, "Y"))
            ec.mirror(f, s)
            nh.transform(f, Matrix.Translation((s * 0.04, y, z)))
            mb.add(f, FRINGE)
            if i < NSEG - 2:
                r0 = Vector((s * 0.035, y, z))
                ft = Vector((s * tw(t) * 0.85, y + 0.012, z - 0.06))
                mb.add(ec.jointed_leg([r0, r0.lerp(ft, 0.5) + Vector((s * 0.01, 0, 0.012)), ft], 0.007, 0.003,
                                      sides=4), LIMB)
        raptorial(mb, s)
        # the second, small head appendage
        b = Vector((s * 0.05, -0.46, -0.035))
        mb.add(ec.jointed_leg([b, b + Vector((s * 0.05, -0.04, -0.015)), b + Vector((s * 0.08, -0.07, -0.04))],
                              0.010, 0.004, sides=5), LIMB)
        # small eyes set antero-medially on the head shield
        mb.add(nh.uv_ellipsoid((s * 0.045, -0.53, 0.052), (0.014, 0.014, 0.011), segments=10, rings=6), EYE)
    return ec.centre(mb.to_object(NAME, roughness=0.5))


if __name__ == "__main__":
    ec.export(build, NAME)
