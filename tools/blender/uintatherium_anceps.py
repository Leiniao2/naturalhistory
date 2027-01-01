"""
Procedural Uintatherium anceps (North America, middle Eocene, ~46-40 Ma) for map colonies.

A rhino-sized dinoceratan about 3.3-4 m long and 1.5 m at the shoulder with
heavy, columnar legs on broad padded feet. Its long, low skull carries three pairs
of blunt, skin-covered bony knobs (on the nose tip, above the eyes and at the back
of the skull), and the males have long, sabre-like upper canines sheathed by flanges
of the lower jaw. Skin: grey-brown, nearly hairless (unknown).

Built with build_bronto() from embolotherium_andrewsi.py (ceratotherium_simum.build_rhino:
one lofted barrel body, pillar legs, skin folds, a lofted head with a sculpted face) plus the
knob pairs, canines and jaw flanges fused into the head (parts). Replaces the old nh_pal_quad
version (balls-and-tubes body, thin spike horns). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/uintatherium_anceps.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/UintatheriumAnceps.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_rhino as r  # noqa: E402
import embolotherium_andrewsi as emb  # noqa: E402

COAT = (0.46, 0.41, 0.36)
KNOB = (0.42, 0.37, 0.32)       # skin-covered bony knobs: the same hide as the head, a little darker
IVORY = (0.86, 0.82, 0.70)

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged
                              # (build_bronto() passes this through cs.build_rhino's own REST
                              # mechanism unchanged; nothing here needed to change for it)

RHINO = r.Rhino(
    name="UintatheriumAncepsRest" if REST else "UintatheriumAnceps",
    rest=REST,
    # (y, belly z, back z, half-width). Shoulder ~1.5 m on a 3.3-4 m body (Wikipedia; Marsh 1886
    # skeletal; Yale, Smithsonian and Japanese mounts): a broad, deep barrel, the back nearly level
    # with the withers a little higher, long straight columnar legs (belly ~0.38-0.42 of height)
    body=[(0.92, 0.80, 0.90, 0.06), (0.86, 0.62, 1.08, 0.27), (0.70, 0.54, 1.15, 0.38),
          (0.40, 0.50, 1.15, 0.45), (0.05, 0.49, 1.17, 0.47), (-0.25, 0.51, 1.21, 0.45),
          (-0.45, 0.55, 1.25, 0.40), (-0.62, 0.60, 1.22, 0.34), (-0.78, 0.64, 1.13, 0.28),
          (-0.92, 0.66, 1.02, 0.24), (-1.02, 0.66, 0.95, 0.21)],
    low_full=0.45,
    # long, low, flat-topped skull carried nearly level (skull 69-91 cm, ~0.2 of the length)
    head0=(0, -1.0, 0.92), head_pitch=24, head_len=0.56,
    # (t, half-width, top, bottom): broad back of the skull between the parietal knobs, heavy cheek
    # arches, a long flat face, the nasal shelf overhanging a broad upper lip
    head=[(-0.05, 0.15, 0.12, 0.12), (0.05, 0.175, 0.13, 0.15), (0.25, 0.185, 0.105, 0.17), (0.45, 0.16, 0.085, 0.155),
          (0.62, 0.13, 0.08, 0.14), (0.78, 0.11, 0.075, 0.115), (0.93, 0.10, 0.07, 0.095), (1.0, 0.085, 0.045, 0.06)],
    lip="square", ears=(0.10, 0.045, 0.03), eye_t=0.42, eye_u=0.02, eye_r=0.014,
    leg_y=(-0.46, 0.64), leg_x=0.26, leg_r=(0.165, 0.11, 0.13), stride=0.08,
    horns=[],
    folds=[dict(a=(-0.30, 0.51), b=(-0.38, 1.20), w=0.05, depth=0.010, lip=0.5),
           dict(a=(0.42, 0.50), b=(0.50, 1.10), w=0.05, depth=0.010, lip=0.5),
           dict(a=(-0.86, 0.66), b=(-0.82, 1.08), w=0.04, depth=0.012)],
    tail_len=0.26,
    coat=COAT, dark=(0.33, 0.30, 0.27), pale=(0.58, 0.53, 0.47), countershade=0.40,
    muzzle=(0.42, 0.38, 0.35), fold_dark=0.28,
    voxel=0.009, max_tris=24000,
)

FACE = dict(
    BODY_TRIS=9000, HEAD_TRIS=6000, K=0.9,
    EYE=dict(t=0.42, u=0.03, r=0.015),      # small eyes behind the maxillary knobs
    NOSTRIL=dict(t=0.95, u=-0.01),          # under the overhanging nasal shelf
    MOUTH_U=-0.04,
    HORN_RIMS=(),
    HEAD_W=[(-0.05, 0.13, 0.14), (0.05, 0.155, 0.165), (0.22, 0.165, 0.19), (0.40, 0.145, 0.17),
            (0.55, 0.12, 0.145), (0.68, 0.105, 0.13), (0.80, 0.10, 0.115), (0.90, 0.095, 0.11),
            (0.96, 0.09, 0.10), (1.0, 0.075, 0.085)],
    square=2.0,
    ear_shape=(0.6, 1.0),
)

# The three knob pairs (Marsh 1886; Yale and Smithsonian skulls; Horsfall's restoration): skin-
# covered bony protuberances. (t, side, height above the axis, direction (out, back, up), length,
# root radius, tip radius) in model units on the head frame.
KNOBS = [
    (0.08, 0.13, 0.10, (0.55, 0.35, 1.0), 0.12, 0.068, 0.060),   # parietal: the largest, leaning out and back, club tips
    (0.56, 0.085, 0.07, (0.30, -0.05, 1.0), 0.085, 0.050, 0.042),  # maxillary: in front of the eyes, above the canines
    (0.93, 0.045, 0.05, (0.35, -0.55, 0.75), 0.04, 0.030, 0.026),  # nasal: small, at the snout tip, pointing forward
]


def parts(b, R, H):
    """The knob pairs with blunt, slightly swollen tips; the raised rims linking them along the
    sides of the flat skull roof; the male's sabre canines and the lower-jaw flanges guarding them."""
    up = H.U
    for sx in (-1, 1):
        prev = None
        for t, s, u, (ox, oy, oz), ln, r0, r1 in KNOBS:
            root = H.at(t, sx * s, u - r0 * 0.6)
            d = (Vector((sx * ox, oy, 0)) + up * oz).normalized()
            tip = root + d * ln
            b.add(nh.tube([tuple(root), tuple(root + d * ln * 0.55), tuple(tip)], [r0, r0 * 0.86, r1], sides=16), KNOB)
            b.add(nh.ellipsoid(tuple(tip), (r1 * 1.15, r1 * 1.15, r1 * 0.85)), KNOB)    # blunt, swollen tip
            if prev is not None:   # the rim along the skull roof between the knob roots
                b.add(nh.tube([tuple(prev), tuple(root)], [0.028, 0.024], sides=10), COAT)
            prev = root
        # canine: a long, flattened sabre from the upper jaw, down and a little back, its tip just
        # below the lower jaw flange
        c0 = H.at(0.74, sx * 0.07, -0.07)
        c1 = c0 - up * 0.10 + H.F * (-0.015)
        c2 = c0 - up * 0.19 + H.F * (-0.05)
        b.add(nh.tube([tuple(c0), tuple(c1), tuple(c2)], [0.032, 0.026, 0.010], sides=12, scale_xy=(0.6, 1.0)), IVORY)
        # lower-jaw flange: a plate of the mandible beside the canine, mostly hidden in the lips
        b.add(nh.ellipsoid(tuple(H.at(0.70, sx * 0.055, -0.12)), (0.03, 0.06, 0.04)), COAT)


def build():
    return emb.build_bronto(RHINO, FACE, None, parts)


if __name__ == "__main__":
    nh.run(build, RHINO.name, ground=(0.50, 0.47, 0.32), views=((35, 20), (-90, 5), (0, 10)))
