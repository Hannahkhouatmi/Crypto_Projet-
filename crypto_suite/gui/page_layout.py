"""Helpers de mise en page pour les pages crypto."""

from __future__ import annotations

import customtkinter as ctk

from crypto_suite.gui.themes import THEME
from crypto_suite.gui.widgets import HelpBanner, LabeledPanel, LogConsole


def page_title(parent, title: str, subtitle: str = "") -> None:
    ctk.CTkLabel(
        parent,
        text=title,
        font=ctk.CTkFont(size=26, weight="bold"),
        text_color=THEME.text_primary,
    ).pack(anchor="w", pady=(0, 4))
    if subtitle:
        ctk.CTkLabel(
            parent,
            text=subtitle,
            font=ctk.CTkFont(size=12),
            text_color=THEME.text_secondary,
        ).pack(anchor="w", pady=(0, 10))


def workflow_hint(parent, steps: str) -> None:
    HelpBanner(parent, steps).pack(fill="x", pady=(0, 12))


def params_panel(parent) -> ctk.CTkFrame:
    panel = LabeledPanel(parent, panel_type="params", hint="algorithme et clé")
    panel.pack(fill="x", pady=(0, 8))
    return panel.body


def bottom_log(parent) -> LogConsole:
    return LogConsole(parent, height=70)
