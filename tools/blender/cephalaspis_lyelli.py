"""
Procedural Cephalaspis lyelli for the map: an osteostracan, a jawless armoured fish from
the Early Devonian (Lochkovian, about 415 million years ago) Old Red Sandstone of Scotland
(Forfarshire); about 20-25 cm long. Described by Louis Agassiz in 1835 and named for the
geologist Charles Lyell, it is the classic "head-shield" fish.

A flat, horseshoe-shaped bony head shield, rounded in front and drawn out at the back
corners into long backward-pointing horns (cornua), with the two small eyes close
together near the middle of the top, a tiny nostril-and-pineal opening between and in
front of them, and the osteostracan "sensory fields" - shallow, tile-covered depressions
along both side margins and one behind the eyes, perhaps electric or pressure organs. It
had no jaws (a small mouth underneath for sucking up food from the bottom), a pair of
flap-like pectoral fins behind the horns - osteostracans were the first fishes with
paired fins - and a trunk of tall, narrow scales with one dorsal fin and an upturned
(epicercal) tail.

Proportions (Agassiz dorsal restoration, Berlin and Naturkunde models, Commons side
restoration): shield snout-to-horn-tip ~0.42 of the length and about as wide, highest at
the back; slender cornua reaching back along the trunk; a deep trunk with a triangular
section (dorsal ridge, flat belly); a large ventral (hypochordal) tail lobe.

Shield: nh_dev_fish.domed_slab; trunk: nh_early_fish scale lattice on a ridged section;
fins: nh_foil aerofoils. Colours are unknown:
sandy brown shield, darker trunk.

Usage:
  blender --background --python tools/blender/cephalaspis_lyelli.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Cephalaspis.fbx (Swim: pivot at the body centre,
facing -Y, shield up). About 1.6 units long.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_early_fish as ef  # noqa: E402
import nh_dev_fish as df  # noqa: E402
import nh_foil as nf  # noqa: E402

NAME = "Cephalaspis"

SHIELD = (0.66, 0.54, 0.36)
SHIELD_DARK = (0.42, 0.33, 0.21)
SHIELD_UNDER = (0.80, 0.74, 0.60)
FIELD = (0.26, 0.20, 0.13)
TILE = (0.52, 0.42, 0.28)
OPENING = (0.05, 0.04, 0.03)
BACK = (0.26, 0.20, 0.13)
FLANK = (0.48, 0.38, 0.25)
BELLY = (0.80, 0.72, 0.56)
BLOTCH = (0.18, 0.13, 0.08)
FIN = (0.40, 0.32, 0.22)
FIN_EDGE = (0.64, 0.54, 0.38)
RAY = (0.22, 0.16, 0.10)

# Outline (dorsal view, Agassiz / Stensio restorations): shield snout-to-horn-tip ~0.42 of the
# length and about as wide; slender cornua running back along the trunk, a deep notch between
# horn and trunk for the pectoral flap.
HALF = [
    (0.00, -0.80), (0.10, -0.795), (0.19, -0.77), (0.26, -0.72), (0.305, -0.66), (0.335, -0.58),
    (0.350, -0.48), (0.352, -0.39), (0.342, -0.29), (0.326, -0.20), (0.310, -0.14), (0.296, -0.10),
    (0.282, -0.075),                                  # cornual tip
    (0.266, -0.11), (0.252, -0.17), (0.232, -0.24), (0.204, -0.30), (0.170, -0.345),
    (0.135, -0.366), (0.10, -0.372), (0.05, -0.372), (0.00, -0.372),
]
RIM = 0.10
EYE_Y, EYE_X = -0.555, 0.038


def dome(y):
    """Shield height: low at the snout, rising to the back (side restorations)."""
    return 0.055 + 0.105 * nh.smoothstep(-0.82, -0.40, y)


def posterior(p):
    return p.y > -0.38 and abs(p.x) <= 0.12


def top_z(p, d):
    mid = 1.0 - nh.smoothstep(0.0, 0.30, abs(p.x))
    return dome(p.y) * df.rise(d, RIM) * (0.35 + 0.65 * mid ** 1.3)


def bot_z(p, d):
    deep = 0.30 + 0.6 * nh.smoothstep(-0.65, -0.40, p.y) * (1.0 - nh.smoothstep(0.08, 0.20, abs(p.x)))
    return -deep * 0.085 * nh.smoothstep(0.0, RIM * 1.2, d) ** 0.8


def field(p, d):
    """1 on the sensory fields: strips inside both side margins and one behind the eyes."""
    lat = (1.0 - nh.smoothstep(0.030, 0.045, abs(d - 0.06))) * nh.smoothstep(-0.72, -0.64, p.y) \
        * (1.0 - nh.smoothstep(-0.36, -0.28, p.y))
    med = (1.0 - nh.smoothstep(0.020, 0.032, abs(p.x))) * nh.smoothstep(-0.50, -0.48, p.y) \
        * (1.0 - nh.smoothstep(-0.42, -0.40, p.y))
    return max(lat, med)


def shield_color(p, d, top):
    if not top:
        return SHIELD_UNDER
    c = nh.lerp(SHIELD, SHIELD_DARK, 0.4 * nh.smoothstep(0.02, 0.15, d))
    c = nh.lerp(c, SHIELD_UNDER, 0.35 * df.tubercles(p, 70.0))
    f = field(p, d)
    if f > 0:
        c = nh.lerp(c, nh.lerp(FIELD, TILE, df.tesserae(p, 0.018, 0.25)), f)
    return c


class RidgeProfile(ef.Profile):
    """Osteostracan trunk: triangular-ish section with a rounded dorsal ridge, bulging flanks
    and a broad, flatter belly (never a rounded square)."""

    def point(self, y, a, grow=0.0):
        c, s = math.cos(a), math.sin(a)
        w = self.W(y) + grow
        if s >= 0:
            ex_x, ex_z, h = 2.0 / 2.0, 2.0 / 1.45, self.HT(y) + grow
            # flanks lean in towards the ridge: narrower high up
            w *= 1.0 - 0.35 * s ** 2
        else:
            ex_x, ex_z, h = 2.0 / 2.6, 2.0 / 2.6, self.HB(y) + grow
        return Vector((w * math.copysign(abs(c) ** ex_x, c), y,
                       self.CZ(y) + h * math.copysign(abs(s) ** ex_z, s)))


TRUNK = RidgeProfile([
    (-0.42, 0.110, 0.150, 0.050, -0.004),
    (-0.30, 0.106, 0.150, 0.052, -0.002),
    (-0.15, 0.090, 0.128, 0.048, 0.004),
    (0.00, 0.072, 0.100, 0.041, 0.012),
    (0.15, 0.053, 0.070, 0.033, 0.025),
    (0.30, 0.035, 0.042, 0.023, 0.046),
    (0.45, 0.021, 0.025, 0.015, 0.072),
    (0.62, 0.010, 0.012, 0.008, 0.108),
    (0.80, 0.002, 0.003, 0.002, 0.150),
], power=2.2)


def scale_color(co, u, v):
    return ef.countershade(v, BACK, FLANK, BELLY, co, BLOTCH, 0.35)


def fin_color(base, tip):
    return lambda co, n: nh.lerp(base, tip, 0.5 + 0.5 * ef.mottle(co, 40.0))


def build():
    mb = nh.MeshBuilder()
    df.domed_slab(mb, HALF, top_z, bot_z, shield_color, spacing=0.026, posterior=posterior)
    # median crest along the back of the shield, running on to the trunk ridge
    mb.add(nh.tube([(0, -0.50, top_z(Vector((0, -0.50)), 0.3) - 0.006),
                    (0, -0.42, dome(-0.42) + 0.012), (0, -0.36, TRUNK.CZ(-0.36) + TRUNK.HT(-0.36) + 0.006)],
                   [0.008, 0.014, 0.008], sides=6, scale_xy=(0.7, 1.0)), SHIELD_DARK)
    # eyes close together on top, pineal and nasohypophysial openings in front
    for s in (1, -1):
        z = top_z(Vector((s * EYE_X, EYE_Y)), 0.3)
        mb.add(nh.uv_ellipsoid((s * EYE_X, EYE_Y, z - 0.002), (0.024, 0.030, 0.012), 10, 5), SHIELD_DARK)
        ef.eye(mb, (s * EYE_X, EYE_Y, z + 0.002), (s * 0.4, -0.1, 0.9), 0.017, iris=(0.62, 0.52, 0.28))
    mb.add(nh.uv_ellipsoid((0, -0.61, top_z(Vector((0, -0.61)), 0.3)), (0.009, 0.020, 0.005), 8, 4), OPENING)
    ef.scale_shell(mb, TRUNK, -0.40, 0.80, 34, 16, scale_color, lift=0.003, fade_y=(0.45, 0.75))
    fin = fin_color(FIN, FIN_EDGE)
    # small dorsal fin on the trunk ridge
    y0 = 0.02
    z0 = TRUNK.CZ(y0) + TRUNK.HT(y0) - 0.008
    mb.add(nf.foil((0, y0, z0), (0, 1, 0), (0, 0.55, 1),
                   [(0.0, 0.0, 0.15), (0.04, 0.035, 0.13), (0.075, 0.08, 0.115), (0.09, 0.10, 0.11)],
                   0.014, rows=8, nc=8), fin)
    # epicercal tail: the axis turns up; a large hypochordal lobe below it, a low fringe above
    y0 = 0.30
    z0 = TRUNK.CZ(y0) - TRUNK.HB(y0) + 0.006
    mb.add(nf.foil((0, y0, z0), (0, 1, 0.22), (0, 0.45, -1),
                   [(0.0, 0.0, 0.48), (0.08, 0.07, 0.45), (0.15, 0.17, 0.42), (0.21, 0.29, 0.40),
                    (0.235, 0.35, 0.39)], 0.022, rows=10, nc=9), fin)
    y0 = 0.50
    z0 = TRUNK.CZ(y0) + TRUNK.HT(y0) - 0.004
    mb.add(nf.foil((0, y0, z0), (0, 1, 0.20), (0, 0.3, 1),
                   [(0.0, 0.0, 0.30), (0.02, 0.05, 0.28), (0.032, 0.14, 0.26)], 0.008, rows=5, nc=6), fin)
    # paired pectoral flaps (the first paired fins) in the notch between horn and trunk
    for s in (1, -1):
        mb.add(nf.foil((s * 0.105, -0.365, -0.012), (0, 1, 0.05), (s * 1.0, 0.85, -0.12),
                       [(0.0, 0.0, 0.17), (0.06, -0.015, 0.19), (0.12, 0.0, 0.18), (0.17, 0.04, 0.14),
                        (0.19, 0.08, 0.11)], 0.018, rows=10, nc=9), fin)
    return df.finish(mb, NAME, roughness=0.5)


if __name__ == "__main__":
    nh.run(build, NAME, views=((35, 35), (-90, 8), (0, 80), (-150, 20)), background=df.PREVIEW["background"])
