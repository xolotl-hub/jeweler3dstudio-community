"""
Jeweler 3D Community - Unified Scene PropertyGroup
All add-on scene-level properties collected in one J3D_SceneSettings group
and registered as ``bpy.types.Scene.j3d``.
"""

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty, PointerProperty
from bpy.types import PropertyGroup

from ...core.ring import (
    GEOMETRY_TYPE_ITEMS, ORIENTATION_ITEMS, RING_PROFILE_ITEMS, RING_SYSTEM_ITEMS,
    US_SIZE_ITEMS, UK_SIZE_ITEMS, EU_SIZE_ITEMS, JP_SIZE_ITEMS,
)
from ...core.gems import STONE_ITEMS, get_cut_enum_items, get_gem_size_preset_items
from ...core.materials import get_metal_material_enum_items, get_gem_material_enum_items
from ._scene_props_helpers import (
    on_gem_cut_update,
    on_load_post_validate_gem_cut,
    validate_all_scenes_gem_cut,
)


class J3D_SceneSettings(PropertyGroup):
    """Unified scene settings for Jeweler 3D Studio."""

    # Ring & Size
    ring_system: EnumProperty(name="System", description="Ring sizing standard (US, UK, EU/ISO, JP)", items=RING_SYSTEM_ITEMS, default="US")  # type: ignore
    us_size: EnumProperty(name="US Size", description="US & Canada ring size selection", items=US_SIZE_ITEMS, default="7.0")  # type: ignore
    uk_size: EnumProperty(name="UK Size", description="UK & Australia letter ring size selection", items=UK_SIZE_ITEMS, default="N 1/2")  # type: ignore
    eu_size: EnumProperty(name="EU / ISO Size", description="European / ISO 8653 inner circumference (mm)", items=EU_SIZE_ITEMS, default="54")  # type: ignore
    jp_size: EnumProperty(name="Japan Size", description="Japan, China & Asian numerical ring size selection", items=JP_SIZE_ITEMS, default="14")  # type: ignore
    geometry_type: EnumProperty(name="Geometry Type", description="Output geometry format for ring sizing", items=GEOMETRY_TYPE_ITEMS, default="CURVE")  # type: ignore
    ring_orientation: EnumProperty(name="Orientation", description="Orientation plane for ring creation", items=ORIENTATION_ITEMS, default="FRONT")  # type: ignore

    # Metal Profile / Shank
    ring_profile: EnumProperty(name="Profile", description="Ring shank cross-section profile", items=RING_PROFILE_ITEMS, default="MEDIA_CANA")  # type: ignore
    ring_width: FloatProperty(name="Width", description="Ring band width in mm", default=3.0, min=1.0, max=20.0, step=10, precision=2)  # type: ignore
    ring_height: FloatProperty(name="Thickness", description="Ring band thickness in mm (grows outwards from inner diameter)", default=1.5, min=0.3, max=10.0, step=10, precision=2)  # type: ignore
    ring_use_taper: BoolProperty(name="Tapered / Graduated", description="Modulate width and thickness along the ring", default=False)  # type: ignore
    ring_width_top: FloatProperty(name="Top Width", description="Ring band width at top/head in mm", default=2.0, min=0.5, max=30.0, step=10, precision=2)  # type: ignore
    ring_height_top: FloatProperty(name="Top Thickness", description="Ring band thickness at top/head in mm", default=2.0, min=0.3, max=15.0, step=10, precision=2)  # type: ignore
    ring_taper_exponent: FloatProperty(name="Taper Curve Shape", description="1.0 = smooth cosine curve, >1.0 = transition concentrated near head", default=1.0, min=0.2, max=4.0, step=10, precision=2)  # type: ignore
    ring_radial_segments: IntProperty(name="Radial Segments", description="Number of circumferential divisions along the ring", default=16, min=8, max=256)  # type: ignore
    ring_profile_segments: IntProperty(name="Profile Resolution", description="Number of subdivisions for curved profile sections", default=2, min=2, max=64)  # type: ignore
    ring_use_subsurf: BoolProperty(name="Subdivision Surface", description="Add Subdivision Surface modifier", default=True)  # type: ignore
    ring_subsurf_levels: IntProperty(name="Subsurf Level", description="Subdivision level for viewport and render", default=2, min=1, max=5)  # type: ignore
    ring_crease: FloatProperty(name="Edge Crease", description="Crease factor (Shift+E) on sharp corners", default=0.8, min=0.0, max=1.0, step=5, precision=2)  # type: ignore

    # Gems – Add Gem panel
    gem_cut: EnumProperty(name="Cut", description="Gemstone cut selection", items=get_cut_enum_items, default=0, update=on_gem_cut_update)  # type: ignore
    gem_stone: EnumProperty(name="Stone", description="Gemstone material type", items=STONE_ITEMS, default="DIAMOND")  # type: ignore
    gem_size_preset: EnumProperty(name="Commercial Size", description="Commercial market sizes for selected cut", items=get_gem_size_preset_items, default=0)  # type: ignore
    gem_size: FloatProperty(name="Size", description="Gemstone long-axis (L) in millimeters (custom mode)", default=1.0, min=0.5, max=50.0, step=10, precision=2)  # type: ignore
    gem_size_y: FloatProperty(name="Width (W)", description="Gemstone short-axis (W) in mm — only for elongated cuts", default=1.0, min=0.5, max=50.0, step=10, precision=2)  # type: ignore

    # Gems – Swap Gems panel
    swap_cut: EnumProperty(name="New Cut", description="Cut selection for gem replacement", items=get_cut_enum_items)  # type: ignore
    swap_stone: EnumProperty(name="New Stone", description="Gemstone material type for replacement", items=STONE_ITEMS, default="DIAMOND")  # type: ignore
    swap_size: FloatProperty(name="New Size", description="New size in millimeters for replacement", default=3.0, min=0.5, max=50.0, step=10, precision=2)  # type: ignore

    # Cutters
    cutter_segments: IntProperty(name="Cutter Segments", description="Radial segments for seat cutter (default 16)", default=16, min=4, max=64)  # type: ignore
    cutter_crease: FloatProperty(name="Cutter Crease", description="Edge crease (Shift+E) for Subdivision Surface", default=0.90, min=0.0, max=1.0, step=10, precision=2)  # type: ignore

    # Materials (PBR Shaders)
    material_metal_preset: EnumProperty(name="Metal Preset", description="Precious metal PBR material preset", items=get_metal_material_enum_items)  # type: ignore
    material_gem_preset: EnumProperty(name="Gem Preset", description="Faceted gem PBR material preset", items=get_gem_material_enum_items)  # type: ignore


def register() -> None:
    if hasattr(bpy.types, "J3D_SceneSettings"):
        try:
            bpy.utils.unregister_class(getattr(bpy.types, "J3D_SceneSettings"))
        except Exception:
            pass
    try:
        bpy.utils.register_class(J3D_SceneSettings)
    except Exception:
        pass
    bpy.types.Scene.j3d = PointerProperty(type=J3D_SceneSettings)  # type: ignore

    validate_all_scenes_gem_cut()
    if on_load_post_validate_gem_cut not in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.append(on_load_post_validate_gem_cut)


def unregister() -> None:
    if on_load_post_validate_gem_cut in bpy.app.handlers.load_post:
        try:
            bpy.app.handlers.load_post.remove(on_load_post_validate_gem_cut)
        except Exception:
            pass
    if hasattr(bpy.types.Scene, "j3d"):
        try:
            del bpy.types.Scene.j3d
        except Exception:
            pass
    for target in (getattr(bpy.types, "J3D_SceneSettings", None), J3D_SceneSettings):
        if target is not None:
            try:
                bpy.utils.unregister_class(target)
            except Exception:
                pass
