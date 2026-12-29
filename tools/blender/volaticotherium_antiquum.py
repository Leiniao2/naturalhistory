"""
Procedural Volaticotherium antiquum (Middle-Late Jurassic Daohugou beds, Inner Mongolia)
for map colonies.

A squirrel-sized eutriconodont mammal, the earliest known gliding mammal: a furry skin
membrane (patagium) stretched between its long front and hind limbs, preserved with hair
impressions, and a long, flattened tail used as a stabiliser. Pointed snout, large eyes,
small ears. Grey-brown fur, paler belly, a darker membrane edge. Built with nh_jur_flyer,
gliding with the membrane spread. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/volaticotherium_antiquum.py -- [--walk] [--render out.png]

Output: Assets/Resources/Models/Species/Volaticotherium.fbx
--walk: VolaticotheriumWalk.fbx, the same animal (same body, built from the same spine rings)
walking on all fours: legs folded under the body, the patagium slack and gathered into a soft
fold along each flank between elbow and knee, the long tail arched up behind. Pivot on the
ground (paws at z = 0); only the legs reach below WALK_HIP (species.json mapHip).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_flyer as fl  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402
import nh_face_post as fp  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

FUR = (0.40, 0.34, 0.27)
EDGE = (0.20, 0.16, 0.12)


def fur(co, n, c):
    m = noise.noise((co.x * 50, co.y * 120, co.z * 50))
    return tuple(v * (1 + 0.15 * m) for v in c)


def mem(co, n):
    k = nh.smoothstep(0.24, 0.32, abs(co.x))
    c = nh.lerp(FUR, EDGE, k)
    m = noise.noise((co.x * 50, co.y * 120, 0.0))
    return tuple(v * (1 + 0.12 * m) for v in c)


SPEC = fl.Spec(
    name="Volaticotherium",
    rows=[(0, 0.55, 0.0, 0, 0), (0, 0.53, 0.0, 0.022, 0.011), (0, 0.45, 0.0, 0.032, 0.015), (0, 0.25, 0.0, 0.036, 0.019), (0, 0.1, 0.0, 0.042, 0.032),
          (0, 0.0, 0.0, 0.06, 0.05), (0, -0.1, 0.004, 0.058, 0.048), (0, -0.17, 0.012, 0.04, 0.032),
          (0, -0.22, 0.016, 0.036, 0.03), (0, -0.262, 0.012, 0.024, 0.02), (0, -0.292, 0.007, 0.011, 0.009), (0, -0.304, 0.005, 0, 0)],
    paint=kit.paint(back=FUR, flank=(0.50, 0.43, 0.34), belly=(0.80, 0.74, 0.64), extra=fur, mottle=0.0),
    wing=[(0.04, -0.12), (0.17, -0.165), (0.27, -0.165), (0.3, -0.14), (0.275, -0.06), (0.262, 0.03), (0.272, 0.1), (0.245, 0.14),
          (0.15, 0.13), (0.08, 0.105), (0.04, 0.08)],
    wing_color=mem, wing_thick=0.008, dihedral=0.04,
    arm=[(0.03, -0.1, 0.0), (0.18, -0.15, 0.0), (0.3, -0.16, 0.0)], arm_r=[0.016, 0.01, 0.007],
    legs=[(0.03, 0.06, -0.005), (0.16, 0.11, 0.0), (0.26, 0.15, 0.0)], leg_r=[0.018, 0.011, 0.007],
    eye=(0.024, -0.222, 0.029), eye_r=0.0085, eye_color=(0.08, 0.06, 0.05),
    # ears: cupped shells from the face pass (FACE_GLIDE), no fused blobs
)

# Face (2026-12 face rework), walking model, model units after grounding (snout tip y -0.300,
# z 0.12; skull top z 0.157). Life restorations show a squirrel-like eutriconodont face; the living
# look-alike is a flying squirrel: big dark eyes set in the side under a soft brow, small rounded
# cupped ears, a small pinkish-brown nose pad with side nostrils, a lip line, a paler chin and whiskers.
FACE_WALK = dict(
    eye=dict(at=(0.03, -0.222, 0.142), out=(1, -0.2, 0.35), r=0.0088, sink=0.45, lid=0.18, brow=0.3,
             bulge=0.2, iris=(0.05, 0.035, 0.03), skin=FUR),
    sculpt=[((0.022, -0.262, 0.118), (0.014, 0.03, 0.014), 0.0025, (1, 0, 0)),   # whisker pads
            ((0.03, -0.19, 0.11), (0.018, 0.03, 0.02), 0.002, (1, 0, 0))],     # cheeks
    nostrils=dict(at=(0.0042, -0.299, 0.124), out=(0.5, -1, 0.3), r=0.0022, depth=0.8),
    lip=dict(path=[(-0.25, 0.104), (-0.27, 0.108), (-0.288, 0.113), (-0.302, 0.117)], width=0.0018, depth=0.0014,
             col=(0.14, 0.10, 0.08)),
    paint=[((0.0, -0.298, 0.122), (0.011, 0.008, 0.009), (0.30, 0.21, 0.19)),
           ((0.0, -0.255, 0.103), (0.03, 0.05, 0.01), (0.80, 0.74, 0.64), 1.0)],
    whiskers=[dict(at=(0.014, -0.278, 0.12), n=5, length=0.032, r=0.0005, col=(0.25, 0.2, 0.17), fan=0.8, droop=0.15)],
    ears=[dict(base=(0.03, -0.19, 0.152), up=(0.5, 0.3, 1), open=(1, -0.6, 0.1), length=0.022, width=0.0105,
               cup=0.55, coat=FUR, inner=(0.55, 0.40, 0.35))],
)

WALK = "--walk" in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
LIFT = 0.096        # trunk axis height above the ground in the walking pose
WALK_HIP = 0.055    # below this height only the legs reach: the shader's hips
# the long, flattened tail carried out behind, nearly level, as a stabiliser (not arched up
# like a squirrel's): (y, z above the trunk); same length as the glide's straight tail
TAIL_ARCH = {0.55: (0.545, -0.022), 0.53: (0.526, -0.023), 0.45: (0.448, -0.026), 0.25: (0.25, -0.012), 0.1: (0.1, 0.0)}


# the gathered patagium's fold along the right flank, elbow -> thigh, sagging between them
FOLD = [(0.062, -0.10, LIFT - 0.004), (0.080, -0.06, LIFT - 0.014), (0.088, 0.0, LIFT - 0.018),
        (0.080, 0.045, LIFT - 0.012), (0.060, 0.085, LIFT - 0.002)]


def fold_edge(sx):
    """The fold's slack lower edge: a thin, wavy (pleated) hem of skin along its underside."""
    pts, hw = [], []
    for k in range(25):
        t = k / 24
        p = Vector(kit.catmull([tuple(f) for f in FOLD], 6)[min(round(t * 24), 24)])
        sag = math.sin(math.pi * t)
        pts.append(Vector((sx * (p.x + 0.006 * sag), p.y, p.z - 0.011 * sag - 0.002 * math.sin(t * 40))))
        hw.append(0.002 + 0.006 * sag)
    return tt.ribbon(pts, hw, Vector((sx * 0.4, 0, 1)), 0.0025)


