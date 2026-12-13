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

Usage:
  blender --background --python tools/blender/acinonyx_pardinensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AcinonyxPardinensis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_sabretooth as st  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

NAME = "AcinonyxPardinensis"

COAT = (0.80, 0.62, 0.36)
COAT_DARK = (0.70, 0.52, 0.28)
PALE = (0.95, 0.91, 0.82)
SPOT = (0.05, 0.04, 0.03)
NOSE = (0.12, 0.09, 0.08)
EYE = (0.72, 0.52, 0.18)

VOXEL = 0.020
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
    h = lambda x, y, z: tuple(HEAD_C + Vector((x, y, z)))
    b.add(nh.tube([h(0, 0.13, -0.035), h(0, 0.05, -0.012)], [0.064, 0.064], sides=16, scale_xy=(0.85, 1.0)),
          COAT)                                                                            # neck stub
    b.add(nh.ellipsoid(h(0, 0.010, 0), (0.068, 0.080, 0.063), subdivisions=4), COAT)       # round cranium
    b.add(nh.ellipsoid(h(0, -0.040, 0.022), (0.058, 0.055, 0.058), subdivisions=4), COAT)  # domed forehead
    b.add(nh.tube([h(-0.042, -0.070, 0.036), h(0, -0.086, 0.040), h(0.042, -0.070, 0.036)], [0.011, 0.012, 0.011],
                  sides=10), COAT)                                                         # brow over the eyes
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(sx * 0.047, -0.035, -0.028), (0.032, 0.045, 0.030)), COAT)  # cheeks
        b.add(nh.ellipsoid(h(sx * 0.020, -0.100, -0.040), (0.024, 0.024, 0.024)), COAT)  # whisker pads
    # short, blunt muzzle (a touch longer than the living cheetah's)
    b.add(nh.tube([h(0, -0.058, 0.002), h(0, -0.090, -0.010), h(0, -0.110, -0.019)], [0.039, 0.033, 0.024],
                  sides=16, scale_xy=(1.22, 0.95)), COAT)
    b.add(nh.tube([h(0, -0.010, -0.046), h(0, -0.098, -0.056)], [0.032, 0.020], sides=12, scale_xy=(1.1, 0.8)),
          COAT)                                                                            # lower jaw / chin
    for sx in (-1, 1):
        # small, rounded ears set wide on the sides of the crown, flattened front-to-back
        b.add(nh.ellipsoid(h(sx * 0.052, 0.014, 0.052), (0.025, 0.011, 0.021),
                           rotation=_rot_y(-sx * 0.30), deform=lambda v: 1.0 + 0.12 * max(0.0, v.z)), COAT)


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


# ---------------------------------------------------------------- paint

def spots(p, freq, size):
    q = p * freq + Vector((5.0, 2.5, 1.25))
    dist, pts = noise.voronoi(q, distance_metric="DISTANCE")
    h = noise.noise(pts[0] * 2.7) * 0.5 + 0.5
    r = size * (0.75 + 0.45 * h)
    return 1.0 - nh.smoothstep(r - 0.13, r + 0.07, dist[0])


class Painter:
    def __init__(self, tail_pts, eyes):
        self.tail_pts = tail_pts
        self.eyes = eyes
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
        q = p - HEAD_C
        on_head = q.y < 0.075 and q.length < 0.16
        # base coat: tawny back, paler flanks, white belly / inner legs / throat
        c = nh.lerp(nh.lerp(PALE, COAT, 0.6), COAT, nh.smoothstep(-0.3, 0.35, n.z))
        c = nh.lerp(c, COAT_DARK, 0.5 * nh.smoothstep(0.7, 0.98, n.z) * nh.smoothstep(0.7, 0.82, p.z))
        top, bot, hw = trunk_at(p.y)
        belly = 0.0
        if -0.55 < p.y < 0.66 and p.z > 0.3:
            belly = nh.smoothstep(-0.2, -0.65, n.z) * (1.0 - nh.smoothstep(bot + 0.06, bot + 0.14, p.z))
        inner = 0.0
        if p.z < 0.62:
            inner = nh.smoothstep(0.2, 0.6, -n.x * math.copysign(1, p.x)) * nh.smoothstep(0.03, 0.06, abs(p.x))
        throat = 0.0
        if not on_head and p.y < -0.45 and p.z > 0.55:
            throat = nh.smoothstep(-0.05, -0.5, n.z)
        white = min(1.0, belly * 0.9 + inner * 0.55 + throat * 0.85)
        c = nh.lerp(c, PALE, white)

        td, tt = self.tail_param(p)
        if td < 0.065 and p.y > TAIL_ROOT.y - 0.01:
            # spots on the base two thirds, then 5 black rings and a white tip
            if tt < 0.62:
                c = nh.lerp(c, SPOT, spots(p, 16.0, 0.30))
            elif tt < 0.93:
                ring = 0.5 + 0.5 * math.cos((tt - 0.62) / 0.31 * 5 * math.tau)
                c = nh.lerp(c, SPOT, nh.smoothstep(0.35, 0.6, ring))
            else:
                c = nh.lerp(c, PALE, 0.9)
            return c
        if on_head:
            # pale muzzle, chin and eye-rings; black tear lines; spots only on the crown
            muzzle = nh.smoothstep(-0.080, -0.10, q.y) * nh.smoothstep(-0.005, -0.03, q.z)
            chin = nh.smoothstep(-0.04, -0.06, q.z)
            c = nh.lerp(c, PALE, max(muzzle, chin) * 0.85)
            for e in self.eyes:
                d = p - e
                r = d.length
                c = nh.lerp(c, PALE, 0.7 * (1 - nh.smoothstep(0.012, 0.022, r)) * nh.smoothstep(0.0, -0.012, d.z))
                # tear line: from the inner corner of the eye down the side of the muzzle to the lip
                sx = math.copysign(1, e.x)
                a = e + Vector((-sx * 0.010, -0.004, -0.004))
                bpt = Vector((sx * 0.030, HEAD_C.y - 0.102, HEAD_C.z - 0.052))
                ab = bpt - a
                t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
                dl = (p - (a + ab * t)).length
                if p.x * sx > 0:
                    c = nh.lerp(c, SPOT, 0.95 * (1 - nh.smoothstep(0.008, 0.012, dl)))
            # ear backs black
            if q.z > 0.045 and abs(q.x) > 0.035 and n.y > 0.15:
                c = nh.lerp(c, SPOT, 0.7)
            if q.z > 0.02 and q.y > -0.07 and n.z > 0.2:
                c = nh.lerp(c, SPOT, 0.9 * spots(p, 30.0, 0.26))
            return c
        if p.z > 0.06:
            # solid round black spots everywhere else, fewer and fainter on the white belly
            sp = spots(p, 16.0, 0.44)
            c = nh.lerp(c, SPOT, sp * (1.0 - 0.75 * white))
        return c


