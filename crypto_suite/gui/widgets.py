"""Widgets réutilisables — UX orientée saisie claire."""

from __future__ import annotations

import customtkinter as ctk
from typing import Callable, Optional

from crypto_suite.gui.themes import THEME


def _focus_widget(_event, widget) -> None:
    try:
        widget.focus_set()
        if isinstance(widget, ctk.CTkTextbox) and not getattr(widget, "_read_only", False):
            widget.configure(state="normal")
    except Exception:
        pass


class CyberCard(ctk.CTkFrame):
    """Carte avec titre."""

    def __init__(self, master, title: str = "", **kwargs):
        super().__init__(
            master,
            fg_color=THEME.bg_card,
            corner_radius=THEME.corner_radius,
            border_width=1,
            border_color=THEME.border,
            **kwargs,
        )
        if title:
            ctk.CTkLabel(
                self,
                text=title,
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=THEME.accent,
            ).pack(anchor="w", padx=16, pady=(12, 4))


class HelpBanner(ctk.CTkFrame):
    """Bandeau d'aide étape par étape."""

    def __init__(self, master, steps: str):
        super().__init__(master, fg_color=THEME.bg_card, corner_radius=8, border_width=1, border_color=THEME.accent_dim)
        ctk.CTkLabel(
            self,
            text=steps,
            font=ctk.CTkFont(size=12),
            text_color=THEME.text_secondary,
            justify="left",
            wraplength=900,
        ).pack(anchor="w", padx=14, pady=10)


class LabeledPanel(CyberCard):
    """
    Panneau avec étiquette visible (ENTRÉE / SORTIE / PARAMÈTRES).

    Résout la confusion : l'utilisateur sait exactement où taper.
    """

    STYLES = {
        "input": {"badge": "📝 DONNÉE D'ENTRÉE", "color": THEME.accent, "border": THEME.accent},
        "output": {"badge": "📤 RÉSULTAT", "color": THEME.info, "border": THEME.info},
        "params": {"badge": "⚙ PARAMÈTRES", "color": THEME.warning, "border": THEME.border},
        "log": {"badge": "📋 JOURNAL", "color": THEME.text_muted, "border": THEME.border},
    }

    def __init__(
        self,
        master,
        panel_type: str = "input",
        hint: str = "",
        **kwargs,
    ):
        style = self.STYLES.get(panel_type, self.STYLES["input"])
        super().__init__(master, **kwargs)
        self.configure(border_color=style["border"], border_width=2)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=12, pady=(10, 0))

        ctk.CTkLabel(
            header,
            text=style["badge"],
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=style["color"],
        ).pack(side="left")

        if hint:
            ctk.CTkLabel(
                header,
                text=f"  —  {hint}",
                font=ctk.CTkFont(size=11),
                text_color=THEME.text_muted,
            ).pack(side="left", padx=(4, 0))

        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True, padx=12, pady=(6, 12))


class CyberButton(ctk.CTkButton):
    def __init__(self, master, text: str = "", command: Optional[Callable] = None, **kwargs):
        super().__init__(
            master,
            text=text,
            command=command,
            fg_color=THEME.accent,
            hover_color=THEME.accent_hover,
            text_color=THEME.bg_dark,
            font=ctk.CTkFont(size=13, weight="bold"),
            corner_radius=8,
            height=38,
            **kwargs,
        )


class SecondaryButton(ctk.CTkButton):
    def __init__(self, master, text: str = "", command: Optional[Callable] = None, **kwargs):
        super().__init__(
            master,
            text=text,
            command=command,
            fg_color=THEME.bg_input,
            hover_color=THEME.border,
            text_color=THEME.text_primary,
            border_width=1,
            border_color=THEME.border,
            font=ctk.CTkFont(size=12),
            corner_radius=8,
            height=36,
            **kwargs,
        )


class CyberTextbox(ctk.CTkTextbox):
    def __init__(self, master, height: int = 120, read_only: bool = False, **kwargs):
        super().__init__(
            master,
            height=height,
            fg_color=THEME.bg_input,
            border_color=THEME.border,
            border_width=1,
            text_color=THEME.text_primary,
            font=ctk.CTkFont(family="Courier", size=14),
            corner_radius=8,
            wrap="word",
            activate_scrollbars=True,
            **kwargs,
        )
        self._read_only = read_only
        self.configure(state="disabled" if read_only else "normal")
        if not read_only:
            self.bind("<Button-1>", lambda e: _focus_widget(e, self), add="+")

    def _set_state(self, state: str) -> None:
        """CTkTextbox ne supporte pas cget('state') — on utilise configure uniquement."""
        try:
            self.configure(state=state)
        except Exception:
            pass

    def get_text(self) -> str:
        if self._read_only:
            self._set_state("normal")
        try:
            return self.get("1.0", "end-1c").strip()
        finally:
            if self._read_only:
                self._set_state("disabled")

    def set_text(self, text: str) -> None:
        """Écrit du texte — fonctionne aussi en lecture seule."""
        self._set_state("normal")
        self.delete("1.0", "end")
        if text:
            self.insert("1.0", str(text))
        if self._read_only:
            self._set_state("disabled")
        self.see("1.0")
        self.update_idletasks()

    def clear(self) -> None:
        self.set_text("")


