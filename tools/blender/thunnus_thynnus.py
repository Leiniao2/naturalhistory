"""
Procedural Atlantic bluefin tuna (Thunnus thynnus; Atlantic and Mediterranean) for the map.

The largest tuna, usually about 2 m long (up to 3 m): a deep, round torpedo body tapering to a
very slender caudal peduncle with a black lateral keel, a tall stiff crescent tail, a short
spiny first dorsal fin, a taller sickle-shaped second dorsal and anal fin, rows of 8-10 small
yellow finlets edged in black above and below the tail stalk, and short pectoral fins.
Metallic navy-blue back sharply over silver flanks with rows of pale dots and dashes on the
lower flank, a silvery-white belly; second dorsal and anal fins dusky reddish-yellow.

Usage:
  blender --background --python tools/blender/thunnus_thynnus.py -- [--quality --detail scales] [--render out.png]

Output: Assets/Resources/Models/Species/ThunnusThynnus.fbx (Swim: pivot at the body centre,
facing -Y).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_tl_open_kit as kit  # noqa: E402

NAME = "ThunnusThynnus"
NAVY = (0.015, 0.040, 0.130)
STEEL = (0.14, 0.22, 0.34)
SILVER = (0.58, 0.62, 0.66)
BELLY = (0.85, 0.86, 0.87)
DOT = (0.92, 0.93, 0.95)
FIN_DARK = (0.05, 0.06, 0.09)
FIN2 = (0.42, 0.30, 0.10)       # second dorsal / anal: dusky yellow-brown
YELLOW = (0.95, 0.68, 0.04)
KEEL = (0.02, 0.02, 0.03)

AXIS = [(0.58, 0.0, 0.0, 0.0), (0.53, 0.0, 0.016, 0.016), (0.47, 0.0, 0.022, 0.026),
        (0.38, 0.0, 0.042, 0.055), (0.26, 0.0, 0.078, 0.098), (0.10, 0.0, 0.112, 0.145),
        (-0.08, 0.005, 0.128, 0.170), (-0.26, 0.0, 0.122, 0.160), (-0.42, -0.005, 0.098, 0.125),
        (-0.56, -0.01, 0.066, 0.080), (-0.66, -0.015, 0.038, 0.046), (-0.73, -0.02, 0.0, 0.0)]
P = kit.Profile(AXIS)


def paint(co, n):
    s = P.s(co)
    c = nh.lerp(BELLY, SILVER, nh.smoothstep(-0.75, -0.35, s))
    c = nh.lerp(c, STEEL, nh.smoothstep(0.05, 0.22, s))
    c = nh.lerp(c, NAVY, nh.smoothstep(0.22, 0.55, s))
    # rows of pale dots and short vertical dashes on the lower flank
    if -0.75 < s < 0.0 and -0.45 < co.y < 0.40:
        f = (co.y * 34.0) % 1.0
        g = (co.z * 60.0 + 0.3 * noise.noise(Vector((co.y * 9, 0, 1)))) % 1.0
        if f < 0.28 and g < 0.55:
            c = nh.lerp(c, DOT, 0.55)
    # mouth line and the dark gill-cover edge
    if co.y < -0.55 and abs(co.z - (-0.03 + 0.12 * (co.y + 0.62))) < 0.004 and co.y > -0.71:
        c = FIN_DARK
    if co.y > 0.42:   # dark tail stalk
        c = nh.lerp(c, NAVY, 0.6)
    return c


def make():
    s = tp.Spec(name=NAME, axis=AXIS, paint=paint, power=2.0, pivot="centre",
                eye=(0.056, -0.60, 0.022, 0.017), eye_col=(0.30, 0.26, 0.16), voxel=0.008, max_tris=9000,
                # lateral keels on the tail stalk, fused in
                blobs=[((0.022, 0.50, 0.0), (0.024, 0.06, 0.008), True)])

    def crisp(mb, s):
        # first dorsal: short spiny fin, highest in front, folding into a groove
        kit.fin(mb, [(0, -0.30, P.top(-0.30) - 0.01), (0, -0.04, P.top(-0.04) - 0.01)],
                [(0, -0.25, P.top(-0.30) + 0.10), (0, -0.04, P.top(-0.04) + 0.01)], FIN_DARK, thickness=0.01)
        # second dorsal and anal: tall sickles
        kit.fin(mb, [(0, 0.00, P.top(0.0) - 0.012), (0, 0.11, P.top(0.11) - 0.012)],
                [(0, 0.10, P.top(0.0) + 0.17), (0, 0.13, P.top(0.11) + 0.01)], FIN2, thickness=0.012)
        kit.fin(mb, [(0, 0.04, P.bot(0.04) + 0.012), (0, 0.14, P.bot(0.14) + 0.012)],
                [(0, 0.14, P.bot(0.04) - 0.15), (0, 0.16, P.bot(0.14) - 0.01)], FIN2, thickness=0.012)
        # finlets: yellow with a black edge (paint the tip half dark)
        def finlet_col(co, n):
            return YELLOW
        kit.finlets(mb, P, 0.17, 0.44, 9, finlet_col, up=True, size=0.042)
        kit.finlets(mb, P, 0.21, 0.44, 8, finlet_col, up=False, size=0.040)
        # crescent tail: tall, stiff, dark
        kit.crescent_tail(mb, 0.55, 0.0, 0.30, 0.13, 0.075, FIN_DARK, thickness=0.014)
        # black keel edge
        for sx in (1, -1):
            mb.add(nh.ellipsoid((sx * 0.040, 0.50, 0.0), (0.008, 0.055, 0.006), subdivisions=2), KEEL)
        # short pectoral fins (bluefin: not reaching the second dorsal), small pelvic fins
        kit.paired_fin(mb, (0.10, -0.42, -0.02), (0.10, -0.37, -0.035), (0.20, -0.24, -0.03),
                       (0.18, -0.25, -0.045), FIN_DARK)
        kit.paired_fin(mb, (0.04, -0.36, P.bot(-0.36) + 0.02), (0.04, -0.31, P.bot(-0.31) + 0.02),
                       (0.07, -0.26, P.bot(-0.30) - 0.04), (0.06, -0.25, P.bot(-0.30) - 0.02), FIN_DARK)
        # gill cover arc
        for sx in (1, -1):
            mb.add(nh.ellipsoid((sx * 0.104, -0.46, -0.01), (0.004, 0.010, 0.085), subdivisions=1), STEEL)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    kit.run(make, NAME)
