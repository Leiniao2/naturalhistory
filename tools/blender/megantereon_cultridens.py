"""
Procedural Megantereon cultridens (Late Pliocene to Middle Pleistocene, Eurasia and Africa) for map colonies.

A jaguar-sized, forest-edge sabre-tooth with very powerful forelimbs, a short back and a short tail, long flattened upper canines reaching below the chin and a large chin flange.

Rebuilt (model-iterate, 2026-12-28) on its own anatomy instead of the shared blob layout of
nh_sabretooth.py: a smooth lofted trunk (deep chest, tucked loins, back sloping from the high
withers to a lower croup), a thick neck carrying the head forward at withers level, long robust
forelimbs with the elbow under the chest and a broad forepaw, shorter hind limbs with a flattened
thigh and a high hock, and a short tail hanging to about the hock. The head follows the skull
(Wikipedia/Commons skull figures; Megantereon mount, Muséum de Toulouse; life-size model) and the
jaguar's soft parts: a short, tall muzzle, straight nose bridge, forward almond eyes under brows,
wide cheekbones, small rounded ears, tall upper lips over long blade-like sabres whose tips clear the
deep, flanged chin. The head is remeshed finer than the body.
Coat: tawny with leopard-like solid spots on the flanks and legs (inferred, as in most restorations).
Uses nh_sabretooth.py for the paws, sabres, surface helpers and colours. Faces -Y, pivot on the ground.

--rest: the resting pose (MegantereonCultridensRest.fbx, species.json restModel); not leg-
animated. This script has its own anatomy (Lay stands in for nh_sabretooth.Layout, with a fixed
HEAD_O rather than a withers/croup-derived origin), so - like lion.py / panthera_onca.py - it
takes the rigid-group-lower treatment rather than nh_sabretooth.py's self-consistent rest_spec:
body()/head()/tail_rest() are built exactly as for the walker, then lowered together (DROP) so
the neck and head move down as one piece and stay seamlessly joined; legs are new, pose-specific
anatomy built directly in the final (lowered) frame. Position lookups split two ways: Painter
compares a vertex's *_pa()-recovered* standing-frame position against the unshifted head origin
(the walker's own convention); find_eyes/sabre/details instead place *new* geometry against the
already-lowered mesh, so they read from a second, drop-shifted Lay (Lay(s, drop=DROP)).

Usage:
  blender --background --python tools/blender/megantereon_cultridens.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/MegantereonCultridens.fbx (MegantereonCultridensRest.fbx)
"""

import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sabretooth as st  # noqa: E402

nh = st.nh

SPEC = st.Spec(
    name="MegantereonCultridens",
    withers=0.72, croup=0.64, length=1.0, girth=1.0,
    fore=1.0, hind=1.0, paw=1.0, neck=1.0, head=0.62, head_z=0.0, muzzle=0.0,
    sabre=0.25, sabre_depth=0.030, sabre_flat=0.30,
    tail=((0, 0.0, 0.0), (0, 0.07, -0.05), (0, 0.12, -0.14), (0, 0.14, -0.24), (0, 0.145, -0.30)),
    tail_r=(0.045, 0.038, 0.033, 0.029, 0.026),
    coat=(0.66, 0.50, 0.32), coat_dark=(0.50, 0.37, 0.23), pale=(0.86, 0.79, 0.65),
    spots=0.0, spot=(0.26, 0.18, 0.10), tail_tip=0.45, max_tris=17500,
)

# ---------------------------------------------------------------- layout (metres-ish, withers 0.72)
HEAD_O = Vector((0, -0.70, 0.655))     # cranium centre: head carried forward at about withers level
FACE_VOXEL = 0.0065
BODY_VOXEL = 0.03     # sets the body's extra smoothing
FACE_KEEP = 0.45
EYE = (0.72, 0.53, 0.24)   # amber-hazel, as in the big cats
NOSE_LEATHER = (0.50, 0.34, 0.31)   # pinkish-brown, as in the jaguar

REST = "--rest" in sys.argv       # lying prone (MegantereonCultridensRest.fbx), opt-in: default behaviour is unchanged
DROP = 0.20  # how far the torso/head/tail are lowered for REST (chest and belly to the ground);
             # less than lion.py/panthera_onca.py's ~0.33-0.35 since this body is already low-slung
             # (the walker's own brisket sits at only z = 0.29)


