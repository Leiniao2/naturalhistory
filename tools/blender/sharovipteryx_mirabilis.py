"""
Procedural Sharovipteryx mirabilis (Middle-Late Triassic gliding archosauromorph, ~25 cm)
for map colonies (Swarm style, shown gliding).

A tiny reptile from the Madygen Formation of Kyrgyzstan with the strangest wings of any
glider: a skin membrane stretched mainly between its very long hind legs and the base of
its long tail, making it a living delta wing, with perhaps a small front membrane by the
short forelimbs. A small head with a long, slender neck. Built with the shared Triassic
tetrapod recipe (nh_tri_tetrapod.py) in a spread-eagled gliding pose, plus thin membrane
panels. Painted brown with a pale belly; the membrane warm orange-brown with darker
edges (speculative). Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/sharovipteryx_mirabilis.py -- [--walk] [--render out.png]

Output: Assets/Resources/Models/Species/Sharovipteryx.fbx
--walk: SharovipteryxWalk.fbx, the same animal (same body size) walking on the ground on all
fours: the short forelimbs sprawled, the very long hind legs folded grasshopper-like with the
knees raised beside the hips, the hind membrane furled into a narrow fold between thigh, shin
and tail base, the front membrane folded against the neck. Neck raised, tail held out level at
hip height with a slight sideways curve. Pivot on the ground (feet at z = 0); only the legs
reach below WALK_HIP (species.json mapHip, see walk_spec).
"""

import dataclasses
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402
from mathutils import Vector  # noqa: E402

MEMBRANE = (0.72, 0.44, 0.22)
EDGE = (0.30, 0.18, 0.10)

AXIS = [
    # holotype PIN 2584/8 (Wikipedia): skull 1.9 cm, neck 2.5 cm, shoulder-pelvis 3.5 cm,
    # femur 3.4 cm, tibia 3.8 cm, total ~22-25 cm with the long tail
    (-1.00, 0.0, 0.005, 0.005),
    (-0.965, 0.0, 0.020, 0.016),
    (-0.91, 0.0, 0.030, 0.024),
    (-0.86, 0.0, 0.032, 0.027),
    (-0.81, 0.0, 0.019, 0.017),
    (-0.70, 0.0, 0.020, 0.019),
    (-0.60, 0.0, 0.036, 0.031),
    (-0.46, 0.0, 0.052, 0.042),
    (-0.32, 0.0, 0.050, 0.040),
    (-0.20, 0.0, 0.034, 0.028),
    (-0.10, 0.0, 0.024, 0.020),
    (0.20, 0.0, 0.017, 0.014),
    (0.60, 0.0, 0.010, 0.009),
    (1.00, 0.0, 0.002, 0.002),
]

HIND = tt.Limb(pts=[(0.035, -0.20, 0.0), (0.33, -0.11, 0.01), (0.68, 0.03, 0.0), (0.73, 0.06, 0.0)],
               radii=[0.022, 0.014, 0.010, 0.008], toes=5, toe_len=0.05, toe_r=0.004, toe_spread=60,
               toe_yaw=125, toe_drop=0.0, claws=False)
FORE = tt.Limb(pts=[(0.03, -0.56, 0.0), (0.09, -0.60, -0.01), (0.12, -0.66, -0.01), (0.13, -0.68, -0.01)],
               radii=[0.012, 0.009, 0.007, 0.006], toes=4, toe_len=0.025, toe_r=0.0035, toe_spread=60,
               toe_yaw=20, toe_drop=0.0, claws=False)


def membranes(mb, surf, spec):
    for sx in (1, -1):
        hip, knee, ankle, foot = tt.limb_chain(HIND, sx)
        out = [hip + Vector((0, 0.02, 0)), knee, ankle, foot + Vector((sx * 0.02, 0.03, 0)),
               Vector((sx * 0.50, 0.22, 0)), Vector((sx * 0.26, 0.40, 0)), Vector((sx * 0.012, 0.56, 0)),
               Vector((sx * 0.012, -0.05, 0))]

        def col(co, _n):
            d = abs(co.x) / 0.72
            return nh.lerp(MEMBRANE, EDGE, nh.smoothstep(0.65, 0.95, d) * 0.7 + 0.3 * nh.smoothstep(0.3, 0.5, co.y))
        mb.add(tt.panel(out if sx > 0 else list(reversed(out)), 0.006), col)
        # small front membrane between forelimb and neck
        sh, el, wr, hd = tt.limb_chain(FORE, sx)
        mb.add(tt.panel([sh, el, wr, Vector((sx * 0.01, -0.70, 0)), Vector((sx * 0.01, -0.56, 0))], 0.004), col)


SPEC = tt.TetrapodSpec(
    name="Sharovipteryx",
    axis=AXIS,
    limbs=[HIND, FORE],
    voxel=0.007, max_tris=7000,
    pivot="centre",
    scale_bump=0.0008, scale_freq=80.0,
    mouth=(-0.995, -0.89, -0.004, -0.002, 0.002),
    eyes=(-0.885, 0.008, 0.012, (0.85, 0.60, 0.15)),
    back=(0.32, 0.22, 0.14), flank=(0.50, 0.36, 0.22), belly=(0.86, 0.78, 0.62),
    pattern=("bands", (0.18, 0.12, 0.07), 30.0, 0.6, 0.0, 1.0),
    post=membranes,
)

