"""
Jeweler 3D Community - Core Package Initialization
Registers core property groups, geometry operators, and calculation modules.
"""

_needs_reload = "bpy" in locals()

import bpy
from . import (
    units,
    gem_data,
    ring,
    gems,
    cutters,
    cutters_boolean,
    prongs,
    materials,
    workspace,
    radial_array,
)

if _needs_reload:
    import importlib
    units = importlib.reload(units)
    gem_data = importlib.reload(gem_data)
    ring = importlib.reload(ring)
    gems = importlib.reload(gems)
    cutters = importlib.reload(cutters)
    cutters_boolean = importlib.reload(cutters_boolean)
    prongs = importlib.reload(prongs)
    materials = importlib.reload(materials)
    workspace = importlib.reload(workspace)
    radial_array = importlib.reload(radial_array)

modules = (
    units,
    ring,
    gems,
    cutters,
    cutters_boolean,
    prongs,
    materials,
    workspace,
    radial_array,
)


def register():
    for mod in modules:
        if hasattr(mod, "register"):
            mod.register()


def unregister():
    for mod in reversed(modules):
        if hasattr(mod, "unregister"):
            mod.unregister()
