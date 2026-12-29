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

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sabretooth as st  # noqa: E402
import machairodus_aphanistus as mach  # noqa: E402  (cat body helpers; importing applies none of its overrides)

# Continuous cat limbs and trunk (rounded elbow / stifle / hock, compact paws, no withers hump) and the finer
# head remesh with a smoother body, shared with machairodus_aphanistus.py (2026-12-28 rework).
mach.install_cat_body(st)
st.build = mach._build
from mathutils import Matrix  # noqa: E402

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
    """Cat face after Anton's head series (D) and the museum life models, jaguar for the soft parts:
    a flat forehead running in one straight slope to a broad nose at the very front of a tall,
    square muzzle; eyes forward-facing under a low brow and above a zygomatic cheek; two deep
    whisker pads with a long upper lip draping down over the sabre roots and the closed lower jaw;
    a small chin; rounded, upright ears set wide on the back corners of the skull."""
    s, h, m = L.s, L.h, L.s.muzzle
    c = s.coat
    nh = st.nh
    k = s.head
    b.add(nh.ellipsoid(h(0, 0.015, 0.0), (0.135, 0.15, 0.115), subdivisions=4), c)        # cranium
    b.add(nh.ellipsoid(h(0, 0.05, 0.035), (0.075, 0.11, 0.08)), c)                        # temporal muscles
    # straight forehead-to-nose bridge (one slope, no dome, no roman nose)
    b.add(nh.tube([h(0, -0.04, 0.08), h(0, -0.16, 0.035), h(0, -0.27 - m, -0.03)], [0.085, 0.06, 0.046],
                  sides=14, scale_xy=(1.2, 0.8)), c)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(sx * 0.066, -0.115, 0.05), (0.048, 0.034, 0.02),
                           rotation=Matrix.Rotation(sx * 0.25, 3, "Y")), c)                 # brow over the eye
        b.add(nh.ellipsoid(h(sx * 0.118, -0.045, -0.06), (0.075, 0.085, 0.055)), c)          # wide zygomatic cheek
        b.add(nh.ellipsoid(h(sx * 0.044, -0.235 - m * 0.5, -0.105), (0.049, 0.054, 0.07)), c)   # whisker pad
        b.add(nh.ellipsoid(h(sx * 0.062, -0.165, -0.125), (0.04, 0.07, 0.05)), c)           # upper lip flange
    b.add(nh.ellipsoid(h(0, -0.19, -0.06), (0.08, 0.10, 0.07)), c)                           # broad muzzle body
    b.add(nh.tube([h(0, -0.02, -0.11), h(0, -0.18 - m, -0.17)], [0.065, 0.038], sides=12), c)  # lower jaw
    b.add(nh.ellipsoid(h(0, -0.18 - m, -0.182), (0.036, 0.03, 0.034)), c)                    # small chin flange
    for sx in (-1, 1):
        rot = Matrix.Rotation(sx * 0.55, 3, "Z") @ Matrix.Rotation(sx * 0.3, 3, "Y")
        b.add(nh.ellipsoid(h(sx * 0.098, 0.045, 0.115), (0.048 * k, 0.026 * k, 0.06 * k), rotation=rot,
                           deform=lambda v: 1.0 - 0.15 * max(0.0, v.z)), c)                  # rounded upright ear


st.head = _head


def _find_eyes(L, surf):
    """Eyes forward-facing (orbits ~20 deg off the midline, as in big cats), just under the brow and in
    front of the zygomatic arch: found by a ray from in front along the orbit axis."""
    eyes, normals = [], []
    for sx in (-1, 1):
        look = st.Vector((sx * 0.36, -0.93, 0.04)).normalized()
        c = st.Vector(L.h(sx * 0.066, -0.12, 0.026))
        p, n = surf.hit(c + look * 0.3, -look)
        eyes.append(p)
        normals.append(look)
    return eyes, normals


st.find_eyes = _find_eyes


def _details(mb, L, surf, eyes, normals):
    """Builder details with the eyes set into the head (no bead eyes) and a broad triangular nose
    leather at the front of the muzzle."""
    s, h, m = L.s, L.h, L.s.muzzle
    k = s.head
    nh = st.nh
    for i, sx in enumerate((-1, 1)):
        e = eyes[i]
        look = normals[i]
        mb.add(nh.ellipsoid(tuple(e - look * 0.021 * k), (0.032 * k, 0.032 * k, 0.02 * k), subdivisions=3), st.EYE)
        mb.add(nh.ellipsoid(tuple(e + look * 0.0095 * k), (0.0105 * k, 0.004 * k, 0.0125 * k), subdivisions=2,
                            rotation=look.to_track_quat("-Y", "Z").to_matrix()), st.PUPIL)
        for j in range(4):
            a = math.radians(-16 + j * 10)
            start, n = surf.hit(h(sx * 0.07, -0.12 - m, -0.085 + j * 0.011), (0, -1, 0))
            end = start + st.Vector((sx * math.cos(a) * 0.17, 0.06, math.sin(a) * 0.05)) * k
            mb.add(nh.tube([tuple(start - n * 0.004), tuple(end)], [0.0025, 0.0], sides=3), st.WHISKER)
        st.sabre(mb, L, sx, s.sabre, s.sabre_depth, s.sabre_flat)
        lc, _n = surf.hit(h(sx * 0.03, -0.10 - m, -0.15), (0, -1, 0.0))
        mb.add(nh.tube([tuple(lc + st.Vector((0, 0.006, -0.004))), tuple(lc + st.Vector((0, 0.0, 0.022 * k)))],
                       [0.007 * k, 0.0], sides=6), st.TOOTH, alpha=nh.IVORY_ALPHA)
    # nose leather: a broad, downward-pointing triangle on the front-top of the muzzle
    o = st.Vector(h(0, -0.50, 0.0))
    p, n = surf.hit(o, st.Vector(h(0, -0.26 - m, -0.045)) - o)
    mb.add(nh.ellipsoid(tuple(p + n * -0.007), (0.046 * k, 0.02 * k, 0.03 * k), subdivisions=3,
                        deform=lambda v: 1.0 - 0.45 * max(0.0, -v.z) * (abs(v.x) + 0.3)), st.NOSE)
    claw = nh.contrast(st.CLAW, s.coat)
    for tip, d in s._claws:
        base = tip - d * 0.01
        mb.add(nh.tube([base, tip + d * 0.012 + st.Vector((0, 0, -0.016))], [0.007, 0.0], sides=6), claw,
               alpha=nh.HORN_ALPHA)


st.details = _details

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


# the cat_torso from machairodus_aphanistus already gives one continuous trunk; the extra barrel tube above
# left flat-capped ridges once the body is smoothed, so the plain cat torso is used
st.torso = mach.cat_torso
mach.BODY_SMOOTH = 1.6   # a heavier, more muscular cat than Machairodus: smooth less
st.Painter = mach._Painter   # face paint: thin lip seam (not a dark band reading as an open mouth), eye rings, pale pads/chin


if __name__ == "__main__":
    st.main(SPEC, ground=(0.48, 0.47, 0.30))
