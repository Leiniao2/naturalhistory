"""
Procedural common liver fluke (Fasciola hepatica) for map colonies (Drift style).

A leaf-shaped trematode 2-3 cm long and about 1.3 cm wide that lives in the bile ducts of sheep,
cattle and other grazers: a flat, broad leaf that narrows in front to a short cephalic cone set
off by two 'shoulders', the oral sucker at its tip and the larger ventral sucker just behind the
shoulders. Greyish-brown, the dark, much-branched gut caeca and branched testes showing through
the body, a dark coiled uterus behind the ventral sucker. Built with nh_b3_flatworms_flat.py.

Usage:
  blender --background --python tools/blender/fasciola_hepatica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LiverFluke.fbx
Pivot at the body centre, faces -Y.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_b3_flatworms_flat as fw  # noqa: E402

BASE = (0.70, 0.58, 0.50)
CAECA = (0.42, 0.32, 0.26)
UTERUS = (0.36, 0.20, 0.12)
SUCKER = (0.72, 0.60, 0.50)
SOLE = (0.66, 0.56, 0.47)


def paint(t, xr, top):
    c = BASE
    ax = abs(xr)
    if 0.18 < t < 0.96:
        # main caeca down each side, with side branches sloping back toward the margin
        main = 0.5 * fw.band(ax, 0.30, 0.05, 0.03)
        ph = (t - 0.22 * (ax - 0.3)) * 19.0 + 0.6 * noise.noise(Vector((t * 9, ax * 6, 1.0)))
        side = (1 - nh.smoothstep(0.12, 0.25, abs(ph - round(ph)))) * nh.smoothstep(0.30, 0.38, ax) * (1 - nh.smoothstep(0.82, 0.92, ax))
        # branched testes in the middle
        ph2 = (t + 0.15 * ax) * 15.0 + 0.5 * noise.noise(Vector((t * 7, ax * 9, 4.0)))
        mid = (1 - nh.smoothstep(0.15, 0.3, abs(ph2 - round(ph2)))) * (1 - nh.smoothstep(0.18, 0.24, ax)) * fw.band(t, 0.60, 0.25, 0.05)
        c = nh.lerp(c, CAECA, max(main, side * 0.7, mid * 0.4) * (0.6 if top else 0.35))
    # coiled uterus rosette behind the ventral sucker
    d = math.hypot((t - 0.24) / 0.05, xr / 0.25)
    c = nh.lerp(c, UTERUS, (1 - nh.smoothstep(0.7, 1.0, d)) * (0.6 + 0.4 * math.sin(d * 12)))
    if not top:
        c = nh.lerp(c, SOLE, 0.4)
    return c


SPEC = fw.Spec(
    half_width=0.50,
    profile=[(0.0, 0.10), (0.04, 0.20), (0.09, 0.26), (0.12, 0.62), (0.16, 0.86),
             (0.35, 1.0), (0.60, 0.88), (0.85, 0.52), (1.0, 0.06)],
    top=0.10, belly=0.06, dome=2.0, mottle=0.05, paint=paint,
    thick_profile=[(0.0, 2.2), (0.1, 1.8), (0.16, 1.0), (0.9, 0.9), (1.0, 1.0)],
    bend=lambda t: 0.03 * math.sin(t * math.pi * 1.5),
    lift=lambda t: 0.04 * math.sin(t * math.pi),
)


def build():
    f = fw.Flat(SPEC)
    mb = nh.MeshBuilder()
    mb.add(f.body(), None)
    fw.add_all(mb, f.sucker(0.012, 0.035, top=False, col=SUCKER))
    fw.add_all(mb, f.sucker(0.15, 0.07, top=False, col=SUCKER))
    return mb.to_object("LiverFluke", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "LiverFluke", background=(0.22, 0.10, 0.09),
           views=((35, 35), (0, 90), (0, -60)))
