"""
Procedural Thylacosmilus atrox (Late Miocene - Pliocene of Argentina, ~9-3 Ma) for map
colonies: a sparassodont, a metatherian (marsupial relative) that evolved a sabre-toothed
body plan independently of the cats.

Puma- to jaguar-sized (shoulder ~0.6 m, head+body ~1.15-1.3 m, tail ~0.4 m), long and low,
with short stout limbs and plantigrade hind feet, non-retractile claws, a long thick neck and
a long tapering tail held low. The head is NOT cat-like: a long, tall and laterally narrow
rostrum (the ever-growing canine roots arch back over the eyes), small lateral eyes, rounded
upright ears at the back of the skull, a slender lower jaw ending in a huge pendant chin
sheath (the mandibular flanges, covered in skin), with the long, slender, curved sabres
lying against its sides. Coat unknown: brown-grey with a paler chin and belly and faint dark
bands across the back and rump (a common reconstruction choice, after Nobu Tamura's and the
Wikipedia 3D restorations; inferred).

Built on nh_sabretooth.py (shared rig, map gait) but with a species-specific head, eyes,
sabres, plantigrade hind legs and paint defined here (the shared builder is not changed:
its functions are swapped for these ones before build()).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/thylacosmilus_atrox.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ThylacosmilusAtrox.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_sabretooth as st  # noqa: E402

SPEC = st.Spec(
    name="ThylacosmilusAtrox",
    withers=0.72, croup=0.75, length=1.08, girth=0.95,
    fore=1.12, hind=1.05, paw=0.95, neck=1.08, head=1.36, head_z=-0.01,
    sabre=0.25, sabre_depth=0.022, sabre_flat=0.36,
    tail=((0, 0.0, 0.0), (0, 0.17, -0.08), (0, 0.33, -0.20), (0, 0.46, -0.33), (0, 0.55, -0.42)),
    tail_r=(0.075, 0.06, 0.047, 0.035, 0.022),
    coat=(0.47, 0.40, 0.33), coat_dark=(0.30, 0.25, 0.20), pale=(0.76, 0.70, 0.62),
    spot=(0.21, 0.17, 0.13), spots=0.0, tail_tip=0.3,
)

NECK_EXTRA = 0.13       # head carried further forward on a longer neck than the cats'
LEATHER = (0.16, 0.12, 0.11)
EAR_IN = (0.62, 0.48, 0.44)


_BaseLayout = st.Layout


class Layout(_BaseLayout):
    @property
    def head_origin(self):
        return _BaseLayout.head_origin.fget(self) + Vector((0, -NECK_EXTRA, 0))


def head(b, L):
    """Long, tall, narrow-snouted sparassodont head with a pendant chin sheath."""
    h, c = L.h, L.s.coat
    b.add(nh.ellipsoid(h(0, 0.03, 0.0), (0.092, 0.115, 0.088), subdivisions=4), c)        # braincase
    b.add(nh.ellipsoid(h(0, 0.05, 0.035), (0.062, 0.095, 0.07)), c)                       # temporal muscles
    # tall, laterally narrow rostrum; dorsal line nearly straight, gently down to the nose
    b.add(nh.tube([h(0, -0.01, 0.012), h(0, -0.09, 0.0), h(0, -0.16, -0.022), h(0, -0.205, -0.045)],
                  [0.094, 0.088, 0.072, 0.050], sides=16, scale_xy=(0.68, 1.0)), c)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(sx * 0.040, -0.10, -0.01), (0.032, 0.085, 0.07)), c)         # canine-root swelling
        b.add(nh.ellipsoid(h(sx * 0.078, 0.0, -0.035), (0.038, 0.075, 0.035)), c)         # cheekbone
        b.add(nh.ellipsoid(h(sx * 0.032, -0.16, -0.068), (0.030, 0.06, 0.03)), c)         # upper lip
        # rounded upright ears at the back of the skull, opening forward and a little out
        b.add(nh.ellipsoid(h(sx * 0.060, 0.065, 0.088), (0.032, 0.020, 0.042)), c)
    b.add(nh.ellipsoid(h(0, -0.205, -0.045), (0.036, 0.03, 0.036)), c)                    # nose pad
    # slender lower jaw
    b.add(nh.tube([h(0, 0.06, -0.075), h(0, -0.06, -0.098), h(0, -0.15, -0.108)], [0.055, 0.042, 0.038],
                  sides=12, scale_xy=(1.15, 1.0)), c)
    b.add(nh.ellipsoid(h(0, -0.02, -0.10), (0.06, 0.07, 0.04)), c)                        # throat under the jaw
    # the mandibular flanges: a deep, narrow pendant chin sheath reaching the sabre tips,
    # growing straight out of the front of the lower jaw (a plate, broad fore-aft)
    b.add(nh.ellipsoid(h(0, -0.150, -0.128), (0.046, 0.075, 0.050)), c)
    b.add(nh.ellipsoid(h(0, -0.168, -0.195), (0.042, 0.068, 0.080)), c)
    b.add(nh.ellipsoid(h(0, -0.160, -0.262), (0.036, 0.058, 0.052)), c)


def torso(b, L):
    """nh_sabretooth.torso with a neck that narrows into the smaller, longer head."""
    s, T, g = L.s, L.trunk, L.s.girth
    b.add(nh.ellipsoid(T(0, -0.22, 0.55), (0.235 * g, 0.36 * s.length, 0.26 * g), subdivisions=4), s.coat)
    b.add(nh.ellipsoid(T(0, 0.12, 0.55), (0.20 * g, 0.32 * s.length, 0.20 * g), subdivisions=4), s.coat)
    b.add(nh.ellipsoid(T(0, 0.04, 0.63), (0.19 * g, 0.55 * s.length, 0.16 * g), subdivisions=4), s.coat)
    b.add(nh.ellipsoid(T(0, 0.40, 0.57), (0.20 * g, 0.21, 0.19 * g), subdivisions=4), s.coat)
    b.add(nh.ellipsoid(T(0, -0.40, 0.65), (0.17 * g, 0.16, 0.12 * g)), s.coat)
    b.add(nh.ellipsoid(T(0, -0.50, 0.50), (0.14 * g, 0.14, 0.14 * g)), s.coat)
    n = s.neck
    base = Vector(T(0, -0.36, 0.62))
    top = Vector(L.h(0, 0.06, -0.02))
    mid = (base + top) * 0.5 + Vector((0, 0, 0.03))
    b.add(nh.tube([tuple(base), tuple(mid), tuple(top)], [0.19 * n, 0.15 * n, 0.105 * n], sides=16), s.coat)
    b.add(nh.ellipsoid(tuple((base + top) * 0.5 + Vector((0, 0, -0.07))), (0.11 * n, 0.15, 0.10 * n)), s.coat)


def find_eyes(L, surf):
    eyes, normals = [], []
    for sx in (-1, 1):
        p, n = surf.hit(L.h(0, -0.030, 0.020), (sx * 1.0, -0.30, 0.10))
        eyes.append(p)
        normals.append(n)
    return eyes, normals


def sabre(mb, L, sx, length, depth, flat):
    """Long, slender, laterally flattened canine curving down and back along the chin sheath."""
    h, k = L.h, L.s.head
    root = Vector(h(sx * 0.050, -0.185, -0.06))
    pts, radii = [], []
    steps = 9
    for i in range(steps + 1):
        t = i / steps
        a = t * math.radians(38)                    # arc: starts vertical, tip swept back
        r = length / math.radians(38)
        y = (1 - math.cos(a)) * r
        z = -math.sin(a) * r
        pts.append(tuple(root + Vector((sx * 0.006 * t, y, z)) * k))
        radii.append(depth * k * (1.0 - t ** 1.7) ** 0.8 if i < steps else 0.0)
    col = lambda co, n: nh.lerp(st.TOOTH, st.TOOTH_ROOT, nh.smoothstep(root.z - 0.08 * k, root.z, co.z))
    mb.add(nh.tube(pts, radii, sides=10, scale_xy=(1.0, flat)), col, alpha=nh.IVORY_ALPHA)


def details(mb, L, surf, eyes, normals):
    s, h, k = L.s, L.h, L.s.head
    for i, sx in enumerate((-1, 1)):
        e = eyes[i]
        look = (normals[i] * 0.7 + Vector((sx * 0.1, -0.6, 0.05))).normalized()
        mb.add(nh.ellipsoid(tuple(e - look * 0.008 * k), (0.016 * k, 0.016 * k, 0.013 * k), subdivisions=3),
               (0.22, 0.15, 0.08))
        mb.add(nh.ellipsoid(tuple(e + look * 0.004 * k), (0.008 * k, 0.008 * k, 0.008 * k), subdivisions=2),
               st.PUPIL)
        for j in range(3):
            a = math.radians(-12 + j * 12)
            start, n = surf.hit(h(sx * 0.02, -0.17, -0.05 + j * 0.012), (sx, -0.3, 0))
            end = start + Vector((sx * math.cos(a) * 0.12, 0.05, math.sin(a) * 0.04)) * k
            mb.add(nh.tube([tuple(start - n * 0.003), tuple(end)], [0.002, 0.0], sides=3), st.WHISKER)
        sabre(mb, L, sx, s.sabre, s.sabre_depth, s.sabre_flat)
    p, n = surf.hit(h(0, -0.40, -0.048), (0, 1, 0))
    mb.add(nh.ellipsoid(tuple(p + Vector((0, 0.009, 0))), (0.020 * k, 0.008 * k, 0.015 * k), subdivisions=2),
           LEATHER)
    claw = nh.contrast(st.CLAW, s.coat)
    for tip, d in s._claws:          # non-retractile claws, always showing
        base = tip - d * 0.012
        mb.add(nh.tube([base, tip + d * 0.016 + Vector((0, 0, -0.018))], [0.008, 0.0], sides=6), claw,
               alpha=nh.HORN_ALPHA)


def front_leg(b, L, x, stride):
    """nh_sabretooth.front_leg with slimmer shoulders: straight, stout columns (no cat-like hump)."""
    f = L.s.fore
    F = L.front
    b.add(nh.ellipsoid(F(x * 0.88, -0.40, 0.60), (0.065 * f, 0.13, 0.15)), L.s.coat)        # scapula
    b.add(nh.ellipsoid(F(x * 1.02, -0.44, 0.45), (0.088 * f, 0.11 * f, 0.13 * f)), L.s.coat)  # triceps
    b.add(nh.tube([F(x * 1.02, -0.46, 0.52), F(x, -0.41, 0.31)], [0.10 * f, 0.085 * f], sides=12), L.s.coat)
    wrist = Vector(F(x, -0.44 + stride, 0.09))
    b.add(nh.tube([F(x, -0.41, 0.33), F(x, -0.42 + stride * 0.5, 0.21), tuple(wrist)],
                  [0.085 * f, 0.072 * f, 0.06 * f], sides=12), L.s.coat)                      # forearm
    b.add(nh.ellipsoid(F(x * 1.02, -0.41 + stride * 0.3, 0.27), (0.07 * f, 0.08 * f, 0.10 * f)), L.s.coat)
    st.paw(b, L, Vector((wrist.x, wrist.y - 0.04, 0)), 0.098 * L.s.paw * (0.5 + 0.5 * f))


def hind_leg(b, L, x, stride):
    """Haunch, thigh, short shank and a flat plantigrade foot (heel near the ground)."""
    f = L.s.hind
    H = L.hindp
    b.add(nh.ellipsoid(H(x * 0.85, 0.40, 0.53), (0.115 * f, 0.18 * f, 0.19 * f)), L.s.coat)
    b.add(nh.ellipsoid(H(x * 1.0, 0.33, 0.37), (0.095 * f, 0.12 * f, 0.13 * f)), L.s.coat)
    knee = Vector(H(x * 1.03, 0.30, 0.30))
    heel = Vector(H(x * 1.02, 0.46 + stride * 0.6, 0.075))
    ball = Vector(H(x, 0.34 + stride, 0.05))
    b.add(nh.tube([tuple(knee), tuple(heel)], [0.085 * f, 0.055 * f], sides=12), L.s.coat)   # short shank
    b.add(nh.ellipsoid(H(x * 1.03, 0.38 + stride * 0.3, 0.22), (0.065 * f, 0.08 * f, 0.08 * f)), L.s.coat)
    b.add(nh.tube([tuple(heel), tuple(ball)], [0.052 * f, 0.048 * f], sides=10), L.s.coat)   # flat sole
    st.paw(b, L, Vector((ball.x, ball.y - 0.03, 0)), 0.085 * L.s.paw * (0.5 + 0.5 * f))


class Painter(st.Painter):
    def __call__(self, co, n):
        s, p = self.s, co
        q = (p - self.ho) / self.hs
        on_head = q.y < 0.14 and q.z > -0.36 and abs(q.x) < 0.2
        under = nh.smoothstep(-0.25, -0.7, n.z) * (1.0 - nh.smoothstep(0.40, 0.55, p.z / max(s.croup, 0.1) * 0.76))
        inner = 0.0
        if p.z < 0.5 * s.withers / 0.8:
            inner = nh.smoothstep(0.15, 0.55, -n.x * math.copysign(1, p.x)) * nh.smoothstep(0.1, 0.16, abs(p.x))
        throat = 0.0
        if not on_head and p.y < self.ho.y + 0.45:
            throat = nh.smoothstep(-0.1, -0.6, n.z) * nh.smoothstep(self.ho.y + 0.45, self.ho.y + 0.15, p.y)

        c = nh.lerp(nh.lerp(s.pale, s.coat, 0.55), s.coat, nh.smoothstep(-0.3, 0.3, n.z))
        c = nh.lerp(c, s.coat_dark, 0.5 * nh.smoothstep(0.6, 0.95, n.z) * nh.smoothstep(s.croup - 0.1, s.croup, p.z))
        c = nh.lerp(c, s.coat_dark, 0.14 * max(0.0, noise.noise(p * 6.0)))
        white = min(1.0, under * 0.75 + inner * 0.5 + throat * 0.7)
        if p.z < 0.1:
            white *= 0.3
        c = nh.lerp(c, s.pale, white)

        td, tt = self.tail_param(p)
        if td < max(s.tail_r) * 1.4 and p.y > self.tail_pts[0].y - 0.02:
            c = nh.lerp(c, s.coat_dark, s.tail_tip * nh.smoothstep(0.7, 0.95, tt) * 1.6)
        elif on_head:
            chin = nh.smoothstep(-0.10, -0.16, q.z)
            c = nh.lerp(c, s.pale, 0.75 * chin)
            snout = nh.smoothstep(-0.15, -0.20, q.y) * nh.smoothstep(-0.10, -0.03, q.z)
            c = nh.lerp(c, nh.lerp(s.coat, EAR_IN, 0.5), 0.5 * snout)
            if q.z > 0.06 and abs(q.x) > 0.04 and q.y > 0.05 and n.y < -0.2:
                c = nh.lerp(c, EAR_IN, 0.6)                       # inner ear
            for e in self.eyes:
                r = ((p - e) / self.hs).length
                if r < 0.03:
                    c = nh.lerp(c, LEATHER, 0.7 * (1.0 - nh.smoothstep(0.02, 0.03, r)))
        elif p.z > 0.35 and n.z > -0.2 and -0.25 < p.y < 0.62:
            # faint dark bands across the back and rump (reconstruction choice)
            w = 0.5 + 0.5 * math.sin(p.y * 2 * math.pi / 0.15 + 0.5 * noise.noise(p * 3.0))
            band = nh.smoothstep(0.58, 0.82, w) * nh.smoothstep(-0.25, 0.10, p.y)
            band *= nh.smoothstep(0.35, 0.55, p.z) * (1.0 - white)
            c = nh.lerp(c, s.spot, 0.9 * band)
        return c


st.Layout = Layout
st.head = head
st.torso = torso
st.find_eyes = find_eyes
st.details = details
st.hind_leg = hind_leg
st.front_leg = front_leg
st.Painter = Painter

if __name__ == "__main__":
    st.main(SPEC, ground=(0.50, 0.47, 0.30))
