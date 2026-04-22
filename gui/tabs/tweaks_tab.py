"""
Tweaks Tab — registry tweaks for Privacy, UI, Performance, Security.
Can be instantiated with a category_filter to only show specific categories.
Checks current registry state on load and marks already-applied tweaks.
"""
import threading
from typing import Callable, Optional

import customtkinter as ctk

from core.tweaks import apply_tweak, is_tweak_applied

BG_DARK  = "#0F172A"
BG_CARD  = "#1E293B"
BG_ROW   = "#263044"
ACCENT   = "#2563EB"
SUCCESS  = "#16A34A"
WARNING  = "#D97706"
DANGER   = "#DC2626"
FG_MUTED = "#94A3B8"
FG_TEXT  = "#F1F5F9"

CATEGORY_COLORS = {
    "Privacy":     "#7C3AED",  # purple
    "UI":          "#0891B2",  # cyan
    "Performance": "#059669",  # emerald
    "Security":    "#DC2626",  # red
}


class TweaksTab(ctk.CTkFrame):
    def __init__(
        self, parent, tweaks_data: list, set_status: Callable, progress_bar,
        category_filter: Optional[str] = None,
        exclude_categories: Optional[list] = None,
        **kwargs
    ):
        super().__init__(parent, fg_color=BG_DARK, corner_radius=0, **kwargs)
        self.all_tweaks         = tweaks_data
        self.set_status         = set_status
        self.progress           = progress_bar
        self.category_filter    = category_filter
        self.exclude_categories = exclude_categories or []
        self._vars:         dict[str, ctk.BooleanVar] = {}
        self._badge_labels: dict[str, ctk.CTkLabel]   = {}  # tweak_id -> badge label
        self._applied:      set[str] = set()                 # tweak_ids currently applied
        self._build()
        threading.Thread(target=self._check_states, daemon=True).start()

    def _filtered_tweaks(self) -> list:
        result = []
        for t in self.all_tweaks:
            cat = t.get("category", "")
            if self.category_filter and cat != self.category_filter:
                continue
            if cat in self.exclude_categories:
                continue
            result.append(t)
        return result

    def _check_states(self):
        """Background: check which tweaks are already applied and update badges."""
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
            # Update badge on main thread
            self.after(0, lambda t=tid, a=applied: self._update_badge(t, a))
        self.set_status("Ready")

    def _build(self):
        tweaks = self._filtered_tweaks()

        # Determine tab title from category or generic
        if self.category_filter == "Privacy":
            title = "🔒  Privacy & Telemetry"
            subtitle = "Disable telemetry, tracking, Cortana, Bing search, and Copilot."
        else:
            title = "⚙️  Tweaks"
            subtitle = "UI customizations, performance improvements, and security hardening."

        # ── Header ────────────────────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 4))

        ctk.CTkLabel(
            header, text=title,
            font=ctk.CTkFont(size=22, weight="bold"), text_color=FG_TEXT
        ).pack(side="left")

        # Select all/none + refresh
        btn_frame = ctk.CTkFrame(header, fg_color="transparent")
        btn_frame.pack(side="right")
        ctk.CTkButton(
            btn_frame, text="All", width=60, height=28,
            corner_radius=6, fg_color=BG_CARD, hover_color="#334155",
            font=ctk.CTkFont(size=12),
            command=lambda: self._select_all()
        ).pack(side="left", padx=3)
        ctk.CTkButton(
            btn_frame, text="None", width=60, height=28,
            corner_radius=6, fg_color=BG_CARD, hover_color="#334155",
            font=ctk.CTkFont(size=12),
            command=lambda: self._select_none()
        ).pack(side="left", padx=3)
        ctk.CTkButton(
            btn_frame, text="↺ Refresh", width=80, height=28,
            corner_radius=6, fg_color=BG_CARD, hover_color="#334155",
            font=ctk.CTkFont(size=12),
            command=lambda: threading.Thread(target=self._check_states, daemon=True).start()
        ).pack(side="left", padx=3)

        ctk.CTkLabel(
            self, text=subtitle + "  Green badge = already applied.",
            font=ctk.CTkFont(size=12), text_color=FG_MUTED
        ).pack(anchor="w", padx=24, pady=(0, 10))

        # ── Scrollable tweak list ──────────────────────────────────────────────
        scroll = ctk.CTkScrollableFrame(self, fg_color=BG_CARD, corner_radius=10)
        scroll.pack(fill="both", expand=True, padx=24, pady=(0, 10))

        # Group by category
        grouped: dict[str, list] = {}
        for t in tweaks:
            cat = t.get("category", "Other")
            grouped.setdefault(cat, []).append(t)

        for cat, items in grouped.items():
            # Category header
            color = CATEGORY_COLORS.get(cat, ACCENT)
            cat_header = ctk.CTkFrame(scroll, fg_color="transparent")
            cat_header.pack(fill="x", padx=4, pady=(12, 4))
            ctk.CTkLabel(
                cat_header, text=f"  {cat.upper()}",
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=color
            ).pack(side="left")
            ctk.CTkFrame(cat_header, height=1, fg_color="#334155").pack(
                side="left", fill="x", expand=True, padx=8
            )

            for i, tweak in enumerate(items):
                tid  = tweak.get("id", tweak["name"])
                var  = ctk.BooleanVar(value=False)
                self._vars[tid] = var

                row = ctk.CTkFrame(
                    scroll,
                    fg_color=BG_ROW if i % 2 == 0 else BG_CARD,
                    corner_radius=6
                )
                row.pack(fill="x", pady=2, padx=2)
                row.columnconfigure(1, weight=1)

                cb = ctk.CTkCheckBox(
                    row, text="", variable=var,
                    checkbox_width=18, checkbox_height=18,
                    fg_color=color, hover_color="#1D4ED8",
                    checkmark_color="#FFFFFF",
                )
                cb.grid(row=0, column=0, padx=(10, 6), pady=10)

                info = ctk.CTkFrame(row, fg_color="transparent")
                info.grid(row=0, column=1, sticky="w", pady=6)
                ctk.CTkLabel(
                    info, text=tweak["name"],
                    font=ctk.CTkFont(size=13, weight="bold"), text_color=FG_TEXT, anchor="w"
                ).pack(anchor="w")
                ctk.CTkLabel(
                    info, text=tweak["description"],
                    font=ctk.CTkFont(size=11), text_color=FG_MUTED, anchor="w"
                ).pack(anchor="w")

                # Badge — initially shows "…" while scanning
                badge = ctk.CTkLabel(
                    row, text="…",
                    font=ctk.CTkFont(size=10),
                    text_color=FG_MUTED,
                    fg_color="#334155", corner_radius=4,
                    width=80
                )
                badge.grid(row=0, column=2, padx=10)
                self._badge_labels[tid] = badge

        # ── Apply button ───────────────────────────────────────────────────────
        self._run_btn = ctk.CTkButton(
            self, text="✅  Apply Selected Tweaks", height=44,
            corner_radius=8, font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=ACCENT, hover_color="#1D4ED8",
            command=self._run
        )
        self._run_btn.pack(fill="x", padx=24, pady=(0, 16))

    def _update_badge(self, tid: str, applied: bool):
        """Update a tweak's badge label based on whether it's applied."""
        badge = self._badge_labels.get(tid)
        if badge is None:
            return
        if applied:
            badge.configure(text="✓ Applied", fg_color="#14532D", text_color="#4ADE80")
        else:
            badge.configure(text="Not applied", fg_color="#334155", text_color=FG_MUTED)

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

        self._run_btn.configure(state="disabled", text="⏳  Applying…")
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
            self._run_btn.configure(state="normal", text="✅  Apply Selected Tweaks")
            # Re-check states to update badges
            self._check_states()

        threading.Thread(target=worker, daemon=True).start()
