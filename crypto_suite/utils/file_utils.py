"""Utilitaires de lecture/écriture de fichiers."""

from __future__ import annotations

from pathlib import Path
from typing import Union

PathLike = Union[str, Path]


def read_bytes(path: PathLike) -> bytes:
    """Lit un fichier en mode binaire."""
    return Path(path).read_bytes()


def write_bytes(path: PathLike, data: bytes) -> None:
    """Écrit des données binaires dans un fichier."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)


def read_text(path: PathLike, encoding: str = "utf-8") -> str:
    """Lit un fichier texte."""
    return Path(path).read_text(encoding=encoding)


def write_text(path: PathLike, content: str, encoding: str = "utf-8") -> None:
    """Écrit du texte dans un fichier."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding=encoding)
