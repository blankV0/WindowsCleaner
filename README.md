# WindowsCleaner 🧹

**Fresh Install Windows Optimizer** — A Python + CustomTkinter GUI app to debloat Windows, disable telemetry, tweak privacy settings, and disable unnecessary services.

Inspired by [Win11Debloat](https://github.com/Raphire/Win11Debloat) (45k ⭐) and [WinUtil](https://github.com/ChrisTitusTech/winutil) (52k ⭐).

---

## Features

| Tab | What it does |
|---|---|
| 💣 **Debloat** | Remove preinstalled bloatware (Xbox, Teams, Cortana, Bing apps, etc.) |
| 🔒 **Privacy** | Disable telemetry, activity history, Bing search, Copilot, advertising ID |
| ⚙️ **Tweaks** | UI tweaks (taskbar, dark mode, file extensions), performance, security |
| 🔧 **Services** | Disable/re-enable Windows background services (DiagTrack, SysMain, etc.) |
| ℹ️ **About** | Quick actions: restart Explorer, reboot, open Event Viewer |

## Requirements

- Windows 10 or 11
- Python 3.10+
- Administrator privileges (app auto-requests elevation)

## Setup

```bash
pip install -r requirements.txt
python main.py
```

Or just double-click **Run.bat**.

## Project Structure

```
WindowsCleaner/
├── main.py                   # Entry point + UAC elevation
├── Run.bat                   # Launcher
├── requirements.txt
├── config/
│   ├── apps.json             # Bloatware app list
│   ├── tweaks.json           # Registry/system tweaks
│   └── services.json         # Services to disable
├── core/
│   ├── registry.py           # Registry read/write helpers
│   ├── apps.py               # AppX removal via PowerShell
│   ├── services.py           # Windows service management (sc.exe)
│   └── tweaks.py             # Tweak applier (registry + commands)
└── gui/
    ├── app.py                # Main CustomTkinter window
    └── tabs/
        ├── debloat_tab.py
        ├── tweaks_tab.py
        ├── services_tab.py
        └── about_tab.py
```

## ⚠️ Disclaimer

Always create a System Restore point before running. Some tweaks may affect functionality you rely on.
