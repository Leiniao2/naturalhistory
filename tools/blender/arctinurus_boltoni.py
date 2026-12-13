"""
Procedural Arctinurus boltoni (mid-Silurian lichid trilobite from the Rochester Shale of
New York, up to about 18 cm long) for map colonies (Swim style).

One of the largest, broadest Silurian trilobites: a very wide, flat, heavily tuberculate
exoskeleton; a cephalon with a large, swollen, lobed glabella, small eyes and short genal
spines; eleven thoracic segments whose pleurae end in broad, flat, backward-curving
spines; and a big pygidium fringed with three pairs of broad, flattened marginal spines.
Warm red-brown with pale tubercles. Built with nh_ord_trilobite.py (via nh_dev_spiny) with a
species-specific lichid cephalon (broad central glabellar lobe reaching the front margin,
a pair of big longitudinal bullar lobes, occipital ring), broad flat backward-curving
pleural spines and three pairs of broad flat pygidial spines. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/arctinurus_boltoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArctinurusBoltoni.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_ord_trilobite as tri  # noqa: E402
import nh_dev_spiny as sp  # noqa: E402

SHELL = (0.50, 0.29, 0.17)
LIGHT = (0.74, 0.54, 0.36)
SPINE = (0.58, 0.36, 0.22)

# Proportions from the Houston (HMNS) and Tokyo (NMNS) Rochester Shale specimens and the
# Commons life restoration: a broad oval about 0.8 as wide as long including spines,
# cephalon ~0.26 L, 11 thoracic segments, pygidium ~0.24 L with three pairs of broad spines.
SPEC = tri.Spec(
    name="ArctinurusBoltoni",
    length=1.0, segments=11, ceph_frac=0.23, pyg_frac=0.22,
    ceph_w=0.44, thorax_w=0.43, thorax_w_back=0.36, pyg_w=0.33,
    ceph_p=2.1, ceph_q=2.2, pyg_p=1.5, pyg_q=1.4,
    dome=0.05, axis_frac=0.23, axis_h=0.055, pyg_axis=0.75, pyg_ribs=3,
    glab_w=0.0, glab_h=0.0, glab_furrows=0,
    eye_size=0.65, eye_x=0.56, eye_y=0.30, eye_h=0.03,
    genal_spine=0.09, genal_spread=0.25, genal_r=0.030,
    pleural_spine=0.0, border=0.08, rows_seg=4, rows_ceph=24, cols=32,
    antenna=0.06,
    shell=SHELL, shell_light=LIGHT, axis=(0.44, 0.25, 0.14),
    groove=(0.18, 0.10, 0.06), under=(0.40, 0.26, 0.16), leg=(0.56, 0.38, 0.24),
)


def _blob(x, y, cx, cy, rx, ry, k=4.0):
    d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
    return math.exp(-d ** (k / 2))


class ArcBody(tri.Body):
    """Lichid cephalon: broad central lobe expanding forward to the anterior border, a big
    longitudinal bullar lobe either side of it (separated by deep furrows), an occipital ring."""

    def lobes(self, x, y):
        yc, yf = self.y_ceph, self.y_front
        if y > yc + 0.01:
            return 0.0, 0.0
        CL = yc - yf
        t = max(0.0, min(1.0, (yc - y) / CL))           # 0 back, 1 front
        cw = 0.07 + 0.08 * t ** 1.3                   # central lobe half-width
        front = 1.0 - nh.smoothstep(0.84, 1.02, t)
        central = math.exp(-(abs(x) / cw) ** 4) * front * nh.smoothstep(0.0, 0.26, t)
        bull = _blob(abs(x), y, 0.135, yc - CL * 0.48, 0.065, CL * 0.30, k=2.2)
        occ = math.exp(-(abs(x) / 0.13) ** 4) * math.exp(-((y - (yc - CL * 0.10)) / (CL * 0.11)) ** 2)
        return max(central * 0.11, bull * 0.09, occ * 0.05), max(central, bull, occ)

    def height(self, x, y):
        h = super().height(x, y)
        if y < self.y_ceph + 0.01:
            l, _ = self.lobes(x, y)
            h += l * self.envelope(y) ** 0.3
        return h

    def color(self, co, n):
        c = super().color(co, n)
        if n.z > -0.3 and co.y < self.y_ceph + 0.01:
            _, m = self.lobes(co.x, co.y)
            c = nh.lerp(c, self.s.shell_light, 0.35 * m)
        return c




def flat_spine(mb, base, dirs, L, r, color, n=7, flat=0.28):
    """Broad, flat, tapering spine; dirs = (start direction, end direction) blended along it."""
    d0, d1 = (Vector(d).normalized() for d in dirs)
    pts = [Vector(base)]
    q = Vector(base)
    for i in range(1, n):
        q = q + d0.lerp(d1, (i - 0.5) / (n - 1)).normalized() * (L / (n - 1))
        pts.append(q.copy())
    radii = [r * (1.0 - (i / (n - 1)) ** 1.8) for i in range(n - 1)] + [0.0]
    mb.add(nh.tube(pts, radii, sides=8, scale_xy=(1.0, flat)), color)


def extras(mb, body):
    s = body.s
    for sx in (-1, 1):
        # pleurae end in broad flat spines that bend back; longer and more swept towards the rear
        for k in range(s.segments):
            f = k / (s.segments - 1)
            y = body.y_ceph + body.seg * (k + 0.5)
            w = body.half_width(y)
            base = Vector((sx * (w - 0.035), y, body.height(sx * (w - 0.035), y) * 0.4))
            a0 = math.radians(20 + 25 * f)
            a1 = math.radians(62 + 18 * f)
            L = 0.13 + 0.05 * f
            flat_spine(mb, base, ((sx * math.cos(a0), math.sin(a0), -0.01), (sx * math.cos(a1), math.sin(a1), -0.015)),
                       L, body.seg * 0.56, SPINE)
        # pygidium: three pairs of broad flat marginal spines, the rearmost nearly parallel
        y0, y1 = body.y_pyg, body.y_back
        for fy, L, a0, a1, r in ((0.12, 0.20, 45, 75, 0.034), (0.45, 0.23, 60, 84, 0.040), (0.80, 0.21, 75, 92, 0.040)):
            y = y0 + (y1 - y0) * fy
            w = body.half_width(y)
            bx = w - 0.03
            base = Vector((sx * bx, y, body.height(sx * bx, y) * 0.4))
            flat_spine(mb, base, ((sx * math.cos(math.radians(a0)), math.sin(math.radians(a0)), -0.03),
                                  (sx * math.cos(math.radians(a1)), math.sin(math.radians(a1)), -0.03)), L, r, SPINE)
    # coarse tubercles, densest on the glabellar lobes; the fine granulation is in the bake
    sp.tubercles(mb, body, 70, 0.0075, LIGHT, seed=5, y_range=(body.y_front + 0.03, body.y_ceph - 0.01), edge=0.8)
    sp.tubercles(mb, body, 50, 0.006, LIGHT, seed=9, y_range=(body.y_ceph, body.y_back - 0.03), edge=0.85)


SPEC.body_class = ArcBody   # lichid cephalon (builder hook, replaces the old runtime patch)
SPEC.extras = extras


if __name__ == "__main__":
    nh.run(lambda: tri.build(SPEC), SPEC.name, **sp.VIEWS)
