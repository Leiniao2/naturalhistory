"""
Procedural Simocetus rayi (Simocetidae; early Oligocene, ~32 Ma, Alsea Formation, Oregon) for map
colonies: one of the oldest toothed whales, a small archaic dolphin ~2.3 m long.

Built on the cetacean Kit in eurhinodelphis_cocheuteuxi.py, to the dossier
(tools/dossiers/animals/simocetus_rayi.md): known only from a skull and jaw (Fordyce 2002), about the
size of a bottlenose dolphin's, with a short, broad, blunt rostrum whose tip turns slightly down, a
toothless front (premaxillae), few heterodont, multicusped cheek teeth set sideways, a blowhole far
forward in front of a high bony ridge and probably only a small melon; the skull broad behind
(bizygomatic width 24 cm). Body, fins and colour inferred from the related Olympicetus and small
living dolphins (porpoise-like short-snouted proportions).

Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/simocetus_rayi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SimocetusRayi.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import eurhinodelphis_cocheuteuxi as ek  # noqa: E402

BACK = (0.26, 0.28, 0.31)
FLANK = (0.46, 0.48, 0.51)
BELLY = (0.82, 0.82, 0.80)


class Simocetus(ek.Kit):
    name = "SimocetusRayi"
    BODY = [
        (-1.000, -0.040, -0.064, 0.012, 2.0),
        (-0.985, -0.024, -0.074, 0.032, 2.0),
        (-0.950, -0.006, -0.082, 0.048, 2.1),
        (-0.900, 0.018, -0.090, 0.062, 2.1),
        (-0.860, 0.058, -0.096, 0.076, 2.1),
        (-0.800, 0.090, -0.106, 0.092, 2.1),
        (-0.720, 0.113, -0.119, 0.106, 2.1),
        (-0.600, 0.133, -0.136, 0.121, 2.1),
        (-0.400, 0.151, -0.156, 0.135, 2.1),
        (-0.200, 0.156, -0.161, 0.138, 2.1),
        (0.000, 0.148, -0.151, 0.130, 2.1),
        (0.200, 0.125, -0.122, 0.105, 2.1),
        (0.400, 0.092, -0.085, 0.072, 2.15),
        (0.580, 0.060, -0.052, 0.042, 2.2),
        (0.720, 0.038, -0.032, 0.022, 2.2),
        (0.820, 0.026, -0.022, 0.014, 2.2),
        (0.890, 0.014, -0.012, 0.011, 2.0),
        (0.920, 0.004, -0.004, 0.004, 2.0),
    ]
    # the lower jaw under the short rostrum, its front turned down with the rostrum tip
    JAW = [
        (-0.990, -0.062, -0.076, 0.012, 2.0),
        (-0.975, -0.062, -0.086, 0.028, 2.0),
        (-0.930, -0.068, -0.096, 0.042, 2.0),
        (-0.860, -0.076, -0.108, 0.058, 2.0),
        (-0.780, -0.086, -0.120, 0.075, 2.0),
    ]
    FLIPPER = dict(y=-0.50, z=-0.09, x=0.10, length=0.16, chord=0.085, droop=30, sweep=0.50, thick=0.026,
                   lead_bulge=0.16, trail_bulge=0.10)
    DORSAL = [(-0.03, 0.135)] + ek.curve((-0.03, 0.135), (0.10, 0.215), 0.08, 9) \
        + ek.curve((0.10, 0.215), (0.09, 0.16), -0.10, 6) + [(0.09, 0.16), (0.14, 0.125)]
    DORSAL_THICK = 0.026
    FLUKE = dict(y0=0.835, span=0.22, chord=0.12, sweep=0.20, notch=0.03, thick=0.024, lead_bulge=0.10,
                 trail_bulge=0.12)
    EYES = dict(y=-0.79, z=-0.035, r=0.010)
    # a few small, sideways-set cheek teeth behind the toothless front of the rostrum
    TEETH = [(-0.94, -0.84, 5, -0.070, 0.008, False), (-0.93, -0.83, 5, -0.080, 0.007, True)]
    VOXEL = 0.006
    MAX_TRIS = 12000

    def colour(self, co, n):
        x, y, z = co
        r = self.rel_z(co)
        c = nh.lerp(FLANK, BACK, nh.smoothstep(0.0, 0.45, r))
        c = nh.lerp(BELLY, c, nh.smoothstep(-0.6, -0.25, r))
        # darker lips and a pale chin
        if y < -0.75:
            c = nh.lerp(c, BELLY, 0.6 * nh.smoothstep(-0.08, -0.095, z))
        if co[2] > self.top(y) + 0.01 or abs(x) > self.hw(y) + 0.02 or y > 0.85:
            c = nh.lerp(BACK, FLANK, 0.2)
        return nh.lerp(c, tuple(v * 0.92 for v in c), max(0.0, noise.noise(Vector(co) * 6.0)))

    def details(self, mb, surf):
        # blowhole far forward, just behind the small melon
        p, n = surf.hit((0, -0.76, 0.3), (0, 0, -1))
        mb.add(nh.ellipsoid(tuple(p + n * 0.001), (0.014, 0.005, 0.003), subdivisions=2), (0.05, 0.05, 0.06))
        for sx in (-1, 1):
            pts = []
            for y in (-0.985, -0.95, -0.90, -0.84, -0.80):
                pp, _n = surf.hit((0, y, -0.068 - (y + 0.985) * 0.06), (sx, 0, 0))
                pts.append(pp)
            mb.add(nh.tube([tuple(p) for p in pts], [0.0012, 0.0018, 0.002, 0.0018, 0.001], sides=5), (0.08, 0.08, 0.09))


K = Simocetus()

if __name__ == "__main__":
    K.main()
