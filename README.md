# meteo-lille

## NetworkHub (oriente reseau)

Ce depot contient maintenant un petit logiciel `network_hub.py` pour centraliser des outils reseau (PowerShell, PuTTY, Nmap, Wireshark, etc.) depuis une interface CLI unique.

### Fonctionnalites

- Chargement dynamique d'outils depuis un fichier JSON (`network_tools.json`).
- Listing des outils disponibles.
- Lancement d'un outil avec ses arguments complementaires.
- Initialisation d'un fichier de configuration exemple.
- Validation de configuration avec messages d'erreur explicites.

### Demarrage rapide

1. Creer une configuration initiale :

```bash
python3 network_hub.py --init-config
```

2. Modifier `network_tools.json` selon votre environnement.

3. Lister les outils :

```bash
python3 network_hub.py --list
```

4. Lancer un outil :

```bash
python3 network_hub.py putty-lab
```

5. Passer des arguments supplementaires a l'outil cible :

```bash
python3 network_hub.py nmap-fast -- --top-ports 100
```

### Exemple de configuration

Un exemple est fourni dans `network_tools.example.json`.
Chaque entree doit contenir :

- `name` : nom logique de l'outil
- `command` : commande de base a executer
- `description` : description affichable (optionnelle)

