"""
WindowsCleaner — Main Application Window
Built with CustomTkinter for a modern dark UI.
"""
import json
import os
import threading
import logging
from pathlib import Path

import customtkinter as ctk

from gui.tabs.debloat_tab import DebloatTab
from gui.tabs.tweaks_tab import TweaksTab
from gui.tabs.services_tab import ServicesTab
from gui.tabs.about_tab import AboutTab

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = BASE_DIR / "config"

# ── Theme ──────────────────────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

ACCENT   = "#2563EB"   # blue-600
SUCCESS  = "#16A34A"   # green-600
WARNING  = "#D97706"   # amber-600
DANGER   = "#DC2626"   # red-600
BG_DARK  = "#0F172A"   # slate-900
BG_CARD  = "#1E293B"   # slate-800
FG_MUTED = "#94A3B8"   # slate-400
FG_TEXT  = "#F1F5F9"   # slate-100


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("WindowsCleaner  —  Fresh Install Optimizer")
        self.geometry("1100x700")
        self.minsize(900, 580)
        self.configure(fg_color=BG_DARK)

        self._load_configs()
        self._build_ui()

    # ── Config loading ─────────────────────────────────────────────────────────
    def _load_configs(self):
        def load(name):
            path = CONFIG_DIR / name
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        self.apps_data     = load("apps.json")
        self.tweaks_data   = load("tweaks.json")
        self.services_data = load("services.json")

    # ── UI Construction ────────────────────────────────────────────────────────
    def _build_ui(self):
        # ── Left sidebar ──
        self.sidebar = ctk.CTkFrame(self, width=220, fg_color=BG_CARD, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo / title
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", padx=20, pady=(28, 24))

        ctk.CTkLabel(
            logo_frame, text="🧹", font=ctk.CTkFont(size=36)
        ).pack()
        ctk.CTkLabel(
            logo_frame, text="WindowsCleaner",
            font=ctk.CTkFont(size=16, weight="bold"), text_color=FG_TEXT
        ).pack()
        ctk.CTkLabel(
            logo_frame, text="Fresh Install Optimizer",
            font=ctk.CTkFont(size=11), text_color=FG_MUTED
        ).pack()

        ctk.CTkFrame(self.sidebar, height=1, fg_color="#334155").pack(fill="x", padx=16, pady=4)

        # Nav buttons
        self._nav_buttons = []
        nav_items = [
            ("💣  Debloat",   "debloat"),
            ("🔒  Privacy",   "tweaks_privacy"),
            ("⚙️  Tweaks",    "tweaks_ui"),
            ("🔧  Services",  "services"),
            ("ℹ️  About",     "about"),
        ]
        for label, tab_id in nav_items:
            btn = ctk.CTkButton(
                self.sidebar,
                text=label,
                anchor="w",
                height=42,
                corner_radius=8,
                font=ctk.CTkFont(size=13),
                fg_color="transparent",
                hover_color="#334155",
                text_color=FG_TEXT,
                command=lambda tid=tab_id: self._switch_tab(tid),
            )
            btn.pack(fill="x", padx=12, pady=2)
            self._nav_buttons.append((tab_id, btn))

        # Version label at bottom
        ctk.CTkLabel(
            self.sidebar, text="v1.0.0  •  Windows 10/11",
            font=ctk.CTkFont(size=10), text_color=FG_MUTED
        ).pack(side="bottom", pady=16)

        # ── Main content area ──
        self.content = ctk.CTkFrame(self, fg_color=BG_DARK, corner_radius=0)
        self.content.pack(side="left", fill="both", expand=True)

        # Status bar at the bottom
        self.status_bar = ctk.CTkFrame(self.content, height=32, fg_color=BG_CARD, corner_radius=0)
        self.status_bar.pack(side="bottom", fill="x")
        self.status_var = ctk.StringVar(value="Ready")
        ctk.CTkLabel(
            self.status_bar, textvariable=self.status_var,
            font=ctk.CTkFont(size=11), text_color=FG_MUTED, anchor="w"
        ).pack(side="left", padx=16)
        self.progress = ctk.CTkProgressBar(self.status_bar, width=160, height=10)
        self.progress.pack(side="right", padx=16, pady=11)
        self.progress.set(0)

        # Tab container
        self.tab_container = ctk.CTkFrame(self.content, fg_color="transparent")
        self.tab_container.pack(fill="both", expand=True, padx=0, pady=0)

        # ── Build all tab frames ──
        self._tabs: dict[str, ctk.CTkFrame] = {}

        debloat = DebloatTab(self.tab_container, self.apps_data, self._set_status, self.progress)
        debloat.place(relx=0, rely=0, relwidth=1, relheight=1)
        self._tabs["debloat"] = debloat

        tweaks_p = TweaksTab(
            self.tab_container, self.tweaks_data, self._set_status, self.progress,
            category_filter="Privacy"
        )
        tweaks_p.place(relx=0, rely=0, relwidth=1, relheight=1)
        self._tabs["tweaks_privacy"] = tweaks_p

        tweaks_ui = TweaksTab(
            self.tab_container, self.tweaks_data, self._set_status, self.progress,
            category_filter=None, exclude_categories=["Privacy"]
        )
        tweaks_ui.place(relx=0, rely=0, relwidth=1, relheight=1)
        self._tabs["tweaks_ui"] = tweaks_ui

        svc_tab = ServicesTab(
            self.tab_container, self.services_data, self._set_status, self.progress
        )
        svc_tab.place(relx=0, rely=0, relwidth=1, relheight=1)
        self._tabs["services"] = svc_tab

        about = AboutTab(self.tab_container)
        about.place(relx=0, rely=0, relwidth=1, relheight=1)
        self._tabs["about"] = about

        self._switch_tab("debloat")

    # ── Tab switching ──────────────────────────────────────────────────────────
    def _switch_tab(self, tab_id: str):
        for tid, btn in self._nav_buttons:
            if tid == tab_id:
                btn.configure(fg_color=ACCENT, text_color="#FFFFFF")
            else:
                btn.configure(fg_color="transparent", text_color=FG_TEXT)

        for tid, frame in self._tabs.items():
            if tid == tab_id:
                frame.lift()

    # ── Status helpers ─────────────────────────────────────────────────────────
    def _set_status(self, msg: str):
        self.status_var.set(msg)
        self.update_idletasks()
