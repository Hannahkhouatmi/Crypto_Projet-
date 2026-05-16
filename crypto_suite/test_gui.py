#!/usr/bin/env python3
"""Test minimal : vérifie que CustomTkinter affiche une fenêtre sur votre Mac."""

import sys

try:
    import customtkinter as ctk
except ImportError:
    print("ERREUR: pip install customtkinter")
    sys.exit(1)

app = ctk.CTk()
app.title("Test GUI — si vous voyez ceci, Tk fonctionne")
app.geometry("500x300")
ctk.CTkLabel(
    app,
    text="✓ La fenêtre graphique fonctionne.\nFermez pour quitter.",
    font=ctk.CTkFont(size=16),
).pack(expand=True)
app.lift()
app.attributes("-topmost", True)
app.after(500, lambda: app.attributes("-topmost", False))
print("Fenêtre de test ouverte — fermez-la pour continuer.", flush=True)
app.mainloop()
print("Test terminé.", flush=True)
