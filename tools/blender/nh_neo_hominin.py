"""
Shared upright-walking hominin for the Neogene / Pleistocene batch (tag "neo"):
Ardipithecus, Australopithecus, Homo neanderthalensis.

One fused body caught mid-stride (left leg forward, right arm forward), the
hips at the printed mapHip so the game's biped walk swings the legs.

  * Spec: stature, leg / arm length (fractions of stature), shoulder and hip
    width, chest girth, head size, muzzle projection, brow ridge, big-toe
    splay (grasping foot), hair cover (whole body or head only), skin / hair
    colours, an optional hide wrap around the waist (Neanderthal).
  * Faces -Y, pivot on the ground.
"""

import math
from dataclasses import dataclass

import bmesh
from mathutils import Matrix, Vector, noise

import nh_model as nh

# Resolution of the fused body relative to each Spec's voxel / max_tris (see build)
DETAIL = 0.5
TRIS = 2.6
SMOOTH = 18  # more passes at the finer voxel, so the joins between the body parts stay soft

EYE = (0.18, 0.11, 0.06)
PUPIL = (0.02, 0.015, 0.01)


@dataclass
class Spec:
    name: str
    stature: float = 1.2
    leg: float = 0.45            # hip height / stature
    arm: float = 0.42            # shoulder-to-fingertip / stature
    shoulder: float = 0.16       # half-width (fraction of stature)
    hip: float = 0.12
    chest: float = 0.11          # chest half-depth
    belly: float = 1.0
    head: float = 0.085          # cranium radius / stature
    muzzle: float = 0.6          # 0 = flat face, 1 = ape-like snout
    brow: float = 0.5
    forehead: float = 0.0        # high vault (0 = low, sloping)
    stoop: float = 8.0           # forward lean of the trunk, degrees
    toe_splay: float = 0.0       # grasping big toe
    fur: float = 1.0             # 1 = hair all over, 0 = head hair only
    hair: tuple = (0.25, 0.17, 0.11)
    skin: tuple = (0.55, 0.40, 0.30)
    wrap: tuple = None           # hide wrap colour
    stride: float = 0.16
    bulk: float = 1.0            # limb thickness
    shag: float = 0.006
    sclera: tuple = None         # whites showing round the iris (human eyes; None = all iris, as apes')
    eye: float = 0.13            # eye radius / head radius
    eye_sink: float = 0.0        # how far the eyes sit back under the brow (head radii)
    nose: float = 0.0            # a projecting nose between and below the eyes (0 = none)
    voxel: float = 0.012
    max_tris: int = 9000
    # opt-in human head and body (default off: the older hominins keep the simple face)
    human_face: bool = False     # sculpted face: jaw, cheeks, lips, chin, ears, eyes set in the skull
    chin: float = 1.0            # chin projection (0 = receding, Neanderthal)
    midface: float = 0.0         # forward-pulled midface and nose (Neanderthal)
    vault: float = 1.0           # cranial height (1 = high round sapiens vault, <1 long and low)
    bun: float = 0.0             # occipital bun
    beard: float = 0.0           # beard volume and colour on jaw and chin
    long_hair: float = 0.0       # hair falling to the shoulders
    breasts: float = 0.0
    muscles: bool = False        # deltoids, pectorals, buttocks and calves instead of plain tubes
    iris: tuple = (0.10, 0.06, 0.03)
    # opt-in anatomical human body (default off): lofted torso with chest, waist and buttocks,
    # muscled limbs, hands with a thumb and four fingers, feet with heel and toes, hair locks
    human_body: bool = False
    forearm: float = 0.78        # forearm / upper arm length (Neanderthal ~0.71)
    shin: float = 0.96           # shin / thigh length (Neanderthal ~0.88)
    waist: float = 1.0           # waist width factor
    glutes: float = 1.0          # buttock depth factor
    pecs: float = 1.0            # pectoral plates (male)
    fine_tris: int = 5000        # triangle budget of the hands and feet


def build(s):
    if s.human_body:
        return build_human(s)
    S = s.stature
    b = nh.MeshBuilder()
    HAIR, SKIN = (1, 0, 0), (0, 1, 0)   # tags; painted after fusing
    zh = S * s.leg
    lean = math.radians(s.stoop)
    up = Vector((0, -math.sin(lean), math.cos(lean)))
    torso_len = S * 0.30
    pelvis = Vector((0, 0, zh + S * 0.03))
    chest = pelvis + up * torso_len * 0.70
    shoulder = pelvis + up * torso_len
    # trunk
    b.add(nh.ellipsoid(tuple(pelvis), (S * s.hip, S * 0.075, S * 0.07)), HAIR)
    b.add(nh.tube([tuple(pelvis), tuple(pelvis.lerp(chest, 0.5)), tuple(chest), tuple(shoulder - up * S * 0.02)],
                  [S * 0.075 * s.belly, S * 0.085 * s.belly, S * s.chest, S * 0.075], sides=14,
                  scale_xy=(s.shoulder / s.chest * 0.85, 1.0)), HAIR)
    b.add(nh.ellipsoid(tuple(shoulder - up * S * 0.05), (S * s.shoulder * 0.92, S * s.chest * 0.85, S * 0.06)), HAIR)
    # neck + head
    neck_top = shoulder + up * S * 0.03 + Vector((0, -S * 0.02, 0))
    b.add(nh.tube([tuple(shoulder - up * S * 0.02), tuple(neck_top)], [S * 0.05, S * 0.045], sides=10), HAIR)
    hr = S * s.head
    hc = neck_top + Vector((0, -hr * 0.2, hr * 0.7))
    if s.human_face:
        human_head(b, s, hc, hr, HAIR, SKIN)
    else:
        old_head(b, s, hc, hr, HAIR, SKIN)
    _body_rest(b, s, S, shoulder, pelvis, chest, up, HAIR, SKIN)
    return _finish(b, s, S, zh, hc, hr)


