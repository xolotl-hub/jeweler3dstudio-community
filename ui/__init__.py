"""Jeweler 3D Community UI panels, workspace tools, and translations."""
_needs_reload = "bpy" in locals()
import bpy
from . import i18n, panels, pie_header, properties_panels, workspace_tools
if _needs_reload:
    import importlib
    i18n = importlib.reload(i18n)
    panels = importlib.reload(panels)
    pie_header = importlib.reload(pie_header)
    properties_panels = importlib.reload(properties_panels)
    workspace_tools = importlib.reload(workspace_tools)
modules = (i18n, panels, pie_header, properties_panels, workspace_tools)
def register():
    for mod in modules:
        if hasattr(mod, "register"):
            mod.register()
def unregister():
    for mod in reversed(modules):
        if hasattr(mod, "unregister"):
            mod.unregister()
