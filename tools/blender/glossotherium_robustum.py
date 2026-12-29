"""
Procedural Glossotherium robustum (Pleistocene of South America, ~1.5 Ma - 12 ka; the pampas
of Argentina, Uruguay, southern Brazil) for map colonies: a mylodontid ground sloth about
3.5-4 m long with the tail and about 1-1.5 tonnes, a grazer and digger.

This script also holds the ground-sloth body used by the other ground-sloth species scripts
(mylodon_darwinii, scelidotherium_leptocephalum, hapalops_elongatus), which import it and call
run_sloth() with their own SlothSpec. It re-uses the helpers of nh_megatherium.py (oriented
ellipsoids, smooth tubes, curved claws, the shaggy coat and its paint) but builds its own
trunk, head, limbs and tail here:

  * trunk: a long barrel that swells back into a very broad pelvis, so the hips are the highest
    and widest point and the back slopes down to the shoulders; the chest is narrower and deep;
  * head: carried low on a short thick neck; the skull shape is per species (Glossotherium: a
    broad, deep head with a wide, squared muzzle - the premaxillae flare for cropping grass -
    and a very deep lower jaw with a forward "spout"; Scelidotherium: a long, narrow tubular
    head; Hapalops: a short deep face); small eyes high on the side, small ears, bare nose pad
    and lips, a carved mouth line;
  * forelimbs: strong, the hand on its outer edge with the big claws of digits II-III folded
    inward (Glossotherium: three huge digging claws);
  * hind limbs: short, massive columns; the foot on its outer edge, the big claw curled in;
  * a thick, tapering tail;
  * a shaggy coat displaced into the surface (dense coarse hair is known from Mylodon hide),
    with the pale dermal ossicles of mylodontids speckled through it as small bumps.

After the Vienna and MLP mounts, the MNHN Paris mount and the Glossotherium skull plates
(Owen 1842), the Horsfall restoration and the Tamura size comparison (see
tools/dossiers/animals/glossotherium_robustum.md). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/glossotherium_robustum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GlossotheriumRobustum.fbx
"""

import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_megatherium as meg  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

oriented, smooth_tube, claw = meg.oriented, meg.smooth_tube, meg.claw
TAG_COAT, TAG_SKIN = meg.TAG_COAT, meg.TAG_SKIN


@dataclass
class SlothSpec(meg.MegatheriumSpec):
    length: float = 1.0      # trunk length (y) multiplier
    leg: float = 1.0         # leg length: the trunk's height above the ground
    chest: float = 1.0       # chest width relative to the pelvis
    head_y: float = -0.80    # head centre (before length / leg scaling of the trunk)
    head_z: float = 0.60
    head_pitch: float = 8.0  # the snout tipped down (degrees)
    snout_w: float = 1.0     # muzzle width at the tip (Glossotherium wide, Scelidotherium narrow)
    snout_d: float = 1.0     # muzzle depth
    jaw_d: float = 1.0       # lower-jaw depth
    tail_len: float = 1.0
    tail_sag: float = 0.0    # a long, thin tail sags under its weight, swings aside and rests its tip on the ground
    stride: float = 1.0
    ossicles: float = 0.0    # pale dermal bones in the hide
    big_claws: float = 1.0   # fore claws (digging)
    shag: float = 1.0
    fore_thick: float = 1.0  # forelimb girth


STRIDE = {"lf": -0.07, "rf": 0.05, "lh": 0.05, "rh": -0.06}


def Y(s, y):
    return y * s.length


def Z(s, z):
    """Heights of the trunk scale with leg length about the ground."""
    return z * s.leg


def head_c(s):
    return Vector((0, Y(s, s.head_y), Z(s, s.head_z)))


def head_p(s):
    """Head-local point -> model (x right, -y forward, z up, units of a Megatherium-sized head)."""
    h, hk, sl = head_c(s), s.head_k, s.snout_len
    rot = Matrix.Rotation(-s.head_pitch * 3.14159 / 180.0, 3, "X")

    def p(x, y, z):
        fy = -y
        w = 1.0 + (s.snout_w - 1.0) * nh.smoothstep(0.04, 0.17, fy)
        d = 1.0 + (s.snout_d - 1.0) * nh.smoothstep(0.04, 0.17, fy)
        if z < -0.03:
            d *= 1.0 + (s.jaw_d - 1.0) * nh.smoothstep(-0.03, -0.09, z)
        q = Vector((x * w, y * (sl if y < -0.06 else 1.0), z * d))
        return h + (rot @ q) * hk
    return p


