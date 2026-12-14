"""
Procedural Mcnamaraspis kaprios for the map: a small plourdosteid arthrodire placoderm
from the Late Devonian (Frasnian, about 380 million years ago) Gogo reef of Western
Australia; about 25 cm long (Long 1995; the state fossil emblem of Western Australia).

Built with the reworked Dunkleosteus arthrodire builder (dunkleosteus_terrelli.py, imported
and re-parameterised here, not edited), like coccosteus_cuspidatus.py: voxel-fused body
loft, sculpted dermal plates with sutures, tuberculate bone, the cranio-thoracic joint gap,
orbital notches with sclerotic rings, gnathal blades and an opened lower jaw.
Mcnamaraspis proportions (WA Museum holotype photo, Long 1995; Wikipedia restoration;
Plourdosteus restorations as the closest well-restored relatives):

  * short, deep head shield with a bluntly pointed (cartilaginous) snout and a very large
    orbit (about a third of the head-shield length), set close to the snout;
  * head + thoracic armour about a third of the length; thoracic shield deep;
  * a fish-like, moderately stout rear body (not eel-like as in Coccosteus) tapering to a
    heterocercal, shark-like tail: upper lobe along the upturned axis, strong lower lobe;
  * a swept dorsal fin behind the median dorsal plate, pectorals from the notch behind the
    anterior lateral plate, small pelvics. All fins are aerofoils (ta.foil / ta.crescent).

Colours are unknown: silvery bone, brownish back, pale belly and rust-tinted fins as in
the Wikipedia restoration.

Usage:
  blender --background --python tools/blender/mcnamaraspis_kaprios.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Mcnamaraspis.fbx (Swim: pivot at the body centre,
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

NAME = "Mcnamaraspis"

# Snout at y = -0.98, caudal peduncle at 0.62, caudal lobes reach ~1.0. Joint at ~0.17 L,
# armour back edge at ~0.32 L, eye centre ~0.08 L behind the snout tip.
P = dict(
    NAME=NAME,
    Y_TIP=-0.98, Y_PED=0.62, Y_HINGE=-0.74, Y_JOINT=-0.65, Y_ARMOUR_END=-0.36, EYE_Y=-0.835,
    VOXEL=0.027, JAW_VOXEL=0.019,
    HALF_W=[(-0.99, 0.03), (-0.95, 0.085), (-0.88, 0.125), (-0.76, 0.155), (-0.60, 0.170), (-0.45, 0.172),
            (-0.32, 0.160), (-0.10, 0.132), (0.15, 0.096), (0.40, 0.062), (0.62, 0.036)],
    HALF_H_TOP=[(-0.99, 0.045), (-0.95, 0.105), (-0.88, 0.150), (-0.76, 0.200), (-0.60, 0.232), (-0.45, 0.240),
                (-0.32, 0.222), (-0.10, 0.180), (0.15, 0.130), (0.40, 0.082), (0.62, 0.046)],
    HALF_H_BOT=[(-0.99, 0.045), (-0.95, 0.095), (-0.88, 0.135), (-0.76, 0.175), (-0.60, 0.205), (-0.45, 0.210),
                (-0.32, 0.195), (-0.10, 0.158), (0.15, 0.112), (0.40, 0.068), (0.62, 0.038)],
    CENTER_Z=[(-0.99, -0.04), (-0.88, -0.01), (-0.5, 0.0), (0.2, 0.0), (0.62, 0.035)],
    ARMOUR=(0.62, 0.61, 0.56), ARMOUR_DARK=(0.36, 0.33, 0.29), ARMOUR_LIGHT=(0.80, 0.78, 0.72),
    SKIN_BACK=(0.26, 0.22, 0.18), SKIN_FLANK=(0.56, 0.54, 0.50), BELLY=(0.86, 0.84, 0.78),
    FIN_TIP=(0.42, 0.20, 0.13),
)
EYE_R = 0.060  # very large orbits (holotype)


def _plates():
    """Dunkleosteus plate seeds squeezed onto the shorter Mcnamaraspis shields."""
    head = [(-0.98 + (y + 0.98) * (0.33 / 0.48), p) for y, p in dk.HEAD_PLATES]
    thorax = [(-0.63 + (y + 0.50) * (0.27 / 0.34), p) for y, p in dk.THORAX_PLATES]
    return head, thorax


def armour_end_y(phi):
    """Back edge of the thoracic shield: median dorsal plate pointed behind; notched over
    the pectoral fin low on the flank."""
    notch = 0.05 * math.exp(-((phi - 1.38) / 0.18) ** 2)
    return P["Y_ARMOUR_END"] + 0.06 * max(0.0, math.cos(phi)) ** 4 - 0.03 * abs(math.cos(phi)) - notch


def orbit_field(p):
    """Bigger orbital notch than the Dunkleosteus default."""
    ey, ez = dk.EYE_Y, dk.eye_z()
    d = math.hypot((p.y - ey) / (EYE_R * 1.45), (p.z - ez) / (EYE_R * 1.35))
    if abs(p.x) < dk.w(p.y) * 0.5:
        return 0.0
    return 1.0 - nh.smoothstep(0.75, 1.05, d)


def add_eyes(mb, surf):
    """dk.add_eyes with a larger eye (EYE_R) and sclerotic ring."""
    ez = dk.eye_z()
    for s in (-1, 1):
        loc, _n, _i, _d = surf.ray_cast(Vector((s * 1.0, dk.EYE_Y, ez)), Vector((-s, 0.0, 0.0)))
        if loc is None:
            continue
        look = Vector((s * 0.88, -0.30, 0.22)).normalized()
        centre = loc - look * 0.016
        r = EYE_R
        mb.add(nh.ellipsoid(centre, (r, r, r), subdivisions=3),
               lambda co, n, c=centre, lk=look: (
                   dk.EYE if (co - c).normalized().dot(lk) > 0.88 else
                   dk.IRIS if (co - c).normalized().dot(lk) > 0.70 else (0.12, 0.10, 0.08)))
        side = look.cross(Vector((0, 0, 1))).normalized()
        upv = side.cross(look).normalized()
        count = 12
        for k in range(count):
            a0, a1 = k / count * math.tau, (k + 0.85) / count * math.tau
            pts = [centre + look * (r * 0.55) + (side * math.cos(a0 + (a1 - a0) * j / 3)
                                                  + upv * math.sin(a0 + (a1 - a0) * j / 3)) * r * 0.98
                   for j in range(4)]
            mb.add(nh.tube(pts, [0.012, 0.013, 0.013, 0.012], sides=6, scale_xy=(1.0, 0.55)),
                   dk.RING if k % 2 == 0 else dk.RING_DARK)


def add_fins(mb):
    up = Vector((0, 0, 1))
    zc, ht, hb, w = dk.zc, dk.ht, dk.hb, dk.w
    paint = dk.fin_paint(False)
    # swept dorsal fin behind the median dorsal plate
    y0, y1 = -0.16, 0.10
    r = Vector((0, y0, zc(y0) + ht(y0) - 0.025))
    e1 = Vector((0, y1 - y0, (zc(y1) + ht(y1)) - (zc(y0) + ht(y0))))
    lead, trail = ta.crescent(0.20, 0.04, 0.07, y1 - y0, 0.30)
    ta.foil(mb, r, e1, up, lead, trail, lambda q: 0.042 * (1 - q) ** 1.1 + 0.006, paint, ns=10, nc=9)
    # heterocercal caudal: upper lobe along the upturned axis, strong lower lobe
    yr = 0.42
    r = Vector((0, yr, zc(yr) + ht(yr) - 0.02))
    lead, trail = ta.crescent(0.40, 0.06, 0.06, 0.30, 0.40)
    ta.foil(mb, r, Vector((0, 1, 0.10)), Vector((0, 1.30, 1)), lead, trail,
            lambda q: 0.050 * (1 - q) ** 1.3 + 0.006, paint, ns=12, nc=9)
    yr = 0.44
    r = Vector((0, yr, zc(yr) - hb(yr) + 0.015))
    lead, trail = ta.crescent(0.27, 0.05, 0.05, 0.26, 0.30)
    ta.foil(mb, r, Vector((0, 1, -0.10)), Vector((0, 0.85, -1)), lead, trail,
            lambda q: 0.042 * (1 - q) ** 1.3 + 0.006, paint, ns=10, nc=9)
    for s in (1, -1):
        # pectoral: from the notch behind the anterior lateral plate, low on the flank
        y = -0.40
        r = Vector((s * w(y) * 0.86, y, zc(y) - hb(y) * 0.40))
        lead, trail = ta.crescent(0.28, 0.07, 0.04, 0.20, 0.22)
        ta.foil(mb, r, Vector((s * 0.12, 1, 0.08)), Vector((s * 0.80, 0.45, -0.50)), lead, trail,
                lambda q: 0.040 * (1 - q) ** 1.2 + 0.006, dk.fin_paint(True), ns=12, nc=9)
        # pelvic
        y = 0.16
        r = Vector((s * w(y) * 0.45, y, zc(y) - hb(y) * 0.85))
        lead, trail = ta.crescent(0.13, 0.02, 0.03, 0.10, 0.13)
        ta.foil(mb, r, Vector((s * 0.1, 1, 0.0)), Vector((s * 0.7, 0.5, -0.7)), lead, trail,
                lambda q: 0.024 * (1 - q) + 0.005, dk.fin_paint(True), ns=7, nc=6)


def setup():
    for k, v in P.items():
        setattr(dk, k, v)
    dk.HEAD_PLATES, dk.THORAX_PLATES = _plates()
    dk.armour_end_y = armour_end_y
    dk.orbit_field = orbit_field
    dk.add_eyes = add_eyes
    dk.add_fins = add_fins


def build():
    setup()
    return dk.build()


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.05, 0.18, 0.24))
