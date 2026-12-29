"""
Procedural Physeter macrocephalus (sperm whale; living, all oceans) for map colonies.

Built on the cetacean Kit in eurhinodelphis_cocheuteuxi.py, to the dossier
(tools/dossiers/animals/physeter_macrocephalus.md): the huge box-shaped head a third of the length,
blunt and squared off in front, nearly as deep as the body, rounded-rectangular in section and
narrowing below to the "junk"; the S-shaped blowhole at the front left of the head; the narrow,
rod-like lower jaw set well back under the head, lined white; a small eye just above and behind the
mouth corner; the deepest, widest body just behind the head; small rounded paddle flippers; a low
rounded dorsal hump at about two-thirds of the length followed by a row of knuckles down the tail
stock; broad triangular flukes with a straight trailing edge and a deep notch. Skin dark brownish
grey, wrinkled and corrugated behind the head, paler round the mouth and on the belly, scarred head.

Faces -Y, pivot at the body centre (Swim).

--female builds PhyseterMacrocephalusFemale (the species' femaleModel).

Usage:
  blender --background --python tools/blender/physeter_macrocephalus.py -- [--female] [--render out.png]

Output: Assets/Resources/Models/Species/PhyseterMacrocephalus.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import eurhinodelphis_cocheuteuxi as ek  # noqa: E402

SKIN = (0.26, 0.25, 0.26)
BELLY = (0.36, 0.35, 0.36)
WHITE = (0.86, 0.85, 0.82)


class Physeter(ek.Kit):
    name = "PhyseterMacrocephalus"
    BODY = [
        (-1.000, 0.060, -0.050, 0.050, 2.6),
        (-0.993, 0.098, -0.090, 0.088, 2.8),
        (-0.975, 0.118, -0.110, 0.108, 3.0),
        (-0.940, 0.127, -0.120, 0.118, 3.0),
        (-0.850, 0.131, -0.126, 0.126, 2.9),
        (-0.700, 0.135, -0.134, 0.135, 2.7),
        (-0.550, 0.142, -0.150, 0.146, 2.5),
        (-0.420, 0.150, -0.172, 0.156, 2.3),
        (-0.280, 0.152, -0.186, 0.158, 2.2),
        (-0.100, 0.140, -0.180, 0.150, 2.1),
        (0.100, 0.115, -0.150, 0.124, 2.1),
        (0.300, 0.085, -0.105, 0.088, 2.1),
        (0.500, 0.056, -0.066, 0.050, 2.1),
        (0.650, 0.041, -0.044, 0.029, 2.1),
        (0.750, 0.033, -0.032, 0.019, 2.0),
        (0.820, 0.023, -0.021, 0.015, 2.0),
        (0.860, 0.012, -0.010, 0.011, 2.0),
        (0.880, 0.003, -0.003, 0.004, 2.0),
    ]
    KEEL = 0.25
    # the narrow, rod-like lower jaw, its tip ~0.035 L behind the front of the head
    JAW = [
        (-0.935, -0.118, -0.134, 0.010, 2.0),
        (-0.920, -0.116, -0.146, 0.024, 2.0),
        (-0.850, -0.118, -0.158, 0.033, 2.0),
        (-0.750, -0.124, -0.168, 0.041, 2.0),
        (-0.620, -0.132, -0.180, 0.054, 2.0),
        (-0.520, -0.140, -0.188, 0.070, 2.0),
    ]
    FLIPPER = dict(y=-0.33, z=-0.135, x=0.115, length=0.10, chord=0.065, droop=42, sweep=0.35, thick=0.028,
                   lead_bulge=0.20, trail_bulge=0.14)
    DORSAL = None
    FLUKE = dict(y0=0.82, span=0.25, chord=0.165, sweep=0.13, notch=0.045, thick=0.028, lead_bulge=0.05,
                 trail_bulge=-0.02)
    EYES = dict(y=-0.585, z=-0.085, r=0.0095, skin=SKIN)
    VOXEL = 0.0065
    MAX_TRIS = 16000

    def extra(self, b):
        # the dorsal hump and the knuckles behind it, along the top of the tail stock
        y = 0.10
        b.add(nh.ellipsoid((0, y, self.top(y) - 0.008), (0.030, 0.080, 0.040)), SKIN)
        for i, y in enumerate((0.25, 0.32, 0.39, 0.46, 0.53)):
            h = 0.016 * (1 - i * 0.15)
            b.add(nh.ellipsoid((0, y, self.top(y) - 0.004), (0.012, 0.030, h + 0.006)), SKIN)
        # the ventral keel of the tail stock
        b.add(nh.ellipsoid((0, 0.62, self.bottom(0.62) + 0.006), (0.010, 0.14, 0.018)), SKIN)

    def displace(self, v):
        x, y, z = v.co
        if y < -0.50 or y > 0.80:
            return None
        k = nh.smoothstep(-0.50, -0.38, y)
        # corrugated "prune" skin: irregular ridges running mostly around the body
        g = noise.noise(Vector((x * 30, y * 70, z * 30)))
        r = abs(math.sin(y * 160.0 + 3.0 * g + 0.6 * math.sin(z * 40)))
        return v.normal * (0.0045 * k * (r - 0.5) + 0.0015 * g)

    def colour(self, co, n):
        x, y, z = co
        r = self.rel_z(co)
        c = nh.lerp(BELLY, SKIN, nh.smoothstep(-0.7, -0.2, r))
        # white lining of the mouth: the lower jaw and the upper lip edge
        if y < -0.5:
            jaw = nh.smoothstep(-0.112, -0.125, z) * nh.smoothstep(-0.50, -0.56, y)
            c = nh.lerp(c, WHITE, 0.85 * jaw)
        # pale scars on the head front (squid sucker and beak scars)
        if y < -0.6:
            s = noise.noise(Vector((x * 18, y * 4, z * 18)))
            c = nh.lerp(c, (0.50, 0.48, 0.47), 0.45 * nh.smoothstep(0.035, 0.0, abs(s)) * nh.smoothstep(-0.6, -0.8, y))
        g = noise.noise(Vector(co) * 7.0)
        return nh.lerp(c, tuple(v * 1.15 for v in c), 0.5 * max(0.0, g))

    def details(self, mb, surf):
        # the S-shaped blowhole at the front left of the head
        pts = []
        for i in range(7):
            t = i / 6
            yy = -0.965 + 0.045 * t
            xx = -0.045 + 0.012 * math.sin(t * math.pi * 2)
            p, _n = surf.hit((xx, yy, 0.3), (0, 0, -1))
            pts.append(p + Vector((0, 0, 0.0015)))
        mb.add(nh.tube([tuple(p) for p in pts], [0.002, 0.004, 0.005, 0.005, 0.004, 0.003, 0.0015], sides=6),
               (0.06, 0.05, 0.05))
        # the mouth line: the gap between the jaw and the head, running back to the corner under the eye
        for sx in (-1, 1):
            pts = []
            for y in (-0.92, -0.85, -0.75, -0.65, -0.58):
                p, _n = surf.hit((0, y, -0.122 - (y + 0.92) * 0.01), (sx, 0, 0))
                pts.append(p)
            mb.add(nh.tube([tuple(p) for p in pts], [0.0015, 0.002, 0.0022, 0.002, 0.0012], sides=5), (0.10, 0.09, 0.09))


class PhyseterFemale(Physeter):
    """The female: ~0.7 the male's length (11-12 m against 16 m), drawn at that size beside him, with a
    relatively smaller head (~1/4 of the length instead of 1/3, and a little shallower)."""
    name = "PhyseterMacrocephalusFemale"
    MAX_TRIS = 12000

    def build(self):
        obj = super().build()
        for v in obj.data.vertices:
            x, y, z = v.co
            if y <= -0.42:
                y2 = -1.0 + (y + 1.0) * 0.76
            else:
                y2 = -0.559 + (y + 0.42) * (0.88 + 0.559) / (0.88 + 0.42)
            k = 0.92 + 0.08 * nh.smoothstep(-0.62, -0.30, y)
            v.co = Vector((x * k, y2, z * k)) * 0.70
        return obj


K = PhyseterFemale() if "--female" in sys.argv else Physeter()

if __name__ == "__main__":
    K.main()
