"""
Procedural pale-throated three-toed sloth (Bradypus tridactylus) for map colonies.

A small, slow tree sloth of the rainforests of northern Amazonia and the Guianas,
shown crawling on the ground the way sloths move between trees: belly low, the long
arms splayed out and reaching forward with three long hooked claws on each hand, the
shorter hind legs (also three-clawed) behind, and the small round head held up on
its neck. Set apart from the two-toed sloth by a short, blunt muzzle on a round, flat
face, a stubby tail, three claws on the forelimbs and arms clearly longer than the legs.

Shaggy coarse grey coat with paler, whitish blotches and a faint greenish algal tinge
along the back, a golden-buff face in a dark brown hood with a dark stripe running back
from each eye, a pale yellowish throat (the feature that tells this species from the
brown-throated sloth), a bare dark nose over an upturned "smiling" mouth. The male (main
model) carries the orange patch with a black central stripe between the shoulders (the
speculum); --female builds the female without it (ThreeToedSlothFemale.fbx, species.json
femaleModel).

Built with its own fine sloth recipe (build_fine, below; choloepus_didactylus.py reuses
it): the coarse shared nh_tree_sloth body plan, but finer voxels, a sculpted head (cranium,
flat facial disc, cheeks, blunt muzzle, nose pad, eyes set in sockets under a brow, mouth
line) that is kept dense when the body is decimated, coat locks that flow down the flanks
and along the limbs instead of random lumps, and slimmer, tapering arms.

Usage:
  blender --background --python tools/blender/bradypus_tridactylus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ThreeToedSloth.fbx
Faces -Y, pivot on the ground. About 1.2 units long.
"""

import math
import sys
from dataclasses import dataclass
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_megatherium as meg  # noqa: E402
import nh_tree_sloth as ts  # noqa: E402

FEMALE = "--female" in sys.argv   # the female lacks the male's orange speculum (ThreeToedSlothFemale.fbx)
NAME = "ThreeToedSlothFemale" if FEMALE else "ThreeToedSloth"

TAG_COAT, TAG_SKIN = ts.TAG_COAT, ts.TAG_SKIN


@dataclass
class FineSlothSpec(ts.TreeSlothSpec):
    """TreeSlothSpec plus the face shape used by build_fine."""
    face_flat: float = 1.0     # 1 = round flat Bradypus face disc; < 1 = narrower, longer face
    muzzle_len: float = 0.0    # extra length of the tapering muzzle in head radii (Choloepus ~0.5)
    nose_w: float = 0.25       # nose pad half-width in head radii
    eye_r: float = 0.11        # eye radius in head radii
    eye_fwd: float = 0.88      # how far forward the eyes sit (head radii in front of the cranium centre)
    eye_x: float = 0.40        # eye half-spacing in head radii
    mottle: tuple = None       # pale blotches on the back and flanks (B. tridactylus), None = none
    mottle_k: float = 0.0
    arm_r: float = 1.0         # forelimb thickness multiplier
    fine_voxel: float = 0.0055
    head_tris: float = 0.9     # how strongly the face is protected from decimation (0..1)
    eye_lid: bool = True       # a skin hood over the eye (False: a plain dark ring, as in Choloepus)
    lock_k: float = 0.8        # how strongly the locks stand out (lower = smoother, flowing coat)
    mask_tube: bool = False    # also lay the eye stripe on as a thin strip of geometry


