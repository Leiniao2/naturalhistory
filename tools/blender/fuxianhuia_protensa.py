"""
Procedural Fuxianhuia protensa (Chengjiang fuxianhuiid arthropod, ~11 cm).

A small, rounded head shield with a pair of stalked eyes and short antennae in front;
a long trunk: a broad thorax of overlapping tergites with drooping pleurae, narrowing
into a slim, limbless abdomen of ring segments that ends in a flat, paddle-like tail
fluke with two lobes. Many slender leg tips under the thorax. Dark olive-brown with
paler edges. Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Fuxianhuia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b2_cambrian_kit as ck  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

SHELL = (0.52, 0.38, 0.24)
SHELL_LIGHT = (0.66, 0.52, 0.34)
EDGE = (0.36, 0.25, 0.15)
ABD = (0.50, 0.37, 0.24)
LEG = (0.66, 0.52, 0.36)
EYE = (0.05, 0.04, 0.03)

# Head shield + thorax as one continuous shingled carapace (Fu et al. 2018 fossils,
# Jun restoration): semicircular head shield as wide as the front thorax, thorax widest
# just behind the head and tapering steadily into the narrow, limbless abdomen.
Y0, YH, Y1 = -0.86, -0.66, 0.12
NT = 17
SEG = (Y1 - YH) / NT
HW = 0.29


def half_w(y):
    if y < YH:                                   # semicircular head shield
        d = (YH - y) / (YH - Y0)
        return 0.27 * math.sqrt(max(0.0, 1 - d ** 2.2))
    t = (y - YH) / (Y1 - YH)
    return HW * (1 - 0.15 * t - 0.42 * t * t) * (1 + 0.04 * math.sin(math.pi * min(1, t * 3)))


def seg_frac(y):
    if y < YH:
        return max(0.0, (y - Y0) / (YH - Y0)), -1
    k = min(NT - 1, int((y - YH) / SEG))
    return (y - YH - k * SEG) / SEG, k


def carapace():
    ys, y = [], Y0
    while y < Y1:
        ys.append(y)
        f, k = seg_frac(y)
        y += 0.008 if (f > 0.65 or f < 0.12) else 0.02
    ys.append(Y1)
    radii = [1.0] * len(ys)
    radii[0] = 0.0
    bm = nh.tube([(0.0, y, 0.0) for y in ys], radii, sides=36)
    for v in bm.verts:
        y = v.co.y
        f, k = seg_frac(y)
        lobe = 0.0 if k < 0 else 0.03 * nh.smoothstep(0.35, 1.0, f)
        w = half_w(y) + lobe
        ht = (0.10 if k < 0 else 0.105 * (1 - 0.35 * k / NT)) + (0.008 if k >= 0 else 0) * f
        ht *= math.sqrt(max(0.05, half_w(y) / HW))
        x, z = v.co.x, v.co.z
        v.co.x = x * w
        v.co.z = ht * (z ** 0.8) - 0.01 * (1 - abs(z)) if z > 0 else 0.02 * z
        if k >= 0:   # backswept pleural tips
            v.co.y += 0.03 * nh.smoothstep(0.55, 1.0, abs(x)) * f
    return bm


def shell_col(co, n):
    f, k = seg_frac(co.y)
    c = nh.lerp(SHELL, SHELL_LIGHT, nh.smoothstep(0.4, 1.0, n.z) * 0.5)
    c = nh.lerp(c, EDGE, nh.smoothstep(0.8, 1.0, f) * 0.7 * (k >= 0))
    return nh.lerp(c, EDGE, nh.smoothstep(0.85, 1.0, abs(co.x) / max(half_w(co.y), 0.05)) * 0.5)


def build():
    mb = nh.MeshBuilder()
    mb.add(carapace(), shell_col)
    # small oval anterior sclerite carrying the eyes
    mb.add(nh.uv_ellipsoid((0, -0.87, 0.0), (0.07, 0.04, 0.03), segments=14, rings=7), SHELL)
    # abdomen: ~13 narrow ring tergites tapering to the telson
    ya, ye, n = 0.10, 0.70, 13
    mb.add(ec.segmented_trunk(ya, ye, n, lambda t: 0.115 * (1 - 0.55 * t), flat=0.62, sides=16,
                              pinch=0.9, tip=0.03),
           ec.banded(ABD, EDGE, ABD, ya, (ye - ya) / n, amount=0.5))
    # telson with a pair of oval tail flukes (forked tail fan)
    mb.add(ec.spike((0, ye - 0.02, 0), (0, ye + 0.12, 0.0), r=0.025, sides=8), SHELL)
    for s in (-1, 1):
        f = ec.paddle(0.15, 0.05, n=16, taper=0.5, thickness=0.012)
        nh.transform(f, Matrix.Rotation(math.radians(68), 4, "Z"))
        ec.mirror(f, s)
        nh.transform(f, Matrix.Translation((s * 0.015, ye - 0.01, 0)))
        mb.add(f, SHELL)
    # stalked eyes and short stout antennae at the front
    for s in (-1, 1):
        ck.stalked_eye(mb, (s * 0.04, -0.88, 0.01), (s * 0.10, -0.93, 0.025), 0.019, SHELL, EYE)
        ck.antenna(mb, (s * 0.05, -0.86, -0.015), s, 0.2, 0.016, LEG, spread=0.7)
    # many slender legs (2-3 per tergite) with tips just showing under the thorax
    for i in range(22):
        y = YH + 0.01 + i * (Y1 - YH - 0.04) / 21
        w = half_w(y)
        for s in (-1, 1):
            r = Vector((s * 0.04, y, -0.015))
            k = Vector((s * w * 0.7, y, -0.03))
            f = Vector((s * (w + 0.015), y + 0.03, -0.05))
            mb.add(ec.jointed_leg([r, k, f], 0.012, 0.005, sides=5), LEG)
    return ec.centre(mb.to_object("Fuxianhuia", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Fuxianhuia")
