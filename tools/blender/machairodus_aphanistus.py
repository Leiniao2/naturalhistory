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



_base_spots = st.spots


def _rosette_stripes(p, freq, size):
    """Anton's restoration: larger dark blotches drawn out into short broken vertical stripes on the
    flanks (cells stretched along z), instead of the builder's small round spots."""
    q = st.Vector((p.x * 1.0, p.y * 1.0, p.z * 0.5))
    return _base_spots(q, 12.0, 0.36)





# ---------------------------------------------------------------- body (species-local rework, 2026-12-28)
# The builder's limbs are stacks of separate muscle blobs (a ball at the elbow, a block of a forearm, a
# round clown-shoe paw) and its trunk has a withers hump. Real big cats (lion and tiger side photos;
# Anton's Machairodus; Salesa et al. skeletal) read as one continuous surface: a deep keeled chest, a
# tucked-up flank, a long nearly straight back, the shoulder blade flush with the withers, an upper arm
# slanting back to an elbow tucked under the chest, a thick straight forearm tapering to a slim wrist,
# a short sloping pastern and a compact round paw no wider than the forearm; behind, a long thigh, the
# knee forward, a lean gaskin, a sharp hock and a long sloping metatarsus. These replace st.torso /
# front_leg / hind_leg / paw for this species (and for scripts that call install_cat_body).

BODY_SMOOTH = 2.4     # extra smoothing of the body remesh (x the builder's equivalent)


def cat_torso(b, L):
    s, T, g = L.s, L.trunk, L.s.girth
    c = s.coat
    nh = st.nh
    b.add(nh.ellipsoid(T(0, -0.24, 0.53), (0.215 * g, 0.34 * s.length, 0.27 * g), subdivisions=4), c)   # deep chest
    b.add(nh.ellipsoid(T(0, -0.36, 0.44), (0.15 * g, 0.16, 0.17 * g)), c)                                 # keel / brisket
    b.add(nh.ellipsoid(T(0, 0.10, 0.58), (0.185 * g, 0.36 * s.length, 0.175 * g), subdivisions=4), c)   # loin, tucked up
    b.add(nh.ellipsoid(T(0, 0.0, 0.63), (0.17 * g, 0.56 * s.length, 0.13 * g), subdivisions=4), c)     # long straight back
    b.add(nh.ellipsoid(T(0, 0.40, 0.575), (0.185 * g, 0.20, 0.175 * g), subdivisions=4), c)              # croup
    b.add(nh.ellipsoid(T(0, -0.40, 0.62), (0.165 * g, 0.17, 0.12 * g)), c)                               # withers, flush
    n = s.neck
    base = Vector(T(0, -0.38, 0.60))
    top = Vector(L.h(0, 0.05, -0.01))
    mid = (base + top) * 0.5 + Vector((0, 0, 0.02))
    b.add(nh.tube([tuple(base), tuple(mid), tuple(top)], [0.195 * n, 0.165 * n, 0.135 * n * s.head ** 0.5],
                  sides=18), c)
    b.add(nh.ellipsoid(tuple((base + top) * 0.5 + Vector((0, 0, -0.07))), (0.12 * n, 0.16, 0.11 * n)), c)  # throat


def cat_paw(b, L, center, r):
    nh = st.nh
    c = L.s.coat
    b.add(nh.ellipsoid((center.x, center.y + r * 0.15, 0.045), (r * 0.92, r * 1.05, 0.05)), c)
    for a in (-0.70, -0.24, 0.24, 0.70):
        tx = center.x + math.sin(a) * r * 0.78
        ty = center.y - math.cos(a) * r * 0.78 - 0.015
        b.add(nh.ellipsoid((tx, ty, 0.03), (r * 0.27, r * 0.33, 0.032)), c)
        d = Vector((math.sin(a) * 0.4, -1.0, 0.0)).normalized()
        L.s._claws.append((Vector((tx, ty, 0.026)) + d * r * 0.28, d))


