"""
Procedural Machairodus aphanistus (Late Miocene Eurasia, best known from the
Cerro de los Batallones pits near Madrid; a lion-sized early machairodontine)
for map colonies.

A long-legged, lion-like build caught mid-stride: a longer, more level back than
Smilodon, slimmer limbs on long feet, a moderately thick neck and a long tail
hanging in a loose curve with the tip lifted. The head has a somewhat longer
muzzle than Smilodon's and shorter, flatter, blade-like upper sabres that reach
only to about the level of the chin. Built with nh_sabretooth.py.
Coat: plain, muted sandy tawny with a darker back line, pale belly, throat and
muzzle and a slightly darker tail tip (the real coat is unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/machairodus_aphanistus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MachairodusAphanistus.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sabretooth as st  # noqa: E402

SPEC = st.Spec(
    name="MachairodusAphanistus",
    withers=0.96, croup=0.90, length=1.12, girth=0.95,
    fore=1.02, hind=1.0, paw=0.9, neck=0.76, head=0.86, head_z=-0.05, muzzle=0.04,
    sabre=0.165, sabre_depth=0.034, sabre_flat=0.28,
    tail=((0, 0.0, 0.0), (0, 0.16, -0.04), (0.02, 0.32, -0.18), (0.05, 0.42, -0.36), (0.09, 0.47, -0.52),
          (0.13, 0.46, -0.62)),
    tail_r=(0.055, 0.045, 0.038, 0.034, 0.031, 0.029), max_tris=18300,
    coat=(0.70, 0.56, 0.38), coat_dark=(0.55, 0.42, 0.27), pale=(0.88, 0.82, 0.69),
    spot=(0.30, 0.21, 0.12), spots=0.75, tail_tip=0.45,
)

# Machairodus had a proportionally longer neck than a tiger (Anton; Salesa et al. 2005 skeletal): the
# head sits a neck-length ahead of the withers instead of tucked against the chest. Species-only
# override of the shared layout (same pattern as anisodon_grande.py).
NECK_FWD = 0.13


_BaseLayout = st.Layout


class Layout(_BaseLayout):
    @property
    def head_origin(self):
        return _BaseLayout.head_origin.fget(self) + st.Vector((0, -NECK_FWD, 0))


st.Layout = Layout

_base_spots = st.spots


def _rosette_stripes(p, freq, size):
    """Anton's restoration: larger dark blotches drawn out into short broken vertical stripes on the
    flanks (cells stretched along z), instead of the builder's small round spots."""
    q = st.Vector((p.x * 1.0, p.y * 1.0, p.z * 0.5))
    return _base_spots(q, 12.0, 0.36)


st.spots = _rosette_stripes


# ---------------------------------------------------------------- face (head-only rework)
# Face after Anton's Machairodus pair (head-on) and dimorphism plate (profile), the Batallones-1 skulls
# (long, low cranium, straight nasal line, tall muzzle) and lion/tiger photos for the soft parts:
# a straight forehead running in one slope to a broad nose leather at the front of a long, tall muzzle;
# almond eyes facing forward, set under a brow ridge above the zygomatic arch; deep whisker pads with
# the upper lip hanging over the sabre roots; a closed lower jaw ending in a small chin flange; rounded,
# upright ears on the back corners of the skull. The head is remeshed finer than the body.

FACE_VOXEL = 0.0065   # fine remesh; the head keeps it, the body is decimated harder
FACE_KEEP = 0.30      # share of the fine remesh kept on the head
FACE_C = (0.0, -0.09, -0.03)   # head-local centre of the protected (fine) region
FACE_R = (0.27, 0.36)          # full weight inside, none outside (head units)
SABRE_RAISE = -0.025           # sabre root raised into the lip: the tips just clear the chin (Anton: sheathed)
NOSE_LEATHER = (0.42, 0.29, 0.26)   # pinkish-brown (Anton)


