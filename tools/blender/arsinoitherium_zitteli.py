"""
Procedural Arsinoitherium zitteli (North and East Africa, late Eocene to early Oligocene, ~36-30 Ma) for map colonies.

A rhino-like embrithopod about 3 m long and 1.75 m at the shoulder, related
to elephants and hyraxes. Two enormous, hollow conical horns rose side by side
from the top of its nose, with a small pair of knobs behind them. Columnar legs
on short, splayed feet suited soft ground in coastal swamp forests. Skin: dark
grey-brown (unknown).

Built with build_bronto() from embolotherium_andrewsi.py (ceratotherium_simum.build_rhino:
one lofted body, pillar legs, skin folds, a lofted head with a sculpted face) plus the horn pair
and the knobs behind them, lofted here (horn_loft) and fused with the head. Replaces the old
nh_pal_quad version (lumpy balls-and-tubes body, thin upright horns). Faces -Y, pivot on the
ground.

Usage:
  blender --background --python tools/blender/arsinoitherium_zitteli.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/ArsinoitheriumZitteli.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_rhino as r  # noqa: E402
import embolotherium_andrewsi as emb  # noqa: E402

COAT = (0.40, 0.36, 0.32)
HORN = (0.33, 0.30, 0.26)       # horn covering (keratin or skin, inferred): a little darker than the hide
KNOB = (0.36, 0.33, 0.29)

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged
                              # (build_bronto() passes this through cs.build_rhino's own REST
                              # mechanism unchanged; nothing here needed to change for it)

RHINO = r.Rhino(
    name="ArsinoitheriumZitteliRest" if REST else "ArsinoitheriumZitteli",
    rest=REST,
    # (y, belly z, back z, half-width). 1.75 m at the shoulder, ~3 m long (Wikipedia; NHM London
    # mount; Andrews 1906 and Abel 1919 skeletals; M. Anton restoration): a short, deep, broad
    # trunk high on tall pillar legs (belly ~0.45 of the shoulder height), the back level from the
    # withers to the hips
    body=[(0.80, 0.95, 1.05, 0.06), (0.74, 0.78, 1.24, 0.26), (0.60, 0.70, 1.32, 0.36),
          (0.34, 0.66, 1.33, 0.42), (0.04, 0.65, 1.36, 0.44), (-0.21, 0.67, 1.42, 0.42),
          (-0.38, 0.71, 1.46, 0.37), (-0.53, 0.77, 1.43, 0.32), (-0.66, 0.81, 1.34, 0.27),
          (-0.78, 0.83, 1.22, 0.23), (-0.87, 0.83, 1.14, 0.20)],
    low_full=0.45,
    # a big, deep skull carried low on a short neck; a short, deep, blunt muzzle
    head0=(0, -0.86, 1.10), head_pitch=36, head_len=0.60,
    head=[(-0.05, 0.15, 0.14, 0.13), (0.05, 0.17, 0.16, 0.17), (0.25, 0.18, 0.13, 0.20), (0.45, 0.16, 0.115, 0.19),
          (0.62, 0.135, 0.11, 0.16), (0.78, 0.12, 0.10, 0.13), (0.93, 0.115, 0.085, 0.10), (1.0, 0.095, 0.05, 0.065)],
    lip="square", ears=(0.11, 0.04, 0.03), eye_t=0.40, eye_u=0.0, eye_r=0.015,
    leg_y=(-0.40, 0.55), leg_x=0.25, leg_r=(0.155, 0.10, 0.13), stride=0.08,
    horns=[],
    folds=[dict(a=(-0.26, 0.67), b=(-0.33, 1.38), w=0.05, depth=0.010, lip=0.5),
           dict(a=(0.36, 0.66), b=(0.43, 1.25), w=0.05, depth=0.010, lip=0.5),
           dict(a=(-0.72, 0.82), b=(-0.69, 1.30), w=0.04, depth=0.012)],
    tail_len=0.30,
    coat=COAT, dark=(0.28, 0.25, 0.22), pale=(0.52, 0.48, 0.43), countershade=0.40,
    muzzle=(0.37, 0.33, 0.30), fold_dark=0.28,
    voxel=0.009, max_tris=24000,
)

FACE = dict(
    BODY_TRIS=9000, HEAD_TRIS=6000, K=0.95,
    EYE=dict(t=0.42, u=0.01, r=0.016),      # small eyes set under the horn roots
    NOSTRIL=dict(t=0.95, u=0.0),
    MOUTH_U=-0.045,
    HORN_RIMS=(),
    HEAD_W=[(-0.05, 0.13, 0.14), (0.05, 0.15, 0.165), (0.22, 0.16, 0.19), (0.40, 0.145, 0.18),
            (0.55, 0.125, 0.16), (0.68, 0.115, 0.14), (0.80, 0.11, 0.13), (0.90, 0.11, 0.125),
            (0.96, 0.105, 0.115), (1.0, 0.09, 0.10)],
    square=2.5,
    ear_shape=(0.7, 1.0),
)

# The horn pair (Andrews 1906; NHM London and Stuttgart skulls; Abel 1919 skeletal; Anton): two
# huge hollow cones side by side over the nasals, fused at the root, as long as the skull, rising
# forward and up at ~40 deg above the head line with a slight upward sweep and diverging a little;
# a small pair of knobs on the frontals behind them.
HORNS = dict(t=0.62, s=0.062, u=0.085, length=0.60, out=0.06, rise=36.0, sweep=0.10, r0=0.13, r1=0.012)
KNOBS = dict(t=0.24, s=0.095, u=0.11, length=0.07, r0=0.040, r1=0.030)


def horn_loft(root, d, ln, r0, r1, sweep=0.0, rings=18, sides=22, blunt=False):
    """A cone lofted along a gently up-swept curve: round in section, tapering from r0 to r1
    (a pointed tip, or a blunt rounded knob)."""
    bm = bmesh.new()
    loops = []
    upv = Vector((0, 0, 1))
    for i in range(rings + 1):
        s = i / rings
        c = root + d * (s * ln) + upv * (sweep * ln * s * s)
        tang = (d * ln + upv * (2 * sweep * ln * s)).normalized()
        a = tang.cross(Vector((1, 0, 0)))
        if a.length < 1e-4:
            a = tang.cross(Vector((0, 1, 0)))
        a.normalize()
        b = tang.cross(a).normalized()
        rad = r0 + (r1 - r0) * s ** 0.9
        if blunt and s > 0.75:
            rad *= math.sqrt(max(0.05, 1 - ((s - 0.75) / 0.25) ** 2))
        loops.append([bm.verts.new(c + a * (rad * math.cos(k / sides * math.tau)) + b * (rad * math.sin(k / sides * math.tau)))
                      for k in range(sides)])
    r._skin_rings(bm, loops)
    return bm


def parts(b, R, H):
    hn, kn = HORNS, KNOBS
    for sx in (-1, 1):
        root = H.at(hn["t"], sx * hn["s"], hn["u"] - hn["r0"] * 0.5)
        a = math.radians(hn["rise"])   # angle above the horizontal
        d = Vector((sx * hn["out"], -math.cos(a), math.sin(a))).normalized()
        b.add(horn_loft(root, d, hn["length"], hn["r0"], hn["r1"], hn["sweep"]), HORN)
        kr = H.at(kn["t"], sx * kn["s"], kn["u"] - kn["r0"] * 0.5)
        kd = (H.U * 1.0 + Vector((sx * 0.35, 0, 0)) - H.F * 0.2).normalized()
        b.add(horn_loft(kr, kd, kn["length"], kn["r0"], kn["r1"], blunt=True, rings=8, sides=14), KNOB)
    # the broad shared root of the horns over the nasals
    b.add(nh.ellipsoid(tuple(H.at(hn["t"] + 0.02, 0, hn["u"] - 0.01)), (0.12, 0.12, 0.07)), HORN)


def build():
    return emb.build_bronto(RHINO, FACE, None, parts)


if __name__ == "__main__":
    nh.run(build, RHINO.name, ground=(0.36, 0.42, 0.28), views=((35, 20), (-90, 5), (0, 10)))
