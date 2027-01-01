"""
Procedural Megacerops coloradensis (North America, late Eocene, ~38-34 Ma) for map colonies.

A brontothere ("thunder beast"), a rhino-like relative of horses about 2.5 m
at the shoulder, with a hump over the shoulders and a blunt, forked bony horn on
the end of its nose, larger in males, probably used in shoving contests. Columnar
legs on broad feet. Skin: grey-brown, nearly hairless (unknown).

Built with build_bronto() from embolotherium_andrewsi.py (ceratotherium_simum.build_rhino:
lofted body, pillar legs, skin folds, lofted head with a sculpted face) plus the paired nasal
horns, lofted here (horn_loft) and fused with the head. Replaces the old nh_pal_quad version
(balls-and-tubes body, a tube head). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/megacerops_coloradensis.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/MegaceropsColoradensis.fbx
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

COAT = (0.47, 0.42, 0.36)
HORN_COL = (0.43, 0.38, 0.32)     # skin-covered bone

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged
                              # (build_bronto() passes this through cs.build_rhino's own REST
                              # mechanism unchanged; nothing here needed to change for it)

RHINO = r.Rhino(
    name="MegaceropsColoradensisRest" if REST else "MegaceropsColoradensis",
    rest=REST,
    # (y, belly z, back z, half-width). Shoulder ~2.5 m on a ~4.6-5 m body (Wikipedia; AMNH/USNM
    # Brontotherium hatcheri mount, side and front views; Osborn's Brontops skeletal and life
    # restoration): tall withers over the long thoracic spines, the back falling to lower hips, a
    # deep wide barrel (the mount from the front: ribs flaring wider than the shoulders), belly
    # ~0.38 of the shoulder height
    body=[(0.95, 0.84, 0.94, 0.06), (0.88, 0.64, 1.13, 0.27), (0.72, 0.56, 1.20, 0.38),
          (0.42, 0.52, 1.22, 0.46), (0.05, 0.51, 1.30, 0.48), (-0.25, 0.53, 1.44, 0.45),
          (-0.45, 0.58, 1.55, 0.40), (-0.62, 0.65, 1.50, 0.33), (-0.78, 0.70, 1.32, 0.27),
          (-0.92, 0.71, 1.14, 0.23), (-1.02, 0.71, 1.04, 0.20)],
    low_full=0.45,
    # long, low skull carried low; dished (concave) profile: high occiput, dipping over the
    # orbits, rising again into the horn root at the front of the nasals
    head0=(0, -0.98, 1.02), head_pitch=24, head_len=0.72,
    head=[(-0.05, 0.154, 0.165, 0.132), (0.05, 0.187, 0.182, 0.176), (0.25, 0.231, 0.121, 0.204), (0.42, 0.198, 0.088, 0.176),
          (0.6, 0.143, 0.088, 0.138), (0.78, 0.127, 0.105, 0.116), (0.93, 0.11, 0.088, 0.094), (1.0, 0.094, 0.05, 0.061)],
    lip="square", ears=(0.13, 0.042, 0.03), eye_t=0.44, eye_u=0.02, eye_r=0.016,
    leg_y=(-0.46, 0.66), leg_x=0.26, leg_r=(0.17, 0.11, 0.13), stride=0.08,
    horns=[],
    folds=[dict(a=(-0.30, 0.55), b=(-0.38, 1.34), w=0.05, depth=0.010, lip=0.5),
           dict(a=(0.44, 0.53), b=(0.52, 1.14), w=0.05, depth=0.010, lip=0.5),
           dict(a=(-0.86, 0.71), b=(-0.82, 1.24), w=0.04, depth=0.012)],
    tail_len=0.32,
    coat=COAT, dark=(0.33, 0.29, 0.25), pale=(0.60, 0.55, 0.49), countershade=0.40,
    muzzle=(0.42, 0.38, 0.34), fold_dark=0.28,
    voxel=0.009, max_tris=24000,
)

FACE = dict(
    BODY_TRIS=9000, HEAD_TRIS=6000, K=1.0,
    EYE=dict(t=0.44, u=0.025, r=0.017),     # small eyes mid-side, in front of the cheek arch
    NOSTRIL=dict(t=0.94, u=0.0),             # in the notch under the horn root
    MOUTH_U=-0.035,
    HORN_RIMS=(),
    # very wide flaring cheekbones behind the eyes, a narrower snout
    HEAD_W=[(-0.05, 0.132, 0.154), (0.05, 0.165, 0.187), (0.22, 0.204, 0.231), (0.4, 0.176, 0.198),
            (0.55, 0.132, 0.154), (0.68, 0.11, 0.132), (0.8, 0.11, 0.127), (0.9, 0.105, 0.121),
            (0.96, 0.099, 0.11), (1.0, 0.083, 0.094)],
    square=1.5,
    ear_shape=(0.7, 1.0),
)

# The paired nasal horns (Osborn 1929; Brontotherium hatcheri mounts; Knight and Osborn-era
# restorations, Titanothere heads plate): blunt, skin-covered bony prongs from one shared root at
# the front of the nasals, diverging in a Y and curving a little outward at the tips, flattened
# front-to-back (an oval cross-section, wider sideways), up to ~43 cm in big males (~0.5 of the
# skull length), leaning forward over the snout.
HORN = dict(t=0.85, u=0.06, length=0.42, spread=0.32, lean=0.32, flare=0.14, w0=0.072, w1=0.052, d0=0.058, d1=0.040)


def horn_loft(R, H, sx, hn=HORN, rings=16, sides=20):
    """One prong of the Y: lofted along a curve from the shared root, up, out and forward, the
    cross-section an oval (half-width w sideways, half-depth d fore-aft), the tip a blunt knob."""
    L = R.head_len
    root = H.at(hn["t"], sx * 0.02, hn["u"])
    d0 = (Vector((sx * hn["spread"], -hn["lean"], 1.0))).normalized()
    out = Vector((sx, 0, 0))
    ln = hn["length"] * L
    bm = bmesh.new()
    loops = []
    for i in range(rings + 1):
        s = i / rings
        c = root + d0 * (s * ln) + out * (hn["flare"] * ln * s * s)
        tang = (d0 * ln + out * (2 * hn["flare"] * ln * s)).normalized()
        fa = tang.cross(out).normalized()
        if fa.y > 0:
            fa = -fa
        side = fa.cross(tang).normalized()
        w = hn["w0"] + (hn["w1"] - hn["w0"]) * s
        d = hn["d0"] + (hn["d1"] - hn["d0"]) * s
        if s > 0.82:   # the blunt knobbed tip, swelling slightly then rounding off
            k = (s - 0.82) / 0.18
            sw = (1.0 + 0.25 * math.sin(min(k, 0.6) / 0.6 * math.pi * 0.5)) * math.sqrt(max(0.0, 1 - max(0.0, k - 0.45) ** 2 / 0.55 ** 2))
            w *= max(sw, 0.1)
            d *= max(sw, 0.1)
        ring = [bm.verts.new(c + side * (w * math.cos(k_ / sides * math.tau)) + fa * (d * math.sin(k_ / sides * math.tau)))
                for k_ in range(sides)]
        loops.append(ring)
    r._skin_rings(bm, loops)
    return bm


def parts(b, R, H):
    """The horn pair and their shared root swelling on the nasals; the brow ridge over the
    dished face."""
    for sx in (-1, 1):
        b.add(horn_loft(R, H, sx), HORN_COL)
    b.add(nh.ellipsoid(tuple(H.at(HORN["t"] - 0.02, 0, HORN["u"] - 0.005)), (0.085, 0.10, 0.055)), HORN_COL)


def build():
    return emb.build_bronto(RHINO, FACE, None, parts)


if __name__ == "__main__":
    nh.run(build, RHINO.name, ground=(0.50, 0.48, 0.32), views=((35, 20), (-90, 5), (0, 10)))