# ---------------------------------------------------------------- anatomy

def torso(b, s):
    k, w, c = s.bulk, s.hip_w, s.chest
    zz = lambda z: Z(s, z)  # noqa: E731
    yy = lambda y: Y(s, y)  # noqa: E731
    b.add(oriented((0, yy(-0.42), zz(0.60)), (0.19 * k * c, 0.25 * s.length, 0.21 * k), pitch=-8), TAG_COAT)   # chest
    b.add(oriented((0, yy(-0.10), zz(0.62)), (0.25 * k, 0.40 * s.length, 0.26 * k), segments=28, rings=20), TAG_COAT)
    b.add(oriented((0, yy(0.26), zz(0.67)), (0.34 * k * w, 0.30 * s.length, 0.28 * k), segments=28, rings=20), TAG_COAT)
    b.add(oriented((0, yy(0.44), zz(0.64)), (0.29 * k * w, 0.21 * s.length, 0.24 * k)), TAG_COAT)                # rump
    b.add(oriented((0, yy(-0.02), zz(0.44)), (0.21 * k, 0.38 * s.length, 0.10)), TAG_COAT)                        # belly
    for sx in (-1, 1):
        b.add(oriented((sx * 0.21 * k, yy(-0.02), zz(0.52)), (0.06, 0.32 * s.length, 0.12)), TAG_COAT)           # flank skirt
        b.add(oriented((sx * 0.15 * k * c, yy(-0.44), zz(0.64)), (0.10, 0.14, 0.13)), TAG_COAT)                  # shoulders
    h = head_c(s)
    b.add(smooth_tube([(0, yy(-0.46), zz(0.64)), (0, (yy(-0.46) + h.y) * 0.5, (zz(0.64) + h.z) * 0.5 + 0.02),
                       (0, h.y + 0.06 * s.head_k, h.z + 0.01)],
                      [0.16 * k * c, 0.13 * k, 0.09 * s.head_k], sides=18), TAG_COAT)


def head(b, s):
    """Sloth face: cranium, snout to a bare nose pad and lip, deep lower jaw, cheeks and ears."""
    p, hk = head_p(s), s.head_k

    def r(*v):
        return tuple(c * hk for c in v)

    b.add(oriented(p(0, 0.03, 0.02), r(0.058, 0.10, 0.060), pitch=-4, segments=28, rings=20), TAG_COAT)   # cranium
    b.add(oriented(p(0, 0.075, 0.032), r(0.050, 0.05, 0.05)), TAG_COAT)                                   # occiput
    sw, sd = s.snout_w, s.snout_d
    b.add(smooth_tube([p(0, -0.03, 0.024), p(0, -0.11, 0.010), p(0, -0.170, -0.010), p(0, -0.186, -0.016)],
                      [0.052 * hk, 0.042 * hk, 0.032 * hk, 0.012 * hk], sides=20, scale_xy=(0.72 * (0.5 + 0.5 * sw), 0.5 + 0.5 * sd)), TAG_COAT)    # snout
    b.add(oriented(p(0, -0.075, 0.000), r(0.046, 0.07, 0.044)), TAG_COAT)                     # snout base, cheeks
    b.add(oriented(p(0, -0.180, -0.012), r(0.019 * sw, 0.016, 0.017 * sd), pitch=18), TAG_SKIN)   # bare nose pad
    b.add(oriented(p(0, -0.184, -0.030), r(0.026 * sw, 0.028, 0.020 * sd), pitch=-10), TAG_COAT)  # broad upper lip
    for sx in (-1, 1):   # the wide, squared muzzle corners of the grazers (premaxillae)
        b.add(oriented(p(sx * 0.016, -0.172, -0.024), r(0.014, 0.024, 0.020)), TAG_COAT)
    # lower jaw: deep, with the forward spout and the convex ventral margin
    b.add(oriented(p(0, -0.065, -0.056), r(0.042, 0.105, 0.045), pitch=6, segments=24, rings=16), TAG_COAT)
    b.add(oriented(p(0, -0.040, -0.078), r(0.036, 0.070, 0.030)), TAG_COAT)
    b.add(oriented(p(0, -0.146, -0.056), r(0.022 * sw, 0.036, 0.016), pitch=8), TAG_COAT)     # lower lip
    b.add(oriented(p(0, 0.03, -0.045), r(0.050, 0.045, 0.050)), TAG_COAT)                    # jaw angle, throat
    b.add(smooth_tube([p(0, -0.02, -0.058), p(0, -0.09, -0.056), p(0, -0.145, -0.052), p(0, -0.165, -0.050)],
                      [0.036 * hk, 0.030 * hk, 0.020 * hk, 0.006 * hk], sides=16, scale_xy=(0.5 + 0.5 * sw, 0.8)), TAG_COAT)  # mandible body
    for sx in (-1, 1):
        b.add(oriented(p(sx * 0.042, -0.030, -0.012), r(0.022, 0.075, 0.034), pitch=-8), TAG_COAT)   # zygoma + masseter
        b.add(oriented(p(sx * 0.054, 0.082, 0.045), r(0.010, 0.022, 0.024), roll=sx * 35, yaw=sx * 20), TAG_COAT)  # ears


