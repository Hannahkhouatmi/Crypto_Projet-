#!/usr/bin/env python3
"""
Génère le rapport PDF détaillé du projet Crypto Suite.

Usage:
    python crypto_suite/docs/generate_rapport_pdf.py
"""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def build_pdf(output_path: Path) -> Path:
    """Construit le rapport PDF complet."""
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "Title",
        parent=styles["Heading1"],
        fontSize=24,
        textColor=colors.HexColor("#007a62"),
        alignment=TA_CENTER,
        spaceAfter=20,
    )
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=16, spaceBefore=16, spaceAfter=8)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=13, spaceBefore=12, spaceAfter=6)
    body = ParagraphStyle("Body", parent=styles["Normal"], fontSize=10, leading=14, alignment=TA_JUSTIFY)

    story = []

    story.append(Paragraph("CRYPTO SUITE", title_style))
    story.append(
        Paragraph(
            f"Rapport technique détaillé<br/>Version 1.0 — {datetime.now():%d/%m/%Y}",
            ParagraphStyle("Sub", parent=body, alignment=TA_CENTER, textColor=colors.grey),
        )
    )
    story.append(Spacer(1, 1 * cm))

    sections = [
        (
            "1. Introduction",
            """
            Crypto Suite est une application desktop de cryptographie développée en Python 3.10+.
            Elle constitue un laboratoire complet pour l'apprentissage et la démonstration des
            algorithmes cryptographiques classiques et modernes, des attaques associées, et des
            bonnes pratiques de sécurité.
            <br/><br/>
            <b>Public cible :</b> étudiants en cybersécurité, ingénieurs, auditeurs et formateurs.
            """,
        ),
        (
            "2. Architecture logicielle",
            """
            Le projet suit une architecture modulaire en couches :
            <br/>• <b>Couche présentation (gui/)</b> : CustomTkinter, thème dark cyber, navigation par sidebar.
            <br/>• <b>Couche métier</b> : packages classical, symmetric, asymmetric, hashing, signatures.
            <br/>• <b>Couche sécurité offensive</b> : attacks/ (brute force, Kasiski, MITM, nonce reuse).
            <br/>• <b>Couche performance</b> : benchmarks/ avec métriques Mo/s.
            <br/>• <b>Couche réseau</b> : secure_app/ (TCP/UDP chiffré, vote, Bluetooth simulé).
            <br/><br/>
            La séparation GUI / logique permet les tests unitaires et l'extension sans modifier l'interface.
            """,
        ),
        (
            "3. Cryptographie classique",
            """
            <b>César</b> : chiffrement par décalage mod 26, brute force sur 26 clés avec indice de coïncidence.
            <br/><b>Vigenère</b> : polyalphabétique, analyse fréquentielle chi², attaque Kasiski.
            <br/><b>Hill</b> : matrices 2×2 et 3×3, inversion mod 26 via SymPy.
            <br/><b>OTP</b> : XOR avec clé aléatoire ; démonstration vulnérabilité réutilisation de clé.
            """,
        ),
        (
            "4. Cryptographie symétrique",
            """
            Algorithmes : RC4, DES, Triple-DES, AES-128/192/256, Rijndael, Twofish, Serpent, RC6, MARS.
            <br/>Modes : ECB, CBC, CTR avec IV/nonce aléatoire (os.urandom).
            <br/>Padding PKCS#7 pour les modes par blocs.
            <br/><br/>
            <b>Démonstrations intégrées :</b>
            <br/>• Faiblesse ECB (blocs identiques → fuite de motifs).
            <br/>• Effet avalanche (mesure du taux de bits modifiés).
            <br/>• Attaque nonce reuse en CTR.
            """,
        ),
        (
            "5. Cryptographie asymétrique",
            """
            <b>RSA 2048</b> : OAEP, export PEM, chiffrement hybride RSA+AES-256-CBC.
            <br/><b>Diffie-Hellman</b> : paramètres 2048 bits, échange de clés.
            <br/><b>ECC/ECDH</b> : courbe SECP256R1, dérivation HKDF-SHA256.
            <br/><b>ElGamal</b> : chiffrement sur entiers (démo).
            <br/><br/>
            <b>MITM</b> : simulation sur DH sans authentification des clés publiques.
            """,
        ),
        (
            "6. Hachage et signatures",
            """
            Hachage : MD5 (legacy), SHA-256, SHA-512, HMAC-SHA256.
            Fonctions : hash fichier, vérification intégrité, effet avalanche.
            <br/><br/>
            Signatures : RSA-PSS, RSA PKCS#1 v1.5, DSA, ECDSA, ElGamal (structure DSA).
            Non-répudiation démontrée par vérification de signature sur message.
            """,
        ),
        (
            "7. Attaques cryptographiques",
            """
            | Attaque | Cible | Objectif pédagogique |
            | Brute force | César / PIN | Complexité exponentielle |
            | Fréquence / Kasiski | Vigenère | Cassage clé polyalphabétique |
            | MITM | Diffie-Hellman | Importance authentification |
            | Nonce reuse | AES-CTR | XOR des plaintexts |
            | Crib dragging | OTP réutilisé | Known-plaintext |
            """,
        ),
        (
            "8. Applications sécurisées",
            """
            <b>Chat TCP</b> : échange clé publique RSA, messages hybrides RSA+AES, threading.
            <br/><b>Chat UDP</b> : AES-256-CBC, clé pré-partagée.
            <br/><b>Bluetooth</b> : simulation ECDH sur socket local.
            <br/><b>Vote électronique</b> : tokens uniques, bulletins hashés, QR codes, journal d'audit.
            """,
        ),
        (
            "9. Benchmarks et visualisations",
            """
            Mesures : temps chiffrement/déchiffrement, débit Mo/s, latence asymétrique.
            Export graphique Matplotlib (benchmark_chart.png).
            Interface GUI avec console de logs et export TXT/PDF session.
            """,
        ),
        (
            "10. Bonnes pratiques et conformité",
            """
            • PEP8, typing, logging centralisé.
            • Gestion d'erreurs avec messages explicites.
            • Pas de stockage de clés en clair sur disque par défaut.
            • Documentation README, UML (Mermaid), ce rapport PDF.
            <br/><br/>
            <b>Avertissement légal :</b> les modules d'attaque sont strictement éducatifs.
            Ne pas utiliser sur des systèmes tiers sans autorisation.
            """,
        ),
        (
            "11. Guide d'installation",
            """
            <pre>
git clone &lt;repo&gt;
cd crypto_suite
python3 -m venv .venv
source .venv/bin/activate
pip install -r crypto_suite/requirements.txt
python crypto_suite/main.py
            </pre>
            Ou : <pre>chmod +x run_crypto_suite.sh && ./run_crypto_suite.sh</pre>
            """,
        ),
        (
            "12. Conclusion",
            """
            Crypto Suite fournit une plateforme complète pour explorer la cryptographie
            théorique et appliquée. L'architecture modulaire, l'interface professionnelle
            et les démonstrations d'attaques en font un outil adapté à la formation
            universitaire et au portfolio professionnel en cybersécurité.
            """,
        ),
    ]

    for title, content in sections:
        story.append(Paragraph(title, h1))
        story.append(Paragraph(content.replace("\n", "<br/>"), body))
        story.append(Spacer(1, 0.3 * cm))

    story.append(PageBreak())
    story.append(Paragraph("Annexe A — Inventaire des modules", h1))

    modules_data = [
        ["Package", "Fichiers", "Rôle"],
        ["classical/", "caesar, vigenere, hill, otp", "Chiffrements historiques"],
        ["symmetric/", "aes, des, rc4, twofish…", "Chiffrements par blocs/flux"],
        ["asymmetric/", "rsa, diffie_hellman, ecc", "Clés publiques"],
        ["hashing/", "md5, sha256, sha512, hmac", "Intégrité"],
        ["signatures/", "rsa, dsa, ecdsa", "Authentification"],
        ["attacks/", "6 modules", "Sécurité offensive"],
        ["benchmarks/", "3 modules", "Performance"],
        ["secure_app/", "4 modules", "Réseau & vote"],
        ["gui/", "dashboard, sidebar, themes", "Interface utilisateur"],
    ]
    t = Table(modules_data, colWidths=[3 * cm, 5 * cm, 7 * cm])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#00d4aa")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f0f4f8")]),
            ]
        )
    )
    story.append(t)
    story.append(Spacer(1, 1 * cm))
    story.append(
        Paragraph(
            "© Crypto Suite — Document généré automatiquement. Usage éducatif.",
            ParagraphStyle("Footer", parent=body, fontSize=8, textColor=colors.grey, alignment=TA_CENTER),
        )
    )

    doc.build(story)
    return output_path


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "Rapport_Crypto_Suite_Detaille.pdf"
    path = build_pdf(out)
    print(f"Rapport PDF généré : {path}")
