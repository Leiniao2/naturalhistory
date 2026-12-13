"""
Procedural Capinatator praetermissus (Burgess Shale giant arrow worm, ~10 cm).

A long, slim, torpedo-shaped body; a rounded head ringed by a crown of about 50 long,
curved grasping spines in two fans (about 25 a side) that close over prey; a pair of
lateral fins on the rear body and a broad, rounded tail fin. Translucent amber-cream body with
darker gut line, glossy dark amber spines. Swim style: pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/capinatator_praetermissus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Capinatator.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_edi_kit as kit  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

BODY = (0.88, 0.80, 0.66)
GUT = (0.62, 0.46, 0.30)
FIN = (0.94, 0.90, 0.80)
SPINE = (0.42, 0.24, 0.10)
SPINE_TIP = (0.20, 0.10, 0.04)
EYE = (0.05, 0.04, 0.03)


def build():
    mb = nh.MeshBuilder()
    pts = [(0, -0.6 + 1.3 * i / 16, 0) for i in range(17)]
    radii = [0.055, 0.07, 0.09, 0.105, 0.113, 0.117, 0.117, 0.113, 0.106, 0.096, 0.084, 0.07, 0.056, 0.042, 0.029, 0.016, 0.0]
    mb.add(nh.tube(pts, radii, sides=20, scale_xy=(1.0, 0.85)),
           lambda co, n: nh.lerp(GUT, BODY, nh.smoothstep(0.01, 0.035, abs(co.x)) * 0.6 + 0.4 * nh.smoothstep(-0.5, 0.5, n.z)))
    mb.add(nh.uv_ellipsoid((0, -0.62, 0.0), (0.085, 0.075, 0.07), segments=18, rings=10), BODY)
    # fins (not preserved; inferred from living arrow worms): one pair of thin, leaf-shaped
    # lateral fins on the rear trunk and a rounded, spatulate tail fin round the tail tip
    for s in (-1, 1):
        out = []
        for k in range(19):
            u = k / 18
            y = 0.12 + 0.36 * u
            r = 0.09 - 0.05 * u                      # body radius there
            out.append((r * 0.7 + 0.085 * math.sin(math.pi * u) ** 0.8 * (1.15 - 0.4 * u), y, 0))
        for k in range(17, 0, -1):
            u = k / 18
            out.append((0.02, 0.12 + 0.36 * u, 0))
        f = nh.flat_panel(out, thickness=0.006)
        ec.mirror(f, s)
        mb.add(f, lambda co, n: nh.lerp(FIN, GUT, 0.25 * nh.smoothstep(0.08, 0.14, abs(co.x))))
    tail = []
    for k in range(25):
        a = math.radians(-70 + 320 * k / 24)
        tail.append((0.085 * math.sin(a), 0.71 + 0.075 * math.cos(a) * (1 if math.cos(a) > 0 else 1.6), 0))
    mb.add(nh.flat_panel(tail, thickness=0.006), FIN)
    # grasping spine crown: two fans curving forward and in
    for s in (-1, 1):
        for k in range(25):
            a = math.radians(-60 + 120 * k / 24)
            root = Vector((s * 0.05, -0.64, 0.0)) + Vector((0, 0, math.sin(a) * 0.05)) + Vector((s * 0.01 * math.cos(a), 0, 0))
            out = Vector((s * math.cos(a) * 0.95, -0.4, math.sin(a) * 0.75)).normalized()
            ln = 0.13 + 0.1 * math.cos(a * 1.3)
            tip = root + out * ln * 0.75 + Vector((-s * ln * 0.3, -ln * 0.45, -math.sin(a) * ln * 0.25))
            mid = root + out * ln * 0.6
            mb.add(nh.tube(kit.curve(root, mid, tip, 4), [0.0065, 0.0055, 0.004, 0.0025, 0.0], sides=5),
                   lambda co, n, r=root, ln=ln: nh.lerp(SPINE, SPINE_TIP, nh.smoothstep(0.1, 0.25, (co - r).length)), smooth=False)
        mb.add(nh.ellipsoid((s * 0.035, -0.6, 0.055), (0.012, 0.012, 0.01), subdivisions=1), EYE)
    return ec.centre(mb.to_object("Capinatator", roughness=0.35))


if __name__ == "__main__":
    ec.export(build, "Capinatator")
