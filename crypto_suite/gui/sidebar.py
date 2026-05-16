"""Barre latérale de navigation."""

from __future__ import annotations

import customtkinter as ctk
from typing import Callable, Dict, List, Tuple

from crypto_suite.gui.themes import THEME


NAV_ITEMS: List[Tuple[str, str, str]] = [
    ("home", "Accueil", "⌂"),
    ("classical", "Classique", "◈"),
    ("symmetric", "Symétrique", "⬡"),
    ("asymmetric", "Asymétrique", "◎"),
    ("hashing", "Hachage", "#"),
    ("signatures", "Signatures", "✎"),
    ("attacks", "Attaques", "⚡"),
    ("benchmarks", "Benchmarks", "▣"),
    ("secure", "Comms sécurisées", "⬢"),
    ("console", "Console", ">_"),
]


class Sidebar(ctk.CTkFrame):
    """Menu latéral avec navigation par catégorie."""

    def __init__(self, master, on_navigate: Callable[[str], None]):
        super().__init__(
            master,
            width=THEME.sidebar_width,
            fg_color=THEME.bg_panel,
            corner_radius=0,
        )
        self.on_navigate = on_navigate
        self._buttons: Dict[str, ctk.CTkButton] = {}
        self._active = "home"

        self.grid_propagate(False)
        self._build_header()
        self._build_nav()
        self._build_footer()

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=16, pady=(24, 16))
        ctk.CTkLabel(
            header,
            text="CRYPTO",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=THEME.accent,
        ).pack(anchor="w")
        ctk.CTkLabel(
            header,
            text="SUITE v1.0",
            font=ctk.CTkFont(size=11),
            text_color=THEME.text_muted,
        ).pack(anchor="w")

    def _build_nav(self) -> None:
        nav_frame = ctk.CTkFrame(self, fg_color="transparent")
        nav_frame.pack(fill="both", expand=True, padx=8, pady=8)

        for page_id, label, icon in NAV_ITEMS:
            btn = ctk.CTkButton(
                nav_frame,
                text=f"  {icon}  {label}",
                anchor="w",
                fg_color="transparent",
                hover_color=THEME.bg_card,
                text_color=THEME.text_secondary,
                font=ctk.CTkFont(size=13),
                height=40,
                corner_radius=8,
                command=lambda p=page_id: self._select(p),
            )
            btn.pack(fill="x", pady=2)
            self._buttons[page_id] = btn

        self._highlight("home")

    def _build_footer(self) -> None:
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", padx=16, pady=16)
        ctk.CTkLabel(
            footer,
            text="🔒 Mode sécurisé",
            font=ctk.CTkFont(size=10),
            text_color=THEME.accent_dim,
        ).pack(anchor="w")

    def _select(self, page_id: str) -> None:
        self._highlight(page_id)
        self.on_navigate(page_id)

    def _highlight(self, page_id: str) -> None:
        self._active = page_id
        for pid, btn in self._buttons.items():
            if pid == page_id:
                btn.configure(fg_color=THEME.bg_card, text_color=THEME.accent)
            else:
                btn.configure(fg_color="transparent", text_color=THEME.text_secondary)
