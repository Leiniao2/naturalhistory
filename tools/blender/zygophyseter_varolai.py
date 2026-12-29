"""
Procedural Zygophyseter varolai (stem Physeteroidea; late Miocene, ~11-7 Ma, Pietra leccese,
Apulia, Italy) for map colonies: a ~6.5-7 m raptorial sperm whale with big teeth in both jaws.

Built on the cetacean Kit in eurhinodelphis_cocheuteuxi.py, to the dossier
(tools/dossiers/animals/zygophyseter_varolai.md): skull ~1 m (0.15 of the length), its long,
robust, beak-like rostrum about half the skull, both jaws lined with large conical teeth that stay
partly visible with the mouth shut; a rounded spermaceti "melon" rising steeply behind the rostrum,
smaller than a sperm whale's box; a robust, deep-chested body; a modest falcate dorsal fin, paddle
flippers and broad flukes. Body outline after the Pisa specimen (Bianucci & Landini 2006) and the
J. Feinberg-style restoration on Wikipedia; colour inferred (grey-brown, paler belly, scars).

Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/zygophyseter_varolai.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ZygophyseterVarolai.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import eurhinodelphis_cocheuteuxi as ek  # noqa: E402

BACK = (0.30, 0.28, 0.28)
FLANK = (0.42, 0.39, 0.38)
BELLY = (0.70, 0.67, 0.64)


class Zygophyseter(ek.Kit):
    name = "ZygophyseterVarolai"
    BODY = [
        (-1.000, -0.050, -0.080, 0.014, 2.0),
        (-0.985, -0.038, -0.088, 0.030, 2.0),
        (-0.950, -0.030, -0.094, 0.040, 2.0),
        (-0.900, -0.018, -0.099, 0.050, 2.1),
        (-0.860, 0.000, -0.104, 0.058, 2.1),
        (-0.820, 0.050, -0.110, 0.076, 2.2),
        (-0.760, 0.104, -0.120, 0.096, 2.3),
        (-0.680, 0.137, -0.134, 0.115, 2.2),
        (-0.550, 0.152, -0.150, 0.130, 2.1),
        (-0.350, 0.161, -0.170, 0.140, 2.1),
        (-0.150, 0.159, -0.172, 0.140, 2.1),
        (0.050, 0.145, -0.155, 0.128, 2.1),
        (0.250, 0.115, -0.115, 0.098, 2.1),
        (0.450, 0.080, -0.072, 0.062, 2.15),
        (0.620, 0.050, -0.042, 0.032, 2.2),
        (0.740, 0.034, -0.028, 0.019, 2.2),
        (0.830, 0.024, -0.020, 0.014, 2.2),
        (0.890, 0.013, -0.011, 0.010, 2.0),
        (0.920, 0.004, -0.004, 0.004, 2.0),
    ]
    JAW = [
        (-0.990, -0.083, -0.095, 0.012, 2.0),
        (-0.975, -0.084, -0.107, 0.026, 2.0),
        (-0.920, -0.091, -0.117, 0.036, 2.0),
        (-0.840, -0.099, -0.129, 0.048, 2.0),
        (-0.760, -0.107, -0.141, 0.062, 2.0),
        (-0.700, -0.111, -0.149, 0.075, 2.0),
    ]
    FLIPPER = dict(y=-0.50, z=-0.11, x=0.11, length=0.18, chord=0.10, droop=34, sweep=0.45, thick=0.03,
                   lead_bulge=0.18, trail_bulge=0.12)
    DORSAL = [(0.02, 0.13)] + ek.curve((0.02, 0.13), (0.15, 0.205), 0.08, 9) \
        + ek.curve((0.15, 0.205), (0.14, 0.15), -0.10, 6) + [(0.14, 0.15), (0.20, 0.11)]
    DORSAL_THICK = 0.028
    FLUKE = dict(y0=0.835, span=0.24, chord=0.12, sweep=0.20, notch=0.035, thick=0.026, lead_bulge=0.10,
                 trail_bulge=0.10)
    EYES = dict(y=-0.72, z=-0.055, r=0.0105, skin=BACK)
    # big conical teeth in both jaws, partly visible with the mouth shut
    TEETH = [(-0.975, -0.78, 10, -0.084, 0.024, False), (-0.968, -0.775, 11, -0.096, 0.022, True)]
    VOXEL = 0.0062
    MAX_TRIS = 14000

    def colour(self, co, n):
        x, y, z = co
        r = self.rel_z(co)
        c = nh.lerp(FLANK, BACK, nh.smoothstep(0.0, 0.5, r))
        c = nh.lerp(BELLY, c, nh.smoothstep(-0.65, -0.2, r))
        if y < -0.70:   # paler lips and chin
            c = nh.lerp(c, BELLY, 0.5 * nh.smoothstep(-0.082, -0.10, z))
        # rake scars
        s = noise.noise(Vector((x * 12, y * 3, z * 12)))
        c = nh.lerp(c, (0.58, 0.55, 0.53), 0.22 * nh.smoothstep(0.018, 0.0, abs(s)) * nh.smoothstep(-0.2, 0.2, r))
        if co[2] > self.top(y) + 0.01 or abs(x) > self.hw(y) + 0.02 or y > 0.85:
            c = nh.lerp(BACK, FLANK, 0.2)
        return nh.lerp(c, tuple(v * 0.92 for v in c), max(0.0, noise.noise(Vector(co) * 6.0)))

    def details(self, mb, surf):
        # blowhole at the front left of the spermaceti organ
        p, n = surf.hit((-0.025, -0.83, 0.3), (0, 0, -1))
        mb.add(nh.ellipsoid(tuple(p + n * 0.001), (0.012, 0.006, 0.003), subdivisions=2), (0.05, 0.05, 0.05))
        for sx in (-1, 1):
            pts = []
            for y in (-0.985, -0.93, -0.85, -0.77, -0.72):
                pp, _n = surf.hit((0, y, -0.088 - (y + 0.985) * 0.08), (sx, 0, 0))
                pts.append(pp)
            mb.add(nh.tube([tuple(p) for p in pts], [0.0015, 0.002, 0.0022, 0.002, 0.0012], sides=5), (0.10, 0.09, 0.09))


K = Zygophyseter()

if __name__ == "__main__":
    K.main()
