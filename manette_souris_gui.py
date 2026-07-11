"""
Interface graphique pour Manette -> Souris.
Ouvre une fenetre avec un bouton pour activer/desactiver la manette,
sans avoir besoin d'un terminal.
"""
import sys
import threading
import tkinter as tk
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manette_souris import ManetteSouris, charger_config


class App:
    def __init__(self, root):
        self.root = root
        root.title("Manette -> Souris")
        root.geometry("360x220")
        root.resizable(False, False)

        self.label_etat = tk.Label(root, text="Demarrage...", font=("Segoe UI", 14, "bold"))
        self.label_etat.pack(pady=(26, 8))

        self.label_info = tk.Label(root, text="", font=("Segoe UI", 9), fg="#555", wraplength=320, justify="center")
        self.label_info.pack(pady=(0, 18))

        self.bouton = tk.Button(root, text="Activer / Desactiver", font=("Segoe UI", 11),
                                 command=self.toggle, width=24, height=2, state="disabled")
        self.bouton.pack()

        self.label_touche = tk.Label(root, text="Raccourci clavier : F9  |  Manette : BACK + START",
                                      font=("Segoe UI", 8), fg="#888")
        self.label_touche.pack(pady=(14, 0))

        self.manette = None
        root.protocol("WM_DELETE_WINDOW", self.quitter)
        threading.Thread(target=self.demarrer_manette, daemon=True).start()

    def demarrer_manette(self):
        try:
            config = charger_config()
            self.manette = ManetteSouris(config)
        except SystemExit as e:
            self.root.after(0, lambda: self.afficher_erreur(str(e)))
            return
        except Exception as e:
            self.root.after(0, lambda: self.afficher_erreur(str(e)))
            return
        self.root.after(0, self.activer_bouton)
        self.manette.boucle()

    def afficher_erreur(self, msg):
        self.label_etat.config(text="Erreur", fg="#c00000")
        self.label_info.config(text=msg)

    def activer_bouton(self):
        self.bouton.config(state="normal")
        self.rafraichir_etat()

    def toggle(self):
        if self.manette:
            self.manette.basculer_actif()
            self.rafraichir_etat()

    def rafraichir_etat(self):
        if not self.manette:
            return
        if self.manette.actif:
            self.label_etat.config(text="ACTIF", fg="#1a7d1a")
            self.label_info.config(text="La manette controle la souris et le clavier.")
        else:
            self.label_etat.config(text="EN PAUSE", fg="#b35b00")
            self.label_info.config(text="La manette est libre, tu peux jouer normalement.")

    def quitter(self):
        # Force la desactivation pour relacher proprement boutons/touches avant de fermer
        if self.manette and self.manette.actif:
            self.manette.basculer_actif()
        self.root.destroy()


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
