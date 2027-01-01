"""
Procedural horned gopher (Ceratogaulus hatcheri, Late Miocene - Early Pliocene of
the North American Great Plains) for map colonies.

A burrowing mylagaulid rodent about 30 cm long, the smallest mammal known to
have carried horns: a pair of stout bony horns rising side by side, nearly
upright, from the back of the nasal bones (just in front of the eyes). Built
like its living relative the mountain beaver (Aplodontia): a low, rounded,
almost neckless body on very short legs, a broad blunt head, a stub tail, tiny
eyes and ears, and long curved spatulate digging claws on the front feet.
Sandy-brown fur. Dossier: tools/dossiers/animals/ceratogaulus_hatcheri.md.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

--rest: the lying-down pose (CeratogaulusHatcheriRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism);
this script's own face/claws (extra=face, extra_details=details) are placed through nh_neo_quad's
own Layout, so they settle down with the rest of the body with no separate change.

Usage:
  blender --background --python tools/blender/ceratogaulus_hatcheri.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/CeratogaulusHatcheri.fbx (--rest: …Rest.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged

CLAW = (0.30, 0.26, 0.21)


NOSE = (0.30, 0.20, 0.19)
INCISOR = (0.80, 0.55, 0.22)   # rodent incisors: orange enamel (Aplodontia; Horsfall 1913 front view)
WHISKER = (0.86, 0.82, 0.74)


def face(b, L):
    """Fused face parts: a tapering wedge muzzle (Horsfall 1913 side view; Aplodontia), puffy
    whisker pads either side of the nose, a broad upper lip with a short cleft, a low brow ridge
    over each eye, a chin and full cheeks. Units: L.h(t along head axis, sideways, up) in head
    lengths."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    HL = s.head_len
    for sx in (-1, 1):
        # whisker pads: the swollen sides of the muzzle behind the nose
        b.add(nh.ellipsoid(L.h(0.84, sx * 0.11, -0.07), (0.022, 0.026, 0.019), subdivisions=3), c)
        # brow ridge over each eye
        b.add(nh.ellipsoid(L.h(s.eye_t + 0.02, sx * 0.33, 0.22), (0.022, 0.030, 0.012), subdivisions=2), c)
        # full cheeks below and behind the eye (masseter of a robust digging rodent)
        b.add(nh.ellipsoid(L.h(0.36, sx * 0.38, -0.10), (0.028, 0.040, 0.030), subdivisions=3), c)
        # small rounded ears low on the side of the head behind the eye (Aplodontia; Horsfall)
        e = L.h(0.10, sx * 0.55, 0.18)
        b.add(nh.ellipsoid((e[0] + sx * 0.010, e[1], e[2] + 0.004), (0.007, 0.017, 0.021), subdivisions=2,
                           rotation=Matrix.Rotation(sx * 0.35, 3, 'Z')), c)
    # chin under the incisors
    b.add(nh.ellipsoid(L.h(0.74, 0, -0.24), (0.024, 0.026, 0.014), subdivisions=2), c)
    # bridge of the nose: a flat-topped wedge from the horn bases to the nose
    b.add(nh.tube([L.h(0.45, 0, 0.18), L.h(0.70, 0, 0.08), L.h(0.92, 0, 0.0)], [0.040, 0.030, 0.022],
                  sides=12, scale_xy=(1.0, 0.5)), c)


def claw(root, d, length, w, curl):
    """A long, curved, spatulate digging claw: flattened side to side at the root, broad and
    blunt at the tip, curling down and back."""
    pts, rad = [], []
    p, d = Vector(root), Vector(d).normalized()
    n = 6
    for i in range(n + 1):
        t = i / n
        pts.append(tuple(p))
        rad.append(w * (1.0 - 0.55 * t))
        d = (d + Vector((0, 0, -curl)) / n).normalized()
        p = p + d * (length / n)
    return nh.tube(pts, rad, sides=8, scale_xy=(1.0, 0.45))


