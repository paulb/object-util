import bpy
from mathutils import Matrix


class ObjectLocalOrientation(bpy.types.Operator):
    def align_axes_to_object(obj):
        mesh = obj.data
        old = obj.matrix_world.copy()
        points = [old @ v.co for v in mesh.vertices]

        # Largest face gives the card's plane
        face = max(mesh.polygons, key=lambda p: p.area)
        verts = [points[i] for i in face.vertices]
        edges = [b - a for a, b in zip(verts, verts[1:] + verts[:1])]

        # Of the long sides, take the one closest to world X
        longest = max(e.length for e in edges)
        sides = [e.normalized() for e in edges if e.length > longest * 0.5]
        x = max(sides, key=lambda d: abs(d.x))
        if x.x < 0:
            x = -x

        other = max(sides, key=lambda d: x.cross(d).length)
        z = x.cross(other).normalized()
        if z.z < 0:
            z = -z
        y = z.cross(x)

        rotation = Matrix((x, y, z)).transposed().to_quaternion()
        location, _, scale = old.decompose()
        new = Matrix.LocRotScale(location, rotation, scale)

        children = [(c, c.matrix_world.copy()) for c in obj.children]
        mesh.transform(new.inverted() @ old, shape_keys=True)
        mesh.update()
        obj.matrix_world = new
        context.view_layer.update()
        for child, matrix in children:
            child.matrix_world = matrix

    def execute(self, context):
        for obj in context.selected_objects:
            if obj.type == "MESH" and obj.data.polygons:
                align_axes_to_object(obj)

        bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="MEDIAN")

        return {"FINISHED"}

    @staticmethod
    def register_key_command():
        km = kc.keymaps.new(name="Object Mode", space_type="EMPTY")
        kmi = km.keymap_items.new(ObjectLocalOrientation.bl_idname, ":", "PRESS")

        return km, kmi
