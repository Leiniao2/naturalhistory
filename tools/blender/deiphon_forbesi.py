"""
Procedural Deiphon forbesi (mid-Silurian cheirurid trilobite of Bohemia and Britain, about
3 cm long) for map colonies (Swim style).

A bizarre, probably free-swimming trilobite: its head is little more than a huge,
balloon-like, tuberculate glabella with long, outward-curving genal spines; the narrow
thorax of nine segments has its pleurae drawn out into long, free spines; and the tiny
pygidium carries a pair of long, backward-sweeping spines. Light, spiny build for life
in open water. Pale amber with darker spines. Built with nh_sil_trilobite.py (+ the
glabella and pygidial spines via nh_sil_extra). Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/deiphon_forbesi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DeiphonForbesi.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_sil_trilobite as tr  # noqa: E402
import nh_sil_extra as ex  # noqa: E402

SPEC = tr.Spec(
    name="DeiphonForbesi",
    length=1.2, segments=9, ceph_frac=0.34, pyg_frac=0.10, W=0.24, thorax_w=0.15, thorax_w_back=0.11, pyg_w=0.10,
    ceph_p=1.6, ceph_q=1.4, pyg_p=1.5, pyg_q=1.2, dome=0.05, glab_front=0.10, glab_back=0.10, glab_h=0.04,
    glab_len=0.6, glab_furrows=0, axis_w=0.11, axis_h=0.06, eye="small", eye_x=0.20, eye_y=0.45, eye_size=0.8,
    genal_spine=0.0, pleural_tips=0.0, pyg_rings=2, pyg_ribs=1, tubercles=0, antenna=0.10,
    shell=(0.78, 0.60, 0.36), shell_light=(0.92, 0.80, 0.58), axis=(0.70, 0.50, 0.28), groove=(0.34, 0.22, 0.10),
    under=(0.66, 0.50, 0.32), leg=(0.70, 0.54, 0.34),
)
SPINE = (0.48, 0.32, 0.16)


def extras(mb):
    s = SPEC
    yf = -s.length / 2
    yb = s.length / 2
    yc = yf + s.length * s.ceph_frac
    gy = yf + (yc - yf) * 0.45

    def glab_col(co, n):
        c = s.shell
        k = noise.noise(co * 55.0)
        if k > 0.30:
            c = s.shell_light
        elif k < -0.35:
            c = s.groove
        return c
    mb.add(nh.uv_ellipsoid((0, gy, 0.08), (0.19, 0.20, 0.17), 20, 14), glab_col)
    # long genal spines sweeping out and back to about the 6th thoracic segment
    for sx in (-1, 1):
        b0 = Vector((sx * 0.17, yc - 0.08, 0.02))
        mb.add(nh.tube([b0, b0 + Vector((sx * 0.16, -0.02, -0.01)), b0 + Vector((sx * 0.30, 0.10, -0.02)),
                        b0 + Vector((sx * 0.36, 0.30, -0.03)), b0 + Vector((sx * 0.34, 0.50, -0.04))],
                       [0.034, 0.026, 0.018, 0.010, 0.0], sides=8), SPINE)
        # pygidial spines: a long, diverging pair
        p0 = Vector((sx * 0.05, yb - 0.06, 0.01))
        mb.add(nh.tube([p0, p0 + Vector((sx * 0.08, 0.16, 0.0)), p0 + Vector((sx * 0.20, 0.36, -0.01)),
                        p0 + Vector((sx * 0.26, 0.48, -0.02))], [0.028, 0.020, 0.010, 0.0], sides=8), SPINE)
    # free pleural spines: each thoracic pleura is a separate, rod-like spine curving back
    yp = yb - s.length * s.pyg_frac
    n = s.segments
    for i in range(n):
        t = (i + 0.5) / n
        y = yc + (yp - yc) * t
        w0 = s.thorax_w + (s.thorax_w_back - s.thorax_w) * t
        ln = 0.30 - 0.06 * t
        back = 0.06 + 0.16 * t
        for sx in (-1, 1):
            b0 = Vector((sx * (w0 - 0.02), y, 0.02))
            mb.add(nh.tube([b0, b0 + Vector((sx * ln * 0.55, back * 0.25, -0.012)),
                            b0 + Vector((sx * ln, back, -0.03))], [0.020, 0.014, 0.0], sides=6), SPINE)
    # small eyes on the side of the glabella
    for sx in (-1, 1):
        a = math.radians(35)
        mb.add(nh.ellipsoid((sx * 0.18 * math.cos(a), gy + 0.06, 0.08 + 0.15 * math.sin(a) * 0.5),
                            (0.022, 0.022, 0.022), 2), s.eye_col)


if __name__ == "__main__":
    nh.run(lambda: ex.with_extras(lambda: tr.build(SPEC), extras), SPEC.name, **tr.VIEWS)
