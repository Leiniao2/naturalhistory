"""
Procedural Australopithecus africanus (Pliocene to earliest Pleistocene, ~3.7-2.1 Ma; Taung,
Sterkfontein and Makapansgat, South Africa): a gracile australopith, males about 1.38 m and
41 kg, females about 1.15 m and 30 kg, fully bipedal on the ground but with long, strong arms
and curved fingers for climbing.

The head and the shared helpers come from the A. afarensis model (australopithecus_afarensis.py,
through nh_hominin_aus.py): the africanus head has a rounder, larger braincase (~450 cc, Sts 5
"Mrs. Ples"), a lighter brow and a slightly less projecting face. The body is built here
(build()): the afarensis trunk with a slightly narrower iliac flare, arms held a little out
from the trunk with the elbows slightly bent and muscle bellies on the upper arm and forearm,
tapering thighs with a gap between them and a quadriceps mass, valgus knees, human-like feet,
and a longer shaggy brown coat (hair colour inferred). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/australopithecus_africanus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AustralopithecusAfricanus.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import australopithecus_afarensis as A  # noqa: E402
import nh_hominin_aus as h  # noqa: E402
import nh_model as nh  # noqa: E402

TH, TS = A.TH, A.TS


def build():
    b = nh.MeshBuilder()
    lean = math.radians(6)
    # ---------------- trunk: bell-shaped, widest at the flaring hips, egg sections
    rows = [  # z, rx, ry front, ry back, y offset   (fractions of stature)
        (0.415, 0.088, 0.055, 0.060, 0.010),
        (0.465, 0.118, 0.064, 0.074, 0.010),   # buttocks
        (0.510, 0.128, 0.068, 0.072, 0.004),
        (0.555, 0.134, 0.086, 0.066, -0.002),  # iliac flare (widest; a little narrower than Lucy's)
        (0.600, 0.124, 0.094, 0.060, -0.006),  # rounded belly, lumbar hollow
        (0.645, 0.124, 0.094, 0.060, -0.006),  # lower ribs, wide (funnel chest)
        (0.690, 0.108, 0.084, 0.066, -0.003),
        (0.735, 0.088, 0.072, 0.064, 0.000),   # conical upper chest
        (0.770, 0.072, 0.060, 0.060, 0.002),
        (0.800, 0.064, 0.046, 0.050, 0.004),   # high, shrugged shoulder line / neck base
    ]
    base = 0.415
    rings = []
    for z, rx, ryf, ryb, oy in rows:
        dz = z - base
        rings.append((A.V(0, oy - math.sin(lean) * dz, base + math.cos(lean) * dz), rx * A.S, ryf * A.S, ryb * A.S))
    b.add(A.loft(rings), TH)
    sh_y = -math.sin(lean) * (0.775 - base)
    # trapezius slope and rounded deltoids (narrow shoulders, narrower than the hips)
    for sx in (-1, 1):
        b.add(nh.tube([tuple(A.V(0, sh_y + 0.012, 0.835)), tuple(A.V(sx * 0.050, sh_y + 0.008, 0.805)),
                       tuple(A.V(sx * 0.086, sh_y, 0.748))], [A.S * 0.040, A.S * 0.034, A.S * 0.026], sides=12), TH)
        b.add(nh.ellipsoid(tuple(A.V(sx * 0.090, sh_y, 0.730)), (A.S * 0.026, A.S * 0.032, A.S * 0.040)), TH)
        b.add(nh.ellipsoid(tuple(A.V(sx * 0.060, 0.050, 0.450)), (A.S * 0.058, A.S * 0.040, A.S * 0.055)), TH)  # buttock
    # ---------------- neck (short, forward) and head
    n0 = A.V(0, sh_y + 0.012, 0.785)
    n1 = A.V(0, sh_y - 0.018, 0.862)
    b.add(nh.tube([tuple(n0), tuple(n0.lerp(n1, 0.5)), tuple(n1)], [A.S * 0.050, A.S * 0.047, A.S * 0.044], sides=14), TH)
    hc = A.V(0, sh_y + 0.000, 0.895)        # cranium centre (the body's reference for the head)
    b.add(nh.ellipsoid(tuple(hc + A.V(0, -0.005, -0.030)), (A.S * 0.040, A.S * 0.045, A.S * 0.045)), TH)  # neck cap, hidden in the head
    head_bm, hmap = A.build_head(hc, n0)
    # ---------------- arms: long, fingertips just above the knee; right arm swings forward
    for sx, sw in ((-1, -1), (1, 1)):
        sh = A.V(sx * 0.092, sh_y, 0.736)
        el = sh + A.V(sx * 0.052, -0.040 * sw - 0.004, -0.200)
        wr = el + A.V(sx * 0.018, -0.075 * sw - 0.040, -0.162)
        fwd = Vector((0, -1, 0))
        b.add(nh.tube([tuple(sh), tuple(sh.lerp(el, 0.45)), tuple(el), tuple(el.lerp(wr, 0.35)), tuple(wr)],
                      [A.S * 0.040, A.S * 0.035, A.S * 0.026, A.S * 0.029, A.S * 0.018], sides=14), TH)
        b.add(nh.ellipsoid(tuple(sh.lerp(el, 0.45) + A.V(0, -0.010, 0)), (A.S * 0.034, A.S * 0.036, A.S * 0.066)), TH)  # biceps / triceps
        b.add(nh.ellipsoid(tuple(el.lerp(wr, 0.30)), (A.S * 0.029, A.S * 0.031, A.S * 0.060)), TH)                    # forearm flexors
        A.hand(b, wr, sx, fwd, TS)
    # ---------------- legs: short, knees in (valgus), left leg forward
    for sx, sw in ((-1, 1), (1, -1)):
        hp = A.V(sx * 0.076, 0.000, A.HIP)
        st = 0.13 * sw
        ank = A.V(sx * 0.050, -st, 0.048 + (0.012 if sw < 0 else 0.0))
        kn = A.two_bone(hp, ank, A.S * 0.232, A.S * 0.198, Vector((-sx * 0.25, -1, 0)))
        b.add(nh.tube([tuple(hp + A.V(0, 0, 0.02)), tuple(hp.lerp(kn, 0.45)), tuple(kn)],
                      [A.S * 0.070, A.S * 0.056, A.S * 0.038], sides=16), TH)
        b.add(nh.ellipsoid(tuple(hp.lerp(kn, 0.40) + A.V(sx * 0.008, -0.010, 0)), (A.S * 0.050, A.S * 0.056, A.S * 0.090)), TH)  # quadriceps
        b.add(nh.ellipsoid(tuple(kn + A.V(0, -0.006, 0)), (A.S * 0.036, A.S * 0.036, A.S * 0.042)), TH)  # knee
        calf = kn.lerp(ank, 0.32) + A.V(0, 0.010, 0)
        b.add(nh.tube([tuple(kn), tuple(calf), tuple(kn.lerp(ank, 0.75)), tuple(ank)],
                      [A.S * 0.039, A.S * 0.044, A.S * 0.028, A.S * 0.022], sides=12), TH)
        A.foot(b, ank, sx, math.radians(14) if sw < 0 else 0.0, TS)
    fused = b.fuse(voxel=A.VOXEL, smooth=14, smooth_factor=0.6, max_tris=A.MAX_TRIS)
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    # a little shag on the hair only
    for v in fused.verts:
        if v.co.z < 0.09 * A.S:
            continue
        a = 0.010 * max(0.0, noise.noise(Vector((v.co.x * 55, v.co.y * 55, v.co.z * 14))))
        v.co += v.normal * a
    fused.normal_update()

    def paint(bm, skin):
        cl = bm.loops.layers.color.get("Col")
        for f in bm.faces:
            for l in f.loops:
                t = l[cl]
                p = l.vert.co
                hair_w = t[0] / max(t[0] + t[1] + t[2], 1e-6)
                if t[2] > 0.4 and t[1] > 0.4:
                    c = A.NOSTRIL
                elif t[2] > 0.4:
                    c = A.LIP
                else:
                    h = nh.lerp(A.HAIR, A.HAIR_TIP, 0.5 + 0.5 * noise.noise(p * 40))
                    c = nh.lerp(skin, h, min(1.0, max(0.0, (hair_w - 0.3) / 0.4)))
                c = nh.lerp(c, nh.lerp(c, (0, 0, 0), 0.3), 0.3 * max(0.0, noise.noise(p * 25)))
                l[cl] = (c[0], c[1], c[2], 1.0)
    paint(fused, A.SKIN)
    # hair on the head gets a lighter shag (the face stays smooth)
    head_bm.normal_update()
    hcol = head_bm.loops.layers.color.get("Col")
    hair_v = set()
    for f in head_bm.faces:
        for l in f.loops:
            t = l[hcol]
            if t[0] > 0.8 and t[1] < 0.1 and t[2] < 0.1:
                hair_v.add(l.vert)
    for v in hair_v:
        a = 0.004 * max(0.0, noise.noise(Vector((v.co.x * 70, v.co.y * 70, v.co.z * 30))))
        v.co += v.normal * a
    head_bm.normal_update()
    paint(head_bm, A.FACE)
    mb = nh.MeshBuilder()
    mb.add(fused)
    mb.add(head_bm)
    for sx in (-1, 1):   # deep-set, forward-facing eyes under the brow bar
        e = hmap((sx * 0.0225, -0.0548, 0.0170))
        out = Vector((sx * 0.22, -1, 0.02)).normalized()
        nh.eye(mb, e, out, 0.0062 * A.HSC, A.FACE, iris=(0.24, 0.13, 0.06), forward=(0, -1, 0))
    obj = mb.to_object(A.NAME)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{A.NAME}: hip at {A.HIP * A.S:.3f}, height {top:.3f}, mapHip ~ {A.HIP * A.S / top:.2f}")
    return obj


A.build = build   # nh_hominin_aus.run builds with A.build at call time
A.VOXEL = 0.0085  # a coarser remesh decimated less: the trunk keeps round sections, not flat facets
A.MAX_TRIS = 6300
A.HEAD_TRIS = 4300
h.run("AustralopithecusAfricanus", stature=1.3, hair=(0.20, 0.11, 0.06), skin=(0.52, 0.38, 0.30), face=(0.46, 0.34, 0.27), brain=1.08)
