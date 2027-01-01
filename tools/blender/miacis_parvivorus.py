"""
Procedural Miacis parvivorus (a miacid, North America, middle Eocene, ~48-40 Ma) for map
colonies. Built with nh_pal_quad.py.

Miacids were small, tree-climbing meat-eaters near the root of the carnivorans: a long,
low, genet-like body about 30 cm long, short legs with five clawed toes and flexible
ankles for climbing, a long bushy tail about as long as the body, a pointed face and
small rounded ears. Coat: warm grey-brown with darker rings on the tail and a pale throat
(the real colour is unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/miacis_parvivorus.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/MiacisParvivorus.fbx (--rest: MiacisParvivorusRest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
import nh_face_post as fp  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (MiacisParvivorusRest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="MiacisParvivorusRest" if REST else "MiacisParvivorus",
    rest=REST,
    length=0.62, shoulder=0.34, hip=0.36, width=0.095, depth=0.108, arch=0.03, belly=1.05,
    fore_r=0.032, hind_r=0.042, shin=0.6, foot="paw", foot_r=0.032, toes=5, hock=0.3, stride=0.07,
    neck_len=0.15, neck_angle=25, neck_r=0.06,
    head_len=0.2, head_w=0.4, head_h=0.36, snout=0.46, snout_r=(0.28, 0.13), snout_tilt=8, muzzle="carnivore",
    jaw=0.9, jaw_r=0.15,
    ear=0.0, ear_shape="point", ear_angle=22, eye=0.11, eye_pos=(0.3, -0.3, 0.14), nose_col=(0.1, 0.08, 0.07),
    tail_len=0.72, tail_r=0.05, tail_bush=0.2, tail_angle=-6, tail_curl=-10,
    coat=(0.50, 0.42, 0.33), back=(0.34, 0.28, 0.22), pale=(0.82, 0.76, 0.66), pale_amt=0.85,
    stripes=0, dark_legs=0.3,
    voxel=0.008, max_tris=11000, ground=(0.32, 0.40, 0.24),
    # face rework 2026-12-14 (nh_pal_quad opt-in face params): genet / civet face (Genetta as the
    # living look-alike): big dark eyes set in under a soft brow, black nose leather with side
    # nostrils, long lip line, big rounded cupped ears turned forward
    eye_style="set", eye_fwd=0.45, eye_sink=0.35, lid=0.12, iris=(0.14, 0.09, 0.04), brow=0.35,
    nose_pad=0.8, nostrils=0.22, nostril_style="side", lip=0.008, lip_corner=-0.2, face_res=1, cheek=0.07,
)

# REST: built from the lowered rest_spec() copy, so the paint / whisker anchors (fixed at module
# load, before nh_face_post's hook runs on the finished model) settle down with the rest of the
# head instead of staying at the standing pose's height (the cached-Layout-at-import-time gotcha).
L = q.Layout(q.rest_spec(SPEC) if SPEC.rest else SPEC)
k = SPEC.head_len
# genet face pattern and whiskers (nh_face_post, model space from the head layout)
FACE = dict(
    paint=[(L.h(0.1, -0.56, -0.13), (0.1 * k, 0.16 * k, 0.08 * k), (0.86, 0.82, 0.74), 0.9),    # pale whisker pads
           (L.h(0.21, -0.4, 0.02), (0.09 * k, 0.11 * k, 0.07 * k), (0.84, 0.80, 0.72), 0.85),   # pale spot under the eye
           (L.h(0.11, -0.42, 0.17), (0.04 * k, 0.06 * k, 0.05 * k), (0.84, 0.80, 0.72), 0.6),   # small pale spot inside the eye
           (L.h(0.0, -0.25, 0.3), (0.06 * k, 0.4 * k, 0.12 * k), (0.24, 0.20, 0.16), 0.7)],    # dark stripe up the forehead
    whiskers=[dict(at=L.h(0.08, -0.6, -0.08), n=5, length=0.32 * k, r=0.0012, col=(0.85, 0.82, 0.76),
                   fan=0.8, droop=0.15)],
)
fp.hook(FACE)



def ears(b, L):
    """Broad-based pointed genet-like ears set high, fused into the head (the builder's loose
    cupped-ear shells bake black)."""
    import math
    from mathutils import Matrix
    nh = q.nh
    for sx in (-1, 1):
        ear = nh.ellipsoid((0, 0, 0), (0.05 * k, 0.17 * k, 0.2 * k), subdivisions=3)
        for v in ear.verts:   # taper to a rounded point
            t = max(0.0, v.co.z / (0.2 * k))
            v.co.y *= 1.0 - 0.6 * t
        nh.transform(ear, Matrix.Translation((0, 0, 0.17 * k)))
        nh.transform(ear, Matrix.Rotation(math.radians(sx * 40), 4, "Z"))
        nh.transform(ear, Matrix.Rotation(math.radians(sx * 22), 4, "Y"))
        nh.transform(ear, Matrix.Rotation(math.radians(-10), 4, "X"))
        nh.transform(ear, Matrix.Translation(L.h(sx * 0.22, 0.12, 0.24)))
        b.add(ear, L.s.coat)


if __name__ == "__main__":
    q.main(SPEC, extra=ears)
