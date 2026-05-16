#!/usr/bin/env bash
# Lance Crypto Suite — sur macOS utilise pythonw pour afficher la fenêtre
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [ ! -d ".venv" ]; then
  echo "Création de l'environnement virtuel…"
  python3 -m venv .venv
fi

source .venv/bin/activate
pip install -q -r crypto_suite/requirements.txt 2>/dev/null || true

export PYTHONPATH="${SCRIPT_DIR}:${PYTHONPATH:-}"

# macOS : pythonw affiche la GUI, python seul peut rester invisible
if [[ "$(uname)" == "Darwin" ]] && [[ -x "${VIRTUAL_ENV}/bin/pythonw" ]]; then
  PY="${VIRTUAL_ENV}/bin/pythonw"
  echo "(macOS : lancement via pythonw pour afficher la fenêtre)"
else
  PY="${VIRTUAL_ENV}/bin/python"
fi

echo "============================================"
echo "  Crypto Suite — Lancement"
echo "  Une fenêtre graphique va s'ouvrir."
echo "  Si rien n'apparaît : Cmd+Tab ou icône Python dans le Dock"
echo "============================================"

exec "$PY" crypto_suite/main.py
