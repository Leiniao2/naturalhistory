"""
Procedural Turritella imbricataria (Haustator imbricatarius; Eocene seas of the Paris Basin and
southern England, shell about 5-8 cm long) for the map (Swim style).

A slender, high-spired 'tower shell' of many flat whorls, each slightly overlapping the next like
roof tiles (hence imbricataria): the whorls bulge at their lower edge above the suture, and are
wrapped in fine raised spiral cords. Turritellids lie half buried in soft sediment, filtering
food particles from the water drawn in over their gill, often in dense beds. Shown on the sea
floor with the spire trailing. Light brown with darker cords. Built with nh_b3_gastropods_shell.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/turritella_imbricataria.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TurritellaImbricataria.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_gastropods_shell as gs  # noqa: E402

SHELL = (0.80, 0.68, 0.52)
CORD = (0.48, 0.34, 0.22)
SUTURE = (0.30, 0.22, 0.15)
FOOT = (0.60, 0.52, 0.44)
FOOT_DARK = (0.40, 0.34, 0.28)


def ang(a):
    return math.atan2(math.sin(a), math.cos(a))


def orn(u, th, a):
    d = ang(a)
    k = 0.07 * math.exp(-((d + 0.75) / 0.45) ** 2) - 0.04 * math.exp(-((d - 0.8) / 0.4) ** 2)   # bulging lower edge
    k += 0.025 * max(0.0, math.cos(d * 9)) ** 4                                                # spiral cords
    return k


def shell_col(u, th, a, p):
    d = ang(a)
    c = nh.lerp(SHELL, CORD, 0.7 * max(0.0, math.cos(d * 9)) ** 4)
    c = nh.lerp(c, SUTURE, 0.7 * nh.smoothstep(2.0, 2.8, abs(d)))
    return c


def build():
    mb = nh.MeshBuilder()
    bm, info = gs.coil(turns=22.0, W=1.107, T=12.0, S=0.40, sides=24, steps=16, r_end=0.16, flat=1.7,
                       color=shell_col, orn=orn, aperture_col=(0.34, 0.24, 0.18))
    gs.orient(bm, info, at=(0.0, -0.25, 0.12), down=(0.3, 0.2, -1.0), axis=(0.0, 1.0, 0.12))
    # lower the spire so the shell lies along its side on the mud (apex only slightly raised)
    piv = Matrix.Translation((0.0, -0.25, 0.12))
    nh.transform(bm, piv @ Matrix.Rotation(math.radians(-11.0), 4, "X") @ piv.inverted())
    mb.add(bm)
    gs.snail_body(mb, length=0.42, width=0.18, y0=-0.05, col=gs.mottle(FOOT, FOOT_DARK, 25, 0.6),
                  tentacles=2, tent_len=0.08, head_r=0.05)
    obj = mb.to_object("TurritellaImbricataria", roughness=0.55)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "TurritellaImbricataria", ground=(0.62, 0.56, 0.44), background=(0.05, 0.18, 0.22),
           views=((35, 30), (-90, 8), (90, 10), (0, 85)))
