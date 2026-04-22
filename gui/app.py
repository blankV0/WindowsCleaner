"""
WindowsCleaner v2.0 -- Main Application Window
Modern dark UI with full feature expansion.
"""
import json
import logging
from pathlib import Path

import customtkinter as ctk

from gui.tabs.debloat_tab     import DebloatTab
from gui.tabs.tweaks_tab      import TweaksTab
from gui.tabs.services_tab    import ServicesTab
from gui.tabs.about_tab       import AboutTab
from gui.tabs.home_tab        import HomeTab
from gui.tabs.performance_tab import PerformanceTab
from gui.tabs.network_tab     import NetworkTab
from gui.tabs.updates_tab     import UpdatesTab

from gui.theme import (
    BG_MAIN, BG_SIDEBAR, BG_CARD, BG_CARD2, BORDER,
    BLUE, PURPLE, GREEN, RED, AMBER, CYAN, ORANGE, PINK,
    TEXT, MUTED, SUBMUTED,
    FONT_BODY, FONT_SMALL,
    init_fonts, dim,
)

logger = logging.getLogger(__name__)

BASE_DIR   = Path(__file__).resolve().parent.parent
CONFIG_DIR = BASE_DIR / "config"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

NAV_ITEMS = [
    ("home",        "Home",          BLUE),
    ("debloat",     "Debloat",       RED),
    ("privacy",     "Privacy",       BLUE),
    ("ai",          "AI Features",   PURPLE),
    ("ui",          "System Tweaks", CYAN),
    ("performance", "Performance",   ORANGE),
    ("network",     "Network",       CYAN),
    ("updates",     "Updates",       GREEN),
    ("services",    "Services",      AMBER),
    ("about",       "About",         MUTED),
]

NAV_ICONS = {
    "home": "Home", "debloat": "Debloat", "privacy": "Privacy",
    "ai": "AI", "ui": "System", "performance": "Perf",
    "network": "Network", "updates": "Updates", "services": "Services", "about": "About",
}

