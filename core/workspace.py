"""
Jeweler 3D Community - Core Workspace Setup Module
Provides 1-click and auto-initialized 'Jeweler 3D' workspace creation
replacing the bottom timeline with an Asset Browser linked to the material library.
"""

from typing import Optional, Any
import bpy
ASSET_LIBRARY_NAME = "Jeweler 3D Studio"

def ensure_asset_library_registered(context=None) -> bool:
    return False


def find_bottom_area(screen: Any) -> Optional[Any]:
    """Finds the bottom-most area (typically Timeline/DopeSheet or lowest Y non-Preferences area)."""
    if not hasattr(screen, "areas") or not screen.areas:
        return None
    for area in screen.areas:
        if getattr(area, "type", "") in ("DOPESHEET_EDITOR", "TIMELINE"):
            return area
    candidates = [a for a in screen.areas if getattr(a, "type", "") != "PREFERENCES"]
    return min(candidates, key=lambda a: getattr(a, "y", 0)) if candidates else None


def _apply_asset_browser_params(area: Any) -> None:
    """Point Asset Browser space params at the Jeweler 3D Studio asset library."""
    space = getattr(area, "spaces", None)
    active_space = getattr(space, "active", None) if space else None
    params = getattr(active_space, "params", None) if active_space else None
    if params is None:
        return
    if hasattr(params, "asset_library_reference"):
        try:
            params.asset_library_reference = ASSET_LIBRARY_NAME
        except Exception:
            pass
    if hasattr(params, "display_mode"):
        try:
            params.display_mode = "THUMBNAIL"
        except Exception:
            pass


def configure_bottom_area_as_asset_browser(area: Any) -> bool:
    """Configures target area into an Asset Browser pointed at Jeweler 3D Studio library."""
    if area is None:
        return False
    try:
        if hasattr(area, "ui_type"):
            try:
                area.ui_type = "ASSETS"
            except Exception:
                area.type = "FILE_BROWSER"
        else:
            area.type = "FILE_BROWSER"

        _apply_asset_browser_params(area)

        # Defer params once more because Blender initializes Asset Browser params on next UI tick
        timers = getattr(getattr(bpy, "app", None), "timers", None)
        if timers is not None and hasattr(timers, "register"):
            try:
                timers.register(lambda: (_apply_asset_browser_params(area), None)[1], first_interval=0.15)
            except Exception:
                pass
        return True
    except Exception:
        return False


def _window_has_view3d(win: Any) -> bool:
    screen = getattr(win, "screen", None)
    areas = getattr(screen, "areas", None) if screen is not None else None
    return bool(areas and any(getattr(a, "type", "") == "VIEW_3D" for a in areas))


def _get_active_window(context: Any) -> Optional[Any]:
    """Return the main window containing a 3D Viewport (never the Preferences popup)."""
    wm = getattr(getattr(bpy, "context", None), "window_manager", None)
    windows = list(getattr(wm, "windows", []) or []) if wm is not None else []
    for win in windows:
        if _window_has_view3d(win):
            return win
    ctx_win = getattr(context, "window", None) if context is not None else None
    if ctx_win is not None and _window_has_view3d(ctx_win):
        return ctx_win
    return windows[0] if windows else ctx_win


def _reorder_workspace_to_front(win: Any, ws: Any) -> None:
    """Move target workspace to the first tab position when supported by Blender."""
    if win is None or ws is None or not hasattr(bpy.ops, "workspace"):
        return
    reorder = getattr(bpy.ops.workspace, "reorder_to_front", None)
    if reorder is None:
        return
    try:
        if hasattr(bpy.context, "temp_override"):
            with bpy.context.temp_override(window=win, workspace=ws):
                reorder()
        else:
            reorder()
    except Exception:
        pass


def _place_workspace_tab(win: Any, ws: Any, anchor_ws: Any, make_first: bool) -> None:
    """Place workspace as first tab (Lab/LabX) or immediately after Layout/anchor."""
    if make_first:
        _reorder_workspace_to_front(win, ws)
        return
    if anchor_ws is not None and anchor_ws != ws:
        _reorder_workspace_to_front(win, ws)
        _reorder_workspace_to_front(win, anchor_ws)