def cat_front_leg(b, L, x, stride):
    nh = st.nh
    f, F, c = L.s.fore, L.front, L.s.coat
    b.add(nh.ellipsoid(F(x * 0.85, -0.39, 0.60), (0.07 * f, 0.15, 0.16)), c)                    # scapula, flush
    shoulder, elbow = Vector(F(x * 1.0, -0.50, 0.50)), Vector(F(x * 0.98, -0.37, 0.33))
    b.add(nh.ellipsoid(tuple(shoulder + Vector((0, 0.02, 0.0))), (0.085 * f, 0.105 * f, 0.105 * f)), c)  # point of shoulder
    b.add(nh.tube([tuple(shoulder + Vector((0, 0.02, 0.0))), tuple(shoulder.lerp(elbow, 0.5)), tuple(elbow)],
                  [0.07 * f, 0.092 * f, 0.062 * f], sides=16), c)                 # upper arm (ends inside the elbow)
    b.add(nh.ellipsoid(tuple(elbow + Vector((0, 0.012, 0.004))), (0.088 * f, 0.09 * f, 0.09 * f)), c)  # rounded elbow
    wrist = Vector(F(x, -0.43 + stride, 0.095))
    fore_mid = Vector(F(x, -0.395 + stride * 0.45, 0.22))
    # forearm: starts thin inside the elbow (no flat cap poking out behind it), swells below it
    b.add(nh.tube([tuple(elbow), tuple(elbow.lerp(fore_mid, 0.4)), tuple(fore_mid), tuple(wrist)],
                  [0.05 * f, 0.078 * f, 0.068 * f, 0.042 * f], sides=16), c)              # forearm
    b.add(nh.ellipsoid(F(x * 1.02, -0.405 + stride * 0.25, 0.27), (0.062 * f, 0.068 * f, 0.085 * f)), c)  # flexors
    pastern = Vector((wrist.x, wrist.y - 0.035, 0.05))
    b.add(nh.ellipsoid(tuple(wrist), (0.05 * f, 0.05 * f, 0.05 * f)), c)
    b.add(nh.tube([tuple(wrist), tuple(pastern)], [0.042 * f, 0.05 * f], sides=12), c)
    cat_paw(b, L, Vector((wrist.x, wrist.y - 0.06, 0)), 0.082 * L.s.paw * (0.5 + 0.5 * f))


def cat_hind_leg(b, L, x, stride):
    nh = st.nh
    f, H, c = L.s.hind, L.hindp, L.s.coat
    b.add(nh.ellipsoid(H(x * 0.85, 0.40, 0.52), (0.12 * f, 0.21 * f, 0.19 * f)), c)            # haunch
    hip, knee = Vector(H(x * 0.95, 0.40, 0.50)), Vector(H(x * 1.02, 0.27, 0.31))
    b.add(nh.tube([tuple(hip), tuple(hip.lerp(knee, 0.5)), tuple(knee)], [0.12 * f, 0.11 * f, 0.06 * f],
                  sides=16), c)                                                   # thigh
    b.add(nh.ellipsoid(tuple(knee), (0.075 * f, 0.075 * f, 0.075 * f)), c)                     # stifle
    hock = Vector(H(x * 1.02, 0.50 + stride * 0.5, 0.19))
    ankle = Vector(H(x, 0.44 + stride, 0.07))
    b.add(nh.tube([tuple(knee), tuple(knee.lerp(hock, 0.45) + Vector((0, 0.01, 0.01))), tuple(hock)],
                  [0.058 * f, 0.062 * f, 0.036 * f], sides=16), c)  # gaskin (both ends inside the joints)
    b.add(nh.ellipsoid(tuple(hock + Vector((0, 0.01, 0))), (0.044 * f, 0.05 * f, 0.048 * f)), c)  # hock point
    b.add(nh.ellipsoid(H(x * 1.02, 0.37 + stride * 0.2, 0.27), (0.055 * f, 0.075 * f, 0.07 * f)), c)  # calf
    b.add(nh.tube([tuple(hock), tuple(ankle)], [0.036 * f, 0.043 * f], sides=12), c)  # metatarsus
    cat_paw(b, L, Vector((ankle.x, ankle.y - 0.045, 0)), 0.076 * L.s.paw * (0.5 + 0.5 * f))