def _pa(p):
    """p, moved back into the standing (walker) frame that Painter's position checks (its own
    and the inherited st.Painter's) were written for. REST lowers the torso/head/tail by DROP as
    a rigid group, so this recovers the same landmark the un-lowered walker would have there."""
    return Vector((p.x, p.y, p.z + DROP)) if REST else p


class Lay:
    """Stands in for nh_sabretooth.Layout (head_origin, h(), s). drop: how far below HEAD_O this
    instance's head_origin sits - 0 (default) for building the walker (or REST's pre-lower
    group, which includes head() - it is lowered along with the torso afterward), DROP for
    find_eyes/sabre/details, which place new geometry straight into REST's already-lowered
    final frame and so need the already-shifted origin."""

    def __init__(self, s, drop=0.0):
        self.s = s
        self.head_origin = HEAD_O - Vector((0, 0, drop))

    def h(self, x, y, z):
        return tuple(self.head_origin + Vector((x, y, z)) * self.s.head)


def _catmull(stations, steps):
    out = []
    n = len(stations)
    for i in range(n - 1):
        p0, p1, p2, p3 = (stations[max(0, i - 1)], stations[i], stations[i + 1], stations[min(n - 1, i + 2)])
        for k in range(steps):
            t = k / steps
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3)
                             for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(stations[-1])
    return out


def loft(stations, sides=28, steps=4):
    """Closed body through stations (y, zc, half_w, half_h_top, half_h_bottom): egg-shaped
    cross-sections (round back, deeper keel below), Catmull-Rom smoothed between stations."""
    bm = bmesh.new()
    rings = []
    for y, zc, hw, ht, hb in _catmull(stations, steps):
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            c, s = math.cos(a), math.sin(a)
            hh = ht if s > 0 else hb
            w = hw * (1.0 - 0.10 * max(0.0, -s))       # narrower toward the keel
            ring.append(bm.verts.new((w * c, y, zc + hh * s)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], b[j], b[k]])
    for ring, rev in ((rings[0], True), (rings[-1], False)):
        c = bm.verts.new(sum((v.co for v in ring), Vector()) / len(ring))
        for k in range(sides):
            vs = [ring[k], ring[(k + 1) % sides], c]
            bm.faces.new(list(reversed(vs)) if rev else vs)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# ---------------------------------------------------------------- anatomy

def body(b, s):
    c = s.coat
    # trunk: y, centre z, half width, half height above / below centre
    b.add(loft([
        (-0.53, 0.53, 0.07, 0.07, 0.08),
        (-0.47, 0.52, 0.13, 0.14, 0.17),     # point of the shoulder / chest front
        (-0.37, 0.51, 0.17, 0.195, 0.22),    # withers 0.705, brisket 0.29
        (-0.25, 0.505, 0.18, 0.19, 0.215),
        (-0.11, 0.505, 0.175, 0.175, 0.19),  # rib cage end
        (0.02, 0.515, 0.155, 0.155, 0.145),  # loins tucked up
        (0.14, 0.525, 0.15, 0.14, 0.13),
        (0.25, 0.525, 0.155, 0.125, 0.13),   # croup 0.65
        (0.35, 0.51, 0.135, 0.11, 0.125),
        (0.42, 0.50, 0.085, 0.075, 0.085),
        (0.455, 0.50, 0.03, 0.03, 0.03),
    ]), c)
    # thick neck rising forward to the back of the head
    base = Vector((0, -0.40, 0.57))
    top = Vector(HEAD_O) + Vector((0, 0.07, -0.03))
    pts = [base.lerp(top, t) + Vector((0, 0, 0.035 * math.sin(t * math.pi))) for t in (0, 0.33, 0.66, 1.0)]
    b.add(nh.tube([tuple(p) for p in pts], [0.16, 0.14, 0.12, 0.10], sides=18, scale_xy=(0.92, 1.0)), c)
    b.add(nh.ellipsoid(tuple(base.lerp(top, 0.45) + Vector((0, 0.0, -0.07))), (0.095, 0.13, 0.085)), c)  # throat


