"""
Applies system tweaks — registry edits, commands, and special actions.
"""
import os
import subprocess
import logging
from typing import Callable, Optional

from core import registry
from core import services as svc_module

logger = logging.getLogger(__name__)


def _run(cmd: str) -> bool:
    """Run a shell command."""
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        return result.returncode == 0
    except Exception as e:
        logger.error(f"Command failed '{cmd}': {e}")
        return False


def _create_god_mode() -> bool:
    """Create a GodMode shortcut on the Desktop."""
    try:
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        god_path = os.path.join(desktop, "GodMode.{ED7BA470-8E54-465E-825C-99712043E01C}")
        if not os.path.exists(god_path):
            os.makedirs(god_path)
        logger.info("God Mode folder created on Desktop")
        return True
    except Exception as e:
        logger.error(f"Failed to create God Mode: {e}")
        return False


def apply_tweak(tweak: dict) -> bool:
    """
    Apply a single tweak definition (from tweaks.json).
    Returns True if all operations succeeded.
    """
    results = []

    # Registry operations
    if "registry" in tweak:
        for entry in tweak["registry"]:
            ok = registry.set_value(
                full_path=entry["path"],
                name=entry.get("name", ""),
                value=entry["value"],
                reg_type=entry.get("type", "DWord")
            )
            results.append(ok)

    # Service disable operations
    if "services" in tweak:
        for svc_name in tweak["services"]:
            ok = svc_module.disable_service(svc_name)
            results.append(ok)

    # Arbitrary shell command
    if "command" in tweak:
        ok = _run(tweak["command"])
        results.append(ok)

    # Special built-in actions
    if "special" in tweak:
        special = tweak["special"]
        if special == "god_mode":
            ok = _create_god_mode()
            results.append(ok)

    # If nothing was defined, return False
    if not results:
        return False

    return all(results)


def apply_tweaks(
    tweaks: list[dict],
    callback: Optional[Callable] = None
) -> dict[str, bool]:
    """
    Apply a list of tweak dicts.
    callback(tweak_id, success) called after each.
    """
    results = {}
    for tweak in tweaks:
        tweak_id = tweak.get("id", tweak.get("name", "unknown"))
        ok = apply_tweak(tweak)
        results[tweak_id] = ok
        if callback:
            callback(tweak_id, ok)
    return results


def is_tweak_applied(tweak: dict) -> bool:
    """
    Check whether a tweak is already applied by reading current system state.
    Returns True only if every checkable part matches the desired value.
    Tweaks that are purely command-based (no registry/services) return False (can't verify).
    """
    has_checkable = False

    if "registry" in tweak:
        has_checkable = True
        for entry in tweak["registry"]:
            name = entry.get("name", "")
            result = registry.get_value(entry["path"], name)
            if result is None:
                return False
            current_val = result[0]
            expected    = entry["value"]
            # Normalize to string for comparison (handles int vs str edge cases)
            if str(current_val).strip().lower() != str(expected).strip().lower():
                return False

    if "services" in tweak:
        has_checkable = True
        for svc_name in tweak["services"]:
            if svc_module.get_service_start_type(svc_name) != "disabled":
                return False

    if "special" in tweak:
        has_checkable = True
        if tweak["special"] == "god_mode":
            import os
            desktop  = os.path.join(os.path.expanduser("~"), "Desktop")
            god_path = os.path.join(desktop, "GodMode.{ED7BA470-8E54-465E-825C-99712043E01C}")
            return os.path.exists(god_path)

    return has_checkable  # True = all registry/service checks passed


def restart_explorer() -> bool:
    """Restart Windows Explorer to apply UI changes."""
    _run("taskkill /f /im explorer.exe")
    import time
    time.sleep(1)
    return _run("start explorer.exe")
