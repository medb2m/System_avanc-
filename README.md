# Système Avancé - Comparaison Mono-thread vs Multi-thread

Projet interactif comparant les performances entre exécution séquentielle et parallèle pour des calculs scientifiques intensifs.

## Structure du projet

```
systemeavance/
├── python/              # Code Python pour calculs et visualisation
│   ├── calculator.py   # Calculs mono/multi-processus (Python)
│   ├── terminal.py     # Terminal interactif Python
│   ├── terminal_c.py   # Terminal interactif pour calculs C
│   ├── graphs.py       # Génération de graphes matplotlib
│   └── utils.py        # Utilitaires
├── c/                  # Calculs en C avec pthread
│   ├── calculator_mono.c  # Calcul mono-thread C
│   ├── calculator_multi.c # Calcul multi-thread C (pthread)
│   └── Makefile        # Compilation des calculatrices C
├── web/                # Serveur web et interface
│   ├── server.c        # Serveur HTTP en C
│   ├── index.html      # Interface web principale
│   └── static/         # CSS, JS, images
├── results/            # Résultats et graphes générés
└── Makefile           # Compilation du serveur C
```

## Installation

### Prérequis système

Sur Debian/Ubuntu, installez d'abord:
```bash
sudo apt install python3-venv python3-full build-essential
```

### Installation automatique (recommandé)
```bash
chmod +x setup.sh
./setup.sh
```

Ce script va :
- Vérifier les prérequis
- Créer un environnement virtuel Python
- Installer toutes les dépendances
- Compiler le serveur web

### Installation manuelle

Voir [INSTALL.md](INSTALL.md) pour les instructions détaillées.

**Résumé rapide:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
make
```

## Utilisation

### Terminal interactif Python
```bash
./run_terminal.sh
# ou
python python/terminal.py
```

### Terminal interactif C (pthread)
```bash
./run_terminal_c.sh
# ou
cd c && make && cd ..
python python/terminal_c.py
```

### Serveur web
```bash
./start_server.sh
# Puis ouvrir http://localhost:4321
```

## Fonctionnalités

- ✅ Terminal interactif avec progress bars et historique en temps réel
- ✅ Multiplication de matrices mono-thread vs multi-thread
- ✅ Monitoring des performances (CPU, mémoire) pendant l'exécution
- ✅ Génération automatique de 5 types de graphes (matplotlib)
- ✅ Serveur web multi-thread en C pour visualisation
- ✅ Interface web moderne avec sélection d'exécutions et graphes
- ✅ Sauvegarde automatique des résultats et historique
- 🔄 Simulation Monte Carlo (à venir)

## Quick Start

1. **Installer les dépendances:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Compiler le serveur:**
   ```bash
   make
   ```

3. **Lancer un calcul:**
   ```bash
   python3 python/terminal.py
   ```

4. **Visualiser les graphes:**
   ```bash
   ./run_server.sh
   # Puis ouvrir http://localhost:4321
   ```

Voir [USAGE.md](USAGE.md) pour plus de détails.
