# Nettoyage du Projet

## Fichiers principaux

### Terminal unifié (recommandé)
- `run.sh` - Script principal pour lancer le terminal unifié
- `python/terminal_unified.py` - Terminal unifié Python + C

### Terminaux séparés (compatibilité)
- `run_terminal.sh` - Terminal Python uniquement
- `run_terminal_c.sh` - Terminal C uniquement
- `python/terminal.py` - Code terminal Python
- `python/terminal_c.py` - Code terminal C

### Benchmark
- `run_benchmark.sh` - Script benchmark
- `python/benchmark_optimizer.py` - Optimiseur automatique

## Fichiers à nettoyer (si besoin)

### Fichiers temporaires
```bash
# Supprimer les résultats de benchmark
rm -rf benchmark_results/*.json

# Supprimer les exécutions passées
rm -rf executions/*

# Supprimer les graphiques générés
find executions -name "*.png" -delete

# Nettoyer les binaires C
cd c && make clean && cd ..
```

### Fichiers de cache Python
```bash
# Supprimer les caches Python
find . -type d -name "__pycache__" -exec rm -rf {} +
find . -type f -name "*.pyc" -delete
find . -type f -name "*.pyo" -delete
```

### Fichiers temporaires du système
```bash
# Fichiers swap vim
find . -name "*.swp" -delete
find . -name "*~" -delete

# Fichiers macOS
find . -name ".DS_Store" -delete
```

## Script de nettoyage complet

```bash
#!/bin/bash
# Nettoyage complet du projet

echo "🧹 Nettoyage du projet..."

# Nettoyer les binaires C
cd c && make clean && cd ..

# Nettoyer les caches Python
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
find . -type f -name "*.pyc" -delete 2>/dev/null

# Nettoyer les fichiers temporaires
find . -name "*.swp" -delete 2>/dev/null
find . -name "*~" -delete 2>/dev/null
find . -name ".DS_Store" -delete 2>/dev/null

echo "✅ Nettoyage terminé!"
```

Sauvegardez ce script dans `cleanup.sh` et exécutez-le avec `./cleanup.sh`
