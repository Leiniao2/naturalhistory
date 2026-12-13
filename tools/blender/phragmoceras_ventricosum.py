"""
Procedural Phragmoceras ventricosum (a Silurian nautiloid, shell about 12-15 cm long,
from the Wenlock-Ludlow of Britain, Gotland and Bohemia) for map colonies.

A short, fat, curved shell (a breviconic cyrtocone), flattened from side to side: it
widens fast from a pointed, curved-down apex to a swollen ("ventricose") body chamber,
then narrows again at the mouth, which was pinched into a narrow slit with a rounded
opening at one end for the funnel - so only the tips of the arms could reach out.
Cream shell with brown growth bands, faint septal lines on the chambered part, short
arms and eyes at the aperture. Floated head-down near the sea floor.
Faces -Y (aperture), pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/phragmoceras_ventricosum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PhragmocerasVentricosum.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_orthocone as oc  # noqa: E402

NAME = "PhragmocerasVentricosum"
CREAM = (0.86, 0.78, 0.62)
BAND = (0.46, 0.28, 0.16)
SUTURE = (0.30, 0.20, 0.12)
FLESH = (0.58, 0.36, 0.30)
FLESH_LIGHT = (0.84, 0.66, 0.56)
SLIT = (0.10, 0.06, 0.05)


RHO0 = 0.40         # distance of the aperture centre from the coiling centre
DECAY = 0.36        # logarithmic-spiral decay per radian
TURN = math.radians(235)   # Phragmoceras is strongly curved, almost coiled (cyrtocone -> gyrocone)
TILT = 25.0         # life pose: aperture facing forward and down, phragmocone riding above


def centreline():
    """Aperture centre at the origin facing -Y; the shell runs back (+Y) and curls up (+Z) and
    forward over the body chamber along a logarithmic spiral, ending near its dorsum."""
    pts = []
    n = 60
    for i in range(n + 1):
        t = i / n
        th = t * TURN
        rho = RHO0 * math.exp(-DECAY * th)
        pts.append((Vector((0, rho * math.sin(th), RHO0 - rho * math.cos(th))), t))
    return pts


def radius(t):
    """Constricted aperture, swollen body chamber, then rapid taper to the apex."""
    th = t * TURN
    r = 0.29 * math.exp(-0.48 * th)
    if t < 0.16:
        r *= 0.62 + 0.38 * nh.smoothstep(0.0, 0.16, t) ** 0.7   # pinched aperture
    return r + 0.002


def build():
    mb = nh.MeshBuilder()
    cl = centreline()
    pts = [p for p, _ in cl]
    radii = [radius(t) for _, t in cl]
    radii[-1] = 0.0

    def col(co, n):
        k = min(range(len(pts)), key=lambda i: (pts[i] - co).length)
        t = cl[k][1]
        # transverse colour bands (Manda & Turek: Phragmoceras colour-pattern polymorphism)
        c = nh.lerp(CREAM, BAND, 0.7 * nh.smoothstep(0.4, 0.9, math.sin(t * 40.0 + co.x * 4)))
        if t > 0.30 and math.sin(t * 110.0) > 0.93:
            c = nh.lerp(c, SUTURE, 0.6)
        return c

    # laterally compressed: thinner in x than in the plane of coiling
    mb.add(nh.tube(pts, radii, sides=20, cap_start=False, scale_xy=(0.66, 1.0)), col)
    r0 = radii[0]
    # constricted aperture: a visor with a long vertical slit, opening up at both ends
    mb.add(nh.ellipsoid((0, 0.004, 0), (r0 * 0.66, 0.02, r0), subdivisions=3), CREAM)
    mb.add(nh.ellipsoid((0, -0.014, 0.0), (0.014, 0.012, r0 * 0.62), subdivisions=2), SLIT)
    mb.add(nh.ellipsoid((0, -0.014, r0 * 0.62), (0.03, 0.012, 0.03), subdivisions=2), SLIT)     # hyponomic end
    mb.add(nh.ellipsoid((0, -0.014, -r0 * 0.58), (0.045, 0.012, 0.04), subdivisions=2), SLIT)   # arm end
    oc.soft_body(mb, -0.02, 0.06, FLESH, FLESH_LIGHT, arms=8, arm_len=1.3, arm_r=0.10, eye_r=0.22,
                 spot=(0.40, 0.22, 0.18))
    obj = mb.to_object(NAME, roughness=0.45)
    rot = Matrix.Rotation(math.radians(TILT), 4, "X")
    for v in obj.data.vertices:
        v.co = rot @ v.co
    oc.centre(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, views=((35, 25), (-90, 8), (0, 85)))
