"""Jeweler 3D Community - Properties Editor Inspector & Materials."""
import bpy
_HAS_PANEL = isinstance(getattr(bpy.types, "Panel", None), type)

def _in_j3d_workspace(context) -> bool:
    ws = getattr(context, "workspace", None) if context else None
    return ws is not None and getattr(ws, "name", "") == "Jeweler 3D"

if _HAS_PANEL:
    class OBJECT_PT_j3d_community_inspector(bpy.types.Panel):
        bl_label = "Jeweler 3D — Object Inspector"
        bl_idname = "OBJECT_PT_j3d_community_inspector"
        bl_space_type = "PROPERTIES"
        bl_region_type = "WINDOW"
        bl_context = "object"
        bl_options = {"DEFAULT_CLOSED"}
        @classmethod
        def poll(cls, context) -> bool:
            return _in_j3d_workspace(context) and getattr(context, "active_object", None) is not None
        def draw(self, context) -> None:
            layout = self.layout
            obj = context.active_object
            jtype = obj.get("j3d_type", "")
            if jtype == "GEM" or "gem" in obj.name.lower():
                box = layout.box()
                box.label(text=f"Gem: {obj.get('j3d_gem_cut', 'ROUND')}", icon="MESH_ICOSPHERE")
                col = layout.column(align=True)
                col.operator("j3d_community.add_prongs", text="Add Prongs", icon="MOD_SOLIDIFY")
                col.operator("j3d_community.add_cutter_to_gem", text="Add Seat Cutter", icon="MOD_BOOLEAN")
                col.operator("j3d_community.radial_gem_array", text="Radial Gem Array", icon="OUTLINER_OB_POINTCLOUD")
            elif jtype == "PRONGS":
                layout.operator("j3d_community.readjust_prongs", text="Readjust Prongs", icon="FILE_REFRESH")
            else:
                layout.operator("j3d_community.add_gem", text="Add Gem", icon="MESH_ICOSPHERE")

    classes = (OBJECT_PT_j3d_community_inspector,)
else:
    classes = ()

_MAT_CONTEXT_PANELS = ("EEVEE_MATERIAL_PT_context_material", "CYCLES_PT_context_material")

def _draw_j3d_materials(self, context) -> None:
    if not _in_j3d_workspace(context):
        return
    j3d = getattr(getattr(context, "scene", None), "j3d", None)
    if j3d is None:
        return
    outer = self.layout.box()
    outer.label(text="Jeweler 3D Materials", icon="MATERIAL")
    for prop, cat, lbl in (("material_metal_preset", "METAL", "Apply Metal"), ("material_gem_preset", "GEM", "Apply Gem")):
        row = outer.row(align=True)
        row.prop(j3d, prop, text=cat.title())
        op = row.operator("j3d_community.assign_material", text=lbl, icon="CHECKMARK")
        op.material_key = getattr(j3d, prop)
        op.category = cat

def register() -> None:
    for cls in classes:
        bpy.utils.register_class(cls)
    for name in _MAT_CONTEXT_PANELS:
        panel = getattr(bpy.types, name, None)
        if panel is not None and hasattr(panel, "append"):
            panel.append(_draw_j3d_materials)

def unregister() -> None:
    for name in _MAT_CONTEXT_PANELS:
        panel = getattr(bpy.types, name, None)
        if panel is not None and hasattr(panel, "remove"):
            try:
                panel.remove(_draw_j3d_materials)
            except Exception:
                pass
    for cls in reversed(classes):
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass
