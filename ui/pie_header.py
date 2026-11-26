"""Jeweler 3D Community - 3D Viewport Header Menu & Quick Pie Menu (Shift+J)."""
import bpy

_HAS_MENU = isinstance(getattr(bpy.types, "Menu", None), type)
_addon_keymaps: list = []

def _draw_j3d_header_menu(self, context) -> None:
    if getattr(context, "mode", "OBJECT") == "OBJECT":
        self.layout.menu("VIEW3D_MT_j3d_community_header_menu", text="Jeweler 3D")

if _HAS_MENU:
    class VIEW3D_MT_j3d_community_header_menu(bpy.types.Menu):
        bl_label = "Jeweler 3D"
        bl_idname = "VIEW3D_MT_j3d_community_header_menu"
        def draw(self, context) -> None:
            layout = self.layout
            layout.operator("j3d_community.setup_workspace", text="Jeweler Workspace", icon="WORKSPACE")
            layout.separator()
            layout.operator("j3d_community.create_ring_size", text="Ring Size", icon="MESH_CIRCLE")
            layout.operator("j3d_community.create_ring_profile", text="Ring Shank (Profile)", icon="MESH_TORUS")
            layout.operator("j3d_community.add_gem", text="Add Gem", icon="MESH_ICOSPHERE")
            layout.operator("j3d_community.radial_gem_array", text="Radial Gem Array", icon="OUTLINER_OB_POINTCLOUD")
            layout.separator()
            layout.operator("j3d_community.add_prongs", text="Add Prongs", icon="MOD_SOLIDIFY")
            layout.operator("j3d_community.readjust_prongs", text="Readjust Prongs", icon="FILE_REFRESH")
            layout.operator("j3d_community.add_cutter_to_gem", text="Add Seat Cutter", icon="MOD_BOOLEAN")

    class VIEW3D_MT_j3d_community_pie(bpy.types.Menu):
        bl_label = "Jeweler 3D Quick Pie"
        bl_idname = "VIEW3D_MT_j3d_community_pie"
        def draw(self, context) -> None:
            pie = self.layout.menu_pie()
            pie.operator("j3d_community.add_gem", text="Add Gem", icon="MESH_ICOSPHERE")
            pie.operator("j3d_community.add_prongs", text="Add Prongs", icon="MOD_SOLIDIFY")
            pie.operator("j3d_community.readjust_prongs", text="Readjust Prongs", icon="FILE_REFRESH")
            pie.operator("j3d_community.add_cutter_to_gem", text="Add Seat Cutter", icon="MOD_BOOLEAN")
            pie.operator("j3d_community.create_ring_profile", text="Ring Shank", icon="MESH_TORUS")
            pie.operator("j3d_community.create_ring_size", text="Ring Size", icon="MESH_CIRCLE")
            pie.operator("j3d_community.setup_workspace", text="Jeweler Workspace", icon="WORKSPACE")

    classes = (VIEW3D_MT_j3d_community_header_menu, VIEW3D_MT_j3d_community_pie)
else:
    classes = ()

def register() -> None:
    if not _HAS_MENU:
        return
    for cls in classes:
        bpy.utils.register_class(cls)
    editor_menus = getattr(bpy.types, "VIEW3D_MT_editor_menus", None)
    if editor_menus is not None and hasattr(editor_menus, "append"):
        editor_menus.append(_draw_j3d_header_menu)
    wm = getattr(getattr(bpy, "context", None), "window_manager", None)
    kc = getattr(getattr(wm, "keyconfigs", None), "addon", None) if wm else None
    if kc is not None:
        try:
            km = kc.keymaps.new(name="3D View", space_type="VIEW_3D")
            kmi = km.keymap_items.new("wm.call_menu_pie", type="J", value="PRESS", shift=True)
            kmi.properties.name = "VIEW3D_MT_j3d_community_pie"
            _addon_keymaps.append((km, kmi))
        except Exception:
            pass

def unregister() -> None:
    for km, kmi in reversed(_addon_keymaps):
        try:
            km.keymap_items.remove(kmi)
        except Exception:
            pass
    _addon_keymaps.clear()
    editor_menus = getattr(bpy.types, "VIEW3D_MT_editor_menus", None)
    if editor_menus is not None and hasattr(editor_menus, "remove"):
        try:
            editor_menus.remove(_draw_j3d_header_menu)
        except Exception:
            pass
    for cls in reversed(classes):
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass
