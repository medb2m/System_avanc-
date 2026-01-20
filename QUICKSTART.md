# Démarrage rapide

## 📦 Pas encore installé ?

Si vous n'avez pas encore installé le projet, utilisez la commande magique :

```bash
./install.sh
```

Ce script installe **TOUT** automatiquement (dépendances système, Python, compilation C).

## ✅ Installation terminée !

Votre environnement est maintenant configuré. Voici comment utiliser le projet :

## Utilisation

### 1. Terminal interactif

Lancez le terminal pour effectuer des calculs :

```bash
./run_terminal.sh
```

Ou manuellement :
```bash
source venv/bin/activate
python3 python/terminal.py
```

Dans le terminal :
- Choisissez l'option **1** pour lancer un calcul
- Entrez la taille de la matrice (ex: 1000)
- Entrez le nombre de threads (ex: 4)
- Observez les progress bars et l'historique en temps réel !

### 2. Visualiser les graphes

Dans un **nouveau terminal**, lancez le serveur web :

```bash
./run_server.sh
```

Puis ouvrez votre navigateur sur : **http://localhost:4321**

Vous pourrez :
- Voir la liste de toutes vos exécutions
- Sélectionner une exécution
- Choisir un type de graphe à afficher
- Voir les statistiques détaillées

### 3. Test rapide

Pour tester rapidement avec une petite matrice :

```bash
source venv/bin/activate
python3 test_quick.py
```

## Structure des fichiers

- `python/` - Code Python (calculs, terminal, graphes)
- `web/` - Serveur web et interface
- `results/` - Résultats et graphes générés
- `venv/` - Environnement virtuel Python (ne pas modifier)

## Commandes utiles

```bash
# Activer l'environnement virtuel
source venv/bin/activate

# Lancer le terminal
./run_terminal.sh

# Lancer le serveur web
./run_server.sh

# Test rapide
python3 test_quick.py

# Nettoyer les résultats
rm -rf results/*

# Recompiler le serveur
make clean && make
```

## Besoin d'aide ?

- Voir [README.md](README.md) pour la documentation complète
- Voir [USAGE.md](USAGE.md) pour le guide d'utilisation détaillé
- Voir [INSTALL.md](INSTALL.md) pour les problèmes d'installation