def head_fine(b, s):
    """Round cranium, a flat facial disc, cheeks, a short blunt (or longer tapering) muzzle and
    a bare nose pad, all fused into one surface."""
    h, r = ts.head_c(s), s.head_r
    ff = s.face_flat
    b.add(meg.oriented(tuple(h), (r, r * 0.95, r * 0.88), segments=28, rings=20), TAG_COAT)        # cranium
    b.add(meg.oriented(tuple(h + Vector((0, -r * 0.50, -r * 0.08))), (r * 0.86 * ff, r * 0.50, r * 0.78 * ff),
                       segments=28, rings=20), TAG_COAT)                                            # facial disc
    for sx in (-1, 1):                                                                              # cheeks
        b.add(meg.oriented(tuple(h + Vector((sx * r * 0.40 * ff, -r * 0.68, -r * 0.36))),
                           (r * 0.36, r * 0.34, r * 0.32), segments=20, rings=14), TAG_COAT)
    ml = s.muzzle_len
    mz = h + Vector((0, -r * (0.92 + ml * 0.45), -r * 0.34))                                        # muzzle
    b.add(meg.oriented(tuple(mz), (r * (0.42 - ml * 0.12), r * (0.34 + ml * 0.40), r * (0.31 - ml * 0.06)),
                       segments=24, rings=16), TAG_COAT)
    if ml > 0:   # the bridge of the nose: a smooth taper from the forehead, not a tube stuck on
        b.add(meg.oriented(tuple(h + Vector((0, -r * (0.85 + ml * 0.35), -r * 0.12))),
                           (r * 0.34, r * (0.40 + ml * 0.4), r * 0.26), pitch=-12, segments=24, rings=16), TAG_COAT)
    nose = mz + Vector((0, -r * (0.30 + ml * 0.36), r * 0.05))
    b.add(meg.oriented(tuple(nose), (r * s.nose_w, r * 0.13, r * s.nose_w * 0.70), segments=20, rings=14),
          TAG_SKIN)                                                                                 # bare nose pad
    return nose


def fore_limb_fine(b, out, s, sx):
    """Long, slim arm splayed out and reaching forward; the fur makes the upper arm thicker than
    the forearm, which tapers to a small narrow hand with the claws hooked into the ground."""
    L, k = s.arm_len, s.arm_r
    st = ts.STRIDE["lf" if sx < 0 else "rf"]
    sh = Vector((sx * 0.12, -0.20, 0.24))
    el = Vector((sx * (0.12 + 0.24 * L), -0.25 - 0.06 * L, 0.20))
    wr = Vector((sx * (0.14 + 0.30 * L), -0.30 - 0.22 * L + st, 0.045))
    mid = (el + wr) * 0.5 + Vector((0, 0, 0.03))
    b.add(meg.smooth_tube([tuple(sh), tuple(el), tuple(mid), tuple(wr)],
                          [0.068 * k, 0.050 * k, 0.040 * k, 0.030 * k], sides=16), TAG_COAT)
    hc = wr + Vector((0, -0.03, -0.015))
    b.add(meg.oriented(tuple(hc), (0.030, 0.045, 0.022)), TAG_COAT)
    ts.claws(out, s, hc, sx, s.fore_claws, s.claw_len)


def hind_limb_fine(b, out, s, sx):
    st = ts.STRIDE["lh" if sx < 0 else "rh"]
    hip = Vector((sx * 0.11, 0.26, 0.20))
    kn = Vector((sx * 0.30, 0.30, 0.19))
    an = Vector((sx * 0.34, 0.20 + st, 0.042))
    b.add(meg.smooth_tube([tuple(hip), tuple(kn), tuple(an)], [0.072, 0.048, 0.032], sides=16), TAG_COAT)
    fc = an + Vector((0, -0.035, -0.015))
    b.add(meg.oriented(tuple(fc), (0.032, 0.048, 0.022)), TAG_COAT)
    ts.claws(out, s, fc, sx, s.hind_claws, s.claw_len * 0.8)


def flow(co, s):
    """Direction the coat hangs at co: along the limbs out to the hands and feet, down and back
    on the trunk (sloths' hair parts on the belly, but on the ground it falls to the sides)."""
    ax = abs(co.x)
    if ax > 0.17 and co.z < 0.28:
        return Vector((math.copysign(1.0, co.x), -0.4 if co.y < 0.1 else 0.2, -0.3)).normalized()
    return Vector((math.copysign(0.7, co.x) if ax > 0.01 else 0.0, 0.35, -0.6)).normalized()


def locks(co, s):
    """0..1 lock pattern: long streaks along the hair flow, finer strands across them."""
    d = flow(co, s)
    # project onto the plane across the flow so the noise is stretched along it
    along = co.dot(d)
    across = co - d * along
    u = noise.noise(across * 55.0 + d * along * 9.0)
    f = noise.noise(across * 150.0 + d * along * 22.0)
    return max(0.0, min(1.0, 0.5 + 0.75 * u + 0.3 * f))


