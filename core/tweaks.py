"""
Applies system tweaks — registry edits, commands, and special actions.
"""
import os
import shutil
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


def _enable_ultimate_performance() -> bool:
    """Unlock and activate the Ultimate Performance power plan."""
    try:
        # Duplicate the hidden scheme
        result = subprocess.run(
            "powercfg /duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61",
            shell=True, capture_output=True, text=True,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        output = result.stdout.strip()
        # Extract the new GUID from output like "Power Scheme GUID: <guid>  ..."
        guid = None
        for part in output.split():
            if len(part) == 36 and part.count("-") == 4:
                guid = part
                break
        if guid:
            _run(f"powercfg /setactive {guid}")
        else:
            # Already exists — try setting active by scheme name
            _run("powercfg /setactive e9a42b02-d5df-448d-aa00-03f14749eb61")
        logger.info("Ultimate Performance power plan activated")
        return True
    except Exception as e:
        logger.error(f"Failed to enable Ultimate Performance: {e}")
        return False


def _delete_temp_files() -> bool:
    """Delete files in %TEMP% and C:\\Windows\\Temp."""
    deleted = 0
    errors = 0
    for folder in [os.environ.get("TEMP", ""), r"C:\Windows\Temp"]:
        if not folder or not os.path.isdir(folder):
            continue
        for entry in os.scandir(folder):
            try:
                if entry.is_dir(follow_symlinks=False):
                    shutil.rmtree(entry.path, ignore_errors=True)
                else:
                    os.remove(entry.path)
                deleted += 1
            except Exception:
                errors += 1
    logger.info(f"Temp cleanup: {deleted} items removed, {errors} skipped (in use)")
    return True


def _create_restore_point() -> bool:
    """Create a Windows System Restore Point via PowerShell."""
    try:
        ps = (
            'powershell -NonInteractive -Command "'
            'Enable-ComputerRestore -Drive C:\\; '
            'Checkpoint-Computer -Description \\"WindowsCleaner Backup\\" '
            '-RestorePointType \\"MODIFY_SETTINGS\\""'
        )
        result = subprocess.run(
            ps, shell=True, capture_output=True, text=True,
            creationflags=subprocess.CREATE_NO_WINDOW, timeout=60
        )
        logger.info(f"Restore point created: {result.stdout.strip()}")
        return result.returncode == 0
    except Exception as e:
        logger.error(f"Failed to create restore point: {e}")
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
        elif special == "ultimate_performance":
            ok = _enable_ultimate_performance()
            results.append(ok)
        elif special == "delete_temp":
            ok = _delete_temp_files()
            results.append(ok)
        elif special == "restore_point":
            ok = _create_restore_point()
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
