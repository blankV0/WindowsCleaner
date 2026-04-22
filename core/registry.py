"""
Core registry operations for WindowsCleaner.
Wraps winreg to handle HKCU/HKLM paths cleanly.
"""
import winreg
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Map friendly prefix to winreg root key constants
HIVE_MAP = {
    "HKLM": winreg.HKEY_LOCAL_MACHINE,
    "HKCU": winreg.HKEY_CURRENT_USER,
    "HKCR": winreg.HKEY_CLASSES_ROOT,
    "HKU":  winreg.HKEY_USERS,
    "HKCC": winreg.HKEY_CURRENT_CONFIG,
}

TYPE_MAP = {
    "DWord":      winreg.REG_DWORD,
    "String":     winreg.REG_SZ,
    "ExpandString": winreg.REG_EXPAND_SZ,
    "Binary":     winreg.REG_BINARY,
    "QWord":      winreg.REG_QWORD,
    "MultiString": winreg.REG_MULTI_SZ,
}


def _split_path(full_path: str):
    """Split 'HKLM:\\SOFTWARE\\...' into (root_key, subkey)."""
    # Handle both HKLM:\\ and HKLM:\\
    full_path = full_path.replace("/", "\\")
    parts = full_path.split("\\", 1)
    hive_str = parts[0].rstrip(":")
    subkey = parts[1] if len(parts) > 1 else ""
    root = HIVE_MAP.get(hive_str.upper())
    if root is None:
        raise ValueError(f"Unknown registry hive: {hive_str}")
    return root, subkey


def ensure_key_exists(full_path: str) -> bool:
    """Create all keys in the path if they don't exist."""
    try:
        root, subkey = _split_path(full_path)
        winreg.CreateKeyEx(root, subkey, 0, winreg.KEY_ALL_ACCESS)
        return True
    except Exception as e:
        logger.error(f"Failed to create registry key '{full_path}': {e}")
        return False


def set_value(full_path: str, name: str, value, reg_type: str = "DWord") -> bool:
    """Set a registry value, creating the key if necessary."""
    try:
        root, subkey = _split_path(full_path)
        winreg.CreateKeyEx(root, subkey, 0, winreg.KEY_ALL_ACCESS)
        with winreg.OpenKey(root, subkey, 0, winreg.KEY_SET_VALUE) as key:
            rtype = TYPE_MAP.get(reg_type, winreg.REG_DWORD)
            winreg.SetValueEx(key, name, 0, rtype, value)
        logger.info(f"Set registry: {full_path}\\{name} = {value} ({reg_type})")
        return True
    except PermissionError:
        logger.error(f"Permission denied setting registry: {full_path}\\{name} — run as admin")
        return False
    except Exception as e:
        logger.error(f"Failed to set registry value '{full_path}\\{name}': {e}")
        return False


def get_value(full_path: str, name: str) -> Optional[tuple]:
    """Read a registry value. Returns (value, type) or None."""
    try:
        root, subkey = _split_path(full_path)
        with winreg.OpenKey(root, subkey, 0, winreg.KEY_READ) as key:
            return winreg.QueryValueEx(key, name)
    except FileNotFoundError:
        return None
    except Exception as e:
        logger.debug(f"Could not read registry '{full_path}\\{name}': {e}")
        return None


def delete_value(full_path: str, name: str) -> bool:
    """Delete a registry value."""
    try:
        root, subkey = _split_path(full_path)
        with winreg.OpenKey(root, subkey, 0, winreg.KEY_SET_VALUE) as key:
            winreg.DeleteValue(key, name)
        logger.info(f"Deleted registry value: {full_path}\\{name}")
        return True
    except FileNotFoundError:
        return True  # Already gone, that's fine
    except Exception as e:
        logger.error(f"Failed to delete registry value: {e}")
        return False
