# Move the selected objects to 0 on the Z plane.
# Considers the lowest selected vertex to be the desired base.
# Moves all objects by the amount required to preserve their relative positions.

import bpy


from actions.object_zplane_zero import *
from actions.object_local_orientation import *


addon_keymaps = []


def clear_keymap():
    operator_ids = {
        ObjectZplaneZero.bl_idname,
    }
    for km in kc.keymaps:
        for kmi in list(km.keymap_items):
            if kmi.idname in operator_ids:
                km.keymap_items.remove(kmi)


def register():
    bpy.utils.register_class(ObjectZplaneZero)

    kc = bpy.context.window_manager.keyconfigs.addon
    if kc is None:
        return

    km, kmi = ObjectZplaneZero.register_key_command
    addon_keymaps.append((km, kmi))
    km, kmi = ObjectLocalOrientation.register_key_command
    addon_keymaps.append((km, kmi))


def unregister():
    for km, kmi in addon_keymaps:
        km.keymap_items.remove(kmi)
    addon_keymaps.clear()
    bpy.utils.unregister_class(ObjectZplaneZero)


if __name__ == "__main__":
    register()
