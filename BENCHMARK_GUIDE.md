# Guide d'Utilisation du Benchmark Optimizer

## 🎯 Objectif

Le script `benchmark_optimizer.py` teste automatiquement différentes configurations de threads/processus pour trouver celle qui s'approche le plus du speedup théorique.

## 🚀 Utilisation

### Utilisation de base

```bash
# Benchmark Python avec matrice 1000x1000
python3 -m python.benchmark_optimizer --matrix-size 1000 --language python

# Benchmark C avec matrice 2000x2000
python3 -m python.benchmark_optimizer --matrix-size 2000 --language c

# Utiliser le script shell
./run_benchmark.sh --matrix-size 1500 --language python
```

### Options disponibles

- `--matrix-size N` : Taille de la matrice (défaut: 1000)
- `--language {python|c}` : Langage à tester (défaut: python)
- `--task {matrix}` : Type de tâche (défaut: matrix)

## 📊 Ce que le script teste

Le script teste automatiquement :

1. **MONO** : Calcul séquentiel (baseline)
2. **MULTI-NT** : Multi-thread avec N threads (1 processus)
3. **MULTI-NP** : Multi-processus avec N processus (1 thread chacun)
4. **HYBRID-NP×MT** : Mode hybride avec N processus × M threads

### Exemples de configurations testées

Pour un système avec 6 cœurs physiques et 12 cœurs logiques :

- MONO (1 thread)
- MULTI-2T, MULTI-4T, MULTI-6T, MULTI-8T, MULTI-12T
- MULTI-2P, MULTI-4P, MULTI-6P
- HYBRID-2P×2T, HYBRID-2P×4T, HYBRID-4P×2T, etc.

## 📈 Résultats

Le script génère :

1. **Tableau des résultats** avec :
   - Configuration testée
   - Nombre de processus et threads
   - Temps d'exécution
   - Speedup obtenu
   - Efficacité (%)
   - Speedup théorique

2. **Meilleure configuration** identifiée automatiquement

3. **Recommandations** basées sur les résultats

4. **Fichier JSON** sauvegardé dans `benchmark_results/` avec tous les détails

## 🎯 Interprétation des résultats

### Speedup
- **Speedup = Temps MONO / Temps MULTI**
- Un speedup de 8x avec 8 threads = efficacité de 100%

### Efficacité
- **Efficacité = (Speedup / Nombre de threads) × 100**
- 80-100% : Excellent
- 60-80% : Bon
- 40-60% : Acceptable
- <40% : À améliorer

### Speedup théorique
- Le speedup théorique est égal au nombre de threads
- Si vous obtenez 6x avec 8 threads, l'efficacité est de 75%

## 💡 Exemples d'utilisation

### Trouver la meilleure configuration pour une matrice 2000x2000

```bash
python3 -m python.benchmark_optimizer --matrix-size 2000 --language c
```

### Comparer Python vs C

```bash
# Python
python3 -m python.benchmark_optimizer --matrix-size 1500 --language python > python_results.txt

# C
python3 -m python.benchmark_optimizer --matrix-size 1500 --language c > c_results.txt
```

### Tester différentes tailles de matrices

```bash
for size in 500 1000 1500 2000; do
    echo "Testing matrix size: $size"
    python3 -m python.benchmark_optimizer --matrix-size $size --language c
    echo "---"
done
```

## 🔍 Analyse des résultats

### Meilleure configuration trouvée

Le script identifie automatiquement la configuration avec :
- Le meilleur speedup
- La meilleure efficacité
- Le meilleur rapport speedup/théorique

### Recommandations automatiques

Le script fournit des recommandations si :
- L'efficacité est faible (<50%)
- Le nombre de threads dépasse les cœurs physiques
- Une configuration hybride est optimale

## 📁 Fichiers générés

Les résultats sont sauvegardés dans `benchmark_results/` avec le format :
```
benchmark_{language}_{matrix_size}_{timestamp}.json
```

Exemple : `benchmark_c_2000_20240123_143022.json`

## ⚠️ Notes importantes

1. **Temps d'exécution** : Le benchmark peut prendre plusieurs minutes selon la taille de la matrice
2. **Ressources** : Assurez-vous d'avoir assez de RAM pour les grandes matrices
3. **CPU** : Le script détecte automatiquement le nombre de cœurs disponibles
4. **Python GIL** : En Python, le multi-threading pur est inefficace pour les calculs CPU-bound

## 🎓 Comprendre les résultats

### Exemple de sortie

```
🏆 Best Configuration: MULTI-6P

Processes: 6
Threads per Process: 1
Total Threads: 6
Speedup: 5.42x
Efficiency: 90.3%
Theoretical Speedup: 6.0x
Theoretical Efficiency: 90.3%
```

Cela signifie :
- La meilleure configuration utilise 6 processus avec 1 thread chacun
- Le speedup obtenu est de 5.42x (proche du théorique de 6x)
- L'efficacité est de 90.3%, ce qui est excellent

## 🚀 Prochaines étapes

Après avoir trouvé la meilleure configuration :

1. Utilisez cette configuration dans vos calculs réels
2. Vérifiez si l'efficacité peut être améliorée avec :
   - Optimisations de compilation
   - Affinité CPU
   - Taille de bloc optimale
3. Testez avec différentes tailles de matrices pour trouver le sweet spot
