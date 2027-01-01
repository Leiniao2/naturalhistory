"""
Helpers for heavy, graviportal nh_pal_quad species (brontotheres, Uintatherium, Arsinoitherium):
species scripts call these from their `extra(b, L)` hook. nh_pal_quad itself is unchanged.

pillar_legs(): smooth fill tubes from the shoulder / haunch mass to the wrist / hock, so the
upper arm and thigh run into the lower leg as one column (no groove at the elbow / knee),
the fix first made in paraceratherium_transouralicum.py.
toes(): blunt hoofed toes around the front of each pad foot.
brisket(): a deep chest / brisket under the shoulders so the trunk is not shallow.

--rest (L.s.rest, set by nh_pal_quad.rest_spec()/build() before extra() is called): pillar_legs()
and toes() stand in for nh_pal_quad's own leg()/foot placement (species that call them skip the
generic standing-pose geometry), so they need their own REST-folded geometry to match
nh_pal_quad.leg_rest() - otherwise a species that both opts into rest AND calls these would get
the lowered/folded body from the generic builder but a standing-pose pillar leg glued onto it.
Both functions branch on L.s.rest (already carrying the flag through, since rest_spec() only
overrides shoulder/hip); the non-rest branch is untouched, so every current caller's default
(non-rest) output is byte-identical to before this change - only a species that sets Spec.rest =
True sees the new branch at all. neck_fill() needs no REST branch: it is built purely from
L.neck0 / s.depth, which already reads the lowered rest_spec() automatically and never reaches
far enough down to matter. brisket() does need one: its chest blob drops by a fixed multiple of
Spec.depth below the shoulder, sized for the standing pose's much taller clearance; once
rest_spec() has lowered the shoulder to just clear the folded legs, that same fixed drop can
punch the blob's underside through the ground, which (ground_to_zero shifting the whole model up
to the new, lower, wrong "floor") leaves the real feet floating. brisket() now clamps its own
underside with floor_z() below; a species' own torso-fill shells sized the same way (a "barrel"
ellipsoid spanning Layout.sh/Layout.hp, common in extra() hooks across this module's users)
should wrap their z placement with floor_z() too - see coryphodon_eocaenus.py / daeodon_shoshonensis.py
for the pattern.
"""

import math

import nh_model as nh
from mathutils import Vector


def _feet(L):
    s = L.s
    w = s.width * 0.78
    return [(-w, L.sh.y - 0.02 - s.stride, True), (w, L.sh.y - 0.02 + s.stride, True),
            (-w * 1.05, L.hp.y + 0.03 + s.stride, False), (w * 1.05, L.hp.y + 0.03 - s.stride, False)]


def _feet_rest(L):
    """Foot positions matching _pillar_legs_rest()'s folded-forward feet (same reach fractions as
    nh_pal_quad.leg_rest())."""
    s = L.s
    d = s.depth
    w0 = s.width * 0.78
    return [(-w0, L.sh.y - d * 0.15 - s.length * 0.22, True), (w0, L.sh.y - d * 0.15 - s.length * 0.22, True),
            (-w0 * 1.05, L.hp.y - s.length * 0.32, False), (w0 * 1.05, L.hp.y - s.length * 0.32, False)]


def pillar_legs(b, L, thick=1.0):
    s, c = L.s, L.s.coat
    if s.rest:
        _pillar_legs_rest(b, L, thick)
        return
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


def _pillar_legs_rest(b, L, thick):
    """REST: folded forward, sphinx-style, matching nh_pal_quad.leg_rest()'s reach/joint geometry
    but as one continuous filled pillar tube from the shoulder / haunch mass to the foot (no groove
    at the elbow / knee), the same idea as pillar_legs()'s standing case."""
    s, c = L.s, L.s.coat
    d = s.depth
    w0 = s.width * 0.78
    for x in (-w0, w0):
        r = s.fore_r * thick
        top = L.sh + Vector((x * 0.75, -d * 0.15, d * 0.1))
        reach = s.length * 0.22
        elbow = top + Vector((0, -reach * 0.4, -d * 0.35))
        foot = Vector((x, top.y - reach, 0.0))
        mid = elbow.lerp(foot, 0.5) + Vector((0, 0, r * 0.3))
        b.add(nh.tube([tuple(top + Vector((0, 0, -d * 0.1))), tuple(elbow), tuple(mid), tuple(foot)],
                      [r * 1.3, r * 1.1, r * s.shin, r * s.shin * 0.95], sides=14), c)
    for x in (-w0 * 1.05, w0 * 1.05):
        r = s.hind_r * thick
        top = L.hp + Vector((x * 0.8, 0.0, d * 0.15))
        reach = s.length * 0.32
        knee = top + Vector((0, -reach * 0.4, -d * 0.55))
        foot = Vector((x, top.y - reach, 0.0))
        mid = knee.lerp(foot, 0.5) + Vector((0, 0, r * 0.25))
        b.add(nh.tube([tuple(top + Vector((0, 0, -d * 0.15))), tuple(knee), tuple(mid), tuple(foot)],
                      [r * 1.3, r * 1.1, r * s.shin * 0.95, r * s.shin * 0.85], sides=14), c)


def toes(b, L, n_front=3, n_hind=3, spread=0.8):
    s, c = L.s, L.s.coat
    fr = s.foot_r
    feet = _feet_rest(L) if s.rest else _feet(L)
    for x, y, front in feet:
        x *= 1.02
        n = n_front if front else n_hind
        for i in range(n):
            a = (i / max(1, n - 1) - 0.5) * 2 * spread if n > 1 else 0.0
            ctr = (x + math.sin(a) * fr * 0.85, y - math.cos(a) * fr * 0.85, fr * 0.32)
            b.add(nh.ellipsoid(ctr, (fr * 0.45, fr * 0.45, fr * 0.34)), c)


def floor_z(cz, rz, L, floor=None):
    """REST: lifts an ellipsoid's centre z (cz) so its underside (cz - rz, z-radius rz) clears the
    ground by `floor` (default 0.3 * foot_r) once the body has settled low on folded legs; returns
    (cz, rz) unchanged when not resting. A torso-fill shell sized in units of Spec.depth (which
    rest_spec() never shrinks, unlike shoulder/hip) can otherwise punch through the floor once the
    body is this low - ground_to_zero then shifts the whole model up to that wrong low point,
    leaving the real feet floating."""
    s = L.s
    if not s.rest:
        return cz, rz
    floor = s.foot_r * 0.3 if floor is None else floor
    bottom = cz - rz
    if bottom < floor:
        cz += floor - bottom
    return cz, rz


def brisket(b, L, drop=0.25, fwd=0.2, size=0.75):
    """A deep chest under the shoulders: lowers the chest floor by drop*depth (REST: clamped by
    floor_z() so it doesn't punch through the ground on the lowered body)."""
    s, c = L.s, L.s.coat
    d = s.depth
    cz, rz = floor_z(L.sh.z - d * drop, d * size, L)
    ctr = (L.sh.x, L.sh.y - d * fwd, cz)
    b.add(nh.ellipsoid(ctr, (s.width * size, d * 1.0, rz)), c)


def neck_fill(b, L, k=1.0):
    """Smooths the neck-base cap (a crease across the withers when the neck is carried low)."""
    s, c = L.s, L.s.coat
    r = s.neck_r * k
    ctr = L.neck0 + Vector((0, s.depth * 0.1, -r * 0.1))
    b.add(nh.ellipsoid(tuple(ctr), (r * 1.3, r * 1.5, r * 1.25)), c)
