"""
Shared helpers for the procedural species models in tools/blender/.

Each species script builds its shells as bmeshes, colours them per vertex with
MeshBuilder.add(), then calls nh_model.run(build, "ModelName"). All colour lives
in vertex colours (the "Col" layer) so the FBX works with the shared
NaturalHistory/MapFeature material, like the other map props.

Conventions (SpeciesColonies relies on them):
  * Blender units, Z up. Animals face -Y (Blender's "front").
  * Ground/water animals: pivot at the lowest point that touches the surface
    (feet, float waterline), so z = 0 sits on the tile.
  * Micro-organisms, fliers and swimmers: pivot at the body centre.
  * Absolute size doesn't matter (SpeciesColonies rescales from the mesh
    bounds) but keep the longest dimension around 1-2 units.
  * Keep it light: roughly 1-5k triangles for small animals, the map shows many of them.
    Large animals (shown bigger, in smaller groups) may use ~15-25k.
  * Organic bodies: build overlapping parts, then MeshBuilder.fuse() them into one
    seamless surface; add crisp details (eyes, teeth, claws) afterwards.

Usage from a species script:
  blender --background --python tools/blender/<species>.py -- [--render out.png]
"""

import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Matrix

REPO = Path(__file__).resolve().parents[2]
OUT_DIR = REPO / "Assets" / "Resources" / "Models" / "Species"


def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


# Horn and ivory: vertex colour alpha marking the parts the MapFeature shader draws as horn (no
# coat, growth streaks, a tight glossy highlight: horns, antlers, ossicones, beaks of horn) or as
# ivory and bone (a softer sheen: tusks, sabre teeth, bony knobs). MeshBuilder.add(..., alpha=).
# (Other marks: jaws 0.5..0.995, bare skin 0.3, tree crowns < 0.02.)
HORN_ALPHA = 0.11
IVORY_ALPHA = 0.17
# Insect wing membranes: vertex alpha marking the parts the MapFeature shader draws see-through
# (ClipMembrane: a screen-door dither, the shader being opaque); the veins over them stay solid.
# nh_venation lays out the veins. MeshBuilder.add(..., alpha=WING_ALPHA).
WING_ALPHA = 0.42


def horn_gradient(root, tip, base_col, tip_col, start=0.15):
    """A colour fn(co, n) for a horn or tusk from root to tip: base_col at the root, turning to
    tip_col toward the tip (from `start` of the way along), so it doesn't read as a painted stick."""
    root, axis = Vector(root), Vector(tip) - Vector(root)
    ll = max(axis.length_squared, 1e-9)

    def fn(co, _n):
        t = smoothstep(start, 1.0, max(0.0, min(1.0, (Vector(co) - root).dot(axis) / ll)))
        return lerp(base_col, tip_col, t)
    return fn


def luminance(c):
    return 0.30 * c[0] + 0.59 * c[1] + 0.11 * c[2]


def contrast(col, against, min_diff=0.16):
    """col, made lighter or darker (keeping its hue) until its brightness differs from
    `against` by at least min_diff: horns and tusks that stand out from the coat."""
    a, c = luminance(against), luminance(col)
    if abs(c - a) >= min_diff:
        return tuple(col)
    want = a - min_diff if (c < a and a - min_diff > 0.06) or a + min_diff > 0.92 else a + min_diff
    if want < c:
        return tuple(max(0.0, x * want / max(c, 1e-4)) for x in col)
    k = (want - c) / max(1.0 - c, 1e-4)  # toward white
    return tuple(x + (1.0 - x) * k for x in col)


