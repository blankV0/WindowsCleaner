"""
WindowsCleaner — Shared UI Theme
Color palette, fonts, and helper widget factories.
"""
import customtkinter as ctk

# ── Color Palette ──────────────────────────────────────────────────────────────
BG_MAIN    = "#0A0F1E"   # main background — very dark navy
BG_SIDEBAR = "#0D1117"   # sidebar — almost black
BG_CARD    = "#111827"   # card background
BG_CARD2   = "#1A2236"   # slightly lighter card
BORDER     = "#1E2D45"   # card/separator border

BLUE       = "#3B82F6"   # primary accent
BLUE_DIM   = "#1D4ED8"   # darker blue for hover
PURPLE     = "#8B5CF6"   # AI / special
GREEN      = "#10B981"   # success
RED        = "#EF4444"   # danger / disable
AMBER      = "#F59E0B"   # warning
CYAN       = "#06B6D4"   # network
PINK       = "#EC4899"   # cleanup / extra
ORANGE     = "#F97316"   # performance

TEXT       = "#F8FAFC"   # primary text
MUTED      = "#94A3B8"   # secondary text
SUBMUTED   = "#475569"   # very dim text

# ── Font helpers ───────────────────────────────────────────────────────────────
# These are None until init_fonts() is called (after the Tk root window exists).
FONT_H1:    "ctk.CTkFont | None" = None
FONT_H2:    "ctk.CTkFont | None" = None
FONT_BODY:  "ctk.CTkFont | None" = None
FONT_SMALL: "ctk.CTkFont | None" = None
FONT_MONO:  "ctk.CTkFont | None" = None


def init_fonts() -> None:
    """Must be called once, after the CTk root window has been created."""
    global FONT_H1, FONT_H2, FONT_BODY, FONT_SMALL, FONT_MONO
    FONT_H1    = ctk.CTkFont(size=22, weight="bold")
    FONT_H2    = ctk.CTkFont(size=15, weight="bold")
    FONT_BODY  = ctk.CTkFont(size=13)
    FONT_SMALL = ctk.CTkFont(size=11)
    FONT_MONO  = ctk.CTkFont(size=11, family="Consolas")


def font(size: int = 13, weight: str = "normal") -> ctk.CTkFont:
    return ctk.CTkFont(size=size, weight=weight)

# ── Category → accent color mapping ───────────────────────────────────────────
CATEGORY_COLORS: dict[str, str] = {
    "Privacy":     BLUE,
    "AI":          PURPLE,
    "UI":          CYAN,
    "Performance": ORANGE,
    "Security":    RED,
    "System":      AMBER,
    "Updates":     GREEN,
    "Network":     CYAN,
    "Cleanup":     PINK,
    "Telemetry":   RED,
    "Gaming":      ORANGE,
    "Useless":     MUTED,
}


def category_color(cat: str) -> str:
    return CATEGORY_COLORS.get(cat, BLUE)


def dim(hex_color: str, alpha: float = 0.15, bg: str = BG_CARD) -> str:
    """Blend hex_color over bg at the given alpha, returning a 6-digit hex string.
    Replaces the unsupported 8-digit hex (#RRGGBBAA) patterns."""
    def _parse(h: str):
        h = h.lstrip("#")
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    fr, fg2, fb = _parse(hex_color)
    br, bg2, bb = _parse(bg)
    r = int(alpha * fr + (1 - alpha) * br)
    g = int(alpha * fg2 + (1 - alpha) * bg2)
    b = int(alpha * fb + (1 - alpha) * bb)
    return f"#{r:02x}{g:02x}{b:02x}"


# ── Widget factories ───────────────────────────────────────────────────────────

def make_card(parent, **kwargs) -> ctk.CTkFrame:
    """A rounded card frame."""
    kw = dict(fg_color=BG_CARD, corner_radius=10, border_width=1, border_color=BORDER)
    kw.update(kwargs)
    return ctk.CTkFrame(parent, **kw)


def make_section_header(parent, title: str, color: str = BLUE, icon: str = "") -> ctk.CTkFrame:
    """A section header with a colored accent bar on the left."""
    frame = ctk.CTkFrame(parent, fg_color="transparent")
    # Colored indicator bar
    ctk.CTkFrame(frame, width=4, height=22, fg_color=color, corner_radius=2).pack(
        side="left", padx=(0, 10), pady=2
    )
    ctk.CTkLabel(
        frame,
        text=f"{icon}  {title}" if icon else title,
        font=FONT_H2, text_color=TEXT, anchor="w"
    ).pack(side="left")
    return frame


def make_badge(parent, text: str, color: str = GREEN) -> ctk.CTkLabel:
    """A small colored badge label."""
    return ctk.CTkLabel(
        parent, text=text,
        font=ctk.CTkFont(size=10, weight="bold"),
        text_color=color,
        fg_color=dim(color, 0.15),
        corner_radius=4,
        width=0, padx=6, pady=2,
    )


def make_tab_header(parent, title: str, subtitle: str, icon: str, color: str) -> ctk.CTkFrame:
    """A large header bar at the top of each tab."""
    frame = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=0, height=72)
    frame.pack_propagate(False)

    # Left colored accent strip
    ctk.CTkFrame(frame, width=5, fg_color=color, corner_radius=0).pack(side="left", fill="y")

    inner = ctk.CTkFrame(frame, fg_color="transparent")
    inner.pack(side="left", padx=20, pady=0, fill="y")

    ctk.CTkLabel(
        inner, text=f"{icon}  {title}",
        font=ctk.CTkFont(size=20, weight="bold"), text_color=TEXT, anchor="w"
    ).pack(anchor="w")
    ctk.CTkLabel(
        inner, text=subtitle,
        font=FONT_SMALL, text_color=MUTED, anchor="w"
    ).pack(anchor="w")

    return frame
