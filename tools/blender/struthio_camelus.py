"""
Procedural common ostrich (Struthio camelus, Pleistocene to today; Africa,
and during the Ice Age also Asia) for map colonies.

The largest living bird, up to 2.7 m tall and 150 kg, flightless and the fastest
runner on two legs (about 70 km/h): a big, deep, rounded body of loose black plumage
(adult male) with white wing plumes on the flanks and a bushy white tail, a long, nearly
bare pinkish-grey neck rising from a thick feathered base, a small flat head with huge
eyes and a short broad bill, long bare legs with heavy pink thighs, and feet with only
TWO toes (a big inner toe with a thick blunt claw and a small clawless outer toe).

Measured on side photos (dossier tools/dossiers/animals/struthio_camelus.md): body
(chest to tail tip) ~0.7 x total height, body depth ~0.33 x height, back ~0.6 x height,
ankle ~0.22 x height.

Uses nh_neo_bigbird.Spec and its helpers, but its own build(): the shared builder's feet have
three forward toes and a hallux, and its body is too small for an ostrich. Faces -Y, pivot on
the ground.

Usage:
  blender --background --python tools/blender/struthio_camelus.py -- [--female] [--render out.png]

Output: Assets/Resources/Models/Species/StruthioCamelus.fbx
--female: the hen (StruthioCamelusFemale.fbx, species.json femaleModel): the same build, ~0.88 x
the cock's height (1.75-2.0 m vs 2.1-2.7 m), plain grey-brown plumage, dingy greyish-white wing
plumes and tail, grey (not pink) bare neck and legs.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402

import nh_neo_bigbird as q  # noqa: E402

SPEC = q.Spec(
    name="StruthioCamelus",
    hip=0.945, body=(0.34, 0.72, 0.38), body_tilt=6, leg_r=0.07,
    neck=((0, -0.56, 0.30), (0, -0.66, 0.80), (0, -0.69, 1.21)), neck_r=(0.12, 0.048, 0.042),
    head_r=0.075, beak_len=0.12, beak_h=0.032, hook=0.0, wing=0.50, tail=0.36,
    feather=(0.06, 0.055, 0.055), dark=(0.035, 0.035, 0.035), pale=(0.95, 0.93, 0.88),
    head_col=(0.80, 0.60, 0.56),
    beak_col=(0.80, 0.64, 0.54), leg_col=(0.84, 0.60, 0.55), eye_col=(0.40, 0.25, 0.11), stride=0.0, shag=0.03,
    # the bill short, broad and flat, rounded at the tip like a spoon, pale horn with a darker
    # nail, its gape running back to under the eye
    beak_wide=2.1,
    # an ostrich's eyes are huge (5 cm, the largest of any land animal), wide open under a grey lid
    # fringed with long black lashes: big enough to read on the map
    eye_r=0.30, eye_lid=False, eye_ring=(0.50, 0.42, 0.42), lashes=11,
    voxel=0.016, max_tris=12000,
)

FEMALE = "--female" in sys.argv
if FEMALE:   # the hen: grey-brown body, dingy plumes, grey-brown skin; scaled down after the build
    SPEC.name = "StruthioCamelusFemale"
    SPEC.feather, SPEC.dark = (0.30, 0.25, 0.20), (0.20, 0.165, 0.13)
    SPEC.pale = (0.66, 0.61, 0.54)
    SPEC.head_col = (0.58, 0.53, 0.50)
    SPEC.beak_col, SPEC.leg_col = (0.62, 0.55, 0.48), (0.56, 0.52, 0.50)
FEMALE_SCALE = 0.88

FEA, LEG, BEAK, HEAD, WHITE = (1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1)
TOE3 = 0.19    # the big inner toe (digit III), ~16-19 cm
TOE4 = 0.11    # the small outer toe (digit IV), clawless
ANKLE = 0.52   # height of the intertarsal joint (the "backward knee")


def build(s=SPEC):
    b = nh.MeshBuilder()
    bw, bl, bh = s.body
    C = Vector((0, 0.05, s.hip + bh * 0.35))
    tilt = math.radians(s.body_tilt)
    ax = Vector((0, -math.cos(tilt), math.sin(tilt)))
    rot = Matrix.Rotation(-tilt, 3, "X")

    # body: an egg, fuller at the chest and rear than a plain ellipsoid, the back a gentle dome
    def egg(n):
        k = 1.0 + 0.06 * n.y   # rear slightly fuller (the plumes)
        k *= 1.0 - 0.06 * max(0.0, n.z) * abs(n.y)
        return k
    b.add(nh.ellipsoid(tuple(C), (bw, bl, bh), subdivisions=5, rotation=rot, deform=egg), FEA)
    # the belly sags a little between the thighs
    b.add(nh.ellipsoid(tuple(C + Vector((0, 0.02, -bh * 0.30))), (bw * 0.86, bl * 0.72, bh * 0.70),
                       subdivisions=4), FEA)
    # tail: a bushy plume of loose white feathers, raised and spread
    root = C - ax * bl * 0.80 + Vector((0, 0, bh * 0.10))
    tdir = (-ax * 0.65 + Vector((0, 0, 0.55))).normalized()
    b.add(nh.tube([tuple(root), tuple(root + tdir * s.tail * 0.55), tuple(root + tdir * s.tail)],
                  [bh * 0.42, bh * 0.40, bh * 0.12], sides=12, scale_xy=(1.5, 0.75)), WHITE)
    # neck: thick and feathered where it leaves the chest, then thin and bare
    pts = [C + ax * bl * 0.50 + Vector((0, 0, bh * 0.15))] + [C + Vector(p) for p in s.neck]
    radii = [s.neck_r[0] * 1.5] + list(s.neck_r)
    b.add(nh.tube([tuple(p) for p in pts], radii, sides=14), FEA)
    hc = pts[-1] + Vector((0, -s.head_r * 0.4, s.head_r * 0.3))
    b.add(nh.ellipsoid(tuple(hc), (s.head_r * 0.85, s.head_r * 1.2, s.head_r * 0.92), subdivisions=3), HEAD)
    # the bill: broad, flat, rounded spoon tip
    base = hc + Vector((0, -s.head_r * 0.8, -s.head_r * 0.12))
    n = 6
    bpts, br = [], []
    for i in range(n + 1):
        t = i / n
        bpts.append(tuple(base + Vector((0, -s.beak_len * t, -s.beak_h * 0.1 * t))))
        br.append(max(s.beak_h * 0.5 * (1 - 0.15 * t) * math.sqrt(max(0.0, 1 - nh.smoothstep(0.78, 1.0, t) ** 2)),
                      s.voxel * 0.6))
    b.add(nh.tube(bpts, br, sides=14, scale_xy=(s.beak_wide, 1.0)), BEAK)
    # folded wings: a drooping fan of white plumes over each flank, from mid-body to past the rump
    for sx in (-1, 1):
        # the folded wing: black coverts on the flank (inside the body), the white primaries hanging
        # out below and behind them in a drooping crescent along the lower flank
        w0 = C + Vector((sx * bw * 0.80, -bl * 0.12, -bh * 0.02))
        w1 = w0 + Vector((sx * bw * 0.16, s.wing * 0.50, -bh * 0.30))
        w2 = w0 + Vector((sx * bw * 0.02, s.wing * 1.05, -bh * 0.48))
        b.add(nh.tube([tuple(w0), tuple(w1), tuple(w2)], [bh * 0.26, bh * 0.36, bh * 0.08],
                      sides=10, scale_xy=(0.35, 1.0)), WHITE)
    # legs (left forward): heavy bare thighs, a long tibia to the ankle, a long tarsus, two toes
    claws = []
    for sx, sw in ((-1, 1), (1, -1)):
        foot = Vector((sx * bw * 0.30, 0.05 - sw * s.stride, 0.0))
        knee = Vector((sx * bw * 0.52, 0.05 - sw * s.stride * 0.15 - 0.10, s.hip * 0.78))
        ankle = Vector((foot.x, foot.y + 0.12 + 0.05 * sw, ANKLE))
        # the drumstick: a heavy bare muscle leaving the belly, tapering smoothly down to the ankle
        top = Vector((sx * bw * 0.62, knee.y + 0.06, C.z - bh * 0.45))
        b.add(nh.tube([tuple(top), tuple(top.lerp(ankle, 0.30) + Vector((0, 0.02, 0))), tuple(top.lerp(ankle, 0.62)),
                       tuple(ankle)], [0.13, 0.105, 0.058, 0.036], sides=14), LEG)
        heel = Vector((foot.x, foot.y + 0.03, 0.045))
        b.add(nh.tube([tuple(ankle), tuple(ankle.lerp(heel, 0.5)), tuple(heel)], [0.034, 0.027, 0.032], sides=10,
                      scale_xy=(0.85, 1.0)), LEG)
        # two toes: III big, pointing forward and a little in; IV small, splayed out
        for ln, ang, r0, claw in ((TOE3, -0.10, 0.034, True), (TOE4, 0.55, 0.022, False)):
            d = Vector((sx * math.sin(ang), -math.cos(ang), 0)).normalized()
            p0 = foot + Vector((0, 0.03, 0.035))
            p1 = foot + d * ln * 0.55 + Vector((0, 0, 0.026))
            tip = foot + d * ln + Vector((0, 0, 0.016))
            b.add(nh.tube([tuple(p0), tuple(p1), tuple(tip)], [r0, r0 * 0.85, r0 * 0.55], sides=10,
                          scale_xy=(1.25, 0.75)), LEG)
            if claw:
                claws.append((tip, d, r0))
    fused = b.fuse(voxel=s.voxel, smooth=4, smooth_factor=0.5, max_tris=s.max_tris)
    fused.normal_update()
    gape_hinge = hc + Vector((0, -s.head_r * 0.55, -s.head_r * 0.15))
    gape_tip = Vector(bpts[round(0.95 * n)])
    beak_w = s.beak_h * 0.5 * s.beak_wide
    nh.cut_mouth(fused, gape_hinge, gape_tip, beak_w, reach=1.25)
    # loose plumage: ruffle the feathered body only, not the bare neck and legs
    col = fused.loops.layers.color.get("Col")
    tag = {}
    for f in fused.faces:
        for l in f.loops:
            tag[l.vert] = tuple(l[col][:3])
    for v in fused.verts:
        t = tag.get(v, (0, 0, 0))
        if t[0] > 0.5 and t[1] < 0.5 and v.co.z < C.z + bh * 1.4:
            amp = s.shag * (1.6 if t[2] > 0.5 else 1.0)
            v.co += v.normal * amp * max(0.0, noise.noise(Vector((v.co.x * 22, v.co.y * 22 - v.co.z * 8, v.co.z * 9))))
    fused.normal_update()
    neck_bare = C.z + bh * 0.95   # where the black neck feathering ends
    for f in fused.faces:
        for l in f.loops:
            t = l[col]
            p, nrm = l.vert.co, l.vert.normal
            if t[2] > 0.5 and t[0] < 0.5:            # bill: pale horn, the nail darker
                k = nh.smoothstep(0.75, 1.0, (base.y - p.y) / (s.beak_len * 0.9))
                c = nh.lerp(s.beak_col, (0.58, 0.46, 0.36), k)
            elif t[1] > 0.5 and t[0] < 0.5:          # bare legs; scaly darker toes
                c = s.leg_col
                c = nh.lerp(c, (0.62, 0.46, 0.42), nh.smoothstep(0.10, 0.02, p.z) * 0.7)
                c = nh.lerp(c, tuple(x * 0.9 for x in c), max(0.0, noise.noise(p * 30)))
            elif t[0] > 0.5 and t[1] > 0.5:          # head: grey-pink skin under sparse down
                c = nh.lerp(s.head_col, (0.62, 0.56, 0.55), 0.35)
            elif t[0] > 0.5 and t[2] > 0.5:          # white plumes, a little creamy and shaded
                c = nh.lerp(s.pale, (0.80, 0.76, 0.68), 0.5 * max(0.0, noise.noise(p * 14)))
            else:                                    # black body plumage, bare upper neck
                c = nh.lerp(s.feather, s.dark, 0.5 * max(0.0, noise.noise(p * 16)))
                if p.z > neck_bare:
                    c = nh.lerp(c, s.head_col, nh.smoothstep(neck_bare, neck_bare + 0.12, p.z))
                    c = nh.lerp(c, tuple(x * 0.92 for x in c), max(0.0, noise.noise(p * 40)))
            l[col] = (c[0], c[1], c[2], 1.0)
    mb = nh.MeshBuilder()
    mb.add(fused)
    nh.mouth_inside(mb, gape_hinge, gape_tip, beak_w, gape=s.beak_h * 0.16)
    for sx in (-1, 1):
        out = Vector((sx * 0.9, -0.3, 0.25)).normalized()
        e = hc + Vector((sx * s.head_r * 0.80, -s.head_r * 0.3, s.head_r * 0.22))
        nh.eye(mb, e, out, s.head_r * s.eye_r, s.head_col, iris=s.eye_col, lid=False, socket=s.eye_ring)
        q.add_lashes(mb, e, out, s.head_r * s.eye_r, s.lashes, s.lash_col)
    for tip, d, r in claws:   # the one big, thick, blunt claw on toe III
        mb.add(nh.tube([tuple(tip - d * r * 0.4), tuple(tip + d * r * 0.9 + Vector((0, 0, -r * 0.2))),
                        tuple(tip + d * r * 1.6 + Vector((0, 0, -r * 0.45)))], [r * 0.45, r * 0.32, 0.0],
                       sides=8, scale_xy=(1.2, 0.8)), q.CLAW)
    obj = mb.to_object(s.name)
    k = FEMALE_SCALE if FEMALE else 1.0
    if FEMALE:   # the hen is the same bird ~12% smaller: scale about the ground origin
        for v in obj.data.vertices:
            v.co *= k
        C, bh = C * k, bh * k
    nh.mark_jaw(obj, gape_hinge * k, gape_tip * k, beak_w * k, depth=s.beak_h * 0.6 * k, reach=1.25)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    belly = C.z - bh * 0.95
    print(f"{s.name}: height {top:.3f}, belly {belly:.3f}, mapHip ~ {belly / top:.2f}")
    return obj


if __name__ == "__main__":
    nh.run(build, SPEC.name, ground=(0.62, 0.55, 0.40))
