"""
Procedural Limacina helicina (sea butterfly, a shelled pteropod of Arctic and subarctic seas;
shell up to about 1-1.5 cm) for the map (Float style).

A tiny planktonic snail that 'flies' through the water by flapping two wing-like lobes of its
foot (parapodia). Its thin, glassy, brownish-violet shell is coiled to the left (sinistral)
with a low, sunken spire and a wide aperture; the wings spread from the aperture, translucent
and tinged violet-black at the rims. Shown swimming, shell hanging below the wings.
Built with nh_b3_gastropods_shell. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/limacina_helicina.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LimacinaHelicina.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_gastropods_shell as gs  # noqa: E402

SHELL = (0.55, 0.42, 0.40)
SHELL_LIGHT = (0.80, 0.72, 0.70)
WING = (0.62, 0.52, 0.58)
RIM = (0.20, 0.12, 0.22)
BODY = (0.35, 0.22, 0.30)


def shell_col(u, th, a, p):
    c = nh.lerp(SHELL, SHELL_LIGHT, 0.5 + 0.5 * math.cos(a))
    g = 0.5 + 0.5 * math.sin(th * 20)
    return tuple(x * (0.9 + 0.1 * g) for x in c)


def wing(sx):
    """A rounded, slightly cupped wing from the aperture out to the side."""
    pts = []
    n = 24
    for i in range(n):
        t = i / n * math.tau
        x = 0.30 + 0.30 * math.cos(t)
        y = 0.18 * math.sin(t) + 0.04 * math.cos(t)
        pts.append((sx * x, y, 0.0))
    bm = nh.flat_panel(pts, thickness=0.02)
    for v in bm.verts:
        r = abs(v.co.x)
        v.co.z += 0.12 * (r / 0.6) ** 2      # tips curved up, mid-flap
    return bm


def build():
    mb = nh.MeshBuilder()
    bm, info = gs.coil(turns=3.2, W=4.0, T=0.4, S=0.92, sides=26, steps=36, r_end=0.22,
                       color=shell_col, aperture_col=BODY, sinistral=True)
    gs.orient(bm, info, at=(0.0, 0.0, 0.0), down=(0, -0.2, 1.0), axis=(0.0, 1.0, -0.4))
    mb.add(bm)
    for sx in (-1, 1):
        def wc(co, n, s=sx):
            return nh.lerp(WING, RIM, nh.smoothstep(0.42, 0.58, abs(co.x)))
        w = wing(sx)
        nh.transform(w, __import__("mathutils").Matrix.Translation(Vector((0, -0.05, 0.10))))
        mb.add(w, wc)
    mb.add(nh.ellipsoid((0, -0.05, 0.07), (0.10, 0.08, 0.06), subdivisions=2), BODY)
    obj = mb.to_object("LimacinaHelicina", roughness=0.25)
    # pivot at the centre of the bounds
    vs = obj.data.vertices
    c = [(min(v.co[i] for v in vs) + max(v.co[i] for v in vs)) / 2 for i in range(3)]
    for v in vs:
        v.co -= Vector(c)
    return obj


if __name__ == "__main__":
    nh.run(build, "LimacinaHelicina", background=(0.05, 0.15, 0.25), views=((35, 25), (-90, 8), (0, 85), (180, 20)))
