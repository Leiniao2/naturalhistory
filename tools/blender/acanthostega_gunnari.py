"""
Procedural Acanthostega gunnari for the map: one of the earliest four-limbed vertebrates,
from the Late Devonian (Famennian, about 365 million years ago) Britta Dal Formation of
East Greenland; about 60 cm long.

A tetrapod that still lived like a fish: it had internal gills as well as lungs, a
broad, flat skull with the eyes on top, a slim body, and a long, deep tail fringed above
and below by a tall fin supported by bony rays. Its limbs were short, paddle-like and
could hardly bear its weight on land; each forelimb ended in eight digits (more than the
five of later tetrapods), the hind limbs too had eight. It probably lived in shallow,
weedy river channels, ambushing prey.

Smooth skin loft (nh_dev_fish), deep rayed tail fin webs, short limbs swept back ending in
webbed eight-digit paddles. Colours are
unknown: mottled olive-brown with a pale belly.

Usage:
  blender --background --python tools/blender/acanthostega_gunnari.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Acanthostega.fbx (Swim: pivot at the body centre,
facing -Y). About 1.6 units long.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_early_fish as ef  # noqa: E402
import nh_dev_fish as df  # noqa: E402

NAME = "Acanthostega"

BACK = (0.30, 0.28, 0.17)
FLANK = (0.52, 0.48, 0.32)
BELLY = (0.84, 0.78, 0.58)
BLOTCH = (0.12, 0.12, 0.07)
FIN = (0.34, 0.32, 0.20)
FIN_EDGE = (0.60, 0.56, 0.38)
RAY = (0.18, 0.17, 0.10)
MOUTH = (0.09, 0.06, 0.05)
TOOTH = (0.92, 0.88, 0.76)
LIMB = (0.40, 0.38, 0.23)

# Slender, fully aquatic body after Coates 1996 (fig. 31, dorsal skeletal reconstruction) and
# the Commons life restorations: head ~0.20 of the length, broad and parabolic (width ~0.15 L,
# wider than the trunk), trunk depth ~0.12 L, width ~0.135 L, tail ~0.43 L with a deep
# rayed fin above (from the hips) and below (from behind the vent).
PROF = ef.Profile([
    (-0.80, 0.040, 0.015, 0.012, 0.000),
    (-0.76, 0.076, 0.024, 0.020, 0.000),
    (-0.68, 0.102, 0.032, 0.027, 0.002),
    (-0.58, 0.122, 0.044, 0.038, 0.004),
    (-0.49, 0.124, 0.056, 0.050, 0.006),
    (-0.42, 0.110, 0.074, 0.068, 0.008),
    (-0.24, 0.108, 0.098, 0.090, 0.010),
    (-0.06, 0.102, 0.094, 0.086, 0.010),
    (0.10, 0.078, 0.074, 0.066, 0.008),
    (0.28, 0.044, 0.054, 0.046, 0.007),
    (0.48, 0.022, 0.038, 0.032, 0.006),
    (0.68, 0.010, 0.020, 0.016, 0.006),
    (0.80, 0.002, 0.003, 0.003, 0.006),
], power=lambda y: 2.5 if y < -0.48 else 2.05)


def mouth_z(y):
    return PROF.CZ(y) - PROF.HB(y) * 0.10


def skin_color(co, u, v):
    c = ef.countershade(v, BACK, FLANK, BELLY)
    # dark mottled spots on the back and flanks (as in the Tamura restoration; colour inferred)
    c = nh.lerp(c, BLOTCH, 0.8 * nh.smoothstep(0.12, 0.26, ef.mottle(co, 22.0, 4.0)) * nh.smoothstep(-0.3, 0.3, v))
    if co.y < -0.62 and abs(u) > 0.5:
        c = nh.lerp(c, MOUTH, 1.0 - nh.smoothstep(0.003, 0.008, abs(co.z - mouth_z(co.y))))
    return c


def limb(mb, s, y, out, down, back, length, r0, digits=8):
    """Short limb swept back along the flank, ending in a broad, flat, webbed paddle of eight
    digits (Coates & Clack 1990: eight in the hand; Coates 1996: eight in the foot)."""
    root = PROF.point(y, -0.45, -0.012)
    root.x *= s
    # upper limb out and back, forearm/shin swept back along the flank (swimming pose)
    knee = root + Vector((s * out, back * 0.6, -down)).normalized() * length * 0.5
    foot = knee + Vector((s * out * 0.35, back, -down * 0.45)).normalized() * length * 0.45
    col = lambda co, n: nh.lerp(BELLY, LIMB, nh.smoothstep(-0.6, 0.4, n.z))  # noqa: E731
    mb.add(nh.tube([root, root.lerp(knee, 0.5), knee], [r0 * 1.35, r0 * 1.0, r0 * 0.85], sides=10), col)
    mb.add(nh.ellipsoid(knee, (r0 * 0.9,) * 3, subdivisions=2), col)
    mb.add(nh.tube([knee, knee.lerp(foot, 0.5), foot], [r0 * 0.85, r0 * 0.75, r0 * 0.7], sides=10), col)
    d = (foot - knee)
    d.z = 0.0
    d = d.normalized()
    side = Vector((s, 0, 0))
    palm = foot + d * length * 0.10 + Vector((0, 0, -r0 * 0.25))
    mb.add(nh.tube([foot, palm], [r0 * 0.7, r0 * 0.8], sides=10, scale_xy=(1.0, 0.45)), LIMB)
    tips = []
    for k in range(digits):
        a = -0.62 + 1.24 * k / (digits - 1)
        dirv = (d * math.cos(a) + side * math.sin(a)).normalized()
        tip = palm + dirv * length * 0.40 * (0.7 + 0.3 * math.cos(a * 1.6)) + Vector((0, 0, -r0 * 0.15))
        tips.append(tip)
        mb.add(nh.tube([palm, palm.lerp(tip, 0.5), tip], [r0 * 0.24, r0 * 0.18, r0 * 0.08], sides=5), LIMB)
    # web almost to the tips: a paddle, not a hand
    web = [palm - d * r0 * 0.5] + [palm.lerp(t, 0.92) for t in tips]
    mb.add(nh.flat_panel([tuple(v) for v in web], thickness=r0 * 0.16), FIN, smooth=False)


def build():
    mb = nh.MeshBuilder()
    df.skin(mb, PROF, PROF.y0, PROF.y1, skin_color, ny=72, na=32)
    rays = lambda n: ef.ray_color(FIN, RAY, FIN_EDGE, n)  # noqa: E731
    # deep, leaf-shaped tail fin of long rays above (from the hips) and below (behind the vent)
    df.web(mb, PROF, 0.10, 0.80, lambda u: (0.05 * u, 0.085 * df.bump(u, 0.6, 0.05) + 0.004), rays(18),
           side=1, n=ef.ray_cols(18), rows=2)
    df.web(mb, PROF, 0.24, 0.80, lambda u: (0.05 * u, -(0.068 * df.bump(u, 0.6, 0.05) + 0.004)), rays(14),
           side=-1, n=ef.ray_cols(14), rows=2)
    for s in (1, -1):
        limb(mb, s, -0.43, 0.8, 0.5, 0.7, 0.16, 0.028)   # small forelimb
        limb(mb, s, 0.07, 0.8, 0.5, 0.8, 0.20, 0.032)    # larger hind paddle
    df.teeth(mb, PROF, -0.78, -0.60, mouth_z, 9, 0.008, TOOTH)
    # eyes on top of the flat skull in slightly raised orbits, about mid-skull
    for s in (1, -1):
        p = PROF.point(-0.625, 1.12)
        p.x *= s
        mb.add(nh.uv_ellipsoid(tuple(p - Vector((0, 0, 0.004))), (0.030, 0.038, 0.015), 14, 9),
               lambda co, n: nh.lerp(BACK, FLANK, 0.3))
        look = Vector((0.6 * s, -0.25, 0.75)).normalized()
        ef.eye(mb, p + Vector((0, 0, 0.005)), look, 0.018, iris=(0.72, 0.60, 0.25))
    return df.finish(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **df.PREVIEW)
