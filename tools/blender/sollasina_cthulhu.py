"""
Procedural Sollasina cthulhu (Silurian ophiocistioid, Herefordshire fossil site, ~3 cm).

A tiny armoured, sea-urchin-like animal: a rounded test of tightly fitting plates, with five
columns of nine long, jointed tube feet each (45 in all, each wrapped in calcite plates) that
it spread like the legs of a spider to crawl and to catch food; the mouth underneath has
a ring of five jaw teeth. Greenish-grey plates with pale seams, the feet banded. Faces -Y,
pivot on the sea floor.

Output: Assets/Resources/Models/Species/SollasinaCthulhu.fbx
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa
import nh_echino_kit as k  # noqa
from mathutils import Vector, noise  # noqa

NAME = "SollasinaCthulhu"
PLATE = (0.52, 0.56, 0.46)
SEAM = (0.20, 0.22, 0.18)
FOOT0 = (0.58, 0.62, 0.50)
FOOT1 = (0.30, 0.34, 0.28)
TOOTH = (0.92, 0.90, 0.80)
R, FLAT, ZC = 0.30, 0.78, 0.50


def build():
    rng = random.Random(20)
    mb = nh.MeshBuilder()
    def col(co, n):
        c = noise.cell(co * 11.0)
        t = min(1.0, c * 2.6)
        return nh.lerp(PLATE, SEAM, 0.45 * (1 - t) ** 2.5)
    mb.add(nh.ellipsoid((0, 0, ZC), (R, R, R * FLAT), subdivisions=4), col)
    # mouth underneath: five teeth
    for j in range(5):
        a = j / 5 * math.tau
        b = Vector((math.cos(a) * 0.035, math.sin(a) * 0.035, ZC - R * FLAT * 0.97))
        k.spine(mb, b, Vector((0, 0, -1)) + Vector((math.cos(a), math.sin(a), 0)) * -0.2, 0.05, 0.016, TOOTH, TOOTH, sides=4, taper=0.2)
    # 5 columns x 9 jointed tube feet, long and spread outward like a spider's legs
    for kk in range(5):
        phi = kk / 5 * math.tau + math.pi / 2
        for i in range(9):
            t = i / 8
            th = math.radians(142 - 112 * t)     # from near the mouth up toward the top
            d = Vector((math.sin(th) * math.cos(phi), math.sin(th) * math.sin(phi), math.cos(th)))
            base = Vector((d.x * R, d.y * R, d.z * R * FLAT + ZC))
            out = Vector((d.x, d.y, 0.0)).normalized()
            # lower feet reach out and down to the floor, upper ones rise and arch over
            lift = 0.2 + 0.6 * t
            dirv = (out * 1.0 + Vector((0, 0, lift - 0.45))).normalized()
            Lf = 0.42 * (1.0 - 0.15 * t) * rng.uniform(0.92, 1.08)
            p1 = base + dirv * Lf * 0.5 + Vector((0, 0, 0.05 * Lf))
            p2 = base + dirv * Lf + Vector((0, 0, -0.08 * Lf * (1 - t)))
            def fcol(co, n, b=base, L=Lf):
                s = (co - b).length / L * 9
                return nh.lerp(FOOT0, FOOT1, 0.8 * (1 if int(s) % 2 else 0))
            mb.add(nh.tube([base - d * 0.01, p1, p2], [0.017, 0.014, 0.008], sides=6), fcol, smooth=False)
            mb.add(nh.ellipsoid(tuple(p2), (0.011, 0.011, 0.011), subdivisions=1), FOOT0)
    return k.finish(mb, NAME, 0.55)

if __name__ == "__main__":
    k.run(build, NAME, views=((40, 25), (0, 82), (-90, 8)))
