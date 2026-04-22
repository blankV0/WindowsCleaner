"""
Debloat Tab — remove preinstalled Windows bloatware.
Checks installed packages on load and grays out already-removed apps.
"""
import threading
from typing import Callable

import customtkinter as ctk

from core.apps import get_installed_appx_packages
from gui.theme import (
    BG_MAIN, BG_CARD, BG_CARD2, BORDER, RED, GREEN, AMBER, TEXT, MUTED,
    FONT_H2, FONT_BODY, FONT_SMALL, make_tab_header
)

BG_DARK  = BG_MAIN
BG_ROW   = BG_CARD2
ACCENT   = RED
SUCCESS  = GREEN
WARNING  = AMBER
DANGER   = RED
FG_MUTED = MUTED
FG_TEXT  = TEXT

CATEGORIES = ["All", "Microsoft", "Games", "Third-party"]


class DebloatTab(ctk.CTkFrame):
    def __init__(self, parent, apps_data: list, set_status: Callable, progress_bar, **kwargs):
        super().__init__(parent, fg_color=BG_DARK, corner_radius=0, **kwargs)
        self.apps_data        = apps_data
        self.set_status       = set_status
        self.progress         = progress_bar
        self._checkboxes:     dict[str, ctk.CTkCheckBox] = {}
        self._vars:           dict[str, ctk.BooleanVar]  = {}
        self._installed_pkgs: set[str] = set()   # lowercased installed package names
        self._current_category = "All"
        self._build()
        # Check installed packages in the background after UI is ready
        threading.Thread(target=self._load_installed, daemon=True).start()

    # ── Installed package check ────────────────────────────────────────────────
    def _load_installed(self):
        self.set_status("🔍  Scanning installed packages…")
        pkgs = get_installed_appx_packages()
        self._installed_pkgs = {p.lower() for p in pkgs}
        self.after(0, self._build_app_list)
        self.set_status(f"Ready  —  {len(self._installed_pkgs)} packages detected")

    def _is_installed(self, package_name: str) -> bool:
        if not self._installed_pkgs:
            return True  # Before scan completes, assume installed
        needle = package_name.lower()
        return any(needle in p or p in needle for p in self._installed_pkgs)

    # ── UI Construction ────────────────────────────────────────────────────────
    def _build(self):
        # ── Header ──────────────────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 8))

        ctk.CTkLabel(
            header, text="💣  Remove Bloatware",
            font=ctk.CTkFont(size=22, weight="bold"), text_color=FG_TEXT
        ).pack(side="left")

        # Category filter buttons
        filter_frame = ctk.CTkFrame(header, fg_color="transparent")
        filter_frame.pack(side="right")
        self._cat_buttons: dict[str, ctk.CTkButton] = {}
        for cat in CATEGORIES:
            btn = ctk.CTkButton(
                filter_frame, text=cat, width=90, height=30,
                corner_radius=6, font=ctk.CTkFont(size=12),
                fg_color=ACCENT if cat == "All" else BG_CARD,
                hover_color="#1D4ED8",
                command=lambda c=cat: self._filter_category(c)
            )
            btn.pack(side="left", padx=3)
            self._cat_buttons[cat] = btn

        ctk.CTkLabel(
            self, text="Select apps to remove. Already-removed apps are grayed out  (✓ Removed).",
            font=ctk.CTkFont(size=12), text_color=FG_MUTED
        ).pack(anchor="w", padx=24, pady=(0, 6))

        # ── Toolbar: select all / none / refresh ──────────────────────────────
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", padx=24, pady=(0, 6))

        ctk.CTkButton(
            toolbar, text="Select All", width=100, height=28,
            corner_radius=6, font=ctk.CTkFont(size=12),
            fg_color=BG_CARD, hover_color="#334155",
            command=self._select_all
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            toolbar, text="Select None", width=100, height=28,
            corner_radius=6, font=ctk.CTkFont(size=12),
            fg_color=BG_CARD, hover_color="#334155",
            command=self._select_none
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            toolbar, text="↺ Refresh", width=90, height=28,
            corner_radius=6, font=ctk.CTkFont(size=12),
            fg_color=BG_CARD, hover_color="#334155",
            command=lambda: threading.Thread(target=self._load_installed, daemon=True).start()
        ).pack(side="left", padx=(0, 6))

        self._selected_label = ctk.CTkLabel(
            toolbar, text="0 selected",
            font=ctk.CTkFont(size=12), text_color=FG_MUTED
        )
        self._selected_label.pack(side="left", padx=8)

        # ── Scrollable app list ────────────────────────────────────────────────
        self._scroll = ctk.CTkScrollableFrame(
            self, fg_color=BG_CARD, corner_radius=10
        )
        self._scroll.pack(fill="both", expand=True, padx=24, pady=(0, 10))

        self._build_app_list()

        # ── Action button ──────────────────────────────────────────────────────
        self._run_btn = ctk.CTkButton(
            self, text="🗑  Remove Selected Apps", height=44,
            corner_radius=8, font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=DANGER, hover_color="#B91C1C",
            command=self._run
        )
        self._run_btn.pack(fill="x", padx=24, pady=(0, 16))

    def _build_app_list(self):
        """(Re)build the app rows, reflecting current install state."""
        for widget in self._scroll.winfo_children():
            widget.destroy()
        self._checkboxes.clear()
        self._vars.clear()

        filtered = [
            a for a in self.apps_data
            if self._current_category == "All" or a["category"] == self._current_category
        ]

        for i, app in enumerate(filtered):
            pkg       = app["package"]
            installed = self._is_installed(pkg)

            var = ctk.BooleanVar(value=False)
            self._vars[pkg] = var

            # Row is dimmer for already-removed apps
            row_bg = (BG_ROW if i % 2 == 0 else BG_CARD) if installed else "#17202e"
            row = ctk.CTkFrame(self._scroll, fg_color=row_bg, corner_radius=6)
            row.pack(fill="x", pady=2, padx=2)
            row.columnconfigure(1, weight=1)

            # Checkbox — disabled when app is not installed
            cb = ctk.CTkCheckBox(
                row, text="", variable=var, width=24,
                checkbox_width=18, checkbox_height=18,
                command=self._update_count,
                fg_color=DANGER, hover_color="#B91C1C",
                checkmark_color="#FFFFFF",
            )
            if not installed:
                cb.configure(state="disabled")
            cb.grid(row=0, column=0, padx=(10, 4), pady=8)
            self._checkboxes[pkg] = cb

            # Name + description — muted if not installed
            name_color = FG_MUTED if not installed else FG_TEXT
            info = ctk.CTkFrame(row, fg_color="transparent")
            info.grid(row=0, column=1, sticky="w", pady=6)
            ctk.CTkLabel(
                info, text=app["name"],
                font=ctk.CTkFont(size=13, weight="bold"), text_color=name_color
            ).pack(anchor="w")
            ctk.CTkLabel(
                info, text=f"{app['package']}  •  {app['description']}",
                font=ctk.CTkFont(size=11), text_color=FG_MUTED
            ).pack(anchor="w")

            # Right-side badge
            if installed:
                badge_text  = app["category"]
                badge_color = "#334155"
                badge_fg    = FG_MUTED
            else:
                badge_text  = "✓ Removed"
                badge_color = "#14532D"
                badge_fg    = "#4ADE80"

            ctk.CTkLabel(
                row, text=badge_text,
                font=ctk.CTkFont(size=10),
                text_color=badge_fg,
                fg_color=badge_color, corner_radius=4,
                width=80
            ).grid(row=0, column=2, padx=10)

        self._update_count()

    def _filter_category(self, cat: str):
        self._current_category = cat
        for c, btn in self._cat_buttons.items():
            btn.configure(fg_color=ACCENT if c == cat else BG_CARD)
        self._build_app_list()

    def _select_all(self):
        """Select only apps that are still installed."""
        for pkg, v in self._vars.items():
            cb = self._checkboxes.get(pkg)
            if cb and str(cb.cget("state")) != "disabled":
                v.set(True)
        self._update_count()

    def _select_none(self):
        for v in self._vars.values():
            v.set(False)
        self._update_count()

    def _update_count(self):
        count = sum(1 for v in self._vars.values() if v.get())
        self._selected_label.configure(text=f"{count} selected")

    def _run(self):
        selected = [pkg for pkg, v in self._vars.items() if v.get()]
        if not selected:
            self.set_status("No apps selected.")
            return

        self._run_btn.configure(state="disabled", text="⏳  Removing...")
        self.progress.set(0)
        self.set_status(f"Removing {len(selected)} app(s)…")

        def worker():
            total = len(selected)
            from core.apps import remove_appx, uninstall_onedrive
            for i, pkg in enumerate(selected):
                self.set_status(f"Removing {pkg}…  ({i+1}/{total})")
                if "onedrive" in pkg.lower():
                    uninstall_onedrive()
                else:
                    remove_appx(pkg)
                self.progress.set((i + 1) / total)

            self.set_status(f"✅  Done — {total} app(s) processed.")
            self.progress.set(1)
            self._run_btn.configure(state="normal", text="🗑  Remove Selected Apps")
            # Re-scan to update badges
            self._load_installed()

        threading.Thread(target=worker, daemon=True).start()
