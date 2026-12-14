"""
Procedural Rhyniella praecursor for the map: a springtail (Collembola) from the Early
Devonian (Pragian, about 410 million years ago) Rhynie chert of Scotland - one of the
oldest hexapods known; only about 1-2 mm long.

A soft, elongate six-legged body: a head with short four-jointed antennae and small eye
patches, three thoracic and six abdominal segments, three pairs of short legs and,
folded under the abdomen, the springtail's jumping fork (furcula), held by a catch and
snapped down to fling the animal into the air. It lived in the damp litter and mats
around the hot springs, probably eating fungi, algae and decaying plant matter.

Built with nh_dev_arthro pieces. Colours are unknown; painted like many living springtails:
a matt grey-violet body mottled with dark pigment, a pale stripe down the back, pale segment
margins and a paler underside. Its surface carries what makes it read as an insect up close:
one continuous, slightly flattened segmented body with soft folds between the segments, a
coat of short backward-lying bristles (setae) with a few long sensory hairs at the rear and on
the head, a cluster of small black eyes (ocelli) on a dark patch each side of the head, claws
on the feet, the ventral tube (collophore) under the first abdominal segment, and the furcula
folded under the abdomen. A baked normal map (--bake, detail "shell") adds fine grain.

Usage:
  blender --background --python tools/blender/rhyniella_praecursor.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Rhyniella.fbx (Ground: pivot on the ground,
facing -Y).
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_dev_arthro as ar  # noqa: E402

NAME = "Rhyniella"

BODY = (0.40, 0.34, 0.46)      # grey-violet
PIGMENT = (0.16, 0.12, 0.20)   # dark mottling
PALE = (0.66, 0.62, 0.68)      # segment margins, the dorsal stripe
BELLY = (0.62, 0.58, 0.62)
DARK = (0.05, 0.04, 0.06)      # ocelli
EYE_PATCH = (0.12, 0.09, 0.14)
LEG = (0.56, 0.52, 0.60)
SETA = (0.60, 0.58, 0.64)

BASE = 0.075
SEED = 7
# segment boundaries along y (head end first): thorax 1-3, abdomen 1-6 (4 longest, 5-6 small)
SEGS = [-0.38, -0.30, -0.21, -0.12, -0.04, 0.04, 0.15, 0.25, 0.32, 0.38]
Z = BASE + 0.07


def seg_index(y):
    for k in range(len(SEGS) - 1):
        if y < SEGS[k + 1]:
            return k
    return len(SEGS) - 2


def body_radius(y):
    """Half-width of the trunk at y: thorax and first abdominal segments widest, tapering to
    a rounded rear; a soft fold at each segment boundary."""
    t = (y - SEGS[0]) / (SEGS[-1] - SEGS[0])
    # spindle like Isotoma: a narrow first thoracic collar, widening to abdominal 3-4,
    # then a rounded taper over 5-6
    r = 0.116 * (0.66 + 0.34 * nh.smoothstep(0.0, 0.62, t)) * (1.0 - 0.75 * nh.smoothstep(0.72, 1.0, t) ** 1.6)
    k = seg_index(y)
    a, b = SEGS[k], SEGS[k + 1]
    u = (y - a) / (b - a)
    # each segment bulges a little toward its rear edge, as tergites overlap the next one
    fold = 0.965 + 0.035 * math.sin(math.pi * min(1.0, u * 1.15))
    return r * fold


def body_color(co, n):
    k = seg_index(co.y)
    a, b = SEGS[k], SEGS[k + 1]
    u = (co.y - a) / (b - a)
    # dark pigment blotches, broken up so they don't look painted on
    blot = noise.noise(Vector((co.x * 22, co.y * 14, co.z * 22)) + Vector((3.1, 1.7, 0.4)))
    c = nh.lerp(BODY, PIGMENT, nh.smoothstep(0.0, 0.35, blot) * 0.85)
    # a darker band along each flank, the pale dorsal stripe
    side = abs(co.x) / max(1e-4, body_radius(co.y))
    c = nh.lerp(c, PIGMENT, 0.35 * nh.smoothstep(0.55, 0.85, side) * (1 - nh.smoothstep(0.9, 1.05, side)))
    c = nh.lerp(c, PALE, 0.75 * (1 - nh.smoothstep(0.012, 0.022, abs(co.x))) * nh.smoothstep(0.0, 0.5, n.z))
    # pale soft cuticle at the rear edge of each segment
    c = nh.lerp(c, PALE, 0.40 * nh.smoothstep(0.85, 0.97, u))
    # fine grain
    c = tuple(x * (0.9 + 0.2 * (0.5 + 0.5 * noise.noise(co * 160))) for x in c)
    # paler underside
    return nh.lerp(BELLY, c, nh.smoothstep(-0.55, 0.15, n.z))


def matte(base):
    return ar.glossy(base, gloss=0.05)


def bristle(mb, root, direction, length, r=0.0035, color=SETA):
    mb.add(nh.tube([root, root + direction.normalized() * length], [r, 0.0], sides=3, cap_start=False), color,
           smooth=False)


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()

    # the trunk: one continuous, slightly flattened tube with folds between segments
    ys = [SEGS[0] + (SEGS[-1] - SEGS[0]) * k / 90 for k in range(91)]
    pts = [Vector((0, y, Z - 0.028 * nh.smoothstep(0.05, 0.38, y))) for y in ys]
    radii = [body_radius(y) for y in ys]
    radii[-1] = 0.0
    radii[-2] *= 0.75
    mb.add(nh.tube(pts, radii, sides=16, cap_start=True, scale_xy=(1.0, 0.82)), body_color)

    # head: prognathous, a little narrower than the thorax, with a short mouth cone
    head = Vector((0, -0.44, BASE + 0.07))
    mb.add(nh.uv_ellipsoid(head, (0.096, 0.10, 0.08), 16, 10), body_color)
    mb.add(nh.uv_ellipsoid(head + Vector((0, -0.07, -0.035)), (0.035, 0.03, 0.025), 8, 5), matte(PALE))
    for s in (-1, 1):
        # eye patch with a cluster of ocelli
        patch = head + Vector((s * 0.062, -0.03, 0.03))
        mb.add(nh.uv_ellipsoid(patch, (0.026, 0.03, 0.016), 8, 4), EYE_PATCH)
        for k in range(6):
            a = k / 6 * math.tau
            o = patch + Vector((s * 0.008, math.cos(a) * 0.014, 0.008 + math.sin(a) * 0.008))
            mb.add(nh.uv_ellipsoid(o, (0.0065, 0.0065, 0.0055), 6, 3), DARK)
        # antennae: four segments, darker toward the tip, with a few fine hairs
        root = head + Vector((s * 0.035, -0.085, 0.035))
        # short, held forward and a little outward (Rhyniella's are about 1.5 head lengths)
        apts = [root, root + Vector((s * 0.025, -0.065, 0.025)), root + Vector((s * 0.05, -0.125, 0.03)),
                root + Vector((s * 0.072, -0.175, 0.018)), root + Vector((s * 0.088, -0.215, -0.002))]
        ar.jointed(mb, apts, [0.021, 0.018, 0.016, 0.014, 0.006], matte(BODY), matte(PALE), sides=7)
        for k in range(1, 4):
            q = apts[k]
            d = apts[k + 1] - apts[k]
            for sg in (-1, 1):
                bristle(mb, q + d * 0.5, d.normalized() + Vector((sg * 0.6, 0, 0.3)), 0.03, r=0.0022)

    # bristles over the back and flanks, lying back; long sensory hairs at the rear
    for _ in range(170):
        y = rng.uniform(SEGS[0] + 0.01, SEGS[-1] - 0.03)
        a = rng.uniform(-1.25, 1.25)                     # around the top, flank to flank
        r = body_radius(y)
        root = Vector((math.sin(a) * r * 0.98, y, Z + math.cos(a) * r * 0.82 * 0.98))
        out = Vector((math.sin(a), 0, math.cos(a)))
        bristle(mb, root, out * 0.45 + Vector((0, 1.0, 0)), rng.uniform(0.022, 0.04))
    for k in range(10):
        y = rng.uniform(0.2, 0.36)
        a = rng.uniform(-1.0, 1.0)
        r = body_radius(y)
        root = Vector((math.sin(a) * r, y, Z + math.cos(a) * r * 0.8))
        bristle(mb, root, Vector((math.sin(a) * 0.6, 0.7, 0.9)), rng.uniform(0.07, 0.11), r=0.003)
    for s in (-1, 1):
        bristle(mb, head + Vector((s * 0.04, 0.0, 0.06)), Vector((s * 0.4, -0.5, 1.0)), 0.06, r=0.003)

    # legs: short, three pairs, each foot with a claw
    for s in (-1, 1):
        # short legs under the thorax: feet close in, the body carried low
        for hy, reach in ((-0.34, -0.05), (-0.25, 0.01), (-0.16, 0.07)):
            ar.leg(mb, s, (0.055, hy, BASE + 0.03), reach, 0.145, BASE + 0.045, 0.017, matte(LEG), matte(PALE))
            foot = Vector((s * 0.145, hy + reach, 0.0))
            mb.add(nh.tube([foot + Vector((0, 0, 0.012)), foot + Vector((s * 0.02, -0.02, 0.0))], [0.006, 0.0], sides=4),
                   DARK, smooth=False)

    # ventral tube (collophore) under the first abdominal segment
    mb.add(nh.uv_ellipsoid((0, -0.02, BASE - 0.005), (0.022, 0.026, 0.03), 8, 5), matte(BELLY))
    # furcula folded forward under the abdomen
    base = Vector((0, 0.27, Z - 0.028 - 0.07))
    mb.add(nh.uv_ellipsoid(base, (0.034, 0.034, 0.02), 8, 4), matte(BELLY))   # manubrium
    for s in (-1, 1):   # dentes and mucro, reaching forward to the ventral tube
        mb.add(nh.tube([base, base + Vector((s * 0.022, -0.13, -0.012)), base + Vector((s * 0.026, -0.25, -0.012))],
                       [0.015, 0.011, 0.003], sides=6), matte(PALE))
    return ar.finish_ground(mb, NAME, BASE + 0.02, roughness=0.75)


if __name__ == "__main__":
    nh.run(build, NAME, **ar.GROUND_VIEWS)
