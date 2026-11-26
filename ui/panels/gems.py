"""
Jeweler 3D Community - UI Gems Panels Module
Panel for Gemstone creation and cut previews.
"""

import bpy
from bpy.types import Panel, Context
from ...core.gems import (
    get_cut_enum_items,
    STONE_ITEMS,
    ELONGATED_CUTS,
    get_gem_size_preset_items,
    get_effective_gem_size,
    get_effective_gem_dim_y,
    calculate_carats,
    get_cut_preview_collection,
)


# ===================================================================
# PANEL: Gems (Main Header & Add Gem Subpanel)
# ===================================================================

class VIEW3D_PT_j3d_community_gems(Panel):
    bl_label = "Gems"
    bl_idname = "VIEW3D_PT_j3d_community_gems"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Jeweler 3D Community"

    def draw(self, context: Context) -> None:
        pass


class VIEW3D_PT_j3d_community_sub_gem_visor(Panel):
    bl_label = "Add Gem"
    bl_idname = "VIEW3D_PT_j3d_community_sub_gem_visor"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Jeweler 3D Community"
    bl_parent_id = "VIEW3D_PT_j3d_community_gems"

    def draw(self, context: Context) -> None:
        layout = self.layout
        j3d = context.scene.j3d
        col = layout.column(align=True)

        col.prop(j3d, "gem_cut", text="Cut")

        pcoll = get_cut_preview_collection()
        cut_key = j3d.gem_cut if (j3d.gem_cut and pcoll and j3d.gem_cut in pcoll) else "ROUND"
        if pcoll and cut_key in pcoll:
            preview = col.box()
            row = preview.row(align=True)
            row.alignment = 'EXPAND'
            row.scale_y = 0.75
            row.template_icon(icon_value=pcoll[cut_key].icon_id, scale=10)

        col.separator()
        col.prop(j3d, "gem_stone", text="Stone")
        col.prop(j3d, "gem_size_preset", text="Size / ct")

        is_elongated = j3d.gem_cut in ELONGATED_CUTS

        if j3d.gem_size_preset == "CUSTOM":
            if is_elongated:
                row = col.row(align=True)
                row.prop(j3d, "gem_size", text="L (mm)")
                row.prop(j3d, "gem_size_y", text="W (mm)")
            else:
                col.prop(j3d, "gem_size", text="Size (mm)")
            size_l = j3d.gem_size
            size_w = j3d.gem_size_y if is_elongated else j3d.gem_size
        else:
            size_l = get_effective_gem_size(context.scene)
            size_w = get_effective_gem_dim_y(context.scene)

        carats = calculate_carats(j3d.gem_stone, j3d.gem_cut, size_l)
        box = col.box()
        row = box.row(align=True)
        row.alignment = 'CENTER'
        if is_elongated and abs(size_l - size_w) > 0.01:
            info_text = f"Size: {size_l:.2f} × {size_w:.2f} mm  |  Weight: {carats:.3f} ct"
        else:
            info_text = f"Size: {size_l:.2f} mm  |  Weight: {carats:.3f} ct"
        row.label(text=info_text, icon='INFO')

        col.separator()
        op = col.operator("j3d_community.add_gem", icon='MESH_ICOSPHERE', text="Add 3D Gem")
        op.cut = j3d.gem_cut
        op.stone = j3d.gem_stone
        op.size = size_l


class VIEW3D_PT_j3d_community_sub_gem_arrays(Panel):
    bl_label = "Arrays"
    bl_idname = "VIEW3D_PT_j3d_community_sub_gem_arrays"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Jeweler 3D Community"
    bl_parent_id = "VIEW3D_PT_j3d_community_gems"

    def draw(self, context: Context) -> None:
        col = self.layout.column(align=True)
        col.operator("j3d_community.radial_gem_array", icon='OUTLINER_OB_POINTCLOUD', text="Radial Gem Array")


classes = (
    VIEW3D_PT_j3d_community_gems,
    VIEW3D_PT_j3d_community_sub_gem_visor,
    VIEW3D_PT_j3d_community_sub_gem_arrays,
)
