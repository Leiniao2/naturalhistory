"""
Procedural Caihong juji (Late Jurassic Tiaojishan Formation anchiornithid paravian, Hebei, about
161 million years old) gliding, for map colonies.

A crow-sized feathered dinosaur (about 40 cm long, 44 cm span, ~475 g; Hu et al. 2018), a close
relative of Anchiornis, with a low, elongated snout, a horn-like lacrimal crest over each eye
curving up at the tip, long pennaceous feathers on arms and legs, and a 178 mm tail fringed with
broad, asymmetric-vaned feathers along its length. Its name means "rainbow with the big crest":
head, neck, chest and tail-base feathers keep flat, platelet-like melanosomes like those of
hummingbirds, so they shimmered with iridescent colour; the rest was dark (black).

Built like anchiornis_huxleyi.py (shared wing, primary, vane and claw geometry from
archaeopteryx_lithographica.py, imported, not changed): gliding with all four wings spread,
real vaned feathers rather than slab panels. Caihong's own: the longer, lower snout, the lacrimal
crests, a tail frond along the whole tail, slightly longer hind-wing feathers and the colours.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/caihong_juji.py -- [--render out.png] [--views ...]

Output: Assets/Resources/Models/Species/Caihong.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import archaeopteryx_lithographica as ar  # noqa: E402
import anchiornis_huxleyi as an  # noqa: E402
import nh_co_birds_kit as co  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

NAME = "Caihong"
GREEN = (0.12, 0.62, 0.30)
GREEN_BLUE = (0.05, 0.40, 0.48)
MAGENTA = (0.60, 0.10, 0.52)
VIOLET = (0.30, 0.10, 0.55)
BLUE = (0.10, 0.22, 0.66)
BLACK = (0.035, 0.035, 0.045)
GLOSS = (0.09, 0.11, 0.18)
SKIN = (0.28, 0.24, 0.22)
CLAW = (0.12, 0.11, 0.10)
HORN = (0.30, 0.42, 0.32)

TAIL = [(0, 0.10, 0.004), (0, 0.20, 0.0), (0, 0.32, -0.004), (0, 0.44, -0.006), (0, 0.55, -0.006), (0, 0.62, -0.005)]
TAIL_R = [0.034, 0.017, 0.011, 0.008, 0.006, 0.004]


def tail_pt(t):
    f = t * (len(TAIL) - 1)
    i = min(int(f), len(TAIL) - 2)
    return Vector(TAIL[i]).lerp(Vector(TAIL[i + 1]), f - i)


def shimmer(a, b, co_, n):
    return co.shimmer(a, b, co_, n, amount=0.7, grain=0.15, freq=90)


def body_col(co_, n):
    x, y, z = co_
    under = nh.smoothstep(0.1, -0.5, n.z)
    if y < -0.335:
        return nh.lerp(BLACK, SKIN, 0.5)                       # the bare-skinned snout tip
    if y < -0.245:                                              # head: shimmering emerald
        return shimmer(GREEN, GREEN_BLUE, co_, n)
    if y < -0.12:                                               # neck: green-blue above, magenta throat
        top = shimmer(nh.lerp(GREEN, BLUE, nh.smoothstep(-0.24, -0.15, y)), VIOLET, co_, n)
        return nh.lerp(top, shimmer(MAGENTA, VIOLET, co_, n), under)
    if y < 0.02:                                                # chest magenta, upper back blue, fading to black
        bot = nh.lerp(shimmer(MAGENTA, VIOLET, co_, n), BLACK, nh.smoothstep(-0.07, 0.0, y))
        top = nh.lerp(shimmer(BLUE, VIOLET, co_, n), BLACK, nh.smoothstep(-0.06, 0.02, y))
        return nh.lerp(top, bot, under)
    if 0.08 < y < 0.26 and abs(x) < 0.03:                       # tail base iridescent too
        return nh.lerp(BLACK, shimmer(BLUE, GREEN_BLUE, co_, n), 0.6 * (1 - nh.smoothstep(0.18, 0.26, y)))
    return nh.lerp(BLACK, GLOSS, 0.4 * max(0.0, noise.noise(Vector(co_) * 50)))


def wing_col(co_, n):
    """Black flight feathers, the coverts near the body glossed blue-green."""
    ax = abs(co_.x)
    sheen = (1 - nh.smoothstep(0.08, 0.22, ax)) * 0.5
    c = nh.lerp(BLACK, nh.lerp(GREEN_BLUE, BLUE, 0.5), sheen)
    return nh.lerp(c, GLOSS, 0.5 if math.sin(ax * 120.0) > 0.85 else 0.0)


def vane_col(base, d, length, iridescent=0.0):
    def col(co_, n):
        s = (co_ - base).dot(d) / length
        c = nh.lerp(GLOSS, BLACK, nh.smoothstep(0.1, 0.5, s))
        return nh.lerp(c, BLUE, iridescent * (1 - nh.smoothstep(0.0, 0.4, s)))
    return col


def body_shells():
    s = []
    ys = [-0.17, -0.10, 0.0, 0.08, 0.13]
    rs = [0.052, 0.068, 0.07, 0.057, 0.04]
    s.append(nh.tube([(0, y, 0.0) for y in ys], rs, sides=18, scale_xy=(1.0, 0.85)))
    for sx in (-1, 1):
        s.append(nh.ellipsoid((sx * 0.048, -0.07, 0.012), (0.038, 0.078, 0.03), subdivisions=3))
    s.append(nh.tube([(0, -0.15, 0.012), (0, -0.21, 0.03), (0, -0.25, 0.048), (0, -0.272, 0.056)],
                     [0.043, 0.034, 0.03, 0.03], sides=14))
    s.append(nh.uv_ellipsoid((0, -0.28, 0.06), (0.03, 0.038, 0.028), segments=16, rings=12))
    # low, elongated snout (Hu et al. 2018), longer than Anchiornis'
    s.append(nh.tube([(0, -0.30, 0.054), (0, -0.335, 0.046), (0, -0.37, 0.039), (0, -0.40, 0.034)],
                     [0.022, 0.016, 0.010, 0.004], sides=12, scale_xy=(0.8, 0.75)))
    for sx in (-1, 1):  # feathered thighs
        s.append(nh.ellipsoid((sx * 0.044, 0.06, -0.035), (0.032, 0.062, 0.03), subdivisions=3))
    s.append(nh.tube(TAIL, TAIL_R, sides=10))
    return s


def build():
    parts = nh.MeshBuilder()
    for shell in body_shells():
        parts.add(shell, BLACK)
    body = parts.fuse(voxel=0.006, smooth=6, smooth_factor=0.5, max_tris=5000)
    ar.plumage(body)
    mb = nh.MeshBuilder()
    mb.add(body, body_col)
    for sx in (-1, 1):  # eyes set in the head, under the crest
        mb.add(nh.ellipsoid((sx * 0.024, -0.29, 0.068), (0.0075, 0.0095, 0.0085), subdivisions=2), (0.45, 0.26, 0.08))
        mb.add(nh.ellipsoid((sx * 0.028, -0.291, 0.069), (0.004, 0.005, 0.005), subdivisions=2), (0.02, 0.02, 0.02))
        # the lacrimal crest: a horn-like process over the eye, sideways at its base, curving up at the tip
        b = Vector((sx * 0.016, -0.30, 0.078))
        m = b + Vector((sx * 0.012, 0.012, 0.006))
        tip = b + Vector((sx * 0.016, 0.026, 0.022))
        mb.add(nh.tube([b, m, tip], [0.007, 0.005, 0.0], sides=7), lambda c_, n: shimmer(GREEN, GREEN_BLUE, c_, n))
    # small teeth along the jaw
    for sx in (-1, 1):
        for k in range(5):
            y = -0.315 - 0.014 * k
            p = Vector((sx * 0.009, y, 0.032 - 0.003 * k))
            mb.add(nh.tube([p, p + Vector((0, -0.001, -0.0045))], [0.0014, 0.0], sides=5), (0.92, 0.90, 0.82))
    # arm wings: lofted coverts and secondaries, primaries, three clawed fingers (Anchiornis' geometry)
    for side in (1, -1):
        mb.add(an.squeeze(ar.make_wing(side)[0]), wing_col)
        for x0, angle, length in ar.PRIMARIES:
            bm = an.squeeze(ar.primary(side, x0, angle, length)[0])
            tipx = ar.WING_ROOT + (x0 - ar.WING_ROOT) * an.KX
            a = math.radians(angle)
            d = Vector((side * math.cos(a) * an.KX, math.sin(a) * an.KY, 0)).normalized()
            base = Vector((side * tipx, an.LE + (ar.interp(ar.LEADING, min(x0, ar.HAND_END)) - an.LE) * an.KY, 0))
            mb.add(bm, vane_col(base, d, length * 0.7))
        for shell, col in ar.finger_claws(side):
            mb.add(an.squeeze(shell, ky=0.55), col)
    # hind legs trailing back with long vaned feathers on shin and foot
    for sx in (-1, 1):
        hip, knee, ankle = Vector((sx * 0.05, 0.07, -0.04)), Vector((sx * 0.075, 0.15, -0.055)), Vector((sx * 0.085, 0.26, -0.055))
        mb.add(nh.tube([hip, knee, ankle], [0.017, 0.011, 0.007], sides=8), BLACK)
        for k in range(8):
            t = k / 7
            p = knee.lerp(ankle, t)
            ang = math.radians(70 - 45 * t)
            d = Vector((sx * math.sin(ang), math.cos(ang), 0.0))
            ln = 0.08 + 0.07 * math.sin(math.pi * min(1.0, 0.2 + t * 0.8))
            mb.add(ar.tail_feather(p + Vector((0, 0, 0.002)), d, ln, width=0.032), vane_col(p, d, ln))
        for dx in (-0.012, 0.0, 0.012):
            tip = ankle + Vector((sx * dx, 0.045, -0.006))
            mb.add(nh.tube([ankle, ankle.lerp(tip, 0.6), tip], [0.005, 0.004, 0.0025], sides=5), SKIN)
            mb.add(nh.tube([tip, tip + Vector((0, 0.011, -0.007))], [0.0025, 0.0], sides=5), CLAW)
    # tail: broad, asymmetric-vaned feathers along the whole tail, iridescent at the base
    n = 13
    for k in range(n):
        t = 0.12 + 0.88 * k / (n - 1)
        base = tail_pt(t)
        ln = 0.05 + 0.07 * nh.smoothstep(0.1, 0.9, t)
        spread = math.radians(55 - 40 * t)
        irid = 0.6 * (1 - nh.smoothstep(0.1, 0.4, t))
        for side in (-1, 1):
            d = Vector((side * math.sin(spread), math.cos(spread), 0.0))
            mb.add(ar.tail_feather(base + Vector((side * 0.003, 0, 0.002)), d, ln, width=0.034), vane_col(base, d, ln, irid))
    tip = tail_pt(1.0)
    for side in (-1, 1):
        d = Vector((side * 0.1, 1.0, 0.0)).normalized()
        mb.add(ar.tail_feather(tip + Vector((side * 0.004, -0.01, 0.001)), d, 0.11, width=0.034), vane_col(tip, d, 0.11))
    return mb.to_object(NAME, roughness=0.6)


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.62, 0.72, 0.80), views=((35, 25), (20, 70), (0, 89), (180, -35)))
