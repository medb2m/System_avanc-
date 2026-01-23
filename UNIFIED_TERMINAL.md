# Terminal Unifié - Documentation

## ✅ Problème résolu

Les méthodes `run_monte_carlo_hybrid_c` et `run_statistics_hybrid_c` ont été corrigées et sont maintenant accessibles.

## 🚀 Utilisation

### Lancement rapide
```bash
./run.sh
```

### Étapes
1. **Choisir le langage** : Python (1) ou C (2)
2. **Choisir la tâche** :
   - 1: Multiplication de matrices
   - 2: Monte Carlo - Calcul de Pi
   - 3: Calculs statistiques
3. **Configurer les paramètres**
4. **Observer les résultats**

## 📊 Modes disponibles

### Mode Simple (recommandé)
- **Python** : Multi-processing (plusieurs processus)
- **C** : Multi-threading (plusieurs threads)

### Mode Hybride
- Combinaison de processus × threads
- Tapez `o` quand demandé

## 🎯 Exemples

### Test Monte Carlo en C
```bash
./run.sh
# Choix: 2 (C)
# Tâche: 2 (Monte Carlo)
# Itérations: 10000000
# Mode hybride: n
# Threads: 4
```

### Test Statistiques en C (hybride)
```bash
./run.sh
# Choix: 2 (C)
# Tâche: 3 (Statistiques)
# Taille tableau: 1000000
# Mode hybride: o
# Processus: 2
# Threads par processus: 4
```

### Comparaison Python vs C
```bash
# D'abord tester avec Python
./run.sh
# Choix: 1 (Python), Tâche: 1, Taille: 1500

# Puis tester avec C
./run.sh
# Choix: 2 (C), Tâche: 1, Taille: 1500
```

## ⚙️ Binaires requis

Tous les binaires C doivent être compilés :
```bash
cd c && make && cd ..
```

Liste des binaires :
- `calculator_mono`, `calculator_multi`, `calculator_hybrid`
- `monte_carlo_mono`, `monte_carlo_multi`, `monte_carlo_hybrid`
- `statistics_mono`, `statistics_multi`, `statistics_hybrid`

## 📝 Structure

```
run.sh                      # Point d'entrée principal
├── terminal_unified.py     # Menu de sélection langage
│   ├── terminal.py         # Terminal Python
│   └── terminal_c.py       # Terminal C ✓ (corrigé)
```

## 🔧 Fonctionnalités

### Terminal Python
- Multi-processing pour contourner le GIL
- Visualisation temps réel
- Graphiques de performance

### Terminal C
- Multi-threading avec pthread
- Pas de GIL = vrai parallélisme
- Performances optimales
- Affinité CPU, blocking, loop unrolling

## 📈 Résultats attendus

### Monte Carlo (10M itérations)
- **MONO** : ~2-3s
- **MULTI (4 threads)** : ~0.6-0.8s
- **Speedup** : 3.5-4x
- **Efficacité** : 87-100%

### Statistiques (1M éléments)
- **MONO** : ~0.5-1s
- **MULTI (4 threads)** : ~0.15-0.3s
- **Speedup** : 3-3.5x
- **Efficacité** : 75-87%

### Matrices (1500x1500)
- **Python MONO** : ~90s
- **Python MULTI (6 proc)** : ~20s (Speedup: 4-5x)
- **C MONO** : ~30s
- **C MULTI (6 threads)** : ~5s (Speedup: 5-6x)

## 🐛 Dépannage

### Erreur: binaire non trouvé
```bash
cd c && make clean && make && cd ..
```

### Erreur: module Python manquant
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Performances faibles
1. Utiliser C au lieu de Python
2. Éviter le mode hybride en Python (GIL)
3. Utiliser autant de threads que de cœurs physiques
4. Essayer différentes configurations avec le benchmark

## 💡 Conseils

1. **Pour prototypage rapide** : Utiliser Python
2. **Pour performances maximales** : Utiliser C
3. **Pour trouver la config optimale** : Utiliser le benchmark
   ```bash
   ./run_benchmark.sh --matrix-size 1500 --language c
   ```
4. **Pour visualiser les résultats** : Voir `executions/`

## ✨ Nouveautés

- ✅ Terminal unifié unique
- ✅ Sélection du langage au démarrage
- ✅ Toutes les tâches disponibles pour Python et C
- ✅ Mode hybride fonctionnel pour Monte Carlo et Statistiques
- ✅ Détection automatique des binaires
- ✅ Messages d'erreur clairs si binaires manquants
