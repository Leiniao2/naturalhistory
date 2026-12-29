"""
Procedural Barbourofelis fricki (Late Miocene of North America, a barbourofelid
"false sabre-tooth", about lion-sized) for map colonies.

The most extreme sabre-tooth plan of all: a short, very robust, low-slung body
with massively muscled forelimbs, short hind legs and a short tail, a short,
deep skull and the longest, most blade-like upper canines relative to skull
size of any cat-like predator, sheathed at rest by a deep bony flange on the
lower jaw. Coat a plain dark tawny-brown with a darker back line and pale belly
(the real coat is unknown). Built with nh_sabretooth.py.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/barbourofelis_fricki.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BarbourofelisFricki.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sabretooth as st  # noqa: E402

SPEC = st.Spec(
    name="BarbourofelisFricki",
    # Anton 2015 / Uchytel: nose-rump ~2.0x shoulder height, belly clearance ~0.43 of
    # shoulder height, back nearly level, head ~0.24 of nose-rump, thick raised neck
    withers=0.90, croup=0.83, length=1.13, girth=0.97,
    fore=1.20, hind=1.04, paw=1.05, neck=1.05, head=1.08, head_z=-0.03, muzzle=0.045,
    # broad, laterally flattened blades (UF24447: root depth ~1/7 of the exposed length)
    sabre=0.30, sabre_depth=0.040, sabre_flat=0.30,
    # "diminutive" tail (FLMNH), ~0.15 of nose-rump, hanging
    tail=((0, 0.0, 0.0), (0, 0.09, -0.05), (0, 0.17, -0.12), (0, 0.22, -0.20)),
    tail_r=(0.055, 0.046, 0.038, 0.030),
    coat=(0.56, 0.42, 0.27), coat_dark=(0.38, 0.27, 0.16), pale=(0.82, 0.74, 0.60),
    spots=0.0, tail_tip=0.3,
    max_tris=18300,   # keeps LOD0 under ~20k with the face details
)

def head(b, L):
    """Face rework (Naples & Martin 2000 clay head, front + lateral; Anton 2015 head
    painting and sketches; lioness for soft tissue): a broad, rounded skull with a long,
    straight nasal bridge ending in a big rhinarium; one broad muzzle block whose upper
    lips hang down over the sabre roots (no separate lip balls); modest zygomatic cheeks;
    big, rounded ears set low and lateral, turned out sideways; a broad, fur-covered chin
    flange the width of the muzzle with the blades lying against its sides."""
    nh, h, m, c = st.nh, L.h, L.s.muzzle, L.s.coat
    b.add(nh.ellipsoid(h(0, 0.02, 0), (0.15, 0.16, 0.13), subdivisions=4), c)          # cranium
    b.add(nh.ellipsoid(h(0, 0.07, 0.04), (0.09, 0.11, 0.10)), c)                       # temporal muscles
    b.add(nh.tube([h(-0.08, -0.10, 0.05), h(0, -0.11, 0.062), h(0.08, -0.10, 0.05)], [0.02, 0.022, 0.02],
                  sides=10), c)                                                        # low brow
    # forehead into a long, straight nasal bridge
    b.add(nh.tube([h(0, -0.02, 0.09), h(0, -0.14, 0.06), h(0, -0.265 - m, 0.01)], [0.075, 0.060, 0.044],
                  sides=20, scale_xy=(1.25, 0.95)), c)   # rounded bridge (was a 1.45 x 0.8 box)
    b.add(nh.ellipsoid(h(0, -0.18 - m, -0.04), (0.108, 0.115, 0.078), subdivisions=4), c)  # broad, rounded muzzle
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(sx * 0.12, -0.03, -0.05), (0.075, 0.10, 0.06)), c)       # zygomatic cheeks
        # upper lip: one long flap from the nose back to the mouth corner, hanging over the sabre
        # root (lion / Anton head), not a ball
        rot = Matrix.Rotation(math.radians(-sx * 8), 4, "Z")
        b.add(nh.ellipsoid(h(sx * 0.058, -0.165 - m, -0.082), (0.046, 0.115, 0.056), subdivisions=4, rotation=rot), c)
        b.add(nh.ellipsoid(h(sx * 0.040, -0.235 - m, -0.050), (0.040, 0.045, 0.048), subdivisions=3), c)  # whisker pad
    b.add(nh.tube([h(0, -0.03, -0.11), h(0, -0.19 - m, -0.14)], [0.085, 0.055], sides=12), c)   # mandible
    b.add(nh.tube([h(0, -0.06, -0.13), h(0, -0.17 - m, -0.17)], [0.075, 0.06], sides=12), c)    # deep jaw
    b.add(nh.ellipsoid(h(0, -0.19 - m, -0.185), (0.06, 0.045, 0.06)), c)                # broad chin flange
    for sx in (-1, 1):
        # flange lobes: flat, deep bony plates (skin-covered) -> a squared deep chin from the side,
        # not a round bag
        b.add(nh.ellipsoid(h(sx * 0.045, -0.175 - m, -0.205), (0.026, 0.078, 0.085), subdivisions=4), c)
        b.add(nh.ellipsoid(h(sx * 0.075, -0.12 - m, -0.12), (0.05, 0.08, 0.055)), c)   # jowl over the jaw
        # big rounded ears, low on the side of the skull, opening forward-outward
        rot = Matrix.Rotation(math.radians(sx * 40), 4, "Z") @ Matrix.Rotation(
            st.math.radians(sx * 55), 4, "Y")
        b.add(nh.ellipsoid(h(sx * 0.15, 0.06, 0.07), (0.06, 0.022, 0.066), rotation=rot), c)


def find_eyes(L, surf):
    """Small eyes, more laterally oriented than in cats (Naples & Martin 2000)."""
    eyes, normals = [], []
    for sx in (-1, 1):
        p, n = surf.hit(L.h(sx * 0.06, -0.03, 0.04), (sx * 0.55, -1, 0.0))
        eyes.append(p)
        normals.append(n)
    return eyes, normals


_base_details = st.details


def details(mb, L, surf, eyes, normals):
    """Builder details, then a bigger, lion-like rhinarium over the builder's small one."""
    _base_details(mb, L, surf, eyes, normals)
    k, m = L.s.head, L.s.muzzle
    p, n = surf.hit(L.h(0, -0.60, 0.10), st.Vector(L.h(0, -0.22 - m, -0.01)) - st.Vector(L.h(0, -0.60, 0.10)))
    mb.add(st.nh.ellipsoid(tuple(p + st.Vector((0, 0.008 * k, 0.0))), (0.046 * k, 0.018 * k, 0.03 * k),
                           subdivisions=3, deform=lambda v: 1.0 - 0.4 * max(0.0, -v.z)), st.NOSE)


