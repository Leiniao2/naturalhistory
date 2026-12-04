"""
Exports species models for viewing outside the game: .usdz (macOS Quick Look: select it in
Finder and press Space; also opens in AR on an iPhone) and .glb (Blender, online glTF viewers).

Reads the game's own files (Assets/Resources/Models/Species/<Model>.fbx, <Model>_N.png and,
with --hero, <Model>_Hero.fbx), bakes the vertex colours into a colour texture (both formats
need colour as an image), and wires in the detail normal map when the species has one.

Usage:
  blender --background --python tools/blender/export_preview.py -- <Model> [<Model> ...]
          [--out <dir>] [--hero] [--size <px>]
  e.g.  ... -- TyrannosaurusRex Dunkleosteus FlexicalymeneMeeki --hero

Output: <dir>/<Model>.usdz and .glb (and <Model>_Hero.*); default dir Build/previews, which
git ignores.
"""

import sys
from pathlib import Path

import bpy

REPO = Path(__file__).resolve().parents[2]
SPECIES = REPO / "Assets" / "Resources" / "Models" / "Species"


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opts = {"out": REPO / "Build" / "previews", "hero": False, "size": 1024, "models": []}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--out":
            opts["out"] = Path(argv[i + 1]); i += 2
        elif a == "--size":
            opts["size"] = int(argv[i + 1]); i += 2
        elif a == "--hero":
            opts["hero"] = True; i += 1
        else:
            opts["models"].append(a); i += 1
    return opts


def import_mesh(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(path))
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if len(meshes) > 1:
        bpy.ops.object.select_all(action="DESELECT")
        for o in meshes:
            o.select_set(True)
        bpy.context.view_layer.objects.active = meshes[0]
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active or meshes[0]
    for o in list(bpy.context.scene.objects):
        if o is not obj:
            bpy.data.objects.remove(o)
    return obj


def texture_uv(obj):
    """The detail UVs (channel 1) when the model has them, else a fresh unwrap."""
    uvs = obj.data.uv_layers
    if len(uvs) >= 2:
        layer = uvs[1]
    else:
        layer = uvs.new(name="Bake")
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(island_margin=0.004)
        bpy.ops.object.mode_set(mode="OBJECT")
    uvs.active = layer
    for l in uvs:
        l.active_render = l == layer
    return layer.name


def bake_colours(obj, uv_name, size, name):
    """Vertex colours -> image, through an emission bake."""
    col = obj.data.color_attributes[0].name if obj.data.color_attributes else None
    mat = bpy.data.materials.new(name + "_bake")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    if col:
        attr = nt.nodes.new("ShaderNodeVertexColor")
        attr.layer_name = col
        nt.links.new(attr.outputs["Color"], emit.inputs["Color"])
    img = bpy.data.images.new(name + "_color", size, size)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.nodes.active = tex
    obj.data.materials.clear()
    obj.data.materials.append(mat)

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 1
    scene.render.bake.use_selected_to_active = False
    scene.render.bake.margin = 8
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.bake(type="EMIT")
    img.pack()
    return img


def final_material(obj, colour, normal_path, uv_name, name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.6
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = uv_name
    ctex = nt.nodes.new("ShaderNodeTexImage")
    ctex.image = colour
    nt.links.new(uv.outputs["UV"], ctex.inputs["Vector"])
    nt.links.new(ctex.outputs["Color"], bsdf.inputs["Base Color"])
    if normal_path.exists():
        nimg = bpy.data.images.load(str(normal_path))
        nimg.colorspace_settings.name = "Non-Color"
        ntex = nt.nodes.new("ShaderNodeTexImage")
        ntex.image = nimg
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.uv_map = uv_name
        nt.links.new(uv.outputs["UV"], ntex.inputs["Vector"])
        nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.material_index = 0
    return normal_path.exists()


def export(obj, out_dir, name):
    out_dir.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    glb = out_dir / f"{name}.glb"
    bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB", use_selection=True,
                              export_texcoords=True, export_materials="EXPORT",
                              export_vertex_color="NONE")
    usdz = out_dir / f"{name}.usdz"
    bpy.ops.wm.usd_export(filepath=str(usdz), selected_objects_only=True, export_uvmaps=True,
                          export_normals=True, export_materials=True, generate_preview_surface=True,
                          export_textures_mode="NEW")
    return glb, usdz


def main():
    o = args()
    if not o["models"]:
        raise SystemExit("name at least one model, e.g. -- TyrannosaurusRex")
    for model in o["models"]:
        variants = [(model, SPECIES / f"{model}.fbx")]
        if o["hero"] and (SPECIES / f"{model}_Hero.fbx").exists():
            variants.append((f"{model}_Hero", SPECIES / f"{model}_Hero.fbx"))
        for name, fbx in variants:
            if not fbx.exists():
                print(f"[preview] {name}: no {fbx.name}")
                continue
            obj = import_mesh(fbx)
            uv = texture_uv(obj)
            colour = bake_colours(obj, uv, o["size"], name)
            has_normal = final_material(obj, colour, SPECIES / f"{model}_N.png", uv, name)
            glb, usdz = export(obj, o["out"], name)
            tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
            print(f"[preview] {name}: {tris} tris, normal map {'yes' if has_normal else 'no'} -> {usdz.name}, {glb.name}")


if __name__ == "__main__":
    main()
