"""
Optional quality outputs for the procedural species models, next to the normal map model.

nh_model.run() calls this when any of these flags follow "--" on the command line:

  --lods            also export <Model>_LOD1.fbx and <Model>_LOD2.fbx (decimated copies, same
                    bounds and vertex colours; the game swaps them in by distance)
  --bake            bake surface detail into a tangent-space normal map <Model>_N.png, for the
                    map model's second UV channel ("Detail")
  --hero            also export <Model>_Hero.fbx: the map model subdivided once (smoother
                    silhouette, capped at 20k-60k triangles) for close-ups (encyclopedia, store shots)
  --quality         LODs + normal map, plus the hero model where quality.json says "hero": true
  --detail <style>  surface detail baked into the normal map: skin, scales, shell, none, or for the
                    big mammals wrinkle (elephants, hippos: a network of deep cracks, rings round
                    legs and trunk), hide (rhinos: heavy folds over pebbly tubercles) or fur (bison,
                    mammoths, shaggy coats: strands hanging in clumps)
  --map-size <px>   normal map size
                    (--detail, --map-size and the hero flag default to quality.json per model)
  --out <dir>       write everything here instead of Assets/Resources/Models/Species
  --compare <png>   render base / normal-mapped / hero / LOD1 / LOD2 side by side

The surface detail exists only in the bake source: the map model is subdivided twice, displaced
with the chosen pattern, and baked back onto the map model. So the map model keeps its triangle
count and gains the look of scales, wrinkles or growth lines.

UV channels: channel 0 stays the jaw hinge ("Jaw", nh_model.mark_jaw) or, on models without a
marked jaw, a zero placeholder ("Pad") so the detail UVs always land in channel 1. A zero
channel 0 is harmless: the shader only opens the jaw on vertices whose colour alpha marks them.
"""

import math
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, noise

FLAGS = ("--lods", "--bake", "--hero", "--quality", "--compare")
STYLES = ("skin", "scales", "shell", "none", "wrinkle", "hide", "fur")

LOD_RATIOS = (0.35, 0.12)       # of LOD0's triangles
LOD_MIN_TRIS = (400, 150)       # never decimate below these
LOD_SKIP_UNDER = 1200           # models this light get no LODs (nothing to gain)
HERO_MIN_TRIS, HERO_MAX_TRIS = 20000, 60000  # hero = LOD0 x 2.5, within these


class Options:
    """--quality = LODs + normal map, plus the hero model for models quality.json marks as heroes."""

    def __init__(self, argv, name=None):
        conf = _config(name)
        allq = "--quality" in argv
        self.lods = allq or "--lods" in argv
        self.bake = allq or "--bake" in argv
        self.hero = "--hero" in argv or (allq and bool(conf.get("hero")))
        self.detail = _value(argv, "--detail", conf.get("detail", "skin"))
        if self.detail not in STYLES:
            raise SystemExit(f"--detail must be one of {STYLES}")
        self.map_size = int(_value(argv, "--map-size", conf.get("mapSize", 512)))
        self.compare = _value(argv, "--compare", None)
        self.any = self.lods or self.bake or self.hero or self.compare is not None


def _config(name):
    import json
    path = Path(__file__).with_name("quality.json")
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return {**data.get("default", {}), **data.get("models", {}).get(name, {})}


def _value(argv, flag, default):
    return argv[argv.index(flag) + 1] if flag in argv else default


