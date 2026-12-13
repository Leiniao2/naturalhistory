"""
Procedural Silurolepis platydorsalis for the map: the oldest known antiarch placoderm,
from the Late Silurian (Ludlow, about 423 million years ago) Kuanti Formation of Qujing,
Yunnan, China; a small fish around 10 cm long.

An early relative of Bothriolepis, with the antiarch plan already in place: a box of
bony plates round the head and the front of the body, eyes close together in a single
opening on top of the head, and plated pectoral appendages. Its trunk armour is low and
broad with an unusually flat back (hence "platydorsalis"), and the pectoral appendages
are short, stubby and unjointed, as in the other early (yunnanolepid) antiarchs. Behind
the box, a naked tapering tail with a dorsal fin.

Reuses the antiarch builder of bothriolepis_canadensis.py (imported, not edited) with
its own profile, appendages and colours.

Usage:
  blender --background --python tools/blender/silurolepis_platydorsalis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SilurolepisPlatydorsalis.fbx (Swim: pivot at the
body centre, facing -Y).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_early_fish as ef  # noqa: E402
import nh_dev_fish as df  # noqa: E402
import bothriolepis_canadensis as bo  # noqa: E402

bo.NAME = "SilurolepisPlatydorsalis"
bo.ARMOUR = (0.56, 0.50, 0.38)
bo.ARMOUR_DARK = (0.34, 0.29, 0.21)
bo.TUBERCLE = (0.76, 0.70, 0.54)
bo.BACK = (0.22, 0.20, 0.16)
bo.FLANK = (0.40, 0.36, 0.28)
# broad and low, flat-topped armour (high superellipse power, low top)
bo.PROF = ef.Profile([
    (-0.80, 0.050, 0.025, 0.022, -0.030),
    (-0.77, 0.120, 0.050, 0.040, -0.030),
    (-0.68, 0.170, 0.070, 0.055, -0.028),
    (-0.56, 0.195, 0.100, 0.065, -0.026),
    (-0.40, 0.205, 0.112, 0.070, -0.025),
    (-0.24, 0.195, 0.110, 0.070, -0.025),
    (-0.10, 0.150, 0.092, 0.066, -0.020),
    (0.02, 0.098, 0.078, 0.060, -0.010),
    (0.20, 0.060, 0.056, 0.045, 0.000),
    (0.40, 0.030, 0.030, 0.024, 0.016),
    (0.60, 0.014, 0.014, 0.011, 0.040),
    (0.80, 0.002, 0.002, 0.002, 0.070),
], power=lambda y: 3.3 if y < -0.1 else 2.1)


def arm(mb, s):
    """Short, stubby, unjointed plated appendage pointing out and back."""
    P = bo.PROF
    root = Vector((s * P.W(-0.48) * 0.95, -0.48, P.CZ(-0.48) - 0.01))
    tip = root + Vector((s * 0.15, 0.19, -0.025))
    seg = lambda co, n: nh.lerp(bo.ARMOUR, bo.ARMOUR_DARK, 0.5 * (1 - n.z) * 0.5)  # noqa: E731
    mb.add(nh.tube([root, root.lerp(tip, 0.5), tip], [0.044, 0.040, 0.0], sides=9, scale_xy=(1.0, 0.55)), seg)
    for k in range(3):
        p = root.lerp(tip, 0.2 + 0.25 * k) + Vector((s * 0.024 * (1 - 0.2 * k), 0, 0))
        mb.add(nh.tube([p, p + Vector((s * 0.014, 0.010, 0))], [0.006, 0.0], sides=4), bo.ARMOUR_DARK)


bo.arm = arm


# ---- plate pattern (Zhang et al. 2010 / restoration "Silurolepis platydorsalis" on Commons):
# small head shield with the orbital opening, then a flat-topped trunk box of large plates -
# anterior and posterior median dorsals on the flat roof, dorsolaterals, ventrolaterals and a
# flat ventral wall - separated by clear dark sutures; tuberculate surface.
import math  # noqa: E402

SUT = (0.16, 0.13, 0.09)


def _line(d, w=0.010):
    w *= 1.5
    return 1.0 - nh.smoothstep(w * 0.35, w, abs(d))


def armour_color(co, u, v):
    P = bo.PROF
    c = nh.lerp(bo.ARMOUR, bo.ARMOUR_DARK, 0.35 * nh.smoothstep(-0.1, -0.9, v))
    c = nh.lerp(c, bo.TUBERCLE, 0.35 * nh.smoothstep(0.2, 0.5, ef.mottle(co, 95.0, 1.0)))
    phi = ef.phi_of(P, co)
    y = co.y
    arc = 0.18   # phi -> approximate arc length on this flat box
    s = 0.0
    s = max(s, _line(y - (-0.60), 0.013))                                  # head / trunk joint
    if y < -0.60:                                                          # head shield
        s = max(s, _line(y - (-0.70 + 0.05 * min(phi, 1.2)), 0.009) if phi < 1.4 else 0.0)
        s = max(s, _line((phi - 0.95) * arc, 0.008) if y > -0.74 else 0.0)
    else:                                                                  # trunk armour
        s = max(s, _line((phi - 0.62) * arc, 0.010))                       # roof / flank edge
        s = max(s, _line((phi - 1.45) * arc, 0.010))                       # flank / ventrolateral
        s = max(s, _line((phi - 2.25) * arc, 0.009))                       # ventrolateral / ventral
        if phi < 0.62:                                                     # AMD / PMD on the roof
            s = max(s, _line(y - (-0.31 - 0.06 * phi), 0.010))
        elif phi < 1.45:                                                   # ADL / PDL
            s = max(s, _line(y - (-0.36 + 0.03 * (phi - 0.62)), 0.010))
        elif phi < 2.25:
            s = max(s, _line(y - (-0.33), 0.010))
        else:                                                              # ventral median line
            s = max(s, _line((math.pi - phi) * arc, 0.008))
            s = max(s, _line(y - (-0.40), 0.009))
    return nh.lerp(c, SUT, 0.85 * s)


def skin_color(co, u, v):
    """Scaly tail (yunnanolepids had a scale-covered tail), shaded like the armour."""
    c = ef.countershade(v, (0.40, 0.35, 0.26), (0.54, 0.48, 0.37), (0.76, 0.72, 0.60))
    phi = ef.phi_of(bo.PROF, co)
    a = co.y * 60.0 + phi * 3.0
    b = co.y * 60.0 - phi * 3.0
    e = min(abs(a - round(a)), abs(b - round(b)))
    return nh.lerp(c, tuple(x * 0.55 for x in c), 1.0 - nh.smoothstep(0.03, 0.10, e))


bo.armour_color = armour_color
bo.skin_color = skin_color

if __name__ == "__main__":
    nh.run(bo.build, bo.NAME, **df.PREVIEW)