def fore_limb(b, out, s, sx):
    """Strong arm; the hand rests on its outer edge, the big claws folded in under it."""
    st = STRIDE["lf" if sx < 0 else "rf"] * s.stride
    x = sx * 0.19 * s.bulk * s.chest
    sh = Vector((x, Y(s, -0.44), Z(s, 0.62)))
    el = Vector((x * 1.2, Y(s, -0.40), Z(s, 0.62) - 0.27 * s.fore_len * s.leg))
    wr = Vector((x * 1.22, Y(s, -0.46) + st, 0.12 * s.fore_thick))
    ft = s.fore_thick
    b.add(smooth_tube([tuple(sh), tuple(el)], [0.105 * ft, 0.085 * ft], sides=14), TAG_COAT)
    b.add(oriented((x * 1.05, Y(s, -0.42), sh.z - 0.14 * s.leg), (0.10 * ft, 0.12 * ft, 0.17 * s.leg), roll=sx * 12), TAG_COAT)
    b.add(smooth_tube([tuple(el), tuple((el + wr) * 0.5 + Vector((0, -0.01, 0))), tuple(wr)],
                      [0.08 * ft, 0.07 * ft, 0.055 * ft], sides=14), TAG_COAT)
    b.add(oriented((x * 1.22, wr.y + 0.06 - st * 0.6, (el.z + wr.z) * 0.5), (0.065 * ft, 0.075 * ft, 0.11 * s.leg)), TAG_COAT)
    wr.z = 0.10 * ft
    hc = Vector((wr.x + sx * 0.012 * ft, wr.y - 0.045 * ft, 0.055 * ft))
    b.add(oriented(tuple(hc), (0.05 * ft, 0.10 * ft, 0.058 * ft), roll=sx * -18), TAG_COAT)
    b.add(oriented((hc.x + sx * 0.022 * ft, hc.y, 0.022 * ft), (0.03 * ft, 0.085 * ft, 0.024 * ft)), TAG_SKIN)    # outer-edge pad
    ck = s.claw_k * s.big_claws
    for i, (dy, ln, rr) in enumerate(((-0.06, 0.17, 0.022), (-0.03, 0.20, 0.025), (0.0, 0.15, 0.02))):
        base = Vector((hc.x - sx * 0.035 * ft, hc.y + (dy - 0.03) * ft, (0.095 - i * 0.006) * ft))
        out.append((claw(base, (-sx * 0.35, -0.85, -0.25), ln * ck, rr * ck, 160, (1.0, 0.0, 0.0)), s))


