"""
Performance Tab — Power plan switcher, disk cleanup, and performance tweaks.
"""
import subprocess
import threading
import shutil
import os
import logging
import customtkinter as ctk

from gui.theme import (
    BG_MAIN, BG_CARD, BG_CARD2, BORDER, ORANGE, GREEN, RED, AMBER,
    TEXT, MUTED, FONT_H2, FONT_BODY, FONT_SMALL,
    make_card, make_tab_header, dim
)
from gui.tabs.tweaks_tab import TweaksTab

logger = logging.getLogger(__name__)

POWER_PLANS = {
    "Balanced":             "381b4222-f694-41f0-9685-ff5bb260df2e",
    "High Performance":     "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c",
    "Power Saver":          "a1841308-3541-4fab-bc81-f71556f20b4a",
    "Ultimate Performance": "e9a42b02-d5df-448d-aa00-03f14749eb61",
}


class PerformanceTab(ctk.CTkFrame):
    def __init__(self, parent, tweaks_data, set_status_cb, progress_bar):
        super().__init__(parent, fg_color=BG_MAIN, corner_radius=0)
        self._tweaks_data = tweaks_data
        self._set_status = set_status_cb
        self._progress = progress_bar
        self._build()

    def _build(self):
        make_tab_header(
            self, "Performance", "Power plans, disk cleanup, and gaming tweaks",
            "⚡", ORANGE
        ).pack(fill="x")

        scroll = ctk.CTkScrollableFrame(self, fg_color=BG_MAIN, scrollbar_button_color=BORDER)
        scroll.pack(fill="both", expand=True)

        content = ctk.CTkFrame(scroll, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=24, pady=20)

        # ── Power Plan ────────────────────────────────────────────────────────
        power_card = make_card(content)
        power_card.pack(fill="x", pady=(0, 16))

        phdr = ctk.CTkFrame(power_card, fg_color="transparent")
        phdr.pack(fill="x", padx=16, pady=(14, 4))
        ctk.CTkFrame(phdr, width=4, height=18, fg_color=AMBER, corner_radius=2).pack(
            side="left", padx=(0, 8)
        )
        ctk.CTkLabel(phdr, text="⚡  Power Plan", font=FONT_H2, text_color=TEXT).pack(side="left")

        ctk.CTkLabel(
            power_card,
            text="Switch power plans instantly. Ultimate Performance unlocks the hidden max-power plan.",
            font=FONT_BODY, text_color=MUTED, anchor="w"
        ).pack(fill="x", padx=16, pady=(0, 10))

        btn_row = ctk.CTkFrame(power_card, fg_color="transparent")
        btn_row.pack(fill="x", padx=16, pady=(0, 14))

        plan_buttons = [
            ("💤  Power Saver",         "Power Saver",          "#475569"),
            ("⚖️  Balanced",            "Balanced",             AMBER),
            ("🔥  High Performance",    "High Performance",     ORANGE),
            ("🚀  Ultimate Performance","Ultimate Performance",  RED),
        ]
        for label, plan, col in plan_buttons:
            ctk.CTkButton(
                btn_row, text=label, height=36,
                fg_color=dim(col, 0.13), hover_color=dim(col, 0.27),
                text_color=col, font=ctk.CTkFont(size=12, weight="bold"),
                corner_radius=8, border_width=1, border_color=col,
                command=lambda p=plan: self._set_power_plan(p)
            ).pack(side="left", padx=(0, 8))

        # ── Disk Cleanup ──────────────────────────────────────────────────────
        clean_card = make_card(content)
        clean_card.pack(fill="x", pady=(0, 16))

        chdr = ctk.CTkFrame(clean_card, fg_color="transparent")
        chdr.pack(fill="x", padx=16, pady=(14, 4))
        ctk.CTkFrame(chdr, width=4, height=18, fg_color=GREEN, corner_radius=2).pack(
            side="left", padx=(0, 8)
        )
        ctk.CTkLabel(chdr, text="🧹  Quick Cleanup", font=FONT_H2, text_color=TEXT).pack(
            side="left"
        )

        ctk.CTkLabel(
            clean_card,
            text="Free up disk space by removing temporary files and flushing caches.",
            font=FONT_BODY, text_color=MUTED, anchor="w"
        ).pack(fill="x", padx=16, pady=(0, 10))

        cln_row = ctk.CTkFrame(clean_card, fg_color="transparent")
        cln_row.pack(fill="x", padx=16, pady=(0, 14))

        ctk.CTkButton(
            cln_row, text="🗑️  Delete Temp Files", height=36,
            fg_color=dim(GREEN, 0.13), hover_color=dim(GREEN, 0.27),
            text_color=GREEN, font=ctk.CTkFont(size=12, weight="bold"),
            corner_radius=8, border_width=1, border_color=GREEN,
            command=self._delete_temp
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            cln_row, text="🌐  Flush DNS Cache", height=36,
            fg_color=dim(AMBER, 0.13), hover_color=dim(AMBER, 0.27),
            text_color=AMBER, font=ctk.CTkFont(size=12, weight="bold"),
            corner_radius=8, border_width=1, border_color=AMBER,
            command=self._flush_dns
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            cln_row, text="💿  Open Disk Cleanup", height=36,
            fg_color=dim(ORANGE, 0.13), hover_color=dim(ORANGE, 0.27),
            text_color=ORANGE, font=ctk.CTkFont(size=12, weight="bold"),
            corner_radius=8, border_width=1, border_color=ORANGE,
            command=lambda: subprocess.Popen("cleanmgr", creationflags=subprocess.CREATE_NO_WINDOW)
        ).pack(side="left")

        # ── Performance Tweaks ────────────────────────────────────────────────
        tweaks_frame = ctk.CTkFrame(content, fg_color="transparent")
        tweaks_frame.pack(fill="both", expand=True)

        hdr2 = ctk.CTkFrame(tweaks_frame, fg_color="transparent")
        hdr2.pack(fill="x", pady=(0, 10))
        ctk.CTkFrame(hdr2, width=4, height=18, fg_color=ORANGE, corner_radius=2).pack(
            side="left", padx=(0, 8)
        )
        ctk.CTkLabel(hdr2, text="Performance & Gaming Tweaks",
                     font=FONT_H2, text_color=TEXT).pack(side="left")

        inner = ctk.CTkFrame(tweaks_frame, fg_color=BG_CARD, corner_radius=10,
                             border_width=1, border_color=BORDER)
        inner.pack(fill="both", expand=True)

        TweaksTab(
            inner, self._tweaks_data, self._set_status, self._progress,
            include_categories=["Performance", "Cleanup"],
            compact=True
        ).pack(fill="both", expand=True)

    def _set_power_plan(self, plan_name: str):
        self._set_status(f"Applying {plan_name} power plan…")
        self._progress.set(0.3)

        def worker():
            guid = POWER_PLANS.get(plan_name)
            if not guid:
                return
            # Try to activate — if Ultimate Performance, duplicate first
            if plan_name == "Ultimate Performance":
                subprocess.run(
                    f"powercfg /duplicatescheme {guid}",
                    shell=True, capture_output=True,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
            result = subprocess.run(
                f"powercfg /setactive {guid}",
                shell=True, capture_output=True, text=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            ok = result.returncode == 0
            self.after(0, lambda: self._set_status(
                f"✅  {plan_name} power plan activated!" if ok
                else f"❌  Failed to set {plan_name} (try running as Administrator)"
            ))
            self.after(0, lambda: self._progress.set(1.0 if ok else 0.0))

        threading.Thread(target=worker, daemon=True).start()

    def _delete_temp(self):
        self._set_status("Cleaning temporary files…")
        self._progress.set(0.2)

        def worker():
            deleted = 0
            for folder in [os.environ.get("TEMP", ""), r"C:\Windows\Temp"]:
                if not folder or not os.path.isdir(folder):
                    continue
                for entry in os.scandir(folder):
                    try:
                        if entry.is_dir(follow_symlinks=False):
                            shutil.rmtree(entry.path, ignore_errors=True)
                        else:
                            os.remove(entry.path)
                        deleted += 1
                    except Exception:
                        pass
            self.after(0, lambda: self._set_status(f"✅  Cleaned {deleted} temporary items"))
            self.after(0, lambda: self._progress.set(1.0))

        threading.Thread(target=worker, daemon=True).start()

    def _flush_dns(self):
        self._set_status("Flushing DNS cache…")

        def worker():
            r = subprocess.run("ipconfig /flushdns", shell=True, capture_output=True,
                               creationflags=subprocess.CREATE_NO_WINDOW)
            ok = r.returncode == 0
            self.after(0, lambda: self._set_status(
                "✅  DNS cache flushed!" if ok else "❌  Failed to flush DNS"
            ))

        threading.Thread(target=worker, daemon=True).start()
