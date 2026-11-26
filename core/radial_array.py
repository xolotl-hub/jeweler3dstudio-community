"""
Jeweler 3D Community - Autonomous Radial / Angular Gem Array Operator
Creates radial Eternity / Half-Eternity gem arrays with an Empty parent group,
auto-computed ring radius (Ring Size + Shank Thickness), and anti-overlap spacing.
"""

import math
from typing import List, Optional, Tuple
import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty
from mathutils import Euler, Matrix, Vector
from .gems._geometry import create_gem_mesh, get_or_create_gem_material
from .gems._sizes import get_effective_gem_size
from .ring._sizes import get_ring_diameter
from .units import mm_to_bu


def compute_auto_step_deg(gem_size_mm: float, radius_mm: float, gap_mm: float = 0.15) -> float:
    """Compute minimum non-overlapping angular step (degrees) from gem diameter + gap."""
    r = max(0.5, float(radius_mm))
    chord = max(0.1, float(gem_size_mm) + max(0.0, float(gap_mm)))
    ratio = min(0.999, chord / (2.0 * r))
    return round(math.degrees(2.0 * math.asin(ratio)), 4)


def compute_radial_angles(
    count: int,
    arc_mode: str = "AUTO_GAP",
    step_angle_deg: float = 15.0,
    start_angle_deg: float = 0.0,
    symmetric: bool = True,
    direction: int = 1,
) -> List[float]:
    """Compute all gem angles (degrees) including the pivot gem at start_angle_deg."""
    n = max(1, int(count))
    start = float(start_angle_deg)
    if n == 1:
        return [round(start, 6)]
    if arc_mode == "FULL_360":
        step = 360.0 / n
        return [round(start + i * step * direction, 6) for i in range(n)]

    step = (180.0 / max(1, n - 1)) if arc_mode == "HALF" else max(0.5, float(step_angle_deg))
    if not symmetric:
        return [round(start + i * step * direction, 6) for i in range(n)]

    angles: List[float] = [round(start, 6)]
    for k in range(1, n):
        side = 1 if (k % 2 == 1) else -1
        ring_idx = (k + 1) // 2
        angles.append(round(start + side * ring_idx * step, 6))
    return sorted(angles)


def _default_ring_radius_mm(scene) -> float:
    j3d = getattr(scene, "j3d", None)
    if j3d is None:
        return 10.175
    system = getattr(j3d, "ring_system", "US") or "US"
    size_attr = {"US": "us_size", "UK": "uk_size", "EU": "eu_size", "JP": "jp_size"}.get(system, "us_size")
    size_key = getattr(j3d, size_attr, "7.0") or "7.0"
    inner_diam = get_ring_diameter(system, size_key)
    thickness = float(getattr(j3d, "ring_height", 1.5) or 1.5)
    return round((inner_diam * 0.5) + thickness, 3)


def _axis_vector(axis_code: str) -> Vector:
    if axis_code == "X":
        return Vector((1.0, 0.0, 0.0))
    if axis_code == "Z":
        return Vector((0.0, 0.0, 1.0))
    return Vector((0.0, 1.0, 0.0))


def _base_radial_dir(axis_code: str) -> Vector:
    return Vector((1.0, 0.0, 0.0)) if axis_code == "Z" else Vector((0.0, 0.0, 1.0))


def _base_gem_rotation(axis_code: str) -> Matrix:
    if axis_code == "Z":
        return Euler((0.0, math.pi * 0.5, 0.0), "XYZ").to_matrix()
    return Matrix.Identity(3)


def _resolve_gem_template(context) -> Tuple[bpy.types.Mesh, str, str, float, Optional[bpy.types.Material]]:
    scene = context.scene
    active = getattr(context, "active_object", None)
    if active is not None and getattr(active, "type", "") == "MESH" and active.get("j3d_type") == "GEM":
        cut = str(active.get("j3d_gem_cut", "ROUND"))
        stone = str(active.get("j3d_gem_stone", "DIAMOND"))
        size_mm = float(active.get("j3d_gem_size", get_effective_gem_size(scene)))
        mat = active.active_material or get_or_create_gem_material(stone)
        return active.data, cut, stone, size_mm, mat

    j3d = getattr(scene, "j3d", None)
    cut = getattr(j3d, "gem_cut", "ROUND") or "ROUND"
    stone = getattr(j3d, "gem_stone", "DIAMOND") or "DIAMOND"
    size_mm = get_effective_gem_size(scene)
    mesh = create_gem_mesh(cut_key=cut, name=f"Gem_{cut.title()}_{size_mm:.1f}mm_Mesh", size_mm=size_mm, context=context)
    mat = get_or_create_gem_material(stone)
    if mat is not None and not mesh.materials:
        mesh.materials.append(mat)
    return mesh, cut, stone, size_mm, mat