WALK = "--walk" in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
LIFT = 0.12          # trunk axis height above the ground in the walking pose
WALK_HIP = 0.058     # below this height (before grounding) only the legs reach: the shader's hips


def walk_z(y):
    """Height of the body axis along it in the walking pose: trunk level, neck rising to a
    raised head, tail held out level and rising a little toward the tip."""
    neck = nh.smoothstep(-0.56, -0.84, y) * 0.085
    tail = nh.smoothstep(0.0, 1.0, y) * 0.04
    return LIFT + neck + tail


def walk_x(y):
    """A gentle sideways curve of the tail."""
    return 0.09 * nh.smoothstep(0.15, 1.0, y) ** 1.5


WALK_AXIS = [(y, z + walk_z(y), hw, hh, walk_x(y)) for y, z, hw, hh in AXIS]

# hind legs folded: thigh out to a knee raised beside the hip, shin down and back to a foot
# planted behind the hip (as long as the glide's legs)
WALK_HIND = dataclasses.replace(
    HIND, pts=[(0.035, -0.20, LIFT - 0.005), (0.18, -0.08, 0.225), (0.22, 0.18, 0.016), (0.23, 0.20, 0.006)],
    toe_yaw=150, toe_spread=70, toe_drop=0.003)
# short forelimbs sprawled: upper arm out sideways, forearm down to a hand on the ground
WALK_FORE = dataclasses.replace(
    FORE, pts=[(0.03, -0.56, LIFT - 0.004), (0.085, -0.575, LIFT - 0.03), (0.10, -0.61, 0.012), (0.105, -0.625, 0.005)],
    toe_yaw=15, toe_drop=0.003)


def folded_membranes(mb, surf, spec):
    for sx in (1, -1):
        hip, knee, ankle, foot = tt.limb_chain(WALK_HIND, sx)
        tail = Vector((sx * (0.02 + walk_x(0.16)), 0.16, walk_z(0.16)))

        def col(co, _n, hip=hip):
            d = (co - hip).length / 0.3
            return nh.lerp(MEMBRANE, EDGE, 0.2 + 0.7 * nh.smoothstep(0.3, 1.0, d))
        # the furled hind membrane: a narrow pleated band trailing behind the thigh and the top
        # of the shin, and a small web from the thigh back to the tail base
        back = Vector((0, 1, -0.25)).normalized()
        thigh = [hip.lerp(knee, t) for t in (0.1, 0.4, 0.7, 0.97)]
        shin = [knee.lerp(ankle, t) for t in (0.0, 0.15, 0.3)]
        for k, (dz, w) in enumerate(((0.0, 1.0), (0.008, 0.7))):
            pts = [p + back * 0.016 * w + Vector((0, 0, dz)) for p in thigh + shin[1:]]
            hw = [0.012 * w, 0.017 * w, 0.017 * w, 0.015 * w, 0.011 * w, 0.006 * w]
            mb.add(tt.ribbon(pts, hw, back, 0.003), col, smooth=False)
        web = [hip + Vector((0, 0.01, 0.01)), hip.lerp(knee, 0.45) + back * 0.02, tail]
        mb.add(tt.panel(web if sx > 0 else list(reversed(web)), 0.003), col, smooth=False)
        # front membrane folded against the side of the neck
        sh, el, wr, hd = tt.limb_chain(WALK_FORE, sx)
        neck = Vector((sx * 0.032, -0.66, walk_z(-0.66) - 0.004))
        out = [sh + Vector((sx * 0.004, 0, 0.012)), el + Vector((0, 0.0, 0.012)), neck]
        mb.add(tt.panel(out if sx > 0 else list(reversed(out)), 0.003), col, smooth=False)


def walk_spec(spec, name):
    """The walking model: the glide spec's body reposed (same sections, so the same size),
    standing on folded legs with the membranes furled."""
    my, mg, mz0, mz1, md = spec.mouth
    hz = walk_z(-0.9)
    ey, ez, er, ec = spec.eyes
    return dataclasses.replace(
        spec, name=name, axis=WALK_AXIS, limbs=[WALK_HIND, WALK_FORE], pivot="ground",
        mouth=(my, mg, mz0 + hz, mz1 + hz, md), eyes=(ey, ez + walk_z(ey), er, ec), post=folded_membranes)


if __name__ == "__main__":
    if WALK:
        tt.run(walk_spec(SPEC, "SharovipteryxWalk"), ground=(0.48, 0.40, 0.30),
               views=((35, 22), (-90, 6), (25, 65), (0, 8)))
    else:
        tt.run(SPEC, views=((35, 35), (-90, 6), (10, 80)), background=(0.45, 0.62, 0.78))
