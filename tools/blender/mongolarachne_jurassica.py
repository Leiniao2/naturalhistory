"""
Procedural Mongolarachne jurassica (described as Nephila jurassica; Middle Jurassic web-spinning
spider, Daohugou, China) for map colonies: the spider itself, a female, standing on its long legs.

Proportions from the holotype female (Selden et al. 2011, 2013; Wikipedia): body 24.6 mm,
carapace 9.31 x 6.83 mm, abdomen (opisthosoma) 15.36 x 9.5 mm, leg I about 56.5 mm (2.3 x the
body), leg span about 15 cm; leg order I > II > IV > III as in Nephila. Tufts of setae
("gaiters") on the tibiae, best developed on leg III. Colour inferred (dark fossil cuticle;
living orb-weavers): dark brown carapace with pale margin, dark abdomen with a paler mottled
band down the back, dark legs with tan rings. Seven podomeres per leg (nh_ar_fossil_spider.
fine_legs), eight small eyes in two rows, short hanging chelicerae, short spinnerets.
Faces -Y, pivot on the ground (Ground style).

Usage:
  blender --background --python tools/blender/mongolarachne_jurassica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/NephilaJurassica.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ar_fossil_spider as sp  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

NAME = "NephilaJurassica"
TAN = (0.62, 0.47, 0.27)
DARK = (0.13, 0.085, 0.05)
CARAPACE = (0.17, 0.11, 0.06)
PALE = (0.55, 0.43, 0.27)
BASE = 0.11


def build():
    mb = nh.MeshBuilder()
    # carapace 9.31 x 6.83 mm -> half sizes (0.086, 0.117); low and flat
    cr = (0.086, 0.117, 0.048)
    c = Vector((0, -0.20, BASE + cr[2]))
    base_c = sp.glossy(CARAPACE)

    def carapace(co, n):
        k = base_c(co, n)
        e = ((co.x - c.x) / cr[0]) ** 2 + ((co.y - c.y) / cr[1]) ** 2
        if n.z > 0.0 and e > 0.62:
            k = nh.lerp(k, PALE, 0.55)                       # pale rim
        if n.z > 0.6 and abs(co.x) < 0.006 and abs(co.y - c.y - 0.02) < 0.02:
            k = (0.05, 0.03, 0.02)                           # fovea
        return k
    mb.add(nh.uv_ellipsoid(c, cr, 18, 10, deform=lambda n: (0.7 if n.z < 0 else 1.0) * (1.0 - 0.22 * max(0.0, -n.y))),
           carapace)
    # head region a little raised at the front
    mb.add(nh.uv_ellipsoid(c + Vector((0, -cr[1] * 0.55, cr[2] * 0.35)), (cr[0] * 0.55, cr[1] * 0.42, cr[2] * 0.7), 12, 7),
           base_c)
    sp.eyes(mb, c + Vector((0, -cr[1] * 0.82, cr[2] * 1.0)), 0.026, 0.0055, n_pairs=4)
    sp.chelicerae(mb, c, cr, CARAPACE, (0.05, 0.03, 0.02), style="down", size=1.1)
    sp.palps(mb, c, cr, CARAPACE, length=0.9, r=0.011, lift=0.025)
    # abdomen 15.36 x 9.5 mm -> half sizes (0.124, 0.192); a long oval, held level
    ar_ = (0.118, 0.192, 0.098)
    ac = Vector((0, c.y + cr[1] + ar_[1] * 0.92, BASE + cr[2] + 0.035))

    def abd(co, n):
        v = (co.y - ac.y) / ar_[1]
        m = 0.5 + 0.5 * noise.noise(Vector((co.x * 40, co.y * 40, co.z * 40)))
        k = nh.lerp(DARK, (0.24, 0.16, 0.09), m * 0.6)
        w = 0.34 * (1.0 - 0.6 * max(0.0, v))                 # mottled pale band down the back
        if n.z > 0.25 and abs(co.x) < ar_[0] * w + 0.012 * noise.noise(Vector((0, co.y * 30, 1.3))):
            k = nh.lerp(k, PALE, 0.55 + 0.3 * m)
        if n.z > 0.2 and abs(abs(co.x) - ar_[0] * 0.55) < 0.012 and int((v + 1) * 4) % 2 == 0:
            k = nh.lerp(k, PALE, 0.5)                        # paired pale dashes
        if n.z < -0.3:
            k = nh.lerp(k, (0.30, 0.20, 0.11), 0.5)
        return nh.lerp(tuple(x * 0.55 for x in k), k, nh.smoothstep(-0.6, 0.5, n.z))
    sp.abdomen_smooth(mb, ac, ar_, abd, segs=22, rings=16)
    mb.add(nh.tube([c + Vector((0, cr[1] * 0.85, -0.01)), ac + Vector((0, -ar_[1] * 0.9, -0.03))], [0.028, 0.028],
                   sides=8), base_c)
    sp.spinnerets(mb, ac + Vector((0, ar_[1] * 0.84, -ar_[2] * 0.30)), 2, 0.035, 0.010, DARK, spread=0.012)
    # legs: I > II > IV > III, I about 2.3 x body length; gaiters on tibiae II-IV, biggest on III
    sp.fine_legs(mb, c, cr, BASE,
                 ((-0.80, -0.92, 0.78, 0.34), (-0.30, -0.42, 0.96, 0.33),
                  (0.25, 0.12, 0.60, 0.24), (0.75, 0.84, 0.70, 0.30)),
                 0.016, TAN, DARK, light_frac=0.35, bands=(0, 2, 0, 2, 2, 0), tufts=(1, 2, 3),
                 tuft_col=(0.08, 0.05, 0.03), spines=4, seed=3)
    return sp.finish(mb, NAME, BASE)


if __name__ == "__main__":
    sp.run(build, NAME)
