"""
Procedural Platyceras dumosum (Devonian sea snail, eastern North America) for the map
(Fixed style).

A cap-shaped, loosely coiled snail about 4 cm across: barely more than one whorl that
flares quickly into a wide, irregular aperture, its shell set with long hollow spines.
Platyceras snails lived perched on the cups of crinoids, over the crinoid's anus, feeding on
its waste for their whole adult life; fossils are often found still in place. Shown alone
(the snail only, no host), resting on its aperture. Cream shell with rusty spines
(colour conjectural). Built with nh_ord_echino.py.

Usage:
  blender --background --python tools/blender/platyceras_dumosum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Platyceras.fbx (pivot on the sea floor, z = 0)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_ord_echino as ec  # noqa: E402

SHELL = (0.86, 0.78, 0.60)
CORD = (0.66, 0.54, 0.38)
SPINE = (0.62, 0.36, 0.20)



def coil(t):
    """Centre line of the shell: a loose, fast-expanding spiral in the XZ plane, from the
    apex (t = 0, curled over the top) to the aperture (t = 1, opening downwards)."""
    phi = 1.7 * math.pi * (1.0 - t)
    R = 0.36 * math.exp(2.4 * (t - 1.0))
    return Vector((R * math.cos(phi), 0.0, R * math.sin(phi))), 0.22 * math.exp(2.2 * (t - 1.0)), phi


def shell_color(co, n):
    k = 0.5 + 0.5 * math.sin(math.atan2(co.y, co.x - 0.36) * 9.0 + co.z * 4)
    g = 0.5 + 0.5 * math.sin(co.length * 90)
    c = nh.lerp(SHELL, CORD, 0.45 * nh.smoothstep(0.7, 1.0, k))
    return tuple(x * (0.92 + 0.08 * g) for x in c)


def build():
    mb = nh.MeshBuilder()
    # the snail alone, resting on its wide, downward-opening aperture
    N = 30
    pts, radii = [], []
    for i in range(N + 1):
        c, r, _phi = coil(i / N)
        pts.append(c)
        radii.append(r if i else 0.0)
    off = Vector((-0.36, 0.0, 0.0))
    sb = nh.tube(pts, radii, sides=16, cap_start=False, cap_end=True)
    nh.transform(sb, Matrix.Translation(off))
    mb.add(sb, shell_color)
    # flared, wavy lip
    c, r, _ = coil(1.0)
    mb.add(nh.tube([off + c + Vector((0, 0, 0.03)), off + c - Vector((0, 0, 0.01))], [r * 1.02, r * 1.12], sides=16), CORD)
    # long hollow spines on the outer side and flanks of the whorl
    for i in range(5, N, 3):
        t = i / N
        c, r, phi = coil(t)
        out = Vector((math.cos(phi), 0.0, math.sin(phi)))
        for d in (out, (out + Vector((0, 0.9, 0))).normalized(), (out + Vector((0, -0.9, 0))).normalized()):
            b = off + c + d * r * 0.85
            mb.add(nh.tube([b, b + d * (0.08 + 0.7 * r)], [r * 0.14 + 0.006, 0.003], sides=6), SPINE)
    obj = mb.to_object("Platyceras", roughness=0.55)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "Platyceras", **ec.VIEWS)
