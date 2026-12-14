"""
Procedural Schinderhannes bartelsi for the map: a radiodont from the Early Devonian
(Emsian, about 400 million years ago) Hunsrück Slate of Germany, about 10 cm long - a
late survivor of the group of Anomalocaris, some 100 million years after its Cambrian
relatives.

A big head with large, bulging eyes on short stalks and a round, plated mouth
underneath; a pair of large grasping frontal appendages, each segment carrying a long,
inward-pointing spine, held curled under the front of the head; a short, segmented
trunk with a single pair of big, wing-like triangular swimming flaps just behind the
head (unlike the rows of flaps of Cambrian radiodonts); and a long, thin tail spine.

Built with nh_edicam.py helpers (as amplectobelua_symbrachiata.py). Colours are
unknown: dusky grey-violet with paler flap edges. Faces -Y, pivot at the body centre
(Swim).

Usage:
  blender --background --python tools/blender/schinderhannes_bartelsi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Schinderhannes.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_foil as nf  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "Schinderhannes"

BODY = (0.40, 0.36, 0.42)
BODY_DARK = (0.22, 0.19, 0.24)
BELLY = (0.70, 0.64, 0.66)
HEAD = (0.46, 0.40, 0.46)
FLAP = (0.48, 0.42, 0.48)
FLAP_EDGE = (0.82, 0.76, 0.74)
APP = (0.62, 0.46, 0.36)
SPINE = (0.92, 0.84, 0.70)
MOUTH = (0.80, 0.70, 0.60)
EYE = (0.10, 0.08, 0.07)
EYE_SHINE = (0.50, 0.48, 0.50)

Y_HEAD = -0.36          # head centre
Y0, Y1, SEG = -0.16, 0.30, 11   # trunk


def width(t):
    return 0.16 * (1 - 0.70 * t ** 1.3) + 0.012


def wing(sx):
    """Big lateral swimming flap (Pates et al. 2021 diagram): a broad root at the head-trunk
    boundary narrowing into a long, slightly swept and drooping strap with a rounded point;
    span each side about 0.42 of total length. Aerofoil section (nh_foil.foil)."""
    st = [(0.0, 0.0, 0.24), (0.08, 0.02, 0.15), (0.20, 0.035, 0.115), (0.45, 0.055, 0.105),
          (0.62, 0.075, 0.10), (0.70, 0.085, 0.098)]
    return nf.foil((sx * 0.08, Y0 - 0.07, 0.0), (0, 1, 0), (sx, 0.10, -0.10), st, 0.022,
                   rows=16, nc=8)


def fluke(sx):
    """Rounded tail-fan blade on the last trunk segment, angled out and back."""
    st = [(0.0, 0.0, 0.10), (0.05, -0.015, 0.14), (0.13, -0.01, 0.15), (0.20, 0.02, 0.12), (0.25, 0.05, 0.07), (0.27, 0.07, 0.035)]
    return nf.foil((sx * 0.03, Y1 - 0.08, -0.005), (0, 1, 0), (sx, 0.75, 0.0), st, 0.014, rows=12, nc=6)


def flap_color(co, n):
    r = abs(co.x)
    c = nh.lerp(FLAP, FLAP_EDGE, nh.smoothstep(0.35, 0.75, r))
    # faint radiating veins (strengthening rays)
    a = math.atan2(co.y - (Y0 + 0.04), r - 0.07)
    c = nh.lerp(c, BODY_DARK, 0.35 * (1 - nh.smoothstep(0.0, 0.35, abs(math.sin(a * 9.0)))) * nh.smoothstep(0.1, 0.2, r))
    return c


def appendage(mb, sx):
    """Frontal appendage: reaches forward from under the head then curls down and back,
    each podomere with a long spine pointing inward/backward (toward the mouth)."""
    ctrl = [(0.05, -0.47, -0.05), (0.07, -0.58, -0.02), (0.09, -0.70, -0.03), (0.10, -0.79, -0.08),
            (0.09, -0.82, -0.15), (0.07, -0.78, -0.21), (0.05, -0.70, -0.24), (0.03, -0.62, -0.23),
            (0.02, -0.56, -0.19)]
    pts = [Vector((sx * x, -0.47 + (y + 0.47) * 0.85, -0.05 + (z + 0.05) * 0.85)) for x, y, z in ctrl]
    n = len(pts)
    radii = [0.032 * (1 - 0.55 * i / (n - 1)) for i in range(n)]
    radii[-1] = 0.006
    mb.add(nh.tube(pts, radii, sides=7), APP)
    for i in range(1, n - 1):
        p = pts[i]
        mb.add(nh.ellipsoid(p, (radii[i] * 1.12,) * 3, subdivisions=1), BODY_DARK)
        d = (pts[i + 1] - pts[i - 1]).normalized()
        # spine perpendicular to the appendage, toward the inside of the curl, angled inward
        to_centre = (Vector((sx * 0.06, -0.67, -0.12)) - p)
        sp_dir = (to_centre - d * to_centre.dot(d)).normalized()
        sp_dir.x -= sx * 0.35
        L = 0.06 + 0.05 * math.sin(math.pi * i / (n - 1))
        mb.add(ec.spike(p, p + sp_dir.normalized() * L, r=radii[i] * 0.35, sides=4), SPINE, smooth=False)


def build():
    mb = nh.MeshBuilder()
    # trunk: short, segmented, tapering into the tail spine
    mb.add(ec.segmented_trunk(Y0 - 0.04, Y1, SEG, width, flat=0.5, sides=16, tip=0.012),
           ec.banded(BODY, BODY_DARK, BELLY, Y0 - 0.04, (Y1 - Y0 + 0.04) / SEG, amount=0.6))
    # long thin tail spine
    mb.add(nh.tube([(0, Y1 - 0.02, 0.0), (0, Y1 + 0.16, 0.008), (0, Y1 + 0.32, 0.015), (0, Y1 + 0.46, 0.02)],
                   [0.018, 0.012, 0.007, 0.0], sides=8), BODY_DARK)
    # head: big rounded capsule with a dorsal sclerite
    mb.add(nh.uv_ellipsoid((0, Y_HEAD, 0.0), (0.15, 0.20, 0.11), segments=18, rings=10),
           lambda co, n: nh.lerp(BELLY, HEAD, nh.smoothstep(-0.5, 0.2, n.z)))
    mb.add(nh.uv_ellipsoid((0, Y_HEAD - 0.02, 0.07), (0.10, 0.15, 0.05), segments=14, rings=6),
           lambda co, n: nh.lerp(BODY_DARK, HEAD, nh.smoothstep(0.5, 0.95, n.z)))
    # round mouth under the head: a ring of plates
    mc = Vector((0, Y_HEAD - 0.06, -0.105))
    for k in range(12):
        a = k / 12 * math.tau
        p = mc + Vector((math.cos(a) * 0.045, math.sin(a) * 0.045, 0))
        mb.add(nh.ellipsoid(p, (0.018, 0.018, 0.010), subdivisions=1), MOUTH)
    mb.add(nh.ellipsoid(mc + Vector((0, 0, -0.003)), (0.022, 0.022, 0.006), subdivisions=1), EYE)
    for sx in (-1, 1):
        mb.add(wing(sx), flap_color)
        mb.add(fluke(sx), FLAP)
        appendage(mb, sx)
        # large oval compound eyes, near-sessile on short thick stalks at the front corners
        e0 = Vector((sx * 0.11, Y_HEAD - 0.07, 0.03))
        e1 = e0 + Vector((sx * 0.03, -0.015, 0.01))
        mb.add(nh.tube([e0, e1], [0.045, 0.04], sides=10), HEAD)
        mb.add(nh.uv_ellipsoid(tuple(e1 + Vector((sx * 0.025, -0.005, 0.0))), (0.045, 0.075, 0.05), 14, 10),
               lambda co, n: nh.lerp(EYE, EYE_SHINE, 0.7 * max(0.0, n.dot(Vector((-0.3, -0.4, 0.86)))) ** 8))
    return ec.centre(mb.to_object(NAME, roughness=0.45))


if __name__ == "__main__":
    ec.export(build, NAME)
