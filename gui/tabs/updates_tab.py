"""
Updates Tab — Windows Update behavior controls.
"""
import customtkinter as ctk

from gui.theme import (
    BG_MAIN, BG_CARD, BORDER, GREEN, RED, AMBER,
    TEXT, MUTED, FONT_H2, FONT_BODY, FONT_SMALL,
    make_card, make_tab_header, dim
)
from gui.tabs.tweaks_tab import TweaksTab


class UpdatesTab(ctk.CTkFrame):
    def __init__(self, parent, tweaks_data, set_status_cb, progress_bar):
        super().__init__(parent, fg_color=BG_MAIN, corner_radius=0)
        self._tweaks_data = tweaks_data
        self._set_status = set_status_cb
        self._progress = progress_bar
        self._build()

    def _build(self):
        make_tab_header(
            self, "Windows Update", "Control when and how Windows installs updates",
            "🔄", GREEN
        ).pack(fill="x")

        scroll = ctk.CTkScrollableFrame(self, fg_color=BG_MAIN, scrollbar_button_color=BORDER)
        scroll.pack(fill="both", expand=True)

        content = ctk.CTkFrame(scroll, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=24, pady=20)

        # Warning banner
        warn = make_card(content)
        warn.configure(border_color=dim(AMBER, 0.60))
        warn.pack(fill="x", pady=(0, 16))

        ctk.CTkLabel(
            warn,
            text="⚠️  Update Settings — Read Before Applying",
            font=FONT_H2, text_color=AMBER, anchor="w"
        ).pack(fill="x", padx=16, pady=(14, 4))

        ctk.CTkLabel(
            warn,
            text=(
                "Most tweaks here are safe and simply reduce Microsoft's aggressive update behavior.\n"
                "• 'Prevent Auto-Reboot' and 'Defer Updates' are strongly recommended for everyone.\n"
                "• 'Disable Windows Update Service' will stop ALL updates including security patches — not recommended.\n"
                "• 'Disable Delivery Optimization' stops your PC from uploading updates to strangers on the internet."
            ),
            font=FONT_BODY, text_color=MUTED, justify="left", anchor="w"
        ).pack(fill="x", padx=16, pady=(0, 14))

        # Tweaks
        inner = ctk.CTkFrame(content, fg_color=BG_CARD, corner_radius=10,
                             border_width=1, border_color=BORDER)
        inner.pack(fill="both", expand=True)

        TweaksTab(
            inner, self._tweaks_data, self._set_status, self._progress,
            include_categories=["Updates"],
            compact=True
        ).pack(fill="both", expand=True)
