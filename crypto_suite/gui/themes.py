"""Thème cybersécurité futuriste pour CustomTkinter."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CyberTheme:
    """Palette de couleurs dark mode."""

    bg_dark: str = "#0a0e17"
    bg_panel: str = "#111827"
    bg_card: str = "#1a2332"
    bg_input: str = "#0f1623"
    accent: str = "#00d4aa"
    accent_hover: str = "#00f5c4"
    accent_dim: str = "#007a62"
    danger: str = "#ff4757"
    warning: str = "#ffa502"
    info: str = "#3498db"
    text_primary: str = "#e8eef4"
    text_secondary: str = "#8b9cb3"
    text_muted: str = "#5c6b7f"
    border: str = "#2a3548"
    success: str = "#2ed573"
    font_family: str = "SF Pro Display"
    font_mono: str = "Menlo"
    sidebar_width: int = 240
    corner_radius: int = 12


THEME = CyberTheme()

# Configuration CustomTkinter globale
CTK_APPEARANCE = "dark"
CTK_COLOR_THEME = "dark-blue"
