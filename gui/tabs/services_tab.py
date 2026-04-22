"""
Services Tab — view and disable Windows background services.
"""
import threading
from typing import Callable

import customtkinter as ctk

from core.services import get_service_start_type, disable_service, enable_service
from gui.theme import (
    BG_MAIN, BG_CARD, BG_CARD2, BORDER, AMBER, GREEN, RED, TEXT, MUTED, SUBMUTED,
    FONT_H2, FONT_BODY, FONT_SMALL, category_color, make_tab_header
)

BG_DARK  = BG_MAIN
BG_ROW   = BG_CARD2
ACCENT   = AMBER
SUCCESS  = GREEN
WARNING  = AMBER
DANGER   = RED
FG_MUTED = MUTED
FG_TEXT  = TEXT

CATEGORY_COLORS = {
    "Telemetry":   "#7C3AED",
    "Performance": "#059669",
    "Privacy":     "#0891B2",
    "Gaming":      "#D97706",
    "Security":    "#DC2626",
    "Useless":     "#64748B",
}

class ServicesTab(ctk.CTkFrame):
    def __init__(self, parent, services_data: list, set_status: Callable, progress_bar, **kwargs):
        super().__init__(parent, fg_color=BG_DARK, corner_radius=0, **kwargs)
        self.services_data = services_data
        self.set_status    = set_status
        self.progress      = progress_bar
        self._vars:    dict[str, ctk.BooleanVar] = {}
        self._status_labels: dict[str, ctk.CTkLabel] = {}
        self._build()

    def _build(self):
        # ── Header ────────────────────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 4))

        ctk.CTkLabel(
            header, text="🔧  Windows Services",
            font=ctk.CTkFont(size=22, weight="bold"), text_color=FG_TEXT
        ).pack(side="left")

        btn_frame = ctk.CTkFrame(header, fg_color="transparent")
        btn_frame.pack(side="right")

        ctk.CTkButton(
            btn_frame, text="Refresh Status", width=120, height=30,
            corner_radius=6, fg_color=BG_CARD, hover_color="#334155",
            font=ctk.CTkFont(size=12),
            command=self._refresh_status
        ).pack(side="left", padx=3)

        ctk.CTkButton(
            btn_frame, text="All", width=60, height=30,
            corner_radius=6, fg_color=BG_CARD, hover_color="#334155",
            font=ctk.CTkFont(size=12),
            command=lambda: [v.set(True) for v in self._vars.values()]
        ).pack(side="left", padx=3)

        ctk.CTkButton(
            btn_frame, text="None", width=60, height=30,
            corner_radius=6, fg_color=BG_CARD, hover_color="#334155",
            font=ctk.CTkFont(size=12),
            command=lambda: [v.set(False) for v in self._vars.values()]
        ).pack(side="left", padx=3)

        ctk.CTkLabel(
            self, text="Disable unnecessary Windows services to improve privacy and performance.",
            font=ctk.CTkFont(size=12), text_color=FG_MUTED
        ).pack(anchor="w", padx=24, pady=(0, 10))

        # ── Scrollable service list ────────────────────────────────────────────
        self._scroll = ctk.CTkScrollableFrame(self, fg_color=BG_CARD, corner_radius=10)
        self._scroll.pack(fill="both", expand=True, padx=24, pady=(0, 10))

        # Group by category
        grouped: dict[str, list] = {}
        for s in self.services_data:
            cat = s.get("category", "Other")
            grouped.setdefault(cat, []).append(s)

        for cat, items in grouped.items():
            color = CATEGORY_COLORS.get(cat, ACCENT)
            cat_header = ctk.CTkFrame(self._scroll, fg_color="transparent")
            cat_header.pack(fill="x", padx=4, pady=(12, 4))
            ctk.CTkLabel(
                cat_header, text=f"  {cat.upper()}",
                font=ctk.CTkFont(size=11, weight="bold"), text_color=color
            ).pack(side="left")
            ctk.CTkFrame(cat_header, height=1, fg_color="#334155").pack(
                side="left", fill="x", expand=True, padx=8
            )

            for i, svc in enumerate(items):
                name = svc["name"]
                var  = ctk.BooleanVar(value=False)
                self._vars[name] = var

                row = ctk.CTkFrame(
                    self._scroll,
                    fg_color=BG_ROW if i % 2 == 0 else BG_CARD,
                    corner_radius=6
                )
                row.pack(fill="x", pady=2, padx=2)
                row.columnconfigure(1, weight=1)

                cb = ctk.CTkCheckBox(
                    row, text="", variable=var,
                    checkbox_width=18, checkbox_height=18,
                    fg_color=color, checkmark_color="#FFFFFF",
                )
                cb.grid(row=0, column=0, padx=(10, 6), pady=10)

                info = ctk.CTkFrame(row, fg_color="transparent")
                info.grid(row=0, column=1, sticky="w", pady=6)
                ctk.CTkLabel(
                    info, text=svc["display_name"],
                    font=ctk.CTkFont(size=13, weight="bold"), text_color=FG_TEXT
                ).pack(anchor="w")
                ctk.CTkLabel(
                    info, text=f"{svc['name']}  •  {svc['description']}",
                    font=ctk.CTkFont(size=11), text_color=FG_MUTED
                ).pack(anchor="w")

                # Status indicator
                status_lbl = ctk.CTkLabel(
                    row, text="…", font=ctk.CTkFont(size=11),
                    text_color=FG_MUTED, width=70
                )
                status_lbl.grid(row=0, column=2, padx=10)
                self._status_labels[name] = status_lbl

        # ── Action buttons ─────────────────────────────────────────────────────
        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.pack(fill="x", padx=24, pady=(0, 16))

        self._disable_btn = ctk.CTkButton(
            btn_row, text="🔴  Disable Selected", height=44, width=240,
            corner_radius=8, font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=DANGER, hover_color="#B91C1C",
            command=self._disable_selected
        )
        self._disable_btn.pack(side="left", padx=(0, 10))

        self._enable_btn = ctk.CTkButton(
            btn_row, text="🟢  Re-enable Selected", height=44, width=240,
            corner_radius=8, font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=SUCCESS, hover_color="#15803D",
            command=self._enable_selected
        )
        self._enable_btn.pack(side="left")

        # Refresh status async
        threading.Thread(target=self._refresh_status, daemon=True).start()

    def _refresh_status(self):
        """Check each service's current start type and update the status badge + checkbox."""
        for name, lbl in self._status_labels.items():
            try:
                st = get_service_start_type(name)
                color_map = {
                    "disabled":  DANGER,
                    "manual":    WARNING,
                    "auto":      SUCCESS,
                    "unknown":   FG_MUTED,
                    "not_found": FG_MUTED,
                }
                label_map = {
                    "disabled":  "✓ Disabled",
                    "manual":    "Manual",
                    "auto":      "Auto (running)",
                    "unknown":   "Unknown",
                    "not_found": "Not found",
                }
                lbl.configure(
                    text=label_map.get(st, st),
                    text_color=color_map.get(st, FG_MUTED)
                )
                # Pre-check services that are NOT yet disabled (suggest disabling them)
                var = self._vars.get(name)
                if var is not None:
                    self.after(0, lambda v=var, s=st: v.set(s != "disabled" and s != "not_found"))
            except Exception:
                pass

    def _disable_selected(self):
        selected = [n for n, v in self._vars.items() if v.get()]
        if not selected:
            self.set_status("No services selected.")
            return
        self._disable_btn.configure(state="disabled")
        self.progress.set(0)

        def worker():
            total = len(selected)
            for i, name in enumerate(selected):
                self.set_status(f"Disabling {name}…  ({i+1}/{total})")
                disable_service(name)
                self.progress.set((i + 1) / total)
            self.set_status(f"✅  {total} service(s) disabled.")
            self.progress.set(1)
            self._disable_btn.configure(state="normal")
            self._refresh_status()

        threading.Thread(target=worker, daemon=True).start()

    def _enable_selected(self):
        selected = [n for n, v in self._vars.items() if v.get()]
        if not selected:
            self.set_status("No services selected.")
            return
        self._enable_btn.configure(state="disabled")
        self.progress.set(0)

        def worker():
            total = len(selected)
            for i, name in enumerate(selected):
                self.set_status(f"Enabling {name}…  ({i+1}/{total})")
                enable_service(name)
                self.progress.set((i + 1) / total)
            self.set_status(f"✅  {total} service(s) re-enabled.")
            self.progress.set(1)
            self._enable_btn.configure(state="normal")
            self._refresh_status()

        threading.Thread(target=worker, daemon=True).start()
