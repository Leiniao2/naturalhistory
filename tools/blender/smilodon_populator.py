"""
Procedural Smilodon populator (Pleistocene South America, the largest sabre-toothed
cat, ~220-400 kg) for map colonies.

A massively built cat caught mid-stride: high, heavy shoulders over a sloping back
that falls to a lower croup, a deep chest, a thick muscular neck, very powerful
forelimbs with broad paws, comparatively short hind legs and a short bobbed tail.
The broad, short-faced head carries the long, laterally flattened upper canines
well below the chin, sheathed at the root by a tall upper lip. Built with
nh_sabretooth.py.
Coat: plain tawny-brown with a darker back line, pale belly, throat and muzzle,
and faint small spots on the flanks and legs. The coat pattern is unknown; the
faint spotting is a reconstruction choice.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/smilodon_populator.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SmilodonPopulator.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sabretooth as st  # noqa: E402
import machairodus_aphanistus as mach  # noqa: E402  (cat body helpers; importing applies none of its overrides)

# Continuous cat limbs and trunk (rounded elbow / stifle / hock, compact paws, no withers hump) and the finer
# head remesh with a smoother body, shared with machairodus_aphanistus.py (2026-12-28 rework).
mach.install_cat_body(st)
st.build = mach._build

SPEC = st.Spec(
    name="SmilodonPopulator",
    withers=0.98, croup=0.82, length=0.94, girth=1.10,
    fore=1.22, hind=1.06, paw=0.94, neck=1.08, head=1.10, head_z=0.06, muzzle=0.03,
    sabre=0.20, sabre_depth=0.032, sabre_flat=0.33,
    tail=((0, 0.0, 0.0), (0, 0.08, -0.06), (0, 0.13, -0.14), (0, 0.15, -0.21)), tail_r=(0.058, 0.048, 0.038, 0.032),
    coat=(0.60, 0.46, 0.30), coat_dark=(0.45, 0.33, 0.21), pale=(0.84, 0.77, 0.64),
    spot=(0.44, 0.32, 0.20), spots=0.35, tail_tip=0.3,
)

# S. populator carried its head on a long, thick, muscular neck (MLP/MACN mounts, Anton restorations): the head
# sits a neck-length ahead of the withers, not tucked against the chest. Species-only override of the shared
# layout (same pattern as smilodon_gracilis.py / machairodus_aphanistus.py).
NECK_FWD = 0.17

_BaseLayout = st.Layout


class Layout(_BaseLayout):
    @property
    def head_origin(self):
        return _BaseLayout.head_origin.fget(self) + st.Vector((0, -NECK_FWD, 0))


st.Layout = Layout


def _head(b, L):
    """Machairodont face (Anton restorations, NHM life model, Walking with Beasts S. populator head): broad flat
    forehead over wide-set forward eyes, a deep, broad muzzle with flat whisker pads and the nose at its upper
    front, one long upper lip sheathing the sabre roots, closed jaw (the masseter / jowl fills the mouth corner),
    a lower mandible ending in the chin flange, small low ears."""
    s, h, m = L.s, L.h, L.s.muzzle
    c = s.coat
    nh = st.nh
    b.add(nh.ellipsoid(h(0, 0, 0), (0.145, 0.155, 0.13), subdivisions=4), c)         # cranium
    b.add(nh.ellipsoid(h(0, 0.05, 0.05), (0.085, 0.11, 0.095)), c)                    # temporal muscles / crest
    b.add(nh.ellipsoid(h(0, -0.10, 0.045), (0.11, 0.07, 0.06)), c)                    # broad flat forehead
    b.add(nh.tube([h(-0.10, -0.11, 0.035), h(0, -0.135, 0.05), h(0.10, -0.11, 0.035)], [0.026, 0.03, 0.026],
                  sides=10), c)                                                       # brow over the eyes
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(sx * 0.10, -0.05, -0.04), (0.06, 0.08, 0.05)), c)       # zygomatic arch
        b.add(nh.ellipsoid(h(sx * 0.075, -0.07, -0.115), (0.055, 0.085, 0.055)), c)  # masseter / jowl, closes the mouth
        b.add(nh.ellipsoid(h(sx * 0.042, -0.215 - m, -0.07), (0.045, 0.05, 0.05)), c)  # flat whisker pad
        b.add(nh.ellipsoid(h(sx * 0.07, -0.14, -0.07), (0.06, 0.08, 0.065)), c)     # cheek under the eye
    b.add(nh.ellipsoid(h(0, -0.19 - m, -0.09), (0.08, 0.075, 0.058)), c)              # one long upper lip
    b.add(nh.tube([h(0, -0.09, 0.05), h(0, -0.19 - m * 0.6, 0.02), h(0, -0.25 - m, -0.025)],
                  [0.072, 0.066, 0.055], sides=14, scale_xy=(1.35, 0.9)), c)          # broad deep muzzle
    b.add(nh.tube([h(0, -0.03, -0.11), h(0, -0.20 - m, -0.15)], [0.072, 0.048], sides=12), c)  # mandible
    b.add(nh.ellipsoid(h(0, -0.21 - m, -0.17), (0.047, 0.036, 0.043)), c)             # chin flange
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(sx * 0.105, 0.035, 0.095), (0.04, 0.028, 0.036)), c)    # small low ears


def _find_eyes(L, surf):
    """Eyes wide-set and forward-facing under the brow (builder default sits them close to the nose bridge)."""
    eyes, normals = [], []
    for sx in (-1, 1):
        p, n = surf.hit(L.h(sx * 0.085, -0.02, 0.02), (sx * 0.25, -1, 0))
        eyes.append(p)
        normals.append(n)
    return eyes, normals


st.find_eyes = _find_eyes


st.head = _head

_base_torso = st.torso


def _torso(b, L):
    """Builder torso plus one continuous barrel from the high withers down to the croup, so the trunk reads
    as one smooth egg-section body from above instead of three beads."""
    _base_torso(b, L)
    T, g = L.trunk, L.s.girth
    pts = [T(0, y, z) for y, z in ((-0.42, 0.60), (-0.20, 0.58), (0.05, 0.585), (0.28, 0.59), (0.46, 0.59))]
    b.add(st.nh.tube(pts, [0.21 * g, 0.235 * g, 0.21 * g, 0.20 * g, 0.18 * g], sides=16), L.s.coat)


st.torso = _torso

_base_fur = st.fur_displace


def _fur(co):
    return 0.6 * _base_fur(co)


st.fur_displace = _fur


def _face_closeups():
    """With --render, also write head-only front and side close-ups (<out>_face_front/_face_side.png)."""
    from pathlib import Path
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render" not in argv:
        return
    out = Path(argv[argv.index("--render") + 1])
    target = st.Layout(SPEC).h(0, -0.10, -0.08)
    for tag, az, el in (("front", 0, 4), ("side", -90, 2)):
        st.closeup(out.with_name(out.stem + f"_face_{tag}.png"), target, 1.05 * SPEC.head, az, el)


# the cat_torso from machairodus_aphanistus already gives one continuous trunk; the extra barrel tube above
# left flat-capped ridges once the body is smoothed, so the plain cat torso is used
st.torso = mach.cat_torso
mach.BODY_SMOOTH = 1.6   # a heavier, more muscular cat than Machairodus: smooth less
st.Painter = mach._Painter   # face paint: thin lip seam (not a dark band reading as an open mouth), eye rings, pale pads/chin


if __name__ == "__main__":
    st.main(SPEC, ground=(0.50, 0.47, 0.30))
    _face_closeups()
