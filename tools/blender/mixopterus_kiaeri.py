"""
Procedural Mixopterus kiaeri (Late Silurian mixopterid sea scorpion from Ringerike,
Norway, about 75 cm long) for map colonies (Swim style).

A subquadrate prosoma with kidney-shaped eyes; the first two pairs of walking legs
are long, raptorial and armed with long paired spines, forming a catching basket;
the hind legs are shorter, with swimming paddles behind them. The narrow postabdomen
and its curved spike-like telson are carried arched up over the back, scorpion-like.
Brown with dark mottling. Built with nh_sil_eurypterid.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/mixopterus_kiaeri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MixopterusKiaeri.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_sil_eurypterid as eu  # noqa: E402
from mathutils import Vector  # noqa: E402

L = eu.LegSpec
SPEC = eu.Spec(
    name="MixopterusKiaeri",
    y_front=-0.70, y_pro=-0.42, pro_wf=0.15, pro_wb=0.17, pro_round=0.3, pro_h=0.055,
    pre_len=0.55, pre_w=[0.18, 0.20, 0.205, 0.20, 0.18, 0.15, 0.12], pre_h=0.06,
    post_len=0.45, post_w=[0.07, 0.062, 0.056, 0.052, 0.05], post_round=0.9,
    curl=110, curl_start=0.1, telson="spike", telson_len=0.30, telson_w=0.03,
    eye="kidney", eye_x=0.55, eye_y=0.30, eye_size=1.0, chelicera="small",
    legs=[L(0.52, 0.24, 0, 1, 0.03, 0.019), L(0.72, 0.26, 20, 1, 0.03, 0.020),
          L(0.90, 0.20, 10, 0, 0.0, 0.028, paddle=0.26)],
    shell=(0.46, 0.30, 0.16), shell_dark=(0.22, 0.13, 0.07), rim=(0.72, 0.56, 0.36), pattern="spots",
    leg=(0.52, 0.34, 0.18), leg_dark=(0.30, 0.18, 0.09),
)

# Appendages II and III: very long, curving forward and inward in front of the head as a
# "catching basket", each podomere with a pair of long, slightly curved spines on its inner
# side (Stormer 1934; Oslo / Goteborg casts; Dinosauria museum model).
BASKET = [  # (y along prosoma, length, start yaw deg, total inward bend deg, spine length)
    (0.12, 0.62, -15, 135, 0.15),
    (0.32, 0.68, 5, 140, 0.13),
]


def _legs(mb, b, _orig=eu.legs):
    _orig(mb, b)
    s = b.s
    for sx in (-1, 1):
        for (ly, length, yaw, bend, sp) in BASKET:
            y = s.y_front + b.L * ly
            base = Vector((sx * b.pro_w(y) * 0.45, y, -0.02))
            n = 7
            pts, a = [base], math.radians(yaw)
            step = length / n
            p = base.copy()
            for i in range(n):
                a_i = a - math.radians(bend) * (i + 0.5) / n
                d = Vector((sx * math.cos(a_i), math.sin(a_i), 0.0))
                p = p + d * step + Vector((0, 0, 0.012 if i < 2 else -0.006))
                pts.append(p.copy())
            r = 0.026
            radii = [r * (1.0 - 0.6 * i / n) for i in range(n)] + [0.0]
            eu.jointed(mb, s, pts, radii)
            for i in range(1, n):
                a_i = a - math.radians(bend) * i / n
                d = Vector((sx * math.cos(a_i), math.sin(a_i), 0.0))
                inner = Vector((-d.y * sx, d.x * sx, 0.0)) * -1.0   # toward the inside of the arc
                inner = Vector((-sx * abs(inner.x), -abs(inner.y), 0.0)) if inner.length else inner
                for k, off in enumerate((-0.25, 0.25)):
                    base_s = pts[i].lerp(pts[i + 1], 0.5 + off)
                    L2 = sp * (0.55 + 0.45 * i / n) * (1.0 if k else 0.8)
                    tipv = (inner * 0.8 + d * 0.45 + Vector((0, 0, -0.15))).normalized()
                    mid = base_s + tipv * L2 * 0.55 + d * L2 * 0.08
                    mb.add(nh.tube([base_s, mid, base_s + tipv * L2 + d * L2 * 0.2],
                                   [radii[i] * 0.45, radii[i] * 0.25, 0.0], sides=4), s.spine, smooth=False)


eu.legs = _legs

if __name__ == "__main__":
    nh.run(lambda: eu.build(SPEC), SPEC.name, **eu.VIEWS)
