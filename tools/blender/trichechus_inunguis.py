"""
Procedural Amazonian manatee (Trichechus inunguis) for map colonies: smaller, darker, freshwater-only
manatee with NO nails on the flippers and a pale belly patch; variant of american_manatee.py.

One seamless fused body (torso, head, lip pads, flippers and a paddle tail that
thins to its edge) with fine skin creases and wrinkles displaced into the surface,
smooth near-black skin with a faint algae film and the pale pink-white chest patch.
Crisp details on top: a prehensile split upper lip covered in bristles,
nostrils on top of the snout, tiny eyes; no flipper nails (inunguis = "nail-less").

model-iterate 2026-12-28 (iNaturalist and Wikipedia photos of T. inunguis side and front, West
Indian manatee face photos): the pale healed-scar streaks removed (they read as white scratches from
above; Amazonian manatees in the photos are smooth and glossy black), algae film halved, the
forehead-snout saddle made shallow (side photos show one smooth taper), LOD0 decimated 19k -> ~13k.
Faces -Y, pivot at the body centre (Swim style: shown at the water surface).

Usage:
  blender --background --python tools/blender/american_manatee.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TrichechusInunguis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

SKIN = (0.12, 0.12, 0.13)        # near-black back
SKIN_DARK = (0.06, 0.06, 0.07)   # crease shadows / mottling
BELLY = (0.62, 0.56, 0.56)       # pale pink-white breast patch
ALGAE = (0.16, 0.20, 0.14)       # faint green film on the back
SCAR = (0.56, 0.54, 0.50)        # healed scars
LIP = (0.27, 0.27, 0.26)        # muzzle reads darker in the face photos
BRISTLE = (0.50, 0.48, 0.44)     # short greyish stiff bristles
DARK = (0.08, 0.07, 0.06)
NAIL = (0.60, 0.57, 0.50)
EYE = (0.02, 0.02, 0.02)

# a few healed scars on the back: (start, end) in XY, painted and slightly sunk
SCARS = []   # none: the Amazonian photos show smooth unscarred skin


def _seg_dist(p, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - ax - dx * t, p[1] - ay - dy * t)


def scar_amount(co, n):
    if n.z < 0.45:
        return 0.0
    if not SCARS:
        return 0.0
    d = min(_seg_dist((co.x, co.y), a, b) for a, b in SCARS)
    return nh.smoothstep(0.011, 0.003, d)


def crease(co):
    """0..1: fine transverse skin creases, wobbly and broken up, stronger behind the head."""
    w = noise.noise(co * 4.0) * 2.5 + noise.noise(co * 11.0) * 0.6
    line = abs(math.sin(co.y * 120.0 + w + 2.0 * noise.noise(co * 2.0)))
    k = (1.0 - line) ** 8                                   # thin lines
    k *= nh.smoothstep(0.0, 0.45, noise.noise(co * 7.0 + Vector((9, 2, 4))))  # broken, short creases
    neck = math.exp(-((co.y + 0.36) / 0.08) ** 2)            # neck folds
    return min(1.0, k * (0.6 + 1.2 * neck))


def displace(co, n):
    """Offset along the normal: fine wrinkle creases, skin pebbling, sunk scars."""
    d = -0.0035 * crease(co)
    d += 0.0012 * noise.noise(co * 70.0)
    d += 0.004 * noise.noise(co * 9.0)
    d -= 0.002 * scar_amount(co, n)
    # cleft between the two lobes of the split upper lip
    if co.y < -0.66 and co.z < 0.0:
        d -= 0.016 * math.exp(-(co.x / 0.014) ** 2) * nh.smoothstep(-0.66, -0.72, co.y)
    # shallow saddle between forehead and the raised nostril pad (side profile photos)
    if -0.60 < co.y < -0.46 and n.z > 0.4:
        d -= 0.004 * math.exp(-((co.y + 0.535) / 0.035) ** 2) * nh.smoothstep(0.4, 0.8, n.z)
    # deep radial folds on the muzzle front and lip pads (face photos)
    if co.y < -0.56:
        ang = math.atan2(co.x, co.z + 0.12)
        d -= 0.008 * (1.0 - abs(math.sin(ang * 7.0 + 0.6 * noise.noise(co * 6.0)))) ** 3 \
            * nh.smoothstep(-0.56, -0.64, co.y)
    return d


def skin(co, n):
    up = nh.smoothstep(-0.6, 0.5, n.z)
    c = nh.lerp(BELLY, SKIN, up)
    chest = nh.smoothstep(0.30, -0.15, co.y) * nh.smoothstep(0.55, 0.0, n.z) * nh.smoothstep(0.65, 0.0, abs(n.x))
    c = nh.lerp(c, BELLY, 0.6 * chest)
    mott = noise.noise(co * 7.0 + Vector((2.0, 5.0, 1.0)))
    c = nh.lerp(c, SKIN_DARK, 0.4 * max(0.0, mott))
    c = nh.lerp(c, nh.lerp(SKIN, BELLY, 0.5), 0.25 * max(0.0, noise.noise(co * 18.0)))
    c = nh.lerp(c, SKIN_DARK, 0.45 * crease(co))
    alg = noise.noise(co * 3.2 + Vector((7.0, 1.0, 3.0))) + 0.25 * noise.noise(co * 14.0)
    if n.z > 0.25 and alg > 0.12:
        c = nh.lerp(c, ALGAE, min(1.0, (alg - 0.12) * 4.0) * nh.smoothstep(0.25, 0.65, n.z) * 0.4)
    s = scar_amount(co, n)
    if s > 0:
        c = nh.lerp(c, SCAR, s * 0.7)
    if co.y < -0.54:  # muzzle darker, fading in from the face
        c = nh.lerp(c, LIP, 0.6 * nh.smoothstep(-0.54, -0.64, co.y))
    return c


# ---------------------------------------------------------------- body parts (fused)

def torso():
    # snout (-Y) to tail stock (+Y), smooth profile resampled densely
    # no neck pinch: from above the head tapers smoothly into the body (drone photos), widest
    # just behind the flippers; the tail stock stays thick (~0.45 of max width) into the paddle
    # face rework: the snout is deflected DOWN (trichechid rostrum), so the front rows drop
    prof = [(-0.58, 0.14, -0.10), (-0.50, 0.185, -0.07), (-0.42, 0.22, -0.045), (-0.32, 0.25, -0.02),
            (-0.18, 0.31, 0.0), (0.0, 0.345, 0.0), (0.22, 0.335, 0.0), (0.42, 0.28, -0.01),
            (0.60, 0.215, -0.02), (0.76, 0.165, -0.02), (0.92, 0.13, -0.02), (1.02, 0.11, -0.02)]
    pts, rs = [], []
    for (y0, r0, z0), (y1, r1, z1) in zip(prof, prof[1:]):
        for k in range(4):
            t = k / 4
            ts = t * t * (3 - 2 * t)
            pts.append((0, y0 + (y1 - y0) * t, z0 + (z1 - z0) * ts))
            rs.append(r0 + (r1 - r0) * ts)
    pts.append((0, prof[-1][0], prof[-1][2]))
    rs.append(prof[-1][1])
    bm = nh.tube(pts, rs, sides=28, scale_xy=(1.0, 0.88))
    for v in bm.verts:
        if v.co.z < 0:
            v.co.z *= 0.9  # flatter belly
    return bm


def muzzle():
    """Square-ish snout with the two big fleshy lobes of the split upper lip, chin below."""
    # face rework: a broad, deep, downturned muzzle (~0.75 of head width from the front), the
    # horseshoe upper-lip pads hanging below it and a small lower lip set back underneath
    parts = [nh.uv_ellipsoid((0, -0.605, -0.11), (0.142, 0.10, 0.11), segments=28, rings=16)]
    for sx in (1, -1):
        parts.append(nh.uv_ellipsoid((sx * 0.064, -0.665, -0.145), (0.078, 0.066, 0.082),
                                     segments=22, rings=14))
    parts.append(nh.uv_ellipsoid((0, -0.615, -0.225), (0.075, 0.055, 0.035), segments=18, rings=8))  # lower lip
    parts.append(nh.uv_ellipsoid((0, -0.655, -0.04), (0.095, 0.06, 0.05), segments=20, rings=10))  # nostril pad
    return parts


def tail():
    """Rounded spatulate paddle, ~0.8 of the body's width and ~1/4 of total length (drone
    photos), thinning to its edge."""
    bm = nh.uv_ellipsoid((0, 0, 0), (0.28, 0.26, 0.05), segments=40, rings=16)
    for v in bm.verts:
        t = nh.smoothstep(0.26, -0.26, v.co.y)          # 1 at the root
        rad = math.hypot(v.co.x / 0.28, v.co.y / 0.26)  # 0 centre .. 1 rim
        v.co.x *= 1.0 - 0.15 * t ** 2
        v.co.z *= (1.0 + 1.1 * t) * (1.0 - 0.5 * rad ** 2)
    nh.transform(bm, Matrix.Translation(Vector((0, 1.15, -0.02))))
    return bm


FLIPPER_TIPS = {}


def flipper(sx):
    """Broad paddle flipper (~1/6 of total length) hanging down and back from the chest, its flat
    face turned outward; aerofoil section (thick leading edge), rounded tip."""
    L, W, T = 0.20, 0.085, 0.042          # half-length, half-width, half-thickness

    bm = nh.uv_ellipsoid((0, 0, 0), (T, W, L), segments=20, rings=14)
    for v in bm.verts:
        u = (L - v.co.z) / (2 * L)          # 0 at the root (top) .. 1 at the tip
        v.co.y *= 0.85 + 0.35 * math.sin(math.pi * min(1.0, u * 1.1))  # widest past mid: a paddle
        lead = nh.smoothstep(0.0, -W, v.co.y)   # front edge thicker, trailing edge thin
        v.co.x *= (0.6 + 0.6 * lead) * (1.0 - 0.3 * u)
    # tilt: tip down, back (+Y) and a little out
    rot = (Matrix.Rotation(sx * math.radians(-22), 4, "Y") @
           Matrix.Rotation(math.radians(32), 4, "X"))
    nh.transform(bm, rot)
    root = Vector((sx * 0.235, -0.30, -0.10))
    top = rot @ Vector((0, 0, L))
    nh.transform(bm, Matrix.Translation(root - top))
    tip = root - top + rot @ Vector((0, 0, -L))
    FLIPPER_TIPS[sx] = (root, tip, rot)
    return bm


# ---------------------------------------------------------------- crisp details

class Surface:
    """Snaps detail positions onto the fused body."""

    def __init__(self, bm):
        self.tree = BVHTree.FromBMesh(bm)

    def snap(self, p, lift=0.0):
        hit, normal, _i, _d = self.tree.find_nearest(Vector(p))
        return hit + normal * lift, normal


def bristles(surf):
    """Short pale bristles studding the two lip pads, angled outward and down."""
    parts = []
    for sx in (1, -1):
        for i in range(13):
            for j in range(6):
                u = i / 12.0 + (0.5 / 12.0 if j % 2 else 0.0)
                v = j / 5.0
                ang = math.radians(-70 + 140 * u)
                p = (sx * (0.064 + 0.07 * math.sin(ang) * 0.9 + 0.012),
                     -0.665 - 0.066 * math.cos(ang) * 0.95,
                     -0.09 - 0.12 * v)
                jit = Vector((noise.noise(Vector((i * 1.7, j * 2.3, sx))),
                              noise.noise(Vector((j * 1.9, i * 1.3, 5.0))),
                              noise.noise(Vector((i * 2.9, sx * 3.0, j * 1.1))))) * 0.012
                base, nrm = surf.snap(Vector(p) + jit)
                if base.y > -0.64:  # keep them on the front/sides of the pads
                    continue
                tip = base + (nrm * 0.8 + Vector((0, 0, -0.4))).normalized() * 0.0045
                parts.append(nh.tube([base - nrm * 0.002, tip], [0.0016, 0.0], sides=3))
    return parts


def nostrils(surf):
    parts = []
    for sx in (1, -1):
        base, nrm = surf.snap((sx * 0.031, -0.69, 0.01))
        # a large rounded valve set into the top of the snout tip
        bm = nh.uv_ellipsoid((0, 0, 0), (0.018, 0.015, 0.006), segments=14, rings=6)
        nh.transform(bm, Matrix.Rotation(math.radians(sx * 25), 4, "Z"))
        rot = Vector((0, 0, 1)).rotation_difference(nrm).to_matrix().to_4x4()
        nh.transform(bm, rot)
        nh.transform(bm, Matrix.Translation(base - nrm * 0.0052))  # set flush into the pad
        parts.append(bm)
    return parts


def eyes(surf):
    parts = []
    for sx in (1, -1):
        base, nrm = surf.snap((sx * 0.165, -0.47, 0.005))
        parts.append((nh.ellipsoid(base - nrm * 0.003, (0.008, 0.008, 0.008), subdivisions=2), EYE))
        # puckered lid ring around the tiny eye (sphincter-like lids)
        ring = nh.uv_ellipsoid((0, 0, 0), (0.016, 0.014, 0.004), segments=16, rings=8)
        q = Vector((0, 0, 1)).rotation_difference(nrm).to_matrix().to_4x4()
        nh.transform(ring, q)
        nh.transform(ring, Matrix.Translation(base - nrm * 0.002))
        parts.append((ring, SKIN_DARK))
    return parts


def nails(surf):
    """Three to four flat pale nails near the tip of each flipper, on the outer face."""
    parts = []
    for sx in (1, -1):
        root, tip, rot = FLIPPER_TIPS[sx]
        for k in range(4):
            off = rot @ Vector((sx * 0.03, (k - 1.5) * 0.03, 0.0))
            p = root.lerp(tip, 0.78) + off
            base, nrm = surf.snap(p)
            bm = nh.uv_ellipsoid((0, 0, 0), (0.008, 0.010, 0.0025), segments=10, rings=6)
            q = Vector((0, 0, 1)).rotation_difference(nrm).to_matrix().to_4x4()
            nh.transform(bm, q)
            nh.transform(bm, Matrix.Translation(base + nrm * 0.001))
            parts.append(bm)
    return parts


def build():
    body = nh.MeshBuilder()
    body.add(torso(), SKIN)
    for p in muzzle():
        body.add(p, SKIN)
    body.add(tail(), SKIN)
    for sx in (1, -1):
        body.add(flipper(sx), SKIN)
    fused = body.fuse(voxel=0.0235, smooth=5, smooth_factor=0.5, max_tris=12500)

    fused.normal_update()
    for v in fused.verts:
        v.co += v.normal * displace(v.co, v.normal)
    fused.normal_update()
    surf = Surface(fused)

    mb = nh.MeshBuilder()
    details = []
    details += [(b, BRISTLE) for b in bristles(surf)]
    details += [(b, DARK) for b in nostrils(surf)]
    details += eyes(surf)
    # mouth: a dark crescent gap between the hanging upper-lip pads and the small lower lip
    for k in range(-8, 9):
        x = k * 0.0075
        c, _n = surf.snap((x, -0.665 + 0.0004 * k * k, -0.205 - 0.00012 * k * k))
        details.append((nh.uv_ellipsoid(c, (0.009, 0.005, 0.0022), segments=8, rings=5), DARK))
    mb.add(fused, color=skin)
    for bm, col in details:
        mb.add(bm, col)
    return mb.to_object("TrichechusInunguis", roughness=0.75)


def closeup(path, target, dist, az, el, lens=60):
    """Extra render aimed at `target` (after nh.run set up the scene and camera)."""
    scene = bpy.context.scene
    cam = scene.camera
    cam.data.lens = lens
    a, e = math.radians(az), math.radians(el)
    target = Vector(target)
    cam.location = target + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    nh.run(build, "TrichechusInunguis", background=(0.10, 0.32, 0.36),
           views=((35, 35), (-90, 8), (160, 70)))
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render" in argv:
        out = Path(argv[argv.index("--render") + 1])
        closeup(out.with_name(out.stem + "_head.png"), (0, -0.62, -0.05), 0.75, 30, 20)