class J3DComm_OT_radial_gem_array(bpy.types.Operator):
    """Create a radial Eternity or Half-Eternity gem array grouped under an Empty"""
    bl_idname = "j3d_community.radial_gem_array"
    bl_label = "Radial Gem Array"
    bl_description = "Generate a radial gem array using active Ring Size, Shank Thickness, and Gem Size"
    bl_options = {"REGISTER", "UNDO"}

    count: IntProperty(name="Gem Count", default=7, min=1, max=120)
    arc_mode: EnumProperty(
        name="Spacing Mode",
        items=[
            ("AUTO_GAP", "Auto (Gem Size + Gap)", "Prevent overlap using active gem size and gap"),
            ("CUSTOM", "Custom Angle (°)", "Use explicit angular step in degrees"),
            ("HALF", "Half-Eternity (180°)", "Distribute gems across 180°"),
            ("FULL_360", "Full Eternity (360°)", "Distribute gems evenly around 360°"),
        ],
        default="AUTO_GAP",
    )
    gap_mm: FloatProperty(name="Gap (mm)", default=0.15, min=0.0, max=10.0, step=5, precision=2)
    step_angle_deg: FloatProperty(name="Step Angle (°)", default=15.0, min=0.5, max=180.0, step=50)
    start_angle_deg: FloatProperty(name="Start Angle (°)", default=0.0, min=-180.0, max=180.0, step=100)
    symmetric: BoolProperty(name="Symmetric (±θ)", default=True)
    direction: EnumProperty(
        name="Direction",
        items=[("1", "+θ (Clockwise)", ""), ("-1", "-θ (Counter-Clockwise)", "")],
        default="1",
    )
    ring_radius_mm: FloatProperty(name="Radius (mm)", default=10.175, min=1.0, max=60.0, step=50, precision=2)
    plane_axis: EnumProperty(
        name="Ring Axis",
        items=[("Y", "Y (Front Ring)", ""), ("X", "X (Side Ring)", ""), ("Z", "Z (Top / Flat)", "")],
        default="Y",
    )
    center_mode: EnumProperty(
        name="Center",
        items=[("ORIGIN", "World Origin (0,0,0)", ""), ("CURSOR", "3D Cursor", "")],
        default="ORIGIN",
    )
    group_empty: BoolProperty(name="Group Under Empty", default=True)

    @classmethod
    def poll(cls, context: bpy.types.Context) -> bool:
        return getattr(context, "mode", "OBJECT") == "OBJECT"

    def invoke(self, context: bpy.types.Context, event) -> set:
        self.ring_radius_mm = _default_ring_radius_mm(context.scene)
        gem_mm = get_effective_gem_size(context.scene)
        self.step_angle_deg = compute_auto_step_deg(gem_mm, self.ring_radius_mm, self.gap_mm)
        return self.execute(context)

    def draw(self, context: bpy.types.Context) -> None:
        layout = self.layout
        layout.prop(self, "arc_mode")
        layout.prop(self, "count")
        if self.arc_mode == "AUTO_GAP":
            layout.prop(self, "gap_mm")
        elif self.arc_mode == "CUSTOM":
            layout.prop(self, "step_angle_deg")
        layout.prop(self, "ring_radius_mm")
        layout.prop(self, "start_angle_deg")
        if self.arc_mode != "FULL_360":
            layout.prop(self, "symmetric")
        if not self.symmetric or self.arc_mode == "FULL_360":
            layout.prop(self, "direction")
        layout.prop(self, "plane_axis")
        layout.prop(self, "center_mode")
        layout.prop(self, "group_empty")

    def execute(self, context: bpy.types.Context) -> set:
        mesh, cut, stone, size_mm, mat = _resolve_gem_template(context)
        step = compute_auto_step_deg(size_mm, self.ring_radius_mm, self.gap_mm) if self.arc_mode == "AUTO_GAP" else self.step_angle_deg
        angles = compute_radial_angles(
            self.count, arc_mode=self.arc_mode, step_angle_deg=step,
            start_angle_deg=self.start_angle_deg, symmetric=self.symmetric, direction=int(self.direction),
        )
        center = Vector(context.scene.cursor.location) if self.center_mode == "CURSOR" else Vector((0.0, 0.0, 0.0))
        axis_vec = _axis_vector(self.plane_axis)
        radial_offset = _base_radial_dir(self.plane_axis) * mm_to_bu(self.ring_radius_mm, context)
        base_rot = _base_gem_rotation(self.plane_axis)
        target_col = context.collection or context.scene.collection

        parent_empty: Optional[bpy.types.Object] = None
        if self.group_empty:
            parent_empty = bpy.data.objects.new(f"J3D_RadialArray_{cut.title()}", None)
            parent_empty.empty_display_type = "PLAIN_AXES"
            parent_empty.empty_display_size = mm_to_bu(2.0, context)
            parent_empty.location = center
            target_col.objects.link(parent_empty)

        created: List[bpy.types.Object] = []
        for idx, deg in enumerate(angles, start=1):
            rot_mat3 = Matrix.Rotation(math.radians(deg), 3, axis_vec)
            obj = bpy.data.objects.new(f"Gem_{stone.title()}_{cut.title()}_rad_{idx:02d}", mesh)
            loc = rot_mat3 @ radial_offset
            obj.location = loc if parent_empty is not None else (center + loc)
            obj.rotation_euler = (rot_mat3 @ base_rot).to_euler("XYZ")
            obj["j3d_type"] = "GEM"
            obj["j3d_gem_cut"] = cut
            obj["j3d_gem_stone"] = stone
            obj["j3d_gem_size"] = size_mm
            if mat is not None and not obj.data.materials:
                obj.data.materials.append(mat)
            target_col.objects.link(obj)
            if parent_empty is not None:
                obj.parent = parent_empty
            created.append(obj)

        for o in created:
            o.select_set(True)
        if parent_empty is not None:
            parent_empty.select_set(True)
            context.view_layer.objects.active = parent_empty
        elif created:
            context.view_layer.objects.active = created[0]

        self.report({"INFO"}, f"Radial array: {len(created)}x {cut.title()} ({size_mm:.2f} mm) @ R={self.ring_radius_mm:.2f} mm")
        return {"FINISHED"}


classes = (J3DComm_OT_radial_gem_array,)


def register() -> None:
    for cls in classes:
        existing = getattr(bpy.types, cls.__name__, None)
        if existing is not None:
            try:
                bpy.utils.unregister_class(existing)
            except Exception:
                pass
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(classes):
        target = getattr(bpy.types, cls.__name__, cls)
        try:
            bpy.utils.unregister_class(target)
        except Exception:
            pass
