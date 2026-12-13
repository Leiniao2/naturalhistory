"""
Procedural Olenellus thompsoni (early Cambrian olenellid trilobite of Laurentia, ~5-8 cm).

Broad, spiny redlichiid: a large semicircular cephalon with long genal spines sweeping
back alongside the thorax, a glabella swelling into a bulbous frontal lobe and long
crescent eye lobes arcing from it back along the glabella; fourteen broad thoracic
segments tapering backwards, each pleura drawn out into a backswept sickle spine (the
third pair macropleural, reaching far back); a narrow fifteenth segment carrying a
long axial spine; a tiny button pygidium. Short antennae peek out in front and the
biramous legs (walking endopod plus a gill-flap exopod) cross under the shield and
reach past its margin. Muted olive-brown/grey shell.
Built with nh_ord_trilobite.py. Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Olenellus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_trilobite as tri  # noqa: E402
from mathutils import Vector  # noqa: E402

PROTHORAX = 14     # broad segments with pleural spines; segment 15 is narrow, with the axial spine
MACRO = 2          # the third segment's spines are macropleural

SPEC = tri.Spec(
    name="Olenellus",
    length=1.5, segments=PROTHORAX + 1, ceph_frac=0.37, pyg_frac=0.035,
    ceph_w=0.62, thorax_w=0.53, thorax_w_back=0.18, pyg_w=0.06,
    ceph_p=2.0, ceph_q=2.0, pyg_p=1.6, pyg_q=1.6,
    dome=0.07, axis_frac=0.24, axis_h=0.06, pyg_axis=0.8, pyg_ribs=0,
    glab_w=0.19, glab_front=1.7, glab_len=0.86, glab_h=0.13, glab_furrows=3,
    eye_size=1.0, eye_x=0.28, eye_y=0.40, eye_h=0.025,
    genal_spine=0.62, genal_spread=0.12, genal_r=0.038, border=0.12, antenna=0.17,
    pleural_spine=0.22, pleural_grow=0.12, pleural_r=0.02,
    rows_ceph=14, rows_seg=3, rows_pyg=4, cols=18,
    shell=(0.40, 0.38, 0.30), shell_light=(0.56, 0.53, 0.43),
    axis=(0.29, 0.26, 0.19), groove=(0.15, 0.14, 0.11), eye=(0.07, 0.07, 0.06),
    under=(0.42, 0.38, 0.30), leg=(0.52, 0.43, 0.31), spine=(0.31, 0.29, 0.23),
)
EXOPOD = (0.58, 0.47, 0.34)


class Body(tri.Body):
    """The Ordovician body with Olenellus' outline: a prothorax tapering steadily backwards,
    then a narrow fifteenth segment and a tiny pygidium."""

    def thorax_t(self, y):
        """0..1 along the prothorax, None on the narrow last segment or off the thorax."""
        y_pro = self.y_ceph + self.seg * PROTHORAX
        if self.y_ceph <= y < y_pro:
            return (y - self.y_ceph) / (y_pro - self.y_ceph)
        return None

    def half_width(self, y):
        s = self.s
        if self.y_ceph <= y < self.y_pyg:
            t = self.thorax_t(y)
            if t is None:
                w = 0.13
            else:
                w = s.thorax_w - (s.thorax_w - s.thorax_w_back) * t ** 1.6
            return w - 0.012 * self.groove(y)
        return super().half_width(y)

    def axis_width(self, y):
        if self.y_ceph <= y < self.y_pyg:
            t = self.thorax_t(y)
            return 0.125 * (1.0 - 0.35 * t) if t is not None else 0.075
        if y >= self.y_pyg:
            t = (y - self.y_pyg) / ((self.y_back - self.y_pyg) * self.s.pyg_axis)
            return 0.05 * (1.0 - 0.7 * t) if t < 1.0 else 0.0
        return 0.0

    def glabella(self, x, y):
        # low at the back (the occipital ring, level with the thoracic axis), swelling forward
        # into the frontal lobe
        clen = (self.y_ceph - self.y_front) * self.s.glab_len
        t = (self.y_ceph - y) / clen
        return super().glabella(x, y) * (0.4 + 0.6 * nh.smoothstep(0.02, 0.45, t))

    def color(self, co, n):
        # the glabella darker, ringed by its axial furrow, so it reads from above
        c = super().color(co, n)
        if co.y < self.y_ceph and n.z > -0.3:
            g = self.glabella(co.x, co.y)
            c = nh.lerp(c, self.s.groove, 0.75 * math.exp(-((g - 0.35) / 0.2) ** 2))
        return c

    def eyes(self):
        s = self.s
        ey = self.y_ceph - s.eye_y * (self.y_ceph - self.y_front)
        ex = s.eye_x * s.ceph_w
        return [(-ex, ey), (ex, ey)]


def leg(sx, y, w, reach, splay):
    """One biramous limb, crossing from under the axis out past the margin: the walking
    endopod (a separate loose part, kneeling down to the seabed) and the flap-like exopod
    (a smaller part touching it, so it swings with the leg)."""
    x0 = 0.085
    out = w + reach
    p0 = Vector((sx * x0, y, -0.03))
    p1 = Vector((sx * (x0 + 0.45 * (out - x0)), y + 0.3 * splay, -0.045))
    p2 = Vector((sx * (w + 0.4 * reach), y + 0.7 * splay, -0.075))
    p3 = Vector((sx * out, y + splay, -0.075 - 0.11 * min(1.0, reach / 0.07)))
    endo = nh.tube([p0, p1, p2, p3], [0.013, 0.011, 0.009, 0.0], sides=4)
    span = out - x0
    e0 = p1 + Vector((0, 0.004, 0.012))
    e1 = Vector((sx * (x0 + 0.45 * span + 0.42 * span), y + 0.3 * splay + 0.035, -0.032))
    exo = nh.tube([e0, e0.lerp(e1, 0.5) + Vector((0, 0.008, 0.003)), e1], [0.016, 0.018, 0.0],
                  sides=3, scale_xy=(1.0, 0.35))
    return endo, exo


def build(s):
    body = Body(s)
    sc = s.spine
    mb = nh.MeshBuilder()
    mb.add(body.shell(), body.color)

    for sx in (-1, 1):
        # long genal spines from the genal angles, sweeping back beside the thorax
        yb = body.y_ceph - 0.07
        w = body.half_width(yb)
        tip = (sx * (w + s.genal_spread * s.genal_spine), body.y_ceph + s.genal_spine, -0.015)
        mb.add(tri.spine((sx * (w - 0.03), yb, 0.0), tip, s.genal_r,
                         bend=(sx * 0.03, -0.02, 0)), sc)

        # sickle-shaped pleural spines, longer and more backswept towards the back
        for k in range(PROTHORAX):
            y = body.y_ceph + body.seg * (k + 0.5)
            w = body.half_width(y)
            f = k / (PROTHORAX - 1)
            # chord leaves the pleura obliquely, then the spine bows forward-out so its tip
            # hooks back parallel to the body (sickle, as on Olenellus fossils)
            if k == MACRO:
                L, a, bow = 0.74, math.radians(72), 0.12
            else:
                L, a, bow = s.pleural_spine * (1.0 + s.pleural_grow * f), math.radians(48 + 32 * f), 0.2
            d = Vector((sx * math.cos(a), math.sin(a), -0.04))
            base = Vector((sx * (w - 0.04), y, body.height(sx * (w - 0.04), y) * 0.5))
            r = s.pleural_r * (1.35 if k == MACRO else 1.0)
            perp = Vector((sx * math.sin(a), -math.cos(a), 0.0))
            mb.add(tri.curved_spine(base, base + d * L, r, perp * (bow * L), sides=5), sc)

        # long crescent eye lobes, from the frontal glabellar lobe back along the glabella
        ex, ey = body.eyes()[0 if sx < 0 else 1]
        arc = []
        for k in range(9):
            a = math.radians(-78 + 156 * k / 8)
            x = ex + sx * 0.085 * math.cos(a)
            y = ey + 0.135 * math.sin(a)
            arc.append((x, y, body.height(x, y) + 0.012))
        r = 0.024
        mb.add(nh.tube(arc, [r * 0.45, r * 0.8, r, r, r, r, r, r * 0.8, r * 0.45], sides=6),
               lambda co, n, sx=sx: s.eye if n.x * sx > -0.35 and n.z < 0.9 else s.shell_light)

        # short antennae peeking out in front
        yf = body.y_front
        mb.add(nh.tube([(sx * 0.07, yf + 0.07, -0.025), (sx * 0.10, yf - 0.02, -0.022),
                        (sx * 0.15, yf - 0.09, -0.016), (sx * 0.21, yf - s.antenna, -0.01)],
                       [0.012, 0.010, 0.007, 0.0], sides=5), s.groove)

        # legs: three cephalic pairs, then one per thoracic segment
        ys = [body.y_ceph - body.seg * (0.6 + 1.1 * i) for i in (2, 1, 0)]
        ys += [body.y_ceph + body.seg * (k + 0.15) for k in range(PROTHORAX + 1)]  # ahead of the spines
        for i, y in enumerate(ys):
            w = body.half_width(y)
            last = i == len(ys) - 1
            splay = -0.03 + 0.09 * i / (len(ys) - 1)
            endo, exo = leg(sx, y, w * (0.8 if i < 3 else 1.0) if not last else 0.16,
                            0.08 if i >= 3 else 0.07, splay)
            mb.add(endo, s.leg)
            mb.add(exo, EXOPOD)

    # the long axial spine of the fifteenth segment
    y15 = body.y_ceph + body.seg * (PROTHORAX + 0.45)
    z15 = body.height(0, y15)
    mb.add(tri.spine((0, y15, z15 - 0.012), (0, y15 + 0.46, z15 + 0.03), 0.028, flat=1.0), sc)

    obj = mb.to_object(s.name, roughness=0.5)
    vs = obj.data.vertices
    zs = [v.co.z for v in vs]
    ys = [v.co.y for v in vs]
    off = Vector((0, -(min(ys) + max(ys)) / 2, -(min(zs) + max(zs)) / 2))
    for v in vs:
        v.co += off
    return obj


if __name__ == "__main__":
    nh.run(lambda: build(SPEC), SPEC.name, **tri.VIEWS)