class MeshBuilder:
    """Collects separate shells into one bmesh with per-loop colours."""

    def __init__(self):
        self.bm = bmesh.new()
        self.col = self.bm.loops.layers.color.new("Col")

    def add(self, src, color=None, smooth=True, alpha=1.0):
        """Append (and free) src. color: rgb tuple, fn(co, normal) -> rgb, or None to keep
        src's own "Col" layer (e.g. the result of fuse()). alpha: the shader's mark for the
        part (HORN_ALPHA, IVORY_ALPHA; 1 for everything else)."""
        src.normal_update()
        src_col = src.loops.layers.color.get("Col") if color is None else None
        fn = color if callable(color) else (lambda co, n, c=color: c)
        vmap = {v: self.bm.verts.new(v.co) for v in src.verts}
        for f in src.faces:
            try:
                nf = self.bm.faces.new([vmap[v] for v in f.verts])
            except ValueError:  # duplicate face
                continue
            nf.smooth = smooth
            for loop, sl in zip(nf.loops, f.loops):
                c = sl[src_col] if src_col is not None else fn(sl.vert.co, sl.vert.normal)
                loop[self.col] = (c[0], c[1], c[2], c[3] if src_col is not None and alpha == 1.0 else alpha)
        src.free()

    def fuse(self, voxel=0.015, smooth=6, smooth_factor=0.5, max_tris=None):
        """Merges every shell added so far into ONE seamless surface and returns it as a bmesh
        (this builder is emptied). Use it for organic bodies: add the torso, neck, head, legs,
        tail... as overlapping primitives, fuse() them, then add the fused result plus the
        crisp details (eyes, teeth, claws, whiskers) to a fresh MeshBuilder.

          voxel:  remesh resolution in model units (smaller = more detail, more triangles)
          smooth: Laplacian-ish smoothing passes to soften the voxel steps and blend the joins
          max_tris: decimate down to roughly this many triangles (None = keep everything)

        Colours are copied from the nearest point on the original shells, so paint the parts
        as usual; boundaries between differently coloured parts stay where the parts met (a
        little soft). For crisp markings, repaint the result procedurally instead:
        mb.add(fused, color=lambda co, n: ...)."""
        from mathutils.bvhtree import BVHTree
        src = self.bm
        src.normal_update()
        bmesh.ops.triangulate(src, faces=src.faces)
        col = self.col
        src.faces.ensure_lookup_table()
        tree = BVHTree.FromBMesh(src)  # hit indices follow src.faces order

        mesh = bpy.data.meshes.new("_fuse_src")
        src.to_mesh(mesh)
        obj = bpy.data.objects.new("_fuse_src", mesh)
        bpy.context.scene.collection.objects.link(obj)
        rem = obj.modifiers.new("remesh", "REMESH")
        rem.mode = "VOXEL"
        rem.voxel_size = voxel
        rem.adaptivity = 0.0
        if smooth:
            sm = obj.modifiers.new("smooth", "SMOOTH")
            sm.factor = smooth_factor
            sm.iterations = smooth
        if max_tris:
            dec = obj.modifiers.new("decimate", "DECIMATE")
            dec.decimate_type = "COLLAPSE"
            # ratio is refined below once we know the remeshed triangle count
            dec.ratio = 1.0
        dg = bpy.context.evaluated_depsgraph_get()
        if max_tris:
            obj.modifiers["decimate"].show_viewport = False
            dg.update()
            n = sum(len(p.vertices) - 2 for p in obj.evaluated_get(dg).data.polygons)
            obj.modifiers["decimate"].ratio = min(1.0, max_tris / max(n, 1))
            obj.modifiers["decimate"].show_viewport = True
            dg.update()
        out = bmesh.new()
        out.from_mesh(obj.evaluated_get(dg).to_mesh())
        obj.evaluated_get(dg).to_mesh_clear()
        bpy.data.objects.remove(obj)
        bpy.data.meshes.remove(mesh)

        # colour each new vertex from the nearest original surface point (barycentric blend)
        vert_col = {}
        for v in out.verts:
            hit, _n, idx, _d = tree.find_nearest(v.co)
            if idx is None:
                vert_col[v] = (0.5, 0.5, 0.5)
                continue
            f = src.faces[idx]
            ls = f.loops
            a, b, c = (l.vert.co for l in ls)
            w = _barycentric(hit, a, b, c)
            vert_col[v] = tuple(sum(w[k] * ls[k][col][i] for k in range(3)) for i in range(3))
        out_col = out.loops.layers.color.new("Col")
        for f in out.faces:
            f.smooth = True
            for l in f.loops:
                c = vert_col[l.vert]
                l[out_col] = (c[0], c[1], c[2], 1.0)
        src.free()
        self.bm = bmesh.new()
        self.col = self.bm.loops.layers.color.new("Col")
        return out

    def to_object(self, name, roughness=0.6):
        mesh = bpy.data.meshes.new(name)
        self.bm.normal_update()
        self.bm.to_mesh(mesh)
        self.bm.free()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)

        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "Col"
        nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = roughness
        mesh.materials.append(mat)
        return obj