def old_head(b, s, hc, hr, HAIR, SKIN):
    b.add(nh.ellipsoid(tuple(hc), (hr * 0.82, hr * 1.0, hr * (0.85 + 0.2 * s.forehead))), HAIR)
    face_c = hc + Vector((0, -hr * (0.65 + 0.45 * s.muzzle), -hr * 0.45))
    b.add(nh.ellipsoid(tuple(face_c), (hr * 0.55, hr * (0.35 + 0.25 * s.muzzle), hr * 0.42)), SKIN)
    b.add(nh.ellipsoid(tuple(hc + Vector((0, -hr * 0.62, -hr * 0.05))), (hr * 0.62, hr * 0.45, hr * 0.55)), SKIN)
    if s.brow > 0:
        b.add(nh.tube([tuple(hc + Vector((sx * hr * 0.42, -hr * 0.82, hr * 0.18))) for sx in (-1, 0, 1)],
                      [hr * 0.12 * s.brow + 0.004] * 3, sides=8), SKIN)
    if s.nose > 0:  # bridge and a broad, fleshy tip
        b.add(nh.tube([tuple(hc + Vector((0, -hr * 1.0, -hr * 0.05))), tuple(hc + Vector((0, -hr * (1.0 + 0.3 * s.nose), -hr * 0.42)))],
                      [hr * 0.09, hr * 0.13 * s.nose], sides=8), SKIN)
        b.add(nh.ellipsoid(tuple(hc + Vector((0, -hr * (1.02 + 0.3 * s.nose), -hr * 0.46))), (hr * 0.2 * s.nose, hr * 0.14 * s.nose, hr * 0.12 * s.nose)), SKIN)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(tuple(hc + Vector((sx * hr * 0.82, hr * 0.05, -hr * 0.1))), (hr * 0.1, hr * 0.18, hr * 0.24)),
              SKIN)


def human_head(b, s, hc, hr, HAIR, SKIN):
    """A modelled human face (units of the cranium radius hr, face toward -Y)."""
    def P(x, y, z):
        return tuple(hc + Vector((x * hr, y * hr, z * hr)))
    mf = s.midface
    v = s.vault
    # cranium: high and round (sapiens) or long and low with a bun (Neanderthal)
    b.add(nh.ellipsoid(P(0, 0.05, 0.05), (hr * 0.80, hr * (0.92 + 0.12 * (1 - v)), hr * (0.62 + 0.28 * v))), HAIR)
    if s.bun > 0:
        b.add(nh.ellipsoid(P(0, 0.80, -0.05), (hr * 0.45 * s.bun, hr * 0.28 * s.bun, hr * 0.32 * s.bun)), HAIR)
    # forehead: rises steeply above the brow (sapiens) or slopes back (low vault)
    b.add(nh.ellipsoid(P(0, -0.55, 0.10 + 0.18 * v), (hr * 0.62, hr * 0.38, hr * (0.30 + 0.12 * v))), SKIN)
    # upper face / cheekbones and the eye region
    b.add(nh.ellipsoid(P(0, -0.62 - 0.08 * mf, -0.30), (hr * 0.66, hr * 0.36, hr * 0.32)), SKIN)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(P(sx * 0.42, -0.70 - 0.05 * mf, -0.48), (hr * 0.24, hr * 0.22, hr * 0.20)), SKIN)  # cheek
        if not (s.human_body and s.long_hair > 0.2):   # (hidden under long hair, where it only left a crevice)
            b.add(nh.ellipsoid(P(sx * 0.76, 0.05, -0.36), (hr * 0.05, hr * 0.13, hr * 0.20)), SKIN)           # ear
    # jaw and mouth: a rounded muzzle of skin, lips, then the chin
    b.add(nh.ellipsoid(P(0, -0.45 - 0.04 * mf, -0.78), (hr * 0.55, hr * 0.50, hr * 0.38)), SKIN)
    b.add(nh.ellipsoid(P(0, -0.76 - 0.06 * mf, -0.78), (hr * 0.30, hr * 0.20, hr * 0.24)), SKIN)            # mouth
    b.add(nh.ellipsoid(P(0, -0.90 - 0.06 * mf, -0.80), (hr * 0.20, hr * 0.07, hr * 0.045)), SKIN)           # upper lip
    b.add(nh.ellipsoid(P(0, -0.88 - 0.06 * mf, -0.90), (hr * 0.18, hr * 0.07, hr * 0.045)), SKIN)           # lower lip
    if s.chin > 0:
        b.add(nh.ellipsoid(P(0, -0.82 - 0.06 * s.chin, -1.08), (hr * 0.20, hr * 0.12 * s.chin + 0.05 * hr, hr * 0.13)), SKIN)
    else:
        b.add(nh.ellipsoid(P(0, -0.66 - 0.1 * mf, -1.02), (hr * 0.30, hr * 0.20, hr * 0.16)), SKIN)        # receding
    # brow: a faint bar (sapiens) or a heavy double arch over each orbit (Neanderthal)
    if s.brow > 0:
        for sx in (-1, 1):
            b.add(nh.tube([P(sx * 0.06, -0.94 - 0.05 * mf, -0.02 + 0.02 * s.brow), P(sx * 0.32, -0.92 - 0.05 * mf, 0.02 + 0.04 * s.brow),
                           P(sx * 0.58, -0.76 - 0.05 * mf, -0.04)],
                          [hr * (0.05 + 0.10 * s.brow)] * 3, sides=8), SKIN)
    # nose: bridge from between the eyes to a fleshy tip with wings
    n = max(s.nose, 0.3)
    tip = (0, -1.00 - 0.06 * n - 0.05 * mf, -0.56)
    b.add(nh.tube([P(0, -0.88 - 0.03 * mf, -0.16), P(*tip)], [hr * 0.08 * (0.8 + 0.4 * n), hr * 0.11 * n], sides=10), SKIN)
    b.add(nh.ellipsoid(P(tip[0], tip[1] + 0.03, tip[2] - 0.04), (hr * 0.11 * n, hr * 0.09 * n, hr * 0.08 * n)), SKIN)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(P(sx * 0.11 * n, tip[1] + 0.09, tip[2] - 0.04), (hr * 0.075 * n, hr * 0.07 * n, hr * 0.06 * n)), SKIN)
    if s.beard > 0:   # a full beard round the jaw and chin, moustache over the lip
        bd = s.beard
        b.add(nh.ellipsoid(P(0, -0.50 - 0.04 * mf, -0.92), (hr * 0.66, hr * 0.50, hr * (0.30 + 0.12 * bd))), HAIR)
        b.add(nh.ellipsoid(P(0, -0.74 - 0.04 * mf, -1.12 - 0.10 * bd), (hr * 0.36, hr * 0.26, hr * 0.30 * bd)), HAIR)
    if s.long_hair > 0 and not s.human_body:   # hair falling behind the ears to the shoulders
        lh = s.long_hair
        b.add(nh.tube([P(0, 0.35, 0.2), P(0, 0.55, -0.6), P(0, 0.45, -0.6 - 1.0 * lh)],
                      [hr * 0.80, hr * 0.78, hr * 0.62], sides=14, scale_xy=(1.0, 0.55)), HAIR)