def shaggy_fine(bm, w, s):
    bm.normal_update()
    h = ts.head_c(s)
    moves = {}
    for v in bm.verts:
        fur = 1.0 - nh.smoothstep(0.2, 0.6, w[v])
        if fur <= 0.0:
            continue
        co, n = v.co.copy(), v.normal.copy()
        rel = co - h
        dist = rel.length
        # short, smooth hair on the face, a longer ruff (the hood) round it
        face = (nh.smoothstep(-0.1, -0.6, rel.normalized().y)
                * (1.0 - nh.smoothstep(s.head_r * 1.05, s.head_r * 1.45, dist)))
        if rel.y < -s.head_r * 0.45 and abs(rel.x) < s.head_r * 0.85 and -s.head_r * 0.85 < rel.z < s.head_r * 0.5:
            face = 1.0   # the whole front of the face and muzzle: short hair
        head = 1.0 - nh.smoothstep(s.head_r * 1.2, s.head_r * 1.9, dist)
        ground = 1.0 - nh.smoothstep(0.02, 0.08, co.z)
        amt = s.hair_len * fur * (1.0 - 0.95 * face) * (1.0 - 0.45 * head) * (1.0 - 0.7 * ground)
        pat = locks(co, s)
        hang = flow(co, s)
        d = n * amt * (0.35 + s.lock_k * pat) + hang * amt * 0.45 * pat
        moves[v] = d
    for v, d in moves.items():
        v.co += d
    bmesh.ops.smooth_vert(bm, verts=list(moves.keys()), factor=0.35, use_axis_x=True, use_axis_y=True,
                          use_axis_z=True)
    for v in bm.verts:
        v.co.z = max(v.co.z, 0.0)
    bm.normal_update()


def decimate_keep(bm, max_tris, keep, keep_share):
    """meg.decimate, but the vertices near `keep` (centre, radius) decimate far less, so the
    face keeps its shape while the shaggy body is reduced."""
    mesh = bpy.data.meshes.new("_dec")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("_dec", mesh)
    bpy.context.scene.collection.objects.link(obj)
    c, rad = keep
    vg = obj.vertex_groups.new(name="dec")
    for v in mesh.vertices:   # 1 = decimate fully, less toward the face (protected by keep_share)
        k = nh.smoothstep(rad * 0.7, rad, (v.co - c).length)
        vg.add([v.index], 1.0 - (1.0 - k) * keep_share, "REPLACE")
    n = sum(len(p.vertices) - 2 for p in mesh.polygons)
    mod = obj.modifiers.new("dec", "DECIMATE")
    mod.ratio = min(1.0, max_tris / max(n, 1))
    mod.vertex_group = "dec"
    mod.vertex_group_factor = 1.0
    dg = bpy.context.evaluated_depsgraph_get()
    out = bmesh.new()
    out.from_mesh(obj.evaluated_get(dg).to_mesh())
    obj.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    if sum(len(f.verts) - 2 for f in out.faces) > max_tris * 1.15:   # the group did not hold: plain pass
        return meg.decimate(out, int(max_tris))
    return out


def paint_fine(bm, s):
    """ts.paint plus pale mottling on the back and flanks and a cleaner face."""
    ts.paint(bm, s)
    if s.mottle is None:
        return
    col = bm.loops.layers.color["Col"]
    w = meg.skin_weight(bm)
    h = ts.head_c(s)
    for f in bm.faces:
        for l in f.loops:
            co = l.vert.co
            if (co - h).length < s.head_r * 1.7 or w[l.vert] > 0.4:
                continue
            m = noise.noise(Vector((co.x * 7.0, co.y * 5.0, co.z * 6.0)) + Vector((3.1, 0.7, 1.9)))
            k = s.mottle_k * nh.smoothstep(0.05, 0.35, m) * (0.6 + 0.4 * locks(co, s))
            c = l[col]
            l[col] = (*nh.lerp(c[:3], s.mottle, k), c[3])