def _head(b, L):
    s, h, m = L.s, L.h, L.s.muzzle
    c = s.coat
    nh = st.nh
    k = s.head
    b.add(nh.ellipsoid(h(0, 0.03, 0.01), (0.122, 0.15, 0.11), subdivisions=4), c)          # long low cranium
    b.add(nh.ellipsoid(h(0, 0.10, 0.02), (0.10, 0.10, 0.105)), c)                          # occiput into the neck
    b.add(nh.ellipsoid(h(0, -0.04, 0.078), (0.09, 0.085, 0.068)), c)                       # tall forehead
    # straight forehead-to-nose bridge sloping down ~27 deg to the nose leather (one slope, no dome)
    b.add(nh.tube([h(0, -0.06, 0.07), h(0, -0.17, 0.025), h(0, -0.27 - m, -0.02)], [0.08, 0.058, 0.042],
                  sides=16, scale_xy=(1.2, 0.85)), c)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(sx * 0.066, -0.10, 0.058), (0.046, 0.034, 0.02),
                           rotation=Matrix.Rotation(sx * 0.28, 3, "Y")), c)                  # brow over the eye
        b.add(nh.ellipsoid(h(sx * 0.09, -0.04, -0.045), (0.056, 0.09, 0.046)), c)             # zygomatic cheek
        b.add(nh.ellipsoid(h(sx * 0.04, -0.24 - m * 0.6, -0.088), (0.044, 0.05, 0.052)), c)  # whisker pad
        b.add(nh.ellipsoid(h(sx * 0.058, -0.17 - m * 0.4, -0.112), (0.036, 0.075, 0.046)), c)  # upper lip flange
    b.add(nh.ellipsoid(h(0, -0.17 - m * 0.4, -0.05), (0.072, 0.11, 0.068)), c)              # tall muzzle body
    b.add(nh.tube([h(0, -0.02, -0.10), h(0, -0.20 - m, -0.148)], [0.062, 0.036], sides=14), c)  # lower jaw
    b.add(nh.ellipsoid(h(0, -0.20 - m, -0.165), (0.036, 0.03, 0.034)), c)                    # small chin flange
    b.add(nh.ellipsoid(h(0, -0.215 - m, -0.135), (0.042, 0.03, 0.03)), c)                    # closed lower lip under the pads
    for sx in (-1, 1):
        rot = Matrix.Rotation(sx * -0.45, 3, "Z") @ Matrix.Rotation(sx * -0.25, 3, "Y")
        b.add(nh.ellipsoid(h(sx * 0.092, 0.05, 0.14), (0.062 * k, 0.024 * k, 0.072 * k), rotation=rot,
                           deform=lambda v: 1.0 - 0.12 * max(0.0, v.z)), c)                  # rounded upright ear


st.head = _head


def _eye_spot(L, sx):
    return L.h(sx * 0.058, -0.03, 0.032)


def _find_eyes(L, surf):
    """Eyes facing forward, just under the brow."""
    eyes, normals = [], []
    for sx in (-1, 1):
        p, n = surf.hit(_eye_spot(L, sx), (sx * 0.22, -1, 0))
        eyes.append(p)
        normals.append(n)
    return eyes, normals


st.find_eyes = _find_eyes


