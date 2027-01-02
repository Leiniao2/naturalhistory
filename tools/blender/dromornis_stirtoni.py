"""
Procedural Dromornis stirtoni (Late Miocene of central Australia) for map
colonies: Stirton's thunderbird, one of the largest birds that ever lived.

A flightless bird about 3 m tall and up to 600 kg, related to ducks and geese,
with a massive, deep, blunt-tipped beak, tiny wings, a heavy body and stout
legs ending in hoof-like toes. Brown plumage, a pale grey head and a horn-
coloured beak. Faces -Y, pivot on the ground.

Built on nh_neo_bigbird.py's Spec and look, but with its own build() (adapted
from the builder) for what the shared one can't draw: the hatchet-shaped,
laterally compressed bill (deep at the base, its culmen running on from the
forehead and arching down to a blunt tip, a nearly straight, deep lower jaw),
a longer barrel body with a drooping tail plume, an S-curved neck carrying the
head well ahead of the breast, and broad toes with blunt hoof-like nails.
Proportions from the Anserimorphs size comparison silhouette (Wikimedia), the
Alice Springs / Flinders mount and the Bullockornis skull (see
tools/dossiers/animals/dromornis_stirtoni.md).

Usage:
  blender --background --python tools/blender/dromornis_stirtoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DromornisStirtoni.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Matrix, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_bigbird as q  # noqa: E402

SPEC = q.Spec(
    name="DromornisStirtoni",
    detail=True,
    hip=0.95, body=(0.33, 0.60, 0.36), body_tilt=6, leg_r=0.115,
    neck=((0, -0.34, 0.30), (0, -0.40, 0.62), (0, -0.52, 0.84)), neck_r=(0.20, 0.15, 0.115),
    head_r=0.15, beak_len=0.42, beak_h=0.34, hook=0.0, wing=0.14, tail=0.22,
    feather=(0.42, 0.32, 0.22), dark=(0.24, 0.17, 0.11), pale=(0.66, 0.57, 0.44),
    head_col=(0.55, 0.53, 0.50), beak_col=(0.50, 0.44, 0.33), leg_col=(0.40, 0.36, 0.30), stride=0.0,
    shag=0.014, max_tris=14000, voxel=0.016,
)
BEAK_W = 0.40      # bill half-width / half-depth: a narrow, laterally compressed bill
NAIL = (0.22, 0.19, 0.16)


def bill_rows(s, base):
    """Centre line and half-depth of the bill, base to tip: the culmen continues the forehead and
    arches down to a blunt tip; the lower edge (the deep mandible) stays nearly straight, turning
    up only at the very tip."""
    D, L = s.beak_h, s.beak_len
    pts, rad = [], []
    n = 10
    for i in range(n + 1):
        t = i / n
        top = D * (0.55 - 0.08 * t - 0.17 * t ** 2.5)          # culmen: high at the base, arching down
        bot = -D * (0.45 - 0.02 * t) + D * 0.10 * t ** 3         # lower edge: straight, up at the tip
        pts.append(base + Vector((0, -L * t, (top + bot) / 2)))
        rad.append(max((top - bot) / 2, s.voxel))
    # a blunt, rounded tip
    last, r = pts[-1], rad[-1]
    pts += [last + Vector((0, -r * 0.30, -r * 0.08)), last + Vector((0, -r * 0.55, -r * 0.18)),
            last + Vector((0, -r * 0.68, -r * 0.25))]
    rad += [r * 0.85, r * 0.55, 0.0]
    return pts, rad


def build(s):
    b = nh.MeshBuilder()
    FEA, LEG, BEAK, HEAD = (1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0)
    bw, bl, bh = s.body
    C = Vector((0, 0.08, s.hip + bh * 0.35))
    tilt = math.radians(s.body_tilt)
    ax = Vector((0, -math.cos(tilt), math.sin(tilt)))
    rot = Matrix.Rotation(-tilt, 3, "X")
    b.add(nh.ellipsoid(tuple(C), (bw, bl, bh), subdivisions=4, rotation=rot), FEA)
    # deep keel-less breast and belly: an egg, fuller in front and below
    b.add(nh.ellipsoid(tuple(C + Vector((0, -bl * 0.15, -bh * 0.30))), (bw * 0.9, bl * 0.72, bh * 0.75),
                       subdivisions=3, rotation=rot), FEA)
    # a drooping tail plume, broad and flat
    root = C - ax * bl * 0.55 + Vector((0, 0, bh * 0.05))
    tail_pts = [root, root - ax * (bl * 0.3 + s.tail * 0.5) + Vector((0, 0, -s.tail * 0.3)),
                root - ax * (bl * 0.3 + s.tail) + Vector((0, 0, -s.tail * 0.8))]
    b.add(nh.tube([tuple(p) for p in tail_pts], [bh * 0.75, bh * 0.42, bh * 0.10], sides=12,
                  scale_xy=(1.1, 0.75)), FEA)
    # neck: rises from the front of the breast, then curves forward to carry the head ahead of it
    pts = [C + ax * bl * 0.55 + Vector((0, 0, bh * 0.05))] + [C + Vector(p) for p in s.neck]
    radii = [s.neck_r[0] * 1.15] + list(s.neck_r)
    b.add(nh.tube([tuple(p) for p in pts], radii, sides=14), FEA)
    hc = pts[-1] + Vector((0, -s.head_r * 0.55, s.head_r * 0.15))
    # head: broad at the back for the huge jaw muscles, not a ball
    b.add(nh.ellipsoid(tuple(hc), (s.head_r * 0.78, s.head_r * 1.25, s.head_r * 0.95), subdivisions=3), HEAD)
    base = hc + Vector((0, -s.head_r * 0.75, -s.head_r * 0.12))
    bpts, br = bill_rows(s, base)
    b.add(nh.tube([tuple(p) for p in bpts], br, sides=16, scale_xy=(BEAK_W, 1.0)), BEAK)
    # the bill's base runs back as a deep cheek under the eye
    b.add(nh.ellipsoid(tuple(base + Vector((0, s.head_r * 0.25, -s.beak_h * 0.08))),
                       (s.beak_h * 0.5 * BEAK_W * 1.25, s.head_r * 0.7, s.beak_h * 0.5)), BEAK)
    # stubby wings, folded on the flanks
    for sx in (-1, 1):
        w0 = C + Vector((sx * bw * 0.88, -bl * 0.35, bh * 0.22))
        b.add(nh.tube([tuple(w0), tuple(w0 + Vector((sx * 0.03, s.wing, -s.wing * 0.4)))], [bh * 0.22, bh * 0.06],
                      sides=8, scale_xy=(0.45, 1.0)), FEA)
    # legs (left forward): massive feathered thighs, stout bare shanks, broad hoof-like toes
    nails = []
    for sx, sw in ((-1, 1), (1, -1)):
        r = s.leg_r
        hipj = C + Vector((sx * bw * 0.55, 0.02, -bh * 0.3))
        foot = Vector((sx * bw * 0.42, 0.05 - sw * s.stride, 0.0))
        knee = Vector((sx * bw * 0.6, hipj.y - s.hip * 0.18, s.hip * 0.72))
        ankle = foot + Vector((0, s.hip * 0.10 + 0.04 * sw * min(1.0, s.stride / 0.3), s.hip * 0.38))
        b.add(nh.ellipsoid(tuple(hipj.lerp(knee, 0.4)), (r * 1.9, r * 2.3, r * 3.3)), FEA)   # drumstick
        b.add(nh.tube([tuple(knee), tuple(knee.lerp(ankle, 0.5)), tuple(ankle)], [r * 1.35, r * 0.95, r * 0.8], sides=12), LEG)
        b.add(nh.tube([tuple(ankle), tuple(foot + Vector((0, 0, r * 0.55)))], [r * 0.78, r * 0.68], sides=12), LEG)
        for a in (-0.42, 0.0, 0.42):
            d = Vector((math.sin(a), -math.cos(a), 0))
            ln = s.hip * (0.17 if a == 0 else 0.14)
            tip = foot + d * ln + Vector((0, 0, r * 0.28))
            b.add(nh.tube([tuple(foot + Vector((0, 0, r * 0.5))), tuple(foot + d * ln * 0.5 + Vector((0, 0, r * 0.38))),
                           tuple(tip)], [r * 0.62, r * 0.5, r * 0.4], sides=10, scale_xy=(1.3, 0.8)), LEG)
            nails.append((tip, d, r))
        if s.detail:   # knee and heel joints, scutes down the stout shank, knuckles on the broad toes
            b.add(nh.ellipsoid(tuple(knee), (r * 1.5, r * 1.6, r * 1.5), subdivisions=2), LEG)
            b.add(nh.ellipsoid(tuple(ankle + Vector((0, r * 0.4, 0))), (r * 1.05, r * 1.15, r * 1.0), subdivisions=2), LEG)
            for k in range(1, 8):
                t = k / 8
                pp = knee.lerp(ankle, t) if t < 0.5 else ankle.lerp(foot + Vector((0, 0, r * 0.55)), (t - 0.5) * 2)
                rr = r * (1.1 - 0.3 * t)
                b.add(nh.ellipsoid(tuple(pp + Vector((0, -rr * 0.25, 0))), (rr * 0.95, rr * 1.0, r * 0.26), subdivisions=1), LEG)
            for a in (-0.42, 0.0, 0.42):
                d = Vector((math.sin(a), -math.cos(a), 0))
                ln = s.hip * (0.17 if a == 0 else 0.14)
                for j in (0.4, 0.75):
                    b.add(nh.ellipsoid(tuple(foot + d * ln * j + Vector((0, 0, r * 0.42))), (r * 0.62,) * 3, subdivisions=1), LEG)
    fused = b.fuse(voxel=s.voxel, smooth=4, smooth_factor=0.5, max_tris=s.max_tris)
    fused.normal_update()
    # the gape: from the corner of the mouth, under the eye, along the bill to its tip
    gape_hinge = hc + Vector((0, -s.head_r * 0.45, -s.head_r * 0.25))
    gape_tip = Vector(bpts[9]) + Vector((0, 0, -br[9] * 0.15))
    beak_w = s.beak_h * 0.5 * BEAK_W * 1.1
    nh.cut_mouth(fused, gape_hinge, gape_tip, beak_w, reach=1.2)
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
                c = nh.lerp(c, (0.30, 0.26, 0.20), 0.5 * nh.smoothstep(0.3, 1.0, (p - base).length / s.beak_len))
            elif t[1] > 0.5 and t[0] < 0.5:
                c = s.leg_col
            else:
                c = s.feather
                c = nh.lerp(c, s.dark, 0.6 * nh.smoothstep(0.3, 0.9, nrm.z))
                c = nh.lerp(c, s.pale, 0.7 * nh.smoothstep(-0.1, -0.8, nrm.z))
                if t[1] > 0.5 and s.head_col:
                    c = s.head_col
                c = nh.lerp(c, s.dark, 0.25 * max(0.0, noise.noise(p * 18)))
            l[col] = (c[0], c[1], c[2], 1.0)
    mb = nh.MeshBuilder()
    mb.add(fused)
    nh.mouth_inside(mb, gape_hinge, gape_tip, beak_w, gape=s.beak_h * 0.14)
    for sx in (-1, 1):
        out = Vector((sx * 0.9, -0.25, 0.3)).normalized()
        e = hc + Vector((sx * s.head_r * 0.74, -s.head_r * 0.35, s.head_r * 0.28))
        nh.eye(mb, e, out, s.head_r * s.eye_r, s.head_col, iris=s.eye_col, lid=s.eye_lid, socket=s.eye_ring)
    if s.detail:   # nostrils: a dark slit on each side of the bill near its base
        for sx in (-1, 1):
            mb.add(nh.ellipsoid((sx * s.beak_h * 0.5 * BEAK_W * 0.85, base.y - s.beak_len * 0.16, base.z + s.beak_h * 0.1),
                                (0.015, 0.05, 0.016), subdivisions=1), s.dark)
    for tip, d, r in nails:  # blunt, convex, hoof-like nails
        mb.add(nh.tube([tuple(tip - d * r * 0.25), tuple(tip + d * r * 0.55 + Vector((0, 0, -r * 0.12))),
                        tuple(tip + d * r * 0.8 + Vector((0, 0, -r * 0.2)))], [r * 0.45, r * 0.38, 0.0],
                       sides=8, scale_xy=(1.35, 0.7)), NAIL)
    obj = mb.to_object(s.name)
    nh.mark_jaw(obj, gape_hinge, gape_tip, beak_w, depth=s.beak_h * 0.55, reach=1.2)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    belly = s.hip - 0.7 * bh
    print(f"{s.name}: hip at {s.hip:.3f}, height {top:.3f}, mapHip ~ {belly / top:.2f} (legs leave the body; hip joint {s.hip / top:.2f})")
    return obj


if __name__ == "__main__":
    nh.run(lambda: build(SPEC), SPEC.name, ground=(0.45, 0.42, 0.30), views=((35, 15), (-90, 5), (0, 5)))
