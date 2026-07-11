"""
Manette Xbox -> Souris + Clavier
==================================
Stick gauche  -> deplacement du curseur
Stick droit   -> molette (haut/bas) [desactive par defaut, voir config.json]
Boutons       -> clics + touches clavier (voir config.json)

ACTIVER / DESACTIVER FACILEMENT :
- Touche clavier F9  (peu importe la fenetre active)
- OU sur la manette : BACK + START en meme temps

Installation (une seule fois) :
    pip install pygame pynput

Lancement :
    python manette_souris.py
"""

import json
import sys
import threading
import time
from pathlib import Path

try:
    import pygame
except ImportError:
    sys.exit("Le module 'pygame' n'est pas installe. Lancez : pip install pygame")

try:
    from pynput.mouse import Controller as MouseController, Button
    from pynput.keyboard import Controller as KeyboardController, Key, Listener as KeyListener, KeyCode
except ImportError:
    sys.exit("Le module 'pynput' n'est pas installe. Lancez : pip install pynput")


CONFIG_PATH = (Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).parent) / "config.json"

TOUCHES_SPECIALES = {
    "ctrl": Key.ctrl, "alt": Key.alt, "shift": Key.shift, "enter": Key.enter,
    "esc": Key.esc, "space": Key.space, "tab": Key.tab, "backspace": Key.backspace,
    "up": Key.up, "down": Key.down, "left": Key.left, "right": Key.right,
    "delete": Key.delete, "home": Key.home, "end": Key.end,
}

TOUCHES_F = {f"f{i}": getattr(Key, f"f{i}") for i in range(1, 13)}
TOUCHES_SPECIALES.update(TOUCHES_F)

# Boutons standards d'une manette Xbox sous pygame (mapping SDL GameController)
BOUTONS_INDEX = {
    "A": 0, "B": 1, "X": 2, "Y": 3,
    "LB": 4, "RB": 5,
    "BACK": 6, "START": 7,
    "L3": 8, "R3": 9,
}

# Ordre standard SDL2 GameController pour une manette Xbox :
# axe 0 = stick gauche X, axe 1 = stick gauche Y
# axe 2 = stick droit X,  axe 3 = stick droit Y
# axe 4 = gachette gauche (LT), axe 5 = gachette droite (RT)
AXE_LX, AXE_LY = 0, 1
AXE_RX, AXE_RY = 2, 3
AXE_LT, AXE_RT = 4, 5

SEUIL_GACHETTE_APPUI = 0.55
SEUIL_GACHETTE_RELACHE = 0.35  # hysteresis pour eviter que ca "tremble" pres du seuil

TOUCHE_ACTIVATION_DEFAUT = "f9"


def charger_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


