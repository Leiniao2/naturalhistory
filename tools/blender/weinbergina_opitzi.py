"""
Procedural Weinbergina opitzi (Early Devonian, Hunsrueck Slate, Germany) for map colonies
(Swim style, a seabed crawler like the other horseshoe-crab relatives).

A horseshoe-crab-like synziphosurine about 10 cm long: a broad, semicircular, smoothly
vaulted head shield with small eye tubercles, a wide abdomen of ten free segments narrowing
into a short tail and a long spike-like telson. Pyritised Hunsrueck fossils show its walking
legs, which reach out beyond the head shield. Olive-brown with paler rims. Built with
nh_sil_eurypterid.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/weinbergina_opitzi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Weinbergina.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_sil_eurypterid as eu  # noqa: E402
import nh_sil_extra as ex  # noqa: E402

L = eu.LegSpec
SPEC = eu.Spec(
    name="Weinbergina",
    # semicircular, high-vaulted head shield ~45% of body length (excl. telson), as wide as the body
    y_front=-0.76, y_pro=-0.10, pro_wf=0.50, pro_wb=0.52, pro_round=0.78, pro_h=0.24,
    # opisthosoma: 7 broad tergites with blunt pleurae, nearly as wide as the shield at the
    # front, then a narrow 3-segment postabdomen and a spike telson
    pre_len=0.52, pre_w=[0.48, 0.45, 0.41, 0.36, 0.30, 0.24, 0.18], pre_h=0.15,
    post_len=0.20, post_w=[0.11, 0.09, 0.075], post_round=0.75, seg_smooth=0.6,
    telson="spike", telson_len=0.42, telson_w=0.03,
    eye="tubercle", eye_y=0.36, eye_size=0.5, chelicera="small",
    # walking legs mostly hidden under the shield, only the snow-shoe tips showing
    legs=[L(0.30, 0.34, -50, 1, 0.018, 0.020), L(0.45, 0.36, -30, 1, 0.018, 0.021),
          L(0.60, 0.37, -8, 1, 0.018, 0.021), L(0.75, 0.37, 15, 1, 0.018, 0.022),
          L(0.90, 0.36, 38, 2, 0.020, 0.022)],
    shell=(0.44, 0.38, 0.22), shell_dark=(0.26, 0.21, 0.12), rim=(0.74, 0.66, 0.44),
    under=(0.66, 0.58, 0.42), leg=(0.58, 0.48, 0.30), leg_dark=(0.36, 0.28, 0.16),
)


def _dome_height(self, x, y):
    """Horseshoe-crab head shield: a smooth vault falling to the rim all round, front included
    (the shared eurypterid prosoma keeps the front edge high, a vertical wall). Peak ~60% back;
    a small median tubercle (ocelli). Patched in only while this script runs."""
    s = self.s
    w = self.pro_w(y)
    u = min(1.0, abs(x) / max(w, 1e-4))
    t = max(0.0, min(1.0, (y - s.y_front) / self.L))
    v = max(0.0, (0.62 - t) / 0.62) + 0.55 * max(0.0, (t - 0.62) / 0.38)  # slopes to the back edge too
    q = min(1.0, u * u + (1.0 - u * u) * v * v)
    h = s.pro_h * (1.0 - q) ** 0.75
    h += s.pro_h * 0.10 * nh.smoothstep(0.82, 0.93, u) * (1.0 - nh.smoothstep(0.93, 1.0, u))  # rim
    ey = s.y_front + self.L * s.eye_y
    h += 0.018 * math.exp(-((x / 0.03) ** 2 + ((y - ey) / 0.035) ** 2))
    return h


def extras(mb):
    """Small paired lateral eye bumps on the head shield."""
    b = eu.Body(SPEC)
    for sx in (1, -1):
        y = SPEC.y_front + b.L * 0.45
        x = sx * b.pro_w(y) * 0.62
        mb.add(nh.ellipsoid((x, y, b.pro_height(x, y) + 0.004), (0.016, 0.026, 0.008), 2), (0.30, 0.25, 0.15))


if __name__ == "__main__":
    eu.Body.pro_height = _dome_height
    nh.run(lambda: ex.with_extras(lambda: eu.build(SPEC), extras), SPEC.name, **eu.VIEWS)