def hind_limb(b, out, s, sx):
    """Short, massive column growing out of the flank; long foot on its outer edge."""
    t = s.hind_thick
    st = STRIDE["lh" if sx < 0 else "rh"] * s.stride
    x = sx * 0.28 * s.bulk * s.hip_w
    hip = Vector((x * 0.80, Y(s, 0.26), Z(s, 0.64)))
    knee = Vector((x * 0.95, Y(s, 0.22) + st * 0.3, 0.36 * s.leg))
    ank = Vector((x * 0.98, Y(s, 0.30) + st, 0.11 * t))
    b.add(smooth_tube([tuple(hip), tuple(knee), tuple(ank)], [0.17 * t, 0.135 * t, 0.095 * t],
                      steps=6, sides=18, scale_xy=(0.85, 1.0)), TAG_COAT)
    b.add(oriented((x * 0.86, Y(s, 0.27), Z(s, 0.50)), (0.13 * t, 0.20, 0.20 * t * s.leg), pitch=-8), TAG_COAT)
    fc = Vector((x * 1.0 + sx * 0.01, Y(s, 0.30) + st - 0.08 * t, 0.05 * t))
    b.add(oriented(tuple(fc), (0.07 * t, 0.16 * t, 0.055 * t), roll=sx * -14), TAG_COAT)
    b.add(oriented((fc.x, fc.y + 0.14 * t, 0.07 * t), (0.055 * t, 0.06 * t, 0.06 * t)), TAG_COAT)          # heel
    b.add(oriented((fc.x + sx * 0.03 * t, fc.y + 0.02, 0.02 * t), (0.035 * t, 0.16 * t, 0.02 * t)), TAG_SKIN)  # outer sole
    ck = s.claw_k
    base = Vector((fc.x - sx * 0.03 * t, fc.y - 0.12 * t, 0.055 * t))
    out.append((claw(base, (-sx * 0.35, -0.75, -0.3), 0.17 * ck, 0.024 * ck, 130, (0.0, 0.0, -sx * 1.0)), s))
    base = Vector((fc.x - sx * 0.005, fc.y - 0.14 * t, 0.05 * t))
    out.append((claw(base, (-sx * 0.1, -0.9, -0.3), 0.07 * ck, 0.012 * ck, 90, (sx * 1.0, 0.0, 0.0)), s))


def tail(b, s):
    k, L = s.tail_k, s.tail_len
    y0, z0 = Y(s, 0.52), Z(s, 0.64)
    rr = [0.16 * k, 0.13 * k, 0.09 * k, 0.05 * k, 0.018]
    pts = [(0, y0, z0), (0, y0 + 0.17 * L, z0 - 0.08), (0, y0 + 0.33 * L, z0 - 0.17),
           (0, y0 + 0.46 * L, z0 - 0.24), (0, y0 + 0.55 * L, z0 - 0.28)]
    if s.tail_sag > 0:
        # the extra drop is taken out of the run backward so the tail keeps its length; whatever
        # reaches the ground lies along it
        sag = s.tail_sag
        out = [pts[0]]
        for (x, y, z), u, r in zip(pts[1:], (0.25, 0.5, 0.75, 1.0), rr[1:]):
            dz = sag * 0.30 * L * (u ** 1.4) * 0.8
            zz = max(r * 0.9, z - dz)
            dy = (y - y0) * (1.0 - 0.12 * sag * u)
            out.append((sag * 0.07 * L * u * u, y0 + dy, zz))
        pts = out
    b.add(smooth_tube(pts, rr, sides=16), TAG_COAT)


# ---------------------------------------------------------------- face, coat

def hair_amount(s, co, n):
    """Shared coat lengths, short and smooth on the muzzle and round the eyes."""
    p = head_p(s)
    h = head_c(s)
    d = (co - p(0, -0.16, -0.025)).length / s.head_k
    k = 0.1 + 0.9 * nh.smoothstep(0.05, 0.10, d)
    for sx in (-1, 1):
        k *= 0.3 + 0.7 * nh.smoothstep(0.02, 0.045, (co - p(sx * 0.058, -0.025, 0.036)).length / s.head_k)
    face = 1.0 - nh.smoothstep(0.10, 0.22, (co - h).length / s.head_k)
    feet = 1.0 - nh.smoothstep(0.06, 0.18, co.z)
    flank = nh.smoothstep(0.2, 0.7, abs(n.x)) * 0.5 + nh.smoothstep(0.0, -0.6, n.z) * 0.7
    base = 0.010 + 0.016 * min(1.0, flank)
    return s.shag * s.hair_len * base * (1.0 - 0.85 * face) * (1.0 - 0.85 * feet) * k


def strand(co):
    u = noise.noise(Vector((co.x * 120.0, co.y * 120.0, co.z * 9.0)))
    f = noise.noise(Vector((co.x * 260.0, co.y * 260.0, co.z * 22.0)))
    return max(0.0, min(1.0, 0.5 + 0.55 * u + 0.3 * f))


