"""
Home Tab — Dashboard with system info and quick action cards.
"""
import os
import platform
import subprocess
import threading
import ctypes
import logging
from pathlib import Path
import customtkinter as ctk

from gui.theme import (
    BG_MAIN, BG_CARD, BG_CARD2, BORDER, BLUE, BLUE_DIM, PURPLE, GREEN,
    RED, AMBER, CYAN, ORANGE, PINK, TEXT, MUTED, SUBMUTED,
    FONT_H1, FONT_H2, FONT_BODY, FONT_SMALL, make_card, make_tab_header, dim
)

logger = logging.getLogger(__name__)


def _get_win_version() -> str:
    try:
        build = platform.version().split(".")[-1]
        rel = platform.release()
        return f"Windows {rel}  (Build {build})"
    except Exception:
        return "Windows"


def _get_username() -> str:
    return os.environ.get("USERNAME", os.environ.get("USER", "User"))


def _get_pc_name() -> str:
    try:
        return os.environ.get("COMPUTERNAME", platform.node())
    except Exception:
        return "PC"


def _get_ram_gb() -> str:
    try:
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]
        mem = MEMORYSTATUSEX()
        mem.dwLength = ctypes.sizeof(mem)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
        total_gb = mem.ullTotalPhys / (1024**3)
        avail_gb = mem.ullAvailPhys / (1024**3)
        return f"{avail_gb:.1f} GB free / {total_gb:.1f} GB total"
    except Exception:
        return "Unknown"


def _get_disk_info() -> str:
    try:
        free_bytes = ctypes.c_ulonglong(0)
        total_bytes = ctypes.c_ulonglong(0)
        ctypes.windll.kernel32.GetDiskFreeSpaceExW(
            "C:\\", None, ctypes.byref(total_bytes), ctypes.byref(free_bytes)
        )
        free_gb = free_bytes.value / (1024**3)
        total_gb = total_bytes.value / (1024**3)
        return f"{free_gb:.1f} GB free / {total_gb:.1f} GB total"
    except Exception:
        return "Unknown"


