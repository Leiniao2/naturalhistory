"""
Procedural Josephoartigasia monesi (Pliocene to earliest Pleistocene of Uruguay)
for map colonies: the largest rodent ever found, about 3 m long and perhaps
480-1,000 kg, a giant relative of the living pacarana.

A bull-sized rodent built like a giant pacarana / capybara (dossier:
tools/dossiers/animals/josephoartigasia_monesi.md): an egg-shaped barrel whose
back arches up to its highest over the loins, plantigrade clawed feet, a short
thick neck carrying the head low, a long, deep, blunt head (deepest at the
masseter, nostrils high on a rounded muzzle, small eyes high on the side, small
round ears), only the tips of the orange chisel incisors showing below the lip,
and a medium furry tail. Dark brown coat with pacarana-like rows of pale dashes
(inferred). Built with nh_neo_quad.py plus rodent_extra() for the head and loins.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/josephoartigasia_monesi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/JosephoartigasiaMonesi.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

PALE = (0.80, 0.74, 0.62)


def pacarana_spots(co, n, c, s):
    """Pacarana-style rows of small pale spots and short dashes along the back and upper flanks
    (inferred from the living relative Dinomys branickii and the Tamura restoration): four rows a
    side, fading toward the belly, the shoulders and the head."""
    L = q.Layout(s)
    if co.y < L.ys - 0.08 or co.y > L.yh + 0.25:
        return c
    zc = L.axis_z(co.y)
    phi = math.atan2(co.z - zc, abs(co.x) + 1e-4)   # 0 = mid-flank, pi/2 = spine
    gz = s.girth[1]
    k = 0.0
    for row, a0 in enumerate((1.30, 0.88, 0.45)):
        step = 0.12 + 0.012 * row
        off = 0.5 * step * (row % 2) + (0.02 if co.x > 0 else 0.0)
        cell = round((co.y - off) / step)
        jit = 0.25 * step * math.sin(cell * 12.9898 + row * 4.1)
        dy = (co.y - off - cell * step - jit) / (0.07 + 0.04 * (cell % 2))   # some dashes longer
        dv = (phi - a0) * gz * 1.4 / 0.032
        k = max(k, 1.0 - nh.smoothstep(0.35, 1.0, math.sqrt(dy * dy + dv * dv)))
    fade = nh.smoothstep(L.ys - 0.08, L.ys + 0.12, co.y) * (1 - nh.smoothstep(L.yh + 0.10, L.yh + 0.25, co.y))
    return nh.lerp(c, PALE, 0.7 * k * fade)


def rodent_extra(b, L):
    """Rodent head and loins: a deep masseter / cheek mass behind the mouth, a blunt, rounded
    square muzzle (nostrils high at the front), a heavy lower jaw, and a rounded rump so the back
    rises to its highest over the hips."""
    s = L.s
    c = s.coat
    HL = s.head_len
    hr, sr = s.head_r, s.snout_r
    for sx in (-1, 1):   # masseter: the deepest part of the head is the cheek, below and in front of the eye
        b.add(nh.ellipsoid(L.h(0.45, sx * hr[0] / HL * 0.55, -hr[1] / HL * 0.45),
                           (hr[0] * 0.50, HL * 0.30, hr[1] * 0.62)), c)
    b.add(nh.ellipsoid(L.h(0.58, 0, -hr[1] / HL * 0.62), (hr[0] * 0.75, HL * 0.30, hr[1] * 0.45)), c)   # jaw / chin
    b.add(nh.ellipsoid(L.h(0.64, 0, -0.03), (hr[0] * 0.88, HL * 0.28, hr[1] * 0.88)), c)   # fill the mid-snout: no waist
    b.add(nh.ellipsoid(L.h(0.84, 0, -0.01), (sr[0] * 0.95, HL * 0.22, sr[1] * 0.92)), c)                # blunt muzzle
    b.add(nh.ellipsoid(L.h(0.98, 0, 0.06), (sr[0] * 0.80, HL * 0.06, sr[1] * 0.55)), s.skin or c)       # nose pad, high
    gy, gz = s.girth
    # a thick neck that does not rise above the back: the bulk sits low, as throat and dewlap
    m = (L.neck0 + L.head0) * 0.5
    b.add(nh.ellipsoid((0, m.y, m.z - 0.06), (gy * 0.80, s.neck_len * 0.9, gz * 0.75)), c)
    # withers: fill the dip between the shoulders and the neck so the back line runs smoothly down into the head
    b.add(nh.ellipsoid((0, L.ys - gy * 0.15, L.zf + gz * 0.40), (gy * 0.85, s.length * 0.28, gz * 0.70)), c)
    # loins and rump: one long arch peaking just in front of the hips, sloping down to the tail
    b.add(nh.ellipsoid((0, L.yh - s.length * 0.22, L.zh + gz * 0.40), (gy * 0.92, s.length * 0.48, gz * 0.85)), c)
    b.add(nh.ellipsoid((0, L.yh + gy * 0.25, L.zh + gz * 0.05), (gy * 0.88, gy * 0.75, gz * 0.95)), c)  # rounded haunch
    b.add(nh.ellipsoid((0, 0.05, L.axis_z(0.05) - gz * 0.10), (gy * 1.08, s.length * 0.42, gz * 0.95)), c)  # barrel


def nostrils(mb, L, surf):
    s = L.s
    for sx in (-1, 1):
        p, n = surf.hit(L.h(0.80, sx * 0.05, 0.10), L.F)
        mb.add(nh.ellipsoid(tuple(p - n * 0.004), (0.012, 0.010, 0.006)), (0.08, 0.06, 0.05))


SPEC = q.Spec(
    name="JosephoartigasiaMonesi",
    leg_f=0.29, leg_h=0.37, length=0.90, girth=(0.30, 0.33), belly=1.05,
    hump=0.0, hump_y=0.22,
    leg_r=(0.068, 0.082), leg_taper=0.72, foot="plantigrade", foot_r=1.1, stride=0.09,
    neck_len=0.17, neck_angle=-20, neck_r=(0.19, 0.18),
    head_len=0.52, head_r=(0.175, 0.18), snout_r=(0.135, 0.14), head_pitch=8, jaw=1.25, cranium=1.0,
    eye_t=0.40, eye_u=0.62, eye_r=0.022,
    ears="round", ear_size=0.065,
    tail_len=0.42, tail_r=0.062, tail_droop=0.45,
    tusks=[dict(t=1.0, s=sx * 0.026, u=-0.19, dir=(0, -0.45, -1), len=0.085, r=0.022, tip=0.017, bend=(0, 0.25, 0),
                flat=0.55, color=(0.82, 0.42, 0.12), tip_color=(0.90, 0.58, 0.24)) for sx in (-1, 1)],
    coat=(0.36, 0.27, 0.19), dark=(0.20, 0.15, 0.11), pale=(0.58, 0.49, 0.38), skin=(0.24, 0.19, 0.16),
    countershade=0.5, pattern=pacarana_spots, shag=0.008, voxel=0.02, max_tris=7200,
    extra=rodent_extra, extra_details=nostrils,
)

if __name__ == "__main__":
    q.main(SPEC)