def tris(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


# ---------------------------------------------------------------- UVs

def prepare(obj, opts):
    """Before the map model is exported: give it the detail UVs (channel 1) a normal map needs."""
    if not (opts.bake or opts.hero):
        return
    mesh = obj.data
    if len(mesh.uv_layers) == 0:
        pad = mesh.uv_layers.new(name="Pad")
        for d in pad.data:
            d.uv = (0.0, 0.0)
    detail = mesh.uv_layers.new(name="Detail")
    mesh.uv_layers.active = detail
    _select_only(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.004, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    _detail_into_uv0(mesh)
    # channel 0 stays the jaw for rendering and export order
    mesh.uv_layers.active_index = len(mesh.uv_layers) - 1
    for i, layer in enumerate(mesh.uv_layers):
        layer.active_render = layer.name == "Detail"


def _detail_into_uv0(mesh):
    """Unity builds the tangents the detail normal map is read with (MikkTSpace on import) from
    uv0, not from the detail UVs. With a constant uv0 (the zero "Pad", or the jaw hinge) every
    triangle is degenerate and the tangent falls back to object X: the baked detail was read in a
    frame unrelated to the bake, and on faces whose normal is +-X (sails, crests, whorls, any
    flat part in the midline plane) the tangent lies along the normal, the shader's Gram-Schmidt
    gives a zero vector and the face rendered black. So uv0 carries the detail UVs too, except on
    the jaw (vertex alpha 0.45..0.995, the only vertices whose uv0 the shader reads as the hinge;
    nh_model.jaw_hinge finds the hinge there)."""
    uv0, detail = mesh.uv_layers[0], mesh.uv_layers.get("Detail")
    if detail is None or uv0 == detail:
        return
    n = len(mesh.loops)
    src = [0.0] * (2 * n)
    dst = [0.0] * (2 * n)
    detail.data.foreach_get("uv", src)
    uv0.data.foreach_get("uv", dst)
    col = mesh.color_attributes.get("Col")
    jaw = uv0.name == "Jaw" and col is not None and col.domain == "CORNER"
    for i in range(n):
        if jaw and 0.44 <= col.data[i].color[3] <= 0.996:
            continue
        dst[2 * i], dst[2 * i + 1] = src[2 * i], src[2 * i + 1]
    uv0.data.foreach_set("uv", dst)


def _select_only(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


# ---------------------------------------------------------------- copies

def _copy(obj, name):
    dup = obj.copy()
    dup.data = obj.data.copy()
    dup.name = name
    bpy.context.scene.collection.objects.link(dup)
    return dup


def _apply_modifiers(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(dg), preserve_all_data_layers=True,
                                           depsgraph=dg)
    old = obj.data
    obj.modifiers.clear()
    obj.data = mesh
    bpy.data.meshes.remove(old)


def _crease_hard_edges(obj):
    """Crease the edges of flat-shaded faces (eyes, teeth, claws, plates) so subdivision keeps
    them crisp instead of melting them."""
    mesh = obj.data
    attr = mesh.attributes.get("crease_edge") or mesh.attributes.new("crease_edge", "FLOAT", "EDGE")
    hard = set()
    for p in mesh.polygons:
        if not p.use_smooth:
            hard.update(p.edge_keys)
    for e in mesh.edges:
        attr.data[e.index].value = 1.0 if tuple(sorted(e.vertices)) in hard else 0.0


def subdivided(obj, name, levels):
    dup = _copy(obj, name)
    _crease_hard_edges(dup)
    mod = dup.modifiers.new("subd", "SUBSURF")
    mod.levels = mod.render_levels = levels
    mod.uv_smooth = "NONE"           # keep the detail UVs mapping the same surface as LOD0
    mod.boundary_smooth = "ALL"
    mod.use_creases = True
    _apply_modifiers(dup)
    for p in dup.data.polygons:
        p.use_smooth = True if p.use_smooth else False
    return dup


def decimated(obj, name, ratio, min_tris):
    dup = _copy(obj, name)
    n = tris(obj)
    mod = dup.modifiers.new("dec", "DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.ratio = max(ratio, min_tris / max(n, 1))
    mod.use_symmetry = True
    mod.symmetry_axis = "X"
    mod.use_collapse_triangulate = True
    _apply_modifiers(dup)
    return dup


# ---------------------------------------------------------------- surface detail

def _smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


# scales: cells per model size (each ~1/110 of the longest side), and how far the cell points
# may wander from a regular lattice (1 = fully random, as noise.voronoi: cells of very mixed size)
SCALE_FREQ = 110.0
SCALE_JITTER = 0.55


def _scale_heights(cos, size):
    """Small, flat, even scales (numpy): a jittered-lattice Voronoi. Each scale is a flat plate
    with a barely domed middle and rounded edges, divided by narrow grooves; no noise on top (the
    old pattern, random Voronoi cells of mixed size with peaked domes plus fine noise, sampled
    too sparsely by the bake mesh, read as warts in close-ups)."""
    import numpy as np
    p = np.asarray(cos, dtype=np.float64).reshape(-1, 3) / size * SCALE_FREQ
    base = np.floor(p)
    f1 = np.full(len(p), 9.0)
    f2 = np.full(len(p), 9.0)
    k = np.array([127.1, 311.7, 74.7])
    for ox in (-1, 0, 1):
        for oy in (-1, 0, 1):
            for oz in (-1, 0, 1):
                c = base + (ox, oy, oz)
                h = np.stack([np.sin(c @ np.roll(k, r) + 17.0 * r) * 43758.5453 for r in range(3)], 1)
                h -= np.floor(h)
                d = np.linalg.norm(p - (c + 0.5 + SCALE_JITTER * (h - 0.5)), axis=1)
                f2 = np.where(d < f1, f1, np.minimum(f2, d))
                f1 = np.minimum(f1, d)
    edge = f2 - f1                                   # 0 on the borders between scales
    t = np.clip(edge / 0.24, 0.0, 1.0)
    plate = t * t * (3 - 2 * t)                      # flat top, rounded rim, narrow groove
    dome = 0.15 * (1.0 - np.clip(f1 / 0.8, 0.0, 1.0))
    h = 0.75 * plate + dome
    return h - h.mean()


def _shell_masks(high, low, size):
    """Where growth lines may show, per vertex of the bake source: 0 on thin or small parts
    (arms, tentacles, legs, flaps, spines: thickness measured by a ray through the map model) and
    on broad smooth carapace (low curvature), 1 on thick, curved shell. Also a thickness-only mask
    for the fine pitting."""
    from mathutils.bvhtree import BVHTree
    from mathutils.kdtree import KDTree
    lm = low.data
    tree = BVHTree.FromPolygons([v.co for v in lm.vertices], [p.vertices for p in lm.polygons])
    lim = size * 0.25
    thick = []
    for v in lm.vertices:
        n = v.normal
        loc, _n, _i, dist = tree.ray_cast(v.co - n * size * 1e-4, -n, lim)
        thick.append(dist / size if loc is not None else 0.25)
    # curvature: mean bend of the normal per unit length to the neighbours, in 1/size
    bend = [0.0] * len(lm.vertices)
    cnt = [0] * len(lm.vertices)
    for e in lm.edges:
        a, b = e.vertices
        va, vb = lm.vertices[a], lm.vertices[b]
        ln = (va.co - vb.co).length
        if ln < 1e-9:
            continue
        k = math.acos(max(-1.0, min(1.0, va.normal.dot(vb.normal)))) / ln * size
        bend[a] += k
        bend[b] += k
        cnt[a] += 1
        cnt[b] += 1
    curv = [b / c if c else 0.0 for b, c in zip(bend, cnt)]
    kd = KDTree(len(lm.vertices))
    for v in lm.vertices:
        kd.insert(v.co, v.index)
    kd.balance()
    lines, pits = [], []
    for v in high.data.vertices:
        _co, i, _d = kd.find(v.co)
        solid = _smoothstep(0.035, 0.09, thick[i])
        curved = _smoothstep(4.0, 12.0, curv[i])
        lines.append(solid * curved)
        pits.append(solid)
    return lines, pits


def displace(obj, style, low=None):
    """Pushes the (densely subdivided) bake source in and out along its normals. low: the map
    model it was subdivided from (shell: measures thickness and curvature there)."""
    if style == "none":
        return
    mesh = obj.data
    size = max(obj.dimensions)
    amp = size * 0.0028
    soft = set()
    for p in mesh.polygons:
        if p.use_smooth:
            soft.update(p.vertices)
    mesh.calc_loop_triangles()
    normals = [v.normal.copy() for v in mesh.vertices]
    if style == "scales":
        cos = [0.0] * (3 * len(mesh.vertices))
        mesh.vertices.foreach_get("co", cos)
        heights = _scale_heights(cos, size)
    elif style == "shell":
        line_w, pit_w = _shell_masks(obj, low if low is not None else obj, size)
    bare = set()  # wrinkle/fur: leave tusks and horns (vertex alpha < 0.2) smooth
    col = mesh.color_attributes.get("Col") if style in ("wrinkle", "fur") else None
    if col is not None and col.domain == "CORNER":
        for loop in mesh.loops:
            if col.data[loop.index].color[3] < 0.2:
                bare.add(loop.vertex_index)
    height = max(obj.dimensions.z, 1e-6)
    for v in mesh.vertices:
        if v.index not in soft or v.index in bare:
            continue
        p = v.co / size
        if style == "scales":
            h = 0.7 * heights[v.index]
        elif style == "shell":
            # faint, narrow growth lines (grooves, not broad sine bands) on thick curved shell
            # only, over fine shallow pitting; nothing on thin soft parts or smooth carapace
            ring = math.sin(p.y * 2 * math.pi * 40.0 + 2.0 * noise.noise(p * 8.0))
            lines = -_smoothstep(0.55, 1.0, ring) * line_w[v.index]
            d, _pts = noise.voronoi(p * 90.0, distance_metric="DISTANCE", exponent=2.0)
            pits = -_smoothstep(0.3, 0.0, d[0]) * pit_w[v.index]
            h = 0.16 * lines + 0.18 * pits + 0.05 * noise.noise(p * 30.0)
        elif style == "wrinkle":
            # elephant skin: a fine network of shallow cracks (small cells, thin grooves, fading in
            # smoother patches) over soft broad folds, crossed by wavy horizontal creases - the
            # zero lines of a vertically squashed noise - that deepen on the upright parts (legs,
            # trunk) and toward the ground, where they become the rings round the legs
            warp = p + Vector((noise.noise(p * 9.0), noise.noise(p * 9.0 + Vector((5.2, 1.3, 0))), 0.0)) * 0.01
            d, _pts = noise.voronoi(Vector((warp.x, warp.y, warp.z * 0.8)) * 75.0, distance_metric="DISTANCE", exponent=2.5)
            cracks = -_smoothstep(0.09, 0.0, d[1] - d[0])
            patch = 0.4 + 0.6 * _smoothstep(-0.35, 0.35, noise.noise(p * 5.0 + Vector((0, 0, 7.3))))
            upright = 1.0 - abs(normals[v.index].z)
            low = _smoothstep(0.55, 0.30, v.co.z / height)
            c = abs(noise.noise(Vector((warp.x * 7.0, warp.y * 7.0, warp.z * 70.0)) + Vector((2.7, 0, 0))))
            creases = -_smoothstep(0.14, 0.0, c) * upright * upright * (0.55 + 0.75 * low)
            folds = noise.fractal(p * 6.0, 1.0, 2.0, 2, noise_basis="PERLIN_ORIGINAL")
            h = 0.3 * folds + 0.65 * patch * cracks + 1.1 * creases + 0.35
            h += 0.06 * noise.noise(p * 400.0)
            h *= 1.3
        elif style == "hide":
            # thick rhino hide: a network of fine creases dividing the skin into small polygonal
            # plates, each covered in domed tubercles (the big folds are in the geometry: random
            # big folds here read as plates of lumpy noise)
            warp = p + Vector((noise.noise(p * 11.0), noise.noise(p * 11.0 + Vector((4.7, 2.1, 0))), 0.0)) * 0.01
            d, _pts = noise.voronoi(warp * 60.0, distance_metric="DISTANCE", exponent=2.5)
            net = -_smoothstep(0.09, 0.0, d[1] - d[0])
            d, _pts = noise.voronoi(warp * 140.0, distance_metric="DISTANCE", exponent=2.5)
            fine = -_smoothstep(0.07, 0.0, d[1] - d[0])
            d, _pts = noise.voronoi(p * 260.0, distance_metric="DISTANCE", exponent=2.5)
            pebbles = _smoothstep(0.0, 0.3, d[1] - d[0]) * (1.0 - 0.6 * min(d[0], 1.0))
            upright = 1.0 - abs(normals[v.index].z)
            ring = math.sin(p.z * 2 * math.pi * 60.0 + 2.5 * noise.noise(p * 10.0))
            rings = -_smoothstep(0.6, 1.0, ring) * upright ** 3   # horizontal creases on legs, neck sides
            h = 0.9 * net + 0.45 * fine + 0.45 * pebbles + 0.5 * rings + 0.15 * noise.fractal(p * 20.0, 1.0, 2.0, 2)
            h *= 1.3
        elif style == "fur":
            # a coat: fine strands running down (stretched noise), gathered into clumps and locks
            n = normals[v.index]
            # (strands a few texels wide at 1024 px: finer ones alias into a speckled noise)
            across = Vector((p.x, p.y, p.z * 0.08))  # stretched along the hang of the hair
            strands = noise.noise(across * 160.0)
            d, _pts = noise.voronoi(Vector((p.x * 32.0, p.y * 32.0, p.z * 5.0)), distance_metric="DISTANCE", exponent=2.0)
            clumps = _smoothstep(0.0, 0.35, d[1] - d[0]) - 0.5
            flat_top = abs(n.z)  # on the back the hair lies along the body instead
            along = Vector((p.x * 150.0, p.y * 12.0, p.z * 150.0))
            strands = strands * (1.0 - flat_top) + noise.noise(along) * flat_top
            h = 0.55 * strands + 0.8 * clumps + 0.3 * noise.fractal(p * 16.0, 1.0, 2.0, 2)
            h *= 1.4
        else:  # skin: soft folds plus fine creases
            folds = noise.fractal(p * 18.0, 1.0, 2.0, 3, noise_basis="PERLIN_ORIGINAL")
            creases = -abs(noise.noise(p * 75.0, noise_basis="PERLIN_ORIGINAL"))
            pores = noise.noise(p * 400.0)
            h = 0.5 * folds + 0.9 * (creases + 0.35) + 0.12 * pores
        v.co += normals[v.index] * (h * amp)
    mesh.update()


# ---------------------------------------------------------------- bake

def _bake_levels(obj, style):
    """Subdivision levels of the bake source: 2, or 3 for scales when 2 would leave fewer than
    ~7 vertices across a scale (the grooves then alias into lumps), within ~1.6M triangles."""
    if style != "scales" or tris(obj) * 64 > 1_600_000:
        return 2
    me = obj.data
    edge = sum((me.vertices[e.vertices[0]].co - me.vertices[e.vertices[1]].co).length
               for e in me.edges) / max(len(me.edges), 1)
    cell = max(obj.dimensions) / SCALE_FREQ
    return 3 if edge / 4.0 > cell / 7.0 else 2


def bake_normal_map(low, high, path, size):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 4
    bake = scene.render.bake
    bake.use_selected_to_active = True
    span = max(low.dimensions)
    bake.cage_extrusion = span * 0.012
    bake.max_ray_distance = span * 0.04
    bake.normal_space = "TANGENT"
    bake.margin = 6
    bake.margin_type = "EXTEND"

    img = bpy.data.images.new(Path(path).stem, size, size, alpha=False, float_buffer=False)
    img.colorspace_settings.name = "Non-Color"
    img.generated_color = (0.5, 0.5, 1.0, 1.0)
    mat = low.data.materials[0]
    nt = mat.node_tree
    node = nt.nodes.new("ShaderNodeTexImage")
    node.image = img
    for n in nt.nodes:
        n.select = False
    node.select = True
    nt.nodes.active = node

    bpy.ops.object.select_all(action="DESELECT")
    high.select_set(True)
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    bpy.ops.object.bake(type="NORMAL")

    img.filepath_raw = str(path)
    img.file_format = "PNG"
    img.save()
    nt.nodes.remove(node)
    return img


def use_normal_map(obj, img, strength=1.0):
    """Wire a baked normal map into obj's material (for previews)."""
    mat = obj.data.materials[0]
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "Detail"
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.uv_map = "Detail"
    nm.inputs["Strength"].default_value = strength
    nt.links.new(uv.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])


def _own_material(obj):
    """Copies don't share material edits with the original."""
    if obj.data.materials:
        obj.data.materials[0] = obj.data.materials[0].copy()


# ---------------------------------------------------------------- main entry

def extras(obj, name, out_dir, opts, export_fbx):
    """After the map model is exported: LODs, hero model, normal map; returns {label: obj} for
    the comparison render (the caller deletes nothing; everything stays in the scene hidden)."""
    variants = {}
    n0 = tris(obj)
    report = [f"{name}: LOD0 {n0} tris"]

    if opts.compare:
        base = _copy(obj, name + "_Base")
        _own_material(base)
        variants["base"] = base

    if opts.lods and n0 >= LOD_SKIP_UNDER:
        for i, (ratio, floor) in enumerate(zip(LOD_RATIOS, LOD_MIN_TRIS), 1):
            lod = decimated(obj, f"{name}_LOD{i}", ratio, floor)
            for layer in lod.data.uv_layers:
                layer.active_render = layer.name == "Detail"
            report.append(f"LOD{i} {export_fbx(lod, f'{name}_LOD{i}', out_dir)} tris")
            variants[f"lod{i}"] = lod
    elif opts.lods:
        report.append(f"no LODs (under {LOD_SKIP_UNDER} tris)")

    hero = None
    if opts.hero:
        hero = subdivided(obj, f"{name}_Hero", 1)
        target = min(HERO_MAX_TRIS, max(HERO_MIN_TRIS, int(n0 * 2.5)))
        if tris(hero) > target:
            capped = decimated(hero, f"{name}_HeroCapped", target / tris(hero), 0)
            bpy.data.objects.remove(hero)
            capped.name = f"{name}_Hero"
            hero = capped
        _own_material(hero)
        report.append(f"Hero {export_fbx(hero, f'{name}_Hero', out_dir)} tris")
        variants["hero"] = hero

    img = None
    if opts.bake:
        high = subdivided(obj, name + "_High", _bake_levels(obj, opts.detail))
        displace(high, opts.detail, obj)
        img = bake_normal_map(obj, high, Path(out_dir) / f"{name}_N.png", opts.map_size)
        report.append(f"normal map {opts.map_size}px ({opts.detail}) from {tris(high)} tris")
        bpy.data.objects.remove(high)
        for target in [o for o in (obj, hero, variants.get("lod1"), variants.get("lod2")) if o]:
            if target is not obj:
                _own_material(target)
            use_normal_map(target, img)

    print(" | ".join(report))
    return variants


def compare(obj, variants, path, render_preview):
    """One image per variant from the same view, then a side-by-side sheet at `path`."""
    order = [("base", "no normal map"), ("map", "normal map"), ("hero", "hero"), ("lod1", "LOD1"), ("lod2", "LOD2")]
    shots = []
    everything = [obj] + list(variants.values())
    out = Path(path)
    for key, label in order:
        target = obj if key == "map" else variants.get(key)
        if target is None:
            continue
        for o in everything:
            o.hide_render = o is not target
        for o in [o for o in bpy.context.scene.objects if o.type in ("LIGHT", "CAMERA")]:
            bpy.data.objects.remove(o)
        shot = out.with_name(f"{out.stem}_{key}.png")
        render_preview(target, shot, views=((35, 20),), size=640)
        shots.append((label, out.with_name(f"{shot.stem}_0.png")))
    for o in everything:
        o.hide_render = False
    _sheet(shots, out)


def _sheet(shots, out):
    imgs = [(label, bpy.data.images.load(str(p))) for label, p in shots]
    w, h = imgs[0][1].size
    sheet = bpy.data.images.new("sheet", w * len(imgs), h)
    px = [0.0] * (w * len(imgs) * h * 4)
    for k, (_label, im) in enumerate(imgs):
        src = list(im.pixels)
        for y in range(h):
            row = (y * w * len(imgs) + k * w) * 4
            px[row:row + w * 4] = src[y * w * 4:(y + 1) * w * 4]
    sheet.pixels = px
    sheet.filepath_raw = str(out)
    sheet.file_format = "PNG"
    sheet.save()
    print("comparison:", out, "=", " | ".join(label for label, _ in shots))
