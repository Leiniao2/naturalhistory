"""
Procedural Coelurosauravus jaekeli (Late Permian weigeltisaurid, ~40 cm) gliding, for map
colonies.

One of the earliest gliding vertebrates: a slim, lizard-like reptile with a long tail and a
pair of gliding "wings" - skin membranes stretched over some two dozen long, slender rods
of dermal bone fanning out from each flank (not ribs, as in modern Draco lizards). The
back of the skull carries a frill of spiky bony points. Shown in a glide with the wings
spread flat and the legs splayed. Brown body with darker banding; the membranes are
orange-brown with dark rods and dark trailing edges.
Built with nh_per_tetra. Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/weigeltisaurus_jaekeli.py -- [--walk] [--render out.png]

Output: Assets/Resources/Models/Species/Coelurosauravus.fbx
--walk: CoelurosauravusWalk.fbx, the same animal (same size) walking on the ground: sprawling
lizard stance with the feet on the ground, wings folded - the rods swept back and laid along
the flanks so the membrane forms a narrow furled band over the sides, like a Draco at rest.
Pivot on the ground (feet at z = 0), centred on the bounds front-to-back like the gliding
model; the belly clears the ground (see walk_spec).
"""

import dataclasses
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_per_tetra as pt  # noqa: E402
from mathutils import Vector as V  # noqa: E402

ROD = (0.18, 0.12, 0.08)
WING = (0.78, 0.42, 0.16)
EDGE = (0.32, 0.14, 0.06)
FRILL = (0.42, 0.30, 0.18)
RODS = 20

WALK = "--walk" in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
LIFT = 0.0          # body-centre height above the ground (walk_spec sets it for the walking model)
WALK_LIFT = 0.075


def rod_end(sx, i):
    """Wing rods fan out from the flank (Pritchard et al. 2021 skeletal; Commons size diagram):
    the front rods stand out almost square to the body and are the longest, the rear ones
    sweep back progressively and shorten to about 40 %, so each wing is a broad, rounded
    sail whose trailing edge curves back to the hip. Span ~1.7 x snout-vent length."""
    t = i / (RODS - 1)
    y0 = -0.25 + 0.41 * t
    ang = math.radians(-3 + 44 * t ** 1.25)      # sweep back
    rise = nh.smoothstep(0.0, 0.22, t)
    ln = 0.58 * ((0.62 + 0.38 * rise) if t < 0.22 else (1.0 - 0.58 * ((t - 0.22) / 0.78) ** 1.15))
    base = V((sx * 0.055, y0, 0.012))
    return base, base + V((sx * ln * math.cos(ang), ln * math.sin(ang), 0.03 * ln / 0.58))


def folded_rod(spec, sx, i, steps=4):
    """A rod of the folded wing: as long as in the glide, but swept straight back from its
    base and laid along the flank, following the body; the front rods lie lowest, the back
    ones higher, so the closed fan forms a narrow band along the side and onto the tail."""
    t = i / (RODS - 1)
    base, tip = rod_end(sx, i)
    ln = (tip - base).length
    pts = []
    for k in range(steps):
        u = k / (steps - 1)
        y = base.y + ln * u * 0.96
        z, hw, hh, _x = pt.rows_at(spec.torso, y)
        # each rod keeps its own height up the flank (the closed fan): leading rod lowest
        phi = math.radians(12 + (-32 + 64 * t) * nh.smoothstep(0.0, 0.25, u))
        off = 0.006 + 0.003 * (i % 2) + 0.004 * (1 - u)      # pleats, standing off the skin
        pts.append(V((sx * (hw * math.cos(phi) + off), y, z + hh * math.sin(phi) + 0.002 * u)))
    return pts


def folded_wings(mb, spec):
    for sx in (1, -1):
        rods = [folded_rod(spec, sx, i) for i in range(RODS)]
        for a, b in zip(rods, rods[1:]):
            n = len(a)
            for k in range(n - 1):
                u = (k + 0.5) / (n - 1)
                col = nh.lerp(WING, EDGE, nh.smoothstep(0.55, 0.95, u))
                mb.add(pt.membrane([a[k], a[k + 1], b[k + 1], b[k]], 0.003), col, smooth=False)
        for pts in rods:
            n = len(pts)
            mb.add(nh.tube([p + V((0, 0, 0.002)) for p in pts],
                           [0.0028 - 0.0015 * k / (n - 1) for k in range(n)], sides=5), ROD)


def crisp(mb, spec):
    if WALK:
        folded_wings(mb, spec)
    for sx in (1, -1) if not WALK else ():
        outline = []
        for i in range(RODS):
            outline.append(rod_end(sx, i)[1])
        base_pts = [rod_end(sx, i)[0] for i in range(RODS)][::-1]
        poly = outline + base_pts
        if sx < 0:
            poly = poly[::-1]

        def wcol(co, n, sx=sx):
            r = abs(co.x)
            return nh.lerp(WING, EDGE, nh.smoothstep(0.40, 0.64, r + 0.2 * max(0.0, co.y)))
        mb.add(pt.membrane(poly, 0.005), wcol, smooth=False)
        for i in range(RODS):
            a, b = rod_end(sx, i)
            mb.add(nh.tube([a + V((0, 0, 0.004)), b + V((0, 0, 0.004))], [0.004, 0.0015], sides=5), ROD)
    frill(mb, spec)


