"""
Procedural Archaeocidaris wortheni (Early Carboniferous of North America, a Palaeozoic sea
urchin with a test about 5 cm across) for map colonies (Fixed style).

A round, somewhat flattened purple-brown test: five narrow ambulacral zones of small plates
alternate with five broad interambulacra, each of two columns of large plates; every large
plate carries one big rounded tubercle with a long, stout, buff spine banded darker and
covered in small thorns. Far fewer but much longer spines than a modern urchin. It rests on
its short lower spines. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/archaeocidaris_wortheni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Archaeocidaris.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

NAME = "Archaeocidaris"
R = 0.30            # test radius
FLAT = 0.72
TZ = 0.25           # test centre height

TEST_DARK = (0.24, 0.10, 0.16)
TEST_MID = (0.42, 0.20, 0.26)
AMBUL = (0.55, 0.36, 0.30)
TUBERCLE = (0.72, 0.56, 0.48)
SPINE_A = (0.70, 0.56, 0.36)
SPINE_B = (0.34, 0.22, 0.14)
THORN = (0.80, 0.68, 0.48)


def tp(d):
    return Vector((d.x * R, d.y * R, d.z * R * FLAT + TZ))


def direction(lon, lat):
    return Vector((math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)))


def build():
    rng = random.Random(7)
    mb = nh.MeshBuilder()

    for _ in range(5):          # keep the spine randomness as before (was a scatter of shell bits)
        rng.uniform(0, math.tau)
        rng.uniform(0.38, 0.55)

    # test: interambulacra purple-brown, ambulacra paler narrow bands
    def test_col(co, n):
        c = co - Vector((0, 0, TZ))
        lon = math.atan2(c.y, c.x)
        k = (lon / (math.tau / 5)) % 1.0
        if abs(k - 0.5) > 0.44:
            return AMBUL
        t = 0.5 + 0.5 * noise.noise(co * 14.0)
        return nh.lerp(TEST_DARK, TEST_MID, t)
    mb.add(nh.ellipsoid((0, 0, TZ), (R, R, R * FLAT), subdivisions=3), test_col)

    # apical disc
    mb.add(nh.ellipsoid((0, 0, TZ + R * FLAT), (0.06, 0.06, 0.015), 2), AMBUL)

    # large plates: each interambulacrum has FOUR columns at the ambitus (the Archaeocidaris
    # diagnostic), fewer towards the poles; every plate carries one primary tubercle (a sunken
    # scrobicule ring round a boss) with one long, slender, thorny spine
    rows = [(64, 2, 0.50), (45, 3, 0.62), (25, 4, 0.68), (6, 4, 0.70), (-13, 4, 0.64),
            (-32, 3, 0.36), (-52, 2, 0.15)]
    half = math.radians(29)                      # half width of an interambulacrum
    for ia in range(5):
        centre = (ia + 0.5) * math.tau / 5 + math.radians(90)
        for ri, (latd, ncol, Lbase) in enumerate(rows):
            lat = math.radians(latd)
            stag = (0.5 if ri % 2 else 0.0)
            for ci in range(ncol):
                f = (ci + 0.5) / ncol - 0.5        # -0.5 .. 0.5 across the area
                lon = centre + f * 2 * half * (0.9 if ncol < 4 else 1.0) + stag * math.radians(3)
                d = direction(lon, lat)
                p = tp(d)
                nrm = Vector((d.x, d.y, d.z / FLAT)).normalized()
                # scrobicule: a low pale ring, then the boss and mamelon
                mb.add(nh.uv_ellipsoid(tuple(p - nrm * 0.004), (0.036, 0.036, 0.036), 8, 4),
                       lambda co, n: nh.lerp(TEST_MID, TUBERCLE, 0.45))
                mb.add(nh.uv_ellipsoid(tuple(p + nrm * 0.018), (0.016, 0.016, 0.016), 6, 4), TUBERCLE)
                if latd < -40:
                    L = Lbase * rng.uniform(0.9, 1.1)          # short stubs it rests on
                    out = (nrm + Vector((0, 0, -0.6))).normalized()
                else:
                    L = Lbase * rng.uniform(0.85, 1.12)
                    out = (nrm + Vector((0, 0, 0.12 if latd > -20 else -0.1))
                           + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * 0.16).normalized()
                base = p + nrm * 0.026
                r0 = 0.014 if L > 0.3 else 0.016

                def spine_col(co, n, b=base, L=L):
                    t = (co - b).length / L
                    band = (t * 6.0) % 1.0
                    c = nh.lerp(SPINE_A, SPINE_B, 0.6 if band < 0.25 else 0.0)
                    return nh.lerp(c, (0.95, 0.88, 0.70), max(0.0, n.dot(Vector((-0.4, -0.5, 0.75)))) ** 12 * 0.35)
                # milled collar, then a nearly cylindrical shaft tapering only near the tip
                pts = [base, base + out * 0.012, base + out * 0.03] + [base + out * (0.03 + (L - 0.03) * k / 4) for k in range(1, 5)]
                rads = [r0 * 0.75, r0 * 1.25, r0 * 1.0] + [r0 * 0.95, r0 * 0.85, r0 * 0.5, 0.002]
                mb.add(nh.tube(pts, rads, sides=5), spine_col)
                if L > 0.3:
                    # rows of small backward thorns along the shaft
                    side = out.cross(Vector((0, 0, 1)))
                    if side.length < 1e-3:
                        side = Vector((1, 0, 0))
                    side.normalize()
                    up = side.cross(out).normalized()
                    nth = int(L / 0.09)
                    for t in range(1, nth):
                        q = base + out * (0.05 + (L - 0.08) * t / nth)
                        a = t * 2.4 + ci
                        dd = (side * math.cos(a) + up * math.sin(a)).normalized()
                        mb.add(nh.tube([q + dd * r0 * 0.6, q + dd * (r0 + 0.016) - out * 0.010], [0.005, 0.0], sides=3), THORN)

    # small ambulacral spines / tube feet
    for ia in range(5):
        lon = ia * math.tau / 5 + math.radians(90)
        for lat in range(-50, 75, 8):
            d = direction(lon, math.radians(lat))
            p = tp(d)
            nrm = Vector((d.x, d.y, d.z / FLAT)).normalized()
            mb.add(nh.tube([p, p + nrm * 0.04], [0.006, 0.0], sides=4), (0.70, 0.50, 0.46))

    obj = mb.to_object(NAME, roughness=0.65)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.25, 0.32, 0.30), views=((35, 30), (-90, 10), (10, 75)))