def face_details(mb, tree, s, nose):
    """Eyes set in sockets under a soft brow, the dark stripe back from each eye, nostrils and the
    upturned mouth line."""
    h, r = ts.head_c(s), s.head_r
    for sx in (-1, 1):
        q = h + Vector((sx * r * s.eye_x, -r * s.eye_fwd, r * 0.10))
        hit, n, _i, _d = tree.find_nearest(q)
        n = (n + Vector((0, -0.6, 0.1))).normalized()   # the eyes look forward-out
        dark = s.mask or nh.lerp(s.face, (0, 0, 0), 0.55)
        nh.eye(mb, hit - n * s.head_r * s.eye_r * 0.35, n, r * s.eye_r, dark, iris=(0.10, 0.06, 0.03),
               forward=(0, -1, 0), socket=dark, lid=s.eye_lid)
        if s.mask is not None and s.mask_tube:
            pts = []
            for k in range(7):
                u = k / 6
                p = h + Vector((sx * r * (s.eye_x + 0.55 * u), -r * (s.eye_fwd - 0.95 * u), r * (0.10 + 0.16 * u)))
                hit, n2, _i, _d = tree.find_nearest(p)
                pts.append(hit + n2 * 0.0012)
            mw = s.mask_w * r
            mb.add(nh.tube(pts, [mw * 0.20, mw * 0.24, mw * 0.24, mw * 0.22, mw * 0.18, mw * 0.12, 0.0], sides=6,
                           scale_xy=(1.0, 0.25)), s.mask)
        # nostril
        hit, n3, _i, _d = tree.find_nearest(nose + Vector((sx * r * s.nose_w * 0.45, -r * 0.2, 0)))
        mb.add(nh.ellipsoid(tuple(hit - n3 * 0.001), (r * 0.06, r * 0.04, r * 0.05), subdivisions=2),
               (0.01, 0.01, 0.01))
    # mouth: from under the nose, curving back and up at the corners (the sloth "smile")
    pts = []
    for k in range(-4, 5):
        u = k / 4
        p = nose + Vector((u * r * 0.42, r * (0.10 + 0.30 * u * u), -r * (0.24 - 0.10 * u * u)))
        hit, n4, _i, _d = tree.find_nearest(p)
        pts.append(hit + n4 * 0.0008)
    mb.add(nh.tube(pts, [r * 0.018] * len(pts), sides=5), (0.05, 0.04, 0.035))


def build_fine(spec):
    s = spec
    b = nh.MeshBuilder()
    cl = []
    ts.body(b, s)
    nose = head_fine(b, s)
    for sx in (-1, 1):
        fore_limb_fine(b, cl, s, sx)
        hind_limb_fine(b, cl, s, sx)
    fused = b.fuse(voxel=s.fine_voxel, smooth=5, smooth_factor=0.5)
    w = meg.skin_weight(fused)
    shaggy_fine(fused, w, s)
    h = ts.head_c(s)
    fused = decimate_keep(fused, s.max_tris, (h + Vector((0, -s.head_r * 0.4, 0)), s.head_r * 1.5), s.head_tris)
    paint_fine(fused, s)
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused)
    face_details(mb, tree, s, nose)
    for bm_, base in cl:
        def fn(co, n, b0=Vector(base), L=s.claw_len):
            return nh.lerp(s.claw, s.claw_tip, nh.smoothstep(0.1 * L, 0.9 * L, (co - b0).length))
        mb.add(bm_, fn)
    obj = mb.to_object(s.name, roughness=0.9)
    nh.ground_to_zero(obj)
    return obj


SPEC = FineSlothSpec(
    name=NAME,
    voxel=0.009, max_tris=8500,
    head_r=0.09, snout_len=0.012, snout_r=0.040, neck_len=0.12, arm_len=1.12,
    fore_claws=3, hind_claws=3, claw_len=0.11, tail=0.06, hair_len=0.026,
    coat=(0.40, 0.39, 0.35), coat_tip=(0.62, 0.60, 0.54), underfur=(0.17, 0.16, 0.14),
    algae=(0.42, 0.47, 0.32), algae_k=0.30, limbs=(0.33, 0.31, 0.27),
    face=(0.70, 0.56, 0.30), mask=(0.10, 0.07, 0.05), throat=(0.80, 0.70, 0.42),
    mask_w=0.38, hood=(0.17, 0.13, 0.09),   # golden-buff face in a dark brown hood, narrow eye stripes
    speculum=None if FEMALE else (0.85, 0.45, 0.08),
    face_flat=1.0, muzzle_len=0.0, nose_w=0.24, eye_r=0.115, eye_fwd=0.86, eye_x=0.40,
    mottle=(0.72, 0.70, 0.64), mottle_k=0.55,
)


def build():
    return build_fine(SPEC)


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.36, 0.44, 0.26),
           views=((35, 20), (-90, 6), (0, 12), (20, 60)))