class HomeTab(ctk.CTkFrame):
    def __init__(self, parent, navigate_cb, set_status_cb, progress_bar):
        super().__init__(parent, fg_color=BG_MAIN, corner_radius=0)
        self._navigate = navigate_cb
        self._set_status = set_status_cb
        self._progress = progress_bar
        self._build()

    def _build(self):
        # Header
        make_tab_header(
            self, "Dashboard", "System overview and quick actions", "🏠", BLUE
        ).pack(fill="x")

        # Scrollable content
        scroll = ctk.CTkScrollableFrame(self, fg_color=BG_MAIN, scrollbar_button_color=BORDER)
        scroll.pack(fill="both", expand=True, padx=0, pady=0)

        content = ctk.CTkFrame(scroll, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=24, pady=20)

        # ── System Info Card ──────────────────────────────────────────────────
        info_card = make_card(content)
        info_card.pack(fill="x", pady=(0, 16))

        hdr = ctk.CTkFrame(info_card, fg_color="transparent")
        hdr.pack(fill="x", padx=16, pady=(14, 8))
        ctk.CTkFrame(hdr, width=4, height=18, fg_color=CYAN, corner_radius=2).pack(
            side="left", padx=(0, 8)
        )
        ctk.CTkLabel(hdr, text="System Information", font=FONT_H2, text_color=TEXT).pack(
            side="left"
        )

        grid = ctk.CTkFrame(info_card, fg_color="transparent")
        grid.pack(fill="x", padx=16, pady=(0, 16))
        grid.columnconfigure((0, 1, 2, 3), weight=1)

        specs = [
            ("💻  PC Name",   _get_pc_name(),   BLUE),
            ("👤  User",      _get_username(),  CYAN),
            ("🪟  Windows",   _get_win_version(), PURPLE),
            ("🧠  RAM",       _get_ram_gb(),    ORANGE),
            ("💾  Drive C:",  _get_disk_info(), GREEN),
        ]
        for i, (label, val, col) in enumerate(specs):
            cell = ctk.CTkFrame(grid, fg_color=BG_CARD2, corner_radius=8)
            cell.grid(row=i // 3, column=i % 3, padx=6, pady=6, sticky="ew")
            ctk.CTkLabel(cell, text=label, font=FONT_SMALL, text_color=col).pack(
                anchor="w", padx=12, pady=(8, 2)
            )
            ctk.CTkLabel(cell, text=val, font=FONT_BODY, text_color=TEXT).pack(
                anchor="w", padx=12, pady=(0, 8)
            )

        # ── Safety First ─────────────────────────────────────────────────────
        safe_card = make_card(content)
        safe_card.pack(fill="x", pady=(0, 16))

        safe_hdr = ctk.CTkFrame(safe_card, fg_color="transparent")
        safe_hdr.pack(fill="x", padx=16, pady=(14, 6))
        ctk.CTkFrame(safe_hdr, width=4, height=18, fg_color=AMBER, corner_radius=2).pack(
            side="left", padx=(0, 8)
        )
        ctk.CTkLabel(safe_hdr, text="⚠️  Safety First — Always create a restore point before tweaking",
                     font=FONT_H2, text_color=AMBER).pack(side="left")

        ctk.CTkLabel(
            safe_card,
            text="System Restore lets you undo all changes if something goes wrong. Takes ~30 seconds.",
            font=FONT_BODY, text_color=MUTED, anchor="w"
        ).pack(fill="x", padx=16, pady=(0, 10))

        ctk.CTkButton(
            safe_card,
            text="🛡️  Create System Restore Point",
            height=40,
            fg_color=AMBER, hover_color="#D97706",
            text_color="#0F172A",
            font=ctk.CTkFont(size=13, weight="bold"),
            corner_radius=8,
            command=self._create_restore_point
        ).pack(anchor="w", padx=16, pady=(0, 16))

        # ── Quick Actions ─────────────────────────────────────────────────────
        qa_hdr = ctk.CTkFrame(content, fg_color="transparent")
        qa_hdr.pack(fill="x", pady=(0, 10))
        ctk.CTkFrame(qa_hdr, width=4, height=18, fg_color=BLUE, corner_radius=2).pack(
            side="left", padx=(0, 8)
        )
        ctk.CTkLabel(qa_hdr, text="Quick Navigation", font=FONT_H2, text_color=TEXT).pack(
            side="left"
        )

        cards_frame = ctk.CTkFrame(content, fg_color="transparent")
        cards_frame.pack(fill="x")
        cards_frame.columnconfigure((0, 1, 2, 3), weight=1)

        quick_actions = [
            ("💣", "Debloat",       "Remove pre-installed\nbloatware apps",       "debloat",    RED),
            ("🔒", "Privacy",       "Disable telemetry,\nads & tracking",          "privacy",    BLUE),
            ("🤖", "AI Features",   "Kill Copilot, Recall\n& Edge AI",             "ai",         PURPLE),
            ("⚡", "Performance",   "Power plans, cleanup\n& gaming tweaks",       "performance",ORANGE),
            ("🌐", "Network",       "DNS switcher,\nIPv6 & optimization",          "network",    CYAN),
            ("🔄", "Updates",       "Control Windows Update\nbehavior",            "updates",    GREEN),
            ("🔧", "Services",      "Disable telemetry\n& bloat services",         "services",   AMBER),
            ("⚙️", "System Tweaks", "UI, Explorer\n& accessibility tweaks",        "ui",         PINK),
        ]

        for i, (icon, title, desc, nav_key, col) in enumerate(quick_actions):
            card = ctk.CTkFrame(
                cards_frame, fg_color=BG_CARD, corner_radius=10,
                border_width=1, border_color=BORDER
            )
            card.grid(row=i // 4, column=i % 4, padx=6, pady=6, sticky="nsew")

            # Colored top strip
            ctk.CTkFrame(card, height=4, fg_color=col, corner_radius=0).pack(
                fill="x", side="top"
            )

            icon_lbl = ctk.CTkLabel(card, text=icon, font=ctk.CTkFont(size=28))
            icon_lbl.pack(pady=(14, 4))

            ctk.CTkLabel(card, text=title, font=FONT_H2, text_color=TEXT).pack()
            ctk.CTkLabel(card, text=desc, font=FONT_SMALL, text_color=MUTED,
                         justify="center").pack(pady=(2, 10))

            ctk.CTkButton(
                card, text="Open →", height=30,
                fg_color=dim(col, 0.13), hover_color=dim(col, 0.27),
                text_color=col, font=ctk.CTkFont(size=12, weight="bold"),
                corner_radius=6, border_width=1, border_color=col,
                command=lambda k=nav_key: self._navigate(k)
            ).pack(pady=(0, 14), padx=14, fill="x")

    def _create_restore_point(self):
        self._set_status("Creating system restore point…")
        self._progress.set(0.2)

        def worker():
            try:
                ps = (
                    'powershell -NonInteractive -Command "'
                    'Enable-ComputerRestore -Drive C:\\; '
                    'Checkpoint-Computer -Description \\"WindowsCleaner Backup\\" '
                    '-RestorePointType MODIFY_SETTINGS"'
                )
                result = subprocess.run(
                    ps, shell=True, capture_output=True, text=True,
                    creationflags=subprocess.CREATE_NO_WINDOW, timeout=60
                )
                ok = result.returncode == 0
            except Exception as e:
                logger.error(f"Restore point error: {e}")
                ok = False

            self.after(0, lambda: self._set_status(
                "✅  Restore point created successfully!" if ok
                else "❌  Failed to create restore point — try running as Administrator"
            ))
            self.after(0, lambda: self._progress.set(1.0 if ok else 0.0))

        threading.Thread(target=worker, daemon=True).start()
