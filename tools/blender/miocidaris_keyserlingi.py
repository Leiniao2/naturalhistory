"""
Procedural Miocidaris keyserlingi (Late Permian-Triassic pencil urchin, ~3 cm test).

One of the few urchin lineages to survive the end-Permian extinction and the ancestor of
all later sea urchins. A small rounded test of broad plates in the five-fold pattern, with
just a few thick, ridged, club-like primary spines (two per interambulacral column) and a
fringe of tiny secondary spines. Faces -Y, pivot on the sea floor.

Output: Assets/Resources/Models/Species/MiocidarisKeyserlingi.fbx
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa
import nh_echino_kit as k  # noqa
from mathutils import Vector  # noqa

NAME = "MiocidarisKeyserlingi"
R, FLAT, ZC = 0.20, 0.78, 0.0
TEST = (0.62, 0.52, 0.38)
TEST2 = (0.40, 0.30, 0.20)
SP0 = (0.50, 0.38, 0.26)
SP1 = (0.86, 0.78, 0.62)
FOOT = (0.80, 0.72, 0.58)


def build():
    rng = random.Random(9)
    mb = nh.MeshBuilder()
    def tcol(co, n):
        phi = math.atan2(co.y, co.x)
        return nh.lerp(TEST, TEST2, 1 - k.penta(phi) ** 0.5)
    k.urchin_test(mb, R, FLAT, ZC, tcol, 0.04)
    # big primaries: five interambulacral columns (midway between the ambulacra), 3 each
    for c in range(5):
        phi = (c + 0.5) / 5 * math.tau
        for j, th in enumerate((math.radians(78), math.radians(48), math.radians(14))):
            d = Vector((math.sin(th) * math.cos(phi), math.sin(th) * math.sin(phi), math.cos(th)))
            base = k.urchin_pt(d, R, FLAT, ZC)
            L = (0.50, 0.55, 0.40)[j]
            out = (d + Vector((0, 0, 0.1 if j == 0 else 0.0))).normalized()
            # thick club: fat in the middle, rounded blunt tip
            pts = [base - d * 0.01, base + out * L * 0.35, base + out * L * 0.75, base + out * L]
            mb.add(nh.tube(pts, [0.028, 0.030, 0.034, 0.024], sides=7, cap_start=False),
                   lambda co, n, b=base, L=L: nh.lerp(SP0, SP1, min(1, (co - b).length / L)), smooth=False)
            # ridges: thin rings of lighter colour are baked into the gradient; add a second tiny collar
            mb.add(nh.ellipsoid(tuple(base + out * L * 0.08), (0.036, 0.036, 0.012), subdivisions=1), TEST2)
    # secondary fringe
    for d in k.fib_dirs(120, rng, zmin=-0.4, jitter=0.06):
        base = k.urchin_pt(d, R, FLAT, ZC)
        k.spine(mb, base, d + Vector((0, 0, -0.2)), 0.07, 0.008, SP0, SP1, sides=4, taper=0.4)
    k.ambulacral_feet(mb, R, FLAT, ZC, FOOT, per_col=6, reach=0.04, r=0.006, zmin=-0.3)
    return k.finish(mb, NAME, 0.65)

if __name__ == "__main__":
    k.run(build, NAME)
