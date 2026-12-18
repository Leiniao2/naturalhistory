"""
Giant roundworm (Ascaris lumbricoides): a big, thick, smooth, creamy-pink nematode, round in
section and tapering at both ends, with fine cuticle rings and a pale lateral line down each
side; a three-lipped mouth at the front. A large female in a loose S-curve with a smaller male
beside her, his tail curled ventrally into a hook. Drift style: pivot at the centre, faces -Y.

Output: Assets/Resources/Models/Species/GiantRoundworm.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b3_nematodes_minor_worm as wm  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.95, 0.85, 0.77)   # creamy white-pink (photos: Ascaris_lumbricoides.jpeg, adult worms png)
BODY_M = (0.93, 0.82, 0.74)
LINE = (0.99, 0.93, 0.86)
LIP = (0.80, 0.56, 0.50)


def painter(base):
    def col(t, co, n, k):
        c = base
        # lateral lines: where the surface normal points sideways (worm lies in XY)
        if abs(n.z) < 0.18:
            c = nh.lerp(c, LINE, 0.7)
        return wm.annuli(wm.underside(c, n, 0.2), k, every=2, k=0.93)
    return col


def lips(mb, frame, r):
    c, d, side, up = frame(0.0)
    for a in (90, 210, 330):
        a = math.radians(a)
        o = up * math.cos(a) + side * math.sin(a)
        mb.add(nh.ellipsoid(c + o * r * 0.45 - d * r * 0.1, (r * 0.38,) * 3, subdivisions=1), LIP)


def build():
    mb = nh.MeshBuilder()
    R = 0.03    # L/W ~40 (20-35 cm x 3-6 mm)
    ctrl = [Vector((0.25 * math.sin(i * 0.9), -1.1 + i * 0.32, 0.0)) for i in range(8)]
    _, fr = wm.worm(mb, ctrl, lambda t: R * wm.taper(t, 0.08, 0.14, 0.5, 0.25), painter(BODY), rings=200, sides=12)
    lips(mb, fr, R * 0.5)
    # the male: smaller, tail curled into a hook
    Rm = 0.022
    ctrl = [Vector((0.34 + 0.12 * math.sin(i * 1.2 + 1.0), -0.85 + i * 0.27, 0.01)) for i in range(6)]
    end = ctrl[-1]
    ctrl += [end + Vector((0.08, 0.10, 0)), end + Vector((0.18, 0.06, 0)), end + Vector((0.16, -0.04, 0))]
    _, fr = wm.worm(mb, ctrl, lambda t: Rm * wm.taper(t, 0.08, 0.1, 0.5, 0.3), painter(BODY_M), rings=160, sides=10)
    lips(mb, fr, Rm * 0.5)
    return ec.centre(mb.to_object("GiantRoundworm", roughness=0.3))


if __name__ == "__main__":
    nh.run(build, "GiantRoundworm", background=(0.20, 0.10, 0.10), views=((0, 85), (35, 30)))
