# Manette Souris

Transforme une manette Xbox en souris et clavier virtuel sous Windows.

Le stick gauche déplace le curseur, le stick droit fait défiler les pages (haut/bas et gauche/droite), et chaque bouton est réassignable (clic gauche/droit, touches clavier, etc.) via un simple fichier de configuration.

## Fonctionnalités

- **Stick gauche** → déplacement du curseur (courbe de précision, sensibilité réglable)
- **Stick droit** → molette de défilement, vertical **et** horizontal
- **Boutons** (A, B, X, Y, LB, RB, LT, RT, D-Pad...) → entièrement réassignables : clic souris, touche clavier, ou désactivé
- **Calibration automatique** au démarrage (sticks et gâchettes), pour s'adapter aux manettes qui n'ont pas un point de repos parfait
- **Activation / désactivation à la volée** : touche `F9` au clavier, ou `BACK + START` sur la manette — pratique pour rejouer normalement sans fermer le programme
- **Interface graphique** simple (fenêtre avec bouton Activer/Désactiver), pas besoin de terminal
- Script de diagnostic inclus pour identifier les axes/boutons de ta manette si besoin

## Installation

### Option A — Exécutable Windows (le plus simple)

1. Télécharge la dernière release (`.zip`)
2. Décompresse-la où tu veux
3. Double-clique sur `ManetteSouris.exe`

Aucune installation de Python requise.

### Option B — Depuis les sources (Python)

Prérequis : [Python 3.10+](https://www.python.org/downloads/)

```bash
pip install pygame pynput
python files/manette_souris_gui.py
```

Ou en ligne de commande (sans interface graphique) :

```bash
python files/manette_souris.py
```

## Configuration

Toute la configuration se fait dans `files/config.json` :

```json
{
  "touche_activation": "f9",
  "molette_stick_active": true,
  "stick_deplacement": "left",
  "stick_molette": "right",
  "sensibilite_souris": 25,
  "sensibilite_molette": 4,
  "zone_morte": 0.22,
  "boutons": {
    "A": "mouse_left",
    "B": "mouse_right",
    "LB": "scroll_up",
    "RB": "scroll_down",
    "LT": "none",
    "RT": "none"
  }
}
```

Actions disponibles pour chaque bouton : `mouse_left`, `mouse_right`, `mouse_middle`, `scroll_up`, `scroll_down`, `key:<nom_touche>` (ex : `key:space`, `key:enter`, `key:f1`), ou `none` pour désactiver.

## Dépannage

Si les axes ou boutons de ta manette ne correspondent pas à ce qui est attendu, lance :

```bash
python files/diagnostic_manette.py
```

Ça affiche en direct les valeurs brutes de chaque axe/bouton pour t'aider à ajuster `config.json`.

## Licence

Projet communautaire, libre d'utilisation et de modification.
