"""Page GUI — Sécurisation des communications (Exercices 6.1 à 6.4)."""

from __future__ import annotations

from typing import Callable, Optional

import customtkinter as ctk

from crypto_suite.gui.page_layout import workflow_hint
from crypto_suite.gui.themes import THEME
from crypto_suite.gui.widgets import (
    ActionBar,
    CyberButton,
    CyberCard,
    CyberEntry,
    InputArea,
    LabeledPanel,
    LogConsole,
    OutputArea,
    SecondaryButton,
    StatusLabel,
)


class SecureCommsPage:
    """Sécurisation des communications A ↔ B."""

    def __init__(
        self,
        parent: ctk.CTkFrame,
        log_callback: Optional[Callable[[str, str], None]] = None,
    ):
        self.parent = parent
        self._external_log = log_callback
        self._tcp = None
        self._udp = None
        self._bt = None
        self._vote = None
        self._build()

    def _log(self, console: LogConsole, msg: str, level: str = "INFO") -> None:
        console.log(msg, level)
        if self._external_log:
            self._external_log(msg, level)

    def _build(self) -> None:
        # En-tête
        header = ctk.CTkFrame(self.parent, fg_color="transparent")
        header.pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(
            header,
            text="Sécurisation des communications",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=THEME.accent,
        ).pack(anchor="w")
        ctk.CTkLabel(
            header,
            text="Exercices 6.1 à 6.4 — Confidentialité · Authenticité · Intégrité · Anonymat",
            font=ctk.CTkFont(size=12),
            text_color=THEME.text_secondary,
        ).pack(anchor="w")

        # Objectifs
        obj = CyberCard(self.parent, "Objectifs du protocole")
        obj.pack(fill="x", pady=(0, 10))
        for line in (
            "• Confidentialité : AES-256-GCM + échange de clés RSA-OAEP",
            "• Authenticité : signatures RSA-PSS sur chaque message",
            "• Intégrité : HMAC-SHA256 + tag GCM",
            "• Anonymat (vote) : bulletins chiffrés homomorphiques (Paillier)",
        ):
            ctk.CTkLabel(obj, text=line, text_color=THEME.text_secondary, anchor="w").pack(
                anchor="w", padx=16, pady=2
            )

        workflow_hint(
            self.parent,
            "Choisissez un onglet ci-dessous → configurez → lancez serveur/client ou vote",
        )

        # Onglets
        tabs = ctk.CTkTabview(
            self.parent,
            fg_color=THEME.bg_panel,
            corner_radius=10,
            border_width=1,
            border_color=THEME.border,
            segmented_button_fg_color=THEME.bg_card,
            segmented_button_selected_color=THEME.accent,
            segmented_button_selected_hover_color=THEME.accent_hover,
            segmented_button_unselected_color=THEME.bg_input,
            segmented_button_unselected_hover_color=THEME.border,
            text_color=THEME.text_primary,
            text_color_disabled=THEME.text_muted,
        )
        tabs.pack(fill="both", expand=True, pady=(0, 8))

        self._tab_tcp(tabs.add("6.1 TCP/IP"))
        self._tab_bluetooth(tabs.add("6.2 Bluetooth"))
        self._tab_udp(tabs.add("6.3 UDP / Wi-Fi"))
        self._tab_vote(tabs.add("6.4 Vote homomorphique"))

    def _exercise_header(self, tab, title: str, subtitle: str) -> StatusLabel:
        ctk.CTkLabel(
            tab,
            text=title,
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=THEME.text_primary,
        ).pack(anchor="w", pady=(8, 2))
        ctk.CTkLabel(
            tab,
            text=subtitle,
            font=ctk.CTkFont(size=11),
            text_color=THEME.text_muted,
            wraplength=700,
            justify="left",
        ).pack(anchor="w", pady=(0, 8))
        return StatusLabel(tab)

    def _conn_fields(self, parent, host: str, port: int) -> tuple[CyberEntry, CyberEntry]:
        panel = LabeledPanel(parent, panel_type="params", hint="connexion réseau")
        panel.pack(fill="x", pady=4)
        row = ctk.CTkFrame(panel.body, fg_color="transparent")
        row.pack(fill="x")
        ctk.CTkLabel(row, text="Hôte", width=55, anchor="w").pack(side="left")
        host_e = CyberEntry(row, placeholder="127.0.0.1")
        host_e.pack(side="left", padx=(0, 16))
        host_e.insert(0, host)
        ctk.CTkLabel(row, text="Port", width=40, anchor="w").pack(side="left")
        port_e = CyberEntry(row, placeholder=str(port))
        port_e.pack(side="left")
        port_e.insert(0, str(port))
        return host_e, port_e

    def _message_panel(self, parent) -> tuple[CyberEntry, LogConsole]:
        msg_panel = LabeledPanel(parent, panel_type="input", hint="message à envoyer")
        msg_panel.pack(fill="x", pady=6)
        msg_e = CyberEntry(msg_panel.body, placeholder="Tapez votre message ici…")
        msg_e.pack(fill="x", pady=4)
        msg_e.bind("<Return>", lambda e: None)
        console = LogConsole(parent, height=100)
        return msg_e, console

    def _tab_tcp(self, tab) -> None:
        status = self._exercise_header(
            tab,
            "Exercice 6.1 — Sockets TCP/IP sécurisés",
            "Serveur (A) puis Client (B) sur le même hôte/port. Messages chiffrés RSA+AES.",
        )
        host_e, port_e = self._conn_fields(tab, "127.0.0.1", 9443)
        ssl_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(tab, text="Activer TLS (ssl)", variable=ssl_var, text_color=THEME.text_secondary).pack(
            anchor="w", pady=4
        )

        actions = ActionBar(tab)
        actions.pack(fill="x", pady=4)
        msg_e, console = self._message_panel(tab)

        def get_mgr():
            from crypto_suite.secure_app.secure_transport import SecureTCPManager

            return SecureTCPManager(
                host_e.get().strip() or "127.0.0.1",
                int(port_e.get().strip() or "9443"),
                use_ssl=ssl_var.get(),
            )

        def on_msg(text: str) -> None:
            tab.after(0, lambda: console.log(f"← {text}", "OK"))

        def start_srv():
            try:
                self._tcp = get_mgr()
                self._tcp.on_log = lambda m: tab.after(0, lambda: console.log(m, "INFO"))
                self._tcp.on_message = on_msg
                self._tcp.start_server()
                status.ok("Serveur A démarré — en attente du client B")
                self._log(console, "Serveur TCP en écoute", "OK")
            except Exception as e:
                status.error(str(e))
                self._log(console, str(e), "ERROR")

        def start_cli():
            try:
                self._tcp = get_mgr()
                self._tcp.on_log = lambda m: tab.after(0, lambda: console.log(m, "INFO"))
                self._tcp.on_message = on_msg
                self._tcp.connect_client()
                status.ok("Client B — connexion en cours…")
                self._log(console, "Connexion client lancée", "OK")
            except Exception as e:
                status.error(str(e))
                self._log(console, str(e), "ERROR")

        def send_msg():
            try:
                text = msg_e.get().strip()
                if not text:
                    status.warn("Saisissez un message")
                    return
                if not self._tcp:
                    status.warn("Démarrez d'abord Serveur (A) ou Client (B)")
                    return
                self._tcp.send(text)
                console.log(f"→ {text}", "INFO")
                status.ok("Message envoyé (chiffré)")
                msg_e.delete(0, "end")
            except Exception as e:
                status.error(str(e))
                self._log(console, str(e), "ERROR")

        actions.add_primary("▶ Serveur (A)", start_srv)
        actions.add_primary("▶ Client (B)", start_cli)
        actions.add_secondary("Envoyer", send_msg)
        msg_e.bind("<Return>", lambda e: send_msg())

    def _tab_bluetooth(self, tab) -> None:
        status = self._exercise_header(
            tab,
            "Exercice 6.2 — Bluetooth RFCOMM",
            "PyBluez si disponible, sinon simulation TCP locale (port 9560).",
        )
        addr_e = CyberEntry(tab, placeholder="Adresse : 127.0.0.1 ou adresse MAC BT")
        addr_e.pack(fill="x", pady=4)
        addr_e.insert(0, "127.0.0.1")
        actions = ActionBar(tab)
        actions.pack(fill="x", pady=4)
        msg_e, console = self._message_panel(tab)

        def get_bt():
            from crypto_suite.secure_app.secure_transport import SecureBluetoothManager

            return SecureBluetoothManager()

        def start_srv():
            self._bt = get_bt()
            self._bt.on_log = lambda m: tab.after(0, lambda: console.log(m, "INFO"))
            self._bt.on_message = lambda t: tab.after(0, lambda: console.log(f"← {t}", "OK"))
            self._bt.start_server()
            status.ok("Serveur RFCOMM / simulation actif")
            self._log(console, "Bluetooth serveur OK", "OK")

        def connect():
            self._bt = get_bt()
            self._bt.on_log = lambda m: tab.after(0, lambda: console.log(m, "INFO"))
            self._bt.on_message = lambda t: tab.after(0, lambda: console.log(f"← {t}", "OK"))
            self._bt.connect(addr_e.get().strip() or "127.0.0.1")
            status.ok("Connexion client lancée")

        def send_msg():
            if not self._bt:
                status.warn("Démarrez serveur ou client d'abord")
                return
            text = msg_e.get().strip()
            if text:
                self._bt.send(text)
                console.log(f"→ {text}", "INFO")
                status.ok("Message BT envoyé")
                msg_e.delete(0, "end")

        actions.add_primary("Serveur RFCOMM", start_srv)
        actions.add_primary("Client", connect)
        actions.add_secondary("Envoyer", send_msg)

    def _tab_udp(self, tab) -> None:
        status = self._exercise_header(
            tab,
            "Exercice 6.3 — UDP / Wi-Fi (chat)",
            "Chat UDP avec enveloppes signées AES+RSA. Idéal pour réseau local.",
        )
        host_e, port_e = self._conn_fields(tab, "127.0.0.1", 9555)
        target_row = ctk.CTkFrame(tab, fg_color="transparent")
        target_row.pack(fill="x", pady=4)
        ctk.CTkLabel(target_row, text="IP cible", width=55).pack(side="left")
        target_e = CyberEntry(target_row, placeholder="127.0.0.1")
        target_e.pack(side="left", fill="x", expand=True)
        target_e.insert(0, "127.0.0.1")

        actions = ActionBar(tab)
        actions.pack(fill="x", pady=4)
        msg_e, console = self._message_panel(tab)

        def get_udp():
            from crypto_suite.secure_app.secure_transport import SecureUDPManager

            return SecureUDPManager(
                host_e.get().strip() or "127.0.0.1",
                int(port_e.get().strip() or "9555"),
            )

        def listen():
            self._udp = get_udp()
            self._udp.on_log = lambda m: tab.after(0, lambda: console.log(m, "INFO"))
            self._udp.on_message = lambda t: tab.after(0, lambda: console.log(t, "OK"))
            self._udp.start_listener()
            status.ok("UDP en écoute")
            self._log(console, "Écoute UDP active", "OK")

        def send_msg():
            try:
                text = msg_e.get().strip()
                if not text:
                    status.warn("Message vide")
                    return
                if not self._udp:
                    self._udp = get_udp()
                    self._udp.init_channel()
                self._udp.send(text, target_e.get().strip() or "127.0.0.1")
                console.log(f"→ {text}", "INFO")
                status.ok("UDP envoyé")
                msg_e.delete(0, "end")
            except Exception as e:
                status.error(str(e))
                self._log(console, str(e), "ERROR")

        actions.add_primary("▶ Écouter", listen)
        actions.add_secondary("Envoyer", send_msg)

    def _tab_vote(self, tab) -> None:
        status = self._exercise_header(
            tab,
            "Exercice 6.4 — Vote électronique homomorphique",
            "Paillier : E(v1)·E(v2)=E(v1+v2). Décompte sans déchiffrer chaque bulletin.",
        )

        vote_params = LabeledPanel(tab, panel_type="params", hint="bulletin")
        vote_params.pack(fill="x", pady=4)
        row = ctk.CTkFrame(vote_params.body, fg_color="transparent")
        row.pack(fill="x")
        ctk.CTkLabel(row, text="Choix", width=50).pack(side="left")
        choice_menu = ctk.CTkOptionMenu(row, values=["Oui", "Non", "Abstention"], width=140)
        choice_menu.pack(side="left", padx=(0, 16))
        ctk.CTkLabel(row, text="Token", width=50).pack(side="left")
        token_e = CyberEntry(row, placeholder="vide = généré auto")
        token_e.pack(side="left", fill="x", expand=True)

        actions = ActionBar(tab)
        actions.pack(fill="x", pady=6)
        result_out = OutputArea(tab, height=100)
        console = LogConsole(tab, height=80)

        def init_vote():
            from crypto_suite.secure_app.paillier_vote import HomomorphicVoteSystem

            self._vote = HomomorphicVoteSystem.create(768)
            status.ok("Système Paillier initialisé")
            self._log(console, "Vote homomorphique prêt", "OK")

        def cast():
            try:
                if not self._vote:
                    init_vote()
                token = token_e.get().strip() or self._vote.issue_token()
                receipt, _ = self._vote.cast_encrypted_vote(token, choice_menu.get())
                status.ok(f"Vote enregistré — reçu {receipt[:12]}…")
                self._log(console, f"Vote chiffré : {choice_menu.get()}", "OK")
                token_e.delete(0, "end")
            except Exception as e:
                status.error(str(e))
                self._log(console, str(e), "ERROR")

        def tally():
            try:
                if not self._vote:
                    status.warn("Initialisez et enregistrez des votes")
                    return
                r = self._vote.homomorphic_tally()
                result_out.set(str(r))
                status.ok(f"Décompte : {r.get('total_yes_votes', 0)} oui sur {r.get('ballot_count', 0)}")
                self._log(console, "Décompte homomorphique OK", "OK")
            except Exception as e:
                status.error(str(e))
                self._log(console, str(e), "ERROR")

        def demo():
            try:
                init_vote()
                for _ in range(3):
                    self._vote.cast_encrypted_vote(self._vote.issue_token(), "Oui")
                for _ in range(2):
                    self._vote.cast_encrypted_vote(self._vote.issue_token(), "Non")
                self._vote.cast_encrypted_vote(self._vote.issue_token(), "Abstention")
                result_out.set(self._vote.export_audit())
                status.ok("Démo : 6 votes simulés")
                self._log(console, "Démo vote terminée", "OK")
            except Exception as e:
                status.error(str(e))

        def qr_vote():
            try:
                if not self._vote:
                    init_vote()
                from pathlib import Path

                import qrcode

                token = self._vote.issue_token()
                data = self._vote.qr_registration(token)
                path = Path(__file__).resolve().parents[1] / "assets" / "vote_qr.png"
                path.parent.mkdir(parents=True, exist_ok=True)
                qrcode.make(data).save(path)
                result_out.set(f"QR code généré :\n{path}\n\nToken : {token}")
                status.ok("QR sauvegardé dans assets/")
                self._log(console, f"QR : {path}", "OK")
            except Exception as e:
                status.error(str(e))

        actions.add_primary("Initialiser", init_vote)
        actions.add_primary("Voter", cast)
        actions.add_primary("Décompte", tally)
        actions.add_secondary("Démo 6 votes", demo)
        actions.add_secondary("QR code", qr_vote)
