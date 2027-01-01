"""
Procedural Kryptobaatar dashzevegi (Late Cretaceous multituberculate, Djadokhta Formation,
Mongolia). Built with nh_pal_quad.py.

A mouse-sized multituberculate (djadochtatheriid), the "rodents" of the dinosaur age: about
15 cm long with the tail, skull about 3 cm. A short, broad, wedge-shaped head with wide cheek
arches, a blunt muzzle, a pair of procumbent gnawing incisors, small round ears and dark eyes
set high on the side; a compact body on semi-sprawling legs, big clawed hind feet (thought
to bound like a jerboa) and a long, thin, tapering tail. Warm grey-brown fur with a buff
belly (colours conjectural).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/kryptobaatar_dashzevegi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Kryptobaatar.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_pal_quad as q  # noqa: E402
import nh_pal_pillar as P  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402
from mathutils import Euler, Vector  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="KryptobaatarRest" if REST else "Kryptobaatar",
    rest=REST,
    length=0.30, shoulder=0.22, hip=0.255, width=0.085, depth=0.08, belly=1.05, arch=0.03,
    fore_r=0.024, hind_r=0.036, shin=0.6, foot="paw", foot_r=0.024, toes=5, hock=0.45, stride=0.04,
    neck_len=0.05, neck_angle=20, neck_r=0.07,
    head_len=0.19, head_w=0.42, head_h=0.36, snout=0.52, snout_r=(0.30, 0.125), snout_tilt=10,
    jaw=0.6, jaw_r=0.18,
    ear=0.0, eye=0.0, eye_pos=(0.36, -0.14, 0.17),
    tail_len=0.42, tail_r=0.018, tail_angle=-12, tail_curl=6,
    horns=[Horn(base=(0.022, -0.74, -0.22), direction=(0, -0.3, -1), length=0.08, radius=0.02, flat=0.7,
                color=(0.86, 0.62, 0.30), tip_color=(0.93, 0.74, 0.44))],
    coat=(0.50, 0.42, 0.33), back=(0.36, 0.29, 0.22), pale=(0.86, 0.78, 0.62), pale_amt=0.85,
    voxel=0.0055, max_tris=9000, ground=(0.62, 0.52, 0.38),
)

EAR_IN = (0.42, 0.28, 0.26)
EAR = dict(x=0.27, y=0.10, z=0.22, r=0.21)     # head-local base and size of the round pinna


def _ear_rot(sx):
    # pinna stands up and back, its open face turned forward and out
    return Euler((0.35, 0.0, sx * -0.55), "XYZ").to_matrix()


def extra(b, L):
    """Neck fill (no crease) and two small, upright, round pinnae (rodent-like)."""
    P.neck_fill(b, L)
    k = L.s.head_len
    for sx in (-1, 1):
        c = Vector(L.h(sx * EAR["x"], EAR["y"], EAR["z"] + EAR["r"] * 0.6))
        b.add(nh.ellipsoid(tuple(c), (EAR["r"] * 0.62 * k, EAR["r"] * 0.16 * k, EAR["r"] * 0.7 * k),
                           rotation=_ear_rot(sx)), L.s.coat)


def more(mb, L, surf):
    """Darker hollow on the front of each pinna, so the ear reads as a cup, not a disc."""
    k = L.s.head_len
    for sx in (-1, 1):
        c = Vector(L.h(sx * EAR["x"], EAR["y"], EAR["z"] + EAR["r"] * 0.6))
        n = _ear_rot(sx) @ Vector((0, -1, 0))
        mb.add(nh.ellipsoid(tuple(c + n * EAR["r"] * 0.13 * k + Vector((0, 0, EAR["r"] * 0.06 * k))),
                            (EAR["r"] * 0.45 * k, EAR["r"] * 0.05 * k, EAR["r"] * 0.52 * k),
                            rotation=_ear_rot(sx)), EAR_IN)
    # eyes: dark, set into the skin under a lid, high on the side of the broad skull
    for sx in (-1, 1):
        tgt = Vector(L.h(sx * 0.15, -0.24, 0.13))
        org = tgt + Vector((sx * 2.0, -0.3, 0.35))
        at, n = surf.hit(org, tgt - org)
        nh.eye(mb, at - n * 0.045 * k, n, 0.125 * k, L.s.coat, iris=(0.06, 0.04, 0.03), lid=False)
    # small, dark nose with nostrils at the tip of the blunt muzzle
    tip = Vector(L.h(*(L.snout_pt(1.0) + Vector(L.snout_dir()) * 1.0)))
    at, n = surf.hit(tip, Vector(L.h(*L.snout_pt(0.5))) - tip)
    r = L.s.snout_r[1] * k
    mb.add(nh.ellipsoid(tuple(at + Vector((0, 0, r * 0.15))), (r * 0.3, r * 0.12, r * 0.2), subdivisions=2),
           (0.30, 0.20, 0.18))


if __name__ == "__main__":
    q.main(SPEC, extra=extra, more=more)
