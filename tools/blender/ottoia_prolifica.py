"""
Procedural Ottoia prolifica (Burgess Shale archaeopriapulid worm, ~8 cm, up to ~16 cm).

A stout, densely annulated worm (length ~7x its width) lying in a gentle S-curve with
its front third raised and arched forward, as in the Smithsonian/Wikipedia
reconstructions. Front to back: the everted pharynx, a short bulb ringed by a crown
of pointed teeth around the mouth; the slimmer introvert (~1/4 of the length)
studded with rows of small backward-pointing hooks; a collar; the thick trunk with
~70 deep ring furrows in the geometry; and a slightly swollen rear end with a ring
of caudal hooks around the anus. Pinkish-purple trunk, paler tan introvert, dark
brown hooks and teeth. Faces -Y, pivot at the body centre (Swim; a burrower).

Output: Assets/Resources/Models/Species/Ottoia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.66, 0.40, 0.44)
FURROW = (0.42, 0.22, 0.27)
INTRO = (0.76, 0.52, 0.50)
HOOK = (0.30, 0.19, 0.12)
MOUTH = (0.25, 0.10, 0.11)

N = 220           # axis samples
T_PHAR = 0.045    # pharynx bulb end
T_INTRO = 0.25    # introvert end (collar)
RINGS = 70        # trunk annulations


def axis(t):
    """t 0 (mouth) .. 1 (tail). Rear trunk lies on the floor in a gentle side curve;
    the front third rises and arches forward."""
    y = -0.62 + 1.24 * t
    x = 0.10 * math.sin(t * math.pi * 1.6 + 0.3)
    lift = nh.smoothstep(0.50, 0.0, t)
    z = 0.44 * lift ** 1.2 - 0.12 * lift ** 6
    y += 0.06 * lift ** 1.5 - 0.20 * lift ** 4   # arch forward a little
    return Vector((x, y, z))


def ring_phase(t):
    return (t - T_INTRO) / (1.0 - T_INTRO) * RINGS


def radius(t):
    if t < T_PHAR:                       # pharynx bulb
        u = t / T_PHAR
        return 0.045 + 0.022 * math.sin(u * math.pi * 0.85)
    if t < T_INTRO:                      # introvert: narrower, swelling slightly to the rear
        u = (t - T_PHAR) / (T_INTRO - T_PHAR)
        return 0.058 + 0.012 * u
    u = (t - T_INTRO) / (1.0 - T_INTRO)
    base = 0.098 + 0.010 * math.sin(min(1.0, u * 1.3) * math.pi) - 0.012 * nh.smoothstep(0.75, 0.95, u)
    base += 0.010 * nh.smoothstep(0.93, 0.985, u)                 # swollen rear end
    if u < 0.02:                                                  # collar
        base = 0.07 + (base - 0.07) * u / 0.02
    f = ring_phase(t) % 1.0
    groove = math.exp(-((min(f, 1 - f)) / 0.12) ** 2)
    cap = math.sqrt(max(0.0, 1.0 - (max(0.0, u - 0.975) / 0.0255) ** 2))   # rounded rear end
    return base * (1.0 - 0.07 * groove * (1.0 - nh.smoothstep(0.96, 1.0, u))) * max(0.3, cap)


def build():
    mb = nh.MeshBuilder()
    ts = [i / N for i in range(N + 1)]
    pts = [axis(t) for t in ts]
    rr = [radius(t) for t in ts]
    rr[0] = 0.025
    rr[-1] = 0.03

    def colour(co, n):
        i = min(range(0, N + 1, 2), key=lambda k: (pts[k] - co).length_squared)
        t = ts[i]
        if t < T_INTRO:
            return nh.lerp(INTRO, BODY, nh.smoothstep(T_INTRO - 0.03, T_INTRO, t))
        f = ring_phase(t) % 1.0
        g = math.exp(-((min(f, 1 - f)) / 0.14) ** 2)
        return nh.lerp(BODY, FURROW, 0.65 * g)

    mb.add(nh.tube(pts, rr, sides=18), colour)

    def frame(t):
        c = axis(t)
        d = (axis(min(1.0, t + 0.005)) - axis(max(0.0, t - 0.005))).normalized()
        side = d.cross(Vector((0, 0, 1))).normalized()
        up = side.cross(d).normalized()
        return c, d, side, up

    # introvert hooks: staggered rows of small backward-pointing hooks
    rows = 13
    for i in range(rows):
        t = T_PHAR + 0.01 + (T_INTRO - T_PHAR - 0.02) * i / (rows - 1)
        c, d, side, up = frame(t)
        for k in range(14):
            a = (k + 0.5 * (i % 2)) / 14 * math.tau
            nrm = side * math.cos(a) + up * math.sin(a)
            p = c + nrm * radius(t) * 0.96
            mb.add(ec.spike(p, p + nrm * 0.013 + d * 0.012, r=0.0048, sides=3), HOOK, smooth=False)
    # crown of pharyngeal teeth around the mouth
    c, d, side, up = frame(0.0)
    for k in range(12):
        a = k / 12 * math.tau
        nrm = side * math.cos(a) + up * math.sin(a)
        p = c + nrm * 0.032 + d * 0.004
        mb.add(ec.spike(p, p + nrm * 0.012 - d * 0.026, r=0.008, sides=4), HOOK, smooth=False)
    mb.add(nh.ellipsoid(c - d * 0.003, (0.024, 0.024, 0.024), subdivisions=2), MOUTH)
    # caudal hooks around the rear end
    c, d, side, up = frame(0.985)
    for k in range(9):
        a = k / 9 * math.tau
        nrm = side * math.cos(a) + up * math.sin(a)
        p = c + nrm * radius(0.985) * 0.9
        mb.add(ec.spike(p, p + nrm * 0.022 + d * 0.012, r=0.007, sides=4), HOOK, smooth=False)
    return ec.centre(mb.to_object("Ottoia", roughness=0.45))


if __name__ == "__main__":
    ec.export(build, "Ottoia")
