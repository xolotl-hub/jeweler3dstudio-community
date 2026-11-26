"""Jeweler 3D Community - Left Toolbar (T-Panel) WorkSpaceTools."""

import bpy
_HAS_TOOL = isinstance(getattr(bpy.types, "WorkSpaceTool", None), type)
if _HAS_TOOL:
    class J3DComm_WT_gem_tool(bpy.types.WorkSpaceTool):
        bl_space_type = "VIEW_3D"
        bl_context_mode = "OBJECT"
        bl_idname = "j3d_community.tool_gem"
        bl_label = "J3D Gems & Ring"
        bl_icon = "ops.mesh.primitive_cube_add_gizmo"
        bl_widget = None
        bl_keymap = ()
        def draw_settings(context, layout, tool):
            layout.operator("j3d_community.add_gem", text="Add Gem", icon="MESH_ICOSPHERE")
            layout.operator("j3d_community.radial_gem_array", text="Radial Array", icon="OUTLINER_OB_POINTCLOUD")
            layout.operator("j3d_community.create_ring_size", text="Ring Size", icon="MESH_CIRCLE")
            layout.operator("j3d_community.create_ring_profile", text="Ring Shank", icon="MESH_TORUS")

    class J3DComm_WT_settings_tool(bpy.types.WorkSpaceTool):
        bl_space_type = "VIEW_3D"
        bl_context_mode = "OBJECT"
        bl_idname = "j3d_community.tool_settings"
        bl_label = "J3D Prongs & Cutters"
        bl_icon = "ops.generic.cursor"
        bl_widget = None
        bl_keymap = ()
        def draw_settings(context, layout, tool):
            layout.operator("j3d_community.add_prongs", text="Add Prongs", icon="MOD_SOLIDIFY")
            layout.operator("j3d_community.readjust_prongs", text="Readjust", icon="FILE_REFRESH")
            layout.operator("j3d_community.add_cutter_to_gem", text="Add Seat Cutter", icon="MOD_BOOLEAN")
    tools = (J3DComm_WT_gem_tool, J3DComm_WT_settings_tool)
else:
    tools = ()

def register() -> None:
    if not _HAS_TOOL or not hasattr(bpy.utils, "register_tool"):
        return
    for idx, tool_cls in enumerate(tools):
        try:
            bpy.utils.register_tool(tool_cls, after={"builtin.measure"} if idx == 0 else {tools[idx - 1].bl_idname}, separator=(idx == 0), group=(idx == 0))
        except Exception:
            pass

def unregister() -> None:
    if not _HAS_TOOL or not hasattr(bpy.utils, "unregister_tool"):
        return
    for tool_cls in reversed(tools):
        try:
            bpy.utils.unregister_tool(tool_cls)
        except Exception:
            pass
