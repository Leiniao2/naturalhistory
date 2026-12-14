"""
Procedural Coccosteus cuspidatus for the map: a small arthrodire placoderm from the
Middle Devonian (late Eifelian - Givetian, about 390-385 million years ago) lake beds of
the Orcadian Basin, Scotland; about 30-40 cm long - a smaller, earlier relative of
Dunkleosteus.

Built with the reworked Dunkleosteus arthrodire builder (dunkleosteus_terrelli.py, imported
and re-parameterised here, not edited): voxel-fused body loft, sculpted dermal plates with
wandering sutures, tuberculate bone, the cranio-thoracic joint gap, orbital notches with
sclerotic rings, self-sharpening gnathal blades and an opened lower jaw. Coccosteus
differs in its proportions (Miles & Westoll 1968 reconstruction; Wikipedia figures):

  * head + thoracic armour about a third of the length, the median dorsal plate running
    back to a point on the midline; head shield about as long as wide, eyes large and
    close to the snout;
  * a slender, eel-like rear body (depth ~0.2 of the length at the armour), tapering
    into a long, nearly straight tail with a low epichordal fringe and a deeper hypochordal
    fringe, a long low dorsal fin behind the armour, small pectoral fins from the notch
    behind the anterior lateral plate and small pelvic fins. All fins are aerofoils
    (ta.foil / ta.crescent), as for Dunkleosteus and Titanichthys.

Colours are unknown: grey bone and skin like the Dunkleosteus model, pale belly.

Usage:
  blender --background --python tools/blender/coccosteus_cuspidatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Coccosteus.fbx (Swim: pivot at the body centre,
facing -Y).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import titanichthys_agassizi as ta  # noqa: E402  (aerofoil fins: foil, crescent)
import dunkleosteus_terrelli as dk  # noqa: E402  (arthrodire builder, re-parameterised below)

NAME = "Coccosteus"

# ---------------------------------------------------------------- proportions
# Same frame as the Dunkleosteus builder: snout at y = -0.98, here the tail tip near +1.0
# (length ~2.0). Armour back edge at ~0.33 L (y -0.32), cranio-thoracic joint at ~0.18 L,
# eye at ~0.06 L (closer to the snout than in Dunkleosteus), jaw hinge at ~0.14 L.
P = dict(
    NAME=NAME,
    Y_TIP=-0.98, Y_PED=0.98, Y_HINGE=-0.70, Y_JOINT=-0.62, Y_ARMOUR_END=-0.34, EYE_Y=-0.855,
    VOXEL=0.021, JAW_VOXEL=0.016,
    HALF_W=[(-0.99, 0.03), (-0.96, 0.09), (-0.88, 0.140), (-0.76, 0.170), (-0.60, 0.185), (-0.45, 0.185),
            (-0.32, 0.160), (-0.10, 0.112), (0.15, 0.076), (0.40, 0.050), (0.65, 0.031), (0.85, 0.020),
            (0.98, 0.012)],
    HALF_H_TOP=[(-0.99, 0.05), (-0.96, 0.12), (-0.88, 0.165), (-0.76, 0.195), (-0.60, 0.215), (-0.45, 0.220),
                (-0.32, 0.200), (-0.10, 0.165), (0.15, 0.120), (0.40, 0.075), (0.65, 0.042), (0.85, 0.025),
                (0.98, 0.014)],
    HALF_H_BOT=[(-0.99, 0.05), (-0.96, 0.10), (-0.88, 0.145), (-0.76, 0.175), (-0.60, 0.188), (-0.45, 0.188),
                (-0.32, 0.168), (-0.10, 0.142), (0.15, 0.102), (0.40, 0.064), (0.65, 0.036), (0.85, 0.021),
                (0.98, 0.012)],
    CENTER_Z=[(-0.99, -0.04), (-0.88, -0.01), (-0.5, 0.0), (0.98, 0.02)],
)


def _plates():
    """Dunkleosteus plate seeds squeezed onto the shorter Coccosteus shields."""
    head = [(-0.98 + (y + 0.98) * (0.36 / 0.48), p) for y, p in dk.HEAD_PLATES]
    thorax = [(-0.62 + (y + 0.50) * (0.28 / 0.34), p) for y, p in dk.THORAX_PLATES]
    return head, thorax


def armour_end_y(phi):
    """Back edge of the thoracic shield: the median dorsal plate runs back to a point on the
    midline; notched over the pectoral fin low on the flank."""
    notch = 0.05 * math.exp(-((phi - 1.38) / 0.18) ** 2)
    return P["Y_ARMOUR_END"] + 0.07 * max(0.0, math.cos(phi)) ** 4 - 0.03 * abs(math.cos(phi)) - notch


def add_fins(mb):
    up = Vector((0, 0, 1))
    zc, ht, hb, w = dk.zc, dk.ht, dk.hb, dk.w
    paint = dk.fin_paint(False)
    # long, low dorsal fin behind the median dorsal plate
    y0, y1 = -0.14, 0.20
    r = Vector((0, y0, zc(y0) + ht(y0) - 0.022))
    e1 = Vector((0, y1 - y0, (zc(y1) + ht(y1)) - (zc(y0) + ht(y0))))
    lead, trail = ta.crescent(0.20, 0.04, 0.07, y1 - y0, 0.30)
    ta.foil(mb, r, e1, up, lead, trail, lambda q: 0.040 * (1 - q) + 0.005, paint, ns=10, nc=9)
    # long tapering tail: low epichordal fringe, deeper hypochordal fringe (Miles & Westoll)
    # one leaf each side of the axis: highest a third of the way along, trailing edge
    # running all the way back to the tail tip (no lobes standing proud of the tip)
    for sgn, y0, h, sw, th in ((1, 0.42, 0.060, 0.20, 0.018), (-1, 0.30, 0.105, 0.24, 0.024)):
        y1 = 0.99
        z0 = zc(y0) + ht(y0) - 0.012 if sgn > 0 else zc(y0) - hb(y0) + 0.012
        z1 = zc(y1) + (0.002 if sgn > 0 else -0.002)
        lead, trail = ta.crescent(h, 0.03, -0.10, y1 - y0, sw)
        ta.foil(mb, Vector((0, y0, z0)), Vector((0, y1 - y0, z1 - z0)), up * sgn,
                lead, trail, lambda q, th=th: th * (1 - q) + 0.004, paint, ns=10, nc=12)
    # thin tail tip carrying the fringes to the end
    mb.add(nh.tube([(0, 0.84, zc(0.84)), (0, 0.94, zc(0.94)), (0, 1.03, zc(0.98) + 0.004)],
                   [0.020, 0.012, 0.0], sides=10, scale_xy=(0.8, 1.0)),
           lambda co, n: nh.lerp(dk.SKIN_FLANK, dk.SKIN_BACK, nh.smoothstep(-0.5, 0.8, n.z)))
    for s in (1, -1):
        # small pectoral: from the notch behind the anterior lateral plate
        y = -0.37
        r = Vector((s * w(y) * 0.86, y, zc(y) - hb(y) * 0.40))
        lead, trail = ta.crescent(0.25, 0.04, 0.04, 0.13, 0.18)
        ta.foil(mb, r, Vector((s * 0.12, 1, 0.08)), Vector((s * 0.80, 0.40, -0.55)), lead, trail,
                lambda q: 0.034 * (1 - q) + 0.005, dk.fin_paint(True), ns=10, nc=8)
        # small pelvic
        y = 0.14
        r = Vector((s * w(y) * 0.45, y, zc(y) - hb(y) * 0.85))
        lead, trail = ta.crescent(0.09, 0.015, 0.02, 0.08, 0.10)
        ta.foil(mb, r, Vector((s * 0.1, 1, 0.0)), Vector((s * 0.7, 0.5, -0.7)), lead, trail,
                lambda q: 0.020 * (1 - q) + 0.004, dk.fin_paint(True), ns=7, nc=6)


def setup():
    for k, v in P.items():
        setattr(dk, k, v)
    dk.HEAD_PLATES, dk.THORAX_PLATES = _plates()
    dk.armour_end_y = armour_end_y
    dk.add_fins = add_fins


def build():
    setup()
    return dk.build()


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.05, 0.18, 0.24))
