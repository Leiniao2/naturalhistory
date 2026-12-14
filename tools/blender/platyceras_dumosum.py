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
TILT = 28.0   # degrees the coil is tipped back about the aperture



def coil(t):
    """Centre line of the shell: a loose, fast-expanding spiral in the XZ plane, from the
    apex (t = 0, curled over the top) to the aperture (t = 1, opening downwards)."""
    phi = 1.7 * math.pi * (1.0 - t)
    R = 0.36 * math.exp(2.4 * (t - 1.0))
    return Vector((R * math.cos(phi), 0.0, R * math.sin(phi))), 0.25 * math.exp(2.7 * (t - 1.0)), phi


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
    # capuliform: tilt the coil about the aperture so the small, loosely coiled apex rides high
    # at the back over a wide aperture that opens down and back onto the host (model-iterate
    # 2026-12; was coiled flat so the apex hooked down to the ground)
    c_ap, r_ap, phi_ap = coil(1.0)
    vel = Vector((math.sin(phi_ap), 0.0, -math.cos(phi_ap)))   # growth direction at the aperture
    pts.append(c_ap + vel * 0.035)                               # short flaring lip
    radii.append(r_ap * 1.16)
    rot = Matrix.Rotation(math.radians(TILT), 4, "Y")
    xf = Matrix.Translation(c_ap) @ rot @ Matrix.Translation(-c_ap)
    sb = nh.tube(pts, radii, sides=24, cap_start=False, cap_end=True)
    nh.transform(sb, xf)
    mb.add(sb, shell_color)
    # P. dumosum ("bushy"): long, slender hollow spines in three spiral rows (crest and flanks)
    # on the later part of the whorl (refs: Columbus Limestone sections show ~0.5-0.8 x shell
    # height spines)
    for i in range(12, N, 4):
        t = i / N
        c, r, phi = coil(t)
        out = Vector((math.cos(phi), 0.0, math.sin(phi)))
        for k, d in enumerate((out, (out + Vector((0, 1.1, 0))).normalized(), (out + Vector((0, -1.1, 0))).normalized())):
            if k and i % 8 == 0:
                continue
            b = c + d * r * 0.85
            tip = b + d * (0.12 + 0.9 * r)
            sp = nh.tube([b, b.lerp(tip, 0.5) + Vector((0, 0, 0.01)), tip], [r * 0.10 + 0.008, r * 0.05 + 0.004, 0.0],
                         sides=6)
            nh.transform(sp, xf)
            mb.add(sp, SPINE)
    obj = mb.to_object("Platyceras", roughness=0.55)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "Platyceras", **ec.VIEWS)