def _barycentric(p, a, b, c):
    v0, v1, v2 = b - a, c - a, p - a
    d00, d01, d11 = v0.dot(v0), v0.dot(v1), v1.dot(v1)
    d20, d21 = v2.dot(v0), v2.dot(v1)
    den = d00 * d11 - d01 * d01
    if abs(den) < 1e-12:
        return (1.0, 0.0, 0.0)
    v = (d11 * d20 - d01 * d21) / den
    w = (d00 * d21 - d01 * d20) / den
    u = 1.0 - v - w
    # clamp to the triangle and renormalise
    u, v, w = max(u, 0.0), max(v, 0.0), max(w, 0.0)
    t = u + v + w or 1.0
    return (u / t, v / t, w / t)


# ---------------------------------------------------------------- primitives

def transform(bm, matrix):
    bmesh.ops.transform(bm, matrix=matrix, verts=bm.verts)
    return bm


def eye(mb, at, out, r, skin, iris=(0.30, 0.19, 0.09), forward=(0, -1, 0), lid=True, socket=None):
    """A readable eye on a fused body, for animals seen small on the map: a darker socket of skin
    round it, a glossy brown iris (iris colour), a black pupil, a white catchlight up and forward,
    and an upper lid of skin hooding it. at: point on the skin; out: the skin's outward normal
    there; r: eye radius; skin: the body colour round it; forward: the way the head faces;
    lid: False for a wide-open eye with no hood; socket: the ring's colour (default: darker skin)."""
    from mathutils import Vector
    at, out, fwd = Vector(at), Vector(out).normalized(), Vector(forward).normalized()
    up = Vector((0, 0, 1))
    socket = socket or tuple(c * 0.55 for c in skin)
    mb.add(ellipsoid(tuple(at - out * r * 0.75), (r * 1.5, r * 1.5, r * 1.2), subdivisions=2), socket)  # mostly under the skin
    mb.add(ellipsoid(tuple(at - out * r * 0.3), (r, r, r * 0.9), subdivisions=3), iris)
    look = (out * 0.75 + fwd * 0.45).normalized()
    mb.add(ellipsoid(tuple(at - out * r * 0.3 + look * r * 0.6), (r * 0.48, r * 0.48, r * 0.48), subdivisions=2), (0.01, 0.01, 0.01))
    mb.add(ellipsoid(tuple(at - out * r * 0.3 + (look + up * 0.55 + fwd * 0.2).normalized() * r * 0.93),
                     (r * 0.18, r * 0.18, r * 0.18), subdivisions=1), (0.95, 0.95, 0.92))
    if lid:
        mb.add(ellipsoid(tuple(at + up * r * 0.78 - out * r * 0.35), (r * 1.2, r * 1.15, r * 0.35), subdivisions=2),
               tuple(c * 0.85 for c in skin))  # the lid: a thin hood, mostly sunk in


def ellipsoid(center=(0, 0, 0), radii=(1, 1, 1), subdivisions=3, rotation=None, deform=None):
    """Icosphere scaled to radii. deform(v_unit) -> radial multiplier, applied before scaling."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized()
        k = deform(n) if deform else 1.0
        v.co = Vector((n.x * radii[0], n.y * radii[1], n.z * radii[2])) * k
    if rotation is not None:
        transform(bm, rotation.to_4x4() if hasattr(rotation, "to_4x4") else rotation)
    transform(bm, Matrix.Translation(Vector(center)))
    return bm


def uv_ellipsoid(center=(0, 0, 0), radii=(1, 1, 1), segments=16, rings=10, deform=None):
    """UV sphere version (cleaner silhouettes for elongated bodies). deform(v_unit) -> multiplier."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized()
        k = deform(n) if deform else 1.0
        v.co = Vector((n.x * radii[0], n.y * radii[1], n.z * radii[2])) * k
    transform(bm, Matrix.Translation(Vector(center)))
    return bm


