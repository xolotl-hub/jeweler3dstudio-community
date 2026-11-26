"""
Jeweler 3D Community - Scene PropertyGroup Helpers & Callbacks
Update callbacks and cross-tier scene validation for J3D_SceneSettings.
"""

import bpy


def on_gem_cut_update(self, context) -> None:
    """Resets or validates gem_size_preset when gem_cut changes to prevent stale enum keys."""
    try:
        from ...core.gems import CUT_COMMERCIAL_SIZES, GLOBAL_COMMERCIAL_SIZES
        sizes_list = CUT_COMMERCIAL_SIZES.get(self.gem_cut, GLOBAL_COMMERCIAL_SIZES)
        valid_keys = {item[0] for item in sizes_list}
        valid_keys.add("CUSTOM")
        if self.gem_size_preset not in valid_keys and sizes_list:
            self.gem_size_preset = sizes_list[0][0]
    except Exception:
        pass


def validate_all_scenes_gem_cut() -> None:
    """Reset unavailable gem cuts saved in older scenes to the supported default."""
    try:
        from ...core.gems import AVAILABLE_CUTS
        for scn in bpy.data.scenes:
            j3d = getattr(scn, "j3d", None)
            if j3d:
                cut = getattr(j3d, "gem_cut", "")
                if not cut or cut not in AVAILABLE_CUTS:
                    try:
                        j3d.gem_cut = "ROUND"
                    except Exception:
                        pass
    except Exception:
        pass


@bpy.app.handlers.persistent
def on_load_post_validate_gem_cut(dummy1=None, dummy2=None) -> None:
    """Handler load_post para sanear gem_cut en archivos antiguos o cross-tier."""
    validate_all_scenes_gem_cut()
