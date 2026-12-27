"""Unity FBX export. Used by finish.py, or alone:  blender -b output/M4A1.blend -P export_unity.py

The whole hierarchy is converted to Y-up / muzzle +Z on temporary copies first, so every node in the
FBX has rotation 0 and scale 1 (Blender's own "apply transform" option breaks nested parts)."""
import bpy, os, sys
from mathutils import Matrix, Vector
sys.path.append(os.path.join(bpy.utils.system_resource('SCRIPTS'), "addons_core"))
from io_scene_fbx import export_fbx_bin
_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
C = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))       # (x, y, z) -> (x, z, -y)

class _Op:                                                                 # the exporter only needs report()
    def report(self, kind, msg): print("FBX", kind, msg)

def export_unity(name, objs, root_name):
    """objs whose parent is not in objs are placed under a root node at the rifle origin"""
    bpy.context.view_layer.update()
    tmp = bpy.data.collections.new("fbx_tmp"); bpy.context.scene.collection.children.link(tmp)
    names = {o: o.name for o in objs}; copies = {}
    for o in objs: o.name = "zz_" + names[o]                               # free the clean names for the copies
    for o in objs:
        c = o.copy(); c.name = names[o]; c.parent = None
        if o.type == 'MESH':
            c.data = o.data.copy(); c.data.transform(C)
        tmp.objects.link(c); copies[o] = c
    root = next((copies[o] for o in objs if names[o] == root_name), None)
    if root is None:
        root = bpy.data.objects.new(root_name, None); tmp.objects.link(root)
    world = {o: o.matrix_world.translation.copy() for o in objs}
    for o, c in copies.items():
        c.matrix_parent_inverse = Matrix(); c.rotation_euler = (0, 0, 0); c.scale = (1, 1, 1)
        if c is root: c.location = (0, 0, 0); continue
        inside = o.parent in copies
        c.parent = copies[o.parent] if inside else root
        c.location = C.to_3x3() @ (world[o] - (world[o.parent] if inside else Vector()))
    bpy.ops.object.select_all(action='DESELECT')
    new = set(copies.values()) | {root}
    for c in new: c.hide_set(False); c.select_set(True)
    bpy.context.view_layer.objects.active = root; bpy.context.view_layer.update()
    export_fbx_bin.save(_Op(), bpy.context, filepath=os.path.join(_OUT, name + ".fbx"), use_selection=True,
        global_matrix=Matrix(), axis_up='Y', axis_forward='-Z', global_scale=1.0, apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_ALL', object_types={'MESH', 'EMPTY'}, bake_space_transform=False,
        mesh_smooth_type='OFF', use_tspace=True, use_mesh_modifiers=True, add_leaf_bones=False, bake_anim=False, path_mode='STRIP')
    for c in new:
        me = c.data; bpy.data.objects.remove(c)
        if me: bpy.data.meshes.remove(me)
    bpy.data.collections.remove(tmp)
    for o in objs: o.name = names[o]

def export_all():
    export_unity("M4A1", list(bpy.data.collections["M4A1"].objects), "M4A1_Root")
    export_unity("M4A1_Kit2", list(bpy.data.collections["M4A1_Kit2"].objects), "M4A1_Kit2_Root")

if __name__ == "__main__": export_all()
