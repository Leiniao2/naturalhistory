"""
Procedural Wakaleo vanderleueri (Middle Miocene of northern Australia, Bullock Creek and
Riversleigh, ~15-12 Ma) for map colonies: a dog-sized marsupial lion (Thylacoleonidae),
an earlier, smaller relative of Thylacoleo.

About 30 kg, head and body ~0.80 m (Australian Museum), tail ~0.5 m (inferred from
Thylacoleo and the Schouten restorations of W. schouteni / W. oldfieldi). Body plan (after
Peter Schouten's W. schouteni and W. oldfieldi restorations, the Thylacoleo skeleton and
Warburton & Yates 2021 on Wakaleo postcrania):
  * long, supple, cat-like trunk with a deep chest, the back nearly level, the croup a
    touch higher than the withers; belly clearance about half the shoulder height;
  * powerful, thick forelimbs with broad five-fingered hands (big thumb claw);
    hind legs with a long, near-plantigrade foot;
  * short, deep, broad-cheeked head, longer and narrower than Thylacoleo's, with a blunt,
    bulbous possum-like nose, forward-set eyes and rounded, upright ears;
  * long, thick-based tail hanging low.
Coat (inferred, after Schouten): grizzled grey-brown, pale speckling on the back and flanks,
a dark mask through the eyes onto the muzzle, pale cheeks, throat and belly, darker feet.

Custom geometry written for this species on top of the shared helpers in nh_sabretooth.py
(Surface, closeup) and nh_model; no shared builder is changed.
Faces -Y, pivot on the ground.

--rest: the resting pose (WakaleoVanderleueriRest.fbx, species.json restModel); not leg-animated.
No sabre canines to clear, so this is the plain lion.py/panthera_onca.py sphinx treatment (same
pattern as acinonyx_pardinensis.py --rest): torso and tail are built exactly as for the walker (in
a sub-builder) and lowered as a rigid group (DROP, calibrated to the trunk's own lowest point so
the brisket actually reaches the ground); the separately-fused head shell instead builds directly
in the final frame, by shifting the module-level HEAD_C constant down by DROP before head() (and
find_eyes/ear/details/Painter, which all key off HEAD_C) run. Legs are new, pose-specific anatomy
built directly in the final frame. Painter's trunk-table and tail checks go through _pa(), which
recovers the pre-DROP standing-frame position of a point in the translated torso.

Usage:
  blender --background --python tools/blender/wakaleo_vanderleueri.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/WakaleoVanderleueri.fbx (WakaleoVanderleueriRest.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_sabretooth as st  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

NAME = "WakaleoVanderleueri"

COAT = (0.50, 0.43, 0.34)        # grizzled grey-brown
COAT_DARK = (0.33, 0.28, 0.22)   # back line, legs
PALE = (0.82, 0.78, 0.70)        # cheeks, throat, belly
SPECK = (0.90, 0.87, 0.80)       # pale speckling
MASK = (0.16, 0.13, 0.11)        # dark face mask, feet
NOSE = (0.15, 0.115, 0.11)        # dark grey nose leather (b18: was pinkish 0.30, read as a rat's nose)
NOSTRIL = (0.06, 0.045, 0.04)
FACE_DARK = (0.07, 0.06, 0.05)  # the facial band through the eye
EAR_INNER = (0.55, 0.42, 0.38)
EYE = (0.62, 0.46, 0.18)

VOXEL = 0.0085
HEAD_VOXEL = 0.0042
BODY_TRIS = 6000
HEAD_TRIS = 3000

# ---------------------------------------------------------------- layout (metres, shoulder ~0.42)

# trunk cross-sections: (y, top z, bottom z, half width)
TRUNK = [
    (-0.27, 0.318, 0.222, 0.058),
    (-0.235, 0.352, 0.188, 0.086),
    (-0.18, 0.372, 0.172, 0.101),
    (-0.11, 0.374, 0.172, 0.107),
    (-0.04, 0.372, 0.182, 0.107),
    (0.03, 0.374, 0.198, 0.103),
    (0.10, 0.384, 0.210, 0.098),
    (0.17, 0.394, 0.214, 0.099),
    (0.23, 0.394, 0.218, 0.100),
    (0.28, 0.378, 0.235, 0.090),
    (0.32, 0.352, 0.260, 0.068),
]

HEAD_C = Vector((0.0, -0.362, 0.372))   # cranium centre
HK = 1.22                               # head scale (head ~0.21 of head-body length)
TAIL_ROOT = Vector((0.0, 0.315, 0.328))
TAIL = [(0, 0.0, 0.0), (0, 0.08, -0.030), (0, 0.15, -0.08), (0, 0.20, -0.14), (0, 0.24, -0.20),
        (0, 0.28, -0.25), (0, 0.33, -0.28), (0, 0.39, -0.29)]
TAIL_R = [0.040, 0.034, 0.029, 0.025, 0.022, 0.020, 0.018, 0.015]

REST = "--rest" in sys.argv       # lying prone (WakaleoVanderleueriRest.fbx), opt-in: default behaviour is unchanged
DROP = 0.15  # how far the torso (and, via the HEAD_C shift, the head) are lowered for REST - close
             # to TRUNK's own lowest bottom_z (0.172, at the mid-back) so the brisket actually
             # reaches the ground instead of floating on leg struts (acinonyx_pardinensis.py's
             # first --rest attempt got this wrong: see its own comment)


def _pa(p):
    """p, moved back into the standing (walker) frame that Painter's trunk-table and tail checks
    were written for. REST lowers the torso by DROP as a rigid group."""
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


def _rot_y(a):
    return Matrix.Rotation(a, 3, "Y")


def _rot_x(a):
    return Matrix.Rotation(a, 3, "X")


# ---------------------------------------------------------------- anatomy

def torso(b):
    y = TRUNK[0][0]
    while y <= TRUNK[-1][0] + 1e-6:
        top, bot, hw = trunk_at(y)
        zc = (top + bot) * 0.5
        rz = (top - bot) * 0.5
        # egg section: ribs widest a little above the middle, keel narrower
        b.add(nh.ellipsoid((0, y, zc + rz * 0.05), (hw, 0.05, rz), subdivisions=3,
                           deform=lambda v: 1.0 - 0.10 * max(0.0, -v.z) * (1 - abs(v.y))), COAT)
        y += 0.0125
    # shoulder blades and the heavy forequarters, the sternum between the forelegs
    for sx in (-1, 1):
        b.add(nh.ellipsoid((sx * 0.064, -0.19, 0.300), (0.034, 0.058, 0.066)), COAT)
    b.add(nh.ellipsoid((0, -0.235, 0.222), (0.052, 0.050, 0.045)), COAT)
    # neck: short and thick, rising a little from the withers to the back of the skull
    base = Vector((0, -0.235, 0.312))
    top = HEAD_C + Vector((0, 0.035, -0.012)) * HK
    mid = (base + top) * 0.5 + Vector((0, 0.0, 0.012))
    b.add(nh.tube([tuple(base), tuple(mid), tuple(top)], [0.080, 0.068, 0.056], sides=16,
                  scale_xy=(0.92, 1.0)), COAT)
    b.add(nh.ellipsoid(tuple((base + top) * 0.5 + Vector((0, 0.005, -0.030))), (0.045, 0.065, 0.040)), COAT)


def head(b):
    """Possum-derived marsupial-lion head (Schouten's Wakaleo; Thylacoleo / Wakaleo skulls): a
    domed cranium, very wide zygomatic arches behind the eyes, a straight, fairly deep muzzle
    ending in a broad, blunt, bulbous nose, lip pads that make a long mouth line, and a deep
    lower jaw. The ears are separate thin cupped shells (details())."""
    h = lambda x, y, z: tuple(HEAD_C + Vector((x, y, z)) * HK)
    b.add(nh.tube([h(0, 0.085, -0.024), h(0, 0.030, -0.008)], [0.044, 0.044], sides=16, scale_xy=(0.9, 1.0)),
          COAT)                                                                             # neck stub
    b.add(nh.ellipsoid(h(0, 0.010, 0.004), (0.045, 0.060, 0.043), subdivisions=4), COAT)    # cranium
    b.add(nh.ellipsoid(h(0, -0.024, 0.010), (0.037, 0.040, 0.036), subdivisions=4), COAT)   # forehead
    for sx in (-1, 1):
        # very wide zygomatic arches behind and below the eyes (thylacoleonid skulls) and deep masseters
        b.add(nh.ellipsoid(h(sx * 0.036, -0.004, -0.012), (0.017, 0.044, 0.024)), COAT)
        b.add(nh.ellipsoid(h(sx * 0.023, 0.008, -0.032), (0.017, 0.036, 0.022)), COAT)
        # brow over the eye: a low ridge that hoods the upper lid
        b.add(nh.ellipsoid(h(sx * 0.022, -0.032, 0.020), (0.013, 0.018, 0.0045),
                           rotation=Matrix.Rotation(-sx * 0.35, 3, "Z")), COAT)
        # upper lip pad: long and low, it carries the whiskers and makes the mouth line
        b.add(nh.ellipsoid(h(sx * 0.014, -0.062, -0.029), (0.012, 0.030, 0.012)), COAT)
    # straight, fairly deep muzzle (longer than Thylacoleo's) to a broad, blunt end
    b.add(nh.tube([h(0, -0.036, 0.0), h(0, -0.066, -0.007), h(0, -0.088, -0.011)], [0.034, 0.029, 0.025],
                  sides=16, scale_xy=(1.05, 1.08)), COAT)
    b.add(nh.ellipsoid(h(0, -0.090, -0.010), (0.026, 0.016, 0.023), subdivisions=3), COAT)  # bulbous nose end
    # deep lower jaw and chin, filled smoothly into the throat
    b.add(nh.ellipsoid(h(0, 0.034, -0.040), (0.030, 0.042, 0.026)), COAT)
    b.add(nh.tube([h(0, 0.006, -0.044), h(0, -0.048, -0.049), h(0, -0.076, -0.043)], [0.031, 0.024, 0.017],
                  sides=12, scale_xy=(1.05, 0.85)), COAT)


def front_leg(b, x, stride):
    """Thick, powerful foreleg with a broad hand (marsupial lions grappled their prey)."""
    sh = Vector((x * 0.95, -0.205, 0.300))
    elbow = Vector((x * 1.10, -0.150, 0.190))
    wrist = Vector((x, -0.180 + stride, 0.050))
    foot = Vector((x * 1.02, -0.195 + stride, 0.018))
    b.add(nh.ellipsoid(tuple((sh + elbow) * 0.5 + Vector((0, 0.004, 0.0))), (0.046, 0.058, 0.085)), COAT)
    b.add(nh.tube([tuple(elbow + Vector((0, 0.014, 0.012))), tuple(elbow * 0.55 + wrist * 0.45), tuple(wrist)],
                  [0.042, 0.035, 0.026], sides=12, scale_xy=(0.9, 1.0)), COAT)            # forearm
    b.add(nh.ellipsoid(tuple(elbow * 0.72 + wrist * 0.28 + Vector((0, -0.006, 0))), (0.038, 0.042, 0.060)),
          COAT)                                                                          # forearm flexors
    b.add(nh.tube([tuple(wrist), tuple(foot + Vector((0, 0.004, 0.006)))], [0.026, 0.025], sides=10), COAT)
    paw(b, Vector((foot.x, foot.y - 0.012, 0)), 0.034, thumb=math.copysign(1, x))


def hind_leg(b, x, stride):
    """Muscular thigh, short shank and a long, near-plantigrade foot."""
    hip = Vector((x * 0.85, 0.235, 0.330))
    knee = Vector((x * 1.08, 0.165, 0.190))
    hock = Vector((x, 0.285 + stride * 0.5, 0.045))
    foot = Vector((x, 0.215 + stride, 0.016))
    b.add(nh.ellipsoid(tuple(hip * 0.55 + knee * 0.45 + Vector((0, 0.012, 0))), (0.056, 0.080, 0.105)), COAT)
    b.add(nh.tube([tuple(knee + Vector((0, 0.006, 0.012))), tuple(knee * 0.5 + hock * 0.5), tuple(hock)],
                  [0.034, 0.027, 0.019], sides=12, scale_xy=(0.85, 1.0)), COAT)           # shank
    b.add(nh.ellipsoid(tuple(knee * 0.62 + hock * 0.38 + Vector((0, 0.010, 0))), (0.028, 0.038, 0.050)), COAT)
    b.add(nh.tube([tuple(hock + Vector((0, 0.008, -0.004))), tuple(foot + Vector((0, 0.020, 0.006)))],
                  [0.019, 0.018], sides=10), COAT)                                        # long sole
    paw(b, Vector((foot.x, foot.y - 0.008, 0)), 0.027, thumb=0)


CLAWS = []


def paw(b, c, r, thumb=0):
    """Broad foot with four forward toes (and an inner thumb with a big claw on the hands)."""
    b.add(nh.ellipsoid((c.x, c.y, 0.017), (r * 0.95, r * 1.25, 0.018)), COAT)
    for a in (-0.62, -0.21, 0.21, 0.62):
        tx = c.x + math.sin(a) * r * 0.85
        ty = c.y - math.cos(a) * r * 0.98
        b.add(nh.ellipsoid((tx, ty, 0.011), (r * 0.30, r * 0.38, 0.012)), COAT)
        d = Vector((math.sin(a) * 0.3, -1.0, 0.0)).normalized()
        CLAWS.append((Vector((tx, ty, 0.009)) + d * r * 0.32, d, 0.0024))
    if thumb:
        # the semi-opposable thumb, set on the inner side of the hand, carrying the big claw
        sx = -thumb
        tx, ty = c.x + sx * r * 0.95, c.y - r * 0.25
        b.add(nh.ellipsoid((tx, ty, 0.014), (r * 0.30, r * 0.36, 0.014)), COAT)
        d = Vector((sx * 0.6, -1.0, 0.0)).normalized()
        CLAWS.append((Vector((tx, ty, 0.012)) + d * r * 0.30, d, 0.0040))


def tail(b):
    pts = [tuple(TAIL_ROOT + Vector(p)) for p in TAIL]
    b.add(nh.tube(pts, TAIL_R, sides=12), COAT)
    b.add(nh.ellipsoid(pts[-1], (TAIL_R[-1],) * 3), COAT)
    return [Vector(p) for p in pts]


def tail_rest(b):
    """tail()'s own curve, flattened (z offsets x 0.4): trails back along the ground instead of
    curling. Pre-DROP coordinates - built into the group that gets lowered with the torso."""
    pts = [tuple(TAIL_ROOT + Vector((p[0], p[1], p[2] * 0.4))) for p in TAIL]
    b.add(nh.tube(pts, TAIL_R, sides=12), COAT)
    b.add(nh.ellipsoid(pts[-1], (TAIL_R[-1],) * 3), COAT)
    return [Vector(p) for p in pts]


def front_leg_rest(b, x):
    """Folded forward, sphinx-style: the powerful upper arm takes most of the drop from the
    (lowered) shoulder down to near ground level, then the forearm lies forward almost flat to
    the broad, big-thumbed hand ahead of the chest. Final-frame (post-DROP) coordinates."""
    shoulder = Vector((x * 0.95, -0.19, 0.145))
    reach = (HEAD_C.y - shoulder.y) * 0.45   # stop well short of the head (HEAD_C.y is unaffected by DROP)
    elbow = Vector((x * 1.08, shoulder.y + reach * 0.3, 0.05))
    b.add(nh.tube([tuple(shoulder), tuple(elbow)], [0.044, 0.037], sides=12, scale_xy=(0.7, 1.0)), COAT)  # upper arm, folded down
    b.add(nh.ellipsoid(tuple(elbow), (0.037, 0.044, 0.038)), COAT)                      # elbow
    wrist = Vector((x, shoulder.y + reach, 0.017))
    mid = (elbow + wrist) * 0.5 + Vector((0, 0, 0.002))
    b.add(nh.tube([tuple(elbow), tuple(mid), tuple(wrist)], [0.034, 0.028, 0.024], sides=12), COAT)  # forearm, lying flat forward
    b.add(nh.ellipsoid(tuple(mid), (0.030, 0.038, 0.024)), COAT)                        # forearm flexors
    paw(b, Vector((wrist.x, wrist.y - 0.012, 0)), 0.034, thumb=math.copysign(1, x))


def hind_leg_rest(b, x):
    """Tucked under/beside the lowered haunch: the thigh takes most of the drop, the shank then
    folding nearly flat forward under the belly to the long near-plantigrade foot."""
    haunch = Vector((x * 0.85, 0.235, 0.105))
    b.add(nh.ellipsoid(tuple(haunch), (0.060, 0.090, 0.085)), COAT)
    knee = Vector((x * 1.05, 0.14, 0.035))
    b.add(nh.tube([tuple(haunch), tuple(knee)], [0.048, 0.032], sides=12, scale_xy=(0.7, 1.0)), COAT)   # thigh, folded down
    hock = Vector((x * 1.08, 0.04, 0.018))
    b.add(nh.tube([tuple(knee), tuple(hock)], [0.028, 0.020], sides=10), COAT)          # shank, lying flat forward
    b.add(nh.ellipsoid(tuple(knee.lerp(hock, 0.4)), (0.022, 0.032, 0.018)), COAT)       # calf
    paw(b, Vector((hock.x, hock.y - 0.010, 0)), 0.027, thumb=0)


def fur_displace(co):
    if co.z < 0.02:
        return 0.0
    return 0.0009 * noise.noise(co * 80.0) + 0.0005 * noise.noise(Vector((co.x * 160.0, co.y * 50.0, co.z * 160.0)))


# ---------------------------------------------------------------- paint

def speckle(p, freq, size):
    q = p * freq + Vector((2.0, 7.5, 1.25))
    dist, pts = noise.voronoi(q, distance_metric="DISTANCE")
    h = noise.noise(pts[0] * 3.1) * 0.5 + 0.5
    r = size * (0.6 + 0.6 * h)
    return 1.0 - nh.smoothstep(r - 0.08, r + 0.05, dist[0])


class Painter:
    def __init__(self, eyes):
        self.eyes = eyes

    def __call__(self, p, n):
        pa = _pa(p)   # standing-frame position (REST lowers the torso by DROP as a rigid group)
        q = (p - HEAD_C) / HK   # HEAD_C is itself shifted for REST before this runs, so p (not pa) is right here
        on_head = q.y < 0.05 and q.length < 0.11
        # grizzled grey-brown coat, darker along the spine, paler on the lower flanks
        g = 0.5 + 0.5 * noise.noise(p * 60.0)
        c = nh.lerp(COAT, nh.lerp(COAT, PALE, 0.25), g * 0.5)
        c = nh.lerp(nh.lerp(PALE, c, 0.75), c, nh.smoothstep(-0.3, 0.3, n.z))
        c = nh.lerp(c, COAT_DARK, 0.55 * nh.smoothstep(0.75, 0.98, n.z) * nh.smoothstep(0.30, 0.35, pa.z))
        top, bot, hw = trunk_at(pa.y)
        belly = 0.0
        if -0.27 < pa.y < 0.32 and pa.z > 0.15:
            belly = nh.smoothstep(-0.2, -0.65, n.z) * (1.0 - nh.smoothstep(bot + 0.03, bot + 0.07, pa.z))
        throat = 0.0
        if not on_head and pa.y < -0.22 and pa.z > 0.22:
            throat = nh.smoothstep(-0.05, -0.5, n.z)
        c = nh.lerp(c, PALE, min(1.0, belly * 0.85 + throat * 0.85))
        # lower legs and feet darken toward the toes (genuinely ground-relative: raw p, not pa)
        if p.z < 0.10 and not (p.y > TAIL_ROOT.y - 0.01 and p.z > 0.0 and abs(p.x) < 0.05 and p.y > 0.40):
            c = nh.lerp(c, MASK, 0.55 * (1.0 - nh.smoothstep(0.02, 0.12, p.z)))
        if p.y > TAIL_ROOT.y - 0.005 and abs(p.x) < 0.05 and p.z > 0.0 and p.y > 0.33:
            # tail: coat colour, darkening toward the tip
            t = nh.smoothstep(0.40, 0.72, p.y)
            return nh.lerp(c, COAT_DARK, 0.7 * t)
        if on_head:
            # face after Schouten: pale lips, cheeks and chin below a dark band that runs from the
            # nose through the eye toward the ear, a dark bridge on the muzzle, a dark mouth line
            mouth_z = -0.031 + 0.10 * (q.y + 0.060)          # the lip line rises a little toward the gape
            lip_top = mouth_z + 0.008 + 0.30 * max(0.0, q.y + 0.055)   # pale climbs onto the cheek below the eye
            lip = nh.smoothstep(lip_top + 0.004, lip_top - 0.006, q.z) * nh.smoothstep(0.016, -0.004, q.y)
            c = nh.lerp(c, nh.lerp(PALE, COAT, 0.35), 0.6 * lip)   # b18: softer (was a stark white jaw band)
            band_z = 0.012 + 0.10 * (q.y + 0.036)            # eye level, sloping down to the nose
            band = (1 - nh.smoothstep(0.008, 0.018, abs(q.z - band_z))) * nh.smoothstep(0.02, -0.02, q.y) \
                * nh.smoothstep(-0.088, -0.070, q.y) * nh.smoothstep(0.010, 0.024, abs(q.x))
            c = nh.lerp(c, FACE_DARK, 0.85 * band)
            for e in self.eyes:
                d = p - e
                r = math.sqrt(d.x * d.x * 1.0 + d.y * d.y * 0.45 + d.z * d.z * 1.4)
                c = nh.lerp(c, FACE_DARK, 0.95 * (1 - nh.smoothstep(0.012, 0.020, r)))
            ridge = nh.smoothstep(-0.03, -0.06, q.y) * nh.smoothstep(0.012, 0.0, abs(q.x) - 0.006) \
                * nh.smoothstep(-0.012, 0.005, q.z)
            c = nh.lerp(c, MASK, 0.35 * ridge)
            if -0.088 < q.y < -0.030 and abs(q.x) > 0.008:
                c = nh.lerp(c, FACE_DARK, 0.9 * (1 - nh.smoothstep(0.0015, 0.0040, abs(q.z - mouth_z))))
            return c
        if p.z > 0.18 and n.z > -0.3:
            # pale speckling over the back and flanks (Schouten), thinning toward the belly
            sp = speckle(p, 140.0, 0.30)
            c = nh.lerp(c, SPECK, 0.35 * sp * nh.smoothstep(-0.3, 0.4, n.z))
        return c


# ---------------------------------------------------------------- crisp details

def find_eyes(surf):
    eyes, normals = [], []
    for sx in (-1, 1):
        p, n = surf.hit(tuple(HEAD_C + Vector((sx * 0.022, -0.036, 0.012)) * HK), (sx * 0.62, -1, 0.06))
        eyes.append(p)
        normals.append(n)
    return eyes, normals


def ear(mb, surf, sx):
    """Rounded, cupped possum-like ear (Schouten's Wakaleo): a thin shell set on the back corner
    of the crown, leaning out and back, its opening looking forward and out. Crisp, not fused."""
    o = HEAD_C + Vector((sx * 0.026, 0.026, 0.020)) * HK
    base, n = surf.hit(tuple(o), (sx * 0.75, 0.05, 1.0))
    base = base - n * 0.006
    up = Vector((sx * 0.62, 0.22, 1.0)).normalized()
    face = Vector((sx * 0.55, -1.0, 0.05)).normalized()
    face = (face - up * face.dot(up)).normalized()
    side = up.cross(face).normalized()
    H, W = 0.045, 0.029
    rows, cols = 7, 9
    bm = bmesh.new()
    front, back = [], []
    for i in range(rows + 1):
        u = i / rows
        w = W * max(0.0, 1.0 - u ** 5.0) ** 0.45 * (0.80 + 0.20 * math.sin(math.pi * min(1.0, u * 1.5)))
        rf, rb = [], []
        for j in range(cols + 1):
            v = j / cols * 2 - 1
            cup = 0.008 * (1 - v * v) * (1 - u * 0.6)
            th = 0.0022 + 0.0035 * (1 - u)
            p = base + up * (u * H) + side * (v * w)
            rf.append(bm.verts.new(p - face * cup + face * th * 0.2))
            rb.append(bm.verts.new(p - face * cup - face * th))
        front.append(rf)
        back.append(rb)
    for i in range(rows):
        for j in range(cols):
            bm.faces.new([front[i][j], front[i + 1][j], front[i + 1][j + 1], front[i][j + 1]])
            bm.faces.new([back[i][j], back[i][j + 1], back[i + 1][j + 1], back[i + 1][j]])
    for i in range(rows):
        for j in (0, cols):
            q4 = [front[i][j], back[i][j], back[i + 1][j], front[i + 1][j]]
            bm.faces.new(q4 if j == 0 else list(reversed(q4)))
    for j in range(cols):
        bm.faces.new([front[rows][j], front[rows][j + 1], back[rows][j + 1], back[rows][j]])
        bm.faces.new([front[0][j], back[0][j], back[0][j + 1], front[0][j + 1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    inner, rim = EAR_INNER, COAT_DARK

    def col(co, nrm):
        if Vector(nrm).dot(face) > 0.3:
            k = nh.smoothstep(0.90, 0.45, abs((Vector(co) - base).dot(side)) / W)
            return nh.lerp(nh.lerp(COAT, PALE, 0.4), inner, k)
        return rim
    mb.add(bm, col)


def details(mb, surf, eyes, normals):
    for i, sx in enumerate((-1, 1)):
        e = eyes[i]
        look = (normals[i] * 0.6 + Vector((sx * 0.45, -1, 0.05))).normalized()
        # a fairly large, forward-set eye sunk under the brow, with a dark lid rim
        rot = look.to_track_quat("Z", "Y").to_matrix()
        mb.add(nh.ellipsoid(tuple(e - look * 0.0080), (0.0146, 0.0130, 0.0100), subdivisions=3, rotation=rot),
               MASK)                                                                     # lid rim
        mb.add(nh.ellipsoid(tuple(e - look * 0.0072), (0.0131, 0.0116, 0.0100), subdivisions=3, rotation=rot),
               EYE)
        mb.add(nh.ellipsoid(tuple(e + look * 0.0024), (0.0047, 0.0053, 0.0012), subdivisions=2, rotation=rot),
               st.PUPIL)                                                                 # flat round pupil
        mb.add(nh.ellipsoid(tuple(e + look * 0.0030 + Vector((sx * -0.0025, 0, 0.0028))), (0.0012,) * 3,
                            subdivisions=1), (0.95, 0.95, 0.92))                             # catch-light
        ear(mb, surf, sx)
        for j in range(5):
            a = math.radians(-16 + j * 8)
            start, n = surf.hit(tuple(HEAD_C + Vector((0.0, -0.070 + j * 0.006, -0.026 + j * 0.0015)) * HK),
                                (sx, -0.25, 0))
            end = start + Vector((sx * math.cos(a) * 0.060, 0.022, math.sin(a) * 0.022))
            mb.add(nh.tube([tuple(start - n * 0.0015), tuple(end)], [0.0008, 0.0], sides=3), st.WHISKER)
    # broad, blunt nose leather on the front of the muzzle, with comma-shaped nostrils
    p, n = surf.hit(tuple(HEAD_C + Vector((0, -0.16, -0.012)) * HK), (0, 1, 0))
    mb.add(nh.ellipsoid(tuple(p + Vector((0, 0.0035, 0.0015))), (0.0160, 0.0068, 0.0136), subdivisions=3,
                        deform=lambda v: 1.0 - 0.22 * max(0.0, -v.z) - 0.08 * max(0.0, v.z) * (1 - abs(v.x))), NOSE)
    for sx in (-1, 1):
        mb.add(nh.ellipsoid(tuple(p + Vector((sx * 0.0078, -0.0016, -0.0008))), (0.0018, 0.0022, 0.0042),
                            rotation=Matrix.Rotation(-sx * 0.55, 3, "Y")), NOSTRIL)      # lateral comma slits
    # claws at the toe tips; the thumb claw is the big one
    for tip, d, r in CLAWS:
        mb.add(nh.tube([tip - d * 0.004, tip + d * r * 3.2 + Vector((0, 0, -r * 2.2))], [r, 0.0], sides=6),
               (0.20, 0.18, 0.16), alpha=nh.HORN_ALPHA)


def build():
    CLAWS.clear()
    global HEAD_C
    tb = nh.MeshBuilder()
    torso(tb)
    tail_pts = (tail_rest(tb) if REST else tail(tb))
    if REST:
        nh.transform(tb.bm, Matrix.Translation((0, 0, -DROP)))
        # head() (and find_eyes/ear/details/Painter below, which all key off HEAD_C) build
        # straight into the final, already-lowered frame from here on - no second translate needed
        HEAD_C = HEAD_C - Vector((0, 0, DROP))
    b = nh.MeshBuilder()
    b.add(tb.bm)
    if REST:
        front_leg_rest(b, -0.062)
        front_leg_rest(b, 0.062)
        hind_leg_rest(b, -0.066)
        hind_leg_rest(b, 0.066)
    else:
        # walking: left-front and right-hind forward
        front_leg(b, -0.062, -0.060)
        front_leg(b, 0.062, 0.045)
        hind_leg(b, -0.066, 0.045)
        hind_leg(b, 0.066, -0.055)
    fused = b.fuse(voxel=VOXEL, smooth=5, smooth_factor=0.5, max_tris=BODY_TRIS)
    bh = nh.MeshBuilder()
    head(bh)
    fhead = bh.fuse(voxel=HEAD_VOXEL, smooth=4, smooth_factor=0.5, max_tris=HEAD_TRIS)
    for m in (fused, fhead):
        m.normal_update()
        for v in m.verts:
            v.co += v.normal * fur_displace(v.co)
        m.normal_update()
    print(f"{NAME}: body {len(fused.faces)} faces, head {len(fhead.faces)} faces, tail {len(tail_pts)} pts")

    surf = st.Surface(fused)
    hsurf = st.Surface(fhead)
    eyes, normals = find_eyes(hsurf)
    belly, _n = surf.hit((0, 0.0, 0.0), (0, 0, 1))
    paint = Painter(eyes)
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
    name = NAME + ("Rest" if REST else "")
    nh.run(build, name, ground=(0.45, 0.42, 0.30), views=((35, 20), (-90, 5), (0, 10)))
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render" in argv:
        out = Path(argv[argv.index("--render") + 1])
        st.closeup(out.with_name(out.stem + "_head.png"), HEAD_C + Vector((0, -0.04, -0.01)), 0.32, 50, 8)


if __name__ == "__main__":
    main()
