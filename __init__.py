# Move the selected objects to 0 on the Z plane.
# Considers the lowest selected vertex to be the desired base.
# Moves all objects by the amount required to preserve their relative positions.

import bpy


class ObjectZplaneZero(bpy.types.Operator):
    bl_idname = "object.zplane_zero"
    bl_label = "Move to Z Plane Zero"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        selected = list(bpy.context.selected_objects)
        mesh_objects = [obj for obj in selected if obj.type == "MESH"]

        if not mesh_objects:
            return {"CANCELLED"}

        # Find the lowest evaluated vertex in world coordinates.
        depsgraph = context.evaluated_depsgraph_get()
        min_z = float("inf")

        for obj in mesh_objects:
            evaluated = obj.evaluated_get(depsgraph)
            mesh = evaluated.to_mesh()

            try:
                for vertex in mesh.vertices:
                    world_co = evaluated.matrix_world @ vertex.co
                    min_z = min(min_z, world_co.z)
            finally:
                evaluated.to_mesh_clear()

        if min_z == float("inf"):
            raise RuntimeError("No mesh vertices found.")

        # Move only selected objects without a selected parent.
        # This avoids moving children twice.
        selected_set = set(selected)
        roots = []

        for obj in selected:
            parent = obj.parent

            while parent is not None and parent not in selected_set:
                parent = parent.parent

            if parent is None:
                roots.append(obj)

        offset = -min_z

        for obj in roots:
            matrix = obj.matrix_world.copy()
            matrix.translation.z += offset
            obj.matrix_world = matrix

        context.view_layer.update()

        message = f"Lowest Z: {min_z:.6f} | Applied Z offset: {offset:.6f}"
        print(message)

        def show_result(self, context):
            self.layout.label(text=message)

        context.window_manager.popup_menu(
            show_result, title="Model repositioned", icon="INFO"
        )

        return {"FINISHED"}


addon_keymaps = []


def register():
    bpy.utils.register_class(ObjectZplaneZero)

    kc = bpy.context.window_manager.keyconfigs.addon
    if kc is None:
        return

    operator_ids = {
        ObjectZplaneZero.bl_idname,
    }

    for km in kc.keymaps:
        for kmi in list(km.keymap_items):
            if kmi.idname in operator_ids:
                km.keymap_items.remove(kmi)

    km = kc.keymaps.new(name="Object Mode", space_type="EMPTY")
    kmi = km.keymap_items.new(ObjectZplaneZero.bl_idname, "L", "PRESS")
    addon_keymaps.append((km, kmi))


def unregister():
    for km, kmi in addon_keymaps:
        km.keymap_items.remove(kmi)
    addon_keymaps.clear()
    bpy.utils.unregister_class(ObjectZplaneZero)


if __name__ == "__main__":
    register()
