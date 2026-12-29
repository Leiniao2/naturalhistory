"""
Procedural Megatherium tarijense (Pleistocene ground sloth of Tarija, Bolivia) for
map colonies.

A smaller relative of M. americanum (subgenus Pseudomegatherium), described from the
Pleistocene deposits of the Tarija valley in southern Bolivia. Known from several
fairly complete skeletons (Field Museum; Museo Nacional de Paleontologia, Tarija);
Pujos & Salas (2004) and Brandoni et al. separate it from M. americanum mainly by its
much smaller size, shorter and less robust premaxillae, a shallower mandibular body,
a smaller deltopectoral crest of the humerus, a less twisted femur and a shorter,
stockier calcaneum. Model-iterate dossier: tools/dossiers/animals/megatherium_tarijense.md.

Like megatherium_americanum.py this uses the helpers of the shared recipe
(nh_megatherium.py) but builds its own trunk, head, hind legs and hands here:

- head carried at shoulder level on a thick neck, narrow skull, SHORT snout and a
  shallower lower jaw than M. americanum (only a modest ventral flange);
- pear-shaped trunk: narrow chest, barrel, broad pelvis (flaring ilia) as the highest,
  widest point, a little slimmer than M. americanum;
- hind legs one continuous massive column (no stacked thigh/knee/calf balls), long foot
  on its outer edge with a short stocky heel and the big curled claw of digit III;
- forelimbs a little longer and slimmer; the hand stands on its outer edge, a flattened
  paddle with knuckles and three claws folded inward (not a round fist);
- thick conical tail; dense fine coat, a cooler greyer brown (hair inferred).

Usage:
  blender --background --python tools/blender/megatherium_tarijense.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MegatheriumTarijense.fbx
Faces -Y, pivot on the ground. About 2 units long.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_megatherium as meg  # noqa: E402
import bmesh  # noqa: E402
import math  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

oriented, smooth_tube, claw = meg.oriented, meg.smooth_tube, meg.claw
TAG_COAT, TAG_SKIN = meg.TAG_COAT, meg.TAG_SKIN
STRIDE = meg.STRIDE

SPEC = meg.MegatheriumSpec(
    name="MegatheriumTarijense",
    voxel=0.011, max_tris=17800,
    bulk=0.92, hip_w=1.02, fore_len=1.04, hind_thick=0.96,
    head_k=0.92, snout_len=0.95, tail_k=0.95, hair_len=0.85, claw_k=0.95,
    coat=(0.37, 0.29, 0.20), coat_tip=(0.58, 0.49, 0.36), underfur=(0.20, 0.15, 0.11),
    face=(0.27, 0.22, 0.17), claw=(0.40, 0.35, 0.29), claw_tip=(0.14, 0.12, 0.10),
)

HEAD = Vector((0, -0.85, 0.75))
FINE_VOXEL = 0.0065  # fine enough for the face; head_decimate keeps it there


def head_c(s):
    return HEAD.copy()


def strand(co):
    """Fine hanging hair locks: narrow across, long downward (no coarse lumps)."""
    u = noise.noise(Vector((co.x * 180.0, co.y * 180.0, co.z * 5.0)))
    f = noise.noise(Vector((co.x * 420.0, co.y * 420.0, co.z * 14.0)))
    return max(0.0, min(1.0, 0.5 + 0.45 * u + 0.3 * f))


# the shared sculpt/paint/detail helpers look these up at call time
meg.head_c = head_c
meg.strand = strand


# trunk cross-sections (y, half-width, half-depth, centre z), chest to rump: narrow deep chest,
# barrel, and the pelvis (ilia ~1.9x the rear rib cage) as the widest and highest part
TRUNK = [(-0.52, 0.15, 0.17, 0.69), (-0.42, 0.19, 0.22, 0.67), (-0.28, 0.225, 0.26, 0.65),
         (-0.12, 0.26, 0.275, 0.645), (0.04, 0.295, 0.285, 0.66), (0.18, 0.335, 0.29, 0.685),
         (0.31, 0.345, 0.28, 0.70), (0.43, 0.30, 0.245, 0.685), (0.53, 0.22, 0.195, 0.655)]


def torso(b, s):
    """The trunk as a dense run of overlapping ellipsoids through TRUNK: one smooth loft
    instead of separate chest/barrel/pelvis/flank balls (which read as segments)."""
    k, w = s.bulk, s.hip_w
    for y, hw, hd, z in meg.catmull([tuple(r) for r in TRUNK], 4):
        hipk = w if y > 0.05 else 1.0 + (w - 1.0) * max(0.0, (y + 0.15) / 0.2)
        b.add(oriented((0, y, z), (hw * k * hipk, 0.07, hd * k), segments=28, rings=16), TAG_COAT)
    b.add(oriented((0, -0.02, 0.45), (0.19 * k, 0.33, 0.09)), TAG_COAT)                     # belly fringe
    hh = head_c(s)
    b.add(oriented((0, hh.y + 0.10, hh.z + 0.005), (0.08, 0.07, 0.088), segments=24, rings=16), TAG_COAT)  # nape
    h = head_c(s)
    b.add(smooth_tube([(0, -0.48, 0.70), (0, -0.62, 0.73), (0, h.y + 0.05, h.z + 0.01)],
                      [0.15 * k, 0.12, 0.094 * s.head_k], sides=18), TAG_COAT)                # thick neck


def head(b, s):
    """Megatherium face (skull + Heureka/Copenhagen life models): a long, fairly low skull with a
    rounded forehead; small eyes set mid-way along the head above the deep zygomatic cheek
    (the descending process of the arch makes a cheek flange under the eye); a tapering muzzle
    ending in a broad, soft nose pad with a prehensile upper lip that overhangs the lower; a
    lower jaw with a ventral bulge under the tooth row (shallower than in M. americanum); small
    rounded ears low behind the eyes."""
    h, hk, sl = head_c(s), s.head_k, s.snout_len

    def p(x, y, z):
        return h + Vector((x, y * (sl if y < -0.06 else 1.0), z)) * hk

    def r3(a, b_, c):
        return (a * hk, b_ * hk, c * hk)

    b.add(oriented(p(0, 0.015, 0.022), r3(0.060, 0.095, 0.060), pitch=-5), TAG_COAT)        # cranium
    b.add(oriented(p(0, -0.045, 0.036), r3(0.050, 0.055, 0.040), pitch=-12), TAG_COAT)      # forehead
    b.add(smooth_tube([p(0, -0.06, 0.018), p(0, -0.125, 0.004), p(0, -0.178, -0.010)],
                      [0.046 * hk, 0.037 * hk, 0.031 * hk], sides=18, scale_xy=(0.86, 1.0)), TAG_COAT)  # muzzle
    b.add(oriented(p(0, -0.186, -0.008), r3(0.027, 0.026, 0.026), pitch=-20), TAG_SKIN)                # nose pad
    b.add(oriented(p(0, -0.186, -0.038), r3(0.030, 0.026, 0.017), pitch=10), TAG_SKIN)      # prehensile upper lip
    # lower jaw: body under the tooth row with a modest ventral bulge, spout-like symphysis
    b.add(smooth_tube([p(0, 0.03, -0.040), p(0, -0.06, -0.062), p(0, -0.15, -0.058)],
                      [0.046 * hk, 0.040 * hk, 0.022 * hk], sides=18, scale_xy=(0.92, 1.0)), TAG_COAT)
    b.add(oriented(p(0, -0.055, -0.090), r3(0.033, 0.055, 0.028), pitch=6), TAG_COAT)       # jaw bulge
    b.add(oriented(p(0, -0.165, -0.060), r3(0.020, 0.026, 0.013)), TAG_SKIN)                # lower lip
    b.add(smooth_tube([p(0, 0.10, -0.05), p(0, 0.05, -0.075), p(0, -0.02, -0.088)],
                      [0.05 * hk, 0.045 * hk, 0.035 * hk], sides=16), TAG_COAT)             # throat
    for sx in (-1, 1):
        # zygomatic cheek: the arch and its descending process make one deep cheek under the eye
        b.add(oriented(p(sx * 0.045, -0.050, -0.018), r3(0.030, 0.072, 0.046), pitch=-10), TAG_COAT)
        b.add(oriented(p(sx * 0.022, -0.130, -0.032), r3(0.020, 0.050, 0.021)), TAG_COAT)    # upper-lip flews
        b.add(oriented(p(sx * 0.060, 0.050, 0.052), r3(0.010, 0.019, 0.025), yaw=sx * -25, roll=sx * 15),
              TAG_COAT)                                                                      # small rounded ear


def fore_limb(b, out, s, sx):
    """Long arm; the hand is a flattened paddle standing on its outer edge, claws folded in."""
    L = s.fore_len
    st = STRIDE["lf" if sx < 0 else "rf"]
    x = sx * 0.19 * s.bulk
    sh = Vector((x, -0.42, 0.66))
    el = Vector((x * 1.2, -0.38, 0.62 - 0.27 * L))
    wr = Vector((x * 1.2, -0.47 + st, 0.11))
    b.add(smooth_tube([tuple(sh), tuple(el)], [0.10, 0.08], sides=16), TAG_COAT)            # upper arm
    # rounded shoulder cap: the arm tube's end would otherwise stand out as a flat-topped post
    b.add(oriented((x * 0.92, -0.43, 0.68), (0.11, 0.13, 0.12)), TAG_COAT)
    b.add(oriented((x * 1.05, -0.40, 0.52), (0.09, 0.11, 0.16), roll=sx * 12), TAG_COAT)   # deltoid/triceps
    b.add(smooth_tube([tuple(el), tuple((el + wr) * 0.5 + Vector((0, -0.01, 0))), tuple(wr)],
                      [0.075, 0.064, 0.05], sides=16, scale_xy=(0.8, 1.0)), TAG_COAT)        # forearm
    b.add(oriented((x * 1.2, -0.40 + st * 0.4, 0.30), (0.06, 0.07, 0.10)), TAG_COAT)       # forearm muscles
    # hand: narrow across (it stands on edge), long fore-aft, tall; outer edge on the ground
    hc = Vector((wr.x + sx * 0.012, wr.y - 0.035, 0.062))
    b.add(smooth_tube([tuple(wr + Vector((0, 0, 0.03))), tuple(wr), tuple(hc + Vector((0, 0.02, 0.0)))],
                      [0.05, 0.05, 0.045], sides=14, scale_xy=(0.8, 1.0)), TAG_COAT)       # wrist into hand
    b.add(oriented(tuple(hc), (0.04, 0.085, 0.062), roll=sx * -10, pitch=-8), TAG_COAT)
    b.add(oriented((hc.x + sx * 0.012, hc.y + 0.01, 0.018), (0.024, 0.085, 0.018)), TAG_SKIN)  # outer pad
    # knuckles of digits II-IV curled under the inner side, then the claws
    ck = s.claw_k
    for i, (dy, ln, r) in enumerate(((-0.07, 0.15, 0.021), (-0.035, 0.18, 0.024), (0.0, 0.13, 0.019))):
        kn = Vector((hc.x - sx * 0.03, hc.y + dy - 0.02, 0.085 - i * 0.006))
        b.add(oriented(tuple(kn), (0.026, 0.03, 0.028)), TAG_COAT)
        base = kn + Vector((-sx * 0.01, -0.012, -0.004))
        out.append((claw(base, (-sx * 0.25, -0.75, -0.6), ln * ck, r * ck, 150, (-1.0, 0.0, 0.0)), s))  # hooked back under the palm


def hind_limb(b, out, s, sx):
    """Short, massive column growing out of the flank; long foot on its outer edge."""
    t = s.hind_thick
    st = STRIDE["lh" if sx < 0 else "rh"]
    x = sx * 0.29 * s.bulk * s.hip_w
    hip = Vector((x * 0.72, 0.26, 0.68))  # inside the pelvis contour (thighs were side slabs from the front)
    knee = Vector((x * 0.95, 0.22 + st * 0.3, 0.36))
    ank = Vector((x * 0.98, 0.30 + st, 0.11))
    b.add(smooth_tube([tuple(hip), tuple(knee), tuple(ank)], [0.165 * t, 0.13 * t, 0.09 * t],
                      steps=6, sides=18, scale_xy=(0.92, 1.0)), TAG_COAT)
    b.add(oriented((x * 0.80, 0.27, 0.54), (0.125 * t, 0.19, 0.20 * t), pitch=-8), TAG_COAT)  # thigh mass
    # long foot on its outer edge; the heel (calcaneus) is short and stocky in this species
    fc = Vector((x * 1.0 + sx * 0.01, 0.22 + st, 0.05))
    b.add(oriented(tuple(fc), (0.07 * t, 0.16, 0.055), roll=sx * -14), TAG_COAT)
    b.add(oriented((fc.x, fc.y + 0.13, 0.07), (0.06 * t, 0.055, 0.065)), TAG_COAT)         # heel
    b.add(oriented((fc.x + sx * 0.03, fc.y + 0.02, 0.02), (0.035, 0.16, 0.02)), TAG_SKIN)  # outer sole
    ck = s.claw_k
    base = Vector((fc.x - sx * 0.03, fc.y - 0.12, 0.055))
    out.append((claw(base, (-sx * 0.35, -0.75, -0.3), 0.18 * ck, 0.025 * ck, 130, (0.0, 0.0, -sx * 1.0)), s))
    base = Vector((fc.x - sx * 0.005, fc.y - 0.14, 0.05))
    out.append((claw(base, (-sx * 0.1, -0.9, -0.3), 0.07 * ck, 0.012 * ck, 90, (sx * 1.0, 0.0, 0.0)), s))


def _hp(s, x, y, z):
    h, hk, sl = head_c(s), s.head_k, s.snout_len
    return h + Vector((x, y * (sl if y < -0.06 else 1.0), z)) * hk


def head_decimate(bm, max_tris, s, keep=0.22):
    """Decimates to about max_tris but spends the triangles on the head: vertices within `keep`
    of the face are weighted so the collapse leaves them nearly alone."""
    import bpy
    mesh = bpy.data.meshes.new("_dec")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("_dec", mesh)
    bpy.context.scene.collection.objects.link(obj)
    vg = obj.vertex_groups.new(name="face")
    c = _hp(s, 0, -0.06, 0)
    for v in mesh.vertices:
        w = 1.0 - nh.smoothstep(keep * 0.7, keep, (v.co - c).length)
        if w > 0:
            vg.add([v.index], w, "REPLACE")
    n = sum(len(p.vertices) - 2 for p in mesh.polygons)
    mod = obj.modifiers.new("dec", "DECIMATE")
    mod.vertex_group = "face"
    mod.vertex_group_factor = 1.0
    mod.invert_vertex_group = True  # the group marks what to keep
    ratio = min(1.0, max_tris / max(n, 1))
    dg = bpy.context.evaluated_depsgraph_get()
    for _ in range(6):  # the protected face makes the ratio overshoot: refine it
        mod.ratio = max(0.001, min(1.0, ratio))
        dg.update()
        got = sum(len(p.vertices) - 2 for p in obj.evaluated_get(dg).data.polygons)
        if abs(got - max_tris) < max_tris * 0.03:
            break
        ratio *= max_tris / max(got, 1)
    out = bmesh.new()
    out.from_mesh(obj.evaluated_get(dg).to_mesh())
    obj.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    return out


def paint(bm, s):
    """Even grey-brown coat with pale tips on top, darker belly, lower legs and face, and only
    fine vertical streaks (the shared paint's coarse mottling read as blotches)."""
    col = bm.loops.layers.color["Col"]
    w = meg.skin_weight(bm)
    h = head_c(s)
    vc = {}
    for v in bm.verts:
        co, n = v.co, v.normal
        st = noise.noise(Vector((co.x * 240.0, co.y * 240.0, co.z * 8.0)))
        c = nh.lerp(s.coat, s.coat_tip, max(0.0, 0.35 * st + 0.25) * (0.5 + 0.5 * max(0.0, n.z)))
        c = nh.lerp(c, s.underfur, max(0.0, -0.35 * st))
        c = nh.lerp(c, s.underfur, 0.45 * nh.smoothstep(-0.1, -0.8, n.z))
        c = nh.lerp(c, s.underfur, 0.5 * (1.0 - nh.smoothstep(0.06, 0.30, co.z)))
        c = nh.lerp(c, s.face, 0.6 * (1.0 - nh.smoothstep(0.12, 0.22, (co - h).length)))
        c = nh.lerp(c, s.coat_tip, 0.08 * noise.noise(co * 3.0))
        c = nh.lerp(c, s.skin, nh.smoothstep(0.35, 0.65, w[v]))
        vc[v] = c
    for f in bm.faces:
        for l in f.loops:
            c = vc[l.vert]
            l[col] = (c[0], c[1], c[2], 1.0)


def paint_face(bm, s):
    """Darker mouth line along the gape and a darker rim round the nose pad and lips."""
    col = bm.loops.layers.color["Col"]
    h, hk, sl = head_c(s), s.head_k, s.snout_len
    for f in bm.faces:
        for l in f.loops:
            co = l.vert.co
            ly = (co.y - h.y) / hk
            ly = ly / sl if ly < -0.06 else ly
            lz = (co.z - h.z) / hk
            if ly > -0.03 or ly < -0.25:
                continue
            gz = -0.047 + 0.006 * nh.smoothstep(-0.08, -0.18, ly)   # the gape rises a little to the lips
            k = 1.0 - nh.smoothstep(0.003, 0.010, abs(lz - gz))
            k *= nh.smoothstep(-0.03, -0.075, ly)                      # fades out at the mouth corner
            if k > 0:
                c = l[col]
                l[col] = (c[0] * (1 - 0.75 * k), c[1] * (1 - 0.75 * k), c[2] * (1 - 0.75 * k), c[3])


def face_details(tree, mb, s):
    """Eyes sunk under a brow above the cheek, and comma-shaped nostrils on the nose pad."""
    hk = s.head_k

    def snap(p):
        hit, normal, _i, _d = tree.find_nearest(Vector(p))
        return hit, normal

    for sx in (-1, 1):
        hit, n = snap(_hp(s, sx * 0.07, -0.078, 0.030))
        nh.eye(mb, hit - n * 0.002, n, 0.0105 * hk, s.face, iris=(0.22, 0.13, 0.06), lid=False,
               forward=(sx * 0.25, -1, 0.0))
        # oval nostril on the upper front of the nose pad, slanting down and out (a comma)
        hit, n = snap(_hp(s, sx * 0.014, -0.200, 0.022))
        rot = Matrix.Rotation(sx * math.radians(-35), 3, "Y") @ Matrix.Rotation(math.radians(-60), 3, "X")
        mb.add(nh.ellipsoid(hit - n * 0.0025, (0.0035 * hk, 0.0035 * hk, 0.0085 * hk), subdivisions=2, rotation=rot),
               (0.03, 0.025, 0.02))


def build():
    s = SPEC
    b = nh.MeshBuilder()
    claws = []
    torso(b, s)
    head(b, s)
    for sx in (-1, 1):
        fore_limb(b, claws, s, sx)
        hind_limb(b, claws, s, sx)
    meg.tail(b, s)
    fused = b.fuse(voxel=FINE_VOXEL, smooth=22, smooth_factor=0.5)
    w = meg.skin_weight(fused)
    meg.shaggy(fused, w, s)
    fused = head_decimate(fused, s.max_tris, s)
    paint(fused, s)
    paint_face(fused, s)
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused)
    face_details(tree, mb, s)
    for bm, _s in claws:
        bm.verts.ensure_lookup_table()
        base = bm.verts[0].co.copy()
        mb.add(bm, meg.paint_claw(bm, s, base), alpha=nh.HORN_ALPHA)
    obj = mb.to_object(s.name, roughness=0.85)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "MegatheriumTarijense", ground=(0.50, 0.48, 0.34),
           views=((35, 20), (-90, 6), (0, 8), (20, 60)))
