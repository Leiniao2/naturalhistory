"""
Procedural Acinonyx pardinensis (giant cheetah, Late Pliocene to Middle
Pleistocene of Eurasia and Africa, ~3-0.5 Ma) for map colonies.

A cheetah about twice as heavy as the living one (60-120 kg) and nearly lion
height, but still a sprinter. Modelled as a scaled-up living cheetah (the only
guide to its look), a little more robust in the limbs (its humerus and fibula
were sturdier) and with a slightly longer, less domed face (its skull is less
short and deep than the modern cheetah's):
  * small round head on a moderately long neck, high-set forward eyes, small
    rounded ears set wide, short muzzle;
  * deep, narrow chest reaching the elbows and a sharply tucked waist (the
    greyhound line), long slender legs on small compact paws, the back highest
    over the shoulders and loins;
  * long tail hanging low with the tip curling up.
Coat (inferred from the living cheetah): tawny with solid round black spots,
white belly, throat and inner legs, black tear lines from the eyes to the
mouth, black ear backs, dark rings on the last third of the tail and a white tip.

Custom cheetah geometry written for this species on top of the shared cat helpers
in nh_sabretooth.py (Surface, fur_displace, closeup) and nh_model.
Faces -Y, pivot on the ground.

--rest: the resting pose (AcinonyxPardinensisRest.fbx, species.json restModel); not leg-animated.
No sabre canines to clear, so this is the plain lion.py/panthera_onca.py sphinx treatment: torso
and tail are built exactly as for the walker (in a sub-builder) and lowered as a rigid group
(DROP); the separately-fused head shell is instead built directly in the final frame, by
shifting the module-level HEAD_C constant down by DROP before head() (and find_eyes/tear_lines/
details/Painter, which all key off HEAD_C too) run - so no second translate or hidden seam at the
neck join, which was built reaching for the shifted HEAD_C from the start. Legs are new, pose-
specific anatomy built directly in the final frame. Position lookups elsewhere (Painter's trunk-
table comparisons, spot_decals' tail check) go through _pa(), which recovers the pre-DROP
standing-frame position of a point in the translated torso.

Usage:
  blender --background --python tools/blender/acinonyx_pardinensis.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/AcinonyxPardinensis.fbx (AcinonyxPardinensisRest.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_sabretooth as st  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

NAME = "AcinonyxPardinensis"

COAT = (0.80, 0.62, 0.36)
COAT_DARK = (0.70, 0.52, 0.28)
PALE = (0.95, 0.91, 0.82)
SPOT = (0.05, 0.04, 0.03)
NOSE = (0.12, 0.09, 0.08)
EYE = (0.72, 0.52, 0.18)

VOXEL = 0.0235   # a little coarser than r0 to pay for the spot discs
HEAD_VOXEL = 0.0088
MAX_TRIS = 19000

# ---------------------------------------------------------------- layout (metres, shoulder ~0.90)

# trunk cross-sections: (y, top z, bottom z, half width)
TRUNK = [
    (-0.54, 0.76, 0.52, 0.085),
    (-0.47, 0.84, 0.48, 0.110),
    (-0.38, 0.895, 0.455, 0.130),
    (-0.27, 0.885, 0.450, 0.140),
    (-0.16, 0.870, 0.470, 0.138),
    (-0.05, 0.865, 0.520, 0.128),
    (0.06, 0.870, 0.585, 0.112),
    (0.17, 0.878, 0.630, 0.100),
    (0.28, 0.884, 0.635, 0.104),
    (0.39, 0.880, 0.615, 0.112),
    (0.50, 0.860, 0.620, 0.112),
    (0.60, 0.825, 0.650, 0.098),
    (0.66, 0.795, 0.680, 0.078),
]

HEAD_C = Vector((0.0, -0.785, 0.875))   # cranium centre
TAIL_ROOT = Vector((0.0, 0.655, 0.785))
TAIL = [(0, 0.0, 0.0), (0, 0.11, -0.05), (0, 0.20, -0.17), (0, 0.25, -0.35), (0, 0.27, -0.53),
        (0, 0.30, -0.66), (0, 0.37, -0.72), (0, 0.45, -0.70), (0, 0.50, -0.63)]
TAIL_R = [0.045, 0.038, 0.034, 0.031, 0.030, 0.030, 0.030, 0.031, 0.028]

REST = "--rest" in sys.argv       # lying prone (AcinonyxPardinensisRest.fbx), opt-in: default behaviour is unchanged
DROP = 0.45  # how far the torso (and, via the HEAD_C shift, the head) are lowered for REST - close
             # to the chest's own lowest point (TRUNK's min bottom_z is 0.45, at the deep chest,
             # y=-0.27) so the brisket actually reaches the ground instead of floating on struts


def _pa(p):
    """p, moved back into the standing (walker) frame that Painter's and spot_decals' position
    checks (trunk_at, the back-darkening and belly/inner/throat thresholds, tail_param) were
    written for. REST lowers the torso by DROP as a rigid group."""
    return Vector((p.x, p.y, p.z + DROP)) if REST else p


def trunk_at(y):
    """Interpolated (top, bottom, half width) of the trunk at y."""
    if y <= TRUNK[0][0]:
        return TRUNK[0][1:]
    for a, b in zip(TRUNK, TRUNK[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            t = t * t * (3 - 2 * t)
            return tuple(a[i] + (b[i] - a[i]) * t for i in (1, 2, 3))
    return TRUNK[-1][1:]


# ---------------------------------------------------------------- anatomy

def torso(b):
    y = TRUNK[0][0]
    while y <= TRUNK[-1][0] + 1e-6:
        top, bot, hw = trunk_at(y)
        zc = (top + bot) * 0.5
        rz = (top - bot) * 0.5
        # egg section: a little wider in the upper half (ribs) than at the keel
        b.add(nh.ellipsoid((0, y, zc + rz * 0.06), (hw, 0.10, rz), subdivisions=3,
                           deform=lambda v: 1.0 - 0.10 * max(0.0, -v.z) * (1 - abs(v.y))), COAT)
        y += 0.025
    # shoulder blades riding high, the sternum keel between the forelegs
    for sx in (-1, 1):
        b.add(nh.ellipsoid((sx * 0.080, -0.40, 0.77), (0.045, 0.10, 0.12)), COAT)
    b.add(nh.ellipsoid((0, -0.45, 0.57), (0.065, 0.08, 0.07)), COAT)
    # neck: slim, rising forward from the withers to the back of the skull
    base = Vector((0, -0.46, 0.76))
    top = HEAD_C + Vector((0, 0.06, -0.02))
    mid = (base + top) * 0.5 + Vector((0, 0.0, 0.025))
    b.add(nh.tube([tuple(base), tuple(mid), tuple(top)], [0.115, 0.085, 0.058], sides=16, scale_xy=(0.82, 1.0)),
          COAT)
    b.add(nh.ellipsoid(tuple((base + top) * 0.5 + Vector((0, 0.01, -0.045))), (0.06, 0.14, 0.065)), COAT)  # throat


def head(b):
    """Cheetah face: broad, high cranium and cheekbones at eye level tapering to a short,
    narrow muzzle (a heart-shaped face from the front); large forward eyes set high under a
    brow ridge with a clear stop; small nose on a narrow bridge; receding chin; small round
    ears set wide and low on the sides of the crown."""
    h = lambda x, y, z: tuple(HEAD_C + Vector((x, y, z)))
    b.add(nh.tube([h(0, 0.13, -0.035), h(0, 0.05, -0.012)], [0.064, 0.064], sides=16, scale_xy=(0.85, 1.0)),
          COAT)                                                                            # neck stub
    # broad, low-domed cranium
    b.add(nh.ellipsoid(h(0, 0.015, 0.010), (0.066, 0.082, 0.064), subdivisions=4), COAT)
    b.add(nh.ellipsoid(h(0, -0.024, 0.016), (0.056, 0.052, 0.052), subdivisions=4,
                       rotation=_rot_x(-0.35)), COAT)                                    # forehead sloping to the nose
    for sx in (-1, 1):
        # cheekbones (zygomatic arch) flaring at and behind the eyes: the widest part of the face
        b.add(nh.ellipsoid(h(sx * 0.048, -0.016, -0.008), (0.034, 0.060, 0.031),
                           rotation=_rot_z(sx * 0.25)), COAT)
        # brow ridge arching over each eye
        b.add(nh.tube([h(sx * 0.014, -0.078, 0.030), h(sx * 0.034, -0.080, 0.036), h(sx * 0.054, -0.060, 0.030)],
                      [0.007, 0.008, 0.006], sides=10), COAT)
        # masseter / jaw corner below the cheekbones
        b.add(nh.ellipsoid(h(sx * 0.028, -0.012, -0.040), (0.021, 0.044, 0.022)), COAT)
        # lower cheek filling out from the cheekbone to the whisker pad
        b.add(nh.ellipsoid(h(sx * 0.034, -0.072, -0.026), (0.025, 0.036, 0.025)), COAT)
        # whisker pads either side of the nose
        b.add(nh.ellipsoid(h(sx * 0.019, -0.110, -0.031), (0.023, 0.025, 0.021)), COAT)
    # narrow nose bridge from the stop between the eyes down to the nose
    b.add(nh.tube([h(0, -0.050, 0.036), h(0, -0.098, 0.016), h(0, -0.134, -0.002)], [0.024, 0.019, 0.014],
                  sides=14, scale_xy=(1.05, 0.9)), COAT)
    # short muzzle body (narrower than the face)
    b.add(nh.tube([h(0, -0.050, -0.010), h(0, -0.100, -0.020), h(0, -0.126, -0.026)], [0.034, 0.027, 0.019],
                  sides=16, scale_xy=(1.05, 0.95)), COAT)
    # lower jaw, small receding chin
    b.add(nh.tube([h(0, -0.010, -0.046), h(0, -0.075, -0.053), h(0, -0.110, -0.051)], [0.030, 0.020, 0.012],
                  sides=12, scale_xy=(1.1, 0.75)), COAT)
    for sx in (-1, 1):
        # small, rounded ears set wide on the sides of the crown, facing forward-out
        rot = _rot_z(-sx * 0.55) @ _rot_y(-sx * 0.18)
        b.add(nh.ellipsoid(h(sx * 0.054, 0.020, 0.064), (0.031, 0.016, 0.029), rotation=rot,
                           deform=_ear_shape), COAT)


def _ear_shape(v):
    """Rounded, broad-topped ear outline (a squircle in x-z), narrowing into the skull below."""
    k = (abs(v.x) ** 3 + abs(v.y) ** 3 + abs(v.z) ** 3) ** (-1.0 / 3.0)
    return min(k, 1.18) * (1.0 - 0.22 * max(0.0, -v.z))


def _rot_x(a):
    from mathutils import Matrix
    return Matrix.Rotation(a, 3, "X")


def _rot_z(a):
    from mathutils import Matrix
    return Matrix.Rotation(a, 3, "Z")


def _rot_y(a):
    from mathutils import Matrix
    return Matrix.Rotation(a, 3, "Y")


def front_leg(b, x, stride):
    sh = Vector((x * 0.95, -0.44, 0.66))
    elbow = Vector((x * 1.05, -0.34, 0.47))
    wrist = Vector((x, -0.38 + stride, 0.115))
    foot = Vector((x, -0.41 + stride, 0.035))
    b.add(nh.ellipsoid(tuple((sh + elbow) * 0.5 + Vector((0, 0.005, 0.01))), (0.050, 0.075, 0.12)), COAT)  # upper arm
    b.add(nh.tube([tuple(elbow + Vector((0, 0.025, 0.02))), tuple(elbow * 0.6 + wrist * 0.4), tuple(wrist)],
                  [0.050, 0.040, 0.027], sides=12, scale_xy=(0.85, 1.0)), COAT)          # forearm
    b.add(nh.ellipsoid(tuple(elbow * 0.75 + wrist * 0.25 + Vector((0, -0.01, 0))), (0.040, 0.048, 0.085)), COAT)
    b.add(nh.tube([tuple(wrist), tuple(foot + Vector((0, 0.01, 0.01)))], [0.026, 0.024], sides=10), COAT)  # pastern
    paw(b, Vector((foot.x, foot.y - 0.02, 0)), 0.042)


def hind_leg(b, x, stride):
    hip = Vector((x * 0.85, 0.50, 0.74))
    knee = Vector((x * 1.05, 0.38, 0.46))
    hock = Vector((x, 0.58 + stride * 0.5, 0.20))
    foot = Vector((x, 0.52 + stride, 0.035))
    b.add(nh.ellipsoid(tuple(hip * 0.55 + knee * 0.45 + Vector((0, 0.02, 0))), (0.075, 0.12, 0.17)), COAT)  # thigh
    b.add(nh.tube([tuple(knee + Vector((0, 0.01, 0.02))), tuple(knee * 0.5 + hock * 0.5), tuple(hock)],
                  [0.055, 0.042, 0.026], sides=12, scale_xy=(0.8, 1.0)), COAT)            # gaskin
    b.add(nh.ellipsoid(tuple(knee * 0.65 + hock * 0.35 + Vector((0, 0.015, 0))), (0.040, 0.06, 0.08)), COAT)
    b.add(nh.tube([tuple(hock + Vector((0, 0.012, 0.0))), tuple(foot + Vector((0, 0.02, 0.01)))], [0.024, 0.022],
                  sides=10), COAT)                                                          # long metatarsus
    paw(b, Vector((foot.x, foot.y - 0.01, 0)), 0.038)


CLAWS = []


def paw(b, c, r):
    """Small, compact, oval cheetah foot with four toes and semi-exposed claws."""
    b.add(nh.ellipsoid((c.x, c.y, 0.032), (r * 0.95, r * 1.2, 0.034)), COAT)
    for a in (-0.70, -0.24, 0.24, 0.70):
        tx = c.x + math.sin(a) * r * 0.85
        ty = c.y - math.cos(a) * r * 0.95
        b.add(nh.ellipsoid((tx, ty, 0.020), (r * 0.30, r * 0.36, 0.022)), COAT)
        d = Vector((math.sin(a) * 0.3, -1.0, 0.0)).normalized()
        CLAWS.append((Vector((tx, ty, 0.016)) + d * r * 0.30, d))


def tail(b):
    pts = [tuple(TAIL_ROOT + Vector(p)) for p in TAIL]
    b.add(nh.tube(pts, TAIL_R, sides=12), COAT)
    b.add(nh.ellipsoid(pts[-1], (TAIL_R[-1],) * 3), COAT)
    return [Vector(p) for p in pts]


def tail_rest(b):
    """tail()'s own curve, flattened (z offsets x 0.4): trails back along the ground instead of
    curling up. Pre-DROP coordinates - built into the group that gets lowered with the torso."""
    pts = [tuple(TAIL_ROOT + Vector((p[0], p[1], p[2] * 0.4))) for p in TAIL]
    b.add(nh.tube(pts, TAIL_R, sides=12), COAT)
    b.add(nh.ellipsoid(pts[-1], (TAIL_R[-1],) * 3), COAT)
    return [Vector(p) for p in pts]


def front_leg_rest(b, x):
    """Folded forward, sphinx-style: the upper arm takes most of the drop from the (lowered)
    shoulder down to near ground level, then the forearm lies forward almost flat along the
    ground to the small compact paw ahead of the chest. Final-frame (post-DROP) coordinates -
    new anatomy, not translated."""
    shoulder = Vector((x * 0.95, -0.40, 0.32))
    reach = (HEAD_C.y - shoulder.y) * 0.32   # stop well short of the head (HEAD_C.y is unaffected by DROP)
    elbow = Vector((x * 1.05, shoulder.y + reach * 0.25, 0.075))
    b.add(nh.tube([tuple(shoulder), tuple(elbow)], [0.052, 0.044], sides=12, scale_xy=(0.7, 1.0)), COAT)  # upper arm, folded down
    b.add(nh.ellipsoid(tuple(elbow), (0.044, 0.052, 0.045)), COAT)                      # elbow
    wrist = Vector((x, shoulder.y + reach, 0.045))
    mid = (elbow + wrist) * 0.5 + Vector((0, 0, 0.003))
    b.add(nh.tube([tuple(elbow), tuple(mid), tuple(wrist)], [0.038, 0.030, 0.025], sides=12), COAT)  # forearm, lying flat forward
    b.add(nh.ellipsoid(tuple(mid), (0.032, 0.044, 0.026)), COAT)                        # forearm flexors
    paw(b, Vector((wrist.x, wrist.y - 0.018, 0)), 0.042)


def hind_leg_rest(b, x):
    """Tucked under/beside the lowered haunch: the thigh takes most of the drop, the gaskin and
    hock then folding nearly flat forward under the belly."""
    haunch = Vector((x * 0.85, 0.42, 0.23))
    b.add(nh.ellipsoid(tuple(haunch), (0.075, 0.12, 0.11)), COAT)
    knee = Vector((x * 1.05, 0.34, 0.06))
    b.add(nh.tube([tuple(haunch), tuple(knee)], [0.06, 0.04], sides=12, scale_xy=(0.7, 1.0)), COAT)   # thigh, folded down
    hock = Vector((x * 1.08, 0.24, 0.045))
    b.add(nh.tube([tuple(knee), tuple(hock)], [0.032, 0.024], sides=10), COAT)          # gaskin, lying flat forward
    b.add(nh.ellipsoid(tuple(knee.lerp(hock, 0.4)), (0.026, 0.04, 0.022)), COAT)        # calf
    paw(b, Vector((hock.x, hock.y - 0.015, 0)), 0.038)


# ---------------------------------------------------------------- paint

def spots(p, freq, size):
    q = p * freq + Vector((5.0, 2.5, 1.25))
    dist, pts = noise.voronoi(q, distance_metric="DISTANCE")
    h = noise.noise(pts[0] * 2.7) * 0.5 + 0.5
    r = size * (0.75 + 0.45 * h)
    return 1.0 - nh.smoothstep(r - 0.13, r + 0.07, dist[0])


class Painter:
    def __init__(self, tail_pts, eyes, tears):
        self.tail_pts = tail_pts
        self.eyes = eyes
        self.tears = tears
        lens = [(b - a).length for a, b in zip(tail_pts, tail_pts[1:])]
        self.lens, self.total = lens, sum(lens)

    def tail_param(self, p):
        best, best_t, acc = 1e9, 0.0, 0.0
        for (a, b), ln in zip(zip(self.tail_pts, self.tail_pts[1:]), self.lens):
            ab = b - a
            t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
            d = (p - (a + ab * t)).length
            if d < best:
                best, best_t = d, (acc + t * ln) / self.total
            acc += ln
        return best, best_t

    def __call__(self, p, n):
        pa = _pa(p)   # standing-frame position (REST lowers the torso by DROP as a rigid group)
        q = p - HEAD_C   # HEAD_C is itself shifted for REST before this runs, so p (not pa) is right here
        on_head = q.y < 0.075 and q.length < 0.16
        # base coat: tawny back, paler flanks, white belly / inner legs / throat
        c = nh.lerp(nh.lerp(PALE, COAT, 0.6), COAT, nh.smoothstep(-0.3, 0.35, n.z))
        c = nh.lerp(c, COAT_DARK, 0.5 * nh.smoothstep(0.7, 0.98, n.z) * nh.smoothstep(0.7, 0.82, pa.z))
        top, bot, hw = trunk_at(pa.y)
        belly = 0.0
        if -0.55 < pa.y < 0.66 and pa.z > 0.3:
            belly = nh.smoothstep(-0.2, -0.65, n.z) * (1.0 - nh.smoothstep(bot + 0.06, bot + 0.14, pa.z))
        inner = 0.0
        if pa.z < 0.62:
            inner = nh.smoothstep(0.2, 0.6, -n.x * math.copysign(1, p.x)) * nh.smoothstep(0.03, 0.06, abs(p.x))
        throat = 0.0
        if not on_head and pa.y < -0.45 and pa.z > 0.55:
            throat = nh.smoothstep(-0.05, -0.5, n.z)
        white = min(1.0, belly * 0.9 + inner * 0.55 + throat * 0.85)
        c = nh.lerp(c, PALE, white)

        td, tt = self.tail_param(pa)
        if td < 0.065 and p.y > TAIL_ROOT.y - 0.01:
            # spots on the base two thirds, then 5 black rings and a white tip
            if tt < 0.62:
                c = nh.lerp(c, SPOT, _FACE_SPOT[0] if _FACE_SPOT[0] is not None else spots(p, 16.0, 0.30))
            elif tt < 0.93:
                ring = 0.5 + 0.5 * math.cos((tt - 0.62) / 0.31 * 5 * math.tau)
                c = nh.lerp(c, SPOT, nh.smoothstep(0.35, 0.6, ring))
            else:
                c = nh.lerp(c, PALE, 0.9)
            return c
        if on_head:
            # pale muzzle, chin and eye-rings; black tear lines; spots only on the crown
            muzzle = nh.smoothstep(-0.095, -0.115, q.y) * nh.smoothstep(-0.018, -0.034, q.z)
            chin = nh.smoothstep(-0.04, -0.06, q.z)
            c = nh.lerp(c, PALE, max(muzzle, chin) * 0.85)
            for e in self.eyes:
                d = p - e
                r = d.length
                c = nh.lerp(c, PALE, 0.8 * (1 - nh.smoothstep(0.016, 0.030, r)) * (0.55 + 0.45 * nh.smoothstep(0.0, -0.014, d.z)))
                c = nh.lerp(c, SPOT, 0.9 * (1 - nh.smoothstep(0.0135, 0.0175, r)))     # black eye rim
                # tear line: from the inner corner of the eye down the side of the muzzle to the lip
                sx = math.copysign(1, e.x)
                dl = 1e9
                line = self.tears[0 if sx < 0 else 1]
                for u, w in zip(line, line[1:]):
                    ab = w - u
                    t = max(0.0, min(1.0, (p - u).dot(ab) / ab.length_squared))
                    dl = min(dl, (p - (u + ab * t)).length)
                if p.x * sx > 0:
                    c = nh.lerp(c, SPOT, 0.95 * (1 - nh.smoothstep(0.0065, 0.0095, dl)))
            # ear backs black
            if q.z > 0.045 and abs(q.x) > 0.035 and n.y > 0.15:
                c = nh.lerp(c, SPOT, 0.7)
            # small spots over the crown, forehead and upper cheeks (clear of the eyes)
            if q.z > -0.005 and q.y > -0.085 and n.z > -0.2 and min((p - e).length for e in self.eyes) > 0.026:
                c = nh.lerp(c, SPOT, 0.9 * spots(p, 34.0, 0.30))
            return c
        if p.z > 0.06:
            # solid round black spots everywhere else, fewer and fainter on the white belly
            sp = _FACE_SPOT[0] if _FACE_SPOT[0] is not None else spots(p, 18.5, 0.40)
            c = nh.lerp(c, SPOT, sp * (1.0 - 0.75 * white))
        return c


# ---------------------------------------------------------------- crisp details

def find_eyes(surf):
    eyes, normals = [], []
    for sx in (-1, 1):
        p, n = surf.hit(tuple(HEAD_C + Vector((sx * 0.033, -0.050, 0.018))), (sx * 0.45, -1, 0.0))
        eyes.append(p)
        normals.append(n)
    return eyes, normals


def tear_lines(surf, eyes):
    """The black tear lines, laid on the skin: from the inner eye corner down beside the nose
    to the corner of the mouth (points found by shooting at the face from the front)."""
    lines = []
    for i, sx in enumerate((-1, 1)):
        e = eyes[i] - HEAD_C
        pts = [eyes[i] + Vector((-sx * 0.010, -0.006, -0.008))]
        for x, y, z in ((0.022, e.y - 0.024, -0.012), (0.023, e.y - 0.034, -0.030), (0.027, e.y - 0.038, -0.046)):
            # aimed from the front-side (45 degrees) so the line lies on the face seen head-on
            target = HEAD_C + Vector((sx * x, y, z))
            p, _n = surf.hit(tuple(target + Vector((sx * 0.15, -0.15, 0))), (-sx, 1, 0))
            pts.append(p)
        lines.append(pts)
    return lines


def details(mb, surf, eyes, normals):
    for i, sx in enumerate((-1, 1)):
        e = eyes[i]
        look = (normals[i] * 0.5 + Vector((sx * 0.25, -1, 0.0))).normalized()
        mb.add(nh.ellipsoid(tuple(e - look * 0.0080), (0.0140, 0.0140, 0.0115), subdivisions=2), EYE)
        mb.add(nh.ellipsoid(tuple(e + look * 0.0022), (0.0050, 0.0050, 0.0055), subdivisions=1), st.PUPIL)
        # heavy upper lid with a black rim: the cheetah's half-lidded, almond eye
        mb.add(nh.ellipsoid(tuple(e - look * 0.0075 + Vector((0, 0, 0.0080))), (0.0155, 0.0150, 0.0095),
                            subdivisions=2, rotation=_rot_y(sx * 0.20)), SPOT)
        for j in range(4):
            a = math.radians(-14 + j * 9)
            start, n = surf.hit(tuple(HEAD_C + Vector((sx * 0.025, -0.09, -0.042 + j * 0.006))), (0, -1, 0))
            end = start + Vector((sx * math.cos(a) * 0.060, 0.025, math.sin(a) * 0.022))
            mb.add(nh.tube([tuple(start - n * 0.002), tuple(end)], [0.0012, 0.0], sides=3), st.WHISKER)
    # black nose leather at the tip of the muzzle
    tip = HEAD_C + Vector((0, -0.21, -0.010))
    p, n = surf.hit(tuple(tip), (0, 1, -0.10))
    mb.add(nh.ellipsoid(tuple(p + Vector((0, 0.003, 0.0))), (0.018, 0.010, 0.012), subdivisions=2,
                        deform=lambda v: 1.0 - 0.35 * max(0.0, -v.z)), NOSE)
    # non-retractile claws showing at the toe tips
    for tip, d in CLAWS:
        mb.add(nh.tube([tip - d * 0.006, tip + d * 0.008 + Vector((0, 0, -0.010))], [0.0042, 0.0], sides=6),
               (0.22, 0.20, 0.18), alpha=nh.HORN_ALPHA)


_FACE_SPOT = [None]   # set per face by paint_faces: 1 inside a spot, 0 outside, None = per-vertex spots


def _no_spots(paint, co, n):
    _FACE_SPOT[0] = 0.0
    c = paint(co, n)
    _FACE_SPOT[0] = None
    return c


def spot_decals(bm, paint, surf, spacing=0.037, seed=11, ymin=None):
    """Solid round black spots (living cheetah: ~2000 spots 2-4 cm across, evenly spread) as
    thin discs laid on the body: a jittered Poisson spread over the body vertices, skipping the
    white belly and inner legs, the paws and the ringed end of the tail. Each disc's rim is
    snapped to the surface so it hugs the legs and flanks."""
    import random
    rnd = random.Random(seed)
    verts = list(bm.verts)
    rnd.shuffle(verts)
    grid, out = {}, []
    cell = spacing
    for v in verts:
        p, n = v.co.copy(), v.normal.copy()
        if p.z < 0.07 or (ymin is not None and p.y < ymin):
            continue
        td, tt = paint.tail_param(_pa(p))
        if td < 0.065 and p.y > TAIL_ROOT.y - 0.01 and tt >= 0.60:
            continue
        c = _no_spots(paint, p, n)
        whiteness = sum(c) / 3.0
        if whiteness > 0.55 and rnd.random() < 0.8:      # few, small spots on the white underside
            continue
        k = (int(p.x // cell), int(p.y // cell), int(p.z // cell))
        near = [q for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)
                for q in grid.get((k[0] + dx, k[1] + dy, k[2] + dz), ())]
        sp = spacing * (0.85 + 0.3 * rnd.random())
        if any((q - p).length < sp for q in near):
            continue
        grid.setdefault(k, []).append(p)
        r = 0.0095 + 0.006 * rnd.random()
        if whiteness > 0.55:
            r *= 0.7
        t1 = n.orthogonal().normalized()
        t2 = n.cross(t1).normalized()
        dbm = bmesh.new()
        centre = dbm.verts.new(p + n * 0.0016)
        ring = []
        m = 8
        for i in range(m):
            a = i / m * math.tau
            rr = r * (1.0 + 0.10 * math.sin(3 * a + seed) * rnd.random())
            q = p + (t1 * math.cos(a) + t2 * math.sin(a)) * rr
            loc, nn, _i, _d = surf.tree.find_nearest(q)
            ring.append(dbm.verts.new(loc + nn * 0.0009 if loc is not None else q))
        for i in range(m):
            dbm.faces.new([centre, ring[i], ring[(i + 1) % m]])
        bmesh.ops.recalc_face_normals(dbm, faces=dbm.faces)
        if dbm.faces[0].normal.dot(n) < 0:
            bmesh.ops.reverse_faces(dbm, faces=dbm.faces)
        out.append(dbm)
    print(f"{NAME}: {len(out)} spot decals")
    return out


def build():
    CLAWS.clear()
    global HEAD_C
    tb = nh.MeshBuilder()
    torso(tb)
    tail_pts = (tail_rest(tb) if REST else tail(tb))
    if REST:
        nh.transform(tb.bm, Matrix.Translation((0, 0, -DROP)))
        # head() (and find_eyes/tear_lines/details/Painter below, which all key off HEAD_C) build
        # straight into the final, already-lowered frame from here on - no second translate needed
        HEAD_C = HEAD_C - Vector((0, 0, DROP))
    b = nh.MeshBuilder()
    b.add(tb.bm)
    if REST:
        front_leg_rest(b, -0.085)
        front_leg_rest(b, 0.085)
        hind_leg_rest(b, -0.09)
        hind_leg_rest(b, 0.09)
    else:
        # walking: left-front and right-hind forward
        front_leg(b, -0.085, -0.13)
        front_leg(b, 0.085, 0.10)
        hind_leg(b, -0.09, 0.09)
        hind_leg(b, 0.09, -0.11)
    fused = b.fuse(voxel=VOXEL, smooth=5, smooth_factor=0.5, max_tris=None)
    # the head is its own finer shell (the body voxel is too coarse for the face); its neck
    # stub slides into the body's neck so the join is buried
    bh = nh.MeshBuilder()
    head(bh)
    fhead = bh.fuse(voxel=HEAD_VOXEL, smooth=4, smooth_factor=0.5, max_tris=None)
    for m in (fused, fhead):
        m.normal_update()
        for v in m.verts:
            v.co += v.normal * 0.5 * st.fur_displace(v.co)
        m.normal_update()
    print(f"{NAME}: body {len(fused.faces)} faces, head {len(fhead.faces)} faces")

    surf = st.Surface(fused)
    hsurf = st.Surface(fhead)
    eyes, normals = find_eyes(hsurf)
    belly, _n = surf.hit((0, 0.0, 0.0), (0, 0, 1))
    paint = Painter(tail_pts, eyes, tear_lines(hsurf, eyes))
    # crisp round spots: small surface-hugging discs (vertex colours on the voxel grid drew the
    # spots as blurry squares, and a contour cut at this density gave jagged shards)
    decals = spot_decals(fused, paint, surf)
    # and down the neck stub of the finer head shell (the head itself keeps its painted small spots)
    decals += spot_decals(fhead, paint, hsurf, spacing=0.034, seed=5, ymin=HEAD_C.y + 0.09)
    mb = nh.MeshBuilder()
    mb.add(fused, color=lambda co, n: _no_spots(paint, co, n))
    for d in decals:
        mb.add(d, SPOT)
    mb.add(fhead, color=paint)
    details(mb, hsurf, eyes, normals)
    obj = mb.to_object(NAME)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{NAME}: belly at {belly.z:.3f}, height {top:.3f}, mapHip ~ {belly.z / top:.2f}")
    return obj


def main():
    name = NAME + ("Rest" if REST else "")
    nh.run(build, name, ground=(0.52, 0.48, 0.32), views=((35, 25), (-90, 8), (20, 65)))
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render" in argv:
        out = Path(argv[argv.index("--render") + 1])
        st.closeup(out.with_name(out.stem + "_head.png"), HEAD_C + Vector((0, -0.06, -0.02)), 0.6, 50, 8)
        # face close-ups for the "Mammal faces" check: head-on and right profile
        st.closeup(out.with_name(out.stem + "_headfront.png"), HEAD_C + Vector((0, -0.06, -0.01)), 0.55, 0, 4)
        st.closeup(out.with_name(out.stem + "_headside.png"), HEAD_C + Vector((0, -0.05, -0.01)), 0.55, -90, 2)


if __name__ == "__main__":
    main()
