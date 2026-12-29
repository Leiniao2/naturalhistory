"""
Procedural Rodhocetus kasranii (middle Eocene, ~47 Ma,
Pakistan) for map colonies.

A protocetid early whale about 3 m long that still had four working legs: short
forelimbs and big hind feet with long webbed toes that it paddled with, a long
narrow snout and a long muscular tail without a fluke. It could probably still
haul out on land, like a sea lion. Colour: dark brown-grey above, pale below
(unknown). Built with nh_pal_whale.py.
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/rodhocetus_kasranii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/RodhocetusKasranii.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_whale as w  # noqa: E402
import nh_face_post as fp  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector  # noqa: E402

SPEC = w.Spec(
    name="RodhocetusKasranii",
    length=2.0, flat=0.95, head_end=0.18, teeth=0, tooth_len=0.02,   # teeth: bc.heterodont_teeth
    profile=((0.0, 0.014), (0.07, 0.04), (0.16, 0.08), (0.24, 0.1), (0.4, 0.15), (0.6, 0.13), (0.8, 0.085),
             (0.92, 0.055), (1.0, 0.025)),   # long muscular tail, no fluke (Gingerich et al. 2001)
    flipper=(0.3, 0.0, 0.045), hind=(0.6, 0.0, 0.0),      # limbs built in limbs() below
    sides=28, rings=56, smooth_profile=True,
    back=(0.26, 0.24, 0.21), belly=(0.68, 0.63, 0.55), pattern=0.1, eye_r=0.016,
    voxel=0.011, max_tris=12000,
)

def paddle(b, s, ankle, d, side, length, width, toes, col):
    """A long webbed foot: a thin, leaf-shaped web with toe ridges, trailing along d."""
    d = d.normalized()
    for i in range(toes):
        a = (i / (toes - 1) - 0.5) * 0.5
        td = (d + side * a).normalized()
        b.add(nh.tube([tuple(ankle), tuple(ankle + td * length * 0.55), tuple(ankle + td * length)],
                      [width * 0.16, width * 0.12, width * 0.05], sides=8), col)
    mid = ankle + d * length * 0.5
    b.add(nh.ellipsoid(tuple(mid), (width * 0.55, length * 0.5, width * 0.08)), col)   # web


def limbs(b, s):
    """Gingerich et al. 2001: short arms with long webbed hands; long hind legs with very long,
    slender webbed feet (the main paddles), held trailing in the swimming pose."""
    L, c = s.length, s.back
    for sx in (-1, 1):
        # forelimb
        r = w.radius(s, 0.3)
        root = w.axis(s, 0.3) + Vector((sx * r * 0.6, 0, -r * 0.55))
        elbow = root + Vector((sx * 0.09, 0.05, -0.08))
        wrist = elbow + Vector((sx * 0.06, 0.09, -0.03))
        b.add(nh.tube([tuple(root), tuple(elbow), tuple(wrist)], [0.04, 0.028, 0.02], sides=12), c)
        paddle(b, s, wrist, Vector((sx * 0.25, 1, -0.15)), Vector((sx, 0, 0)), 0.13, 0.07, 5, c)
        # hind limb
        r = w.radius(s, 0.6)
        root = w.axis(s, 0.6) + Vector((sx * r * 0.55, 0, -r * 0.45))
        knee = root + Vector((sx * 0.05, -0.02, -0.12))
        ankle = knee + Vector((sx * 0.06, 0.15, -0.03))
        b.add(nh.tube([tuple(root), tuple(knee), tuple(ankle)], [0.055, 0.034, 0.022], sides=12), c)
        paddle(b, s, ankle, Vector((sx * 0.3, 1, 0.05)), Vector((sx, 0, 0)), 0.26, 0.12, 4, c)


# Face (2026-12 face rework, nh_face_post), model units (pivot at the body centre). Archaeocete
# skull (mounts and skulls; restorations): a long narrow toothed rostrum whose top rises behind
# the slit-like nostrils (set back about a third of the way to the eyes) to a broad forehead;
# eyes high on the side of the skull under a supraorbital shelf, just above the back of the long
# gape; a deep lower jaw at the back; Rodhocetus, still amphibious, keeps small external ears.
FACE = dict(
    drop=[((0.067, -0.6965, 0.048), 0.03)],
    eye=dict(at=(0.055, -0.70, 0.085), out=(1, -0.1, 0.55), r=0.011, sink=0.45, lid=0.2, brow=0.55, bulge=0.1,
             iris=(0.12, 0.09, 0.06), skin=(0.30, 0.28, 0.25)),
    sculpt=[((0.0, -0.76, 0.11), (0.045, 0.1, 0.035), 0.006, (0, 0, 1)),       # forehead
            ((0.03, -0.88, 0.03), (0.018, 0.08, 0.03), -0.004, (1, 0, 0)),     # narrow rostrum
            ((0.045, -0.71, -0.035), (0.035, 0.08, 0.03), 0.005, (0.3, 0, -1))],  # deep lower jaw
    nostrils=dict(at=(0.008, -0.91, 0.066), out=(0.3, -0.4, 1), r=0.005, depth=0.9, world=True, shape=(0.5, 1.4, 0.5)),
    lip=dict(path=[(-0.996, 0.03), (-0.95, 0.02), (-0.89, 0.012), (-0.82, 0.004), (-0.74, -0.005), (-0.69, -0.012)],
             width=0.004, depth=0.004, x_min=0.004, col=(0.12, 0.10, 0.09)),
    ears=[dict(base=(0.062, -0.632, 0.095), up=(0.5, 0.4, 1), open=(1, -0.5, 0.2), length=0.02, width=0.011,
               cup=0.6, shape="round", coat=(0.26, 0.24, 0.21), inner=(0.40, 0.33, 0.30))],
)
fp.hook(FACE)


def limb_colour(obj, s=SPEC, col=(0.29, 0.27, 0.23)):
    """nh_pal_whale paints by height on the trunk, so the hanging limbs came out belly-pale; in the
    restorations they are dark like the flanks. Repaint every vertex well outside the trunk's
    profile (the limbs and paddles) with a darker flank colour."""
    import bmesh
    me = obj.data
    vs = me.vertices
    top = max(v.co.z for v in vs)
    dz = top - max(w.axis(s, i / 200).z + w.radius(s, i / 200) for i in range(201))   # pivot shift
    bm = bmesh.new()
    bm.from_mesh(me)
    lay = fp._col_layer(bm)
    for v in bm.verts:
        t = max(0.0, min(1.0, (v.co.y + s.length / 2) / s.length))
        c = w.axis(s, t)
        r = max(w.radius(s, t), 1e-3)
        d = ((v.co.x / s.flat) ** 2 + (v.co.z - dz - c.z) ** 2) ** 0.5
        k = nh.smoothstep(1.08, 1.3, d / r)
        if k <= 0:
            continue
        for l in v.link_loops:
            c0 = l[lay]
            l[lay] = (*nh.lerp(c0[:3], col, k), c0[3])
    bm.to_mesh(me)
    bm.free()
    return obj


if __name__ == "__main__":
    import basilosaurus_cetoides as bc
    _orig = nh.run
    _nh_run = lambda build, name, **kw: _orig(lambda: limb_colour(build()), name, **kw)  # noqa: E731
    nh.run = _nh_run
    # heterodont teeth (Gingerich et al. 2001 skull; protocetid skulls): spaced conical front teeth,
    # triangular cheek teeth, upper and lower interlocking
    bc.teeth_hook(FACE["lip"]["path"], n_front=3, n_cheek=4, size=0.017)
    w.main(SPEC, extra=limbs)
