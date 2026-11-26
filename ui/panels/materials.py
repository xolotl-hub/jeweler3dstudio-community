"""
Jeweler 3D Community - UI Materials Panels Module
Provides 1-click N-Panel quick selectors for precious metal shaders and faceted gem shaders.
"""

from bpy.types import Panel, Context
from ...core.materials import METALS_PBR, GEMS_PBR


# ===================================================================
# PANEL: Materials & Shaders
# ===================================================================

class VIEW3D_PT_j3d_community_materials(Panel):
    bl_label = "Materials & Shaders"
    bl_idname = "VIEW3D_PT_j3d_community_materials"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Jeweler 3D Community"

    def draw(self, context: Context) -> None:
        pass


class VIEW3D_PT_j3d_community_sub_materials_metals(Panel):
    bl_label = "Precious Metals"
    bl_idname = "VIEW3D_PT_j3d_community_sub_materials_metals"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Jeweler 3D Community"
    bl_parent_id = "VIEW3D_PT_j3d_community_materials"

    def draw(self, context: Context) -> None:
        layout = self.layout
        j3d = getattr(context.scene, "j3d", None)

        col = layout.column(align=True)
        col.label(text="Quick Metal Presets (1-Click):", icon='MATERIAL')

        # Fast 1-click grid
        row = col.row(align=True)
        op = row.operator("j3d_community.assign_material", text="Yellow 18K")
        op.material_key = "GOLD_18K_YELLOW"
        op.category = "METAL"

        op = row.operator("j3d_community.assign_material", text="White 18K")
        op.material_key = "GOLD_18K_WHITE"
        op.category = "METAL"

        row = col.row(align=True)
        op = row.operator("j3d_community.assign_material", text="Rose 18K")
        op.material_key = "GOLD_18K_ROSE"
        op.category = "METAL"

        op = row.operator("j3d_community.assign_material", text="Gold")
        op.material_key = "GOLD_24K"
        op.category = "METAL"

        row = col.row(align=True)
        op = row.operator("j3d_community.assign_material", text="Silver 925")
        op.material_key = "SILVER_925"
        op.category = "METAL"

        op = row.operator("j3d_community.assign_material", text="Platinum 950")
        op.material_key = "PLATINUM_950"
        op.category = "METAL"

        if j3d:
            col.separator()
            box = col.box()
            bcol = box.column(align=True)
            bcol.prop(j3d, "material_metal_preset", text="Metal")
            op_custom = bcol.operator("j3d_community.assign_material", text="Apply Metal Preset", icon='CHECKMARK')
            op_custom.material_key = j3d.material_metal_preset
            op_custom.category = "METAL"


class VIEW3D_PT_j3d_community_sub_materials_gems(Panel):
    bl_label = "Faceted Gemstones"
    bl_idname = "VIEW3D_PT_j3d_community_sub_materials_gems"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Jeweler 3D Community"
    bl_parent_id = "VIEW3D_PT_j3d_community_materials"

    def draw(self, context: Context) -> None:
        layout = self.layout
        j3d = getattr(context.scene, "j3d", None)

        col = layout.column(align=True)
        col.label(text="Quick Gem Presets (1-Click):", icon='SHADING_RENDERED')

        row = col.row(align=True)
        op = row.operator("j3d_community.assign_material", text="Diamond")
        op.material_key = "DIAMOND"
        op.category = "GEM"

        op = row.operator("j3d_community.assign_material", text="Emerald")
        op.material_key = "EMERALD"
        op.category = "GEM"

        row = col.row(align=True)
        op = row.operator("j3d_community.assign_material", text="Ruby")
        op.material_key = "RUBY"
        op.category = "GEM"

        op = row.operator("j3d_community.assign_material", text="Sapphire")
        op.material_key = "SAPPHIRE"
        op.category = "GEM"

        row = col.row(align=True)
        op = row.operator("j3d_community.assign_material", text="Amethyst")
        op.material_key = "AMETHYST"
        op.category = "GEM"

        op = row.operator("j3d_community.assign_material", text="Aquamarine")
        op.material_key = "AQUAMARINE"
        op.category = "GEM"

        if j3d:
            col.separator()
            box = col.box()
            bcol = box.column(align=True)
            bcol.prop(j3d, "material_gem_preset", text="Gemstone")
            op_custom = bcol.operator("j3d_community.assign_material", text="Apply Gem Preset", icon='CHECKMARK')
            op_custom.material_key = j3d.material_gem_preset
            op_custom.category = "GEM"


classes = (
    VIEW3D_PT_j3d_community_materials,
    VIEW3D_PT_j3d_community_sub_materials_metals,
    VIEW3D_PT_j3d_community_sub_materials_gems,
)
