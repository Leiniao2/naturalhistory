# Renders a PLY with vertex colours (preview.py):
# blender --background --python render.py -- in.ply out.png [elev_deg] [azim_deg] [res]
import bpy, sys, math, mathutils
argv = sys.argv[sys.argv.index("--") + 1:]
src, out = argv[0], argv[1]
elev = float(argv[2]) if len(argv) > 2 else 25
azim = float(argv[3]) if len(argv) > 3 else -30
res = int(argv[4]) if len(argv) > 4 else 900
zoom = float(argv[5]) if len(argv) > 5 else 1.0
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.ply_import(filepath=src)
ob = bpy.context.selected_objects[0]
me = ob.data
# keep the custom normals from the file
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'VERTEX'; sh.show_shadows = True; sh.show_cavity = False; sh.show_specular_highlight = False
sc.display.shading.studio_light = 'Default'
sc.render.resolution_x = res; sc.render.resolution_y = int(res * 0.75)
sc.render.film_transparent = False
sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.75, 0.8, 0.85)
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0.8
bb = [ob.matrix_world @ mathutils.Vector(c) for c in ob.bound_box]
lo = mathutils.Vector([min(v[i] for v in bb) for i in range(3)]); hi = mathutils.Vector([max(v[i] for v in bb) for i in range(3)])
ctr = (lo + hi) / 2; rad = (hi - lo).length / 2
cam = bpy.data.cameras.new("c"); cam.lens = 50
co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
e, a = math.radians(elev), math.radians(azim)
d = rad / math.sin(math.radians(18)) * 1.05 / zoom
co.location = ctr + mathutils.Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * d
co.rotation_euler = (ctr - co.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