def _body_rest(b, s, S, shoulder, pelvis, chest, up, HAIR, SKIN):
    if s.muscles:
        for sx in (-1, 1):
            b.add(nh.ellipsoid(tuple(shoulder + Vector((sx * S * s.shoulder * 0.88, 0, -S * 0.045))),
                               (S * 0.032 * s.bulk, S * 0.034 * s.bulk, S * 0.04 * s.bulk)), HAIR)       # deltoid
            b.add(nh.ellipsoid(tuple(chest + Vector((sx * S * 0.055, -S * s.chest * 0.7, S * 0.02))),
                               (S * 0.06, S * 0.035, S * 0.045)), HAIR)                                # pectoral
            b.add(nh.ellipsoid(tuple(pelvis + Vector((sx * S * 0.05, S * 0.055, -S * 0.03))),
                               (S * 0.06, S * 0.05, S * 0.07)), HAIR)                                  # buttock
            if s.breasts > 0:
                br = s.breasts
                b.add(nh.ellipsoid(tuple(chest + Vector((sx * S * 0.052, -S * s.chest * 0.85, -S * 0.025))),
                                   (S * 0.045 * br, S * 0.04 * br, S * 0.045 * br)), HAIR)
    # arms (right arm forward)
    for sx, sw in ((-1, -1), (1, 1)):
        sh = shoulder + Vector((sx * S * s.shoulder * 0.88, 0, -S * 0.03))
        L = S * s.arm
        elbow = sh + Vector((sx * S * 0.025, -sw * L * 0.12 * 0, -L * 0.45)) + Vector((0, sw * -L * 0.10, 0))
        hand = elbow + Vector((sx * S * 0.01, sw * -L * 0.18, -L * 0.36))
        b.add(nh.tube([tuple(sh), tuple(elbow), tuple(hand)], [S * 0.036 * s.bulk, S * 0.029 * s.bulk, S * 0.022 * s.bulk], sides=10), HAIR)
        b.add(nh.ellipsoid(tuple(hand + Vector((0, 0, -S * 0.04))), (S * 0.02, S * 0.03, S * 0.05)), SKIN)
    # legs (left leg forward)
    for sx, sw in ((-1, 1), (1, -1)):
        hp = pelvis + Vector((sx * S * s.hip * 0.6, 0, -S * 0.02))
        st = s.stride * S * sw
        foot = Vector((sx * S * s.hip * 0.6, -st, 0.0))
        knee = hp.lerp(foot, 0.5) + Vector((0, -S * 0.035, S * 0.01))
        ankle = foot + Vector((0, 0, S * 0.04))
        b.add(nh.tube([tuple(hp), tuple(knee), tuple(ankle)], [S * 0.052 * s.bulk, S * 0.037 * s.bulk, S * 0.025 * s.bulk], sides=10), HAIR)
        b.add(nh.ellipsoid(tuple(hp + Vector((0, S * 0.01, -S * 0.08))), (S * 0.05, S * 0.055, S * 0.10)), HAIR)
        b.add(nh.ellipsoid(tuple(foot + Vector((0, -S * 0.04, S * 0.018))), (S * 0.03, S * 0.07, S * 0.02)), SKIN)
        if s.toe_splay > 0:
            b.add(nh.ellipsoid(tuple(foot + Vector((-sx * S * 0.035 * s.toe_splay, -S * 0.09, S * 0.014))),
                               (S * 0.012, S * 0.03, S * 0.012)), SKIN)
    if s.wrap:
        b.add(nh.tube([tuple(pelvis + Vector((0, 0, S * 0.04))), tuple(pelvis - Vector((0, 0, S * 0.10)))],
                      [S * s.hip * 1.12, S * s.hip * 1.18], sides=14, scale_xy=(1.0, 0.75)), (0, 0, 1))