def tube(points, radii, sides=8, cap_start=True, cap_end=True, scale_xy=None):
    """Tapered tube through `points` with a radius per point (0 = pointed end).
    scale_xy: optional (sx, sy) to flatten the cross-section (e.g. a flat tail)."""
    bm = bmesh.new()
    pts = [Vector(p) for p in points]
    rings = []
    prev_side = None
    for i, (p, r) in enumerate(zip(pts, radii)):
        if i == 0:
            fwd = (pts[1] - pts[0]).normalized()
        elif i == len(pts) - 1:
            fwd = (pts[-1] - pts[-2]).normalized()
        else:
            fwd = (pts[i + 1] - pts[i - 1]).normalized()
        # parallel-transport a side vector to avoid twisting
        if prev_side is None:
            ref = Vector((0, 0, 1)) if abs(fwd.z) < 0.9 else Vector((1, 0, 0))
            side = fwd.cross(ref).normalized()
        else:
            side = (prev_side - fwd * prev_side.dot(fwd)).normalized()
        prev_side = side
        up = side.cross(fwd).normalized()
        sx, sy = scale_xy if scale_xy else (1.0, 1.0)
        if r <= 1e-6:
            rings.append([bm.verts.new(p)])
            continue
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            ring.append(bm.verts.new(p + side * math.cos(a) * r * sx + up * math.sin(a) * r * sy))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for k in range(sides):
                bm.faces.new([a[0], b[k], b[(k + 1) % sides]])
        elif len(b) == 1:
            for k in range(sides):
                bm.faces.new([a[k], a[(k + 1) % sides], b[0]])
        else:
            for k in range(sides):
                j = (k + 1) % sides
                bm.faces.new([a[k], a[j], b[j], b[k]])
    if cap_start and len(rings[0]) > 1:
        bm.faces.new(list(reversed(rings[0])))
    if cap_end and len(rings[-1]) > 1:
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def outward(bm):
    """Turns a closed shell's faces to point outward. recalc_face_normals alone can turn a very
    thin shell (wing and sail membranes, fins: thickness << size) inside out; the bake then hits
    the far side and the normal map comes out flipped (dark or olive membranes). The signed
    volume (sum of centre . normal * area over a closed shell) is positive when it faces out."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    if sum(f.calc_center_median().dot(f.normal) * f.calc_area() for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
        bm.normal_update()
    return bm


def flat_panel(outline, thickness=0.01):
    """Thin extruded slab from a closed XY outline (list of (x, y, z) points) - wings, fins."""
    bm = bmesh.new()
    top = [bm.verts.new(Vector(p) + Vector((0, 0, thickness * 0.5))) for p in outline]
    bot = [bm.verts.new(Vector(p) - Vector((0, 0, thickness * 0.5))) for p in outline]
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([top[i], bot[i], bot[j], top[j]])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    return outward(bm)


# ---------------------------------------------------------------- jaws
#
# A mouth that opens on the map (the game's shader, ApplyJaw in MapFeatureFlap.cginc, swings the
# lower jaw down about its hinge while the animal bites, calls or chews). Three steps, given the
# jaw's hinge (the corner of the mouth, at the back of the gape), the tip of the mouth (front of
# the gape, on the lip line) and the half-width of the jaws:
#   cut_mouth(fused, ...)     on the fused body: slits it open along the gape, so the jaws part
#   mouth_inside(mb, ...)     adds a dark mouth inside the head (seen once the jaws part) and a tongue
#   mark_jaw(obj, ...)        on the finished object: marks the lower jaw and everything on it
#                             (teeth, tusks, the tongue), and where its hinge is
# The marks: vertex colour alpha = 1 - weight / 2 (weight 0..1, how much of the jaw's swing a
# vertex takes; 1 = none, so other models are untouched, and the tree crowns' alpha < 0.02 stays
# distinct), and the first UV map = the hinge as a fraction of the mesh's bounds (forward, up),
# so the game needs no readable mesh and no units.

def _gape(hinge, tip):
    hinge, tip = Vector(hinge), Vector(tip)
    d = tip - hinge
    length = max(d.length, 1e-6)
    d /= length
    up = Vector((0.0, d.z, -d.y))  # across the gape, upward (the jaws open in the y-z plane)
    if up.z < 0:
        up = -up
    return hinge, d, up, length


def cut_mouth(fused, hinge, tip, half_width, corner=0.18, reach=1.6):
    """Slits the fused body (a bmesh) open along the gape, from `corner` of the way along it to
    the tip and round the front, so the lower jaw can drop. The back of the gape stays joined.
    reach: how far past the tip (in gape lengths) the slit goes; 1 for a hooked beak, whose hook
    belongs to the upper jaw."""
    h, d, up, length = _gape(hinge, tip)
    faces = []
    for f in fused.faces:
        c = f.calc_center_median() - h
        along = c.dot(d) / length
        if along > corner * 0.5 and abs(c.x) < half_width * 1.6 and abs(c.dot(up)) < length * 0.6 and along < reach:
            faces.append(f)
    if not faces:
        return
    edges = list({e for f in faces for e in f.edges})
    verts = list({v for f in faces for v in f.verts})
    res = bmesh.ops.bisect_plane(fused, geom=faces + edges + verts, plane_co=h, plane_no=up, dist=1e-5)
    cut = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)
           and all((v.co - h).dot(d) / length > corner for v in e.verts)]
    if cut:
        bmesh.ops.split_edges(fused, edges=cut)
    fused.normal_update()


def mouth_inside(mb, hinge, tip, half_width, gape=None, color=(0.32, 0.10, 0.10), tongue=(0.62, 0.30, 0.30)):
    """The inside of the mouth: a dark lining just inside the jaws, and a tongue on the floor
    (both hidden while the mouth is shut). gape: half-height of the lining."""
    h, d, up, length = _gape(hinge, tip)
    gape = gape if gape is not None else half_width * 0.45
    mid = h + d * length * 0.5
    rot = Matrix((d.cross(up), d, up)).transposed()  # columns: across, along, up
    mb.add(ellipsoid(tuple(mid), (half_width * 0.72, length * 0.52, gape), subdivisions=2, rotation=rot), color)
    t = h + d * length * 0.45 - up * gape * 0.45
    mb.add(ellipsoid(tuple(t), (half_width * 0.45, length * 0.38, gape * 0.35), subdivisions=2, rotation=rot), tongue)


def mark_jaw(obj, hinge, tip, half_width, depth=None, corner=0.18, reach=1.8):
    """Marks the lower jaw on the finished object: everything below the gape and ahead of the
    hinge, out to the jaws' sides, fading in from the hinge and out below the jaw's depth (so the
    throat stretches rather than tears). depth: how far below the gape the jaw reaches; reach: how
    far forward (in gape lengths) the lower jaw goes (1 under a hooked beak)."""
    h, d, up, length = _gape(hinge, tip)
    depth = depth if depth is not None else length * 0.45
    mesh = obj.data
    col = mesh.color_attributes.get("Col")
    weights = []
    for v in mesh.vertices:
        c = v.co - h
        along = c.dot(d) / length
        below = -c.dot(up)
        if below < -length * 0.02 or abs(c.x) > half_width * 1.7 or along < -0.15 or along > reach + 0.1:
            weights.append(0.0)
            continue
        w = smoothstep(-0.1, corner + 0.12, along)
        w *= 1.0 - smoothstep(depth * 0.75, depth * 1.25, below)
        w *= 1.0 - smoothstep(half_width * 1.3, half_width * 1.7, abs(c.x))
        w *= 1.0 - smoothstep(reach, reach + 0.1, along)
        weights.append(w)
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            w = weights[mesh.loops[li].vertex_index]
            if w > 0.004:
                r, g, b, _a = col.data[li].color
                col.data[li].color = (r, g, b, 1.0 - 0.5 * w)
    xs = [v.co for v in mesh.vertices]
    fwd = [-p.y for p in xs]
    zs = [p.z for p in xs]
    hf = (-h.y - min(fwd)) / max(max(fwd) - min(fwd), 1e-6)
    hu = (h.z - min(zs)) / max(max(zs) - min(zs), 1e-6)
    uv = mesh.uv_layers.new(name="Jaw")
    for loop_uv in uv.data:
        loop_uv.uv = (hf, hu)
    print(f"{obj.name}: jaw hinge at {hf:.2f} forward, {hu:.2f} up; {sum(1 for w in weights if w > 0.004)} vertices on the jaw")


def ground_to_zero(obj):
    """Shift the mesh so its lowest vertex sits at z = 0 (pivot on the ground)."""
    zmin = min(v.co.z for v in obj.data.vertices)
    for v in obj.data.vertices:
        v.co.z -= zmin


# ---------------------------------------------------------------- export / preview

def _argv():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def export_fbx(obj, name, out_dir=None, extras=True):
    """Writes <name>.fbx. Every species script exports through here, so the command-line flags
    of nh_quality.py apply to all of them: --lods, --bake, --hero, --quality (all three),
    --detail <style>, --map-size <px>, --compare <png>, and --out <dir> to write elsewhere."""
    argv = _argv()
    if out_dir is None and "--out" in argv:
        out_dir = argv[argv.index("--out") + 1]
    quality = None
    if extras:
        import nh_quality
        quality = nh_quality.Options(argv, name)
        if quality.any:
            nh_quality.prepare(obj, quality)
    tris = _write_fbx(obj, name, Path(out_dir) if out_dir else OUT_DIR)
    if quality is not None and quality.any:
        import nh_quality
        variants = nh_quality.extras(obj, name, Path(out_dir) if out_dir else OUT_DIR, quality,
                                     lambda o, n, d: _write_fbx(o, n, Path(d)))
        if quality.compare:
            nh_quality.compare(obj, variants, quality.compare, render_preview)
        for o in variants.values():
            o.hide_render = True
    return tris


def _write_fbx(obj, name, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.fbx"
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.fbx(
        filepath=str(path), use_selection=True,
        apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
        axis_forward="-Z", axis_up="Y", bake_space_transform=True,
        mesh_smooth_type="FACE", colors_type="SRGB",
        add_leaf_bones=False, bake_anim=False,
    )
    tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    print(f"Exported {path} ({len(obj.data.vertices)} verts, {tris} tris)")
    return tris


def _engine():
    ids = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    return "BLENDER_EEVEE" if "BLENDER_EEVEE" in ids else "BLENDER_EEVEE_NEXT"


def render_preview(obj, path, background=(0.03, 0.12, 0.16), ground=None,
                   views=((35, 25), (-90, 8)), size=800, focus=None):
    """Renders `obj` from each (azimuth°, elevation°) view to path_<i>.png.
    ground: optional rgb for a floor plane at z = 0. Azimuth 0 looks at the model's front (-Y).
    focus: optional (centre, radius) to frame instead of the whole object (a close-up)."""
    scene = bpy.context.scene
    scene.render.engine = _engine()
    scene.render.resolution_x = scene.render.resolution_y = size
    world = scene.world or bpy.data.worlds.new("W")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (*background, 1)

    if ground is not None:
        bpy.ops.mesh.primitive_plane_add(size=50, location=(0, 0, 0))
        plane = bpy.context.active_object
        m = bpy.data.materials.new("Ground")
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*ground, 1)
        plane.data.materials.append(m)

    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 3.0
    so = bpy.data.objects.new("Sun", sun)
    so.rotation_euler = (math.radians(45), math.radians(10), math.radians(-35))
    scene.collection.objects.link(so)

    corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    center = sum(corners, Vector()) / 8
    radius = max((c - center).length for c in corners)
    if focus is not None:
        center, radius = Vector(focus[0]), focus[1]
    cam = bpy.data.cameras.new("Cam")
    cam.lens = 50
    co = bpy.data.objects.new("Cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co

    out = Path(path)
    for i, (az, el) in enumerate(views):
        a, e = math.radians(az), math.radians(el)
        d = radius * 2.9
        co.location = center + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * d
        co.rotation_euler = (center - co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(out.with_name(f"{out.stem}_{i}.png"))
        bpy.ops.render.render(write_still=True)


def _hinge_uv(mesh, uv):
    """The hinge stored in the "Jaw" UVs. Once nh_quality has run, only the jaw's own loops
    (vertex alpha 0.45..0.995) still hold it: the rest carry the detail UVs."""
    col = mesh.color_attributes.get("Col")
    if col is not None and col.domain == "CORNER":
        for i, c in enumerate(col.data):
            if 0.45 < c.color[3] < 0.995:
                return tuple(uv.data[i].uv)
    return tuple(uv.data[0].uv)


def jaw_hinge(obj):
    """The marked jaw's hinge (mark_jaw) as a point on the object, or None."""
    mesh = obj.data
    uv = mesh.uv_layers.get("Jaw")
    if uv is None:
        return None
    vs = [v.co for v in mesh.vertices]
    fwd = [-p.y for p in vs]
    zs = [p.z for p in vs]
    hf, hu = _hinge_uv(mesh, uv)
    return Vector((0.0, -(min(fwd) + hf * (max(fwd) - min(fwd))), min(zs) + hu * (max(zs) - min(zs))))


