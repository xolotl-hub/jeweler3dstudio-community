"""
Jeweler 3D Community - Auto-Boolean Cutters Engine
1-Click smart boolean difference applying seat cutters to ring shanks and baskets.
"""

from typing import List, Optional

try:
    import bpy
    from bpy.props import BoolProperty, EnumProperty
    from bpy.types import Context, Operator
except ImportError:
    bpy = None  # type: ignore
    Operator = object  # type: ignore
    Context = object  # type: ignore

SOLVER_ITEMS = [
    ("EXACT", "Exact", "High-precision manifold boolean solver"),
    ("FAST",  "Fast",  "Faster solver for simple cylindrical holes"),
]
SCOPE_ITEMS = [
    ("AUTO",     "Auto Detect",    "Cutters from selection if any; otherwise all scene cutters"),
    ("SELECTED", "Selected Gems",  "Apply cutters only from selected gems"),
    ("ALL",      "All Scene Gems", "Apply all gem cutters found in scene"),
]


def find_target_metal(context: Context) -> Optional[bpy.types.Object]:
    """Finds primary metal target (shank, basket, bezel) to receive cutter booleans."""
    if not context or not hasattr(context, "active_object"):
        return None
    active = context.active_object
    if active and getattr(active, "type", "") == 'MESH':
        if active.get("j3d_type", "") not in ("GEM", "CUTTER", "V_CUTTER") and not active.name.startswith("CTR_"):
            return active
    if active and active.parent and getattr(active.parent, "type", "") == 'MESH':
        if active.parent.get("j3d_type", "") not in ("GEM", "CUTTER", "V_CUTTER"):
            return active.parent
    for obj in getattr(context, "selected_objects", []) or []:
        if getattr(obj, "type", "") == 'MESH' and obj.get("j3d_type") in ("RING_PROFILE", "BASKET", "BEZEL", "PRONGS", "METAL"):
            return obj
    for obj in getattr(getattr(context, "scene", None), "objects", []) or []:
        if getattr(obj, "type", "") == 'MESH' and obj.get("j3d_type") in ("RING_PROFILE", "BASKET", "BEZEL"):
            return obj
    return None


def get_candidate_cutters(context: Context, scope: str = "AUTO", target_metal=None) -> List[bpy.types.Object]:
    """Collects cutter objects according to scope, excluding target metal."""
    if not context or not hasattr(context, "scene"):
        return []
    selected = getattr(context, "selected_objects", []) or []
    cutters: List[bpy.types.Object] = []

    def is_ctr(o) -> bool:
        return bool(o and o != target_metal and (o.get("j3d_type") in ("CUTTER", "V_CUTTER") or o.name.startswith("CTR_")))

    if scope in ("AUTO", "SELECTED"):
        for obj in selected:
            if is_ctr(obj) and obj not in cutters:
                cutters.append(obj)
            for ch in getattr(obj, "children", []):
                if is_ctr(ch) and ch not in cutters:
                    cutters.append(ch)
    if scope == "ALL" or (scope == "AUTO" and not cutters):
        for obj in getattr(context.scene, "objects", []):
            if is_ctr(obj) and obj not in cutters:
                cutters.append(obj)
    return cutters


def apply_cutters_difference(
    target_metal: bpy.types.Object,
    cutter_objs: List[bpy.types.Object],
    solver: str = "EXACT",
    hide_cutters: bool = True,
    apply_modifier: bool = False,
    context: Optional[Context] = None,
) -> int:
    """Applies boolean difference modifiers for all cutter objects onto target_metal."""
    if not target_metal or not cutter_objs:
        return 0
    applied_count = 0
    for ctr in cutter_objs:
        if ctr == target_metal:
            continue
        mod_name = f"SeatCut_{ctr.name}"
        mod = target_metal.modifiers.get(mod_name) or target_metal.modifiers.new(name=mod_name, type='BOOLEAN')
        mod.operation = 'DIFFERENCE'
        mod.object = ctr
        if hasattr(mod, "bl_rna"):
            avail = [e.identifier for e in mod.bl_rna.properties['solver'].enum_items]
            mod.solver = solver if solver in avail else ('EXACT' if 'EXACT' in avail else avail[0])
        else:
            mod.solver = solver

        if apply_modifier and context and hasattr(bpy, "ops"):
            try:
                active_prev = context.view_layer.objects.active
                context.view_layer.objects.active = target_metal
                bpy.ops.object.modifier_apply(modifier=mod.name)
                context.view_layer.objects.active = active_prev
            except Exception:
                pass
        if hide_cutters:
            ctr.hide_viewport = ctr.hide_render = True
            if hasattr(ctr, "hide_set"):
                try:
                    ctr.hide_set(True)
                except Exception:
                    pass
        applied_count += 1
    return applied_count