def _details(mb, L, surf, eyes, normals):
    """Eyes set into the head (almond, not beads), whiskers from the pads, sabres sheathed by the lip,
    broad triangular nose leather at the front of the muzzle, claws."""
    s, h, m = L.s, L.h, L.s.muzzle
    k = s.head
    nh = st.nh
    for i, sx in enumerate((-1, 1)):
        e = eyes[i]
        look = (normals[i] * 0.5 + Vector((sx * 0.25, -1, 0.05))).normalized()
        ec = e - look * 0.02 * k                      # eyeball sunk under the lids: almond, not a bead
        mb.add(nh.ellipsoid(tuple(ec), (0.03 * k, 0.03 * k, 0.017 * k), subdivisions=3), st.EYE)
        mb.add(nh.ellipsoid(tuple(ec + look * 0.027 * k), (0.008 * k, 0.003 * k, 0.010 * k), subdivisions=2,
                            rotation=look.to_track_quat("-Y", "Z").to_matrix()), st.PUPIL)
        for j in range(4):
            a = math.radians(-16 + j * 10)
            start, n = surf.hit(h(sx * 0.065, -0.13 - m, -0.095 + j * 0.011), (0, -1, 0))
            end = start + Vector((sx * math.cos(a) * 0.17, 0.06, math.sin(a) * 0.05)) * k
            mb.add(nh.tube([tuple(start - n * 0.004), tuple(end)], [0.0025, 0.0], sides=3), st.WHISKER)
        st.sabre(mb, L, sx, s.sabre, s.sabre_depth, s.sabre_flat, inset=SABRE_RAISE)
    o = Vector(h(0, -0.55, 0.0))
    p, n = surf.hit(o, Vector(h(0, -0.27 - m, -0.04)) - o)
    mb.add(nh.ellipsoid(tuple(p + n * -0.007), (0.04 * k, 0.018 * k, 0.025 * k), subdivisions=3,
                        deform=lambda v: 1.0 - 0.5 * max(0.0, -v.z) * (abs(v.x) + 0.3)), NOSE_LEATHER)
    claw = nh.contrast(st.CLAW, s.coat)
    for tip, d in s._claws:
        base = tip - d * 0.01
        mb.add(nh.tube([base, tip + d * 0.012 + Vector((0, 0, -0.016))], [0.007, 0.0], sides=6), claw,
               alpha=nh.HORN_ALPHA)


st.details = _details


class _Painter(st.Painter):
    """Builder paint with the face markings redone for the new head: a thin dark lip seam (not a
    band that reads as an open mouth), dark-rimmed eyes with a pale patch below, a white chin and
    whisker-pad fronts, a darker nose bridge with small forehead spots (Anton), dark ear backs."""

    def __call__(self, co, n):
        s, p = self.s, co
        q = (p - self.ho) / self.hs
        m = s.muzzle
        if not (q.y < 0.16 and q.z > -0.25 and abs(q.x) < 0.25):
            return super().__call__(co, n)
        td, _tt = self.tail_param(p)
        if td < max(s.tail_r) * 1.4:
            return super().__call__(co, n)
        nh = st.nh
        c = nh.lerp(nh.lerp(s.pale, s.coat, 0.55), s.coat, nh.smoothstep(-0.3, 0.3, n.z))
        c = nh.lerp(c, s.coat_dark, 0.14 * max(0.0, st.noise.noise(p * 6.0)))
        # pale: front of the whisker pads, chin and throat; the bridge stays tawny
        pads = nh.smoothstep(-0.20 - m, -0.25 - m, q.y) * nh.smoothstep(-0.045, -0.075, q.z)
        chin = nh.smoothstep(-0.12, -0.15, q.z) * nh.smoothstep(-0.06, -0.14, q.y)
        c = nh.lerp(c, s.pale, max(pads, chin) * 0.85)
        # darker bridge line and a few small forehead spots
        if abs(q.x) < 0.05 and q.z > -0.03 and n.z > 0.2:
            c = nh.lerp(c, s.coat_dark, 0.35 * (1 - abs(q.x) / 0.05) * nh.smoothstep(-0.30, -0.15, q.y))
        if q.z > 0.04 and q.y > -0.10 and n.z > 0.3:
            c = nh.lerp(c, s.spot, 0.55 * st.spots(p, 34.0, 0.22))
        # thin dark lip seam along the bottom edge of the upper lip
        seam = -0.142 + 0.10 * max(0.0, q.y + 0.14)
        if q.y < -0.10 and abs(q.z - seam) < 0.008 and n.z < 0.5:
            c = nh.lerp(c, st.LIP, 0.85)
        # dark eyeliner ring and a pale patch under each eye
        for e in self.eyes:
            d = (p - e) / self.hs
            r = Vector((d.x, d.y, d.z * 1.5)).length
            if r < 0.06:
                c = nh.lerp(c, s.pale, 0.7 * nh.smoothstep(-0.012, -0.03, d.z) * (1 - nh.smoothstep(0.04, 0.06, r)))
                c = nh.lerp(c, st.LIP, 0.9 * (1.0 - nh.smoothstep(0.034, 0.042, r)))
        # ear backs dark, ear insides pale
        if q.z > 0.09 and abs(q.x) > 0.05 and q.y > 0.0:
            c = nh.lerp(c, st.LIP, 0.6) if n.y > 0.15 else nh.lerp(c, s.pale, 0.35)
        return c


