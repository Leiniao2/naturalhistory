"""
Procedural Pentamerus oblongus (early Silurian pentamerid brachiopod, Llandovery, shells
up to about 10 cm long, forming dense shell banks in Britain, the Baltic and North
America) for map colonies (Fixed style).

A cluster of large, smooth, elongate-oval, strongly biconvex shells living as they are
found in Silurian shell banks: upright, the big incurved beak of the deeper ventral valve
sunk in the mud and the anterior commissure facing up (whatever lies below the sea floor is flattened onto z = 0). Each shell shows fine growth
bands, a dark commissure line where the two valves meet and a faint median ridge (the
trace of the internal spondylium septum). Pale grey-buff shells. Faces -Y, pivot on the
sea floor (z = 0).

Usage:
  blender --background --python tools/blender/pentamerus_oblongus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PentamerusOblongus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_brachiopod as br  # noqa: E402

NAME = "PentamerusOblongus"
MUD = ((0.36, 0.36, 0.33), (0.52, 0.51, 0.46))
SHELL = (0.78, 0.72, 0.60)
SHELL_DARK = (0.56, 0.50, 0.40)
LINE = (0.20, 0.17, 0.13)

# (x, y, scale, yaw deg, lean deg)
SHELLS = ((0.0, 0.0, 1.0, 20, 8), (-0.40, 0.26, 0.85, 140, -12), (0.42, 0.20, 0.9, -60, 14),
          (0.14, -0.44, 0.7, 80, -16), (-0.36, -0.30, 0.65, 200, 12))


def shell(L=1.0, W=0.33, Dv=0.25, Dd=0.17):
    """Local frame: long axis +Z (beak at the bottom), ventral valve toward -Y."""
    def deform(n):
        # taper to the beak end (z < 0) and blunt the anterior end
        k = 1.0 - 0.35 * max(0.0, -n.z) ** 1.5
        return k
    bm = nh.uv_ellipsoid((0, 0, 0), (W, 1.0, L * 0.5), 28, 22, deform=deform)
    for v in bm.verts:
        v.co.y *= Dv if v.co.y < 0 else Dd
    nh.transform(bm, Matrix.Translation(Vector((0, 0, L * 0.5))))

    def col(co, n):
        t = co.z / L
        c = nh.lerp(SHELL_DARK, SHELL, 0.5 + 0.5 * t)
        c = nh.lerp(c, SHELL_DARK, 0.35 * nh.smoothstep(0.85, 0.98, math.cos(t * 75.0)))   # growth lines
        c = nh.lerp(c, SHELL_DARK, 0.2 * (0.5 + 0.5 * noise.noise(co * 8.0)))
        return c
    parts = [(bm, col)]
    # commissure: a thin dark groove line around the shell where the valves meet
    ring = []
    for k in range(41):
        a = 2 * math.pi * k / 40
        u = math.cos(a)                       # -1 beak .. 1 anterior
        kz = 1.0 - 0.35 * max(0.0, -u) ** 1.5
        ring.append(Vector((W * kz * 1.01 * math.sin(a), 0.0, L * 0.5 * (1 + u * kz * 1.005))))
    parts.append((nh.tube(ring, [0.007] * len(ring), sides=5), LINE))
    # trace of the median septum on the worn ventral valve (the 'cross' seen on bank tops)
    sep = []
    for k in range(9):
        u = 1.0 - 0.06 - 0.5 * k / 8
        sep.append(Vector((0.0, -Dv * math.sqrt(max(0.0, 1 - u * u)) * 1.01 - 0.002, L * 0.5 * (1 + u))))
    parts.append((nh.tube(sep, [0.005] * len(sep), sides=5), LINE))
    return parts


def build():
    mb = nh.MeshBuilder()
    for x, y, k, yaw, lean in SHELLS:
        m = (Matrix.Translation(Vector((x, y, -0.30 * k))) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
             @ Matrix.Rotation(math.radians(lean), 4, "X") @ Matrix.Scale(k, 4))
        for bm, col in shell():
            nh.transform(bm, m)
            mb.add(bm, col)
    return br.finish(mb, NAME, roughness=0.6)


if __name__ == "__main__":
    nh.run(build, NAME, ground=MUD[0], background=(0.05, 0.14, 0.18), views=br.VIEWS)