def front_leg(b, s, x, stride):
    """Scapula + heavy upper arm angled back to an elbow under the chest, a thick, nearly vertical
    forearm (Megantereon's forearms were very robust), short pastern and a broad paw."""
    c = s.coat
    b.add(nh.ellipsoid((x * 0.85, -0.35, 0.57), (0.07, 0.14, 0.16),
                       rotation=Matrix.Rotation(-0.35, 3, "X")), c)                    # shoulder blade mass
    sh = Vector((x * 1.0, -0.43, 0.46))
    el = Vector((x * 1.0, -0.33, 0.32))
    wr = Vector((x * 0.95, -0.36 + stride, 0.085))
    paw_c = Vector((wr.x, wr.y - 0.045, 0.0))
    b.add(nh.tube([tuple(sh + Vector((0, 0, 0.06))), tuple(sh), tuple(sh.lerp(el, 0.55)), tuple(el)],
                  [0.05, 0.095, 0.085, 0.066], sides=20, scale_xy=(0.8, 1.0)), c)          # upper arm
    tri = sh.lerp(el, 0.55) + Vector((0, 0.035, 0.0))
    b.add(nh.ellipsoid(tuple(tri), (0.075, 0.085, 0.10), rotation=Matrix.Rotation(-0.6, 3, "X")), c)  # triceps mass
    fa = [el, el.lerp(wr, 0.3) + Vector((0, -0.012, 0)), el.lerp(wr, 0.7), wr]
    b.add(nh.tube([tuple(p) for p in fa], [0.075, 0.07, 0.054, 0.042], sides=14, scale_xy=(0.85, 1.0)), c)  # forearm
    b.add(nh.tube([tuple(wr), tuple(wr + Vector((0, -0.028, -0.045)))], [0.04, 0.042], sides=12), c)    # pastern
    st.paw(b, Lay(s), paw_c, 0.068)


def hind_leg(b, s, x, stride):
    """Broad flattened thigh from the hip forward to the stifle, gaskin back to a high hock,
    near-vertical metatarsus and the paw."""
    c = s.coat
    hip = Vector((x * 0.92, 0.28, 0.52))
    kn = Vector((x * 1.02, 0.19, 0.31))
    hk = Vector((x * 0.98, 0.37 + stride * 0.5, 0.16))
    an = Vector((x * 0.95, 0.33 + stride, 0.05))
    b.add(nh.tube([tuple(hip + Vector((0, 0.03, 0.07))), tuple(hip), tuple(hip.lerp(kn, 0.6)), tuple(kn)],
                  [0.06, 0.14, 0.115, 0.068], sides=16, scale_xy=(0.62, 1.0)), c)            # thigh
    b.add(nh.tube([tuple(kn), tuple(kn.lerp(hk, 0.4) + Vector((0, 0.012, 0))), tuple(hk)],
                  [0.065, 0.058, 0.034], sides=14, scale_xy=(0.7, 1.0)), c)                 # gaskin
    b.add(nh.ellipsoid(tuple(hk + Vector((0, 0.022, 0.012))), (0.026, 0.03, 0.03)), c)      # point of the hock
    b.add(nh.tube([tuple(hk), tuple(an)], [0.032, 0.034], sides=12), c)                    # metatarsus
    st.paw(b, Lay(s), Vector((an.x, an.y - 0.05, 0.0)), 0.06)


