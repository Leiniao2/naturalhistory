"""
Procedural Hildoceras bifrons (Early Jurassic Toarcian ammonite) for map colonies.

A flat, widely umbilicate (evolute) ammonite up to about 10 cm across, an index fossil of
the Toarcian of Europe (Whitby, Yorkshire): compressed whorls with a sharp keel flanked by
two grooves on the venter, a smooth spiral groove along the middle of each flank, smooth
inner flanks and strong sickle-shaped (falcate) ribs on the outer flanks. Grey-cream shell
with warm brown ribs. The living animal sits in the aperture (nh_ammonite.soft_body).
The coil stands upright, aperture at the bottom; faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/hildoceras_bifrons.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Hildoceras.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ammonite as am  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
from mathutils import Vector  # noqa: E402

CREAM = (0.84, 0.80, 0.70)
GREY = (0.62, 0.60, 0.55)
RIB = (0.50, 0.36, 0.22)
GROOVE = (0.30, 0.26, 0.22)

W = 1.85
K = math.log(W) / math.tau
WHORLS = 3.7
A_END = -math.pi / 2
PHI = [0.0, 0.1, 0.22, 0.34, 0.5, 0.66, 0.82, 0.98, 1.14, 1.27, 1.38, 1.47, 1.55, 1.65, 1.9, 2.2, 2.5, 2.8]
PHI = PHI + [math.pi] + [-p for p in reversed(PHI[1:])]


def outer(a):
    return math.exp(K * (a - A_END))


def radial(a):
    return Vector((0.0, -math.cos(a), math.sin(a)))


def section(phi):
    """Compressed lanceolate whorl: (u radial, v lateral)."""
    c, s = math.cos(phi), math.sin(phi)
    u = math.copysign(abs(c) ** 0.85, c)
    v = math.copysign(abs(s) ** 0.8, s)
    u += 0.14 * math.exp(-(phi / 0.09) ** 2)                      # keel
    u -= 0.06 * math.exp(-((abs(phi) - 0.22) / 0.07) ** 2)         # grooves beside it
    v -= math.copysign(0.07 * math.exp(-((abs(phi) - 1.55) / 0.09) ** 2), s)  # spiral flank groove
    return u, v


def shell():
    """Falcate ribs as real ridges across the outer half of each flank: each rib starts at the
    spiral groove, leans back, then sweeps forward towards the keel (a sickle). The inner half of
    the flank, inside the groove, carries only faint growth folds. The rib phase is integrated
    along the coil so rib density can grow towards the aperture."""
    rings, colors = [], []
    a0 = A_END - WHORLS * math.tau
    a = a0
    phase = 0.0
    while True:
        w = (a - a0) / (WHORLS * math.tau)
        ro = outer(a)
        rd = outer(a - math.tau) * 1.0
        rc, hh = (ro + rd) / 2, (ro - rd) / 2
        hw = 0.56 * hh
        e = radial(a)
        ribs = 24 + 12 * w                                  # ~22 ribs/whorl inside, ~36 at the aperture
        fade = 1.0 - nh.smoothstep(0.95, 1.0, w)           # smooth peristome
        ring, cols = [], []
        for phi in PHI:
            u, v = section(phi)
            ap = abs(phi)
            # outer flank: from the keel shoulder (0.4) to the spiral groove (1.45)
            t = min(1.0, max(0.0, (ap - 0.38) / 1.12))
            on = nh.smoothstep(0.30, 0.45, ap) * (1 - nh.smoothstep(1.47, 1.53, ap))
            # sickle: rib swept forward near the venter, slightly back near the groove
            lag = 0.38 * (1.0 - t) ** 2 - 0.08 * t
            f = 0.5 + 0.5 * math.cos(math.tau * (phase + lag))
            f = nh.smoothstep(0.25, 1.0, f) * on * fade
            inner = nh.smoothstep(1.6, 1.8, ap) * (1 - nh.smoothstep(2.3, 2.6, ap))   # faint folds inside the groove
            g = 0.5 + 0.5 * math.cos(math.tau * phase * 1.0)
            k = 1.0 + 0.30 * f * (0.85 + 0.15 * (1 - t)) + 0.04 * g * inner
            ring.append(e * (rc + u * hh * (1.0 + 0.05 * f)) + Vector((v * hw * k, 0, 0)))
            col = nh.lerp(CREAM, GREY, nh.smoothstep(1.3, 2.4, ap))
            col = nh.lerp(col, RIB, 0.55 * f)
            col = nh.lerp(col, tuple(x * 0.8 for x in CREAM), 0.6 * on * (1 - f))
            if 1.47 < ap < 1.63:
                col = GROOVE
            cols.append(col)
        rings.append(ring)
        colors.append(cols)
        if a >= A_END - 1e-6:
            break
        step = math.tau / (ribs * (2.7 if w > 0.35 else 2.2))
        a = min(A_END, a + step)
        phase += ribs * step / math.tau
    ap_c = radial(A_END) * (outer(A_END) + outer(A_END - math.tau)) / 2
    return am.grid_mesh(rings, colors), ap_c, (outer(A_END) - outer(A_END - math.tau)) / 2


def build():
    mb = nh.MeshBuilder()
    bm, aperture, hh = shell()
    mb.add(bm, None)
    am.soft_body(mb, aperture, (0, -1, 0), (0, 0, 1), hh * 0.6, arm_len=2.0, droop=0.45)
    return kit.finish(mb, "Hildoceras", pivot="center", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "Hildoceras", views=((35, 20), (-90, 5), (30, 50)))
