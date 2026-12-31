"""
Shared giant flightless bird for the Neogene / Pleistocene batch (tag "neo"):
terror birds (Phorusrhacos, Kelenken) and moa (Dinornis).

A fused biped caught mid-stride (left leg forward; stride 0 = standing, feet side by side, for
the map's walk to swing the legs from): a feathered body, long
legs with bare scaly shanks and three forward toes, an S-curved neck, a head
with either a tall, hooked, laterally flattened beak (terror birds) or a small
blunt bill (moa), small folded wings (or none) and a short tail plume.
hair > 0 (0..1) gives loose, hair-like plumage (moa) without adding any triangles: the body's own
surface is pushed out in streaky tufts and its lower edge pulled down into a ragged skirt over
the thighs, so the outline isn't a smooth stuffed shape; the game's shader draws the strands
(World/AnimalFur).
build() prints the mapHip for the biped walk: the line where the legs leave the body, so only the
legs swing and not the belly.
Faces -Y, pivot on the ground.
"""

import math
from dataclasses import dataclass

from mathutils import Matrix, Vector, noise

import nh_model as nh

EYE = (0.75, 0.55, 0.15)
PUPIL = (0.02, 0.02, 0.02)
CLAW = (0.15, 0.13, 0.11)


@dataclass
class Spec:
    name: str
    hip: float = 1.0             # hip height
    body: tuple = (0.22, 0.40, 0.25)   # half-width, half-length, half-height
    body_tilt: float = 10.0      # degrees nose-up
    leg_r: float = 0.06
    neck: tuple = ((0, -0.35, 0.15), (0, -0.48, 0.42), (0, -0.50, 0.65))   # offsets from body centre
    neck_r: tuple = (0.12, 0.08, 0.065)
    head_r: float = 0.08
    beak_len: float = 0.30
    beak_h: float = 0.14         # beak depth at the base
    hook: float = 1.0            # 0 = blunt bill, 1 = raptor hook
    wing: float = 0.25           # folded wing length (0 = none)
    tail: float = 0.15
    feather: tuple = (0.35, 0.28, 0.20)
    dark: tuple = (0.20, 0.15, 0.11)
    pale: tuple = (0.70, 0.62, 0.50)
    head_col: tuple = None
    beak_col: tuple = (0.80, 0.68, 0.40)
    leg_col: tuple = (0.55, 0.48, 0.32)
    stride: float = 0.30         # how far the feet are apart front to back (0 = standing)
    shag: float = 0.01
    voxel: float = 0.018
    max_tris: int = 10000
    eye_col: tuple = EYE
    jaw: bool = True             # the beak opens on the map (nh.cut_mouth / mark_jaw)
    hair: float = 0.0            # loose hair-like plumage, 0..1 (0 = none)
    eye_r: float = 0.2           # eye radius, of head_r
    eye_lid: bool = True         # False: wide open, no hood over it
    eye_ring: tuple = None       # colour of the ring round the eye (lashes); default darker skin
    paint: object = None         # paint(co, normal, colour) -> colour or None: the species' own
                                 # colouring of the body, before the eyes and claws go on
    hair_len: float = 0.16       # how far the skirt's locks hang below the body
    beak_wide: float = 0.0       # > 0: a broad, flat bill this many times as wide as deep, keeping
                                 # its width to a rounded tip (an ostrich's), not a tapering cone
    lashes: int = 0              # > 0: this many black lashes along each upper lid (and a short
                                 # row on the lower), curling out from a wide-open eye
    lash_col: tuple = (0.03, 0.025, 0.02)
    head_stations: tuple = None  # opt-in lofted head (no ball head): sections (dy, dz, half width,
                                 # up, down) relative to the head centre, from the bill base back
                                 # to the nape, lofted into one shell that the neck fuses into;
                                 # the eyes are then seated on its surface (eye_at: (dy, dz))
    eye_at: tuple = (-0.3, 0.22)  # with head_stations: eye position (dy, dz) in head_r units
    bill_fn: object = None       # opt-in bill: bill_fn(base, s) -> bmesh replacing the tube beak
                                 # (e.g. nh_b2_quaternary_kit.bill, a keeled loft); base as usual
    detail: bool = False         # opt-in finer parts: knee and heel joints, scutes down the shank, toe
                                 # knuckles, long curved claws and nostrils (default: as before)
    gape: tuple = None           # opt-in (hinge, tip, half width) offsets from the head centre for
                                 # the mouth cut, for a bill_fn bill that isn't straight along -Y


