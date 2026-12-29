"""
Procedural Protosiren fraasi (Eocene protosirenid with a short bent snout and a stout tail, no true fluke); video-gap sirenian set.
Built with nh_vg_sirenian.py. Faces -Y, pivot at the body centre.

model-iterate 2026-12-28 (UMMNH Protosiren skeletal reconstruction, Wikipedia skull photo, Eocene
sirenian size chart, N. Tamura's Sobrarbesiren for the soft parts): a long tapering, slightly
flattened tail without a fluke (~0.35 of the length, was a short stub), small weak hind limbs as
stubs under the pelvis, a snout bent a little more (34 deg), and the dugong-type face from
dugong_dugon.sirenian_face (two-lobed lip pad instead of a flat plate, side eyes, round nostrils).

Usage:
  blender --background --python tools/blender/protosiren_fraasi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProtosirenFraasi.fbx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_sirenian as vs  # noqa: E402

import dugong_dugon as dg  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector  # noqa: E402

M = vs.M

P = dict(name="ProtosirenFraasi",
    bend=34, girth=lambda q: 1.0, back=(0.40,0.38,0.33), flank=(0.52,0.49,0.43), belly=(0.66,0.62,0.55), disc=(0.30,0.27,0.24), fluke=0.0, flip=1.0, disc_lobes=True,
)

FACE = dict(eye_q=-0.83, eye_h=0.18, eye_r=0.011, nostril_q=-0.955, nostril_dx=0.022,
            lobe=(0.048, 0.052, 0.042), lobe_dx=0.034, chin=(0.046, 0.046, 0.040))

TAIL_END = 1.30      # long tapering tail (UMMNH skeletal: ~0.35 of total length), no fluke


def long_tail():
    """Thick, slightly flattened tail tapering to a point, replacing the builder's short stub."""
    z0 = M.dd._interp(M.CENTER_Z, M.Q1)
    ys = [0.50, 0.70, 0.90, 1.08, 1.22, TAIL_END]
    rs = [0.11, 0.075, 0.052, 0.034, 0.018, 0.0]
    pts = [(0, y, z0 - 0.05 * max(0.0, y - 0.6)) for y in ys]
    return nh.tube(pts, rs, sides=16, scale_xy=(1.0, 0.72))


def hind_stubs():
    """Small, weak hind limbs (Protosiren kept a reduced femur and lower leg): short stubs under
    the pelvis, toes trailing back."""
    out = []
    for sx in (-1, 1):
        root = Vector((sx * 0.10, 0.40, -0.10))
        knee = root + Vector((sx * 0.03, 0.03, -0.05))
        foot = knee + Vector((sx * 0.01, 0.07, -0.015))
        out.append(nh.tube([tuple(root), tuple(knee), tuple(foot)], [0.035, 0.026, 0.016], sides=10))
        out.append(nh.ellipsoid(tuple(foot + Vector((0, 0.02, 0))), (0.03, 0.04, 0.012)))
    return out


def _merge(dst, src):
    vmap = {v: dst.verts.new(v.co) for v in src.verts}
    for f in src.faces:
        try:
            dst.faces.new([vmap[v] for v in f.verts])
        except ValueError:
            pass
    src.free()
    return dst


def build_model(P):
    """nh_vg_sirenian.build_model with the long tail and hind stubs fed in through the fluke slot
    (fluke scale 1 = untouched), so they fuse into the body like the builder's own parts."""
    base_flukes = M.flukes

    def tail_parts():
        bm = long_tail()
        for part in hind_stubs():
            _merge(bm, part)
        return bm
    M.flukes = tail_parts
    try:
        vs.build_model(dict(P, fluke=1.0, fluke_len=1.0))
    finally:
        M.flukes = base_flukes


if __name__ == "__main__":
    dg.sirenian_face(FACE)
    build_model(P)
