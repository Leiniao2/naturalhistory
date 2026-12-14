"""
Procedural Dicranurus monstrosus for the map: an odontopleurid trilobite from the Early
Devonian (Emsian, about 400 million years ago) of the Jebel Issoumour area, Morocco;
about 5-6 cm long without its spines.

Odontopleurids are the spiniest of all trilobites. Dicranurus is unmistakable for the
pair of great, ram's-horn spines rising from the occipital ring at the back of its head,
which sweep up, back and curl round outwards. It also had long genal spines, a long,
backward-curving spine on the tip of every one of its nine thoracic segments, a small
pygidium with a pair of long spines, and a finely tuberculate shell; its eyes sat on
low stalks.

Built with nh_dev_spiny.py (nh_ord_trilobite shell) plus the curled horns. Colours are
unknown: ochre with darker grooves. Faces -Y, pivot at the body centre (Swim style).

Usage:
  blender --background --python tools/blender/dicranurus_monstrosus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Dicranurus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_dev_spiny as sp  # noqa: E402

SHELL = (0.60, 0.40, 0.18)
LIGHT = (0.80, 0.60, 0.32)
HORN = (0.70, 0.50, 0.25)

SPEC = sp.tri.Spec(
    name="Dicranurus",
    length=0.9, segments=9, ceph_frac=0.34, pyg_frac=0.10,
    ceph_w=0.38, thorax_w=0.30, thorax_w_back=0.22, pyg_w=0.18,
    ceph_p=1.6, ceph_q=2.4, pyg_p=1.5, pyg_q=1.5,
    dome=0.05, axis_frac=0.40, axis_h=0.07, pyg_axis=0.6, pyg_ribs=1,
    glab_w=0.36, glab_front=0.9, glab_len=0.85, glab_h=0.10, glab_furrows=2,
    eye_size=0.6, eye_x=0.6, eye_y=0.40, eye_stalk=0.05,
    genal_spine=0.62, genal_spread=0.40, genal_r=0.026, genal_curve=0.10,
    pleural_spine=0.0, pleural_r=0.015,   # pleural spines: drooping arcs in extras()
    pyg_spines=[(0.35, 0.50, 0.12), (0.75, 0.22, 0.45)], border=0.1, rows_seg=4,
    shell=SHELL, shell_light=LIGHT, axis=(0.52, 0.33, 0.14),
    groove=(0.20, 0.12, 0.05), under=(0.42, 0.30, 0.16),
)


def pleural_spines(mb, body):
    """Odontopleurid thoracic spines (AMNH FI 83817, HMNS DSC02021, Commons 'Dicranurus
    monstrosus 1'): long and slender, swinging out and back from the tip of each segment and
    arching DOWN to the sea floor, so the body stands raised on them; the front ones point more
    outward, the rear ones more backward."""
    s = body.s
    for sx in (-1, 1):
        for k in range(s.segments):
            f = k / max(1, s.segments - 1)
            y = body.y_ceph + body.seg * (k + 0.5)
            w = body.half_width(y)
            L = 0.50 - 0.08 * f
            a = math.radians(22 + 50 * f)                   # back from straight out
            d = Vector((sx * math.cos(a), math.sin(a), 0.0))
            b = Vector((sx * (w - 0.03), y, body.height(sx * (w - 0.03), y) * 0.5))
            pts = []
            n = 9
            for i in range(n):
                t = i / (n - 1)
                q = b + d * (L * t)
                q.z += 0.05 * math.sin(math.pi * t * 0.8) - 0.17 * t ** 1.8    # rise, then arch down
                q += Vector((-sx * math.sin(a), math.cos(a), 0)) * (0.06 * L * math.sin(math.pi * t))  # sweep back
                pts.append(q)
            radii = [s.pleural_r * (1.0 - 0.9 * (i / (n - 1)) ** 1.2) for i in range(n - 1)] + [0.0]
            mb.add(nh.tube(pts, radii, sides=6), SHELL)


def extras(mb, body):
    sp.tubercles(mb, body, 120, 0.008, LIGHT, seed=3)
    pleural_spines(mb, body)
    y0 = body.y_ceph - 0.05
    z0 = body.height(0.05, y0)
    for sx in (-1, 1):
        # ram's horn (Commons side photos; AMNH FI 83817): from the occipital ring up and
        # back over the front of the thorax, down behind, forward underneath and curling up
        # inside - one closed loop about a cephalon-length across, its plane leaning outward,
        # its top only ~1.5 shell heights above the shell (was a tall upright question mark).
        pts = []
        n = 30
        r0, r1 = 0.15, 0.07
        ph0, ph1 = -0.35, 2.0 * math.pi
        cb, ch = y0 + r0 * math.cos(ph0), z0 - r0 * math.sin(ph0)
        for i in range(n):
            t = i / (n - 1)
            ph = ph0 + (ph1 - ph0) * t
            r = r0 + (r1 - r0) * t
            back, up = -r * math.cos(ph), r * math.sin(ph)
            out = 0.05 + 0.20 * t ** 0.7 + 0.45 * max(0.0, -up) * t   # loop leans outward at the bottom
            pts.append((sx * out, cb + back, ch + up))
        sp.curl(mb, pts, 0.036, HORN, sides=9)


if __name__ == "__main__":
    nh.run(lambda: sp.build(SPEC, extras), SPEC.name, **sp.VIEWS)
