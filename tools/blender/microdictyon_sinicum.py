"""
Procedural Microdictyon sinicum (Chengjiang lobopodian, ~8 cm).

A slender, ringed worm-like body on ten pairs of stubby, clawed lobopod legs; above
each leg pair the body carries a pair of round, net-patterned plates (the sclerites the
genus is named for) standing out from the flanks. A small rounded head with a pair of
short front feelers. Pinkish-ochre body, darker orange-brown plates with a pale mesh.
Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Microdictyon.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_edi_kit as kit  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

BODY = (0.86, 0.62, 0.50)
BODY_DARK = (0.66, 0.42, 0.34)
PLATE = (0.62, 0.34, 0.14)
MESH = (0.95, 0.80, 0.52)
CLAW = (0.30, 0.20, 0.14)


def net(cx, cy):
    def c(co, n):
        u, v = (co.z) * 140, (co.y - cy) * 140
        a = math.cos(u) * math.cos(v * 0.866 + u * 0.5) * math.cos(v * 0.866 - u * 0.5)
        return nh.lerp(PLATE, MESH, nh.smoothstep(0.25, 0.5, abs(a)))
    return c


# After the Junnn11 diagrammatic reconstruction (dorsal + lateral, Commons 2021) and the
# Chengjiang fossils (Commons "Microdictyon sinicum from the early Cambrian Chengjiang
# Lagerstatte"): slender tube, diameter ~0.06 of length; a long legless tapering anterior
# (~1/5 of the length); 10 pairs of long, slender annulated lobopods (~3-4x body depth)
# splaying out and down, the last pair trailing back; 9 pairs of oval net-like plates on
# the flanks above the leg bases (the first smaller).
Y0, Y1, R = -0.70, 0.70, 0.04


def zline(y):
    return 0.03 * nh.smoothstep(-0.4, -0.7, y)          # front raised a little


def build():
    mb = nh.MeshBuilder()
    pts, radii = [], []
    n = 56
    for i in range(n + 1):
        y = Y0 + (Y1 - Y0) * i / n
        pts.append((0, y, zline(y)))
        f = nh.smoothstep(-0.70, -0.36, y)               # anterior taper
        r = R * (0.35 + 0.65 * f) * (0.93 if i % 2 else 1.0)
        radii.append(r)
    radii[0], radii[-1] = R * 0.25, R * 0.4
    mb.add(nh.tube(pts, radii, sides=12), kit.ringed(BODY, BODY_DARK, period=0.025, axis=1))
    mb.add(nh.uv_ellipsoid((0, Y1, 0.0), (R * 0.75, R * 0.6, R * 0.7), segments=10, rings=6), BODY)
    nleg = 10
    for i in range(nleg):
        y = -0.36 + i * 0.112
        last = i == nleg - 1
        for sd in (-1, 1):
            d = (sd * (0.75 if not last else 0.45), 0.65 if last else 0.06 * (i - 4) / 5, -0.85)
            kit.lobopod(mb, (sd * R * 0.7, y, -R * 0.4), d, 0.22 if not last else 0.17, 0.016, BODY,
                        claw=CLAW, rings=7)
            if i < 9:
                pr = 0.028 if i == 0 else 0.042
                pl = nh.uv_ellipsoid((0, 0, 0), (0.007, pr * 1.15, pr * 0.85), segments=18, rings=8)
                for v in pl.verts:
                    if v.co.x > 0:
                        v.co.x *= 2.2                     # domed outer face
                nh.transform(pl, Matrix.Rotation(math.radians(-25), 4, "Y"))
                if sd < 0:
                    ec.mirror(pl, -1)
                c = (sd * R * 0.95, y, R * 0.55)
                nh.transform(pl, Matrix.Translation(c))
                mb.add(pl, net(c[0], c[1]))
    return ec.centre(mb.to_object("Microdictyon", roughness=0.55))


if __name__ == "__main__":
    ec.export(build, "Microdictyon")
