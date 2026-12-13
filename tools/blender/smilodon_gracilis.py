"""
Procedural Smilodon gracilis (the earliest and smallest Smilodon species, North
America, latest Pliocene to middle Pleistocene, roughly jaguar-sized at ~55-100 kg)
for map colonies.

The same machairodont plan as S. populator in a smaller, lighter build: high
shoulders over a sloping back, a thick neck, strong forelimbs, short hind legs
and a short bobbed tail, but slimmer limbs and trunk and smaller paws. The short,
broad face carries long, laterally flattened upper canines that reach below the
chin, slightly slenderer than in the bigger species. Built with nh_sabretooth.py.
Coat: plain tawny-brown with a darker back line and a pale belly, throat and
muzzle (the real coat pattern is unknown; a plain coat is the conservative
choice).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/smilodon_gracilis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SmilodonGracilis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sabretooth as st  # noqa: E402

SPEC = st.Spec(
    name="SmilodonGracilis",
    withers=0.89, croup=0.76, length=1.04, girth=1.04,
    fore=1.0, hind=0.92, paw=0.86, neck=0.86, head=0.90, head_z=0.07, muzzle=0.035,
    sabre=0.245, sabre_depth=0.026, sabre_flat=0.32,
    tail=((0, 0.0, 0.0), (0, 0.08, -0.06), (0, 0.13, -0.15), (0, 0.15, -0.23)), tail_r=(0.05, 0.042, 0.034, 0.03),
    coat=(0.64, 0.50, 0.33), coat_dark=(0.49, 0.37, 0.24), pale=(0.82, 0.75, 0.61),
    spots=0.0, tail_tip=0.3,
)

# Smilodon carried a small head on a long, thick, muscular neck (UCMP and LACM mounts; Anton head
# series): the head sits a neck-length ahead of the withers, not tucked against the chest.
# Species-only override of the shared layout (same pattern as machairodus_aphanistus.py).
NECK_FWD = 0.17

_BaseLayout = st.Layout


class Layout(_BaseLayout):
    @property
    def head_origin(self):
        return _BaseLayout.head_origin.fget(self) + st.Vector((0, -NECK_FWD, 0))


st.Layout = Layout


def _head(b, L):
    """The builder's machairodont head with a longer, taller face and flatter lip pads (Anton's
    restorations: a long upper lip sheathing the sabre roots, no puffed cheeks), and a lower,
    longer mandible ending in the chin flange."""
    s, h, m = L.s, L.h, L.s.muzzle
    c = s.coat
    nh = st.nh
    b.add(nh.ellipsoid(h(0, 0, 0), (0.14, 0.155, 0.13), subdivisions=4), c)          # cranium
    b.add(nh.ellipsoid(h(0, 0.05, 0.05), (0.08, 0.11, 0.095)), c)                     # temporal muscles / crest
    b.add(nh.tube([h(-0.08, -0.115, 0.04), h(0, -0.14, 0.055), h(0.08, -0.115, 0.04)], [0.026, 0.03, 0.026],
                  sides=10), c)                                                       # brow
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(sx * 0.10, -0.06, -0.05), (0.065, 0.085, 0.055)), c)    # cheekbones
    b.add(nh.ellipsoid(h(0, -0.19 - m, -0.085), (0.075, 0.075, 0.055)), c)            # one long upper lip
    b.add(nh.tube([h(0, -0.09, 0.055), h(0, -0.19 - m * 0.6, 0.02), h(0, -0.255 - m, -0.035)],
                  [0.068, 0.062, 0.05], sides=12, scale_xy=(1.2, 0.9)), c)            # muzzle / tall face
    b.add(nh.tube([h(0, -0.03, -0.11), h(0, -0.20 - m, -0.15)], [0.07, 0.045], sides=12), c)   # mandible
    b.add(nh.ellipsoid(h(0, -0.21 - m, -0.17), (0.045, 0.035, 0.042)), c)             # chin flange
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(sx * 0.105, 0.035, 0.095), (0.04, 0.028, 0.036)), c)    # small low ears


st.head = _head

_base_torso = st.torso


def _torso(b, L):
    """Builder torso plus one continuous barrel through chest, loin and croup, so the trunk reads
    as one smooth egg-section body from above instead of three beads."""
    _base_torso(b, L)
    T, g = L.trunk, L.s.girth
    pts = [T(0, y, z) for y, z in ((-0.42, 0.60), (-0.20, 0.58), (0.05, 0.585), (0.28, 0.59), (0.46, 0.59))]
    b.add(st.nh.tube(pts, [0.20 * g, 0.225 * g, 0.205 * g, 0.20 * g, 0.18 * g], sides=16), L.s.coat)


st.torso = _torso

_base_fur = st.fur_displace


def _fur(co):
    return 0.6 * _base_fur(co)


st.fur_displace = _fur


if __name__ == "__main__":
    st.main(SPEC, ground=(0.48, 0.47, 0.30))
