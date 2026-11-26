"""
Jeweler 3D Community - Gems: Commercial Size Charts & Presets

Standard commercial size tables by cut according to international jewelry trade standards,
dynamic callbacks for EnumProperty presets, and effective millimeter size calculation.
Each entry in CUT_COMMERCIAL_SIZES: (key, label, L_mm, W_mm).
"""

from typing import Dict, List, Tuple
import bpy
from ._sizes_data import CUT_COMMERCIAL_SIZES, ELONGATED_CUTS

GLOBAL_COMMERCIAL_SIZES = CUT_COMMERCIAL_SIZES["ROUND"]


def get_gem_size_preset_items(self, context) -> List[Tuple[str, str, str, int, int]]:
    """Return commercial size presets for the active cut as EnumProperty items."""
    cut_key = "ROUND"
    if hasattr(self, "gem_cut") and self.gem_cut:
        cut_key = self.gem_cut
    elif context and context.scene:
        j3d = getattr(context.scene, "j3d", None)
        if j3d and hasattr(j3d, "gem_cut") and j3d.gem_cut:
            cut_key = j3d.gem_cut
        else:
            cut_key = getattr(context.scene, "j3d_gem_cut", "ROUND") or "ROUND"

    sizes_list = CUT_COMMERCIAL_SIZES.get(cut_key, GLOBAL_COMMERCIAL_SIZES)

    items = []
    for i, entry in enumerate(sizes_list):
        key, label = entry[0], entry[1]
        description = f"{bpy.app.translations.pgettext_iface('Commercial size')} {label}"
        items.append((key, label, description, 0, i))
    custom_label = bpy.app.translations.pgettext_iface("Custom (free mm)...")
    custom_description = bpy.app.translations.pgettext_iface("Free manual millimeter size")
    items.append(("CUSTOM", custom_label, custom_description, 0, len(items)))
    return items


def _resolve_cut_and_preset(scene):
    """Helper: return (cut_key, preset_key) from scene j3d properties."""
    j3d = getattr(scene, "j3d", None) if scene else None
    if j3d and hasattr(j3d, "gem_cut") and j3d.gem_cut:
        cut_key = j3d.gem_cut
    else:
        cut_key = getattr(scene, "j3d_gem_cut", "ROUND") or "ROUND"

    if j3d and hasattr(j3d, "gem_size_preset"):
        preset_key = j3d.gem_size_preset
    else:
        preset_key = getattr(scene, "j3d_gem_size_preset", "1.0")

    return cut_key, preset_key


def get_effective_gem_size(scene) -> float:
    """Return effective L (long axis) mm from active cut and size preset."""
    if not scene:
        return 1.0
    cut_key, preset_key = _resolve_cut_and_preset(scene)
    j3d = getattr(scene, "j3d", None)

    if preset_key == "CUSTOM":
        if j3d and hasattr(j3d, "gem_size"):
            return float(j3d.gem_size)
        return float(getattr(scene, "j3d_gem_size", 1.0))

    sizes_list = CUT_COMMERCIAL_SIZES.get(cut_key, GLOBAL_COMMERCIAL_SIZES)
    for entry in sizes_list:
        if entry[0] == preset_key:
            return float(entry[2])  # L_mm
    try:
        return float(preset_key)
    except Exception:
        return 1.0


def get_effective_gem_dim_y(scene) -> float:
    """Return effective W (short axis) mm from active cut and size preset.

    For elongated cuts (OVAL, PEAR, MARQUISE, etc.) returns the canonical
    trade-standard W; for symmetric cuts returns the same value as L.
    In CUSTOM mode, reads ``scene.j3d.gem_size_y`` (falls back to L).
    """
    if not scene:
        return 1.0
    cut_key, preset_key = _resolve_cut_and_preset(scene)
    j3d = getattr(scene, "j3d", None)

    if preset_key == "CUSTOM":
        # Prefer explicit Y field; fall back to L (square)
        if j3d and hasattr(j3d, "gem_size_y"):
            return float(j3d.gem_size_y)
        return get_effective_gem_size(scene)

    sizes_list = CUT_COMMERCIAL_SIZES.get(cut_key, GLOBAL_COMMERCIAL_SIZES)
    for entry in sizes_list:
        if entry[0] == preset_key:
            return float(entry[3])  # W_mm
    # Fallback: same as L
    return get_effective_gem_size(scene)