st.Painter = _Painter


def _face_weight(L):
    c = L.head_origin + Vector(FACE_C) * L.s.head
    r0, r1 = FACE_R[0] * L.s.head, FACE_R[1] * L.s.head
    return lambda co: 1.0 - st.nh.smoothstep(r0, r1, (co - c).length)


def _fuse_fine(builder, weight, voxel, coarse, smooth, smooth_factor, max_tris):
    """MeshBuilder.fuse adapted (as in proconsul_africanus.py): remesh everything at the fine voxel,
    smooth the body as much as the old coarse fuse, decimate the body harder than the head."""
    nh = st.nh
    src = builder.bm
    src.normal_update()
    bmesh.ops.triangulate(src, faces=src.faces)
    src.faces.ensure_lookup_table()
    mesh = bpy.data.meshes.new("_fuse_src")
    src.to_mesh(mesh)
    obj = bpy.data.objects.new("_fuse_src", mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    rem = obj.modifiers.new("remesh", "REMESH")
    rem.mode, rem.voxel_size, rem.adaptivity = "VOXEL", voxel, 0.0
    bpy.ops.object.modifier_apply(modifier="remesh")
    vg = obj.vertex_groups.new(name="head")
    body = obj.vertex_groups.new(name="body")
    for v in obj.data.vertices:
        w = weight(v.co)
        vg.add([v.index], w, "REPLACE")
        body.add([v.index], 1.0 - w, "REPLACE")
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


def _build(s):
    """st.build with the finer head remesh (same parts, paint and details)."""
    nh = st.nh
    s._claws.clear()
    L = st.Layout(s)
    b = nh.MeshBuilder()
    st.torso(b, L)
    st.front_leg(b, L, -0.15 * s.girth, -0.12)
    st.front_leg(b, L, 0.15 * s.girth, 0.10)
    st.hind_leg(b, L, -0.16 * s.girth, 0.08)
    st.hind_leg(b, L, 0.16 * s.girth, -0.10)
    st.head(b, L)
    tail_pts = st.tail(b, L)
    fused = _fuse_fine(b, _face_weight(L), FACE_VOXEL, s.voxel, 5, 0.5, s.max_tris)
    fused.normal_update()
    for v in fused.verts:
        v.co += v.normal * st.fur_displace(v.co)
    fused.normal_update()
    surf = st.Surface(fused)
    eyes, normals = st.find_eyes(L, surf)
    belly, _n = surf.hit((0, 0.0, 0.0), (0, 0, 1))
    mb = nh.MeshBuilder()
    mb.add(fused, color=st.Painter(L, tail_pts, eyes))
    st.details(mb, L, surf, eyes, normals)
    obj = mb.to_object(s.name)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{s.name}: belly at {belly.z:.3f}, height {top:.3f}, mapHip ~ {belly.z / top:.2f}")
    return obj


st.build = _build

if __name__ == "__main__":
    st.main(SPEC, ground=(0.52, 0.48, 0.32))