def install_cat_body(module):
    """Use the reworked cat torso and limbs in nh_sabretooth `module` (the caller's own copy)."""
    module.torso, module.front_leg, module.hind_leg, module.paw = cat_torso, cat_front_leg, cat_hind_leg, cat_paw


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
EYE_AMBER = (0.50, 0.34, 0.10)      # amber-brown iris (lion), not lemon yellow


def _head(b, L):
    s, h, m = L.s, L.h, L.s.muzzle
    c = s.coat
    nh = st.nh
    k = s.head
    b.add(nh.ellipsoid(h(0, 0.03, 0.01), (0.122, 0.15, 0.11), subdivisions=4), c)          # long low cranium
    b.add(nh.ellipsoid(h(0, 0.10, 0.02), (0.10, 0.10, 0.105)), c)                          # occiput into the neck
    b.add(nh.ellipsoid(h(0, -0.04, 0.078), (0.09, 0.085, 0.068)), c)                       # tall forehead
    # straight forehead-to-nose bridge sloping down ~27 deg to the nose leather (one slope, no dome)
    b.add(nh.tube([h(0, -0.06, 0.07), h(0, -0.17, 0.025), h(0, -0.27 - m, -0.02)], [0.08, 0.06, 0.046],
                  sides=16, scale_xy=(1.38, 0.85)), c)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(sx * 0.066, -0.10, 0.058), (0.046, 0.034, 0.02),
                           rotation=Matrix.Rotation(sx * 0.28, 3, "Y")), c)                  # brow over the eye
        b.add(nh.ellipsoid(h(sx * 0.098, -0.04, -0.045), (0.062, 0.09, 0.048)), c)            # zygomatic cheek
        b.add(nh.ellipsoid(h(sx * 0.047, -0.24 - m * 0.6, -0.088), (0.05, 0.05, 0.054)), c)  # whisker pad
        b.add(nh.ellipsoid(h(sx * 0.058, -0.17 - m * 0.4, -0.112), (0.036, 0.075, 0.046)), c)  # upper lip flange
    b.add(nh.ellipsoid(h(0, -0.17 - m * 0.4, -0.05), (0.084, 0.11, 0.068)), c)              # tall muzzle body
    b.add(nh.tube([h(0, -0.02, -0.10), h(0, -0.20 - m, -0.148)], [0.062, 0.036], sides=14), c)  # lower jaw
    b.add(nh.ellipsoid(h(0, -0.20 - m, -0.165), (0.036, 0.03, 0.034)), c)                    # small chin flange
    b.add(nh.ellipsoid(h(0, -0.215 - m, -0.135), (0.042, 0.03, 0.03)), c)                    # closed lower lip under the pads
    for sx in (-1, 1):
        rot = Matrix.Rotation(sx * -0.45, 3, "Z") @ Matrix.Rotation(sx * -0.25, 3, "Y")
        b.add(nh.ellipsoid(h(sx * 0.092, 0.05, 0.14), (0.062 * k, 0.024 * k, 0.072 * k), rotation=rot,
                           deform=lambda v: 1.0 - 0.12 * max(0.0, v.z)), c)                  # rounded upright ear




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