def head(b, s):
    """Head-local units (x 0.62 m): cranium centre at the origin, nose at y ~ -0.26."""
    L = Lay(s)
    h, c, k = L.h, s.coat, s.head
    b.add(nh.ellipsoid(h(0, 0.005, 0.0), (0.12, 0.135, 0.115), subdivisions=4), c)          # cranium
    b.add(nh.ellipsoid(h(0, 0.08, -0.01), (0.105, 0.09, 0.11)), c)                           # occiput into the neck
    b.add(nh.ellipsoid(h(0, 0.0, 0.07), (0.075, 0.10, 0.06)), c)                           # temporalis / sagittal area
    b.add(nh.ellipsoid(h(0, -0.035, 0.075), (0.088, 0.075, 0.065)), c)                          # domed forehead
    # straight, steep forehead-nose line to a tall short muzzle
    b.add(nh.tube([h(0, -0.08, 0.075), h(0, -0.165, 0.03), h(0, -0.232, -0.012)], [0.07, 0.056, 0.046],
                  sides=16, scale_xy=(1.15, 0.85)), c)
    b.add(nh.ellipsoid(h(0, -0.16, -0.05), (0.066, 0.095, 0.078)), c)                       # tall muzzle body
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(sx * 0.058, -0.10, 0.058), (0.04, 0.03, 0.02),
                           rotation=Matrix.Rotation(sx * 0.3, 3, "Y")), c)                  # brow
        b.add(nh.ellipsoid(h(sx * 0.105, -0.05, -0.035), (0.065, 0.095, 0.052)), c)            # wide zygomatic cheek
        b.add(nh.ellipsoid(h(sx * 0.031, -0.222, -0.085), (0.036, 0.045, 0.05)), c)        # whisker pad
        b.add(nh.ellipsoid(h(sx * 0.06, -0.165, -0.118), (0.036, 0.075, 0.05)), c)          # tall upper lip over the sabre root
    b.add(nh.tube([h(0, -0.02, -0.10), h(0, -0.19, -0.155)], [0.058, 0.036], sides=14, scale_xy=(1.0, 0.9)), c)  # mandible
    # the deep mandibular flange: a chin plate dropping well below the jaw line
    b.add(nh.ellipsoid(h(0, -0.20, -0.168), (0.03, 0.017, 0.04),
                       rotation=Matrix.Rotation(-0.25, 3, "X")), c)
    b.add(nh.ellipsoid(h(0, -0.215, -0.14), (0.04, 0.03, 0.03)), c)                         # closed lower lip
    for sx in (-1, 1):
        rot = Matrix.Rotation(sx * -0.5, 3, "Z") @ Matrix.Rotation(sx * -0.35, 3, "Y")
        b.add(nh.ellipsoid(h(sx * 0.088, 0.0, 0.125), (0.06, 0.022, 0.066), rotation=rot,
                           deform=lambda v: 1.0 - 0.15 * max(0.0, v.z)), c)                 # small rounded ear


def tail(b, s):
    root = Vector((0, 0.43, 0.58))
    pts = [tuple(root + Vector(p)) for p in s.tail]
    b.add(nh.tube(pts, list(s.tail_r), sides=12), s.coat)
    b.add(nh.ellipsoid(pts[-1], (s.tail_r[-1],) * 3), s.coat)
    return [Vector(p) for p in pts]


def tail_rest(b, s):
    """tail()'s own curve, flattened (z offsets x 0.4): trailing back along the ground behind the
    croup instead of curving down to it from above. Pre-DROP coordinates - built into the group
    that gets lowered with the torso."""
    root = Vector((0, 0.43, 0.58))
    pts = [tuple(root + Vector((p[0], p[1], p[2] * 0.4))) for p in s.tail]
    b.add(nh.tube(pts, list(s.tail_r), sides=12), s.coat)
    b.add(nh.ellipsoid(pts[-1], (s.tail_r[-1],) * 3), s.coat)
    return [Vector(p) for p in pts]


def front_leg_rest(b, s, x):
    """Folded forward, sphinx-style: the heavy upper arm folds down from the (lowered) shoulder,
    the thick forearm lies forward along the ground, the broad paw rests flat ahead of the chest.
    Final-frame (post-DROP) coordinates throughout - these are new anatomy, not translated."""
    c = s.coat
    shoulder = Vector((x * 0.85, -0.44, 0.37))
    b.add(nh.ellipsoid(tuple(shoulder), (0.09, 0.15, 0.13)), c)                            # shoulder mass
    elbow = Vector((x * 1.0, -0.47, 0.17))
    b.add(nh.tube([tuple(shoulder), tuple(elbow)], [0.095, 0.08], sides=16, scale_xy=(0.7, 1.0)), c)  # upper arm, folded down
    b.add(nh.ellipsoid(tuple(elbow), (0.085, 0.10, 0.095)), c)                             # elbow / triceps
    wrist = Vector((x * 0.95, -0.80, 0.075))
    mid = (elbow + wrist) * 0.5 + Vector((0, 0, 0.02))
    b.add(nh.tube([tuple(elbow), tuple(mid), tuple(wrist)], [0.075, 0.062, 0.048], sides=14), c)  # forearm, forward along the ground
    b.add(nh.ellipsoid(tuple(mid), (0.062, 0.08, 0.05)), c)                                # forearm muscle
    st.paw(b, Lay(s), Vector((wrist.x, wrist.y - 0.04, 0)), 0.068)


