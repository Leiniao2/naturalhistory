"""
Procedural Didelphis marsupialis (living, Central and South America) for map
colonies: the common opossum, a cat-sized marsupial omnivore about 70 cm long
including its tail.

A low-slung, long-bodied animal with a long, conical, pink-tipped snout, naked black
ears, black eyes in dusky rings on a creamy-yellow face with a dark stripe down the
forehead, grizzled black-and-grey fur (long white-tipped guard hairs over pale underfur),
black legs with grasping, spread toes and an opposable hind thumb, and a long naked
prehensile tail, black at the base and whitish-pink beyond.

Rebuilt 2026-12-28 (model-iterate) on nh_pal_quad (set eyes, nose pad, lips, cupped
ears) instead of nh_neo_quad's tube snout; colours after iNaturalist photos.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/didelphis_marsupialis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DidelphisMarsupialis.fbx
"""

import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_pal_quad as q  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

BLACK = (0.07, 0.065, 0.06)
GRIZZLE = (0.62, 0.60, 0.55)
CREAM = (0.87, 0.79, 0.57)
TAIL = (0.80, 0.70, 0.66)
EAR_SIZE = 0.36

SPEC = q.Spec(
    name="DidelphisMarsupialisRest" if REST else "DidelphisMarsupialis",
    rest=REST,
    length=0.4, shoulder=0.27, hip=0.31, width=0.085, depth=0.095, belly=1.05, arch=0.02,
    fore_r=0.027, hind_r=0.036, shin=0.65, foot="hand", foot_r=0.026, toes=5, hock=0.15, stride=0.05,
    neck_len=0.07, neck_angle=12, neck_r=0.06,
    head_len=0.16, head_w=0.42, head_h=0.4,
    muzzle="carnivore", snout=0.75, snout_r=(0.25, 0.09), snout_flat=0.95, snout_tilt=10,
    jaw=0.92, jaw_r=0.14,
    ear=0.0,                       # ears added black in more() (the builder paints cupped ears coat-coloured)
    eye=0.075, eye_pos=(0.26, -0.32, 0.13), eye_fwd=0.3, eye_style="set", eye_sink=0.3, lid=0.15,
    iris=(0.03, 0.03, 0.03), brow=0.2,
    nose_pad=0.9, nostrils=0.25, nostril_style="side", nose_col=(0.88, 0.55, 0.58),
    lip=0.01, lip_corner=-0.05, face_res=1,
    tail_len=0.78, tail_r=0.022, tail_angle=-20, tail_curl=-15,
    coat=(0.30, 0.29, 0.27), back=(0.18, 0.17, 0.16), pale=(0.70, 0.66, 0.55), pale_amt=0.6,
    voxel=0.0045, max_tris=12000, ground=(0.42, 0.44, 0.30),
)


_Base = q.Painter


class Painter(_Base):
    """Grizzled black/grey body, black legs, creamy face with dusky eye rings and a dark median
    forehead stripe, pink nose, tail black at the base and whitish-pink beyond."""

    def __call__(self, co, n):
        c = _Base.__call__(self, co, n)
        L, s = self.L, self.s
        p = Vector(co)
        # tail: distance along the tail polyline
        tp = self.tail_pts
        if tp and p.y > L.hp.y + s.depth * 0.6:
            best, bt = 1e9, 0.0
            m = len(tp) - 1
            for i in range(m):
                a, b = Vector(tp[i]), Vector(tp[i + 1])
                ab = b - a
                t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
                d = (p - (a + ab * t)).length
                if d < best:
                    best, bt = d, (i + t) / m
            if best < s.tail_r * 2.0:
                return nh.lerp(BLACK, TAIL, nh.smoothstep(0.22, 0.36, bt))
        if p.z < s.shoulder * 0.42:              # black legs and feet
            return nh.lerp(c, BLACK, 0.85)
        ql = L.local(p)
        if (p - L.head_c).length < s.head_len * (1.3 + s.snout) and ql.y < 0.25:
            c = nh.lerp(c, CREAM, nh.smoothstep(0.25, 0.0, ql.y))
            ex, ey, ez = s.eye_pos
            for sx in (-1, 1):
                d = Vector((ql.x - sx * ex, (ql.y - ey) * 0.6, ql.z - ez))
                c = nh.lerp(c, (0.16, 0.14, 0.12), 0.85 * (1 - nh.smoothstep(s.eye * 1.3, s.eye * 1.9, d.length)))
            if ql.z > 0.05 and ql.y > -0.55:   # dark median stripe up the forehead
                c = nh.lerp(c, (0.20, 0.18, 0.16), 0.8 * (1 - nh.smoothstep(0.03, 0.07, abs(ql.x))))
            tip = Vector(L.snout_pt(1.0))                 # pink nose and snout tip
            c = nh.lerp(c, s.nose_col, 1 - nh.smoothstep(0.08, 0.2, (ql - tip).length))
            return c
        g = 0.5 + 0.5 * noise.noise(p * 90.0)    # white-tipped guard hairs over the dark coat
        return nh.lerp(c, GRIZZLE, 0.55 * nh.smoothstep(0.35, 0.75, g) * nh.smoothstep(-0.2, 0.5, n.z))


q.Painter = Painter


class _EarL:
    """Layout shim so q.cup_ear draws a black ear (it paints the outside with s.coat)."""

    def __init__(self, L):
        self.L = L
        self.s = replace(L.s, ear=EAR_SIZE, ear_shape="round", ear_w=0.5, ear_cup=0.35, ear_turn=25,
                         ear_angle=35, ear_pos=(0.3, 0.12, 0.3), coat=BLACK, ear_inner=(0.16, 0.12, 0.12))

    def h(self, *a):
        return self.L.h(*a)

    def hv(self, *a):
        return self.L.hv(*a)


def more(mb, L, surf):
    for sx in (-1, 1):
        q.cup_ear(mb, _EarL(L), sx)


if __name__ == "__main__":
    q.main(SPEC, more=more)
