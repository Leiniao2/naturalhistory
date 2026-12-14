"""
Procedural Yi qi (Middle-Late Jurassic scansoriopterygid theropod, Hebei, China) for map colonies.

A pigeon-sized feathered dinosaur that glided on bat-like membrane wings: the skin
stretched between its very long third finger and a long rod-like wrist bone (the
styliform element) unique among dinosaurs. Short, blunt head with a few forward teeth,
a body covered in dark filament-like feathers, a short tail and trailing legs. Dark
brown fuzz with a paler face, thin tan-brown membranes with the finger bones showing.
Built with nh_jur_flyer. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/yi_qi.py -- [--walk] [--render out.png]

Output: Assets/Resources/Models/Species/YiQi.fbx
--walk: YiQiWalk.fbx, the same animal (same body, built from the same spine rings) standing
bipedally on its hind legs: neck raised, tail held level, arms tucked bird-like against the
flanks (upper arm back, forearm forward) with the long third finger, the second finger and
the styliform rod swept back alongside the body and the membrane furled between them into a
narrow band. Pivot on the ground (feet at z = 0); only the legs reach below WALK_HIP
(species.json mapHip).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_flyer as fl  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

FUZZ = (0.20, 0.15, 0.12)
MEM = (0.40, 0.30, 0.22)
BONE = (0.24, 0.18, 0.14)

WRIST = (0.22, -0.1, 0.0)


def fuzz(co, n, c):
    m = noise.noise((co.x * 60, co.y * 120, co.z * 60))
    if co.y < -0.2:
        c = nh.lerp(c, (0.50, 0.40, 0.32), 0.5)
    return tuple(v * (1 + 0.2 * m) for v in c)


def extras(spine):
    fused, crisp = [], []
    # fingers and the styliform rod splaying from the wrist
    for tip in ((0.5, -0.12, 0.0), (0.42, 0.02, 0.0), (0.3, 0.12, 0.0)):
        for sx in (1, -1):
            a = Vector((sx * WRIST[0], WRIST[1], WRIST[2] + WRIST[0] * 0.08))
            b = Vector((sx * tip[0], tip[1], tip[2] + tip[0] * 0.08))
            crisp.append((nh.tube([a, b], [0.006, 0.0025], sides=5), BONE))
    # small forward teeth
    for sx in (1, -1):
        b = Vector((sx * 0.009, -0.27, -0.004))
        crisp.append((kit.cone(b, b + Vector((0, -0.003, -0.006)), 0.0022, sides=4), kit.TOOTH))
    return fused, crisp


SPEC = fl.Spec(
    name="YiQi",
    # short, fuzzy tail; thick feathered neck; a short, deep, blunt skull (scansoriopterygid)
    rows=[(0, 0.21, 0.004, 0, 0), (0, 0.17, 0.004, 0.012, 0.011), (0, 0.09, 0.002, 0.033, 0.032),
          (0, 0.0, 0.0, 0.056, 0.052), (0, -0.1, 0.008, 0.052, 0.05), (0, -0.15, 0.014, 0.038, 0.04),
          (0, -0.188, 0.024, 0.032, 0.036), (0, -0.218, 0.032, 0.034, 0.042), (0, -0.242, 0.026, 0.027, 0.036),
          (0, -0.262, 0.014, 0.016, 0.026), (0, -0.276, 0.004, 0.009, 0.016), (0, -0.29, -0.004, 0, 0)],
    paint=kit.paint(back=FUZZ, flank=(0.30, 0.23, 0.18), belly=(0.55, 0.46, 0.38), extra=fuzz, mottle=0.0),
    # leading edge along the arm to the long third finger, then a scalloped (bat-like) trailing
    # edge sagging between the finger tips, the styliform rod and the flank
    wing=[(0.03, -0.09), (0.12, -0.1), (0.22, -0.1), (0.36, -0.115), (0.5, -0.12), (0.455, -0.075),
          (0.43, -0.035), (0.42, 0.02), (0.37, 0.035), (0.33, 0.07), (0.3, 0.12), (0.22, 0.085),
          (0.15, 0.065), (0.09, 0.06), (0.04, 0.05)],
    wing_color=lambda co, n: nh.lerp(MEM, (0.40, 0.30, 0.22), nh.smoothstep(0.2, 0.5, abs(co.x))),
    arm=[(0.02, -0.08, 0.0), (0.12, -0.1, 0.0), (0.22, -0.1, 0.0)], arm_r=[0.02, 0.012, 0.008],
    legs=[(0.03, 0.04, -0.015), (0.07, 0.11, -0.025), (0.09, 0.17, -0.025)], leg_r=[0.018, 0.01, 0.006],
    eye=(0.025, -0.232, 0.044), eye_r=0.0105, eye_color=(0.30, 0.20, 0.10),
    extras=extras,
)

WALK = "--walk" in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
LIFT = 0.185        # body axis height above the ground at the hips in the walking pose
WALK_HIP = 0.11    # below this height only the legs reach: the shader's hips


def walk_lift(y):
    """Body axis height in the walking pose: level at the hips, the neck rising to a raised
    head, the short tail tilted a little up."""
    return (LIFT + 0.05 * nh.smoothstep(-0.11, -0.22, y) + 0.03 * nh.smoothstep(0.05, 0.26, y)
            + 0.02 * nh.smoothstep(0.05, -0.12, y))  # chest carried a little high, bird-like


def walk_arm(sx):
    """Shoulder, elbow, wrist of the tucked arm (right side for sx = 1)."""
    return (Vector((sx * 0.03, -0.085, walk_lift(-0.085) + 0.004)), Vector((sx * 0.068, 0.0, LIFT - 0.002)),
            Vector((sx * 0.066, -0.085, walk_lift(-0.085) + 0.012)))


# the folded fingers / styliform rod: (length as in the glide, offset of the tip from the wrist
# direction: outward, up), front to back of the furled wing
FOLDED = ((0.25, -0.10, 0.012), (0.21, -0.09, 0.0), (0.215, -0.11, -0.012))


def build_walk():
    rows = [(x, y, z + walk_lift(y), hw, hh) for x, y, z, hw, hh in SPEC.rows]
    spine = kit.Spine(rows, steps=4)
    fused = [(spine.mesh(sides=16), (0.5,) * 3)]
    claws = []
    for sx in (1, -1):
        # hind leg: thigh forward to the knee, shin back to the ankle, foot down to the toes
        # long, slender hind legs (Headden skeletal: hip at about half the standing height)
        leg = [(sx * 0.034, 0.04, LIFT - 0.012), (sx * 0.046, -0.012, 0.118), (sx * 0.047, 0.07, 0.056),
               (sx * 0.047, 0.036, 0.006)]
        fused.append((kit.limb(leg, [0.022, 0.013, 0.0075, 0.0065], sides=8, steps=2), (0.5,) * 3))
        fused.append((nh.ellipsoid(leg[1], (0.012,) * 3, subdivisions=2), (0.5,) * 3))  # knee
        toes, cl = kit.bird_foot((sx * 0.047, 0.036, 0.006), sx, 0.03, 0.005, spread=0.45)
        fused += [(t, (0.5,) * 3) for t in toes]
        claws += cl
        sh, el, wr = walk_arm(sx)
        fused.append((kit.limb([sh, el, wr], [0.014, 0.01, 0.007], sides=8), (0.5,) * 3))
    body = kit.fuse_parts(fused, SPEC.voxel, SPEC.max_tris, smooth=4)
    mb = nh.MeshBuilder()
    mb.add(body, SPEC.paint)
    ex, ey, ez = SPEC.eye
    kit.eyes(mb, (ex, ey, ez + walk_lift(ey)), SPEC.eye_r, iris=SPEC.eye_color)
    kit.claws(mb, claws)
    for sx in (1, -1):
        b = Vector((sx * 0.009, -0.268, walk_lift(-0.268) - 0.002))
        mb.add(kit.cone(b, b + Vector((0, -0.003, -0.006)), 0.0022, sides=4), kit.TOOTH, smooth=False)
        sh, el, wr = walk_arm(sx)
        tips = []
        for ln, out, up in FOLDED:
            d = Vector((sx * out, 1.0, up)).normalized()
            tips.append(wr + d * ln)
            mb.add(nh.tube([wr, tips[-1]], [0.005, 0.002], sides=5), BONE, smooth=False)
        # the furled membrane: narrow pleats between the folded bones, and from the rearmost
        # (the styliform rod) in to the flank behind the elbow
        flank = Vector((sx * 0.05, 0.06, LIFT - 0.03))  # membrane hangs below the folded arm
        pieces = [[wr, tips[0], tips[1]], [wr, tips[1], tips[2]], [el, wr, tips[2], flank]]
        for pts in pieces:
            mb.add(tt.panel(pts if sx > 0 else list(reversed(pts)), 0.003), SPEC.wing_color, smooth=False)
    obj = kit.finish(mb, "YiQiWalk", pivot="none")
    zs = [v.co.z for v in obj.data.vertices]
    print(f"YiQiWalk: height {max(zs) - min(zs):.3f}, mapHip {(WALK_HIP - min(zs)) / (max(zs) - min(zs)):.3f}")
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    if WALK:
        nh.run(build_walk, "YiQiWalk", ground=(0.48, 0.40, 0.30), views=((35, 22), (-90, 6), (25, 65), (0, 8)))
    else:
        nh.run(lambda: fl.build(SPEC), "YiQi", **fl.PREVIEW)
