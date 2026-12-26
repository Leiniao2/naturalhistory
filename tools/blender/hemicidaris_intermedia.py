"""
Procedural Hemicidaris intermedia (Middle Jurassic-Early Cretaceous reef urchin, ~5 cm test).

A thick, rounded test with big plates carrying large knob-based primary spines: heavy,
cylindrical, finely ridged, slightly swollen toward the end, arranged in five wide columns,
with a fringe of tiny spines between them. A dome-sided test with a small mouth underneath.
Faces -Y, pivot on the sea floor.

Output: Assets/Resources/Models/Species/HemicidarisIntermedia.fbx
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa
import nh_echino_kit as k  # noqa
from mathutils import Vector  # noqa

NAME = "HemicidarisIntermedia"
R, FLAT, ZC = 0.24, 0.72, 0.0
TEST = (0.70, 0.62, 0.50)
TEST2 = (0.44, 0.36, 0.28)
SP0 = (0.40, 0.32, 0.24)
SP1 = (0.78, 0.66, 0.50)
FOOT = (0.80, 0.72, 0.60)


def build():
    rng = random.Random(21)
    mb = nh.MeshBuilder()
    def tcol(co, n):
        phi = math.atan2(co.y, co.x)
        return nh.lerp(TEST, TEST2, 1 - k.penta(phi) ** 0.6)
    k.urchin_test(mb, R, FLAT, ZC, tcol, 0.03)
    for c in range(5):
        phi = (c + 0.5) / 5 * math.tau
        for row, th in enumerate((78, 62, 46, 30, 14)):
            for sg in ((-1, 1) if row < 4 else (0,)):
                ph = phi + sg * math.radians(11)
                t = math.radians(th)
                d = Vector((math.sin(t) * math.cos(ph), math.sin(t) * math.sin(ph), math.cos(t)))
                base = k.urchin_pt(d, R, FLAT, ZC)
                L = (0.30, 0.36, 0.40, 0.36, 0.30)[row] * rng.uniform(0.9, 1.1)
                out = (d + Vector((0, 0, 0.08))).normalized()
                pts = [base - d * 0.01, base + out * L * 0.4, base + out * L]
                mb.add(nh.tube(pts, [0.022, 0.020, 0.026], sides=7, cap_start=False),
                       lambda co, n, b=base, L=L: nh.lerp(SP0, SP1, min(1, (co - b).length / L)), smooth=False)
    for d in k.fib_dirs(160, rng, zmin=-0.4, jitter=0.06):
        base = k.urchin_pt(d, R, FLAT, ZC)
        k.spine(mb, base, d, 0.05, 0.006, SP0, SP1, sides=4, taper=0.4)
    k.ambulacral_feet(mb, R, FLAT, ZC, FOOT, per_col=6, reach=0.04, r=0.006, zmin=-0.3)
    return k.finish(mb, NAME, 0.65)

if __name__ == "__main__":
    k.run(build, NAME)
