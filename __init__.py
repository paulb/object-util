# Move the selected objects to 0 on the Z plane.
# Considers the lowest selected vertex to be the desired base.
# Moves all objects by the amount required to preserve their relative positions.

import bpy


from actions.object_zplane_zero import *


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
