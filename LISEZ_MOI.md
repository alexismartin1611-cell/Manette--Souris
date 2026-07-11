# Manette Xbox -> Souris

Transforme ta manette Xbox en souris + clavier virtuel.

## Utilisation

1. Branche ou appaire ta manette Xbox
2. Ouvre un terminal dans ce dossier (`files`) et lance :
   ```
   python manette_souris.py
   ```
3. Le stick gauche deplace le curseur, le stick droit fait defiler (molette)

## Activer / Desactiver facilement

C'est le nouveau point important : tu n'as PAS besoin de fermer le programme pour reprendre le controle normal de ta manette (par exemple pour jouer a un jeu).

- **Au clavier** : appuie sur **F9** (n'importe ou, meme si le terminal n'est pas la fenetre active) -> bascule ACTIF / EN PAUSE
- **Sur la manette** : appuie en meme temps sur **BACK + START** -> bascule ACTIF / EN PAUSE

Le terminal affiche a chaque fois l'etat actuel :
```
>>> ACTIF (le curseur repond a la manette)
>>> EN PAUSE (la manette ne touche plus a la souris/clavier)
```

Quand c'est "EN PAUSE", le script continue de tourner en arriere-plan (donc F9 et BACK+START continuent de fonctionner pour reactiver), mais plus aucune action souris/clavier n'est envoyee.

Pour quitter completement le programme : CTRL+C dans le terminal.

## Ce qui a ete corrige

Le comportement "n'importe quoi" venait d'un mauvais ordre des axes du stick droit et des gachettes (LT/RT) : la manette envoie ses axes dans l'ordre standard `stick gauche X/Y, stick droit X/Y, gachette gauche, gachette droite`, alors que la premiere version supposait un ordre different. C'est corrige. Les gachettes ont aussi un petit systeme anti-tremblement (hysteresis) pour eviter les clics parasites pres du seuil de detection.

## Reglages par defaut

| Manette              | Action                     |
|-----------------------|----------------------------|
| Stick gauche           | Deplacer le curseur         |
| Stick droit            | Molette (haut/bas)          |
| A                      | Clic gauche                  |
| B                      | Clic droit                    |
| X                      | Clic molette (bouton central) |
| Y                      | Touche E                       |
| LB                     | Molette vers le haut           |
| RB                     | Molette vers le bas            |
| LT / RT                | Desactivees par defaut (mets une action dans config.json si tu veux) |
| BACK + START (ensemble)| Active / Met en pause le programme |
| Croix directionnelle    | Fleches directionnelles         |

## Personnaliser les touches

Ouvre `config.json` avec le bloc-notes. Chaque bouton peut recevoir une action :

- `mouse_left`, `mouse_right`, `mouse_middle` -> clics souris
- `scroll_up`, `scroll_down` -> molette
- `key:e`, `key:a`, `key:enter`, `key:space`, `key:ctrl`, `key:esc`, `key:f1` a `key:f12`, etc. -> n'importe quelle touche clavier
- `none` -> bouton desactive

Reglages en haut du fichier :
- `touche_activation` : la touche clavier pour basculer ACTIF/PAUSE (par defaut `f9`)
- `sensibilite_souris` : vitesse du curseur (plus haut = plus rapide)
- `sensibilite_molette` : vitesse de defilement
- `zone_morte` : sensibilite au repos du stick (evite les derives, entre 0.10 et 0.25)
- `stick_deplacement` / `stick_molette` : inverser quel stick fait quoi ("left" ou "right")

Sauvegarde le fichier puis relance `python manette_souris.py` pour appliquer les changements.

## Remarque

BACK et START sont mis a "none" individuellement dans la config car ils servent maintenant a la combo pause. Si tu veux leur donner une autre action quand ils sont presses seuls, dis-le moi, je peux separer la logique.
