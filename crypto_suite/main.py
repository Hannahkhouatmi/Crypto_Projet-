#!/usr/bin/env python3
"""
Crypto Suite — Point d'entrée principal.

Lance l'interface graphique de la suite cryptographique éducative.

Usage:
    python main.py
    python -m crypto_suite.main
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Ajouter la racine projet au PYTHONPATH
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))


def _relaunch_with_pythonw_on_macos() -> None:
    """
    Sur macOS, les apps Tk/CustomTkinter doivent utiliser pythonw
    pour afficher la fenêtre (python seul = processus sans interface visible).
    """
    if sys.platform != "darwin":
        return
    exe_name = Path(sys.executable).name
    if exe_name.startswith("pythonw"):
        return
    pythonw = Path(sys.executable).with_name("pythonw")
    if pythonw.is_file():
        print(f"Relance avec {pythonw} (affichage GUI macOS)…", flush=True)
        os.execv(str(pythonw), [str(pythonw), *sys.argv])


def main() -> int:
    """Démarre l'application GUI."""
    _relaunch_with_pythonw_on_macos()

    print("Crypto Suite — démarrage de l'interface graphique…", flush=True)
    print("(Une fenêtre doit apparaître — vérifiez le Dock ou Cmd+Tab.)", flush=True)

    from crypto_suite.utils.logging_config import setup_logging

    setup_logging()
    from crypto_suite.gui.dashboard import run_app

    run_app()
    print("Crypto Suite — fermée.", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