class ManetteSouris:
    def __init__(self, config):
        self.config = config
        self.souris = MouseController()
        self.clavier = KeyboardController()

        self.actif = True
        self.touches_maintenues = set()
        self.boutons_manette_bas = set()  # pour detecter la combo BACK+START

        pygame.init()
        pygame.joystick.init()

        if pygame.joystick.get_count() == 0:
            sys.exit("Aucune manette detectee. Branchez/appairez votre manette Xbox et relancez.")

        self.joy = pygame.joystick.Joystick(0)
        self.joy.init()
        print(f"Manette detectee : {self.joy.get_name()}")
        print(f"Axes : {self.joy.get_numaxes()} | Boutons : {self.joy.get_numbuttons()} | Hats : {self.joy.get_numhats()}")

        self.etat_boutons_precedent = {}
        self.etat_gachettes_precedent = {"LT": False, "RT": False}
        self.etat_dpad_precedent = {"DPAD_UP": False, "DPAD_DOWN": False, "DPAD_LEFT": False, "DPAD_RIGHT": False}

        # Ecoute clavier globale pour la touche d'activation (fonctionne meme si le terminal n'est pas au premier plan)
        touche_cfg = str(self.config.get("touche_activation", TOUCHE_ACTIVATION_DEFAUT)).lower()
        self.touche_activation = TOUCHES_SPECIALES.get(touche_cfg)
        if self.touche_activation is None:
            print(f"Touche d'activation '{touche_cfg}' inconnue, utilisation de F9 par defaut.")
            self.touche_activation = Key.f9

        self.listener = KeyListener(on_press=self.on_key_press)
        self.listener.daemon = True
        self.listener.start()

        self.centre_axes = self.calibrer_centre()

        self.afficher_etat()

    def calibrer_centre(self):
        """Mesure la position de repos reelle de chaque axe (certains sticks ne sont pas parfaitement a 0)."""
        print("Calibration du point de repos... ne touche pas la manette pendant 1 seconde.")
        nb_axes = self.joy.get_numaxes()
        sommes = [0.0] * nb_axes
        nb_echantillons = 20
        for _ in range(nb_echantillons):
            pygame.event.pump()
            for i in range(nb_axes):
                sommes[i] += self.joy.get_axis(i)
            time.sleep(0.02)
        centre = [s / nb_echantillons for s in sommes]
        print("Calibration terminee.")
        return centre

    # ---------- Activation / desactivation ----------

    def afficher_etat(self):
        etat = "ACTIF (le curseur repond a la manette)" if self.actif else "EN PAUSE (la manette ne touche plus a la souris/clavier)"
        touche_nom = str(self.config.get("touche_activation", TOUCHE_ACTIVATION_DEFAUT)).upper()
        print(f"\n>>> {etat}")
        print(f"    Pour basculer : touche {touche_nom} au clavier, ou BACK + START sur la manette\n")

    def basculer_actif(self):
        self.actif = not self.actif
        if not self.actif:
            # relacher tout ce qui est enfonce pour ne rien laisser bloque
            for t in list(self.touches_maintenues):
                self.clavier.release(t)
            self.touches_maintenues.clear()
            self.souris.release(Button.left)
            self.souris.release(Button.right)
            self.souris.release(Button.middle)
        self.afficher_etat()

    def on_key_press(self, key):
        if key == self.touche_activation:
            self.basculer_actif()

    # ---------- Actions ----------

    def zone_morte(self, valeur, seuil):
        return 0.0 if abs(valeur) < seuil else valeur

    def executer_action(self, action, appui):
        if action == "none" or not action:
            return
        if action == "mouse_left":
            self.souris.press(Button.left) if appui else self.souris.release(Button.left)
        elif action == "mouse_right":
            self.souris.press(Button.right) if appui else self.souris.release(Button.right)
        elif action == "mouse_middle":
            self.souris.press(Button.middle) if appui else self.souris.release(Button.middle)
        elif action == "scroll_up":
            if appui:
                self.souris.scroll(0, 2)
        elif action == "scroll_down":
            if appui:
                self.souris.scroll(0, -2)
        elif action.startswith("key:"):
            nom = action.split("key:", 1)[1].strip().lower()
            touche = TOUCHES_SPECIALES.get(nom, nom)
            if appui:
                self.clavier.press(touche)
                self.touches_maintenues.add(touche)
            else:
                self.clavier.release(touche)
                self.touches_maintenues.discard(touche)

    # ---------- Lecture manette ----------

    def traiter_combo_pause(self):
        """BACK + START ensemble = pause/activation, verifie meme si actif=False."""
        back = self.joy.get_button(BOUTONS_INDEX["BACK"])
        start = self.joy.get_button(BOUTONS_INDEX["START"])
        combo = bool(back and start)
        etait_bas = "COMBO_PAUSE" in self.boutons_manette_bas
        if combo and not etait_bas:
            self.boutons_manette_bas.add("COMBO_PAUSE")
            self.basculer_actif()
        elif not combo and etait_bas:
            self.boutons_manette_bas.discard("COMBO_PAUSE")

    def traiter_boutons(self):
        cfg_boutons = self.config["boutons"]
        for nom, index in BOUTONS_INDEX.items():
            etat = self.joy.get_button(index)
            precedent = self.etat_boutons_precedent.get(nom, 0)
            if etat != precedent:
                self.executer_action(cfg_boutons.get(nom, "none"), appui=bool(etat))
            self.etat_boutons_precedent[nom] = etat

    def traiter_gachettes(self):
        cfg_boutons = self.config["boutons"]
        nb_axes = self.joy.get_numaxes()

        if nb_axes > AXE_LT:
            valeur = self.lire_gachette_calibree(AXE_LT)
            etat_prec = self.etat_gachettes_precedent["LT"]
            seuil = SEUIL_GACHETTE_RELACHE if etat_prec else SEUIL_GACHETTE_APPUI
            appui = valeur > seuil
            if appui != etat_prec:
                self.executer_action(cfg_boutons.get("LT", "none"), appui=appui)
            self.etat_gachettes_precedent["LT"] = appui

        if nb_axes > AXE_RT:
            valeur = self.lire_gachette_calibree(AXE_RT)
            etat_prec = self.etat_gachettes_precedent["RT"]
            seuil = SEUIL_GACHETTE_RELACHE if etat_prec else SEUIL_GACHETTE_APPUI
            appui = valeur > seuil
            if appui != etat_prec:
                self.executer_action(cfg_boutons.get("RT", "none"), appui=appui)
            self.etat_gachettes_precedent["RT"] = appui

    def traiter_dpad(self):
        cfg_boutons = self.config["boutons"]
        if self.joy.get_numhats() == 0:
            return
        x, y = self.joy.get_hat(0)
        etats = {
            "DPAD_UP": y == 1, "DPAD_DOWN": y == -1,
            "DPAD_LEFT": x == -1, "DPAD_RIGHT": x == 1,
        }
        for nom, etat in etats.items():
            precedent = self.etat_dpad_precedent[nom]
            if etat != precedent:
                self.executer_action(cfg_boutons.get(nom, "none"), appui=etat)
            self.etat_dpad_precedent[nom] = etat

    def lire_axe_calibre(self, index):
        """Retourne la valeur de l'axe corrigee du point de repos mesure a la calibration, bornee a [-1, 1]."""
        brut = self.joy.get_axis(index)
        centre = self.centre_axes[index] if index < len(self.centre_axes) else 0.0
        valeur = brut - centre
        return max(-1.0, min(1.0, valeur))

    def lire_gachette_calibree(self, index):
        """Retourne 0.0 au repos et 1.0 gachette a fond, quel que soit le point de repos reel
        mesure a la calibration. Avant : le code supposait que le repos est toujours a -1.0 sur
        cet axe. Sur certaines manettes le repos reel est different (ex: 0.0), ce qui faisait que
        la gachette etait percue comme appuyee en permanence meme relachee, et declenchait donc
        son action (scroll, etc.) sans qu'on la touche."""
        if index >= len(self.centre_axes):
            return 0.0
        brut = self.joy.get_axis(index)
        centre = self.centre_axes[index]
        # etendue = distance entre le repos mesure et l'extremite "appui" (soit +1, soit -1)
        etendue = (1.0 - centre) if centre <= 0 else (-1.0 - centre)
        if etendue == 0:
            return 0.0
        valeur = (brut - centre) / etendue
        return max(0.0, min(1.0, valeur))

    def traiter_sticks(self):
        deadzone = self.config.get("zone_morte", 0.22)
        sens_souris = self.config.get("sensibilite_souris", 25)
        sens_molette = self.config.get("sensibilite_molette", 3)
        molette_active = self.config.get("molette_stick_active", False)

        stick_dep = self.config.get("stick_deplacement", "left")
        stick_mol = self.config.get("stick_molette", "right")

        axe_x, axe_y = (AXE_LX, AXE_LY) if stick_dep == "left" else (AXE_RX, AXE_RY)
        mx = self.zone_morte(self.lire_axe_calibre(axe_x), deadzone)
        my = self.zone_morte(self.lire_axe_calibre(axe_y), deadzone)
        if mx != 0 or my != 0:
            # courbe cubique : tres precis pres du centre, vitesse max seulement stick pousse a fond
            mx_c = mx ** 3
            my_c = my ** 3
            self.souris.move(round(mx_c * sens_souris), round(my_c * sens_souris))

        if not molette_active:
            return  # defilement au stick desactive : utilise LB/RB (configure dans "boutons") a la place

        axe_mx, axe_my = (AXE_RX, AXE_RY) if stick_mol == "right" else (AXE_LX, AXE_LY)
        sx = self.zone_morte(self.lire_axe_calibre(axe_mx), deadzone)
        sy = self.zone_morte(self.lire_axe_calibre(axe_my), deadzone)
        if sx != 0 or sy != 0:
            self.souris.scroll(sx * sens_molette / 5, -sy * sens_molette / 5)

    def boucle(self):
        print("CTRL+C dans ce terminal pour quitter completement le programme.")
        try:
            while True:
                pygame.event.pump()
                self.traiter_combo_pause()
                if self.actif:
                    self.traiter_sticks()
                    self.traiter_boutons()
                    self.traiter_gachettes()
                    self.traiter_dpad()
                time.sleep(0.008)  # ~120 Hz
        except KeyboardInterrupt:
            print("\nArret.")
        finally:
            for t in list(self.touches_maintenues):
                self.clavier.release(t)
            self.listener.stop()
            pygame.quit()


if __name__ == "__main__":
    config = charger_config()
    app = ManetteSouris(config)
    app.boucle()