def setup_jeweler_workspace(
    context: Any,
    workspace_name: str = "Jeweler 3D",
    make_first: bool = False,
    activate: bool = True,
) -> Optional[Any]:
    """Creates or switches to the dedicated 'Jeweler 3D' workspace without altering Layout."""
    ensure_asset_library_registered(context)
    if not hasattr(bpy, "data") or not hasattr(bpy.data, "workspaces"):
        return None

    win = _get_active_window(context)
    prev_ws = getattr(win, "workspace", None) if win is not None else None
    anchor_ws = bpy.data.workspaces.get("Layout") or prev_ws

    ws = bpy.data.workspaces.get(workspace_name)
    if ws is not None:
        _place_workspace_tab(win, ws, anchor_ws, make_first)
        if win is not None and activate:
            win.workspace = ws
        return ws

    try:
        if hasattr(bpy.ops, "workspace") and hasattr(bpy.ops.workspace, "duplicate"):
            before_names = set(bpy.data.workspaces.keys())
            if win is not None and hasattr(bpy.context, "temp_override"):
                with bpy.context.temp_override(window=win, screen=getattr(win, "screen", None)):
                    bpy.ops.workspace.duplicate()
            else:
                bpy.ops.workspace.duplicate()

            created = [w for w in bpy.data.workspaces if w.name not in before_names]
            new_ws = created[-1] if created else (getattr(win, "workspace", None) if win is not None else None)
            if new_ws is not None:
                new_ws.name = workspace_name
                _place_workspace_tab(win, new_ws, anchor_ws, make_first)
                for screen in getattr(new_ws, "screens", []):
                    bottom = find_bottom_area(screen)
                    if bottom is not None:
                        configure_bottom_area_as_asset_browser(bottom)
                if win is not None:
                    win.workspace = new_ws if activate else (prev_ws or new_ws)
                return new_ws
    except Exception as exc:
        print(f"[Jeweler 3D Workspace] Warning: could not create '{workspace_name}': {exc}")

    return getattr(win, "workspace", None) if win is not None else None


class J3DComm_OT_setup_workspace(bpy.types.Operator):
    """Setup or switch to dedicated Jeweler 3D Workspace with bottom Asset Browser"""
    bl_idname = "j3d_community.setup_workspace"
    bl_label = "Jeweler Workspace (Lab)"
    bl_description = "Switch to or generate dedicated Jeweler 3D Workspace with bottom Asset Browser"
    bl_options = {"REGISTER", "UNDO"}

    workspace_name: bpy.props.StringProperty(
        name="Workspace Name",
        description="Name of the workspace to create or activate",
        default="Jeweler 3D",
    )

    @classmethod
    def poll(cls, context: bpy.types.Context) -> bool:
        return _get_active_window(context) is not None

    def execute(self, context: bpy.types.Context) -> set:
        ws = setup_jeweler_workspace(context, self.workspace_name)
        if ws is not None:
            self.report({"INFO"}, f"Switched to '{getattr(ws, 'name', self.workspace_name)}' Workspace")
            return {"FINISHED"}
        self.report({"WARNING"}, "Could not initialize Jeweler Workspace")
        return {"CANCELLED"}


classes = (J3DComm_OT_setup_workspace,)


def register():
    for cls in classes:
        existing = getattr(bpy.types, cls.__name__, None)
        if existing is not None:
            try:
                bpy.utils.unregister_class(existing)
            except Exception:
                pass
        try:
            bpy.utils.register_class(cls)
        except Exception:
            pass


def unregister():
    for cls in reversed(classes):
        target = getattr(bpy.types, cls.__name__, cls)
        try:
            bpy.utils.unregister_class(target)
        except Exception:
            pass


_AUTO_MAKE_FIRST = False
_AUTO_ACTIVATE = False


def _deferred_setup_workspace() -> Optional[float]:
    try:
        if _get_active_window(getattr(bpy, "context", None)) is None:
            return 0.25
        setup_jeweler_workspace(bpy.context, make_first=_AUTO_MAKE_FIRST, activate=_AUTO_ACTIVATE)
    except Exception as exc:
        print(f"[Jeweler 3D Workspace] Deferred setup error: {exc}")
    return None


@bpy.app.handlers.persistent
def auto_setup_workspace_handler(dummy1=None, dummy2=None) -> None:
    """Deferred workspace initialization for load_post and addon register."""
    timers = getattr(getattr(bpy, "app", None), "timers", None)
    if timers is not None and hasattr(timers, "register"):
        try:
            timers.register(_deferred_setup_workspace, first_interval=0.25)
            return
        except Exception:
            pass
    try:
        setup_jeweler_workspace(bpy.context, make_first=_AUTO_MAKE_FIRST, activate=_AUTO_ACTIVATE)
    except Exception:
        pass