def hind_leg_rest(b, s, x):
    """Tucked under/beside the lowered haunch: the broad thigh bridges into the torso's croup,
    the gaskin and high hock folding forward under the belly instead of trailing back."""
    c = s.coat
    haunch = Vector((x * 0.92, 0.30, 0.32))
    b.add(nh.ellipsoid(tuple(haunch), (0.125, 0.19, 0.16)), c)
    knee = Vector((x * 1.05, 0.14, 0.15))
    b.add(nh.tube([tuple(haunch), tuple(knee)], [0.11, 0.07], sides=14, scale_xy=(0.65, 1.0)), c)   # thigh, folded down
    hock = Vector((x * 1.08, -0.02, 0.075))
    b.add(nh.tube([tuple(knee), tuple(hock)], [0.062, 0.045], sides=12), c)                # gaskin, folded forward
    b.add(nh.ellipsoid(tuple(knee.lerp(hock, 0.4)), (0.055, 0.07, 0.045)), c)              # calf
    st.paw(b, Lay(s), Vector((hock.x, hock.y - 0.03, 0)), 0.06)


# ---------------------------------------------------------------- paint

class Painter(st.Painter):
    """Builder paint for the body; the face redone for this head: pale whisker pads, chin and
    throat, a thin dark lip seam, dark-rimmed eyes with a pale patch below, dark ear backs,
    small spots on the forehead."""

    def __call__(self, co, n):
        s, p = self.s, co
        pa = _pa(p)   # standing-frame position (REST lowers the torso/head by DROP as a rigid group)
        q = (pa - self.ho) / self.hs
        if not (q.y < 0.17 and q.z > -0.30 and abs(q.x) < 0.25):
            c = super().__call__(pa, n)
            td, _tt = self.tail_param(pa)
            if p.z > 0.1 and td > max(s.tail_r) * 1.3:   # small solid leopard-like spots (inferred)
                c = nh.lerp(c, s.spot, 0.8 * st.spots(p, 22.0, 0.36) * nh.smoothstep(-0.6, 0.0, n.z))
            return c
        c = nh.lerp(nh.lerp(s.pale, s.coat, 0.55), s.coat, nh.smoothstep(-0.3, 0.3, n.z))
        c = nh.lerp(c, s.coat_dark, 0.14 * max(0.0, st.noise.noise(p * 6.0)))
        pads = nh.smoothstep(-0.20, -0.235, q.y) * nh.smoothstep(-0.06, -0.085, q.z)
        chin = nh.smoothstep(-0.125, -0.155, q.z) * nh.smoothstep(-0.04, -0.12, q.y) * 0.75
        throat = nh.smoothstep(-0.2, -0.7, n.z) * nh.smoothstep(-0.05, -0.12, q.z)
        c = nh.lerp(c, s.pale, max(pads, chin, throat) * 0.85)
        if abs(q.x) < 0.045 and q.z > -0.03 and n.z > 0.2:
            c = nh.lerp(c, s.coat_dark, 0.3 * (1 - abs(q.x) / 0.045) * nh.smoothstep(-0.28, -0.14, q.y))
        if q.z > 0.04 and q.y > -0.09 and n.z > 0.3:
            c = nh.lerp(c, s.spot, 0.6 * st.spots(p, 60.0, 0.20))
        seam = -0.148 + 0.10 * max(0.0, q.y + 0.13)
        if q.y < -0.09 and abs(q.z - seam) < 0.006 and n.z < 0.5 and abs(q.x) > 0.05:
            c = nh.lerp(c, st.LIP, 0.85)
        for e in self.eyes:
            d = (p - e) / self.hs
            r = Vector((d.x, d.y, d.z * 1.5)).length
            if r < 0.06:
                c = nh.lerp(c, s.pale, 0.7 * nh.smoothstep(-0.012, -0.03, d.z) * (1 - nh.smoothstep(0.04, 0.06, r)))
                c = nh.lerp(c, st.LIP, 0.9 * (1.0 - nh.smoothstep(0.032, 0.040, r)))
        if q.z > 0.125 and abs(q.x) > 0.06 and q.y > 0.0:
            c = nh.lerp(c, st.LIP, 0.6) if n.y > 0.15 else nh.lerp(c, s.pale, 0.3)
        return c


# ---------------------------------------------------------------- details