class CyberEntry(ctk.CTkEntry):
    def __init__(self, master, placeholder: str = "", label: str = "", **kwargs):
        container = master
        if label:
            wrapper = ctk.CTkFrame(master, fg_color="transparent")
            wrapper.pack(side="left", fill="x", expand=True, padx=4)
            ctk.CTkLabel(
                wrapper, text=label, font=ctk.CTkFont(size=11), text_color=THEME.text_muted
            ).pack(anchor="w")
            container = wrapper

        super().__init__(
            container,
            placeholder_text=placeholder,
            fg_color=THEME.bg_input,
            border_color=THEME.border,
            text_color=THEME.text_primary,
            placeholder_text_color=THEME.text_muted,
            corner_radius=8,
            height=38,
            font=ctk.CTkFont(size=13),
            **kwargs,
        )
        self.bind("<Button-1>", lambda e: _focus_widget(e, self), add="+")


class InputArea:
    """Zone d'entrée complète : panneau + zone de texte."""

    def __init__(
        self,
        master,
        hint: str = "Tapez ou collez votre texte ici",
        default: str = "",
        height: int = 110,
    ):
        self.panel = LabeledPanel(
            master,
            panel_type="input",
            hint="texte clair à traiter",
        )
        self.panel.pack(fill="x", pady=(0, 8))
        self.textbox = CyberTextbox(self.panel.body, height=height)
        self.textbox.pack(fill="x")
        if default:
            self.textbox.insert("1.0", default)
        ctk.CTkLabel(
            self.panel.body,
            text=f"💡 {hint}",
            font=ctk.CTkFont(size=10),
            text_color=THEME.text_muted,
        ).pack(anchor="w", pady=(4, 0))

    def get(self) -> str:
        return self.textbox.get_text()

    def clear(self) -> None:
        self.textbox.clear()

    def focus(self) -> None:
        self.textbox.focus_set()


class StatusLabel(ctk.CTkLabel):
    """Bandeau de retour immédiat après une action."""

    def __init__(self, master):
        super().__init__(
            master,
            text="",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=THEME.text_muted,
            anchor="w",
        )
        self.pack(fill="x", pady=(4, 0))

    def ok(self, message: str = "Opération réussie") -> None:
        self.configure(text=f"✓ {message}", text_color=THEME.success)
        self.update_idletasks()

    def error(self, message: str) -> None:
        self.configure(text=f"✗ {message}", text_color=THEME.danger)
        self.update_idletasks()

    def warn(self, message: str) -> None:
        self.configure(text=f"⚠ {message}", text_color=THEME.warning)
        self.update_idletasks()

    def clear(self) -> None:
        self.configure(text="", text_color=THEME.text_muted)


class OutputArea:
    """Zone de résultat en lecture seule + actions."""

    def __init__(self, master, height: int = 110):
        self.panel = LabeledPanel(
            master,
            panel_type="output",
            hint="résultat du chiffrement / déchiffrement",
        )
        self.panel.pack(fill="x", pady=(8, 0))

        self.textbox = CyberTextbox(self.panel.body, height=height, read_only=True)
        self.textbox.pack(fill="x", expand=True)

        actions = ctk.CTkFrame(self.panel.body, fg_color="transparent")
        actions.pack(fill="x", pady=(6, 0))

        SecondaryButton(actions, text="📋 Copier", command=self._copy, width=100).pack(side="left", padx=(0, 6))
        SecondaryButton(actions, text="🗑 Effacer", command=self.clear, width=100).pack(side="left")

    def set(self, text: str) -> None:
        self.textbox.set_text(text or "")
        try:
            root = self.textbox.winfo_toplevel()
            root.update_idletasks()
        except Exception:
            pass

    def clear(self) -> None:
        self.set("")

    def _copy(self) -> None:
        text = self.textbox.get_text()
        if text:
            self.textbox.clipboard_clear()
            self.textbox.clipboard_append(text)


class LogConsole(CyberTextbox):
    def __init__(self, master, height: int = 72):
        self._panel = LabeledPanel(master, panel_type="log", hint="messages système")
        self._panel.pack(fill="x", pady=(12, 0))
        super().__init__(self._panel.body, height=height, read_only=True)

    def log(self, message: str, level: str = "INFO") -> None:
        self._set_state("normal")
        prefix = {"INFO": "", "WARN": "⚠ ", "ERROR": "✗ ", "OK": "✓ "}.get(level, "")
        self.insert("end", f"[{level}] {prefix}{message}\n")
        self.see("end")
        self._set_state("disabled")


class StatCard(CyberCard):
    def __init__(self, master, title: str, value: str, subtitle: str = ""):
        super().__init__(master)
        ctk.CTkLabel(
            self, text=title, font=ctk.CTkFont(size=11), text_color=THEME.text_muted
        ).pack(anchor="w", padx=16, pady=(12, 0))
        self.value_label = ctk.CTkLabel(
            self,
            text=value,
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=THEME.text_primary,
        )
        self.value_label.pack(anchor="w", padx=16, pady=4)
        if subtitle:
            ctk.CTkLabel(
                self, text=subtitle, font=ctk.CTkFont(size=10), text_color=THEME.text_secondary
            ).pack(anchor="w", padx=16, pady=(0, 12))

    def set_value(self, value: str) -> None:
        self.value_label.configure(text=value)


class ActionBar(ctk.CTkFrame):
    """Barre d'actions principales."""

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        ctk.CTkLabel(
            self,
            text="ACTIONS",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=THEME.text_muted,
        ).pack(anchor="w", pady=(0, 6))

        self._row = ctk.CTkFrame(self, fg_color="transparent")
        self._row.pack(fill="x")

    def add_primary(self, text: str, command: Callable) -> None:
        CyberButton(self._row, text=text, command=command).pack(side="left", padx=(0, 8))

    def add_secondary(self, text: str, command: Callable) -> None:
        SecondaryButton(self._row, text=text, command=command).pack(side="left", padx=(0, 8))