def sculpt_face(bm, s):
    """Eye sockets under the brow and the mouth line between the lips."""
    p = head_p(s)
    hk = s.head_k
    eyes = [p(sx * 0.058, -0.025, 0.036) for sx in (-1, 1)]
    bm.normal_update()
    moves = []
    h = head_c(s)
    for v in bm.verts:
        if (v.co - h).length > 0.30 * hk:
            continue
        m = 0.0
        for e in eyes:
            q = (v.co - e).length / (0.024 * hk)
            if q < 1.0:
                m += 0.007 * (1.0 - q * q) ** 2
        # the mouth line: a groove along the lips, from the corner forward
        for t in range(9):
            fy = 0.115 + t * 0.0115
            g = p(0, -fy, -0.044 - 0.006 * nh.smoothstep(0.14, 0.19, fy))
            dx = abs(v.co.x) - (0.030 * hk * (1.0 if fy < 0.16 else 0.8) * (1 + (s.snout_w - 1) * nh.smoothstep(0.04, 0.17, fy)))
            dzy = Vector((0, v.co.y - g.y, v.co.z - g.z)).length / hk
            if dzy < 0.010 and dx < 0.012 * hk:
                m = max(m, 0.003 * (1.0 - dzy / 0.010))
        if m > 0.0:
            moves.append((v, v.normal * (-m * hk)))
    for v, dv in moves:
        v.co += dv
    region = [v for v, _dv in moves]
    for _ in range(3):
        bmesh.ops.smooth_vert(bm, verts=region, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    return eyes


def face_paint(bm, s):
    """Bare grey muzzle and lips, a dark mask round the small eyes, a darker face."""
    col = bm.loops.layers.color["Col"]
    p, hk = head_p(s), s.head_k
    h = head_c(s)
    nose_c = p(0, -0.20, -0.016)
    eyes = [p(sx * 0.058, -0.025, 0.036) for sx in (-1, 1)]
    for f in bm.faces:
        for l in f.loops:
            co = l.vert.co
            if (co - h).length > 0.32 * hk:
                continue
            c = Vector(l[col][:3])
            bare = 1.0 - nh.smoothstep(0.024, 0.042, (co - nose_c).length / hk)
            c = c.lerp(Vector(s.skin), 0.85 * bare)
            for e in eyes:
                q = (co - e)
                q.y *= 0.7 if q.y > 0 else 1.0
                c = c.lerp(Vector((0.10, 0.07, 0.05)), 0.8 * (1.0 - nh.smoothstep(0.02, 0.05, q.length / hk)))
            l[col] = (c.x, c.y, c.z, l[col][3])


def ossicle_bumps(bm, s):
    """The dermal ossicles of mylodontids: small pale nodules in the hide of the back and flanks."""
    if s.ossicles <= 0:
        return
    col = bm.loops.layers.color["Col"]
    bump = {}
    for v in bm.verts:
        if v.co.z < 0.35 * s.leg or v.normal.z < -0.2:
            continue
        nz = noise.noise(v.co * 55.0)
        if nz > 0.42:
            bump[v] = (nz - 0.42) / 0.58
    for v, a in bump.items():
        v.co += v.normal * 0.006 * a * s.ossicles
    for f in bm.faces:
        for l in f.loops:
            a = bump.get(l.vert, 0.0)
            if a > 0:
                c = nh.lerp(l[col][:3], s.coat_tip, 0.5 * a * s.ossicles)
                l[col] = (c[0], c[1], c[2], l[col][3])
    bm.normal_update()


def nostrils(tree, s):
    p, hk = head_p(s), s.head_k
    out = []
    for sx in (-1, 1):
        hit, n, _i, _d = tree.find_nearest(p(sx * 0.012 * s.snout_w, -0.205, -0.014))
        bm = nh.ellipsoid((0, 0, 0), (0.0040 * hk, 0.0040 * hk, 0.0085 * hk), subdivisions=2)
        nh.transform(bm, Matrix.Translation(hit - n * 0.0030 * hk) @ Matrix.Rotation(sx * -0.5, 4, "Y"))
        out.append((bm, (0.04, 0.03, 0.03)))
    return out


def small_eye(mb, at, out, r, iris=(0.08, 0.05, 0.03)):
    out, fwd, up = out.normalized(), Vector((0, -1, 0)), Vector((0, 0, 1))
    at = at - out * r * 0.1
    mb.add(nh.ellipsoid(tuple(at - out * r * 0.3), (r, r, r * 0.9), subdivisions=2), iris)
    look = (out * 0.75 + fwd * 0.45).normalized()
    mb.add(nh.ellipsoid(tuple(at - out * r * 0.3 + look * r * 0.6), (r * 0.5,) * 3, subdivisions=1), (0.01, 0.01, 0.01))
    mb.add(nh.ellipsoid(tuple(at - out * r * 0.3 + (look + up * 0.55 + fwd * 0.2).normalized() * r * 0.93),
                        (r * 0.14,) * 3, subdivisions=1), (0.9, 0.9, 0.86))


def decimate_face(bm, s, max_tris):
    """Decimates the body more than the face (the head keeps its finer remesh)."""
    import bpy
    hr = s.head_k * max(1.0, 0.6 + 0.4 * s.snout_len)       # long snouts keep their density too
    hm = head_p(s)(0, -0.06 * s.snout_len, 0)
    mesh = bpy.data.meshes.new("_dec")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("_dec", mesh)
    bpy.context.scene.collection.objects.link(obj)
    n = sum(len(p.vertices) - 2 for p in mesh.polygons)
    g = obj.vertex_groups.new(name="keep")
    nf = 0
    for v in mesh.vertices:
        keep = 1.0 - nh.smoothstep(0.16 * hr, 0.24 * hr, (v.co - hm).length)
        nf += keep > 0.5
        g.add([v.index], 1.0 - 0.85 * keep, "REPLACE")
    mod = obj.modifiers.new("dec", "DECIMATE")
    face_t = 2 * nf * 0.75
    mod.ratio = min(1.0, max(0.02, (max_tris - face_t) / max(n - 2 * nf, 1)))
    mod.vertex_group = "keep"
    mod.vertex_group_factor = 1.0
    dg = bpy.context.evaluated_depsgraph_get()
    out = bmesh.new()
    out.from_mesh(obj.evaluated_get(dg).to_mesh())
    obj.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    return out


def build_sloth(s):
    meg.head_c = head_c          # the shared coat helpers look these up at call time
    meg.strand = strand
    meg.hair_amount = hair_amount
    b = nh.MeshBuilder()
    claws = []
    torso(b, s)
    head(b, s)
    for sx in (-1, 1):
        fore_limb(b, claws, s, sx)
        hind_limb(b, claws, s, sx)
    tail(b, s)
    fused = b.fuse(voxel=s.voxel, smooth=6, smooth_factor=0.5)
    w = meg.skin_weight(fused)
    meg.shaggy(fused, w, s)
    eyes = sculpt_face(fused, s)
    fused = decimate_face(fused, s, s.max_tris + 2200)
    meg.paint(fused, s)
    face_paint(fused, s)
    ossicle_bumps(fused, s)
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused)
    for bm, c in nostrils(tree, s):
        mb.add(bm, c)
    for e in eyes:
        hit, n, _i, _d = tree.find_nearest(e)
        small_eye(mb, hit, n, 0.012 * s.head_k)
    for bm, _s in claws:
        bm.verts.ensure_lookup_table()
        base = bm.verts[0].co.copy()
        mb.add(bm, meg.paint_claw(bm, s, base), alpha=nh.HORN_ALPHA)
    obj = mb.to_object(s.name, roughness=0.85)
    nh.ground_to_zero(obj)
    return obj


def run_sloth(spec):
    nh.run(lambda: build_sloth(spec), spec.name, ground=(0.52, 0.48, 0.30),
           views=((35, 20), (-90, 6), (0, 8), (20, 60)))


SPEC = SlothSpec(
    name="GlossotheriumRobustum",
    voxel=0.0095, max_tris=15000,
    bulk=1.0, hip_w=1.05, chest=0.95, length=1.0, leg=0.92, fore_len=0.95, hind_thick=1.0,
    head_k=1.30, snout_len=0.85, snout_w=1.55, snout_d=1.15, jaw_d=1.0, head_y=-0.78, head_z=0.58, head_pitch=10,
    tail_k=1.0, tail_len=1.0, hair_len=0.9, claw_k=1.0, big_claws=1.25, ossicles=0.7,
    coat=(0.30, 0.21, 0.13), coat_tip=(0.46, 0.35, 0.22), underfur=(0.15, 0.10, 0.065),
    face=(0.21, 0.15, 0.10), skin=(0.24, 0.21, 0.19),
)

if __name__ == "__main__":
    run_sloth(SPEC)
