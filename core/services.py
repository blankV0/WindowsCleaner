"""
Manages Windows services — query, stop, disable, enable.
"""
import subprocess
import logging
import ctypes
from typing import Callable, Optional

logger = logging.getLogger(__name__)


def _sc(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["sc"] + args,
        capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW
    )


def get_service_status(name: str) -> str:
    """Return 'running', 'stopped', 'disabled', or 'unknown'."""
    try:
        result = _sc(["query", name])
        if "RUNNING" in result.stdout:
            return "running"
        if "STOPPED" in result.stdout:
            return "stopped"
        if result.returncode != 0:
            return "not_found"
        return "unknown"
    except Exception:
        return "unknown"


def get_service_start_type(name: str) -> str:
    """Return 'auto', 'manual', 'disabled', or 'unknown'."""
    try:
        result = _sc(["qc", name])
        out = result.stdout.upper()
        if "DISABLED" in out:
            return "disabled"
        if "AUTO_START" in out or "AUTO START" in out:
            return "auto"
        if "DEMAND_START" in out or "DEMAND START" in out:
            return "manual"
        return "unknown"
    except Exception:
        return "unknown"


def stop_service(name: str) -> bool:
    """Stop a running service."""
    result = _sc(["stop", name])
    ok = result.returncode == 0 or "STOPPED" in result.stdout
    if ok:
        logger.info(f"Stopped service: {name}")
    else:
        logger.warning(f"Could not stop service '{name}': {result.stderr.strip()}")
    return ok


def disable_service(name: str) -> bool:
    """Stop and disable a service."""
    stop_service(name)
    result = _sc(["config", name, "start=", "disabled"])
    ok = result.returncode == 0
    if ok:
        logger.info(f"Disabled service: {name}")
    else:
        logger.warning(f"Could not disable service '{name}': {result.stderr.strip()}")
    return ok


def enable_service(name: str, start_type: str = "demand") -> bool:
    """Re-enable a disabled service (demand = manual, auto = automatic)."""
    result = _sc(["config", name, "start=", start_type])
    ok = result.returncode == 0
    if ok:
        logger.info(f"Enabled service '{name}' as {start_type}")
    else:
        logger.warning(f"Could not enable service '{name}': {result.stderr.strip()}")
    return ok


def disable_services(names: list[str], callback: Optional[Callable] = None) -> dict[str, bool]:
    """Disable multiple services, calling callback(name, success) for each."""
    results = {}
    for name in names:
        ok = disable_service(name)
        results[name] = ok
        if callback:
            callback(name, ok)
    return results