def find_eyes(L, surf):
    eyes, normals = [], []
    for sx in (-1, 1):
        p, n = surf.hit(L.h(sx * 0.043, -0.06, 0.035), (sx * 0.12, -1, 0.05))
        eyes.append(p)
        normals.append(n)
    return eyes, normals


def sabre(mb, L, sx, length, depth, flat, x0=0.05, root_z=-0.06):
    """nh_sabretooth.sabre with the root further out, so the blades hang just outside the chin
    flange (where Megantereon's canine tips rest), the convex front edge bowing forward."""
    k = L.s.head
    root = Vector(L.h(sx * x0, -0.205, root_z))
    pts, radii = [], []
    steps = 8
    for i in range(steps + 1):
        t = i / steps
        y = -0.018 * math.sin(t * math.pi) + 0.055 * t * t
        pts.append(tuple(root + Vector((sx * 0.008 * t, y, -length * t)) * k))
        radii.append(depth * k * (1.0 - t ** 1.6) ** 0.8 if i < steps else 0.0)
    col = lambda co, n: nh.lerp(st.TOOTH, st.TOOTH_ROOT, nh.smoothstep(root.z - 0.08 * k, root.z, co.z))
    mb.add(nh.tube(pts, radii, sides=10, scale_xy=(1.0, flat)), col, alpha=nh.IVORY_ALPHA)


def details(mb, L, surf, eyes, normals):
    s, h, k = L.s, L.h, L.s.head
    for i, sx in enumerate((-1, 1)):
        e = eyes[i]
        look = (normals[i] * 0.6 + Vector((sx * 0.2, -1, 0.05)) * 0.4).normalized()
        rot = look.to_track_quat("-Y", "Z").to_matrix()
        ec = e - look * 0.006 * k     # a flush almond lens under the brow, not a bead
        mb.add(nh.ellipsoid(tuple(ec), (0.039 * k, 0.015 * k, 0.023 * k), subdivisions=3, rotation=rot), EYE)
        mb.add(nh.ellipsoid(tuple(ec + look * 0.0135 * k), (0.012 * k, 0.003 * k, 0.013 * k), subdivisions=2,
                            rotation=rot), st.PUPIL)
        for j in range(4):
            a = math.radians(-16 + j * 10)
            start, n = surf.hit(h(sx * 0.062, -0.12, -0.095 + j * 0.011), (0, -1, 0))
            end = start + Vector((sx * math.cos(a) * 0.17, 0.06, math.sin(a) * 0.05)) * k
            mb.add(nh.tube([tuple(start - n * 0.004), tuple(end)], [0.0022, 0.0], sides=3), st.WHISKER)
        sabre(mb, L, sx, s.sabre, s.sabre_depth, s.sabre_flat)
    o = Vector(h(0, -0.55, 0.0))
    p, n = surf.hit(o, Vector(h(0, -0.235, -0.025)) - o)
    mb.add(nh.ellipsoid(tuple(p + n * -0.006), (0.044 * k, 0.018 * k, 0.026 * k), subdivisions=3,
                        deform=lambda v: 1.0 - 0.5 * max(0.0, -v.z) * (abs(v.x) + 0.3)), NOSE_LEATHER)
    claw = nh.contrast(st.CLAW, s.coat)
    for tip, d in s._claws:
        base = tip - d * 0.01
        mb.add(nh.tube([base, tip + d * 0.01 + Vector((0, 0, -0.014))], [0.006, 0.0], sides=6), claw,
               alpha=nh.HORN_ALPHA)


