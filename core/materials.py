"""
Jeweler 3D Community - Core Materials Module
Provides physically based (PBR) shader definitions and 1-click assignment
for precious jewelry metals (Gold, Silver, Platinum) and faceted gems.
"""

from typing import Dict, Any, List, Tuple, Optional
import bpy

# PBR Material definitions for precious jewelry metals
METALS_PBR: Dict[str, Dict[str, Any]] = {
    "GOLD_18K_YELLOW": {"label": "Gold 18K Yellow", "color": (1.0, 0.820, 0.420, 1.0), "metallic": 1.0, "roughness": 0.05, "ior": 1.5},
    "GOLD_18K_WHITE": {"label": "Gold 18K White", "color": (0.920, 0.900, 0.860, 1.0), "metallic": 1.0, "roughness": 0.06, "ior": 1.5},
    "GOLD_18K_ROSE": {"label": "Gold 18K Rose", "color": (1.0, 0.720, 0.610, 1.0), "metallic": 1.0, "roughness": 0.05, "ior": 1.5},
    "GOLD_14K": {"label": "Gold 14K Standard", "color": (1.0, 0.850, 0.520, 1.0), "metallic": 1.0, "roughness": 0.06, "ior": 1.5},
    "GOLD_10K": {"label": "Gold 10K Commercial", "color": (1.0, 0.870, 0.590, 1.0), "metallic": 1.0, "roughness": 0.07, "ior": 1.5},
    "PLATINUM_950": {"label": "Platinum 950", "color": (0.850, 0.830, 0.820, 1.0), "metallic": 1.0, "roughness": 0.06, "ior": 1.5},
    "SILVER_925": {"label": "Silver 925 Sterling", "color": (0.970, 0.960, 0.950, 1.0), "metallic": 1.0, "roughness": 0.04, "ior": 1.5},
    "TITANIUM": {"label": "Titanium Grade 5", "color": (0.540, 0.500, 0.450, 1.0), "metallic": 1.0, "roughness": 0.18, "ior": 1.5},
    "GOLD_24K": {"label": "Gold", "color": (1.0, 0.766, 0.336, 1.0), "metallic": 1.0, "roughness": 0.05, "ior": 1.5},
}

# PBR Material definitions for realistic faceted gems
GEMS_PBR: Dict[str, Dict[str, Any]] = {
    "DIAMOND": {"label": "Diamond Clear", "color": (1.0, 1.0, 1.0, 1.0), "metallic": 0.0, "roughness": 0.0, "transmission": 1.0, "ior": 2.417},
    "EMERALD": {"label": "Emerald Green", "color": (0.08, 0.72, 0.32, 1.0), "metallic": 0.0, "roughness": 0.0, "transmission": 1.0, "ior": 1.577},
    "RUBY": {"label": "Ruby Red", "color": (0.85, 0.04, 0.12, 1.0), "metallic": 0.0, "roughness": 0.0, "transmission": 1.0, "ior": 1.770},
    "SAPPHIRE": {"label": "Sapphire Blue", "color": (0.05, 0.15, 0.75, 1.0), "metallic": 0.0, "roughness": 0.0, "transmission": 1.0, "ior": 1.770},
    "AMETHYST": {"label": "Amethyst Purple", "color": (0.45, 0.12, 0.65, 1.0), "metallic": 0.0, "roughness": 0.0, "transmission": 1.0, "ior": 1.544},
    "AQUAMARINE": {"label": "Aquamarine Ice Blue", "color": (0.40, 0.82, 0.90, 1.0), "metallic": 0.0, "roughness": 0.0, "transmission": 1.0, "ior": 1.577},
    "MORGANITE": {"label": "Morganite Peach", "color": (0.95, 0.65, 0.62, 1.0), "metallic": 0.0, "roughness": 0.0, "transmission": 1.0, "ior": 1.585},
}


def get_metal_material_enum_items(self, context) -> List[Tuple[str, str, str]]:
    """Enum items callback for metal PBR presets."""
    return [(k, v["label"], f"Apply {v['label']} material") for k, v in METALS_PBR.items()]


def get_gem_material_enum_items(self, context) -> List[Tuple[str, str, str]]:
    """Enum items callback for gem PBR presets."""
    return [(k, v["label"], f"Apply {v['label']} material") for k, v in GEMS_PBR.items()]


