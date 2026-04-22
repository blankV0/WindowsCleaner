"""
Network Tab — DNS switcher, IPv6 controls, and network tweaks.
"""
import subprocess
import threading
import logging
import customtkinter as ctk

from gui.theme import (
    BG_MAIN, BG_CARD, BG_CARD2, BORDER, CYAN, GREEN, AMBER, RED, BLUE,
    TEXT, MUTED, FONT_H2, FONT_BODY, FONT_SMALL,
    make_card, make_tab_header, dim
)
from gui.tabs.tweaks_tab import TweaksTab

logger = logging.getLogger(__name__)

DNS_PRESETS = {
    "Google (8.8.8.8)":           ("8.8.8.8",        "8.8.4.4"),
    "Cloudflare (1.1.1.1)":       ("1.1.1.1",        "1.0.0.1"),
    "Quad9 (9.9.9.9)":            ("9.9.9.9",        "149.112.112.112"),
    "AdGuard (94.140.14.14)":     ("94.140.14.14",   "94.140.15.15"),
    "OpenDNS (208.67.222.222)":   ("208.67.222.222", "208.67.220.220"),
}


class NetworkTab(ctk.CTkFrame):
    def __init__(self, parent, tweaks_data, set_status_cb, progress_bar):
        super().__init__(parent, fg_color=BG_MAIN, corner_radius=0)
        self._tweaks_data = tweaks_data
        self._set_status = set_status_cb
        self._progress = progress_bar
        self._dns_var = ctk.StringVar(value="Google (8.8.8.8)")
        self._build()

    def _build(self):
        make_tab_header(
            self, "Network", "DNS switcher, IPv6 controls, and network optimization",
            "🌐", CYAN
        ).pack(fill="x")

        scroll = ctk.CTkScrollableFrame(self, fg_color=BG_MAIN, scrollbar_button_color=BORDER)
        scroll.pack(fill="both", expand=True)

        content = ctk.CTkFrame(scroll, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=24, pady=20)

        # ── DNS Switcher ──────────────────────────────────────────────────────
        dns_card = make_card(content)
        dns_card.pack(fill="x", pady=(0, 16))

        dhdr = ctk.CTkFrame(dns_card, fg_color="transparent")
        dhdr.pack(fill="x", padx=16, pady=(14, 4))
        ctk.CTkFrame(dhdr, width=4, height=18, fg_color=CYAN, corner_radius=2).pack(
            side="left", padx=(0, 8)
        )
        ctk.CTkLabel(dhdr, text="🌍  DNS Server Switcher", font=FONT_H2, text_color=TEXT).pack(
            side="left"
        )

        ctk.CTkLabel(
            dns_card,
            text=(
                "Override your ISP's DNS for faster lookups, better privacy, and ad/malware blocking.\n"
                "This sets DNS on ALL active network adapters."
            ),
            font=FONT_BODY, text_color=MUTED, anchor="w", justify="left"
        ).pack(fill="x", padx=16, pady=(0, 12))

        dns_row = ctk.CTkFrame(dns_card, fg_color="transparent")
        dns_row.pack(fill="x", padx=16, pady=(0, 8))

        ctk.CTkOptionMenu(
            dns_row,
            values=list(DNS_PRESETS.keys()),
            variable=self._dns_var,
            width=260, height=36,
            fg_color=BG_CARD2, button_color=CYAN, button_hover_color="#0891B2",
            dropdown_fg_color=BG_CARD2,
            text_color=TEXT, font=FONT_BODY,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            dns_row, text="Apply DNS", height=36,
            fg_color=CYAN, hover_color="#0891B2",
            text_color="#0F172A", font=ctk.CTkFont(size=13, weight="bold"),
            corner_radius=8,
            command=self._apply_dns
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            dns_row, text="Reset to Auto", height=36,
            fg_color=dim(RED, 0.13), hover_color=dim(RED, 0.27),
            text_color=RED, font=ctk.CTkFont(size=13, weight="bold"),
            corner_radius=8, border_width=1, border_color=RED,
            command=self._reset_dns
        ).pack(side="left")

        # DNS preview labels
        self._dns_preview = ctk.CTkLabel(
            dns_card, text="", font=FONT_SMALL, text_color=MUTED, anchor="w"
        )
        self._dns_preview.pack(fill="x", padx=16, pady=(4, 14))
        self._dns_var.trace_add("write", lambda *_: self._update_dns_preview())
        self._update_dns_preview()

        # ── Network Tweaks ────────────────────────────────────────────────────
        tw_hdr = ctk.CTkFrame(content, fg_color="transparent")
        tw_hdr.pack(fill="x", pady=(0, 10))
        ctk.CTkFrame(tw_hdr, width=4, height=18, fg_color=CYAN, corner_radius=2).pack(
            side="left", padx=(0, 8)
        )
        ctk.CTkLabel(tw_hdr, text="Network Registry Tweaks", font=FONT_H2, text_color=TEXT).pack(
            side="left"
        )

        inner = ctk.CTkFrame(content, fg_color=BG_CARD, corner_radius=10,
                             border_width=1, border_color=BORDER)
        inner.pack(fill="both", expand=True)

        TweaksTab(
            inner, self._tweaks_data, self._set_status, self._progress,
            include_categories=["Network"],
            compact=True
        ).pack(fill="both", expand=True)

    def _update_dns_preview(self):
        preset = self._dns_var.get()
        primary, secondary = DNS_PRESETS.get(preset, ("", ""))
        self._dns_preview.configure(
            text=f"Primary: {primary}    Secondary: {secondary}"
        )

    def _apply_dns(self):
        preset = self._dns_var.get()
        primary, secondary = DNS_PRESETS.get(preset, ("", ""))
        if not primary:
            return
        self._set_status(f"Applying DNS: {preset}…")
        self._progress.set(0.2)

        def worker():
            # Get all active adapter names
            r = subprocess.run(
                'netsh interface show interface',
                shell=True, capture_output=True, text=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            adapters = []
            for line in r.stdout.splitlines():
                parts = line.split()
                if len(parts) >= 4 and parts[1] == "Connected":
                    adapters.append(" ".join(parts[3:]))

            if not adapters:
                adapters = ["Wi-Fi", "Ethernet"]  # fallback

            ok = True
            for adapter in adapters:
                r1 = subprocess.run(
                    f'netsh interface ip set dns name="{adapter}" static {primary} primary',
                    shell=True, capture_output=True,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
                r2 = subprocess.run(
                    f'netsh interface ip add dns name="{adapter}" {secondary} index=2',
                    shell=True, capture_output=True,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
                if r1.returncode != 0 and r2.returncode != 0:
                    ok = False

            self.after(0, lambda: self._set_status(
                f"✅  DNS set to {preset}" if ok
                else f"⚠️  DNS applied (some adapters may have failed)"
            ))
            self.after(0, lambda: self._progress.set(1.0))

        threading.Thread(target=worker, daemon=True).start()

    def _reset_dns(self):
        self._set_status("Resetting DNS to automatic (DHCP)…")

        def worker():
            r = subprocess.run(
                'netsh interface show interface',
                shell=True, capture_output=True, text=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            adapters = []
            for line in r.stdout.splitlines():
                parts = line.split()
                if len(parts) >= 4 and parts[1] == "Connected":
                    adapters.append(" ".join(parts[3:]))
            if not adapters:
                adapters = ["Wi-Fi", "Ethernet"]

            for adapter in adapters:
                subprocess.run(
                    f'netsh interface ip set dns name="{adapter}" dhcp',
                    shell=True, capture_output=True,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )

            self.after(0, lambda: self._set_status("✅  DNS reset to automatic (DHCP)"))

        threading.Thread(target=worker, daemon=True).start()