def walk_rows(rows):
    out = []
    for x, y, z, hw, hh in rows:
        if y in TAIL_ARCH:
            ny, dz = TAIL_ARCH[y]
            out.append((x, ny, z + LIFT + dz, hw, hh))
        else:
            # a mammal's softly arched back over the loins
            out.append((x, y, z + LIFT + head_lift(y) + 0.012 * math.exp(-((y - 0.02) / 0.09) ** 2), hw, hh))
    return out


def head_lift(y):
    return 0.018 * nh.smoothstep(-0.12, -0.24, y)


def walk_paint(co, n):
    """Fur as in the glide; the gathered patagium along the flanks darkens to its edge, with
    the slack skin creased into pleats."""
    c = SPEC.paint(co, n)
    fold = nh.smoothstep(0.062, 0.076, abs(co.x)) * nh.smoothstep(-0.12, -0.08, co.y) * nh.smoothstep(0.1, 0.06, co.y)
    pleat = 0.5 + 0.5 * noise.noise((co.x * 30, co.y * 160, co.z * 30))
    edge = nh.lerp(FUR, EDGE, 0.7 + 0.3 * nh.smoothstep(LIFT - 0.005, LIFT - 0.03, co.z))
    return nh.lerp(c, tuple(v * (0.8 + 0.35 * pleat) for v in edge), fold)