def configure_principled_bsdf_node(node: Any, data: Dict[str, Any]) -> None:
    """Configures inputs on a Principled BSDF shader node across Blender 3.x and 4.x."""
    if not hasattr(node, "inputs"):
        return

    if "Base Color" in node.inputs:
        node.inputs["Base Color"].default_value = data.get("color", (0.8, 0.8, 0.8, 1.0))
    if "Metallic" in node.inputs:
        node.inputs["Metallic"].default_value = data.get("metallic", 0.0)
    if "Roughness" in node.inputs:
        node.inputs["Roughness"].default_value = data.get("roughness", 0.05)
    if "IOR" in node.inputs:
        node.inputs["IOR"].default_value = data.get("ior", 1.45)
    if "Transmission Weight" in node.inputs:
        node.inputs["Transmission Weight"].default_value = data.get("transmission", 0.0)
    elif "Transmission" in node.inputs:
        node.inputs["Transmission"].default_value = data.get("transmission", 0.0)


def create_or_get_jewelry_material(material_key: str, category: str = "AUTO") -> Optional[Any]:
    """
    Creates or retrieves a Principled BSDF material configured for metal or gem.
    Returns the bpy.types.Material instance or None if bpy is unavailable.
    """
    if not hasattr(bpy, "data") or not hasattr(bpy.data, "materials"):
        return None

    if category == "METAL" or (category == "AUTO" and material_key in METALS_PBR):
        data = METALS_PBR.get(material_key, METALS_PBR["GOLD_18K_YELLOW"])
    elif category == "GEM" or (category == "AUTO" and material_key in GEMS_PBR):
        data = GEMS_PBR.get(material_key, GEMS_PBR["DIAMOND"])
    else:
        data = METALS_PBR.get(material_key, GEMS_PBR.get(material_key, METALS_PBR["GOLD_18K_YELLOW"]))

    mat_name = f"J3D_{material_key}"
    mat = bpy.data.materials.get(mat_name)
    if mat is None:
        mat = bpy.data.materials.new(name=mat_name)

    mat.use_nodes = True
    node_tree = mat.node_tree
    if node_tree:
        for n in node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                configure_principled_bsdf_node(n, data)
                break

    return mat


def assign_material_to_objects(mat: Any, objects: List[Any]) -> int:
    """Assigns material to all mesh objects in the list. Returns count assigned."""
    if mat is None or not objects:
        return 0

    assigned_count = 0
    for obj in objects:
        if getattr(obj, "type", None) != 'MESH':
            continue
        mesh_data = getattr(obj, "data", None)
        if mesh_data is None or not hasattr(mesh_data, "materials"):
            continue

        if len(mesh_data.materials) == 0:
            mesh_data.materials.append(mat)
        else:
            mesh_data.materials[0] = mat
        assigned_count += 1

    return assigned_count


class J3DComm_OT_assign_jewelry_material(bpy.types.Operator):
    """Assign realistic PBR metal or gem material to selected jewelry objects"""
    bl_idname = "j3d_community.assign_material"
    bl_label = "Assign Jewelry Material"
    bl_description = "Assign physical PBR metal or gem shader to selected mesh objects"
    bl_options = {'REGISTER', 'UNDO'}

    material_key: bpy.props.StringProperty(
        name="Material Key",
        description="Key of the metal or gem material to assign",
        default="GOLD_18K_YELLOW",
    )
    category: bpy.props.EnumProperty(
        name="Category",
        items=[
            ("AUTO", "Auto", "Detect metal or gem automatically"),
            ("METAL", "Metal", "Precious metal"),
            ("GEM", "Gem", "Faceted gemstone"),
        ],
        default="AUTO",
    )

    @classmethod
    def poll(cls, context: bpy.types.Context) -> bool:
        return context is not None and getattr(context, "mode", "OBJECT") == 'OBJECT'

    def execute(self, context: bpy.types.Context) -> set:
        targets = [
            obj for obj in context.selected_objects
            if getattr(obj, "type", None) == 'MESH'
        ]
        if not targets and context.active_object and getattr(context.active_object, "type", None) == 'MESH':
            targets = [context.active_object]

        if not targets:
            self.report({'WARNING'}, "No mesh objects selected to assign material")
            return {'CANCELLED'}

        mat = create_or_get_jewelry_material(self.material_key, self.category)
        if mat is None:
            self.report({'ERROR'}, f"Failed to create material '{self.material_key}'")
            return {'CANCELLED'}

        count = assign_material_to_objects(mat, targets)
        self.report({'INFO'}, f"Assigned '{mat.name}' to {count} object(s)")
        return {'FINISHED'}


classes = (
    J3DComm_OT_assign_jewelry_material,
)


def register():
    for cls in classes:
        if hasattr(bpy.types, cls.__name__):
            try:
                bpy.utils.unregister_class(getattr(bpy.types, cls.__name__))
            except Exception:
                pass
        try:
            bpy.utils.register_class(cls)
        except Exception:
            pass


def unregister():
    for cls in reversed(classes):
        if hasattr(bpy.types, cls.__name__):
            try:
                bpy.utils.unregister_class(getattr(bpy.types, cls.__name__))
            except Exception:
                pass
        else:
            try:
                bpy.utils.unregister_class(cls)
            except Exception:
                pass

