# Guide de Démarrage Rapide

## Installation (< 2 minutes)

```bash
# 1. Installer les dépendances Python
./install.sh

# 2. Compiler les programmes C
cd c && make && cd ..

# 3. Lancer le terminal
./run.sh
```

## Première utilisation

### 1. Sélectionnez votre langage
```
Votre choix (1-3): 1    # Python
ou
Votre choix (1-3): 2    # C
```

### 2. Choisissez une tâche
```
Votre choix: 1    # Multiplication de matrices
```

### 3. Configurez les paramètres
```
Taille de la matrice: 1500
Mode hybride? (o/n): n
```

### 4. Observez les résultats
Le terminal affiche :
- Temps MONO (séquentiel)
- Temps MULTI (parallèle)
- Speedup obtenu
- Efficacité
- Visualisation en temps réel

## Exemples rapides

### Test simple (Python, matrice 1000x1000)
```bash
./run.sh
# Choix: 1 (Python)
# Tâche: 1 (Matrices)
# Taille: 1000
# Hybride: n
```

### Test optimisé (C, matrice 1500x1500, 6 threads)
```bash
./run.sh
# Choix: 2 (C)
# Tâche: 1 (Matrices)
# Taille: 1500
# Hybride: n
# Threads: 6
```

### Benchmark automatique
```bash
./run_benchmark.sh --matrix-size 1500 --language c
```

## Résultats attendus

| Configuration | Speedup attendu | Efficacité |
|--------------|----------------|------------|
| Python 2 proc | 1.8-2x | 90-100% |
| Python 4 proc | 3-3.5x | 75-87% |
| C 3 threads | 2.8-3x | 93-100% |
| C 6 threads | 5-5.5x | 83-92% |

## Commandes utiles

```bash
# Terminal unifié
./run.sh

# Terminal Python uniquement
./run_terminal.sh

# Terminal C uniquement
./run_terminal_c.sh

# Benchmark complet
./run_benchmark.sh --matrix-size 1500 --language c

# Recompiler les programmes C
cd c && make clean && make && cd ..

# Voir l'historique des exécutions
# (Option 5 dans le terminal)
```

## Dépannage rapide

### Erreur: `ModuleNotFoundError: No module named 'numpy'`
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Erreur: `calculator_mono not found`
```bash
cd c && make && cd ..
```

### Performances faibles
1. Utilisez C au lieu de Python
2. Évitez le mode hybride en Python
3. Utilisez un nombre de threads égal au nombre de cœurs physiques
4. Essayez différentes tailles de matrices

## Prochaines étapes

1. Explorez différentes tailles de matrices
2. Testez Monte Carlo et statistiques
3. Comparez Python vs C
4. Utilisez le benchmark optimizer pour trouver la config optimale
5. Visualisez les graphiques générés dans `executions/`