def details(mb, L, surf):
    s = L.s
    F = L.F
    # nose: a broad, flat-fronted rhinarium with two comma nostrils (Aplodontia), set on the
    # front of the muzzle, not a ball on the tip
    tip, n = surf.hit(L.h(0.80, 0, -0.03), F)
    mb.add(nh.ellipsoid(tuple(tip - F * 0.004), (0.017, 0.008, 0.012), subdivisions=2), NOSE)
    for sx in (-1, 1):
        mb.add(nh.ellipsoid(tuple(tip + F * 0.0035 + Vector((sx * 0.007, 0, 0.001))), (0.0035, 0.002, 0.004),
                            subdivisions=1), (0.06, 0.04, 0.04))
    # philtrum / mouth line: a dark cleft from the nose down to the incisors
    mb.add(nh.ellipsoid(tuple(tip + F * 0.0 + Vector((0, 0, -0.016))), (0.002, 0.004, 0.008), subdivisions=1),
           (0.12, 0.08, 0.07))
    # upper incisors: two broad orange chisels showing under the lip
    for sx in (-1, 1):
        r0 = Vector((sx * 0.0042, tip.y + 0.008, tip.z - 0.020))
        mb.add(q.bent_tube(r0, (0, -0.25, -1), 0.008, 0.0042, bend=(0, 0.5, 0), tip_r=0.0035, flat=0.45),
               INCISOR, alpha=nh.IVORY_ALPHA)
    # whiskers: long pale vibrissae fanning back from the whisker pads (both sources show them)
    for sx in (-1, 1):
        for i, (up, back, ln) in enumerate(((0.25, 0.35, 0.050), (0.05, 0.45, 0.060), (-0.15, 0.50, 0.055),
                                            (-0.35, 0.40, 0.045))):
            root, _n = surf.hit(L.h(0.86, sx * 0.08, -0.10 + up * 0.08), (sx, 0, 0))
            d = Vector((sx * 1.0, back, up)).normalized()
            mb.add(q.bent_tube(root, d, ln, 0.0012, bend=(0, 0.25, -0.35), steps=4, tip_r=0.0004),
                   WHISKER, alpha=nh.HORN_ALPHA)
    # big front digging claws: five long curved claws fanned over the front of each fore paw
    for sx, st in ((-1, -s.stride), (1, s.stride * 0.8)):   # the builder's front-foot positions
        x = sx * (s.girth[0] * 0.62)
        base = Vector((x, L.ys + st - 0.085, 0.026))
        for i, a in enumerate((-0.55, -0.27, 0.0, 0.27, 0.5)):
            ln = (0.075, 0.095, 0.10, 0.09, 0.065)[i]
            root = base + Vector((math.sin(a) * 0.034, 0, 0))
            mb.add(claw(root, (math.sin(a) * 0.25, -1, 0.1), ln, 0.008, 1.3), CLAW, alpha=nh.HORN_ALPHA)


SPEC = q.Spec(
    name="CeratogaulusHatcheriRest" if REST else "CeratogaulusHatcheri",
    rest=REST,
    leg_f=0.04, leg_h=0.06, length=0.40, girth=(0.17, 0.16), belly=1.12, hump=0.12, hump_y=0.22,
    leg_r=(0.055, 0.06), leg_taper=0.8, foot="paw", foot_r=1.3, stride=0.05,
    neck_len=0.05, neck_angle=0, neck_r=(0.12, 0.105),
    head_len=0.205, head_r=(0.13, 0.105), snout_r=(0.062, 0.055), head_pitch=12, cranium=1.0, jaw=0.5,
    eye_t=0.50, eye_u=0.36, eye_r=0.012,
    ears="none",
    tail_len=0.09, tail_r=0.03, tail_droop=0.55,
    horns=[dict(t=0.55, s=sx * 0.045, u=0.40, len=0.11, r=0.035, dir=(sx * 0.32, 0.12, 1), bend=(sx * 0.05, 0.12, 0),
                tip=0.006, flat=0.6, color=(0.50, 0.42, 0.33)) for sx in (-1, 1)],
    coat=(0.58, 0.45, 0.31), dark=(0.40, 0.30, 0.20), pale=(0.78, 0.70, 0.56),
    shag=0.0012, voxel=0.010, max_tris=3000,
    extra=face, extra_details=details,
)

if __name__ == "__main__":
    q.main(SPEC)
