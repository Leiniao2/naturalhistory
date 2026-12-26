"""
Procedural fire salamander (Salamandra salamandra) for map colonies.

Europe's best-known salamander, 15-25 cm long, a stout, slow, glossy amphibian of damp
hill and mountain forests: a broad, flat head with a rounded snout, big dark eyes and the large
poison glands (parotoids) bulging behind them, a plump, round body with a row of gland pores
down each side of the back, four short, sturdy legs (four fingers, five toes, no claws) and a
round tail a little shorter than the body. Painted in its warning colours, shiny jet black with
bright yellow blotches where they are on the real animal: a big patch over each parotoid gland,
a spot on each upper eyelid and one on the snout, two irregular rows of elongated blotches down
the back and on along the tail, a few smaller flank spots, and a patch on the top of each upper
arm and thigh; the belly dark grey. Built with nh_co_land_quad. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/salamandra_salamandra.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SalamandraSalamandra.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_co_land_quad as q  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

NAME = "SalamandraSalamandra"
C = q.srgb
BLACK = C(0.05, 0.05, 0.06)
BELLY = C(0.16, 0.15, 0.16)
YELLOW = C(0.99, 0.78, 0.04)
YELLOW_DEEP = C(0.97, 0.66, 0.03)
PORE = C(0.02, 0.02, 0.02)
EYE = (0.003, 0.003, 0.003)

CENTRE = [(0, -0.70, 0.085), (0, -0.58, 0.092), (0, -0.46, 0.098), (0, -0.25, 0.100), (0, -0.02, 0.100),
          (0, 0.14, 0.095), (0.01, 0.32, 0.080), (0.05, 0.50, 0.066), (0.12, 0.66, 0.054),
          (0.22, 0.78, 0.045), (0.33, 0.84, 0.038)]
AX = q.Axis(CENTRE, 8)
S_HEAD = 0.22
S_TAIL = 0.86
LEGS = []


def body_radius(s):
    t = s / AX.total
    pts = [(0.0, 0.03), (0.05, 0.065), (0.12, 0.078), (0.17, 0.072), (0.22, 0.075), (0.30, 0.092),
           (0.45, 0.098), (0.55, 0.088), (0.62, 0.068), (0.80, 0.042), (1.0, 0.012)]
    for (t0, r0), (t1, r1) in zip(pts, pts[1:]):
        if t <= t1:
            return r0 + (r1 - r0) * (t - t0) / (t1 - t0)
    return pts[-1][1]


def body_parts():
    parts = []
    pts = [p for p, s in zip(AX.pts, AX.len) if s >= S_HEAD - 0.06]
    ss = [s for s in AX.len if s >= S_HEAD - 0.06]
    rr = [body_radius(s) for s in ss]
    rr[-1] = 0.0
    parts.append(nh.tube(pts, rr, sides=20, scale_xy=(1.0, 0.86)))
    # broad flat head with a rounded snout, and the bulging parotoid glands behind the eyes
    parts.append(nh.uv_ellipsoid((0, -0.60, 0.088), (0.078, 0.11, 0.050), 22, 12,
                                 deform=lambda v: 1.0 - 0.12 * max(0.0, v.z) ** 2))
    parts.append(nh.uv_ellipsoid((0, -0.665, 0.08), (0.058, 0.055, 0.040), 16, 10))
    for sx in (1, -1):
        parts.append(nh.uv_ellipsoid((sx * 0.052, -0.515, 0.112), (0.036, 0.062, 0.030), 14, 10))   # parotoids
        parts.append(nh.uv_ellipsoid((sx * 0.050, -0.615, 0.118), (0.028, 0.03, 0.022), 12, 8))     # eye bulge
    # short sturdy legs, held out to the sides
    for sx in (1, -1):
        LEGS.append((sx, True, Vector((sx * 0.07, -0.40, 0.09)), Vector((sx * 0.155, -0.38, 0.085)),
                     Vector((sx * 0.175, -0.43, 0.025)), Vector((sx * 0.18, -0.45, 0.010)),
                     Vector((sx * 0.3, -1, 0)).normalized()))
        LEGS.append((sx, False, Vector((sx * 0.07, 0.08, 0.088)), Vector((sx * 0.165, 0.06, 0.085)),
                     Vector((sx * 0.19, 0.12, 0.025)), Vector((sx * 0.20, 0.14, 0.010)),
                     Vector((sx * 0.6, -0.8, 0)).normalized()))
    for sx, front, sh, el, wr, palm, fwd in LEGS:
        r0, r1, r2 = (0.040, 0.032, 0.026) if front else (0.046, 0.035, 0.028)
        parts.append(nh.tube([sh, el, wr], [r0, r1, r2], sides=12))
        parts.append(nh.uv_ellipsoid(palm + fwd * 0.01, (0.03, 0.032, 0.014), 10, 6))
    return parts


# ---------------------------------------------------------------- paint

def lateral(co):
    """(s, angle round the body from the top (+ = the animal's left... sign of x), distance)."""
    s, d, i = AX.at(co)
    p = AX.pts[i]
    t = AX.frame(i)
    side = t.cross(Vector((0, 0, 1))).normalized()
    off = co - p
    return s, math.atan2(-off.dot(side), off.z), d


def make_spots():
    rnd = random.Random(7)
    spots = []   # (s, angle, half length, half width in radians)
    for sgn in (1, -1):
        s = S_HEAD + 0.06 + rnd.uniform(0.0, 0.05)
        while s < AX.total - 0.12:
            on_tail = s > S_TAIL
            L = rnd.uniform(0.035, 0.07) * (0.75 if on_tail else 1.0)
            spots.append((s + L, sgn * rnd.uniform(0.45, 0.75), L, rnd.uniform(0.22, 0.34)))
            s += 2 * L + rnd.uniform(0.04, 0.08)
        # a few smaller flank spots
        for _k in range(4):
            spots.append((rnd.uniform(S_HEAD + 0.08, S_TAIL - 0.05), sgn * rnd.uniform(1.35, 1.75),
                          rnd.uniform(0.018, 0.028), rnd.uniform(0.15, 0.22)))
    return spots


SPOTS = make_spots()


def is_leg(co):
    s, d, _i = AX.at(co)
    return d > body_radius(s) * 1.2 and S_HEAD < s < S_TAIL + 0.05 and co.z < 0.13


def in_spot(co, s, ang, edge=0.0):
    wob = 0.18 * noise.noise(co * 40.0)
    for (cs, ca, L, W) in SPOTS:
        e = ((s - cs) / L) ** 2 + ((ang - ca) / W) ** 2
        if e < 1.0 + wob + edge:
            return True
    return False


def paint(co, n):
    s, ang, d = lateral(co)
    up = n.z
    wob = 0.15 * noise.noise(co * 40.0)
    if is_leg(co):
        # a yellow patch on the top of the upper arm and thigh, black lower leg and foot
        for sx, front, sh, el, wr, palm, fwd in LEGS:
            m = sh.lerp(el, 0.65)
            if (co - m).length < 0.04 + 0.01 * wob and up > -0.1:
                return YELLOW_DEEP
        return BLACK
    if s < S_HEAD + 0.04:
        # head: parotoid patches, eyelid spots, a snout spot
        for sx in (1, -1):
            if (Vector((co.x - sx * 0.052, (co.y + 0.515) * 0.62, 0)).length < 0.034 + 0.006 * wob
                    and co.z > 0.095):
                return YELLOW
            if (Vector((co.x - sx * 0.05, co.y + 0.615, 0)).length < 0.020 + 0.004 * wob) and co.z > 0.125:
                return YELLOW
        if Vector((co.x * 1.2, co.y + 0.665, 0)).length < 0.016 + 0.004 * wob and up > 0.5:
            return YELLOW
        return BLACK if up > -0.4 else BELLY
    if up < -0.55:
        return BELLY
    if in_spot(co, s, ang):
        return YELLOW
    # the gland pores down each side of the back
    if S_HEAD < s < S_TAIL and 0.9 < abs(ang) < 1.15 and (s * 60.0) % 1.0 < 0.22:
        return PORE
    return BLACK


# ---------------------------------------------------------------- crisp details

def details(surf):
    out = []
    for sx in (1, -1):
        c = Vector((sx * 0.055, -0.615, 0.122))
        look = Vector((sx, -0.5, 0.35)).normalized()
        out.append((nh.uv_ellipsoid(c, (0.022, 0.024, 0.02), 14, 10),
                    lambda co, n, cc=c, lk=look: C(0.80, 0.80, 0.78) if (co - cc).normalized().dot(
                        (lk + Vector((0, -0.3, 0.8))).normalized()) > 0.975 else EYE))
        hit, nrm = surf.ray((sx * 0.3, -0.69, 0.095), (-sx, 0.0, 0.0))
        if hit is not None:
            out.append((nh.ellipsoid(hit, (0.004, 0.004, 0.003), 1), PORE))
    for sx, front, sh, el, wr, palm, fwd in LEGS:
        lengths = (0.024, 0.032, 0.034, 0.026) if front else (0.022, 0.03, 0.036, 0.032, 0.022)
        out += q.toes(palm, fwd, lengths, 1.5 if front else 1.7, 0.0085, BLACK)
    return out


def build():
    return q.build(NAME, body_parts(), paint, details, voxel=0.0125, smooth=4, max_tris=None,
                   contrast=0.25, passes=1, roughness=0.18)


# ---------------------------------------------------------------- the larva (species.json form)
#
# Fire salamanders give birth to aquatic larvae in cool streams: born ~2.5-3 cm long, they grow to
# ~5-7 cm before metamorphosis (Wikipedia; AmphibiaWeb). Brownish-olive, finely mottled darker,
# pale below, with a small yellowish spot at the base of each leg, three pairs of bushy red
# external gills, a broad flat head and a tail fin rising from the middle of the back.
# Modelled at 0.3 of the adult's length (6 cm against 20 cm), beside the adult.

LARVA = "--larva" in sys.argv
OLIVE = C(0.36, 0.30, 0.18)
OLIVE_DARK = C(0.16, 0.13, 0.08)
PALE = C(0.62, 0.58, 0.46)
LIMB_SPOT = C(0.92, 0.80, 0.36)
GILL = C(0.78, 0.30, 0.28)
LARVA_LEGS = []


def larva_parts():
    parts = []
    ys = [-0.17, -0.12, -0.04, 0.04, 0.10, 0.17, 0.24, 0.30]
    rs = [0.030, 0.034, 0.036, 0.032, 0.024, 0.016, 0.009, 0.0]
    parts.append(nh.tube([(0, y, 0.035) for y in ys], rs, sides=18, scale_xy=(1.0, 0.9)))
    parts.append(nh.uv_ellipsoid((0, -0.19, 0.034), (0.042, 0.055, 0.024), 20, 12))           # broad flat head
    parts.append(nh.uv_ellipsoid((0, 0.16, 0.042), (0.006, 0.16, 0.046), 12, 16))            # tail fin
    for sx in (1, -1):
        for front, y0 in ((True, -0.10), (False, 0.06)):
            sh = Vector((sx * 0.025, y0, 0.03))
            el = Vector((sx * 0.055, y0 - 0.005, 0.022))
            ft = Vector((sx * 0.065, y0 + (-0.02 if front else 0.01), 0.004))
            LARVA_LEGS.append((sx, front, ft))
            parts.append(nh.tube([sh, el, ft], [0.010, 0.007, 0.006], sides=8))
    return parts


def larva_paint(co, n):
    if n.z < -0.4:
        return PALE
    for sx, front, ft in LARVA_LEGS:
        root = Vector((sx * 0.028, -0.10 if front else 0.06, 0.04))
        if (co - root).length < 0.012:
            return LIMB_SPOT
    m = noise.noise(co * 60.0) + 0.5 * noise.noise(co * 140.0)
    return nh.lerp(OLIVE, OLIVE_DARK, nh.smoothstep(0.0, 0.6, m))


def larva_details(surf):
    out = []
    for sx in (1, -1):
        out.append((nh.ellipsoid((sx * 0.03, -0.215, 0.047), (0.007, 0.007, 0.006), 2), EYE))
        # three bushy external gills behind the head, swept back and out
        for k in range(3):
            root = Vector((sx * 0.036, -0.155 + 0.010 * k, 0.045 - 0.008 * k))
            d = Vector((sx * 0.75, 0.55, 0.35 - 0.25 * k)).normalized()
            tip = root + d * (0.046 - 0.005 * k)
            out.append((nh.tube([root, root.lerp(tip, 0.5), tip], [0.004, 0.0035, 0.001], sides=6), GILL))
            for j in range(4):
                b = root.lerp(tip, 0.25 + 0.2 * j)
                side = d.cross(Vector((0, 0, 1))).normalized()
                for sgn in (1, -1):
                    out.append((nh.tube([b, b + (side * sgn * 0.6 + d * 0.4).normalized() * 0.008], [0.0016, 0.0], sides=4), GILL))
    for sx, front, ft in LARVA_LEGS:
        fwd = Vector((sx * 0.3, -1 if front else -0.6, 0)).normalized()
        out += q.toes(ft, fwd, (0.008, 0.011, 0.012, 0.009) if front else (0.008, 0.011, 0.013, 0.011, 0.008),
                      1.5, 0.0028, OLIVE_DARK)
    return out


def build_larva():
    return q.build(NAME + "Larva", larva_parts(), larva_paint, larva_details, voxel=0.005, smooth=4, max_tris=None,
                   contrast=0.2, passes=1, roughness=0.3)


if __name__ == "__main__" and LARVA:
    nh.run(build_larva, NAME + "Larva", ground=(0.40, 0.33, 0.24), background=(0.55, 0.58, 0.55),
           views=((35, 30), (-90, 8), (0, 80)))
elif __name__ == "__main__":
    nh.run(build, NAME, ground=(0.40, 0.33, 0.24), background=(0.55, 0.58, 0.55),
           views=((35, 30), (-90, 8), (0, 80)))