def build(s):
    b = nh.MeshBuilder()
    FEA, LEG, BEAK, HEAD = (1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0)
    bw, bl, bh = s.body
    C = Vector((0, 0.05, s.hip + bh * 0.35))
    tilt = math.radians(s.body_tilt)
    ax = Vector((0, -math.cos(tilt), math.sin(tilt)))
    b.add(nh.ellipsoid(tuple(C), (bw, bl, bh), subdivisions=4,
                       rotation=Matrix.Rotation(-tilt, 3, "X")), FEA)
    b.add(nh.ellipsoid(tuple(C + Vector((0, 0.05, -bh * 0.35))), (bw * 0.85, bl * 0.7, bh * 0.7)), FEA)
    # tail plume
    if s.tail > 0:
        root = C - ax * bl * 0.85
        b.add(nh.tube([tuple(root), tuple(root - ax * s.tail + Vector((0, 0, -s.tail * 0.3)))],
                      [bh * 0.45, bh * 0.15], sides=10, scale_xy=(1.4, 0.6)), FEA)
    # neck + head
    pts = [C + Vector(p) for p in s.neck]
    pts.insert(0, C + ax * bl * 0.55)
    radii = [s.neck_r[0] * 1.1] + list(s.neck_r)
    b.add(nh.tube([tuple(p) for p in pts], radii, sides=12), FEA)
    hc = pts[-1] + Vector((0, -s.head_r * 0.4, s.head_r * 0.3))
    if s.head_stations:
        import nh_b2_quaternary_kit as qk
        head_shell = lambda: qk.loft([(tuple(hc + Vector((0, dy, dz))), w, u, d)  # noqa: E731
                                      for dy, dz, w, u, d in s.head_stations], sides=28, sub=4)
        b.add(head_shell(), HEAD)
    else:
        b.add(nh.ellipsoid(tuple(hc), (s.head_r * 0.85, s.head_r * 1.2, s.head_r)), HEAD)
    # beak: tall, laterally compressed tube with a downward hook
    base = hc + Vector((0, -s.head_r * 0.8, -s.head_r * 0.1))
    n = 6
    bpts, br = [], []
    for i in range(n + 1):
        t = i / n
        y = -s.beak_len * t
        z = -s.hook * s.beak_h * 0.8 * nh.smoothstep(0.7, 1.0, t) ** 1.2 - s.beak_h * 0.1 * t
        bpts.append(tuple(base + Vector((0, y, z))))
        if s.beak_wide > 0:  # broad and flat to a rounded, spoon-like tip
            br.append(max(s.beak_h * 0.5 * (1 - 0.15 * t) * math.sqrt(max(0.0, 1 - nh.smoothstep(0.78, 1.0, t) ** 2)), s.voxel * 0.6))
        else:
            br.append(max(s.beak_h * 0.5 * (1 - 0.55 * t ** 2.0) * (1 - 0.6 * nh.smoothstep(0.8, 1.0, t)), s.voxel * 0.6))
    if s.bill_fn is not None:
        b.add(s.bill_fn(base, s), BEAK)
    elif s.beak_wide > 0:
        b.add(nh.tube(bpts, br, sides=14, scale_xy=(s.beak_wide, 1.0)), BEAK)
    else:
        b.add(nh.tube(bpts, br, sides=12, scale_xy=(0.45 if s.hook > 0.3 else 0.8, 1.0)), BEAK)
    # wings folded on the flanks
    if s.wing > 0:
        for sx in (-1, 1):
            w0 = C + Vector((sx * bw * 0.85, -bl * 0.35, bh * 0.25))
            b.add(nh.tube([tuple(w0), tuple(w0 + Vector((sx * 0.02, s.wing, -s.wing * 0.35)))], [bh * 0.25, bh * 0.08],
                          sides=8, scale_xy=(0.45, 1.0)), FEA)
    # legs (left forward)
    claws = []
    for sx, sw in ((-1, 1), (1, -1)):
        r = s.leg_r
        hipj = C + Vector((sx * bw * 0.55, 0.02, -bh * 0.3))
        foot = Vector((sx * bw * 0.45, 0.05 - sw * s.stride, 0.0))
        knee = Vector((sx * bw * 0.6, hipj.y - s.hip * 0.18, s.hip * 0.72))
        ankle = foot + Vector((0, s.hip * 0.10 + 0.04 * sw * min(1.0, s.stride / 0.3), s.hip * 0.38))
        b.add(nh.ellipsoid(tuple(hipj.lerp(knee, 0.4)), (r * 1.8, r * 2.2, r * 3.2)), FEA)   # drumstick
        b.add(nh.tube([tuple(knee), tuple(ankle)], [r * 1.3, r * 0.75], sides=10), LEG)
        b.add(nh.tube([tuple(ankle), tuple(foot + Vector((0, 0, r * 0.5)))], [r * 0.7, r * 0.6], sides=10), LEG)
        for a in (-0.45, 0.0, 0.45):
            d = Vector((math.sin(a), -math.cos(a), 0))
            tip = foot + d * s.hip * 0.16 + Vector((0, 0, r * 0.3))
            b.add(nh.tube([tuple(foot + Vector((0, 0, r * 0.5))), tuple(tip)], [r * 0.5, r * 0.3], sides=8), LEG)
            claws.append((tip, d, r))
        b.add(nh.tube([tuple(foot + Vector((0, 0, r * 0.5))), tuple(foot + Vector((0, s.hip * 0.06, r * 0.3)))],
                      [r * 0.4, r * 0.25], sides=6), LEG)
        if s.detail:
            b.add(nh.ellipsoid(tuple(knee), (r * 1.5, r * 1.6, r * 1.5), subdivisions=2), LEG)                     # the knee
            b.add(nh.ellipsoid(tuple(ankle + Vector((0, r * 0.4, 0))), (r * 1.05, r * 1.15, r * 1.0), subdivisions=2), LEG)  # the heel
            for k in range(1, 8):                                    # scutes: plates down the front of the shank and tarsus
                t = k / 8
                pp = knee.lerp(ankle, t) if t < 0.5 else ankle.lerp(foot + Vector((0, 0, r * 0.5)), (t - 0.5) * 2)
                rr = r * (1.0 - 0.3 * t)
                b.add(nh.ellipsoid(tuple(pp + Vector((0, -rr * 0.25, 0))), (rr * 0.95, rr * 1.0, r * 0.26), subdivisions=1), LEG)
            for a in (-0.45, 0.0, 0.45):
                d = Vector((math.sin(a), -math.cos(a), 0))
                for j in (0.4, 0.75):                                # toe knuckles
                    b.add(nh.ellipsoid(tuple(foot + d * s.hip * 0.16 * j + Vector((0, 0, r * 0.45))), (r * 0.58,) * 3, subdivisions=1), LEG)
    fused = b.fuse(voxel=s.voxel, smooth=4, smooth_factor=0.5, max_tris=s.max_tris)
    fused.normal_update()
    if s.hair > 0:
        shag_plumage(fused, s, hc)
    # the gape: from the corner of the mouth, just in front of the eye, along the middle of the
    # beak to where its tip starts (a hook stays on the upper jaw)
    tip_t = 0.7 if s.hook > 0.3 else 0.95
    gape_hinge = hc + Vector((0, -s.head_r * 0.55, -s.head_r * 0.15))
    gape_tip = Vector(bpts[round(tip_t * n)])
    beak_w = s.beak_h * 0.5 * (s.beak_wide if s.beak_wide > 0 else 0.45 if s.hook > 0.3 else 0.8)
    if s.gape is not None:
        gape_hinge, gape_tip, beak_w = hc + Vector(s.gape[0]), hc + Vector(s.gape[1]), s.gape[2]
    reach = 1.0 if s.hook > 0.3 else 1.25
    if s.jaw:
        nh.cut_mouth(fused, gape_hinge, gape_tip, beak_w, reach=reach)
    for v in fused.verts:
        if v.co.z > s.hip * 0.75:
            v.co += v.normal * s.shag * max(0.0, noise.noise(Vector((v.co.x * 25, v.co.y * 25, v.co.z * 10))))
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for l in f.loops:
            t = l[col]
            p, nrm = l.vert.co, l.vert.normal
            if t[2] > 0.5 and t[0] < 0.5:
                c = s.beak_col
            elif t[1] > 0.5 and t[0] < 0.5:
                c = s.leg_col
                if s.hair:  # loose plumage reaches the knee: no bare pale cuff under the skirt
                    c = nh.lerp(c, s.dark, nh.smoothstep(s.hip * 0.5, s.hip * 0.6, p.z))
            else:
                c = s.feather
                c = nh.lerp(c, s.dark, 0.6 * nh.smoothstep(0.3, 0.9, nrm.z))
                c = nh.lerp(c, s.pale, (0.3 if s.hair else 0.7) * nh.smoothstep(-0.1, -0.8, nrm.z))  # under loose plumage the belly isn't a pale patch
                if t[1] > 0.5 and s.head_col:
                    c = s.head_col
                c = nh.lerp(c, s.dark, 0.25 * max(0.0, noise.noise(p * 18)))
                if s.hair and t[1] < 0.5:
                    # loose plumage isn't one even colour: streaks running down the fall of the
                    # feathers, some a little lighter and more golden, some a little deeper and
                    # redder, around the bird's own colour (as much lighter as darker, so the bird
                    # keeps its overall shade)
                    q = Vector((p.x * 34, p.y * 34 - p.z * 14, p.z * 5))
                    streak = max(-1.0, min(1.0, noise.noise(q) * 1.6))           # -1..1
                    fleck = max(-1.0, min(1.0, noise.noise(p * 60) * 1.6))
                    k = s.hair * (0.16 * streak + 0.06 * fleck)                  # brightness, +-22 %
                    hue = s.hair * 0.05 * noise.noise(q * 0.5 + Vector((7.3, 1.1, 4.2)))
                    c = (min(1.0, c[0] * (1 + k + hue)), min(1.0, c[1] * (1 + k)), min(1.0, c[2] * (1 + k - hue)))
            if s.paint is not None:
                c = s.paint(p, nrm, c) or c
            l[col] = (c[0], c[1], c[2], 1.0)
    mb = nh.MeshBuilder()
    mb.add(fused)
    if s.jaw:
        nh.mouth_inside(mb, gape_hinge, gape_tip, beak_w, gape=s.beak_h * 0.16)
    head_skin = s.head_col or s.feather
    ref = head_shell() if s.head_stations else None
    for sx in (-1, 1):
        out = Vector((sx * 0.9, -0.3, 0.25)).normalized()
        e = hc + Vector((sx * s.head_r * 0.85, -s.head_r * 0.3, s.head_r * 0.22))
        if ref is not None:
            o = hc + Vector((sx * s.head_r * 4, s.head_r * s.eye_at[0], s.head_r * s.eye_at[1]))
            hit, nrm = qk.surface_point(ref, o, (-sx, 0, 0))
            if hit is not None:
                e, out = hit, (nrm + Vector((0, -0.15, 0.05))).normalized()
        nh.eye(mb, e, out, s.head_r * s.eye_r, head_skin, iris=s.eye_col, lid=s.eye_lid, socket=s.eye_ring)
        if s.lashes > 0:
            add_lashes(mb, e, out, s.head_r * s.eye_r, s.lashes, s.lash_col)
    if ref is not None:
        ref.free()
    for tip, d, r in claws:
        if s.detail:   # a long, curved, side-flattened claw
            mb.add(nh.tube([tuple(tip - d * r * 0.5), tuple(tip + d * r * 1.3 + Vector((0, 0, -r * 0.1))),
                            tuple(tip + d * r * 2.4 + Vector((0, 0, -r * 0.9)))], [r * 0.55, r * 0.38, 0.0], sides=8,
                           scale_xy=(0.65, 1.0)), CLAW)
        else:
            mb.add(nh.tube([tuple(tip - d * r * 0.3), tuple(tip + d * r * 1.2 + Vector((0, 0, -r * 0.3)))], [r * 0.3, 0.0],
                           sides=6), CLAW)
    if s.detail and s.bill_fn is None:   # nostrils: a dark slit on each side of the upper bill near its base
        hw = s.beak_h * 0.5 * (s.beak_wide if s.beak_wide > 0 else 0.45 if s.hook > 0.3 else 0.8)
        for sx in (-1, 1):
            mb.add(nh.ellipsoid((sx * hw * 0.85, base.y - s.beak_len * 0.2, base.z + s.beak_h * 0.1),
                                (max(hw * 0.14, s.voxel * 0.35), s.beak_len * 0.09, s.beak_h * 0.06), subdivisions=1), s.dark)
    obj = mb.to_object(s.name)
    if s.jaw:
        nh.mark_jaw(obj, gape_hinge, gape_tip, beak_w, depth=s.beak_h * 0.6, reach=reach)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    belly = s.hip - 0.7 * bh  # underside of the body, where the legs come out
    print(f"{s.name}: hip at {s.hip:.3f}, height {top:.3f}, mapHip ~ {belly / top:.2f} (legs leave the body; hip joint {s.hip / top:.2f})")
    return obj


