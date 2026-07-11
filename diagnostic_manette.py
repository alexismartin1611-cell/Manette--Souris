"""
Diagnostic manette : affiche en direct la valeur de chaque axe/bouton.
Lance ce script, bouge chaque stick et appuie sur chaque gachette une par une,
regarde quel numero d'axe bouge et note les valeurs min/max. Ensuite CTRL+C
et donne-moi ce que tu as observe pour que je calibre precisement.

Lancement :
    python diagnostic_manette.py
"""
import sys
import time

try:
    import pygame
except ImportError:
    sys.exit("Le module 'pygame' n'est pas installe. Lancez : pip install pygame")

pygame.init()
pygame.joystick.init()

if pygame.joystick.get_count() == 0:
    sys.exit("Aucune manette detectee.")

joy = pygame.joystick.Joystick(0)
joy.init()

print(f"Manette : {joy.get_name()}")
print(f"Nombre d'axes : {joy.get_numaxes()}")
print(f"Nombre de boutons : {joy.get_numbuttons()}")
print(f"Nombre de croix directionnelles (hats) : {joy.get_numhats()}")
print("\nBouge les DEUX sticks a fond dans toutes les directions,")
print("appuie a fond sur LT et RT, et appuie sur chaque bouton.")
print("Observe quel index change. CTRL+C pour arreter.\n")

try:
    while True:
        pygame.event.pump()
        axes = [round(joy.get_axis(i), 2) for i in range(joy.get_numaxes())]
        boutons = [i for i in range(joy.get_numbuttons()) if joy.get_button(i)]
        hats = [joy.get_hat(i) for i in range(joy.get_numhats())]

        ligne = "AXES: " + " | ".join(f"[{i}]={v:+.2f}" for i, v in enumerate(axes))
        if boutons:
            ligne += "   BOUTONS APPUYES: " + str(boutons)
        if hats and hats[0] != (0, 0):
            ligne += "   HAT: " + str(hats[0])

        print(ligne + " " * 10, end="\r")
        time.sleep(0.05)
except KeyboardInterrupt:
    print("\n\nArret du diagnostic.")
finally:
    pygame.quit()
