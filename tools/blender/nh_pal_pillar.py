"""
Helpers for heavy, graviportal nh_pal_quad species (brontotheres, Uintatherium, Arsinoitherium):
species scripts call these from their `extra(b, L)` hook. nh_pal_quad itself is unchanged.

pillar_legs(): smooth fill tubes from the shoulder / haunch mass to the wrist / hock, so the
upper arm and thigh run into the lower leg as one column (no groove at the elbow / knee),
the fix first made in paraceratherium_transouralicum.py.
toes(): blunt hoofed toes around the front of each pad foot.
brisket(): a deep chest / brisket under the shoulders so the trunk is not shallow.
"""

import math

import nh_model as nh
from mathutils import Vector


def _feet(L):
    s = L.s
    w = s.width * 0.78
    return [(-w, L.sh.y - 0.02 - s.stride, True), (w, L.sh.y - 0.02 + s.stride, True),
            (-w * 1.05, L.hp.y + 0.03 + s.stride, False), (w * 1.05, L.hp.y + 0.03 - s.stride, False)]


def pillar_legs(b, L, thick=1.0):
    s, c = L.s, L.s.coat
    d = s.depth
    w0 = s.width * 0.78
    for x, st in ((-w0, -s.stride), (w0, s.stride)):
        r = s.fore_r * thick
        top = L.sh + Vector((x * 0.75, -d * 0.15, d * 0.1))
        elbow = Vector((x, L.sh.y + d * 0.15, L.sh.z - d * 0.85))
        wrist = Vector((x * 1.02, L.sh.y - 0.02 + st + 0.005, s.foot_r * 1.6 + (elbow.z - s.foot_r) * 0.18))
        foot = Vector((wrist.x, wrist.y - 0.005, s.foot_r * 1.2))
        b.add(nh.tube([tuple(top + Vector((0, 0, -d * 0.45))), tuple(elbow), tuple(wrist), tuple(foot)],
                      [r * 1.3, r * 1.1, r * s.shin, r * s.shin * 0.95], sides=14), c)
    for x, st in ((-w0 * 1.05, s.stride), (w0 * 1.05, -s.stride)):
        r = s.hind_r * thick
        top = L.hp + Vector((x * 0.8, 0.0, d * 0.15))
        knee = Vector((x * 1.04, L.hp.y - d * 0.35, L.hp.z - d * 0.95))
        foot = Vector((x * 1.02, L.hp.y + 0.03 + st, 0))
        hz = s.foot_r * 1.6 + (knee.z - s.foot_r) * (0.15 + 0.35 * s.hock)
        hock = Vector((foot.x, foot.y + s.hock * (knee.z * 0.35) + 0.01, hz))
        ft = Vector((hock.x, hock.y - 0.005, s.foot_r * 1.2))
        b.add(nh.tube([tuple(top + Vector((0, 0, -d * 0.5))), tuple(knee), tuple(hock), tuple(ft)],
                      [r * 1.3, r * 1.1, r * s.shin * 0.95, r * s.shin * 0.85], sides=14), c)


def toes(b, L, n_front=3, n_hind=3, spread=0.8):
    s, c = L.s, L.s.coat
    fr = s.foot_r
    for x, y, front in _feet(L):
        x *= 1.02
        n = n_front if front else n_hind
        for i in range(n):
            a = (i / max(1, n - 1) - 0.5) * 2 * spread if n > 1 else 0.0
            ctr = (x + math.sin(a) * fr * 0.85, y - math.cos(a) * fr * 0.85, fr * 0.32)
            b.add(nh.ellipsoid(ctr, (fr * 0.45, fr * 0.45, fr * 0.34)), c)


def brisket(b, L, drop=0.25, fwd=0.2, size=0.75):
    """A deep chest under the shoulders: lowers the chest floor by drop*depth."""
    s, c = L.s, L.s.coat
    d = s.depth
    ctr = L.sh + Vector((0, -d * fwd, -d * drop))
    b.add(nh.ellipsoid(tuple(ctr), (s.width * size, d * 1.0, d * size)), c)


def neck_fill(b, L, k=1.0):
    """Smooths the neck-base cap (a crease across the withers when the neck is carried low)."""
    s, c = L.s, L.s.coat
    r = s.neck_r * k
    ctr = L.neck0 + Vector((0, s.depth * 0.1, -r * 0.1))
    b.add(nh.ellipsoid(tuple(ctr), (r * 1.3, r * 1.5, r * 1.25)), c)
