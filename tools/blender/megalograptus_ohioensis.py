"""
Procedural Megalograptus ohioensis (Late Ordovician, Katian, megalograptid eurypterid
from southwestern Ohio, about 50-80 cm long) for map colonies (Swim style).

Megalograptid plan (nh_ord_eurypterid.py): a rounded, slightly trapezoidal prosoma with
small eyes; long, robust front legs (appendages II-IV) bristling with pairs of very long
spines; a short appendage V; swimming paddles; seven broad and five narrow abdominal
segments; and a spine-like telson flanked by the pair of serrated cercal blades that
distinguish Megalograptus. Dark brown-black cuticle with black scales (Caster & Kjellesvig-Waering 1964).

model-iterate rebuild after the Commons dorsal reconstruction and Caster & Kjellesvig-Waering
1964: slender body (prosoma 0.17, preabdomen 0.29, postabdomen 0.30, telson+cercal blades 0.24
of body length; preabdomen only ~0.16 L wide), appendage III massive, ~3x the carapace length (Wikipedia: 3.5x), reaching
forward, IV short and spiny, with two pairs of long spines per podomere, and big curved serrated cercal blades
forming a pincer round the telson. Uses ForwardCage from pentecopterus_decorahensis.py.

Usage:
  blender --background --python tools/blender/megalograptus_ohioensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MegalograptusOhioensis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_ord_eurypterid as eu  # noqa: E402
from pentecopterus_decorahensis import ForwardCage  # noqa: E402


class Megalo(ForwardCage):
    def jointed_spiny(self, mb, pts, radii, spines, spine_len, sx):
        """ForwardCage leg plus a second, longer spine pair per distal podomere (Megalograptus'
        legs bristle with very long movable spines)."""
        super().jointed_spiny(mb, pts, radii, spines, spine_len * 0.8, sx)
        s = self.s
        pts = [Vector(p) for p in pts]
        n = len(pts) - 1
        for i in range(2, n):
            a, b = pts[i], pts[i + 1]
            d = (b - a).normalized()
            p = a.lerp(b, 0.3)
            for side in (-1, 1):
                inward = Vector((-sx, 0, 0)) * (0.7 if side < 0 else 0.25)
                out = (d * 0.6 + inward + Vector((0, -0.2, -0.25 if side < 0 else 0.15))).normalized()
                L = spine_len * (0.8 + 0.4 * (i - 2) / max(1, n - 3))
                mb.add(nh.tube([p, p + out * L * 0.5, p + out * L], [0.008, 0.005, 0.0], sides=5), s.spine)

    def telson(self, mb):
        s = self.s
        y0, y1 = s.y_post - 0.02, s.y_post + s.telson_len
        # narrow spine-like telson
        mb.add(nh.tube([(0, y0, 0), (0, y0 + 0.12, 0.0), (0, y1 - 0.08, -0.008), (0, y1, -0.012)],
                       [s.telson_w * 1.5, s.telson_w, s.telson_w * 0.6, 0.0], sides=8, scale_xy=(1.0, 0.55)),
               s.shell_dark)
        # serrated cercal blades: flattened, bowed outward then curving back in at the tips
        L = s.cercal
        for sx in (-1, 1):
            pts, radii = [], []
            n = 10
            for k in range(n + 1):
                t = k / n
                x = sx * (0.025 + 0.085 * math.sin(math.pi * t) ** 0.8 - 0.02 * t)
                pts.append(Vector((x, y0 + 0.01 + L * t, -0.004)))
                radii.append(0.032 * (1 - t) ** 0.6 + 0.003)
            mb.add(nh.tube(pts, radii, sides=10, scale_xy=(1.0, 0.3)),
                   lambda co, n_: nh.lerp(s.shell, s.rim, 0.5 * nh.smoothstep(0.04, 0.09, abs(co.x))))
            for k in range(1, n):
                p = pts[k]
                tang = (pts[k + 1] - pts[k - 1]).normalized()
                outv = Vector((sx * tang.y, -sx * tang.x, 0)).normalized() * 1.0
                if outv.x * sx < 0:
                    outv = -outv
                tip = p + outv * (radii[k] + 0.018) + tang * 0.012
                mb.add(nh.tube([p, tip], [0.006, 0.0], sides=4), s.spine, smooth=False)


SPEC = eu.Spec(
    name="MegalograptusOhioensis",
    y_front=-0.80, y_pro=-0.47, y_pre=0.10, y_post=0.69, telson_len=0.40,
    pro_w=0.165, pro_front=0.82, pro_corner=0.35, eye_x=0.11, eye_y=0.30,
    pre_w=(0.155, 0.165, 0.165, 0.16, 0.15, 0.13, 0.11),
    post_w=(0.078, 0.073, 0.07, 0.068, 0.066),
    legs=(0.26, 1.0, 0.36), leg_spines=5, spine_len=0.28, leg_v=0.22, paddle=0.15,
    cercal=0.37, telson_w=0.022,
    pattern=0.6,
    shell=(0.30, 0.20, 0.13), shell_dark=(0.13, 0.08, 0.05), rim=(0.52, 0.38, 0.24),
    leg=(0.36, 0.24, 0.15), leg_dark=(0.18, 0.11, 0.07),
)
SPEC.leg_yaw = (12, 34, 72)
SPEC.leg_drop = 0.08
SPEC.leg_r = 1.3


def build():
    return Megalo(SPEC).build()


if __name__ == "__main__":
    nh.run(build, SPEC.name, **eu.VIEWS)
