"""
Removes Windows bloatware apps using PowerShell + Get-AppxPackage / winget.
"""
import subprocess
import logging
from typing import Callable, Optional

logger = logging.getLogger(__name__)


def _ps(command: str) -> subprocess.CompletedProcess:
    """Run a PowerShell command silently."""
    return subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", command],
        capture_output=True, text=True,
        creationflags=subprocess.CREATE_NO_WINDOW
    )


def is_app_installed(package_name: str) -> bool:
    """Check if an AppX package is installed (wildcard match)."""
    result = _ps(f"Get-AppxPackage -Name '*{package_name}*' | Select-Object -First 1 Name")
    return bool(result.stdout.strip())


def remove_appx(package_name: str) -> bool:
    """Remove an AppX package for the current user."""
    cmd = (
        f"Get-AppxPackage -Name '*{package_name}*' | Remove-AppxPackage -ErrorAction SilentlyContinue; "
        f"Get-AppxProvisionedPackage -Online | Where-Object DisplayName -like '*{package_name}*' | "
        f"Remove-AppxProvisionedPackage -Online -ErrorAction SilentlyContinue"
    )
    result = _ps(cmd)
    if result.returncode == 0:
        logger.info(f"Removed AppX: {package_name}")
        return True
    else:
        logger.warning(f"AppX remove issue for '{package_name}': {result.stderr.strip()[:200]}")
        # Return True if there's no error text (package was likely already gone)
        return "error" not in result.stderr.lower()


def uninstall_onedrive() -> bool:
    """Fully uninstall OneDrive including setup file."""
    cmd = (
        "taskkill /f /im OneDrive.exe 2>$null; "
        "Start-Sleep -Seconds 2; "
        "$paths = @("
        "  \"$env:SystemRoot\\System32\\OneDriveSetup.exe\","
        "  \"$env:SystemRoot\\SysWOW64\\OneDriveSetup.exe\","
        "  \"$env:LOCALAPPDATA\\Microsoft\\OneDrive\\OneDriveSetup.exe\""
        "); "
        "foreach ($p in $paths) { if (Test-Path $p) { & $p /uninstall 2>$null } }"
    )
    result = _ps(cmd)
    logger.info("OneDrive uninstall attempted")
    return result.returncode == 0


def remove_apps(
    app_packages: list[str],
    callback: Optional[Callable] = None
) -> dict[str, bool]:
    """
    Remove a list of AppX packages.
    callback(package_name, success) is called after each removal.
    """
    results = {}
    for pkg in app_packages:
        # Special handling for OneDrive
        if "onedrive" in pkg.lower():
            ok = uninstall_onedrive()
        else:
            ok = remove_appx(pkg)
        results[pkg] = ok
        if callback:
            callback(pkg, ok)
    return results


def get_installed_appx_packages() -> list[str]:
    """Return a list of currently installed AppX package names."""
    result = _ps("Get-AppxPackage | Select-Object -ExpandProperty Name")
    if result.returncode != 0:
        return []
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]