def _finish(b, s, S, zh, hc, hr, fine=None):
    # finer than the Spec asks: the Neogene megafauna are seen big and close on the map, and at the
    # old resolution their bodies came out lumpy, with stick legs (DETAIL / TRIS scale every Spec)
    fused = b.fuse(voxel=s.voxel * DETAIL, smooth=SMOOTH, smooth_factor=0.6, max_tris=int(s.max_tris * TRIS))
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    # head-hair region: top/back of the cranium
    for v in fused.verts:
        if v.co.z < 0.02:
            continue
        a = s.shag * max(0.0, noise.noise(Vector((v.co.x * 60, v.co.y * 60, v.co.z * 20))))
        v.co += v.normal * a
    fused.normal_update()
    for f in fused.faces:
        for l in f.loops:
            t = l[col]
            p, n = l.vert.co, l.vert.normal
            hair_w = t[0] * s.fur
            q = p - hc
            if s.human_face:
                qy, qz = q.y / hr, q.z / hr
                # hairline: high on the forehead, over the ears at the sides, low at the nape
                zline = -0.55 + 1.0 * nh.smoothstep(0.1, -0.75, qy)
                if q.length < hr * 1.25 and qz > zline and not (abs(q.x) > hr * 0.72 and -0.2 < qy < 0.25 and qz < 0.0):
                    hair_w = max(hair_w, 1.0)
                if s.long_hair > 0 and t[0] > 0.5 and q.length < hr * (1.4 + 1.2 * s.long_hair) and qy > 0.2:
                    hair_w = max(hair_w, 1.0)
                if s.beard > 0 and q.length < hr * 1.45 and -1.42 < qz < -0.62 and qy < -0.15:
                    hair_w = max(hair_w, nh.smoothstep(-0.62, -0.75, qz))
                if s.beard > 0 and q.length < hr * 1.4 and -0.82 < qz < -0.70 and qy < -0.85 and abs(q.x) < hr * 0.25:
                    hair_w = max(hair_w, 0.9)   # moustache
            elif q.length < hr * 1.3 and q.z > -hr * 0.25 and q.y > -hr * 0.75:
                hair_w = max(hair_w, 1.0)
            lock = s.human_body and t[0] > 0.5 and t[2] > 0.5   # hair locks and the hair cap
            if lock:
                hair_w = 1.0
            c = nh.lerp(s.skin, s.hair, min(1.0, hair_w))
            c = nh.lerp(c, nh.lerp(c, (0, 0, 0), 0.3), 0.3 * max(0.0, noise.noise(p * 25)))
            if s.wrap and t[2] > 0.5 and not lock:
                c = nh.lerp(s.wrap, nh.lerp(s.wrap, (0, 0, 0), 0.4), (0.25 if s.human_body else 0.5) * max(0.0, noise.noise(p * 30)))
            l[col] = (c[0], c[1], c[2], 1.0)
    mb = nh.MeshBuilder()
    if s.human_face:
        from mathutils.bvhtree import BVHTree
        human_eyes(mb, BVHTree.FromBMesh(fused), s, hc, hr)   # before mb.add, which consumes the bmesh
    mb.add(fused)
    for fb in fine or ():   # each hand and foot, fused on its own at a finer voxel so fingers and toes stay apart
        ff = fb.fuse(voxel=S * 0.0014, smooth=3, smooth_factor=0.5, max_tris=s.fine_tris // len(fine))
        mb.add(ff, color=lambda co, n: nh.lerp(s.skin, nh.lerp(s.skin, (0, 0, 0), 0.3), 0.3 * max(0.0, noise.noise(co * 25))))
    for sx in (() if s.human_face else (-1, 1)):
        e = hc + Vector((sx * hr * 0.30, -hr * (1.04 - s.eye_sink), -hr * 0.6 * s.eye_sink))
        out = Vector((sx * 0.35, -1, 0)).normalized()
        r = hr * s.eye
        if s.sclera:  # an almond of white wider than the iris, so the eye reads at a glance
            mb.add(nh.ellipsoid(tuple(e - out * r * 0.1 + Vector((-sx * r * 0.12, 0, 0))), (r * 1.4, r * 0.6, r * 0.7),
                                subdivisions=3), s.sclera)
        nh.eye(mb, e, out, r * (0.82 if s.sclera else 1.0), s.skin,
               forward=(0, -1, 0))  # facing forward, like ours
    obj = mb.to_object(s.name)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{s.name}: hip at {zh:.3f}, height {top:.3f}, mapHip ~ {zh / top:.2f}")
    return obj


def human_eyes(mb, tree, s, hc, hr):
    """Eyes set in the face under the brow: a white almond, a dark iris and pupil and a skin lid,
    placed where a ray from in front meets the fused surface (so they never bulge out)."""
    for sx in (-1, 1):
        aim = hc + Vector((sx * hr * 0.31, -hr * 0.6, -hr * 0.22))
        hit, nrm, _i, _d = tree.ray_cast(aim + Vector((0, -hr * 2.0, 0)), Vector((0, 1, 0)))
        if hit is None:
            continue
        r = hr * s.eye
        e = hit + Vector((0, r * 0.55 + hr * s.eye_sink, 0))   # eyeball centre just behind the skin
        fwd = Vector((sx * 0.12, -1, 0)).normalized()
        mb.add(nh.ellipsoid(tuple(e + Vector((0, -r * 0.05, 0))), (r * 1.25, r * 0.75, r * 0.62), subdivisions=3),
               s.sclera or (0.9, 0.88, 0.84))
        mb.add(nh.ellipsoid(tuple(e + fwd * r * 0.62), (r * 0.52, r * 0.2, r * 0.52), subdivisions=2), s.iris)
        mb.add(nh.ellipsoid(tuple(e + fwd * r * 0.70), (r * 0.24, r * 0.16, r * 0.24), subdivisions=2), (0.01, 0.01, 0.01))
        mb.add(nh.ellipsoid(tuple(e + fwd * r * 0.22 + Vector((0, 0, r * (0.80 if s.human_body else 0.66)))), (r * 1.35, r * 0.85, r * 0.22),
                            subdivisions=2), tuple(c * 0.8 for c in s.skin))   # upper lid


# ---------------------------------------------------------------- opt-in anatomical human body

def _loft(rows, sides=28):
    """Closed tube through rows (centre, half-width, front half-depth, back half-depth): every
    section an egg (the front -Y and the back +Y bulge by their own depths), never a box."""
    bm = bmesh.new()
    rings = []
    for c, a, df, db in rows:
        ring = []
        for k in range(sides):
            t = k / sides * math.tau
            sn = math.sin(t)
            ring.append(bm.verts.new(Vector(c) + Vector((a * math.cos(t), (db if sn > 0 else df) * sn, 0))))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([r0[k], r0[j], r1[j], r1[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _frame_ellipsoid(c, radii, x, y, z, subdivisions=3):
    """Ellipsoid with its radii along the given axes."""
    return nh.ellipsoid(tuple(c), radii, subdivisions=subdivisions, rotation=Matrix((x, y, z)).transposed())


def _rot(v, axis, deg):
    return Matrix.Rotation(math.radians(deg), 3, axis) @ v


def _ik(h, a, l1, l2, bend):
    """Knee or elbow of a two-bone limb from h to a, bending toward `bend`."""
    d = a - h
    dist = min(d.length, (l1 + l2) * 0.999)
    u = d.normalized()
    x = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    hgt = math.sqrt(max(0.0, l1 * l1 - x * x))
    perp = (bend - u * bend.dot(u)).normalized()
    return h + u * x + perp * hgt


def _hand(b, fine, s, S, W, d, sx, SKIN):
    """Relaxed hand hanging at the side, palm toward the thigh: palm, thenar pad, a thumb and four
    slightly curled fingers that splay a little so they read apart."""
    n_in = Vector((-sx, 0, 0))                      # palm normal, toward the body
    f = n_in.cross(d).normalized() * sx              # thumb side: forward
    if f.y > 0:
        f = -f
    n_in = d.cross(f).normalized()
    if n_in.x * sx > 0:
        n_in = -n_in
    k = S * (1.0 + 0.15 * (s.bulk - 1.0))           # stockier builds have broader hands
    # palm, wrist and thenar pad go into the body's fuse (smooth wrist); fingers into the fine one
    b.add(_frame_ellipsoid(W + d * S * 0.004, (k * 0.019, k * 0.013, S * 0.022), f, n_in, d), SKIN)
    b.add(_frame_ellipsoid(W + d * S * 0.032, (k * 0.026, k * 0.0105, S * 0.033), f, n_in, d), SKIN)   # palm
    b.add(_frame_ellipsoid(W + d * S * 0.022 + f * k * 0.016 + n_in * k * 0.006, (k * 0.012, k * 0.011, S * 0.02), f, n_in, d), SKIN)
    # fingers: index (thumb side) to little
    for off, ln, r, spread in ((0.0175, 0.041, 0.0060, 7), (0.0060, 0.046, 0.0061, 1), (-0.0060, 0.043, 0.0057, -5),
                               (-0.0170, 0.034, 0.0050, -11)):
        p = W + d * S * 0.052 + f * k * off - n_in * k * 0.002
        dirn = (d * math.cos(math.radians(spread)) + f * math.sin(math.radians(spread))).normalized()
        pts, rad = [p], [k * r]
        for seg, fr in enumerate((0.45, 0.30, 0.25)):
            dirn = (dirn * math.cos(math.radians(16 + 4 * seg)) + n_in * math.sin(math.radians(16 + 4 * seg))).normalized()
            p = p + dirn * S * ln * fr
            pts.append(p)
            rad.append(k * r * (0.95, 0.88, 0.72)[seg])
        fine.add(nh.tube([tuple(v) for v in pts], rad, sides=10))
        fine.add(nh.ellipsoid(tuple(pts[-1]), (k * r * 0.72,) * 3, subdivisions=2))
    # thumb: from the base of the palm, forward and down, tip curling toward the fingers
    t0 = W + d * S * 0.026 + f * k * 0.024 + n_in * k * 0.006
    dirn = (d * 0.80 + f * 0.40 + n_in * 0.12).normalized()
    pts, rad = [t0], [k * 0.0085]
    for seg, ln in enumerate((0.012, 0.019, 0.015)):
        dirn = (dirn * math.cos(math.radians(8)) + n_in * math.sin(math.radians(8))).normalized()
        t0 = t0 + dirn * S * ln
        pts.append(t0)
        rad.append(k * (0.0075, 0.0068, 0.0055)[seg])
    fine.add(nh.tube([tuple(v) for v in pts], rad, sides=10))
    fine.add(nh.ellipsoid(tuple(pts[-1]), (k * 0.0055,) * 3, subdivisions=2))


def _foot(b, fine, s, S, A, sx, SKIN, toe_out=7):
    """Foot flat on the ground under the ankle A: heel, instep arch, ball and five toes."""
    fw = _rot(Vector((0, -1, 0)), 'Z', -sx * toe_out)   # toes turned a little out
    lat = Vector((sx, 0, 0))
    lat = (lat - fw * lat.dot(fw)).normalized()          # outward
    k = S * (1.0 + 0.12 * (s.bulk - 1.0))
    g = Vector((A.x, A.y, 0))
    # heel, instep and ball in the body's fuse (a smooth ankle); the toes in the fine one
    b.add(_frame_ellipsoid(g - fw * S * 0.016 + Vector((0, 0, S * 0.027)), (k * 0.020, S * 0.026, S * 0.027), lat, fw, Vector((0, 0, 1))), SKIN)
    b.add(_frame_ellipsoid(g + fw * S * 0.035 - lat * k * 0.002 + Vector((0, 0, S * 0.026)), (k * 0.024, S * 0.055, S * 0.022), lat, fw,
                           Vector((0, 0, 1))), SKIN)   # instep: rising to the ankle
    b.add(nh.tube([tuple(g - fw * S * 0.026 + Vector((0, 0, S * 0.035))), tuple(A - fw * S * 0.016 + Vector((0, 0, S * 0.07)))],
                  [S * 0.015, S * 0.013], sides=10), SKIN)   # Achilles tendon: the heel rises into the calf
    b.add(_frame_ellipsoid(g + fw * S * 0.090 + Vector((0, 0, S * 0.014)), (k * 0.028, S * 0.028, S * 0.014), lat, fw, Vector((0, 0, 1))), SKIN)  # ball
    toes = ((-0.017, 0.030, 0.0090), (-0.004, 0.026, 0.0058), (0.0065, 0.023, 0.0054), (0.0155, 0.020, 0.0050),
            (0.0235, 0.017, 0.0046))
    for off, ln, r in toes:
        p0 = g + fw * S * 0.092 + lat * k * off + Vector((0, 0, S * r * 1.1))
        p1 = p0 + fw * S * ln * 0.6 + Vector((0, 0, S * r * 0.1))
        p2 = p0 + fw * S * ln + Vector((0, 0, -S * r * 0.35))
        fine.add(nh.tube([tuple(p0), tuple(p1), tuple(p2)], [k * r * 1.05, k * r, k * r * 0.85], sides=10, scale_xy=(1.0, 0.8)))
        fine.add(nh.ellipsoid(tuple(p2), (k * r * 0.85, k * r * 0.85, k * r * 0.7), subdivisions=2))


def _hair(b, s, hc, hr, LOCK):
    """Hair that reads at map size: a thick cap over the crown and back of the skull, and locks
    falling round the back and sides (shoulder length to mid-back with long_hair)."""
    v = s.vault
    b.add(nh.ellipsoid(tuple(hc + Vector((0, hr * 0.16, hr * (0.12 + 0.04 * v)))),
                       (hr * 0.90, hr * (1.0 + 0.1 * (1 - v)), hr * (0.68 + 0.28 * v))), LOCK)
    lh = s.long_hair
    if lh <= 0:
        return
    # the mass behind the neck that the locks lie on, so no gap is left between hair and nape
    b.add(nh.ellipsoid(tuple(hc + Vector((0, hr * 0.62, -hr * (0.45 + 0.9 * lh)))), (hr * 0.70, hr * 0.38, hr * (0.55 + 0.9 * lh))), LOCK)
    n = 17
    for i in range(n):
        ang = math.radians(-100 + 200 * i / (n - 1))           # 0 = straight back
        out = Vector((math.sin(ang), math.cos(ang), 0))
        root = hc + Vector((0, hr * 0.22, hr * 0.05)) + out * hr * 0.76
        side = abs(math.sin(ang))
        ln = hr * (0.8 + 2.7 * lh) * (1.0 - 0.25 * side)
        front = max(0.0, -math.cos(ang))                         # locks in front of the ears fall over the shoulders
        wob = 0.06 * math.sin(i * 2.3)
        # side locks stand a little off the jaw: a narrow gap there bakes as a dark smudge
        mid = root + out * hr * (0.10 + 0.12 * side + wob) + Vector((0, -front * hr * 0.20, -ln * 0.45))
        end = root + out * hr * (0.12 + 0.30 * side) + Vector((0, -front * hr * 0.45 + (1 - side) * hr * 0.20, -ln))
        b.add(nh.tube([tuple(root), tuple(mid), tuple(end)], [hr * 0.22, hr * 0.19, hr * 0.10], sides=10), LOCK)


def build_human(s):
    S = s.stature
    b = nh.MeshBuilder()
    parts = []

    def part():   # a builder for one hand or foot (all skin)
        mbp = nh.MeshBuilder()
        _add = mbp.add
        mbp.add = lambda src, color=(0, 1, 0), **kw: _add(src, color, **kw)
        parts.append(mbp)
        return mbp
    SKIN, LOCK, WRAP = (0, 1, 0), (1, 0, 1), (0, 0, 1)
    zh = S * s.leg
    hr = S * s.head
    hc = Vector((0, -S * 0.012, S - (0.67 + 0.28 * s.vault) * hr - S * 0.01))
    ws, wh, wc = s.shoulder / 0.145, s.hip / 0.11, s.chest / 0.10
    female = s.breasts > 0
    z_sh = S * 0.812 - (s.head - 0.062) * S * 0.5
    lean = math.radians(s.stoop)

    def Z(u):  # torso height parameter: 0 = hip joints, 1 = shoulder line
        return zh + (z_sh - zh) * u

    def C(u, cy):
        z = Z(u)
        return Vector((0, S * cy - math.sin(lean) * (z - zh), z))

    gl = s.glutes
    pec = 0.0 if female else s.pecs   # the pectoral shelf: its lower border a crease across the chest
    rows = [(-0.12, 0.074 * wh, 0.050, 0.050, 0.006), (0.0, 0.099 * wh, 0.056, 0.068 * gl, 0.010),
            (0.10, 0.101 * wh, 0.056, 0.080 * gl, 0.012), (0.20, 0.096 * wh, 0.058, 0.068 * gl, 0.006),
            (0.30, (0.090 * wh + 0.078 * s.waist) / 2, 0.060 * s.belly, 0.056, 0.0),
            (0.40, 0.076 * s.waist, 0.058 * s.belly, 0.050, -0.003), (0.54, 0.084 * wc * (s.waist + 1) / 2, 0.060 * wc, 0.055 * wc, 0.0),
            (0.66, 0.093 * ws, 0.061 * wc, 0.060 * wc, 0.002), (0.72, 0.097 * ws, (0.061 + 0.009 * pec) * wc, 0.062 * wc, 0.002),
            (0.84, 0.100 * ws, (0.062 + 0.006 * pec) * wc, 0.064 * wc, 0.006),
            (0.95, 0.072 * ws, 0.050 * wc, 0.056 * wc, 0.010), (1.07, 0.044 * s.bulk, 0.040 * s.bulk, 0.040 * s.bulk, 0.012)]
    b.add(_loft([(C(u, cy), S * a, S * df, S * db) for u, a, df, db, cy in rows]), SKIN)
    # neck and the trapezius slope to the shoulders
    nb = C(1.0, 0.012)
    b.add(nh.tube([tuple(nb), tuple(hc + Vector((0, hr * 0.25, -hr * 0.70)))], [S * 0.036 * s.bulk, S * 0.033 * s.bulk], sides=16), SKIN)
    for sx in (-1, 1):
        b.add(nh.tube([tuple(nb + Vector((sx * S * 0.02, S * 0.008, S * 0.035))), tuple(C(0.93, 0.012) + Vector((sx * S * 0.092 * ws, 0, 0)))],
                      [S * 0.026 * s.bulk, S * 0.018 * s.bulk], sides=12), SKIN)
        # deltoid, and pectoral plate (male) or breast (female)
        b.add(nh.ellipsoid(tuple(C(0.86, 0.004) + Vector((sx * S * 0.108 * ws, 0, 0))),
                           (S * 0.028 * s.bulk ** 0.5, S * 0.036 * s.bulk ** 0.5, S * 0.042 * s.bulk ** 0.5)), SKIN)
        if female:
            br = s.breasts
            # breast: a soft teardrop low on the chest, angled a little outward
            b.add(_frame_ellipsoid(C(0.63, 0.0) + Vector((sx * S * 0.050, -S * 0.052 * wc, 0)),
                                   (S * 0.036 * br, S * 0.022 * br, S * 0.034 * br),
                                   Vector((1, 0.25 * sx, 0)).normalized(), Vector((-0.25 * sx, 1, 0)).normalized(), Vector((0, 0, 1))), SKIN)
        # buttock
        b.add(nh.ellipsoid(tuple(C(0.06, 0.050 * gl) + Vector((sx * S * 0.046 * wh, 0, 0))),
                           (S * 0.052 * wh, S * 0.040 * gl, S * 0.062)), SKIN)
    # arms (right arm forward, swinging against the legs), elbows a little bent
    arm_len = S * s.arm - S * 0.108
    lu, lf = arm_len / (1 + s.forearm), arm_len * s.forearm / (1 + s.forearm)
    for sx, sw in ((-1, -1), (1, 1)):
        J = C(0.90, 0.004) + Vector((sx * S * 0.106 * ws, 0, 0))
        du = _rot(Vector((sx * 0.10, 0, -1)).normalized(), 'X', 12 * sw)
        E = J + du * lu
        df_ = _rot(Vector((sx * 0.04, 0, -1)).normalized(), 'X', 12 * sw + 18)
        W = E + df_ * lf
        bk = s.bulk
        # one tube from shoulder to wrist: biceps, a smooth elbow, the forearm's swell near the elbow
        b.add(nh.tube([tuple(J), tuple(J.lerp(E, 0.3)), tuple(J.lerp(E, 0.55) + Vector((0, -S * 0.004, 0))), tuple(J.lerp(E, 0.85)), tuple(E),
                       tuple(E.lerp(W, 0.22)), tuple(E.lerp(W, 0.5)), tuple(E.lerp(W, 0.82)), tuple(W)],
                      [S * 0.037 * bk, S * 0.034 * bk, S * 0.035 * bk, S * 0.029 * bk, S * 0.026 * bk,
                       S * 0.028 * bk, S * 0.025 * bk, S * 0.019 * bk, S * 0.0165 * bk], sides=16), SKIN)
        _hand(b, part(), s, S, W, df_, sx, SKIN)
    # legs (left leg forward): two-bone legs from the hip joints to the ankles, knees forward
    st = s.stride * S * 0.6
    for sx, sw in ((-1, 1), (1, -1)):
        H = Vector((sx * S * 0.052 * wh, S * 0.005, zh))
        A = Vector((sx * S * 0.047, -st * sw, S * 0.045))
        L = max((zh - S * 0.045) * 1.005, (A - H).length * 1.012)
        lt, ls = L / (1 + s.shin), L * s.shin / (1 + s.shin)
        K = _ik(H, A, lt, ls, Vector((0, -1, 0)))
        bk = s.bulk
        top = H + Vector((-sx * S * 0.004, 0, S * 0.05))   # starts inside the pelvis, so no rim shows at the hip
        b.add(nh.tube([tuple(top), tuple(H + (K - H) * 0.04), tuple(H.lerp(K, 0.25)), tuple(H.lerp(K, 0.5)), tuple(H.lerp(K, 0.8)), tuple(K),
                       tuple(K.lerp(A, 0.2)), tuple(K.lerp(A, 0.38)), tuple(K.lerp(A, 0.72)), tuple(A)],
                      [S * 0.040 * bk, S * 0.057 * bk, S * 0.054 * bk, S * 0.047 * bk, S * 0.037 * bk, S * 0.032 * bk,
                       S * 0.031 * bk, S * 0.029 * bk, S * 0.022 * bk, S * 0.019 * bk], sides=18), SKIN)
        b.add(nh.ellipsoid(tuple(H.lerp(K, 0.78) + Vector((-sx * S * 0.014, -S * 0.010, 0))), (S * 0.022 * bk, S * 0.022 * bk, S * 0.036)), SKIN)  # vastus medialis
        b.add(nh.ellipsoid(tuple(K + Vector((0, -S * 0.024, S * 0.004))), (S * 0.017, S * 0.010, S * 0.020)), SKIN)   # kneecap
        b.add(nh.ellipsoid(tuple(K.lerp(A, 0.30) + Vector((0, S * 0.014, 0))), (S * 0.030 * bk, S * 0.027 * bk, S * 0.062)), SKIN)  # calf
        _foot(b, part(), s, S, A, sx, SKIN)
    # head, then hair
    human_head(b, s, hc, hr, (1, 0, 0), SKIN)
    _hair(b, s, hc, hr, LOCK)
    if s.wrap:   # hide loincloth: a thong belt with a flap hanging in front and one over the buttocks
        u = 0.24
        c = C(u, 0.003)
        a, df, db = S * 0.094 * wh + S * 0.006, S * 0.059 * s.belly + S * 0.006, S * 0.062 * gl + S * 0.006
        ring = [c + Vector((a * math.cos(t), (db if math.sin(t) > 0 else df) * math.sin(t), 0))
                for t in (k / 24 * math.tau for k in range(25))]
        b.add(nh.tube([tuple(p) for p in ring], [S * 0.008] * len(ring), sides=8), WRAP)
        zb = Z(-0.20)
        # hide flaps over the crotch and the buttocks: flat panels hanging from under the belt. Each
        # starts with a vertical stretch, so the tube's flat axis lies across the body
        zt, zm = Z(u - 0.03), Z(0.0)
        for y0, y1, w in ((-S * 0.063 * s.belly, -S * 0.066, 0.050), (S * 0.090 * gl, S * 0.098 * gl, 0.058)):
            b.add(nh.tube([(0, y0, zt), (0, y0, zm), (0, y1, zb)], [S * w, S * (w + 0.002), S * w], sides=12,
                          scale_xy=(0.28, 1.0)), WRAP)
    return _finish(b, s, S, zh, hc, hr, fine=parts)


def main(spec, ground=(0.45, 0.42, 0.30)):
    nh.run(lambda: build(spec), spec.name, ground=ground, views=((35, 15), (-90, 5), (0, 5)))