def open_jaw_preview(obj, angle):
    """Swings the marked lower jaw (mark_jaw) open by `angle` radians the way the game's shader
    does (ApplyJaw), for checking a model's mouth in a preview. Changes the object: export first."""
    mesh = obj.data
    col = mesh.color_attributes.get("Col")
    uv = mesh.uv_layers.get("Jaw")
    if col is None or uv is None:
        return
    vs = [v.co for v in mesh.vertices]
    fwd = [-p.y for p in vs]
    zs = [p.z for p in vs]
    hf, hu = _hinge_uv(mesh, uv)
    hF = min(fwd) + hf * (max(fwd) - min(fwd))
    hz = min(zs) + hu * (max(zs) - min(zs))
    weight = {}
    for li, loop in enumerate(mesh.loops):
        a = col.data[li].color[3]
        if 0.45 < a < 0.995:
            weight[loop.vertex_index] = (1.0 - a) * 2.0
    for i, w in weight.items():
        v = mesh.vertices[i]
        f, u = -v.co.y - hF, v.co.z - hz
        c, s_ = math.cos(angle * w), math.sin(angle * w)
        v.co.y = -(hF + f * c + u * s_)
        v.co.z = hz - f * s_ + u * c


# --views for --render, as (azimuth°, elevation°): the usual angles of reference photos
NAMED_VIEWS = {
    "side": (-90, 4), "right": (90, 4), "front": (0, 6), "back": (180, 8),
    "quarter": (-40, 14), "rearquarter": (-140, 14), "top": (0, 88), "low": (-35, -4),
}