def _details(mb, L, surf, eyes, normals):
    """Eyes set into the head (almond, not beads), whiskers from the pads, sabres sheathed by the lip,
    broad triangular nose leather at the front of the muzzle, claws."""
    s, h, m = L.s, L.h, L.s.muzzle
    k = s.head
    nh = st.nh
    for i, sx in enumerate((-1, 1)):
        e = eyes[i]
        look = (normals[i] * 0.5 + Vector((sx * 0.25, -1, 0.05))).normalized()
        ec = e - look * 0.017 * k                      # eyeball sunk under the lids: almond, not a bead
        mb.add(nh.ellipsoid(tuple(ec), (0.029 * k, 0.029 * k, 0.016 * k), subdivisions=3), EYE_AMBER)
        mb.add(nh.ellipsoid(tuple(ec + look * 0.0255 * k), (0.0075 * k, 0.003 * k, 0.0095 * k), subdivisions=2,
                            rotation=look.to_track_quat("-Y", "Z").to_matrix()), st.PUPIL)
        for j in range(4):
            a = math.radians(-16 + j * 10)
            start, n = surf.hit(h(sx * 0.065, -0.13 - m, -0.095 + j * 0.011), (0, -1, 0))
            end = start + Vector((sx * math.cos(a) * 0.17, 0.06, math.sin(a) * 0.05)) * k
            mb.add(nh.tube([tuple(start - n * 0.004), tuple(end)], [0.0025, 0.0], sides=3), st.WHISKER)
        st.sabre(mb, L, sx, s.sabre, s.sabre_depth, s.sabre_flat, inset=SABRE_RAISE)
    o = Vector(h(0, -0.55, 0.0))
    p, n = surf.hit(o, Vector(h(0, -0.27 - m, -0.04)) - o)
    mb.add(nh.ellipsoid(tuple(p + n * -0.007), (0.047 * k, 0.018 * k, 0.027 * k), subdivisions=3,
                        deform=lambda v: 1.0 - 0.5 * max(0.0, -v.z) * (abs(v.x) + 0.3)), NOSE_LEATHER)
    claw = nh.contrast(st.CLAW, s.coat)
    for tip, d in s._claws:
        base = tip - d * 0.01
        mb.add(nh.tube([base, tip + d * 0.012 + Vector((0, 0, -0.016))], [0.007, 0.0], sides=6), claw,
               alpha=nh.HORN_ALPHA)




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
    sm.factor, sm.iterations, sm.vertex_group = smooth_factor, int(smooth * (coarse / voxel) ** 2 * 0.45 * BODY_SMOOTH), "body"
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
    """st.build with the finer head remesh (same parts, paint and details). --rest (s.rest): the
    same lying-prone treatment as st.build - L is built from st.rest_spec(s) (torso/head already
    built low and self-consistent) and the legs/tail are st's generic front_leg_rest /
    hind_leg_rest / tail_rest, not cat_front_leg / cat_hind_leg (those have no _rest counterpart;
    the generic rest legs already scale by s.fore / s.hind / s.paw like the walker's)."""
    nh = st.nh
    s._claws.clear()
    L = st.Layout(st.rest_spec(s) if s.rest else s)
    b = nh.MeshBuilder()
    st.torso(b, L)
    if s.rest:
        st.front_leg_rest(b, L, -0.15 * s.girth)
        st.front_leg_rest(b, L, 0.15 * s.girth)
        st.chest_bridge_rest(b, L)
        st.hind_leg_rest(b, L, -0.16 * s.girth)
        st.hind_leg_rest(b, L, 0.16 * s.girth)
    else:
        st.front_leg(b, L, -0.15 * s.girth, -0.12)
        st.front_leg(b, L, 0.15 * s.girth, 0.10)
        st.hind_leg(b, L, -0.16 * s.girth, 0.08)
        st.hind_leg(b, L, 0.16 * s.girth, -0.10)
    st.head(b, L)
    tail_pts = (st.tail_rest if s.rest else st.tail)(b, L)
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




def install():
    """Apply this species' overrides to nh_sabretooth (only when this script is run, so other
    scripts can import its helpers - e.g. install_cat_body - without taking its head and paint)."""
    st.Layout = Layout
    st.spots = _rosette_stripes
    st.head = _head
    st.find_eyes = _find_eyes
    st.details = _details
    st.Painter = _Painter
    st.build = _build
    install_cat_body(st)


if __name__ == "__main__":
    install()
    st.main(SPEC, ground=(0.52, 0.48, 0.32))