def add_lashes(mb, at, out, r, count, col):
    """Lashes round a wide-open eye (at, out, r as nh.eye): a row of fine black bristles along the
    upper lid, longest over the middle, sweeping out and up and curling at the tips, and a short,
    sparse row under the eye."""
    out = Vector(out).normalized()
    up = (Vector((0, 0, 1)) - out * out.z).normalized()
    side = out.cross(up).normalized()
    centre = Vector(at) - out * r * 0.3

    def row(n, upper, length, thick, spread):
        for k in range(n):
            a = -spread + 2 * spread * k / max(1, n - 1)          # along the lid, radians from the top
            radial = (up * math.cos(a) + side * math.sin(a)) * (1 if upper else -1)
            base = centre + radial * r * 1.05 + out * r * 0.55
            ln = r * length * (0.55 + 0.45 * math.cos(a * 1.1))    # longest over the middle
            mid = base + (radial * 0.4 + out * 0.9).normalized() * ln * 0.55
            tip = mid + (radial * 0.85 + out * 0.35).normalized() * ln * 0.45  # curling up at the tip
            mb.add(nh.tube([tuple(base), tuple(mid), tuple(tip)], [r * thick, r * thick * 0.7, 0.0], sides=4), col)

    row(count, True, 0.85, 0.07, 1.05)
    row(max(3, count // 3), False, 0.45, 0.05, 0.9)


def shag_plumage(fused, s, head):
    """Loose plumage out of the body's own vertices: streaks pushed out along the surface, and the
    flanks and belly pulled down into uneven locks (longest on the sides, none on the head)."""
    col = fused.loops.layers.color.get("Col")
    feathered = set()
    for f in fused.faces:
        for l in f.loops:
            t = l[col]
            if t[0] > 0.5 and t[1] < 0.5 and t[2] < 0.5:
                feathered.add(l.vert)
    moves = {}
    for v in feathered:
        p, n = v.co, v.normal
        if (p - head).length < s.head_r * 2.0 or p.z < s.hip * 0.6:
            continue
        # streaks: noise stretched along the fall of the feathers (down and back)
        streak = noise.noise(Vector((p.x * 40, p.y * 40 - p.z * 10, p.z * 6)))
        lift = s.hair * s.hair_len * 0.1 * max(0.0, streak)
        hang = nh.smoothstep(0.2, -0.8, n.z) * nh.smoothstep(s.hip * 0.6, s.hip * 0.8, p.z)
        lock = max(0.0, noise.noise(Vector((p.x * 22, p.y * 22, 1.7))) + 0.35)  # one lock longer than the next
        drop = s.hair * s.hair_len * hang * lock
        moves[v] = n * lift + Vector((0, drop * 0.25, -drop))
    for v, d in moves.items():
        v.co += d


def main(spec, ground=(0.45, 0.42, 0.30)):
    nh.run(lambda: build(spec), spec.name, ground=ground, views=((35, 15), (-90, 5), (0, 5)))
