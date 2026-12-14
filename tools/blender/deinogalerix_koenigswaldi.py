"""
Procedural Deinogalerix koenigswaldi (Late Miocene of the Gargano island,
Italy) for map colonies: a giant island gymnure, or "moonrat", a hairy
relative of hedgehogs that grew to about the size of a cat.

A low, long-bodied insectivore with a long, conical snout, a big head, short
legs and a long, naked, rat-like tail; coarse fur (no spines). Dark brown fur
with a paler face, pinkish tail. Built with nh_neo_quad.py.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/deinogalerix_koenigswaldi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DeinogalerixKoenigswaldi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402

import nh_model as nh  # noqa: E402
from mathutils import Vector  # noqa: E402

# Proportions (dossier tools/dossiers/animals/deinogalerix_koenigswaldi.md): head-and-body ~60 cm with a
# 21 cm skull (head ~1/3 of head-body), deep wedge-shaped skull tapering to a conical snout (not a tube),
# short neck, compact trunk, fairly long semi-erect limbs (Naturalis mount), plantigrade feet, a long
# tapering naked tail ~0.55 head-body. Pale grizzled face, darker brown body, pink nose, ears and tail.

FACE = (0.70, 0.62, 0.50)
NOSE = (0.72, 0.50, 0.48)


def _face(co, n, c, s):
    L = q.Layout(s)
    d = Vector(co) - L.hb
    t = d.dot(L.F) / s.head_len
    off = (d - L.F * d.dot(L.F)).length
    if t > -0.05 and off < s.head_r[1] * 1.7:
        c = nh.lerp(c, FACE, 0.75 * nh.smoothstep(-0.05, 0.35, t))
        c = nh.lerp(c, NOSE, 0.9 * nh.smoothstep(0.90, 0.98, t))
    return c


def _snout_cone(b, L):
    """Fill the builder's narrow mid-snout so the face tapers as one long cone from the cheeks to the
    nose (Deinogalerix skull: deep behind, evenly tapering rostrum), instead of a thin tube."""
    s = L.s
    hr, sr = s.head_r, s.snout_r
    ts = (0.20, 0.40, 0.60, 0.80, 0.95)
    pts = [L.h(t, 0, -0.03 * t) for t in ts]
    rad = [hr[1] * (1 - k) + sr[1] * 1.05 * k for k in (0.0, 0.28, 0.55, 0.80, 1.0)]
    b.add(nh.tube(pts, rad, sides=14, scale_xy=(hr[0] / hr[1] * 0.95, 1.0)), s.coat)
    # one smooth taper from chest through the short neck into the head (no step at the withers)
    gy, gz = s.girth
    mid = L.neck0.lerp(L.head0, 0.3)
    b.add(nh.ellipsoid(tuple(mid + Vector((0, 0.02, -gz * 0.15))), (gy * 0.85, s.neck_len + gy * 0.6, gz * 0.78),
                       subdivisions=3), s.coat)
    # lower jaw line: deep under the cheeks, tapering forward
    jp = [L.h(t, 0, -(hr[1] / s.head_len) * (0.55 - 0.35 * t)) for t in (0.25, 0.55, 0.85)]
    b.add(nh.tube(jp, [hr[1] * 0.55, hr[1] * 0.38, sr[1] * 0.75], sides=12, scale_xy=(1.15, 1.0)), s.coat)


PATTERN = q.combine(q.pink_tail((0.70, 0.55, 0.50)), _face)

SPEC = q.Spec(
    name="DeinogalerixKoenigswaldi",
    leg_f=0.165, leg_h=0.22, length=0.40, girth=(0.12, 0.14), belly=1.0,
    leg_r=(0.034, 0.038), leg_taper=0.62, foot="plantigrade", stride=0.07,
    neck_len=0.07, neck_angle=4, neck_r=(0.105, 0.095),
    head_len=0.40, head_r=(0.085, 0.095), snout_r=(0.028, 0.03), head_pitch=10,
    cranium=1.05, jaw=1.0, eye_t=0.42, eye_u=0.35, eye_r=0.011,
    ears="round", ear_size=0.058,
    tail_len=0.62, tail_r=0.034, tail_droop=0.35,
    coat=(0.34, 0.27, 0.20), dark=(0.20, 0.15, 0.11), pale=(0.62, 0.54, 0.43),
    pattern=PATTERN,
    shag=0.0045, extra=_snout_cone, voxel=0.010, max_tris=3800,
)

if __name__ == "__main__":
    q.main(SPEC)