EMOJIS = {
    "home": "🏠", "debloat": "💣", "privacy": "🔒", "ai": "🤖",
    "ui": "⚙️", "performance": "⚡", "network": "🌐",
    "updates": "🔄", "services": "🔧", "about": "ℹ️",
}


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        init_fonts()   # must be called after CTk root exists
        self.title("WindowsCleaner  --  v2.0")
        self.geometry("1200x740")
        self.minsize(960, 600)
        self.configure(fg_color=BG_MAIN)
        self._active_tab = "home"
        self._load_configs()
        self._build_ui()

    def _load_configs(self):
        def load(name):
            with open(CONFIG_DIR / name, encoding="utf-8") as f:
                return json.load(f)
        self.apps_data     = load("apps.json")
        self.tweaks_data   = load("tweaks.json")
        self.services_data = load("services.json")

    def _build_ui(self):
        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=245, fg_color=BG_SIDEBAR, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", padx=20, pady=(24, 14))
        ctk.CTkLabel(logo_frame, text="🧹", font=ctk.CTkFont(size=40)).pack()
        ctk.CTkLabel(logo_frame, text="WindowsCleaner",
                     font=ctk.CTkFont(size=16, weight="bold"), text_color=TEXT).pack()
        ctk.CTkLabel(logo_frame, text="Fresh Install Optimizer",
                     font=ctk.CTkFont(size=10), text_color=MUTED).pack()

        ctk.CTkFrame(self.sidebar, height=1, fg_color=BORDER).pack(fill="x", padx=16, pady=6)

        self._nav_btns: dict[str, ctk.CTkButton] = {}
        for tab_id, label, color in NAV_ITEMS:
            icon = EMOJIS.get(tab_id, "")
            btn = ctk.CTkButton(
                self.sidebar,
                text=f"{icon}  {label}",
                anchor="w", height=40, corner_radius=8,
                font=ctk.CTkFont(size=13),
                fg_color="transparent", hover_color=BG_CARD,
                text_color=MUTED,
                command=lambda tid=tab_id: self._switch_tab(tid),
            )
            btn.pack(fill="x", padx=10, pady=1)
            self._nav_btns[tab_id] = btn

        ctk.CTkLabel(self.sidebar, text="v2.0  Windows 10/11",
                     font=ctk.CTkFont(size=10), text_color=SUBMUTED
                     ).pack(side="bottom", pady=16)

        # Main content
        self.content = ctk.CTkFrame(self, fg_color=BG_MAIN, corner_radius=0)
        self.content.pack(side="left", fill="both", expand=True)

        # Status bar
        status_bar = ctk.CTkFrame(self.content, height=30, fg_color=BG_CARD, corner_radius=0)
        status_bar.pack(side="bottom", fill="x")
        status_bar.pack_propagate(False)
        self._status_var = ctk.StringVar(value="Ready")
        ctk.CTkLabel(status_bar, textvariable=self._status_var,
                     font=ctk.CTkFont(size=11), text_color=MUTED, anchor="w"
                     ).pack(side="left", padx=16, fill="y")
        self._progress = ctk.CTkProgressBar(status_bar, width=200, height=8, corner_radius=4)
        self._progress.pack(side="right", padx=16, pady=11)
        self._progress.set(0)

        # Tab container
        self._tab_container = ctk.CTkFrame(self.content, fg_color="transparent")
        self._tab_container.pack(fill="both", expand=True)

        self._tabs: dict[str, ctk.CTkFrame] = {}

        def reg(tab_id, frame):
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)
            self._tabs[tab_id] = frame

        reg("home", HomeTab(
            self._tab_container,
            navigate_cb=self._switch_tab,
            set_status_cb=self._set_status,
            progress_bar=self._progress,
        ))
        reg("debloat", DebloatTab(
            self._tab_container, self.apps_data, self._set_status, self._progress
        ))
        reg("privacy", TweaksTab(
            self._tab_container, self.tweaks_data, self._set_status, self._progress,
            include_categories=["Privacy"],
            tab_title="Privacy", tab_subtitle="Disable telemetry, tracking, ads, Cortana and Bing",
            tab_icon="🔒", tab_color=BLUE,
        ))
        reg("ai", TweaksTab(
            self._tab_container, self.tweaks_data, self._set_status, self._progress,
            include_categories=["AI"],
            tab_title="AI Features", tab_subtitle="Disable Copilot, Recall, Click To Do, Edge AI and more",
            tab_icon="🤖", tab_color=PURPLE,
        ))
        reg("ui", TweaksTab(
            self._tab_container, self.tweaks_data, self._set_status, self._progress,
            include_categories=["UI", "Security", "System"],
            tab_title="System Tweaks", tab_subtitle="Explorer, taskbar, context menu, accessibility and security",
            tab_icon="⚙️", tab_color=CYAN,
        ))
        reg("performance", PerformanceTab(
            self._tab_container, self.tweaks_data, self._set_status, self._progress
        ))
        reg("network", NetworkTab(
            self._tab_container, self.tweaks_data, self._set_status, self._progress
        ))
        reg("updates", UpdatesTab(
            self._tab_container, self.tweaks_data, self._set_status, self._progress
        ))
        reg("services", ServicesTab(
            self._tab_container, self.services_data, self._set_status, self._progress
        ))
        reg("about", AboutTab(self._tab_container, self._set_status))

        self._switch_tab("home")

    def _switch_tab(self, tab_id: str):
        if tab_id not in self._tabs:
            return
        self._active_tab = tab_id
        self._tabs[tab_id].lift()
        for tid, btn in self._nav_btns.items():
            if tid == tab_id:
                color = next((c for t, _, c in NAV_ITEMS if t == tid), BLUE)
                btn.configure(fg_color=dim(color, 0.20), text_color=TEXT)
            else:
                btn.configure(fg_color="transparent", text_color=MUTED)

    def _set_status(self, msg: str):
        self._status_var.set(msg)
