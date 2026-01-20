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

### 🚀 Installation en une commande (recommandé)

**Installez tout automatiquement :**

```bash
./install.sh
```

Ce script va **tout installer automatiquement** :
- ✅ Vérifier et installer les dépendances système (gcc, make, python3, etc.)
- ✅ Créer l'environnement virtuel Python
- ✅ Installer toutes les dépendances Python
- ✅ Compiler tous les programmes C (serveur web + calculatrices)
- ✅ Configurer la structure du projet
- ✅ Vérifier que tout fonctionne

Pas besoin d'installer quoi que ce soit manuellement ! Le script s'occupe de tout.

### Alternative : Installation rapide

Si vous avez déjà les dépendances système :

```bash
chmod +x setup.sh
./setup.sh
```

### Installation manuelle

Voir [INSTALL.md](INSTALL.md) pour les instructions détaillées.

**Résumé rapide:**
```bash
# Installer les dépendances système
sudo apt install python3-venv python3-full build-essential

# Configurer Python
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Compiler les programmes C
make
cd c && make && cd ..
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

## 📚 Documentation

- **[INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md)** - Guide complet d'installation (toutes les méthodes)
- **[INSTALLATION_SUMMARY.md](INSTALLATION_SUMMARY.md)** - Résumé des scripts d'installation
- **[QUICKSTART.md](QUICKSTART.md)** - Démarrage rapide
- **[USAGE.md](USAGE.md)** - Guide d'utilisation détaillé
- **[INSTALL.md](INSTALL.md)** - Instructions d'installation détaillées
- **[SERVER.md](SERVER.md)** - Documentation du serveur web
- **[C_README.md](C_README.md)** - Documentation des programmes C