def _fuse_fine(builder, weight, voxel, coarse, smooth, smooth_factor, max_tris):
    """Remesh everything at the fine voxel, smooth the body as much as a coarse fuse would,
    then decimate the body harder than the head (as machairodus_aphanistus.py)."""
    src = builder.bm
    src.normal_update()
    bmesh.ops.triangulate(src, faces=src.faces)
    mesh = bpy.data.meshes.new("_fuse_src")
    src.to_mesh(mesh)
    obj = bpy.data.objects.new("_fuse_src", mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    rem = obj.modifiers.new("remesh", "REMESH")
    rem.mode, rem.voxel_size, rem.adaptivity = "VOXEL", voxel, 0.0
    bpy.ops.object.modifier_apply(modifier="remesh")
    vg = obj.vertex_groups.new(name="head")
    bod = obj.vertex_groups.new(name="body")
    for v in obj.data.vertices:
        w = weight(v.co)
        vg.add([v.index], w, "REPLACE")
        bod.add([v.index], 1.0 - w, "REPLACE")
    sm = obj.modifiers.new("smooth_body", "SMOOTH")
    sm.factor, sm.iterations, sm.vertex_group = smooth_factor, int(smooth * (coarse / voxel) ** 2 * 0.45), "body"
    sm2 = obj.modifiers.new("smooth_all", "SMOOTH")
    sm2.factor, sm2.iterations = smooth_factor, smooth
    for name in ("smooth_body", "smooth_all"):
        bpy.ops.object.modifier_apply(modifier=name)
    d1 = obj.modifiers.new("dec_all", "DECIMATE")
    d1.decimate_type, d1.ratio = "COLLAPSE", FACE_KEEP
    bpy.ops.object.modifier_apply(modifier="dec_all")
    dec = obj.modifiers.new("decimate", "DECIMATE")
    dec.decimate_type, dec.vertex_group, dec.invert_vertex_group = "COLLAPSE", "head", True
    lo, hi = 0.02, 1.0
    dg = bpy.context.evaluated_depsgraph_get()
    for _ in range(12):
        dec.ratio = (lo + hi) / 2
        dg.update()
        n = sum(len(p.vertices) - 2 for p in obj.evaluated_get(dg).data.polygons)
        lo, hi = (dec.ratio, hi) if n < max_tris else (lo, dec.ratio)
    dec.ratio = lo
    dg.update()
    out = bmesh.new()
    out.from_mesh(obj.evaluated_get(dg).to_mesh())
    obj.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    src.free()
    for f in out.faces:
        f.smooth = True
    out.loops.layers.color.new("Col")
    return out


def build(s):
    s._claws.clear()
    L = Lay(s)   # unshifted (standing-frame): Painter's pa-compensation reads against this
    # torso, head and tail are built exactly as for the walker (head() uses its own unshifted
    # Lay(s), same as L here) and then - for REST - lowered as one rigid group, so the neck stays
    # joined to the head exactly as built; legs are new, pose-specific anatomy, built directly in
    # the final (lowered) frame.
    tb = nh.MeshBuilder()
    body(tb, s)
    head(tb, s)
    tail_pts = (tail_rest if REST else tail)(tb, s)
    if REST:
        nh.transform(tb.bm, Matrix.Translation((0, 0, -DROP)))
    b = nh.MeshBuilder()
    b.add(tb.bm)
    if REST:
        front_leg_rest(b, s, -0.125)
        front_leg_rest(b, s, 0.125)
        hind_leg_rest(b, s, -0.115)
        hind_leg_rest(b, s, 0.115)
    else:
        front_leg(b, s, -0.125, -0.11)     # walking: left fore and right hind forward
        front_leg(b, s, 0.125, 0.09)
        hind_leg(b, s, -0.115, 0.08)
        hind_leg(b, s, 0.115, -0.10)
    L2 = Lay(s, DROP if REST else 0.0)   # already-lowered: find_eyes/sabre/details place new
                                         # geometry straight into REST's final frame
    fc = L2.head_origin + Vector((0, -0.09, -0.04)) * s.head
    r0, r1 = 0.26 * s.head, 0.36 * s.head
    fused = _fuse_fine(b, lambda co: 1.0 - nh.smoothstep(r0, r1, (co - fc).length), FACE_VOXEL, BODY_VOXEL, 4, 0.5,
                       s.max_tris)
    fused.normal_update()
    for v in fused.verts:
        v.co += v.normal * st.fur_displace(v.co)
    fused.normal_update()
    surf = st.Surface(fused)
    eyes, normals = find_eyes(L2, surf)
    belly, _n = surf.hit((0, -0.1, 0.0), (0, 0, 1))
    mb = nh.MeshBuilder()
    mb.add(fused, color=Painter(L, tail_pts, eyes))
    details(mb, L2, surf, eyes, normals)
    obj = mb.to_object(s.name)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{s.name}: belly at {belly.z:.3f}, height {top:.3f}, mapHip ~ {belly.z / top:.2f}")
    return obj


if __name__ == "__main__":
    name = SPEC.name + ("Rest" if REST else "")
    nh.run(lambda: build(SPEC), name, ground=(0.48, 0.47, 0.30), views=((35, 25), (-90, 8), (20, 65)))
