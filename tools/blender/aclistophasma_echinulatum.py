"""
Procedural Aclistophasma echinulatum (Middle Jurassic of Daohugou, Inner Mongolia, about 165
million years old; an early stick insect) for map colonies (Ground style, mapLegs 3).

A long, slender stick insect about 5.6 cm long with short antennae, long legs whose femora
carry rows of spines, wings folded flat along the back (short leathery forewings and long
hind wings, opaque, with irregular dark veins from nh_venation "tegmen"), and a fringe of flat, leaf-like side extensions on the abdominal segments edged
with little spicules, giving it the outline of a fern frond. Green-brown with paler lobes.
Faces -Y, pivot on the ground.

Output: Assets/Resources/Models/Species/Aclistophasma.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_insects_fossil_kit as k  # noqa: E402

BODY = (0.30, 0.34, 0.16)
LOBE = (0.46, 0.50, 0.24)
DARK = (0.16, 0.16, 0.08)
WING = (0.40, 0.36, 0.20)
VEIN = (0.22, 0.20, 0.10)


def build():
    B = 0.07
    y0, y1 = -0.66, 0.62
    w = k.Walker(B, y0, y1, BODY, DARK)
    zc = B + 0.03
    parts = [
        (nh.ellipsoid((0, -0.53, zc + 0.005), (0.030, 0.040, 0.030), 2), k.shade(BODY)),     # head
        (nh.tube([(0, -0.50, zc), (0, -0.40, zc), (0, -0.15, zc), (0, 0.0, zc)], [0.022, 0.024, 0.030, 0.032],
                 sides=10), k.shade(BODY)),                                               # pro-, meso-, metathorax
    ] + k.abdomen(0.0, 0.60, 0.032, 0.014, z=zc, n=9, flat=0.8, cols=(k.shade(BODY), k.shade(LOBE)), overlap=0.8)
    k.segs(w.mb, parts, voxel=0.006, max_tris=3500)
    k.eyes(w.mb, 0.026, -0.55, zc + 0.012, 0.012)
    # leaf-like tergal extensions: flat lobes along each side of abdominal segments 2-8, edged with spicules
    for i in range(1, 8):
        yc = 0.0 + (i + 0.5) * 0.6 / 9
        wd = 0.035 + 0.04 * (1 - abs(i - 3.5) / 4.0)
        for s in (-1, 1):
            out = [(s * 0.015, yc - 0.028, zc + 0.01), (s * (0.015 + wd), yc - 0.012, zc + 0.012),
                   (s * (0.012 + wd * 1.05), yc + 0.02, zc + 0.012), (s * 0.015, yc + 0.03, zc + 0.01)]
            w.mb.add(nh.flat_panel(out if s > 0 else list(reversed(out)), thickness=0.006), k.shade(LOBE))
            tip = Vector((s * (0.012 + wd * 1.05), yc + 0.02, zc + 0.012))
            for j in range(3):
                p = Vector((s * (0.015 + wd * (0.5 + 0.25 * j)), yc - 0.012 + 0.012 * j, zc + 0.012))
                k.tube_col(w.mb, [p, p + Vector((s * 0.012, 0.004, 0.0))], [0.003, 0.0], DARK, sides=3)
            k.tube_col(w.mb, [tip, tip + Vector((s * 0.01, 0.01, 0))], [0.003, 0.0], DARK, sides=3)
    # large fore- and hind wings (Yang et al. 2021) folded flat along the back: forewing ~16 mm,
    # hind wing ~25 mm reaching about two thirds down the abdomen (susumaniid plan)
    wc = k.veined(WING, VEIN, VEIN)
    for s in (-1, 1):
        hw = [(0, -0.16, zc + 0.03), (s * 0.04, -0.12, zc + 0.028), (s * 0.042, 0.30, zc + 0.024), (s * 0.02, 0.40, zc + 0.026), (0, 0.42, zc + 0.03)]
        w.mb.add(nh.flat_panel(hw if s > 0 else list(reversed(hw)), thickness=0.006),
                 lambda co, n: wc(min(1.0, (co.y + 0.16) / 0.58), 0.5))
        k.veins_over(w.mb, k.outline_frame([(abs(x), y, z) for x, y, z in hw]),
                     dict(preset="tegmen", n_long=4, cross=0.06, depth=1), 5 + (s > 0), VEIN, 0.0012, 0.0095,
                     mirror=s < 0, max_cross=50)
        fw = [(0, -0.20, zc + 0.04), (s * 0.044, -0.16, zc + 0.036), (s * 0.044, 0.08, zc + 0.034), (s * 0.02, 0.15, zc + 0.036), (0, 0.16, zc + 0.04)]
        w.mb.add(nh.flat_panel(fw if s > 0 else list(reversed(fw)), thickness=0.008), k.shade((0.28, 0.24, 0.12)))
        k.veins_over(w.mb, k.outline_frame([(abs(x), y, z) for x, y, z in fw]),
                     dict(preset="tegmen", n_long=5, cross=0.07, depth=1), 7 + (s > 0), (0.14, 0.12, 0.06), 0.0012,
                     0.012, mirror=s < 0, max_cross=60)
        k.antenna(w.mb, (s * 0.01, -0.57, zc + 0.01), (s * 0.4, -1.0, 0.1), 0.09, 0.004, DARK, curl=0.05)
        k.tube_col(w.mb, [(s * 0.005, 0.60, zc), (s * 0.02, 0.62, zc + 0.005)], [0.005, 0.0], DARK, sides=4)  # cerci
    # long legs: forelegs far forward beside the head, hind legs far back; spiny femora
    w.leg(0, 0.02, -0.46, 0.09, 0.55, 0.05, 0.12, 0.20, r=0.008, spines=3, tarsus=0.05)
    w.leg(1, 0.025, -0.12, 0.13, 0.40, 0.06, 0.20, 0.55, r=0.008, spines=3, tarsus=0.05)
    w.leg(2, 0.025, -0.02, 0.13, 0.25, 0.06, 0.20, 0.55, r=0.009, spines=3, tarsus=0.05)
    return w.finish("Aclistophasma")


if __name__ == "__main__":
    nh.run(build, "Aclistophasma", background=(0.20, 0.24, 0.16), views=((35, 30), (0, 80), (-90, 8)))
