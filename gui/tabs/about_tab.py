"""
About Tab — info, links, and quick actions.
"""
import subprocess
import webbrowser

import customtkinter as ctk

BG_DARK  = "#0F172A"
BG_CARD  = "#1E293B"
ACCENT   = "#2563EB"
FG_MUTED = "#94A3B8"
FG_TEXT  = "#F1F5F9"
SUCCESS  = "#16A34A"


class AboutTab(ctk.CTkFrame):
    def __init__(self, parent, set_status=None, **kwargs):
        super().__init__(parent, fg_color=BG_DARK, corner_radius=0, **kwargs)
        self._set_status = set_status
        self._build()

    def _build(self):
        # Center container
        center = ctk.CTkFrame(self, fg_color="transparent")
        center.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            center, text="🧹",
            font=ctk.CTkFont(size=64)
        ).pack(pady=(0, 8))

        ctk.CTkLabel(
            center, text="WindowsCleaner",
            font=ctk.CTkFont(size=32, weight="bold"), text_color=FG_TEXT
        ).pack()

        ctk.CTkLabel(
            center, text="Fresh Install Optimizer  •  v2.0",
            font=ctk.CTkFont(size=14), text_color=FG_MUTED
        ).pack(pady=(4, 20))

        # Description
        desc = (
            "WindowsCleaner helps you remove bloatware, disable telemetry,\n"
            "tweak privacy settings, and turn off unnecessary services —\n"
            "all from a single clean interface."
        )
        ctk.CTkLabel(
            center, text=desc,
            font=ctk.CTkFont(size=13), text_color=FG_MUTED,
            justify="center"
        ).pack(pady=(0, 28))

        # Divider
        ctk.CTkFrame(center, height=1, fg_color="#334155", width=400).pack(pady=(0, 20))

        # Quick action buttons
        btn_frame = ctk.CTkFrame(center, fg_color="transparent")
        btn_frame.pack()

        actions = [
            ("🔄  Restart Explorer", self._restart_explorer),
            ("🔁  Reboot Now",       self._reboot),
            ("📋  Open Event Viewer", self._event_viewer),
            ("⚙️  Open Services",    self._open_services),
        ]
        for label, cmd in actions:
            ctk.CTkButton(
                btn_frame, text=label, width=200, height=38,
                corner_radius=8, font=ctk.CTkFont(size=13),
                fg_color=BG_CARD, hover_color="#334155",
                command=cmd
            ).pack(pady=4)

        ctk.CTkFrame(center, height=1, fg_color="#334155", width=400).pack(pady=(20, 16))

        # Inspired-by links
        ctk.CTkLabel(
            center, text="Inspired by Win11Debloat & WinUtil",
            font=ctk.CTkFont(size=11), text_color=FG_MUTED
        ).pack()

    # ── Quick actions ──────────────────────────────────────────────────────────
    def _restart_explorer(self):
        subprocess.Popen(
            'taskkill /f /im explorer.exe && start explorer.exe',
            shell=True, creationflags=subprocess.CREATE_NO_WINDOW
        )

    def _reboot(self):
        subprocess.Popen("shutdown /r /t 10", shell=True)

    def _event_viewer(self):
        subprocess.Popen("eventvwr.msc", shell=True)

    def _open_services(self):
        subprocess.Popen("services.msc", shell=True)
