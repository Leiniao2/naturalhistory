"""
Procedural Olenoides serratus (Burgess Shale corynexochid trilobite, up to ~9 cm).

Oval trilobite (width ~0.62 of length): semicircular cephalon (~1/3 of length) with a
large, slightly forward-widening furrowed glabella reaching the front border, small
eyes beside it and short genal spines; seven thoracic segments with a raised axis and
pleurae ending in short backswept spines; a large semicircular pygidium (~1/3; head, thorax and tail about equal)
fringed with six pairs of short marginal spines. Famous for preserved soft parts, so
it carries a pair of long, outward-curving antennae (~0.8 body length) sweeping out to the sides, a pair of
antenna-like tail cerci (~0.5 body length) and walking-leg tips peeking from under
the shield. Dark grey-brown with a lighter axis.
Built on nh_ord_trilobite.py (shell, spines, eyes, legs) plus species extras
(marginal pygidial spines, long antennae, cerci). Faces -Y, pivot at the body centre.

Output: Assets/Resources/Models/Species/Olenoides.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_trilobite as tri  # noqa: E402
from mathutils import Vector  # noqa: E402

SPEC = tri.Spec(
    name="Olenoides",
    length=1.6, segments=7, ceph_frac=0.32, pyg_frac=0.31,
    ceph_w=0.55, thorax_w=0.53, thorax_w_back=0.46, pyg_w=0.43,
    ceph_p=2.0, ceph_q=2.0, pyg_p=2.2, pyg_q=1.8,
    dome=0.09, axis_frac=0.27, axis_h=0.10, pyg_axis=0.75, pyg_ribs=4,
    glab_w=0.30, glab_front=1.3, glab_len=0.93, glab_h=0.15, glab_furrows=3,
    eye_size=0.9, eye_x=0.5, eye_y=0.5, eye_h=0.04,
    genal_spine=0.24, genal_spread=0.08, genal_r=0.03, genal_curve=0.03,
    pleural_spine=0.16, pleural_grow=0.04, pleural_back=0.8, pleural_r=0.026, pleural_curve=0.12,
    border=0.10, antenna=0.0, rows_seg=4, rows_ceph=18, rows_pyg=14, cols=30,
    shell=(0.34, 0.29, 0.25), shell_light=(0.55, 0.47, 0.39),
    axis=(0.50, 0.40, 0.31), groove=(0.17, 0.13, 0.11), under=(0.42, 0.34, 0.27),
    leg=(0.58, 0.44, 0.31),
)
APP = (0.40, 0.31, 0.23)   # antennae and cerci


def extras(mb):
    s = SPEC
    body = tri.Body(s)
    plen = body.y_back - body.y_pyg
    for sx in (-1, 1):
        # six pairs of short marginal pygidial spines, pointing out and back
        for k in range(6):
            t = 0.12 + 0.15 * k
            y = body.y_pyg + plen * t
            w = body.half_width(y)
            out = Vector((sx * (1.0 - 0.75 * t), 0.35 + 0.9 * t, 0.0)).normalized()
            L = 0.10 + 0.03 * math.sin(math.pi * t)
            base = Vector((sx * (w - 0.025), y, 0.0))
            mb.add(tri.curved_spine(base, base + out * L + Vector((0, 0, -0.01)), 0.02,
                                    (sx * 0.0, -0.01, 0), sides=6), s.shell)
        # long antennae from under the front margin, curving outwards
        a = [Vector((sx * 0.07, body.y_front + 0.10, -0.03))]
        ang, step = math.radians(8), 0.09
        for i in range(12):
            ang += math.radians(6.0)
            a.append(a[-1] + Vector((sx * math.sin(ang) * step, -math.cos(ang) * step, 0.004)))
        mb.add(nh.tube(a, [0.016 * (1 - i / len(a)) ** 0.7 + 0.003 for i in range(len(a) - 1)] + [0.0],
                       sides=6), APP)
        # cerci: antenna-like rear appendages from under the pygidium
        c = [Vector((sx * 0.05, body.y_back - 0.08, -0.03))]
        ang = math.radians(6)
        for i in range(8):
            ang += math.radians(2.5)
            c.append(c[-1] + Vector((sx * math.sin(ang) * 0.1, math.cos(ang) * 0.1, 0.002)))
        mb.add(nh.tube(c, [0.013 * (1 - i / len(c)) ** 0.7 + 0.003 for i in range(len(c) - 1)] + [0.0],
                       sides=6), APP)
        # cephalic legs (3 pairs under the head) peeking out like the thoracic ones
        for k in range(3):
            y = body.y_ceph - 0.07 - 0.09 * k
            w = body.half_width(y)
            mb.add(nh.tube([(sx * (w - 0.08), y, -0.03), (sx * (w - 0.005), y + 0.01, -0.04),
                            (sx * (w + 0.02), y + 0.02, -0.055)], [0.012, 0.009, 0.0], sides=4), s.leg)


def build():
    orig = nh.MeshBuilder.to_object

    def to_object(self, name, **kw):
        extras(self)
        return orig(self, name, **kw)

    nh.MeshBuilder.to_object = to_object
    try:
        return tri.build(SPEC)
    finally:
        nh.MeshBuilder.to_object = orig


if __name__ == "__main__":
    nh.run(build, SPEC.name, **tri.VIEWS)