st.head = head
st.find_eyes = find_eyes
st.details = details


def front_leg(b, L, x, stride):
    """The builder's foreleg with smoother, longer muscle masses (no ball at the elbow), a
    filled wrist and the bear-like heavy forearm of Barbourofelis (Anton 2015)."""
    nh, f, F, c = st.nh, L.s.fore, L.front, L.s.coat
    b.add(nh.ellipsoid(F(x * 0.92, -0.40, 0.64), (0.08 * f, 0.15, 0.18)), c)                 # scapula mass
    b.add(nh.ellipsoid(F(x * 1.04, -0.43, 0.47), (0.09 * f, 0.14 * f, 0.17 * f)), c)          # triceps, long
    b.add(nh.tube([F(x * 1.0, -0.45, 0.58), F(x * 1.06, -0.46, 0.48), F(x, -0.40, 0.31)],
                  [0.07 * f, 0.11 * f, 0.09 * f], sides=14), c)                                 # upper arm
    wrist = st.Vector(F(x, -0.44 + stride, 0.11))
    b.add(nh.tube([F(x, -0.40, 0.33), F(x, -0.42 + stride * 0.5, 0.22), tuple(wrist)],
                  [0.09 * f, 0.075 * f, 0.064 * f], sides=14), c)                             # forearm
    b.add(nh.ellipsoid(F(x * 1.02, -0.41 + stride * 0.3, 0.27), (0.075 * f, 0.09 * f, 0.13 * f)), c)
    b.add(nh.ellipsoid((wrist.x, wrist.y - 0.012, 0.095), (0.062 * f, 0.07 * f, 0.07)), c)  # wrist fill
    st.paw(b, L, st.Vector((wrist.x, wrist.y - 0.035, 0)), 0.098 * L.s.paw * (0.5 + 0.5 * f))


_base_torso = st.torso


def torso(b, L):
    """Builder trunk plus a mass filling the crease between the neck base and the withers."""
    _base_torso(b, L)
    g = L.s.girth
    b.add(st.nh.ellipsoid(L.trunk(0, -0.40, 0.69), (0.19 * g, 0.27, 0.14 * g)), L.s.coat)


st.front_leg = front_leg
st.torso = torso


if __name__ == "__main__":
    st.main(SPEC, ground=(0.48, 0.47, 0.30))
