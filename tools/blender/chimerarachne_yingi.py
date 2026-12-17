"""
Procedural Chimerarachne yingi (mid-Cretaceous Burmese amber, Myanmar, about 100 million
years ago; a uraraneid "spider with a tail", body about 2.5 mm plus a 3 mm tail) for map
colonies (Ground style).

Part spider, part something older: a small rounded carapace with a cluster of eyes and
short chelicerae, male pedipalps with swollen bulb-like tips, four pairs of hairy legs,
a segmented abdomen still covered by narrow tergite plates, true spinnerets at its rear,
and, sticking out behind, a long, jointed whip tail (flagellum) longer than the body.
Amber-brown. Built with nh_ar_fossil_spider. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/chimerarachne_yingi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ChimerarachneYingi.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ar_fossil_spider as sp  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "ChimerarachneYingi"
CARAPACE = (0.36, 0.22, 0.12)
GROOVE = (0.16, 0.09, 0.05)
TERGITE = (0.30, 0.18, 0.10)
SOFT = (0.52, 0.40, 0.26)
RIM = (0.66, 0.50, 0.30)
LEG = (0.56, 0.40, 0.22)
LEG_DARK = (0.28, 0.17, 0.09)
BULB = (0.30, 0.19, 0.10)
FANG = (0.08, 0.05, 0.03)

BASE = 0.08


def abdomen(mb, c, radii, n):
    """Oval opisthosoma, one smooth egg-shaped mesh: the dorsal tergites show as low plates
    (a shallow ridge at each hind margin, a pale rim between plates), not stacked rings."""
    ay = radii[1]

    def seg_t(co):
        return (co.y - (c.y - ay)) / (ay * 2)

    def col(co, nn):
        k = sp.glossy(TERGITE)(co, nn)
        if nn.z < -0.3:
            return sp.glossy(SOFT)(co, nn)
        ph = (max(0.0, min(0.999, seg_t(co))) * n) % 1.0
        k = nh.lerp(k, GROOVE, 0.45 * nh.smoothstep(0.55, 0.80, ph) * (1.0 - nh.smoothstep(0.82, 0.9, ph)))
        return nh.lerp(k, RIM, 0.85 * nh.smoothstep(0.84, 0.95, ph) + 0.2 * nh.smoothstep(0.75, 1.0, abs(nn.x)))
    ax, _, az = radii
    steps = n * 5
    pts, rr = [], []
    for i in range(steps + 1):
        t = i / steps
        ph = (t * n) % 1.0
        prof = math.sqrt(max(0.0, 1.0 - (2 * t - 1) ** 2)) ** 0.8
        ridge = 1.0 + 0.05 * math.sin(ph * math.pi) ** 2      # each plate slightly domed
        pts.append(Vector((0, c.y - ay + 2 * ay * t, c.z + az * 0.1 * prof)))
        rr.append(max(ax * prof * ridge, 0.0))
    rr[0] = rr[-1] = 0.0
    mb.add(nh.tube(pts, rr, sides=16, scale_xy=(1.0, az / ax)), col)


def build():
    mb = nh.MeshBuilder()
    cr = (0.10, 0.12, 0.05)
    c = Vector((0, -0.42, BASE + cr[2]))
    top = sp.cephalothorax(mb, c, cr, CARAPACE, tubercle=0.015, grooves=GROOVE)
    sp.eyes(mb, top, 0.018, 0.006, n_pairs=4)
    sp.chelicerae(mb, c, cr, CARAPACE, FANG, style="down", size=1.1)
    sp.palps(mb, c, cr, LEG, length=1.15, bulb=0.021, bulb_col=BULB, r=0.011, lift=0.04)
    ac = Vector((0, -0.17, BASE + 0.05))
    ab = (0.125, 0.16, 0.07)
    abdomen(mb, ac, ab, 7)
    mb.add(nh.tube([c + Vector((0, cr[1] * 0.85, 0)), ac - Vector((0, ab[1] * 0.85, 0))], [0.02, 0.02], sides=6),
           sp.glossy(CARAPACE))
    # spinnerets at the rear, under the tail's root
    # two pairs of long, annulated spinnerets fanning back round the tail base (as in the fossils)
    sp.spinnerets(mb, ac + Vector((0, ab[1] * 0.92, -0.012)), 2, 0.16, 0.016, SOFT, spread=0.04, droop=-0.05)
    # the long whip tail, slightly raised
    sp.flagellum(mb, ac + Vector((0, ab[1] * 0.95, 0.01)), 17, 0.05, 0.016, TERGITE, RIM, rise=0.010, curl=0.0005)
    sp.legs(mb, c, cr, BASE,
            ((-0.80, -0.34, 0.46, 0.22), (-0.30, -0.12, 0.52, 0.24),
             (0.20, 0.12, 0.46, 0.21), (0.70, 0.36, 0.48, 0.24)),
            0.013, LEG, LEG_DARK, light_frac=0.5, bands=(2, 2, 2),
            hairs=6, hair_len=0.025, hair_col=LEG_DARK, seed=11)
    return sp.finish(mb, NAME, BASE)


if __name__ == "__main__":
    sp.run(build, NAME)
