"""
Procedural Phillipsia gemmulifera (Early Carboniferous of Ireland, Belgium and Britain; a
phillipsiid proetid trilobite about 3 cm long, one of the last trilobites) for map colonies
(Swim style, a sea-floor crawler). Synonym: Phillipsia pustulata (de Koninck).

An elongate-oval proetid, about 1.7 times as long as wide (Stanford's Geological Atlas plate
of "Phillipsia pustulata"): a semicircular cephalon (~31% of the length) with a raised,
rounded border and short genal spines; a long, nearly parallel-sided, moderately inflated
glabella reaching almost to the front border, with a deep occipital furrow and small basal
lobes; smooth holochroal crescent (kidney) eyes close beside the rear half of the glabella
on raised palpebral lobes (not lens-studded like Phacops); nine thoracic segments with a
narrow raised axis (~1/4 of the width) and furrowed pleurae; and a large, semi-elliptical
pygidium (~34% of the length) with a long tapering axis of many rings and fewer pleural ribs.
The whole shell is finely granulate ("gemmulifera", "pustulata"). Colour unknown: a warm
grey-brown. Moderately vaulted (height/length ~0.2), the glabella the highest point.

Built on nh_dev_trilobite.Body (shared builder) with a local Phillipsia-only outline,
height field and eyes (model-iterate 2026-12). Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/phillipsia_gemmulifera.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Phillipsia.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_dev_trilobite as tri  # noqa: E402

SPEC = tri.Spec(
    name="Phillipsia",
    ceph_frac=0.31, pyg_frac=0.34, segments=9, ceph_w=0.47, thorax_w=0.46, pyg_w=0.44,
    dome=0.16, axis_frac=0.27, glabella=0.075, glabella_w=0.125, genal_spine=0.10,
    tubercles=0.35, rows_ceph=30, rows_seg=4, rows_pyg=28, cols=40,
    shell=(0.40, 0.33, 0.27), shell_light=(0.62, 0.53, 0.43), axis=(0.50, 0.40, 0.31),
    groove=(0.16, 0.12, 0.09), under=(0.40, 0.33, 0.26), leg=(0.50, 0.38, 0.27),
    lens=(0.09, 0.08, 0.08), lens_light=(0.42, 0.40, 0.38),
)

PYG_RINGS = 15      # pygidial axial rings
PYG_RIBS = 9        # pygidial pleural ribs


class PhillipsiaBody(tri.Body):
    def ceph_t(self, y):
        return (self.y_ceph - y) / (self.y_ceph - self.y_front)

    def half_width(self, y):
        s = self.s
        if y < self.y_ceph:
            t = self.ceph_t(y)
            return max(0.03, s.ceph_w * max(0.0, 1.0 - t ** 2.4) ** 0.5)
        if y < self.y_pyg:
            t = (y - self.y_ceph) / (self.y_pyg - self.y_ceph)
            return s.thorax_w + (s.pyg_w - s.thorax_w) * t - 0.010 * self.groove(y)
        t = (y - self.y_pyg) / (self.y_back - self.y_pyg)
        return max(0.03, s.pyg_w * max(0.0, 1.0 - t ** 2.1) ** 0.55)

    def axis_width(self, y):
        s = self.s
        if y < self.y_ceph:
            # nearly parallel-sided glabella, a touch wider in front, rounded off at the front
            t = self.ceph_t(y)
            w = s.glabella_w * (0.92 + 0.10 * t)
            if t > 0.80:
                w *= max(0.0, 1.0 - ((t - 0.80) / 0.13) ** 2) ** 0.5
            return w
        if y < self.y_pyg:
            return s.axis_frac * self.half_width(y)
        t = (y - self.y_pyg) / (self.y_back - self.y_pyg)
        # long pygidial axis tapering to a blunt end at ~88% of the pygidium
        return s.axis_frac * s.pyg_w * max(0.0, 1.0 - (t / 0.88) ** 1.6) ** 0.5

    def eyes(self):
        cl = self.y_ceph - self.y_front
        ey = self.y_ceph - 0.36 * cl
        ex = self.s.glabella_w + 0.085
        return [(-ex, ey), (ex, ey)]

    def ring(self, y):
        """Pygidial axial ring furrows (applied on the axis only)."""
        t = (y - self.y_pyg) / (self.y_back - self.y_pyg)
        if t <= 0.02 or t > 0.88:
            return 0.0
        f = t / 0.88 * PYG_RINGS
        d = min(f - math.floor(f), 1.0 - (f - math.floor(f)))
        return math.exp(-(d / 0.16) ** 2)

    def rib(self, x, y):
        """Pygidial pleural rib furrows (fewer than the axial rings), fading toward the border."""
        t = (y - self.y_pyg) / (self.y_back - self.y_pyg)
        if t <= 0 or t > 0.85:
            return 0.0
        u = abs(x) / max(self.half_width(y), 1e-3)
        f = (t + 0.10 * u) / 0.85 * PYG_RIBS
        d = min(f - math.floor(f), 1.0 - (f - math.floor(f)))
        return math.exp(-(d / 0.15) ** 2) * nh.smoothstep(0.98, 0.80, u)

    def height(self, x, y):
        s = self.s
        w = self.half_width(y)
        u = min(1.0, abs(x) / w)
        env = self.envelope(y)
        h = s.dome * (1.0 - u ** 2.2) ** 0.55 * env
        aw = self.axis_width(y)
        ax = math.exp(-(x / max(aw, 1e-3)) ** 4) if aw > 0 else 0.0
        if y < self.y_ceph:
            t = self.ceph_t(y)
            # moderately inflated glabella, highest in its middle, rounded off in front
            g = s.glabella * nh.smoothstep(0.02, 0.22, t) * (1.0 - nh.smoothstep(0.80, 0.95, t))
            g *= 0.85 + 0.15 * math.sin(math.pi * min(1.0, t / 0.9))
            h += g * ax
            h -= 0.020 * math.exp(-((abs(x) - aw * 1.05) / 0.022) ** 2) * (1.0 - nh.smoothstep(0.85, 0.97, t))
            h -= 0.007 * math.exp(-((t - 0.12) / 0.025) ** 2) * ax                     # occipital furrow
            h -= 0.008 * math.exp(-((t - 0.24) / 0.025) ** 2) * math.exp(-((abs(x) - aw * 0.75) / 0.03) ** 2)  # 1p furrow (basal lobe)
            # raised cephalic border with a border furrow inside it
            h += 0.016 * nh.smoothstep(0.86, 0.95, u) * (1.0 - nh.smoothstep(0.985, 1.0, u))
            h -= 0.012 * math.exp(-((u - 0.83) / 0.035) ** 2) * (1.0 - ax)
            # palpebral lobes (the eye bulges sit on their outer edge)
            for ex, ey in self.eyes():
                d = math.hypot((x - ex) / 0.055, (y - ey) / 0.085)
                h += 0.030 * math.exp(-d ** 3)
        else:
            h += 0.060 * ax * env ** 0.5
            h -= 0.026 * math.exp(-((abs(x) - aw * 1.08) / 0.026) ** 2)                # axial furrows
            p = self.phase(y)
            if p is not None and y < self.y_pyg:  # pleural furrow along each pleura
                h -= 0.010 * math.exp(-((p - 0.5) / 0.12) ** 2) * nh.smoothstep(1.1, 1.4, abs(x) / max(aw, 1e-3)) * (1.0 - u)
            if y > self.y_pyg:
                h -= 0.018 * self.rib(x, y) * (1.0 - ax) + 0.016 * self.ring(y) * ax
                h += 0.006 * nh.smoothstep(0.88, 0.97, u)                              # narrow pygidial border
        h -= 0.012 * self.groove(y) * (1.0 - 0.4 * u)
        return h

    def color(self, co, n):
        c = super().color(co, n)
        if co.y > self.y_pyg and n.z > -0.3:
            aw = self.axis_width(co.y)
            ax = math.exp(-(co.x / max(aw, 1e-3)) ** 4) if aw > 0 else 0.0
            c = nh.lerp(c, self.s.groove, 0.55 * self.rib(co.x, co.y) * (1.0 - ax) + 0.6 * self.ring(co.y) * ax)
        return c


def build():
    s = SPEC
    body = PhillipsiaBody(s)
    mb = nh.MeshBuilder()
    mb.add(body.shell(), body.color)
    for sx in (-1, 1):
        # short genal spine continuing the cephalic border back past the first segment
        yb = body.y_ceph - 0.04
        w = body.half_width(yb)
        mb.add(tri.spine((sx * (w - 0.025), yb, 0.0), (sx * (w + 0.02), body.y_ceph + s.genal_spine, -0.02),
                         0.026, bend=(sx * 0.012, 0, 0)), s.shell)
        # smooth holochroal crescent eye on the outer edge of the palpebral lobe
        ex, ey = body.eyes()[0 if sx < 0 else 1]
        pts = []
        for k in range(13):
            a = math.radians(-80 + 160 * k / 12)
            x = ex + sx * 0.048 * math.cos(a)
            y = ey + 0.085 * math.sin(a)
            pts.append(Vector((x, y, body.height(x, y) + 0.004)))
        rr = [0.014] + [0.027 * math.sin(math.pi * (0.08 + 0.84 * k / 12)) ** 0.5 for k in range(1, 12)] + [0.014]
        mb.add(nh.tube(pts, rr, sides=10, scale_xy=(1.0, 1.0)),
               lambda co, n: s.lens_light if n.z > 0.75 else s.lens)
        # antennae and leg tips just showing under the pleurae
        yf = body.y_front
        mb.add(nh.tube([(sx * 0.06, yf + 0.06, -0.02), (sx * 0.12, yf - 0.04, -0.018),
                        (sx * 0.22, yf - 0.12, -0.012)], [0.010, 0.008, 0.0], sides=5), s.groove)
        for k in range(s.segments):
            y = body.y_ceph + body.seg * (k + 0.5)
            w = body.half_width(y)
            mb.add(nh.tube([(sx * (w - 0.08), y, -0.03), (sx * (w - 0.005), y + 0.02, -0.05)],
                           [0.010, 0.0], sides=4), s.leg)
    obj = mb.to_object(s.name, roughness=0.5)
    vs = obj.data.vertices
    xs, ys, zs = [v.co.x for v in vs], [v.co.y for v in vs], [v.co.z for v in vs]
    off = Vector((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -(min(zs) + max(zs)) / 2))
    for v in vs:
        v.co += off
    return obj


if __name__ == "__main__":
    nh.run(build, "Phillipsia", views=((30, 40), (0, 85), (-90, 12), (150, 30)))