def build_walk():
    spine = kit.Spine(walk_rows(SPEC.rows), steps=4)
    fused = [(spine.mesh(sides=16), (0.5,) * 3)]
    claws = []
    for sx in (1, -1):
        # forelimb folded under the shoulder: elbow back, forearm down and forward to the paw
        arm = [(sx * 0.035, -0.10, LIFT - 0.005), (sx * 0.072, -0.05, 0.056), (sx * 0.072, -0.115, 0.014)]
        fused.append((kit.limb(arm, [0.016, 0.011, 0.007], sides=8), (0.5,) * 3))
        t, c = kit.hand((sx * 0.072, -0.115, 0.012), sx, 5, 0.022, 0.0045, down=0.15, spread=0.4)
        fused += [(b, (0.5,) * 3) for b in t]
        claws += c
        # hind limb: knee forward, hock back, foot flat on the ground pointing forward
        leg = [(sx * 0.04, 0.08, LIFT - 0.005), (sx * 0.085, 0.045, 0.07), (sx * 0.08, 0.155, 0.02)]
        fused.append((kit.limb(leg, [0.018, 0.011, 0.007], sides=8), (0.5,) * 3))
        foot = [(sx * 0.08, 0.155, 0.012), (sx * 0.08, 0.125, 0.008)]
        fused.append((kit.limb(foot, [0.008, 0.007], sides=8), (0.5,) * 3))
        t, c = kit.hand((sx * 0.08, 0.125, 0.008), sx, 5, 0.022, 0.0045, down=0.12, spread=0.3)
        fused += [(b, (0.5,) * 3) for b in t]
        claws += c
        # the slack patagium: a soft fold along the flank from behind the elbow to the thigh,
        # sagging a little between them
        fused.append((kit.limb([(x * sx, y, z) for x, y, z in FOLD], [0.009, 0.017, 0.020, 0.017, 0.009], sides=8),
                      (0.5,) * 3))
    # ears: cupped shells from the face pass (FACE_WALK), no fused blobs
    body = kit.fuse_parts(fused, SPEC.voxel, SPEC.max_tris, smooth=4)
    mb = nh.MeshBuilder()
    mb.add(body, walk_paint)
    # eyes, nose, mouth, ears, whiskers: FACE_WALK (nh_face_post) after grounding
    kit.claws(mb, [(b, t, r * 0.6) for b, t, r in claws])
    for sx in (1, -1):
        mb.add(fold_edge(sx), lambda co, n: tuple(v * (0.85 + 0.3 * noise.noise((0, co.y * 150, 0))) for v in EDGE),
               smooth=False)
    obj = kit.finish(mb, "VolaticotheriumWalk", pivot="none")
    zs = [v.co.z for v in obj.data.vertices]
    print(f"VolaticotheriumWalk: height {max(zs) - min(zs):.3f}, mapHip {(WALK_HIP - min(zs)) / (max(zs) - min(zs)):.3f}")
    nh.ground_to_zero(obj)
    return fp.apply(obj, FACE_WALK)


def to_glide(F, off):
    """FACE_WALK (walking model, after grounding) -> the gliding model: the same head, unlifted
    (walk z = spine z + LIFT + head_lift(y) + 0.001 grounding), then moved by the glide's
    centre-pivot offset `off`."""
    def p(c):
        x, y, z = c
        return (x, y + off.y, z - LIFT - head_lift(y) - 0.001 + off.z)

    def yz(c):
        return p((0.0,) + tuple(c))[1:]
    G = {}
    for k, v in F.items():
        if k == "eye":
            G[k] = dict(v, at=p(v["at"]))
        elif k == "nostrils":
            G[k] = dict(v, at=p(v["at"]))
        elif k == "lip":
            G[k] = dict(v, path=[yz(c) for c in v["path"]])
        elif k in ("sculpt", "paint"):
            G[k] = [(p(it[0]),) + tuple(it[1:]) for it in v]
        elif k == "whiskers":
            G[k] = [dict(w, at=p(w["at"])) for w in v]
        elif k == "ears":
            G[k] = [dict(e, base=p(e["base"])) for e in v]
        else:
            G[k] = v
    return G


def build_glide():
    """The gliding model with the walking model's face (2026-12 face rework): set-in eyes under a
    brow, nose pad and nostrils, lip line, whiskers and cupped ears instead of bead eyes and blob ears."""
    obj = fl.build(SPEC)
    vs = obj.data.vertices
    tip = min(vs, key=lambda v: v.co.y).co           # snout tip, spine row (0, -0.304, 0.005)
    off = Vector((0.0, tip.y + 0.304, tip.z - 0.005))
    F = to_glide(FACE_WALK, off)
    ex, ey, ez = SPEC.eye
    for e in F["ears"]:      # the unlifted skull roof sits a little lower under the ears: seat them on it
        e["base"] = (e["base"][0] - 0.002, e["base"][1], e["base"][2] - 0.006)
    F["drop"] = [((ex, ey + off.y, ez + off.z), SPEC.eye_r * 2.2)]     # the old bead eyes
    return fp.apply(obj, F)


if __name__ == "__main__":
    if WALK:
        nh.run(build_walk, "VolaticotheriumWalk", ground=(0.48, 0.40, 0.30),
               views=((35, 22), (-90, 6), (25, 65), (0, 8)))
    else:
        nh.run(build_glide, "Volaticotherium", **fl.PREVIEW)
