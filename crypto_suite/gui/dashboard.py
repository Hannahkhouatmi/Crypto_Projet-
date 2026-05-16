"""Application principale et pages GUI."""

from __future__ import annotations

import os
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox
from typing import Optional

import customtkinter as ctk

# Assurer l'import du package depuis la racine projet
_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from crypto_suite.gui.sidebar import Sidebar
from crypto_suite.gui.themes import THEME, CTK_APPEARANCE, CTK_COLOR_THEME
from crypto_suite.gui.page_layout import bottom_log, page_title, params_panel, workflow_hint
from crypto_suite.gui.widgets import (
    ActionBar,
    CyberButton,
    CyberCard,
    CyberEntry,
    CyberTextbox,
    InputArea,
    LabeledPanel,
    OutputArea,
    SecondaryButton,
    StatCard,
    StatusLabel,
)
from crypto_suite.utils.logging_config import setup_logging
from crypto_suite.utils.export_utils import export_txt, export_pdf

logger = setup_logging()


class CryptoSuiteApp(ctk.CTk):
    """Fenêtre principale de la suite cryptographique."""

    def __init__(self):
        ctk.set_appearance_mode(CTK_APPEARANCE)
        ctk.set_default_color_theme(CTK_COLOR_THEME)
        super().__init__()
        self.title("Crypto Suite — Laboratoire Cryptographique")
        self.geometry("1280x800")
        self.minsize(1024, 680)
        self.configure(fg_color=THEME.bg_dark)

        self._pages: dict = {}
        self._page_builders: dict = {}
        self._current_page = "home"
        self._build_layout()
        self._setup_drag_drop()
        self._center_window()
        self.after(100, self._preload_pages)
        self.after(200, self._force_show_window)

    def _build_layout(self) -> None:
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = Sidebar(self, on_navigate=self._show_page)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        self.content = ctk.CTkFrame(self, fg_color=THEME.bg_dark, corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        self._page_builders = {
            "home": self._page_home,
            "classical": self._page_classical,
            "symmetric": self._page_symmetric,
            "asymmetric": self._page_asymmetric,
            "hashing": self._page_hashing,
            "signatures": self._page_signatures,
            "attacks": self._page_attacks,
            "benchmarks": self._page_benchmarks,
            "secure": self._page_secure,
            "console": self._page_console,
        }
        # Écran de chargement puis construction paresseuse des pages
        self._loading = ctk.CTkLabel(
            self.content,
            text="Chargement de Crypto Suite…",
            font=ctk.CTkFont(size=16),
            text_color=THEME.accent,
        )
        self._loading.grid(row=0, column=0, padx=24, pady=24)
        self.update_idletasks()

    def _center_window(self) -> None:
        """Centre la fenêtre sur l'écran."""
        self.update_idletasks()
        w, h = 1280, 800
        sw = max(self.winfo_screenwidth(), w)
        sh = max(self.winfo_screenheight(), h)
        x = max(0, (sw - w) // 2)
        y = max(0, (sh - h) // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _force_show_window(self) -> None:
        """Force l'affichage au premier plan (macOS / Cursor)."""
        try:
            self.state("normal")
            self.deiconify()
            self.lift()
            self.attributes("-topmost", True)
            self.focus_force()
            self.update()
            self.after(800, lambda: self.attributes("-topmost", False))
        except Exception:
            pass

    def _ensure_page(self, page_id: str) -> ctk.CTkFrame:
        """Construit une page à la première visite (démarrage plus rapide)."""
        if page_id in self._pages:
            return self._pages[page_id]

        outer = ctk.CTkFrame(self.content, fg_color=THEME.bg_dark)
        outer.grid_columnconfigure(0, weight=1)
        outer.grid_rowconfigure(0, weight=1)
        frame = ctk.CTkScrollableFrame(
            outer,
            fg_color=THEME.bg_dark,
            scrollbar_button_color=THEME.border,
        )
        frame.grid(row=0, column=0, sticky="nsew")
        builder = self._page_builders.get(page_id)
        if builder:
            builder(frame)
        self._pages[page_id] = outer
        return outer

    def _preload_pages(self) -> None:
        """Affiche uniquement l'accueil — les autres pages se chargent à la navigation."""
        self._ensure_page("home")
        if hasattr(self, "_loading"):
            self._loading.grid_forget()
        self._show_page("home")
        self._force_show_window()
        print("Crypto Suite — fenêtre prête (accueil).", flush=True)

    def _show_page(self, page_id: str) -> None:
        self._ensure_page(page_id)
        for pid, frame in self._pages.items():
            frame.grid_forget()
        self._pages[page_id].grid(row=0, column=0, sticky="nsew", padx=24, pady=24)
        self._current_page = page_id

    def _notify(self, title: str, message: str, icon: str = "info") -> None:
        if icon == "error":
            messagebox.showerror(title, message)
        elif icon == "warning":
            messagebox.showwarning(title, message)
        else:
            messagebox.showinfo(title, message)

    def _setup_drag_drop(self) -> None:
        """Drag & drop basique (fichiers vers zone active)."""
        try:
            self.drop_target_register("DND_Files")  # type: ignore
        except Exception:
            pass

    def _page_header(self, parent, title: str, subtitle: str = "") -> None:
        """Titre de page — le journal se place en bas via _page_footer_log()."""
        page_title(parent, title, subtitle)

    def _page_footer_log(self, parent):
        return bottom_log(parent)

    def _page_home(self, parent) -> None:
        self._page_header(
            parent,
            "Tableau de bord",
            "Suite cryptographique éducative — Python 3.10+",
        )
        stats = ctk.CTkFrame(parent, fg_color="transparent")
        stats.pack(fill="x", pady=8)
        stats.grid_columnconfigure((0, 1, 2, 3), weight=1)
        cards = [
            ("Algorithmes", "40+", "classiques + modernes"),
            ("Modes", "ECB/CBC/CTR", "symétrique"),
            ("Attaques", "6", "démonstrations"),
            ("Réseau", "4", "apps sécurisées"),
        ]
        for i, (t, v, s) in enumerate(cards):
            c = StatCard(stats, t, v, s)
            c.grid(row=0, column=i, padx=6, sticky="nsew")

        card = CyberCard(parent, "Démarrage rapide")
        card.pack(fill="x", pady=12)
        ctk.CTkLabel(
            card,
            text="Sélectionnez un module dans la barre latérale.\n"
            "Glissez-déposez un fichier ou utilisez Exporter pour sauvegarder les résultats.",
            text_color=THEME.text_secondary,
            justify="left",
        ).pack(anchor="w", padx=16, pady=12)

        btn_row = ctk.CTkFrame(card, fg_color="transparent")
        btn_row.pack(fill="x", padx=16, pady=(0, 16))
        CyberButton(btn_row, text="Classique", command=lambda: self._show_page("classical")).pack(
            side="left", padx=4
        )
        CyberButton(btn_row, text="Benchmarks", command=lambda: self._show_page("benchmarks")).pack(
            side="left", padx=4
        )
        CyberButton(btn_row, text="Comms sécurisées", command=lambda: self._show_page("secure")).pack(
            side="left", padx=4
        )
        CyberButton(btn_row, text="Attaques", command=lambda: self._show_page("attacks")).pack(
            side="left", padx=4
        )
        log = self._page_footer_log(parent)
        log.log("Crypto Suite initialisée — choisissez un module à gauche", "OK")

    def _page_classical(self, parent) -> None:
        self._page_header(parent, "Cryptographie classique", "César · Vigenère · Hill · OTP")

        workflow_hint(
            parent,
            "① Texte dans DONNÉE D'ENTRÉE  →  ② Algorithme + clé  →  "
            "③ Chiffrer / Déchiffrer  →  ④ Résultat affiché ci-dessous",
        )

        params = params_panel(parent)
        prow = ctk.CTkFrame(params, fg_color="transparent")
        prow.pack(fill="x")
        ctk.CTkLabel(prow, text="Algorithme", width=90, anchor="w").pack(side="left")
        algo = ctk.CTkOptionMenu(prow, values=["César", "Vigenère", "Hill 2x2", "OTP"], width=140)
        algo.pack(side="left", padx=(0, 16))
        ctk.CTkLabel(prow, text="Clé", width=40, anchor="w").pack(side="left")
        key_entry = CyberEntry(prow, placeholder="César: 3  ·  Vigenère: MOTCLE")
        key_entry.pack(side="left", fill="x", expand=True)
        key_entry.insert(0, "3")

        data_in = InputArea(
            parent,
            hint="Ex: ATTACK AT DAWN",
            default="ATTACK AT DAWN",
            height=100,
        )

        actions = ActionBar(parent)
        actions.pack(fill="x", pady=8)
        status = StatusLabel(parent)
        result_out = OutputArea(parent, height=100)

        def _parse_key() -> str:
            return (key_entry.get() or "").strip()

        def do_encrypt():
            try:
                text = data_in.get()
                if not text:
                    status.warn("Saisissez du texte dans DONNÉE D'ENTRÉE")
                    log.log("Entrée vide", "WARN")
                    data_in.focus()
                    return
                key = _parse_key()
                name = algo.get()
                if name == "César":
                    from crypto_suite.classical.caesar import CaesarCipher
                    shift = int(key) if key else 3
                    out = CaesarCipher(shift).encrypt(text)
                elif name == "Vigenère":
                    from crypto_suite.classical.vigenere import VigenereCipher
                    out = VigenereCipher(key or "KEY").encrypt(text)
                elif name == "Hill 2x2":
                    from crypto_suite.classical.hill import HillCipher
                    out = HillCipher([[3, 3], [2, 5]]).encrypt(text)
                else:
                    from crypto_suite.classical.otp import OneTimePad
                    raw = text.encode("utf-8")
                    k = OneTimePad.generate_key(len(raw))
                    ct = OneTimePad.encrypt(raw, k)
                    out = f"Chiffré (hex):\n{ct.hex()}\n\nClé OTP:\n{k.hex()}"
                result_out.set(out)
                preview = out.split("\n")[0][:60]
                status.ok(f"Chiffré ({name}) : {preview}")
                log.log(f"Chiffrement {name} OK", "OK")
            except ValueError as e:
                status.error(f"Clé invalide : {e}")
                log.log(str(e), "ERROR")
                self._notify("Clé invalide", str(e), "error")
            except Exception as e:
                status.error(str(e))
                log.log(str(e), "ERROR")
                self._notify("Erreur", str(e), "error")

        def do_decrypt():
            try:
                text = data_in.get()
                if not text:
                    status.warn("Saisissez le texte à déchiffrer")
                    return
                key = _parse_key()
                name = algo.get()
                if name == "César":
                    from crypto_suite.classical.caesar import CaesarCipher
                    out = CaesarCipher(int(key) if key else 3).decrypt(text)
                elif name == "Vigenère":
                    from crypto_suite.classical.vigenere import VigenereCipher
                    out = VigenereCipher(key or "KEY").decrypt(text)
                elif name == "Hill 2x2":
                    from crypto_suite.classical.hill import HillCipher
                    out = HillCipher([[3, 3], [2, 5]]).decrypt(text)
                else:
                    result_out.set("OTP : saisir ciphertext + clé hex dans les champs")
                    status.warn("Mode OTP — voir instructions dans RÉSULTAT")
                    return
                result_out.set(out)
                status.ok(f"Déchiffré : {out[:50]}")
                log.log("Déchiffrement OK", "OK")
            except Exception as e:
                status.error(str(e))
                log.log(str(e), "ERROR")
                self._notify("Erreur", str(e), "error")

        def brute_caesar():
            from crypto_suite.classical.caesar import CaesarCipher
            results = CaesarCipher.brute_force(data_in.get() or "")
            lines = [f"Décalage {s} (IC={ic:.4f}): {t}" for s, t, ic in results[:8]]
            result_out.set("\n".join(lines))
            status.ok("Brute force terminé")
            log.log("Brute force OK", "OK")

        def kasiski():
            from crypto_suite.attacks.kasiski import kasiski_examination
            result_out.set(str(kasiski_examination(data_in.get() or "")))
            status.ok("Analyse Kasiski terminée")
            log.log("Kasiski OK", "OK")

        actions.add_primary("▶ Chiffrer", do_encrypt)
        actions.add_primary("◀ Déchiffrer", do_decrypt)
        actions.add_secondary("Brute Force", brute_caesar)
        actions.add_secondary("Kasiski", kasiski)

        log = self._page_footer_log(parent)
        log.log("Prêt — exemple César : ATTACK AT DAWN + clé 3 → DWWDFN DW GDZQ", "INFO")

    def _page_symmetric(self, parent) -> None:
        self._page_header(parent, "Cryptographie symétrique", "AES · DES · RC4 — modes ECB / CBC / CTR")
        workflow_hint(
            parent,
            "① Message dans DONNÉE D'ENTRÉE  →  ② Algorithme + mode + clé  →  "
            "③ Chiffrer (résultat base64 dans RÉSULTAT)  →  ④ Déchiffrer avec le même résultat",
        )

        params = params_panel(parent)
        prow = ctk.CTkFrame(params, fg_color="transparent")
        prow.pack(fill="x")
        ctk.CTkLabel(prow, text="Algorithme", width=80, anchor="w").pack(side="left")
        algo_menu = ctk.CTkOptionMenu(prow, values=["AES-256", "DES", "3DES", "RC4"], width=120)
        algo_menu.pack(side="left", padx=(0, 12))
        ctk.CTkLabel(prow, text="Mode", width=50, anchor="w").pack(side="left")
        mode_menu = ctk.CTkOptionMenu(prow, values=["CBC", "ECB", "CTR"], width=90)
        mode_menu.pack(side="left", padx=(0, 12))
        ctk.CTkLabel(prow, text="Clé hex", width=50, anchor="w").pack(side="left")
        key_entry = CyberEntry(prow, placeholder="vide = clé aléatoire générée")
        key_entry.pack(side="left", fill="x", expand=True)

        data_in = InputArea(parent, hint="Texte ou données à chiffrer", default="Message secret", height=90)
        status_sym = StatusLabel(parent)
        result_out = OutputArea(parent, height=110)

        def get_key(size: int) -> bytes:
            k = key_entry.get().strip()
            if k:
                return bytes.fromhex(k.replace(" ", ""))
            return os.urandom(size)

        def do_op(encrypt: bool):
            import base64

            text = data_in.get().encode()
            mode = mode_menu.get()
            try:
                if algo_menu.get() == "AES-256":
                    from crypto_suite.symmetric.aes import AESCipher

                    key = get_key(32)
                    c = AESCipher(key, mode)
                    if encrypt:
                        payload = c.encrypt(text)
                        result_out.set(
                            f"key={key.hex()}\npayload_b64={base64.b64encode(payload).decode()}"
                        )
                    else:
                        raw = result_out.textbox.get_text()
                        b64 = raw.split("payload_b64=")[1].strip()
                        key = bytes.fromhex(raw.split("key=")[1].split("\n")[0])
                        c = AESCipher(key, mode)
                        result_out.set(c.decrypt(base64.b64decode(b64)).decode())
                elif algo_menu.get() == "RC4":
                    from crypto_suite.symmetric.rc4 import RC4Cipher

                    key = get_key(16)
                    rc4 = RC4Cipher(key)
                    if encrypt:
                        ct = rc4.encrypt(text)
                        result_out.set(f"key={key.hex()}\nct_b64={base64.b64encode(ct).decode()}")
                    else:
                        raw = result_out.textbox.get_text()
                        key = bytes.fromhex(raw.split("key=")[1].split("\n")[0])
                        ct = base64.b64decode(raw.split("ct_b64=")[1].strip())
                        result_out.set(RC4Cipher(key).decrypt(ct).decode())
                else:
                    from crypto_suite.symmetric.des import DESCipher, TripleDESCipher

                    ks = 24 if algo_menu.get() == "3DES" else 8
                    key = get_key(ks)
                    c = TripleDESCipher(key) if algo_menu.get() == "3DES" else DESCipher(key)
                    if encrypt:
                        payload = c.encrypt(text)
                        result_out.set(
                            f"key={key.hex()}\npayload_b64={base64.b64encode(payload).decode()}"
                        )
                    else:
                        raw = result_out.textbox.get_text()
                        key = bytes.fromhex(raw.split("key=")[1].split("\n")[0])
                        b64 = raw.split("payload_b64=")[1].strip()
                        c = (
                            TripleDESCipher(key)
                            if algo_menu.get() == "3DES"
                            else DESCipher(key)
                        )
                        result_out.set(c.decrypt(base64.b64decode(b64)).decode())
                status_sym.ok("Chiffrement OK" if encrypt else "Déchiffrement OK")
                log_sym.log(f"{'Chiffrement' if encrypt else 'Déchiffrement'} OK", "OK")
            except Exception as e:
                status_sym.error(str(e))
                log_sym.log(str(e), "ERROR")
                self._notify("Erreur", str(e), "error")

        def ecb_demo():
            from crypto_suite.symmetric.aes import AESCipher

            key = os.urandom(32)
            data = b"AAAAAAAAAAAAAAAA" + b"BBBBBBBBBBBBBBBB"
            ecb = AESCipher(key, "ECB").encrypt(data)
            cbc = AESCipher(key, "CBC").encrypt(data)
            blocks_ecb = [ecb[i : i + 16].hex() for i in range(0, len(ecb), 16)]
            blocks_cbc = [cbc[i : i + 16].hex() for i in range(16, len(cbc), 16)]
            result_out.set(
                f"ECB blocs uniques: {len(set(blocks_ecb))}/{len(blocks_ecb)}\n"
                f"CBC blocs uniques: {len(set(blocks_cbc))}/{len(blocks_cbc)}\n"
                f"ECB fuite motif: {len(set(blocks_ecb)) < len(blocks_ecb)}"
            )
            log_sym.log("Démo faiblesse ECB", "WARN")

        def avalanche():
            from crypto_suite.symmetric.aes import AESCipher

            c = AESCipher(os.urandom(32), "CBC")
            ratio = c.avalanche_effect(b"test message block!!")
            result_out.set(f"Effet avalanche AES-256: {ratio:.2%} bits modifiés")
            log_sym.log(f"Avalanche: {ratio:.2%}", "OK")

        actions_sym = ActionBar(parent)
        actions_sym.pack(fill="x", pady=10)
        actions_sym.add_primary("▶ Chiffrer", lambda: do_op(True))
        actions_sym.add_primary("◀ Déchiffrer", lambda: do_op(False))
        actions_sym.add_secondary("ECB faible", ecb_demo)
        actions_sym.add_secondary("Avalanche", avalanche)

        def load_file():
            path = filedialog.askopenfilename()
            if path:
                data = Path(path).read_bytes()
                data_in.textbox.set_text(data[:500].decode("utf-8", errors="replace"))
                log_sym.log(f"Fichier chargé: {path}", "OK")

        actions_sym.add_secondary("📁 Fichier", load_file)
        log_sym = self._page_footer_log(parent)
        log_sym.log("Prêt — saisissez le message dans DONNÉE D'ENTRÉE", "INFO")

    def _page_asymmetric(self, parent) -> None:
        self._page_header(parent, "Cryptographie asymétrique", "RSA · DH · ECC · ElGamal")
        workflow_hint(parent, "① Optionnel : message dans ENTRÉE  →  ② Cliquez une action  →  ③ Résultat (clés, chiffrement)")
        data_in = InputArea(parent, hint="Message pour chiffrement hybride (optionnel)", default="", height=70)
        result_out = OutputArea(parent, height=220)
        log = self._page_footer_log(parent)
        actions = ActionBar(parent)
        actions.pack(fill="x", pady=10)

        def gen_rsa():
            from crypto_suite.asymmetric.rsa import RSAHybridCipher

            rsa = RSAHybridCipher.generate(2048)
            result_out.set(
                f"=== RSA 2048 ===\n\nPRIVATE:\n{rsa.export_private_pem().decode()}\n\n"
                f"PUBLIC:\n{rsa.export_public_pem().decode()}"
            )
            log.log("Clés RSA générées", "OK")

        def hybrid():
            from crypto_suite.asymmetric.rsa import RSAHybridCipher

            msg = data_in.get().encode() or b"Message hybride RSA+AES-GCM"
            rsa = RSAHybridCipher.generate(2048)
            token = rsa.encrypt(msg)
            plain = rsa.decrypt(token)
            result_out.set(f"Hybride RSA+AES-GCM\n\nClair: {plain.decode()}\n\nToken:\n{token[:120]}...")
            log.log("Chiffrement hybride OK", "OK")

        def mitm():
            from crypto_suite.attacks.mitm_attack import simulate_dh_mitm

            result_out.set(str(simulate_dh_mitm()))
            log.log("Simulation MITM DH", "WARN")

        def ecc_keys():
            from crypto_suite.asymmetric.ecc import ECDHParty

            ECDHParty.generate()
            result_out.set("ECC P-256 — paire de clés ECDH générée avec succès.")
            log.log("Clés ECC générées", "OK")

        actions.add_primary("Générer RSA", gen_rsa)
        actions.add_primary("Hybride RSA+AES", hybrid)
        actions.add_secondary("MITM (DH)", mitm)
        actions.add_secondary("ECC", ecc_keys)

    def _page_hashing(self, parent) -> None:
        self._page_header(parent, "Hachage", "MD5 · SHA-256 · SHA-512 · HMAC")
        workflow_hint(parent, "① Texte dans DONNÉE D'ENTRÉE  →  ② Clé HMAC si besoin  →  ③ Calculer hashes")
        params = params_panel(parent)
        hmac_key = CyberEntry(params, placeholder="Clé secrète HMAC (défaut: secret)")
        hmac_key.pack(fill="x", pady=4)
        data_in = InputArea(parent, hint="Texte ou données à hacher", default="Données à hacher", height=80)
        result_out = OutputArea(parent, height=140)
        log = self._page_footer_log(parent)

        def hash_all():
            import hashlib

            from crypto_suite.hashing.md5_hash import md5_digest
            from crypto_suite.hashing.sha256_hash import sha256_digest
            from crypto_suite.hashing.sha512_hash import sha512_digest
            from crypto_suite.hashing.hmac_module import hmac_digest
            from crypto_suite.utils.crypto_utils import avalanche_ratio

            text = data_in.get()
            if not text.strip():
                log.log("Saisissez du texte dans DONNÉE D'ENTRÉE", "WARN")
                data_in.focus()
                return
            data = text.encode()
            h1 = hashlib.sha256(data).digest()
            modified = bytearray(data)
            modified[0] ^= 0x01
            h2 = hashlib.sha256(bytes(modified)).digest()
            k = hmac_key.get().encode() or b"secret"
            result_out.set(
                "\n".join([
                    f"MD5:    {md5_digest(data)}",
                    f"SHA256: {sha256_digest(data)}",
                    f"SHA512: {sha512_digest(data)}",
                    f"Avalanche SHA256: {avalanche_ratio(h1, h2):.2%}",
                    f"HMAC:   {hmac_digest(k, data)}",
                ])
            )
            log.log("Hachage terminé", "OK")

        actions = ActionBar(parent)
        actions.pack(fill="x", pady=10)
        actions.add_primary("▶ Calculer hashes", hash_all)

    def _page_signatures(self, parent) -> None:
        self._page_header(parent, "Signatures numériques", "RSA-PSS · DSA · ECDSA")
        workflow_hint(parent, "① Document dans DONNÉE D'ENTRÉE  →  ② Choisir algorithme  →  ③ Voir signature dans RÉSULTAT")
        data_in = InputArea(parent, hint="Texte ou document à signer", default="Document à signer", height=70)
        result_out = OutputArea(parent, height=160)
        log = self._page_footer_log(parent)

        def sign_verify(algo: str):
            data = data_in.get().encode()
            if not data_in.get().strip():
                log.log("Saisissez le document dans DONNÉE D'ENTRÉE", "WARN")
                return
            try:
                if algo == "RSA-PSS":
                    from crypto_suite.signatures.rsa_signature import RSASignature

                    s = RSASignature.generate(2048)
                    sig = s.sign_pss(data)
                    ok = s.verify_pss(data, sig)
                elif algo == "ECDSA":
                    from crypto_suite.signatures.ecdsa_signature import ECDSASignature

                    s = ECDSASignature()
                    sig = s.sign(data)
                    ok = s.verify(data, sig)
                else:
                    from crypto_suite.signatures.dsa_signature import DSASignature

                    s = DSASignature()
                    sig = s.sign(data)
                    ok = s.verify(data, sig)
                result_out.set(f"{algo}\n\nSignature:\n{sig.hex()}\n\nVérification: {'✓ valide' if ok else '✗ invalide'}")
                log.log(f"Signature {algo}: {'valide' if ok else 'invalide'}", "OK" if ok else "ERROR")
            except Exception as e:
                log.log(str(e), "ERROR")

        actions = ActionBar(parent)
        actions.pack(fill="x", pady=10)
        for a in ["RSA-PSS", "ECDSA", "DSA"]:
            actions.add_secondary(a, lambda x=a: sign_verify(x))

    def _page_attacks(self, parent) -> None:
        self._page_header(parent, "Attaques cryptographiques", "Démonstrations éducatives")
        workflow_hint(parent, "Cliquez une attaque — le rapport s'affiche dans RÉSULTAT")
        result_out = OutputArea(parent, height=280)
        log = self._page_footer_log(parent)

        def _demo_nonce_reuse():
            from crypto_suite.symmetric.aes import AESCipher
            from crypto_suite.utils.crypto_utils import xor_bytes

            key = os.urandom(32)
            nonce = b"\x00" * 8
            p1, p2 = b"Attack at dawn!", b"Defend the fort!"
            c1 = AESCipher(key, "CTR").encrypt(p1)
            c2 = AESCipher(key, "CTR").encrypt(p2)
            return {"xor_ct_eq_xor_pt": xor_bytes(c1[8:], c2[8:]) == xor_bytes(p1, p2)}

        def _demo_crib():
            from crypto_suite.attacks.crib_dragging import crib_drag
            from crypto_suite.classical.otp import OneTimePad

            key = b"KEY" * 8
            c1 = OneTimePad.encrypt(b"Transfer $1000 to Alice", key)
            c2 = OneTimePad.encrypt(b"Transfer $5000 to BobXX", key)
            return crib_drag(OneTimePad.nonce_reuse_leak(c1, c2), "Transfer $")

        attacks = [
            ("Nonce reuse (CTR)", _demo_nonce_reuse),
            ("Crib dragging (OTP)", _demo_crib),
            ("MITM Diffie-Hellman", lambda: __import__(
                "crypto_suite.attacks.mitm_attack", fromlist=["simulate_dh_mitm"]
            ).simulate_dh_mitm()),
            ("OTP réutilisation", lambda: __import__(
                "crypto_suite.classical.otp", fromlist=["OneTimePad"]
            ).OneTimePad.nonce_reuse_leak(
                __import__("crypto_suite.classical.otp", fromlist=["OneTimePad"]).OneTimePad.encrypt(b"A", b"kk"),
                __import__("crypto_suite.classical.otp", fromlist=["OneTimePad"]).OneTimePad.encrypt(b"B", b"kk"),
            ).hex()),
        ]

        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=8)
        for name, fn in attacks:
            def run(f=fn, n=name):
                r = f()
                result_out.set(f"=== {n} ===\n\n{r}")
                log.log(f"Attaque: {n}", "WARN")

            ctk.CTkButton(row, text=name, command=run, width=180).pack(side="left", padx=4, pady=4)

    def _page_benchmarks(self, parent) -> None:
        self._page_header(parent, "Benchmarks", "Performances symétrique / hachage / asymétrique")
        result_out = OutputArea(parent, height=260)
        log = self._page_footer_log(parent)

        def run_bench():
            result_out.set("Benchmark en cours…")
            log.log("Benchmark démarré", "INFO")

            def _worker():
                try:
                    from crypto_suite.benchmarks.benchmark_symmetric import benchmark_aes
                    from crypto_suite.benchmarks.benchmark_hashing import benchmark_hashes
                    from crypto_suite.benchmarks.benchmark_asymmetric import benchmark_asymmetric

                    sym = benchmark_aes(512 * 1024)
                    hsh = benchmark_hashes(2 * 1024 * 1024)
                    asym = benchmark_asymmetric()
                    lines = ["=== SYMÉTRIQUE (Mo/s) ==="]
                    for name, speed in sym.items():
                        lines.append(f"{name}: {speed:.2f} Mo/s")
                    lines.append("\n=== HACHAGE (Mo/s) ===")
                    for name, speed in hsh.items():
                        lines.append(f"{name}: {speed:.2f} Mo/s")
                    lines.append("\n=== ASYMÉTRIQUE ===")
                    for name, ms in asym.items():
                        lines.append(f"{name}: {ms:.1f} ms")

                    self.after(0, lambda: result_out.set("\n".join(lines)))
                    self.after(0, lambda: log.log("Benchmark terminé", "OK"))
                    self.after(0, lambda: self._plot_benchmark(sym))
                except Exception as e:
                    self.after(0, lambda: log.log(str(e), "ERROR"))

            threading.Thread(target=_worker, daemon=True).start()

        actions = ActionBar(parent)
        actions.pack(fill="x", pady=10)
        actions.add_primary("▶ Lancer benchmark", run_bench)

    def _plot_benchmark(self, results: dict) -> None:
        try:
            import matplotlib.pyplot as plt
            names = list(results.keys())
            speeds = list(results.values())
            fig, ax = plt.subplots(figsize=(8, 4), facecolor="#1a2332")
            ax.set_facecolor("#0a0e17")
            bars = ax.bar(names, speeds, color="#00d4aa")
            ax.set_ylabel("Mo/s", color="#e8eef4")
            ax.set_title("Benchmark symétrique", color="#00d4aa")
            ax.tick_params(colors="#8b9cb3")
            for spine in ax.spines.values():
                spine.set_color("#2a3548")
            fig.savefig(Path(_ROOT) / "crypto_suite" / "assets" / "benchmark_chart.png", dpi=100, facecolor="#1a2332")
            plt.close(fig)
        except Exception:
            pass

    def _page_secure(self, parent) -> None:
        from crypto_suite.gui.secure_comms_page import SecureCommsPage

        def relay_log(msg: str, level: str) -> None:
            pass

        SecureCommsPage(parent, log_callback=relay_log)

    def _page_console(self, parent) -> None:
        self._page_header(parent, "Console d'exécution", "Export des résultats de session")
        from crypto_suite.gui.widgets import LogConsole

        console_panel = LabeledPanel(parent, panel_type="log", hint="historique complet")
        console_panel.pack(fill="both", expand=True, pady=8)
        console = CyberTextbox(console_panel.body, height=280, read_only=True)
        console.pack(fill="both", expand=True)
        console.set_text("[INFO] Console prête.\n")

        export_path = CyberEntry(parent, placeholder="Chemin export (optionnel)")
        export_path.pack(fill="x", pady=4)

        def export_results():
            path = export_path.get() or str(Path.home() / "crypto_suite_export.txt")
            export_txt(Path(path), "Crypto Suite Export", console.get_text())
            self._notify("Export", f"Sauvegardé: {path}")

        def export_pdf_report():
            path = Path(export_path.get() or Path.home() / "crypto_suite_rapport_session.pdf")
            export_pdf(
                path,
                "Crypto Suite — Rapport de session",
                [("Logs", console.get_text() or "Aucun log")],
                subtitle="Export automatique GUI",
            )
            self._notify("PDF", f"Rapport: {path}")

        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x")
        CyberButton(row, text="Exporter TXT", command=export_results).pack(side="left", padx=4)
        CyberButton(row, text="Exporter PDF session", command=export_pdf_report).pack(side="left", padx=4)


def run_app() -> None:
    try:
        app = CryptoSuiteApp()
        app.mainloop()
    except Exception as exc:
        print(f"ERREUR au lancement : {exc}", flush=True)
        raise
