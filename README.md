# Système Avancé - Comparaison Mono-thread vs Multi-thread

Projet de comparaison de performances entre calculs séquentiels et parallèles en Python et C.

## 🎯 Objectif

Démontrer les avantages du parallélisme (multi-threading et multi-processing) pour les calculs CPU-intensifs et mesurer le speedup obtenu.

## 🚀 Installation rapide

```bash
# Installer les dépendances Python
./install.sh

# Compiler les programmes C
cd c && make && cd ..

# Lancer le terminal unifié
./run.sh
```

## 📋 Fonctionnalités

### Terminal Interactif Unifié
- **Choix du langage** : Python ou C
- **Tâches disponibles** :
  - Multiplication de matrices (O(n³))
  - Simulation Monte Carlo - Calcul de Pi (O(n))
  - Calculs statistiques (O(n))
  - Traitement de fichiers (O(n×m))

### Modes de parallélisme
- **MONO** : Calcul séquentiel (baseline)
- **MULTI** : Multi-threading (C) ou Multi-processing (Python)
- **HYBRID** : Combinaison processus × threads

### Visualisation en temps réel
- Utilisation CPU par cœur
- Répartition du travail entre threads
- Progression en temps réel
- Graphiques de performance

## 📊 Benchmark Optimizer

Script automatique pour trouver la configuration optimale :

```bash
# Benchmark Python
./run_benchmark.sh --matrix-size 1500 --language python

# Benchmark C
./run_benchmark.sh --matrix-size 1500 --language c
```

Le script teste toutes les configurations possibles et identifie celle avec le meilleur speedup.

## 🛠️ Utilisation

### Méthode 1 : Terminal unifié (recommandé)
```bash
./run.sh
```

### Méthode 2 : Terminaux séparés
```bash
# Terminal Python
./run_terminal.sh

# Terminal C
./run_terminal_c.sh
```

### Méthode 3 : Benchmark automatique
```bash
./run_benchmark.sh --matrix-size 1500 --language c
```

## 📈 Résultats typiques

### Python
- **Speedup avec 6 processus** : 4-5x
- **Efficacité** : 70-90%
- **Limitation** : GIL pour threading pur

### C
- **Speedup avec 6 threads** : 5-6x
- **Efficacité** : 85-95%
- **Avantage** : Pas de GIL, vrai parallélisme

## 📖 Documentation

- `QUICKSTART.md` : Guide de démarrage rapide
- `USAGE.md` : Guide d'utilisation détaillé
- `OPTIMIZATION_GUIDE.md` : Guide des optimisations appliquées
- `BENCHMARK_GUIDE.md` : Guide du benchmark optimizer

## 🔧 Structure du projet

```
System_avanc-/
├── python/              # Code Python
│   ├── calculator.py    # Fonctions de calcul
│   ├── terminal_unified.py  # Terminal unifié
│   ├── terminal.py      # Terminal Python
│   ├── terminal_c.py    # Terminal C
│   ├── graphs.py        # Génération de graphiques
│   ├── realtime_visualizer.py  # Visualisation temps réel
│   └── benchmark_optimizer.py  # Optimiseur de benchmark
├── c/                   # Code C
│   ├── calculator_mono.c    # Calcul mono-thread
│   ├── calculator_multi.c   # Calcul multi-thread
│   ├── calculator_hybrid.c  # Calcul hybride
│   └── Makefile
├── web/                 # Interface web
│   └── index.html
├── run.sh              # Script principal
├── run_benchmark.sh    # Script benchmark
└── README.md           # Ce fichier
```

## 🎓 Concepts démontrés

1. **Loi d'Amdahl** : Limite théorique du speedup
2. **GIL en Python** : Impact sur le multi-threading
3. **Multi-processing** : Contournement du GIL
4. **Affinité CPU** : Optimisation des performances
5. **Cache locality** : Impact du blocking sur les performances
6. **Load balancing** : Répartition équilibrée du travail

## 📝 Licence

Projet éducatif - Libre d'utilisation

## 🤝 Contribution

Les contributions sont bienvenues ! Ouvrez une issue ou créez une pull request.