class J3DComm_OT_apply_cutters_boolean(Operator):
    """Applies boolean difference of all gem seat cutters onto the active metal shank or basket (1-Click)."""
    bl_idname = "j3d_community.apply_cutters_boolean"
    bl_label = "Apply Cutters to Metal"
    bl_description = "Performs boolean difference of gem cutters on the active ring shank or basket in 1 click"
    bl_options = {'REGISTER', 'UNDO'}

    solver: EnumProperty(name="Solver", items=SOLVER_ITEMS, default="EXACT")  # type: ignore
    scope: EnumProperty(name="Scope", items=SCOPE_ITEMS, default="AUTO")       # type: ignore
    hide_cutters: BoolProperty(name="Hide Cutters", default=True)              # type: ignore
    apply_immediately: BoolProperty(name="Apply Destructively", default=False) # type: ignore

    @classmethod
    def poll(cls, context: Context) -> bool:
        return bool(context and getattr(context, "mode", "") == 'OBJECT' and find_target_metal(context))

    def execute(self, context: Context) -> set:
        target = find_target_metal(context)
        if not target:
            self.report({'ERROR'}, "No metal shank, basket, or mesh object found to receive cut seats.")
            return {'CANCELLED'}
        cutters = get_candidate_cutters(context, scope=self.scope, target_metal=target)
        if not cutters:
            self.report({'WARNING'}, "No gemstone cutters found in selection or active scene.")
            return {'CANCELLED'}
        count = apply_cutters_difference(target, cutters, self.solver, self.hide_cutters, self.apply_immediately, context)
        mode_str = "destructively applied" if self.apply_immediately else "live modifiers"
        self.report({'INFO'}, f"Applied {count} cutter(s) to '{target.name}' ({mode_str}, {self.solver}).")
        return {'FINISHED'}


class J3DComm_OT_toggle_cutters_visibility(Operator):
    """Toggle visibility of all gem seat and V-cutters in viewport."""
    bl_idname = "j3d_community.toggle_cutters_visibility"
    bl_label = "Toggle Cutters Visibility"
    bl_description = "Show or hide all gem seat cutters in the current scene"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context: Context) -> bool:
        return bool(context and hasattr(context, "scene"))

    def execute(self, context: Context) -> set:
        scene_objs = getattr(context.scene, "objects", [])
        cutters = [o for o in scene_objs if o.get("j3d_type") in ("CUTTER", "V_CUTTER") or o.name.startswith("CTR_")]
        if not cutters:
            self.report({'INFO'}, "No cutters found in scene.")
            return {'CANCELLED'}
        target_state = not cutters[0].hide_viewport
        for c in cutters:
            c.hide_viewport = target_state
            if hasattr(c, "hide_set"):
                try:
                    c.hide_set(target_state)
                except Exception:
                    pass
        status = "hidden" if target_state else "visible"
        self.report({'INFO'}, f"{len(cutters)} cutter(s) set to {status}.")
        return {'FINISHED'}


classes = (J3DComm_OT_apply_cutters_boolean, J3DComm_OT_toggle_cutters_visibility)


def _safe_register_class(cls) -> None:
    """Register cls, unregistering any existing/stale registration first to survive reloads."""
    if bpy is None:
        return
    for candidate in (cls, getattr(bpy.types, cls.__name__, None)):
        if candidate is None:
            continue
        try:
            if bpy.utils.is_registered(candidate):
                bpy.utils.unregister_class(candidate)
        except Exception:
            try:
                bpy.utils.unregister_class(candidate)
            except Exception:
                pass
    bpy.utils.register_class(cls)


def _safe_unregister_class(cls) -> None:
    """Unregister cls (or stale bpy.types class with same name) if registered."""
    if bpy is None:
        return
    for candidate in (cls, getattr(bpy.types, cls.__name__, None)):
        if candidate is None:
            continue
        try:
            if bpy.utils.is_registered(candidate):
                bpy.utils.unregister_class(candidate)
        except Exception:
            try:
                bpy.utils.unregister_class(candidate)
            except Exception:
                pass


def register():
    if bpy is None:
        return
    for cls in classes:
        _safe_register_class(cls)


def unregister():
    if bpy is None:
        return
    for cls in reversed(classes):
        _safe_unregister_class(cls)


