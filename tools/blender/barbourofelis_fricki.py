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

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sabretooth as st  # noqa: E402

SPEC = st.Spec(
    name="BarbourofelisFricki",
    # Anton 2015 / Uchytel: nose-rump ~2.0x shoulder height, belly clearance ~0.43 of
    # shoulder height, back nearly level, head ~0.24 of nose-rump, thick raised neck
    withers=0.90, croup=0.83, length=1.13, girth=0.97,
    fore=1.20, hind=1.04, paw=1.05, neck=1.05, head=1.08, head_z=-0.03, muzzle=-0.01,
    # broad, laterally flattened blades (UF24447: root depth ~1/7 of the exposed length)
    sabre=0.30, sabre_depth=0.040, sabre_flat=0.30,
    # "diminutive" tail (FLMNH), ~0.15 of nose-rump, hanging
    tail=((0, 0.0, 0.0), (0, 0.09, -0.05), (0, 0.17, -0.12), (0, 0.22, -0.20)),
    tail_r=(0.055, 0.046, 0.038, 0.030),
    coat=(0.56, 0.42, 0.27), coat_dark=(0.38, 0.27, 0.16), pale=(0.82, 0.74, 0.60),
    spots=0.0, tail_tip=0.3,
)

def head(b, L):
    """Adapted from nh_sabretooth.head for B. fricki (Naples & Martin 2000 clay restoration,
    Anton 2015): a broader, blockier skull with a wide muzzle, ears set low and lateral, and
    the huge mandibular flange - a deep, fur-covered chin pad on each side reaching about two
    thirds of the way down the closed sabres."""
    nh, h, m, c = st.nh, L.h, L.s.muzzle, L.s.coat
    b.add(nh.ellipsoid(h(0, 0, 0), (0.165, 0.155, 0.14), subdivisions=4), c)          # cranium
    b.add(nh.ellipsoid(h(0, 0.05, 0.05), (0.09, 0.11, 0.10)), c)                      # temporal muscles
    b.add(nh.tube([h(-0.09, -0.115, 0.045), h(0, -0.14, 0.06), h(0.09, -0.115, 0.045)], [0.03, 0.034, 0.03],
                  sides=10), c)                                                       # brow
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(sx * 0.125, -0.06, -0.05), (0.08, 0.09, 0.065)), c)     # wide cheekbones
        b.add(nh.ellipsoid(h(sx * 0.056, -0.205 - m, -0.09), (0.058, 0.052, 0.064)), c)  # tall upper lip
    b.add(nh.tube([h(0, -0.09, 0.06), h(0, -0.19 - m * 0.6, 0.02), h(0, -0.25 - m, -0.03)], [0.07, 0.066, 0.054],
                  sides=12, scale_xy=(1.45, 0.8)), c)                                 # short, very broad muzzle
    b.add(nh.tube([h(0, -0.03, -0.11), h(0, -0.20 - m, -0.145)], [0.085, 0.055], sides=12), c)  # mandible
    b.add(nh.tube([h(0, -0.06, -0.13), h(0, -0.17 - m, -0.17)], [0.075, 0.06], sides=12), c)    # deep jaw
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(sx * 0.038, -0.20 - m, -0.215), (0.038, 0.042, 0.075)), c)  # flange lobes
        b.add(nh.ellipsoid(h(sx * 0.14, 0.03, 0.065), (0.036, 0.03, 0.04)), c)          # low lateral ears
    b.add(nh.ellipsoid(h(0, -0.19 - m, -0.19), (0.052, 0.045, 0.06)), c)

st.head = head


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
