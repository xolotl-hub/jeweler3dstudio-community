"""
Jeweler 3D Community - Central Addon Entrypoint
Blender 4.2+ compatible extension registration and unregistration lifecycle management.
"""

_needs_reload = "bpy" in locals()

import bpy
from . import (
    core,
    ui,
)

if _needs_reload:
    import importlib
    core = importlib.reload(core)
    ui = importlib.reload(ui)


def register():
    """Register all addon submodules in sequential order."""
    core.register()
    ui.register()

    # --- AUTO-INITIALIZE JEWELER WORKSPACE (COMMUNITY) ---
    try:
        from .core.workspace import auto_setup_workspace_handler
        if auto_setup_workspace_handler not in bpy.app.handlers.load_post:
            bpy.app.handlers.load_post.append(auto_setup_workspace_handler)
        auto_setup_workspace_handler()
    except Exception:
        pass



def unregister():
    """Unregister all addon submodules in reverse order to prevent dependency errors."""
    ui.unregister()
    core.unregister()

    try:
        from .core.workspace import auto_setup_workspace_handler
        if auto_setup_workspace_handler in bpy.app.handlers.load_post:
            bpy.app.handlers.load_post.remove(auto_setup_workspace_handler)
    except Exception:
        pass



if __name__ == "__main__":
    register()
