"""
Shared helpers for the open-sea teleost set (tools/newspecies/teleosts, set "open"):
Thunnus thynnus, Xiphias gladius, Gadus morhua, Pleuronectes platessa, Regalecus glesne,
Melanocetus johnsonii. Builds on nh_cre_tetrapod / nh_cre_marine (fused loft bodies, membrane
fins) and nh_model.

Fish are laid out in side view: length along Y (snout at -Y, facing -Y), height along Z, the
pivot at the body centre. A body is described by axis rows (y, z, half width, half height) as
nh_cre_tetrapod.Spec takes them; Profile interpolates those rows so paint functions and fin
placement can ask for the body's top, bottom and width at any y.
"""

import math

from mathutils import Vector

import nh_model as nh
import nh_cre_core as cc
import nh_cre_tetrapod as tp

# dark open-water backdrop; three-quarter views from above as the map shows them, a side view
VIEWS = dict(background=(0.05, 0.18, 0.24), views=((35, 22), (-90, 6), (20, 70), (150, 45)), size=640)


class Profile:
    """Linear interpolation of axis rows (y, z, hw, hh) along y."""

    def __init__(self, rows):
        self.rows = sorted(rows, key=lambda r: r[0])

    def _at(self, y, k):
        r = self.rows
        if y <= r[0][0]:
            return r[0][k]
        for a, b in zip(r, r[1:]):
            if y <= b[0]:
                t = (y - a[0]) / max(1e-9, b[0] - a[0])
                return a[k] + (b[k] - a[k]) * t
        return r[-1][k]

    def zc(self, y):
        return self._at(y, 1)

    def hw(self, y):
        return self._at(y, 2)

    def hh(self, y):
        return self._at(y, 3)

    def top(self, y):
        return self.zc(y) + self.hh(y)

    def bot(self, y):
        return self.zc(y) - self.hh(y)

    def s(self, co):
        """Height on the flank: -1 belly line, 0 mid-flank, +1 back line."""
        h = max(1e-4, self.hh(co.y))
        return max(-1.5, min(1.5, (co.z - self.zc(co.y)) / h))

    def surface_x(self, y, z, power=2.1):
        h = max(1e-4, self.hh(y))
        s = min(1.0, abs((z - self.zc(y)) / h))
        return self.hw(y) * (1.0 - s ** power) ** (1.0 / power)


def fin(mb, base, tip, color, thickness=0.012, side=None, nv=4, n=10):
    """Fin membrane between a base polyline (on the body) and its outer edge polyline.
    side None = a vertical (median) fin, else a horizontal one. color: rgb or fn(co, n)."""
    hint = Vector((1, 0, 0)) if side is None else Vector((0, 0, 1))
    mb.add(cc.membrane(cc.polyline(base, n), cc.polyline(tip, n), nv=nv, thickness=thickness,
                       normal_hint=hint), color)


def paired_fin(mb, root_a, root_b, tip_a, tip_b, color, thickness=0.01, nv=4, n=8):
    """A pair of fins (pectoral, pelvic) given for the right (+x) side, mirrored to the left."""
    for sx in (1, -1):
        m = lambda p: (sx * p[0], p[1], p[2])
        fin(mb, [m(root_a), m(root_b)], [m(tip_a), m(tip_b)], color, thickness=thickness, side=1, nv=nv, n=n)


def finlets(mb, prof, y0, y1, count, color, up=True, size=0.035, sink=0.006):
    """A row of small triangular finlets along the back (up) or belly between y0 and y1."""
    sg = 1 if up else -1
    for i in range(count):
        y = y0 + (y1 - y0) * i / max(1, count - 1)
        z = (prof.top(y) if up else prof.bot(y)) - sg * sink
        sz = size * (1.0 - 0.25 * i / max(1, count - 1))
        fin(mb, [(0, y - sz * 0.25, z), (0, y + sz * 0.45, z)],
            [(0, y + sz * 0.55, z + sg * sz * 0.9), (0, y + sz * 0.62, z + sg * sz * 0.05)],
            color, thickness=0.006, nv=2, n=4)


def crescent_tail(mb, y, z, span, sweep, chord, color, thickness=0.014, rows=10):
    """A tall lunate (crescent) tail from the peduncle at (0, y, z): lobes reach +-span up and
    down and sweep back by `sweep`; chord is the lobes' width at the root. color(co, n) or rgb."""
    for sg in (1, -1):
        lead, trail = [], []
        for i in range(rows):
            t = i / (rows - 1)
            zz = z + sg * span * t
            yl = y - chord * 0.35 + sweep * t ** 1.5               # leading edge, curving back
            yt = y + chord * 0.65 * (1 - t) ** 0.7 + sweep * t ** 1.5 + 0.004 * t  # trailing (concave)
            lead.append((0, yl, zz))
            trail.append((0, max(yt, yl + 0.004), zz))
        mb.add(cc.membrane(lead, trail, nv=4, thickness=thickness, normal_hint=Vector((1, 0, 0))), color)


def banded(c, d, t):
    return nh.lerp(c, d, max(0.0, min(1.0, t)))


def run(make, name, preview=None):
    nh.run(lambda: tp.build(make()), name, **(preview or VIEWS))