def run(build, name, **preview):
    """Factory-reset, build() -> obj, export, and optionally render (--render out.png; with
    --open <radians> the jaw is shown open, after the export; --views side,front,... picks the
    views by name, NAMED_VIEWS, written out_0.png, out_1.png... in that order). Quality flags:
    see export_fbx."""
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = build()
    export_fbx(obj, name)
    if "--open" in argv:
        open_jaw_preview(obj, float(argv[argv.index("--open") + 1]))
    if "--head" in argv and jaw_hinge(obj) is not None:  # a close-up of the mouth
        size = max(obj.dimensions)
        preview = dict(preview, focus=(jaw_hinge(obj) + Vector((0, -size * 0.06, 0)), size * 0.12),
                       views=((-90, 5), (-40, 15)))
    if "--render" in argv:
        out = argv[argv.index("--render") + 1]
        if "--views" in argv:  # named views for comparing with photos (the model-iterate skill)
            preview = dict(preview, views=[NAMED_VIEWS[v] for v in argv[argv.index("--views") + 1].split(",")])
            img = bpy.data.images.get(f"{name}_N")
            if img is not None:  # baked this run (--bake/--quality): show the skin detail too
                import nh_quality
                nh_quality.use_normal_map(obj, img)
        render_preview(obj, out, **preview)
