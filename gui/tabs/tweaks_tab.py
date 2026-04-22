"""
Tweaks Tab — registry/service tweaks with live state detection.
Supports category_filter, include_categories, exclude_categories, compact mode.
"""
import threading
from typing import Callable, Optional
import customtkinter as ctk
from core.tweaks import apply_tweak, is_tweak_applied
from gui.theme import (
    BG_MAIN, BG_CARD, BG_CARD2, BORDER,
    BLUE, GREEN, RED, AMBER, PURPLE, CYAN, ORANGE, PINK,
    TEXT, MUTED, SUBMUTED, FONT_H2, FONT_BODY, FONT_SMALL,
    category_color, make_tab_header
)

_APPLY_BTN_TEXT = "✅  Apply Selected Tweaks"
_APPLY_BTN_BUSY = "⏳  Applying…"


class TweaksTab(ctk.CTkFrame):
    def __init__(
        self, parent, tweaks_data: list, set_status: Callable, progress_bar,
        category_filter: Optional[str] = None,
        exclude_categories: Optional[list] = None,
        include_categories: Optional[list] = None,
        compact: bool = False,
        tab_title: str = "",
        tab_subtitle: str = "",
        tab_icon: str = "⚙️",
        tab_color: str = BLUE,
        **kwargs
    ):
        super().__init__(parent, fg_color=BG_MAIN, corner_radius=0, **kwargs)
        self.all_tweaks          = tweaks_data
        self.set_status          = set_status
        self.progress            = progress_bar
        self.category_filter     = category_filter
        self.exclude_categories  = exclude_categories or []
        self.include_categories  = include_categories
        self.compact             = compact
        self.tab_title           = tab_title
        self.tab_subtitle        = tab_subtitle
        self.tab_icon            = tab_icon
        self.tab_color           = tab_color
        self._vars:         dict[str, ctk.BooleanVar] = {}
        self._badge_labels: dict[str, ctk.CTkLabel]   = {}
        self._applied:      set[str] = set()
        self._build()
        threading.Thread(target=self._check_states, daemon=True).start()

    def _filtered_tweaks(self) -> list:
        result = []
        for t in self.all_tweaks:
            cat = t.get("category", "")
            if self.include_categories is not None:
                if cat not in self.include_categories:
                    continue
            elif self.category_filter:
                if cat != self.category_filter:
                    continue
            if cat in self.exclude_categories:
                continue
            result.append(t)
        return result

    def _check_states(self):
        tweaks = self._filtered_tweaks()
        self.set_status("🔍  Checking current tweak state…")
        for tweak in tweaks:
            tid = tweak.get("id", tweak["name"])
            try:
                applied = is_tweak_applied(tweak)
            except Exception:
                applied = False
            if applied:
                self._applied.add(tid)
            self.after(0, lambda t=tid, a=applied: self._update_badge(t, a))
        self.set_status("Ready")

    def _build(self):
        tweaks = self._filtered_tweaks()

        if not self.compact and self.tab_title:
            make_tab_header(
                self, self.tab_title, self.tab_subtitle,
                self.tab_icon, self.tab_color
            ).pack(fill="x")

        # Toolbar row
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", padx=16, pady=(12, 4))

        if not self.compact:
            count_lbl = ctk.CTkLabel(
                toolbar,
                text=f"{len(tweaks)} tweaks   •   Green badge = already applied",
                font=FONT_SMALL, text_color=MUTED
            )
            count_lbl.pack(side="left")

        btn_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        btn_frame.pack(side="right")

        for label, cmd in [
            ("All",   self._select_all),
            ("None",  self._select_none),
            ("↺",     lambda: threading.Thread(target=self._check_states, daemon=True).start()),
        ]:
            ctk.CTkButton(
                btn_frame, text=label, width=50, height=28,
                corner_radius=6, fg_color=BG_CARD, hover_color=BG_CARD2,
                text_color=MUTED, font=FONT_SMALL, command=cmd
            ).pack(side="left", padx=2)

        # Scrollable list
        scroll = ctk.CTkScrollableFrame(
            self, fg_color="transparent", scrollbar_button_color=BORDER
        )
        scroll.pack(fill="both", expand=True, padx=16, pady=(4, 8))

        grouped: dict[str, list] = {}
        for t in tweaks:
            cat = t.get("category", "Other")
            grouped.setdefault(cat, []).append(t)

        for cat, items in grouped.items():
            col = category_color(cat)

            # Category section header
            cat_hdr = ctk.CTkFrame(scroll, fg_color="transparent")
            cat_hdr.pack(fill="x", padx=2, pady=(10, 4))
            ctk.CTkFrame(cat_hdr, width=3, height=14, fg_color=col, corner_radius=2).pack(
                side="left", padx=(0, 6)
            )
            ctk.CTkLabel(
                cat_hdr, text=cat.upper(),
                font=ctk.CTkFont(size=10, weight="bold"), text_color=col
            ).pack(side="left")
            ctk.CTkFrame(cat_hdr, height=1, fg_color=BORDER).pack(
                side="left", fill="x", expand=True, padx=8
            )

            for tweak in items:
                tid = tweak.get("id", tweak["name"])
                var = ctk.BooleanVar(value=False)
                self._vars[tid] = var

                row = ctk.CTkFrame(
                    scroll, fg_color=BG_CARD, corner_radius=8,
                    border_width=1, border_color=BORDER
                )
                row.pack(fill="x", pady=3)

                cb = ctk.CTkCheckBox(
                    row, text="", variable=var,
                    checkbox_width=18, checkbox_height=18,
                    fg_color=col, hover_color=col,
                    checkmark_color="#ffffff",
                )
                cb.pack(side="left", padx=(12, 8), pady=10)

                info = ctk.CTkFrame(row, fg_color="transparent")
                info.pack(side="left", fill="x", expand=True, pady=8)

                ctk.CTkLabel(
                    info, text=tweak["name"],
                    font=ctk.CTkFont(size=12, weight="bold"),
                    text_color=TEXT, anchor="w"
                ).pack(anchor="w")

                if not self.compact:
                    ctk.CTkLabel(
                        info, text=tweak.get("description", ""),
                        font=FONT_SMALL, text_color=MUTED, anchor="w"
                    ).pack(anchor="w")

                badge = ctk.CTkLabel(
                    row, text="…", font=ctk.CTkFont(size=10),
                    text_color=MUTED, fg_color=BG_CARD2,
                    corner_radius=4, width=80, padx=4
                )
                badge.pack(side="right", padx=12)
                self._badge_labels[tid] = badge

        # Apply button
        self._run_btn = ctk.CTkButton(
            self, text=_APPLY_BTN_TEXT, height=42,
            corner_radius=8,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color=self.tab_color if not self.compact else BLUE,
            hover_color=BLUE,
            command=self._run
        )
        self._run_btn.pack(fill="x", padx=16, pady=(0, 12))

    def _update_badge(self, tid: str, applied: bool):
        badge = self._badge_labels.get(tid)
        if badge is None:
            return
        if applied:
            badge.configure(text="✓ Applied", fg_color="#14532D", text_color="#4ADE80")
        else:
            badge.configure(text="Not applied", fg_color=BG_CARD2, text_color=MUTED)

    def _select_all(self):
        for v in self._vars.values():
            v.set(True)

    def _select_none(self):
        for v in self._vars.values():
            v.set(False)

    def _run(self):
        selected_ids = [tid for tid, v in self._vars.items() if v.get()]
        if not selected_ids:
            self.set_status("No tweaks selected.")
            return
        selected_tweaks = [
            t for t in self._filtered_tweaks()
            if t.get("id", t["name"]) in selected_ids
        ]
        self._run_btn.configure(state="disabled", text=_APPLY_BTN_BUSY)
        self.progress.set(0)
        self.set_status(f"Applying {len(selected_tweaks)} tweak(s)…")

        def worker():
            total = len(selected_tweaks)
            for i, tweak in enumerate(selected_tweaks):
                self.set_status(f"Applying: {tweak['name']}…  ({i+1}/{total})")
                apply_tweak(tweak)
                self.progress.set((i + 1) / total)
            self.set_status(f"✅  Done — {total} tweak(s) applied. Some changes require a reboot.")
            self.progress.set(1)
            self._run_btn.configure(state="normal", text=_APPLY_BTN_TEXT)
            threading.Thread(target=self._check_states, daemon=True).start()

        threading.Thread(target=worker, daemon=True).start()