def frill(mb, spec):
    """Horned cranial frill: a row of squamosal horns round each back corner of the skull,
    lengthening towards the rear and spreading out sideways and back, plus a pair of
    parietal horns on the skull roof - in top view a broad spiky shield behind the head."""
    for sx in (1, -1):
        for k in range(7):
            t = k / 6
            a = math.radians(-10 + 95 * t)            # from the cheek round to the skull roof
            base = V((sx * (0.030 + 0.012 * math.cos(a)), -0.455 + 0.05 * t, 0.012 + LIFT + 0.024 * math.sin(a)))
            ln = 0.022 + 0.030 * t
            d = V((sx * (0.75 - 0.35 * t), 0.55 + 0.35 * t, 0.15 + 0.35 * math.sin(a))).normalized()
            mb.add(pt.cone(base, base + d * ln, 0.0055 - 0.001 * t), FRILL, smooth=False)
        b = V((sx * 0.014, -0.415, 0.040 + LIFT))
        mb.add(pt.cone(b, b + V((sx * 0.012, 0.045, 0.014)), 0.006), FRILL, smooth=False)


SPEC = pt.Spec(
    name="Coelurosauravus",
    torso=[
        (-0.40, 0.0, 0.040, 0.035),
        (-0.30, 0.0, 0.060, 0.045),
        (-0.10, 0.0, 0.068, 0.045),
        (0.10, 0.0, 0.060, 0.042),
        (0.20, 0.0, 0.040, 0.033),
        (0.45, 0.0, 0.022, 0.019),
        (0.80, 0.0, 0.010, 0.009),
        (1.00, 0.0, 0.0, 0.0),
    ],
    head=[
        (-0.38, 0.012, 0.045, 0.035),
        (-0.46, 0.012, 0.040, 0.030),
        (-0.54, 0.004, 0.026, 0.020),
        (-0.59, 0.0, 0.0, 0.0),
    ],
    fore=pt.Limb(y=-0.28, z=-0.01, x=0.045, upper=0.07, lower=0.07, sprawl=1.0, r=0.012, grounded=False,
                 foot=(0.012, 0.016, 0.005), toe_len=0.02, toe_r=0.003, claw=0.0),
    hind=pt.Limb(y=0.17, z=-0.01, x=0.04, upper=0.08, lower=0.08, sprawl=1.0, r=0.015, grounded=False,
                 foot=(0.013, 0.018, 0.005), toe_len=0.025, toe_r=0.0035, claw=0.0),
    eye=(0.032, -0.47, 0.022, 0.011),
    back=(0.32, 0.22, 0.14), flank=(0.44, 0.32, 0.20), belly=(0.80, 0.70, 0.54), mark=(0.15, 0.10, 0.06),
    pattern="bands", pattern_freq=30.0, pattern_amount=0.55,
    crisp=crisp, pivot="centre", voxel=0.0045, max_tris=5000,
    preview=dict(views=((35, 30), (0, 80), (-90, 8))),
)



def walk_spec(spec, name):
    """The walking model: the glide spec raised onto grounded, sprawling legs (same body and
    limb sizes), the tail drooping a little, the wings folded (crisp -> folded_wings)."""
    global LIFT
    LIFT = WALK_LIFT

    def up(rows):
        return [(r[0], r[1] + LIFT - 0.03 * nh.smoothstep(0.35, 1.0, r[0])) + tuple(r[2:]) for r in rows]
    x, y, z, r = spec.eye
    return dataclasses.replace(
        spec, name=name, torso=up(spec.torso), head=up(spec.head), eye=(x, y, z + LIFT, r),
        fore=dataclasses.replace(spec.fore, z=spec.fore.z + LIFT, grounded=True, sprawl=1.0, swing=-0.01),
        hind=dataclasses.replace(spec.hind, z=spec.hind.z + LIFT, grounded=True, sprawl=1.0, swing=0.01),
        max_tris=spec.max_tris - 1000,    # the folded wing costs more triangles than the spread one
        pivot="ground", preview=dict(views=((35, 22), (-90, 6), (25, 65), (0, 8))))


def walk_main(spec):
    """Build / export / preview the walking model. Pivot on the ground (feet at z = 0) and,
    since the game swaps it with the gliding model on one transform, centred front-to-back
    and side-to-side on its bounds like the gliding model, so the bodies line up."""
    build = pt.build_fn(spec)

    def build_walk():
        obj = build()
        vs = obj.data.vertices
        cx = (min(v.co.x for v in vs) + max(v.co.x for v in vs)) / 2
        cy = (min(v.co.y for v in vs) + max(v.co.y for v in vs)) / 2
        for v in vs:
            v.co.x -= cx
            v.co.y -= cy
        return obj
    nh.run(build_walk, spec.name, ground=(0.42, 0.36, 0.26), **spec.preview)


if __name__ == "__main__":
    if WALK:
        walk_main(walk_spec(SPEC, "CoelurosauravusWalk"))
    else:
        pt.main(SPEC)
