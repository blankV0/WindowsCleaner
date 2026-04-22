"""
WindowsCleaner — Entry Point
Requests admin elevation if not already running as admin.
"""
import sys
import os
import ctypes
import logging
from pathlib import Path


def is_admin() -> bool:
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False


def elevate():
    """Re-launch the current script as administrator."""
    script = Path(sys.argv[0]).resolve()
    params = " ".join([f'"{a}"' for a in sys.argv[1:]])
    ctypes.windll.shell32.ShellExecuteW(
        None, "runas", sys.executable, f'"{script}" {params}', None, 1
    )
    sys.exit(0)


def setup_logging():
    log_path = Path(__file__).parent / "windowscleaner.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s  %(levelname)-8s  %(name)s  —  %(message)s",
        handlers=[
            logging.FileHandler(log_path, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ]
    )


def main():
    setup_logging()
    logger = logging.getLogger("main")

    if not is_admin():
        logger.warning("Not running as admin — requesting elevation…")
        elevate()
        return

    logger.info("Running as Administrator ✓")

    # Add project root to path so core/gui imports work
    project_root = Path(__file__).parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

    try:
        from gui.app import App
        app = App()
        app.mainloop()
    except Exception as e:
        logger.exception(f"Fatal error: {e}")
        raise


if __name__ == "__main__":
    main()
