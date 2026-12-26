"""
Procedural Ophiocoma wendtii (Caribbean reef brittle star, disc ~2 cm, arms to ~10 cm).

A small rounded disc with five long, whip-like, spiny arms, banded dark brown and cream, with
the arm tips often held up and curled. It hides in reef crevices by day and comes out at night
to wave its arms and trap drifting particles, rowing itself along in jerky strokes.
Faces -Y (no arm points straight forward), pivot on the sea floor.

Output: Assets/Resources/Models/Species/OphiocomaWendtii.fbx
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa
import nh_echino_kit as k  # noqa
from mathutils import Vector, noise  # noqa

NAME = "OphiocomaWendtii"
DISC = (0.20, 0.14, 0.10)
DISC2 = (0.48, 0.34, 0.20)
DARK = (0.16, 0.11, 0.08)
CREAM = (0.88, 0.80, 0.62)
SPINE = (0.80, 0.72, 0.56)
R, RD, AW = 1.0, 0.17, 0.040
BENDS = [(-0.9, 0.3), (0.8, 1.7), (-0.7, 2.6), (1.0, 0.8), (-0.85, 1.2)]


def build():
    rng = random.Random(6)
    mb = nh.MeshBuilder()
    h = 0.075
    def dcol(co, n):
        return nh.lerp(DISC, DISC2, 0.5 + 0.5 * noise.noise(co * 35))
    mb.add(nh.ellipsoid((0, 0, 0.055 + h * 0.5), (RD, RD, h), subdivisions=3, deform=lambda v: 1 + 0.06 * math.cos(5 * math.atan2(v.y, v.x))), dcol)
    for kk in range(5):
        a0 = kk / 5 * math.tau + math.pi / 2 + math.pi / 5
        amp, ph = BENDS[kk]
        n = 32
        pts = []
        p = Vector((math.cos(a0), math.sin(a0), 0)) * RD * 0.7
        step = (R - RD * 0.7) / (n - 1) * 1.1
        ang = a0
        for i in range(n):
            t = i / (n - 1)
            z = 0.045 + 0.3 * max(0.0, t - 0.7) ** 1.6 * (1 if kk % 2 == 0 else 0.3)
            pts.append(Vector((p.x, p.y, z)))
            ang = a0 + amp * math.sin(t * 3.0 + ph) * t
            p = p + Vector((math.cos(ang), math.sin(ang), 0)) * step
        rad = [AW * (1 - 0.8 * i / (n - 1)) + 0.005 for i in range(n)]
        rad[-1] = 0.0
        L = [0.0]
        for i in range(1, n):
            L.append(L[-1] + (pts[i] - pts[i - 1]).length)
        def acol(co, nn, pts=pts, L=L):
            j = min(range(len(pts)), key=lambda q: (pts[q] - co).length_squared)
            band = int(L[j] / 0.07) % 2
            return CREAM if band else DARK
        mb.add(nh.tube(pts, rad, sides=7, scale_xy=(1.0, 0.8)), acol)
        for i in range(2, n - 2):
            d = (pts[i + 1] - pts[i - 1]).normalized()
            side = Vector((-d.y, d.x, 0)).normalized()
            for sg in (-1, 1):
                b = pts[i] + side * sg * rad[i] * 0.8
                tip = b + (side * sg * 0.9 + d * 0.3 + Vector((0, 0, -0.1))).normalized() * (rad[i] * 1.6 + 0.012)
                mb.add(nh.tube([b, tip], [0.004, 0.0], sides=3), SPINE, smooth=False)
    return k.finish(mb, NAME, 0.55)

if __name__ == "__main__":
    k.run(build, NAME, views=((30, 35), (0, 85), (-90, 8)))
