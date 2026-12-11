"""
Procedural dodo (Raphus cucullatus, Holocene of Mauritius, extinct by 1662)
for map colonies.

A flightless giant pigeon about 1 m tall and 10-18 kg, living on an island
without mammal predators: a stout, rounded body on short, thick yellow legs with
black claws, tiny useless wings, a curly tuft of tail feathers, and a big head
with a bare face and a long, heavy, hooked bill. Built with nh_pal_bird.py, then
repainted after the best evidence (the Savery and Roelant paintings, Mansur's
painting for Jahangir, modern reconstructions):
  * plumage brownish- to bluish-grey, darker on the back, paler underneath;
  * small greyish wings with pale, whitish tips, and a curly tuft of pale
    whitish-grey tail feathers;
  * the bill pale greenish-yellow to yellowish-grey, a darker, blackish sheath
    near its base, the hooked tip tinged pinkish-red;
  * a bare, pale face round the eye; the eye a pale yellow-white iris round a
    dark pupil, with a catchlight, bulging a little from the face.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/raphus_cucullatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/RaphusCucullatus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
import nh_model as nh  # noqa: E402

import nh_jur_kit as kit  # noqa: E402
import nh_pal_bird as nb  # noqa: E402

BACK = (0.33, 0.32, 0.35)        # darker bluish-grey back
FLANK = (0.50, 0.48, 0.47)       # brownish-grey sides
BELLY = (0.70, 0.68, 0.64)       # paler underneath
HEAD = (0.48, 0.48, 0.51)
WING = (0.55, 0.54, 0.53)
WING_TIP = (0.78, 0.77, 0.74)
TUFT = (0.88, 0.87, 0.83)        # pale whitish-grey tail tuft
FACE = (0.86, 0.83, 0.77)        # bare, pale facial skin
BILL = (0.80, 0.80, 0.54)        # pale greenish-yellow
BILL_BASE = (0.66, 0.66, 0.56)   # yellowish-grey where it meets the face
SHEATH = (0.20, 0.20, 0.17)      # the darker, blackish sheath near the base
HOOK = (0.80, 0.52, 0.42)        # pinkish-red tinge of the hooked tip
CLAW = (0.05, 0.045, 0.04)
IRIS = (0.94, 0.91, 0.70)        # pale yellow-white
PUPIL = (0.015, 0.012, 0.01)
LID = (0.62, 0.58, 0.52)         # the thin bare rim round the eye

EYES = []                        # (centre on the skin, outward normal, radius): filled by eye()


def eye(mb, e, sx, s, hc):
    """A lively eye for the dodo (nh_pal_bird's eye_fn): found on the fused head by a ray from the
    side, a pale yellow-white iris bulging a little out of the bare face, a dark pupil looking
    forward, a thin rim of skin and a small white catchlight."""
    r = s.eye_r
    tree = BVHTree.FromBMesh(mb.bm)
    target = Vector(e)
    start = Vector((sx * (s.head_r * 3.0), target.y, target.z))
    hit, nrm, _i, _d = tree.ray_cast(start, (target - start).normalized())
    at = hit if hit is not None else target
    out = (nrm if hit is not None else Vector((sx, 0, 0))).normalized()
    out = (out * 0.8 + Vector((sx, 0, 0)) * 0.2).normalized()
    fwd = Vector((0, -1, 0))
    up = Vector((0, 0, 1))
    EYES.append((at.copy(), out.copy(), r))
    # rim of bare skin, then the eyeball standing proud of it (not sunk in a socket)
    mb.add(nh.ellipsoid(tuple(at - out * r * 0.55), (r * 1.32, r * 1.32, r * 1.32), subdivisions=2), LID)
    c = at - out * r * 0.12
    mb.add(nh.ellipsoid(tuple(c), (r, r, r), subdivisions=3), IRIS)
    look = (out * 0.85 + fwd * 0.3).normalized()
    side = look.cross(up).normalized()
    upv = look.cross(side).normalized()  # right-handed (a mirrored frame flips the faces inside out)
    from mathutils import Matrix
    rot = Matrix((side, upv, look)).transposed()
    mb.add(nh.ellipsoid(tuple(c + look * r * 0.84), (r * 0.52, r * 0.52, r * 0.24), subdivisions=2, rotation=rot), PUPIL)
    hl = (look + up * 0.5 + fwd * 0.25).normalized()
    mb.add(nh.ellipsoid(tuple(c + hl * r * 0.98), (r * 0.17, r * 0.17, r * 0.17), subdivisions=1), (1.0, 1.0, 0.97))


def bill(b, s, bb):
    """The big hooked bill (nh_pal_bird's beak_fn): deep and narrow, the culmen running nearly
    straight forward, swelling a little before the tip, which bends down into a strong hook."""
    L = s.beak_len
    keys = [(0.0, 0.0, 0.56), (0.25, -0.012, 0.48), (0.5, -0.026, 0.41), (0.7, -0.036, 0.37),
            (0.82, -0.046, 0.36), (0.9, -0.072, 0.31), (0.95, -0.11, 0.22), (0.97, -0.15, 0.1)]
    rows = kit.catmull([(0.0, -L * y, z * L / 0.3, r * s.beak_h) for y, z, r in keys], 4)
    pts = [bb + Vector(r[:3]) for r in rows]
    radii = [max(s.voxel * 1.2, r[3]) for r in rows]
    b.add(nh.tube(pts, radii, sides=20, scale_xy=(s.beak_w / s.beak_h, 1.0)), s.beak_col)


SPEC = nb.Spec(
    name="RaphusCucullatus",
    body=(0.30, 0.40, 0.32), body_z=0.62, body_pitch=8,
    neck_len=0.22, neck_r=0.13, neck_lean=25, head_r=0.13,
    beak_len=0.31, beak_h=0.17, beak_w=0.095,
    leg_len=0.34, leg_r=0.05, thigh_r=0.12, toe_len=0.11,
    wing=0.10, tail=0.14,
    plumage=FLANK, back=BACK, pale=BELLY, head_col=HEAD,
    wing_col=WING,
    beak_col=(0.80, 0.78, 0.55), leg_col=(0.88, 0.72, 0.22), eye_r=0.024, eye_fn=eye, beak_fn=bill, shaggy=0.8,
    voxel=0.012, max_tris=10000,
)


def _rot_x(v, deg):
    a = math.radians(deg)
    return Vector((v.x, v.y * math.cos(a) - v.z * math.sin(a), v.y * math.sin(a) + v.z * math.cos(a)))


def landmarks(s, dz):
    """The points nh_pal_bird.build() placed the parts at (shifted by dz, its grounding)."""
    bx, by, bz = s.body
    bc = Vector((0, 0, s.body_z))
    n0 = bc + _rot_x(Vector((0, -by * 0.75, bz * 0.35)), s.body_pitch)
    lean = math.radians(s.neck_lean)
    n2 = n0 + Vector((0, -math.sin(lean), math.cos(lean))) * s.neck_len
    hc = n2 + Vector((0, -s.head_r * 0.3, s.head_r * 0.3))
    bb = hc + Vector((0, -s.head_r * 0.75, -s.head_r * 0.1))
    wings = []
    for sx in (-1, 1):
        w0 = bc + _rot_x(Vector((sx * bx * 0.85, -by * 0.35, bz * 0.3)), s.body_pitch)
        wings.append((w0, w0 + Vector((sx * 0.01, s.wing, -s.wing * 0.25))))
    t0 = bc + _rot_x(Vector((0, by * 0.85, bz * 0.2)), s.body_pitch)
    feet = []
    for sx, stride in ((-1, -0.1), (1, 0.08)):
        feet.append((sx, Vector((sx * bx * 0.5, stride * s.leg_len, 0.0))))
    d = Vector((0, 0, dz))
    return dict(bc=bc + d, hc=hc + d, bb=bb + d, wings=[(a + d, b + d) for a, b in wings],
                t0=t0 + d, feet=[(sx, f + d) for sx, f in feet], n0=n0 + d)


def seg_t(p, a, b):
    ab = b - a
    return max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))


def paint(L, s):
    """fn(co, n, rgb, alpha) -> (rgb, alpha) or None: the dodo's colours over the built bird."""
    hc, bb = L["hc"], L["bb"]
    leg_top = s.leg_len * 0.6

    def fn(co, n, c, a):
        co = Vector(co)
        for e, _o, r in EYES:
            if (co - e).length < r * 1.6:
                return None  # the eye's own parts
        if a < 0.5 and co.z < leg_top:
            return None  # the yellow legs keep their colour
        # the bill, from the face to the hook
        if a < 0.5 and co.y < bb.y + s.head_r * 0.25:
            u = (bb.y - co.y) / s.beak_len
            col = nh.lerp(BILL_BASE, BILL, nh.smoothstep(0.0, 0.15, u))
            # the dark sheath: a saddle over the basal third, darkest on top and the sides
            sheath = nh.smoothstep(0.06, 0.14, u) * (1.0 - nh.smoothstep(0.34, 0.44, u))
            col = nh.lerp(col, SHEATH, sheath * (0.75 + 0.25 * max(0.0, n.z)))
            col = nh.lerp(col, HOOK, 0.75 * nh.smoothstep(0.78, 0.98, u))
            return col, a
        # the bare, pale face round the eye, out to the base of the bill
        f = co - hc
        face = (1.0 - nh.smoothstep(-s.head_r * 0.2, s.head_r * 0.1, f.y)) \
            * (1.0 - nh.smoothstep(s.head_r * 0.3, s.head_r * 0.5, f.z)) \
            * nh.smoothstep(-s.head_r * 0.7, -s.head_r * 0.4, f.z) \
            * nh.smoothstep(s.head_r * 0.2, s.head_r * 0.45, abs(f.x) + max(0.0, -f.y - s.head_r * 0.4))
        if face > 0.5:
            return FACE, nb.BARE_ALPHA
        # plumage: darker back, paler belly, greyer head and neck
        up = n.z
        col = nh.lerp(FLANK, BACK, nh.smoothstep(0.1, 0.8, up))
        col = nh.lerp(col, BELLY, nh.smoothstep(-0.05, -0.7, up))
        hk = nh.smoothstep(L["n0"].z, L["n0"].z + s.neck_len * 0.6, co.z)
        col = nh.lerp(col, HEAD, hk)
        col = nh.lerp(col, FACE, 0.5 * face)
        # the small greyish wings with whitish tips
        for w0, w1 in L["wings"]:
            t = seg_t(co, w0, w1)
            p = w0.lerp(w1, t)
            if (co - p).length < s.body[0] * 0.24 and co.x * w0.x > 0 and abs(co.x) > s.body[0] * 0.7:
                col = nh.lerp(WING, WING_TIP, nh.smoothstep(0.55, 1.0, t))
        # the tail tuft
        t0 = L["t0"]
        if co.y > t0.y - 0.03 and co.z > t0.z - 0.1:
            col = nh.lerp(col, TUFT, nh.smoothstep(t0.y - 0.03, t0.y + 0.06, co.y))
        k = 1.0 + 0.05 * noise.noise(co * 18.0)
        return tuple(min(1.0, x * k) for x in col), a
    return fn


def add_parts(obj, L, s):
    """The curly tail tuft and the black claws, added to the finished mesh."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    col = bm.loops.layers.color.get("Col")
    extra = nh.MeshBuilder()
    # the tuft: a few pale plumes curling up and forward over the rump
    t0 = L["t0"]
    for k, (x, lean, length) in enumerate(((0.0, 0.0, 0.2), (-0.035, -0.2, 0.18), (0.035, 0.2, 0.18),
                                           (-0.07, -0.4, 0.15), (0.07, 0.4, 0.15), (-0.1, -0.6, 0.12),
                                           (0.1, 0.6, 0.12))):
        base = t0 + Vector((x, -0.02, 0.02))
        pts, radii = [], []
        for i in range(9):
            u = i / 8
            a = u * math.pi * 1.15                      # the curl: back, up, then over forward
            rr = length * (1.0 - 0.45 * u)
            pts.append(base + Vector((x * 0.6 * u + lean * 0.06 * u, math.sin(a) * rr * 0.75,
                                      (1.0 - math.cos(a)) * rr * 0.55)))
            radii.append(0.034 * (1.0 - 0.75 * u) + 0.003)
        extra.add(nh.tube(pts, radii, sides=7, scale_xy=(1.8, 0.8)),
                  lambda co, n, kk=k: nh.lerp(TUFT, (0.97, 0.96, 0.93), 0.4 * max(0.0, n.z)))
    # black claws on the three front toes and the hind toe
    for sx, foot in L["feet"]:
        for a in (-0.45, 0.0, 0.45):
            d = Vector((math.sin(a) * sx, -math.cos(a), 0))
            b = foot + d * s.toe_len * 0.92 + Vector((0, 0, s.leg_r * 0.4))
            extra.add(nh.tube([b, b + d * s.leg_r * 0.6 + Vector((0, 0, -s.leg_r * 0.12)),
                               b + d * s.leg_r * 1.0 + Vector((0, 0, -s.leg_r * 0.38))],
                              [s.leg_r * 0.3, s.leg_r * 0.2, 0.0], sides=6), CLAW)
        b = foot + Vector((0, s.toe_len * 0.33, s.leg_r * 0.3))
        extra.add(nh.tube([b, b + Vector((0, s.leg_r * 0.6, -s.leg_r * 0.25))], [s.leg_r * 0.22, 0.0], sides=6), CLAW)
    src = extra.bm
    vmap = {v: bm.verts.new(v.co) for v in src.verts}
    scol = src.loops.layers.color["Col"]
    for f in src.faces:
        nf = bm.faces.new([vmap[v] for v in f.verts])
        nf.smooth = True
        for l, sl in zip(nf.loops, f.loops):
            c = sl[scol]
            # claws are bare (no feathers drawn on them), the tuft is feathered
            l[col] = (c[0], c[1], c[2], nb.BARE_ALPHA if c[0] < 0.1 else 1.0)
    bm.to_mesh(obj.data)
    bm.free()
    src.free()


def repaint(obj, fn):
    me = obj.data
    attr = me.color_attributes["Col"]
    for li, loop in enumerate(me.loops):
        v = me.vertices[loop.vertex_index]
        c = attr.data[li].color_srgb
        res = fn(v.co, v.normal, (c[0], c[1], c[2]), c[3])
        if res is not None:
            rgb, a = res
            attr.data[li].color_srgb = (rgb[0], rgb[1], rgb[2], a)


def even_bare(obj):
    """One bare mark per face: where a face had bare and feathered corners, its alpha ran from 0.3
    to 1 across it, through the shader's see-through wing-membrane band (0.40..0.445), and left a
    dithered seam round the bare face and the bill. Each face takes its corners' majority."""
    me = obj.data
    attr = me.color_attributes["Col"]
    for poly in me.polygons:
        idx = list(poly.loop_indices)
        al = [attr.data[i].color[3] for i in idx]
        bare = [abs(a - nb.BARE_ALPHA) < 0.05 for a in al]
        if any(bare) and not all(bare):
            a = nb.BARE_ALPHA if sum(bare) * 2 >= len(bare) else 1.0
            for i in idx:
                c = attr.data[i].color
                attr.data[i].color = (c[0], c[1], c[2], a)


def build():
    EYES.clear()
    zbefore = []
    orig = nh.ground_to_zero

    def ground(obj):  # remember how far nh_pal_bird grounded the bird, to find its parts again
        zbefore.append(-min(v.co.z for v in obj.data.vertices))
        orig(obj)
    nh.ground_to_zero = ground
    try:
        obj = nb.build(SPEC)
    finally:
        nh.ground_to_zero = orig
    dz = zbefore[0] if zbefore else 0.0
    EYES[:] = [(e + Vector((0, 0, dz)), o, r) for e, o, r in EYES]
    L = landmarks(SPEC, dz)
    repaint(obj, paint(L, SPEC))
    add_parts(obj, L, SPEC)
    even_bare(obj)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, SPEC.name, ground=SPEC.ground)