# ---------------------------------------------------------------- crisp details

def find_eyes(surf):
    eyes, normals = [], []
    for sx in (-1, 1):
        p, n = surf.hit(tuple(HEAD_C + Vector((sx * 0.030, -0.055, 0.020))), (sx * 0.40, -1, 0.05))
        eyes.append(p)
        normals.append(n)
    return eyes, normals


def details(mb, surf, eyes, normals):
    for i, sx in enumerate((-1, 1)):
        e = eyes[i]
        look = (normals[i] * 0.5 + Vector((sx * 0.25, -1, 0.0))).normalized()
        mb.add(nh.ellipsoid(tuple(e - look * 0.0085), (0.0125, 0.0125, 0.010), subdivisions=3), EYE)
        mb.add(nh.ellipsoid(tuple(e + look * 0.0012), (0.0045, 0.0045, 0.0065), subdivisions=2), st.PUPIL)
        for j in range(4):
            a = math.radians(-14 + j * 9)
            start, n = surf.hit(tuple(HEAD_C + Vector((sx * 0.025, -0.08, -0.042 + j * 0.006))), (0, -1, 0))
            end = start + Vector((sx * math.cos(a) * 0.085, 0.03, math.sin(a) * 0.03))
            mb.add(nh.tube([tuple(start - n * 0.002), tuple(end)], [0.0012, 0.0], sides=3), st.WHISKER)
    # black nose leather at the tip of the muzzle
    tip = HEAD_C + Vector((0, -0.20, -0.006))
    p, n = surf.hit(tuple(tip), (0, 1, -0.15))
    mb.add(nh.ellipsoid(tuple(p + Vector((0, 0.002, 0.001))), (0.019, 0.008, 0.013), subdivisions=2,
                        deform=lambda v: 1.0 - 0.35 * max(0.0, -v.z)), NOSE)
    # non-retractile claws showing at the toe tips
    for tip, d in CLAWS:
        mb.add(nh.tube([tip - d * 0.006, tip + d * 0.008 + Vector((0, 0, -0.010))], [0.0042, 0.0], sides=6),
               (0.22, 0.20, 0.18), alpha=nh.HORN_ALPHA)


def build():
    CLAWS.clear()
    b = nh.MeshBuilder()
    torso(b)
    # walking: left-front and right-hind forward
    front_leg(b, -0.085, -0.13)
    front_leg(b, 0.085, 0.10)
    hind_leg(b, -0.09, 0.09)
    hind_leg(b, 0.09, -0.11)
    tail_pts = tail(b)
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
    paint = Painter(tail_pts, eyes)
    mb = nh.MeshBuilder()
    mb.add(fused, color=paint)
    mb.add(fhead, color=paint)
    details(mb, hsurf, eyes, normals)
    obj = mb.to_object(NAME)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{NAME}: belly at {belly.z:.3f}, height {top:.3f}, mapHip ~ {belly.z / top:.2f}")
    return obj


def main():
    nh.run(build, NAME, ground=(0.52, 0.48, 0.32), views=((35, 25), (-90, 8), (20, 65)))
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render" in argv:
        out = Path(argv[argv.index("--render") + 1])
        st.closeup(out.with_name(out.stem + "_head.png"), HEAD_C + Vector((0, -0.06, -0.02)), 0.6, 50, 8)


if __name__ == "__main__":
    main()
