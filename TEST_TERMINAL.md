# Guide de Test du Terminal Unifié

## Test rapide (Monte Carlo)

```bash
./run.sh
```

Puis entrez :
```
2          # Choisir C
2          # Choisir Monte Carlo
5000000    # 5M itérations (rapide)
n          # Pas de mode hybride
4          # 4 threads
```

Attendez ~2-3 secondes pour le résultat.

## Test complet

### 1. Monte Carlo Simple (C)
```bash
./run.sh
# 2, 2, 10000000, n, 4
```

Résultat attendu :
- π ≈ 3.14159...
- Speedup : 3.5-4x
- Temps MONO : ~2s
- Temps MULTI : ~0.5s

### 2. Monte Carlo Hybride (C)
```bash
./run.sh
# 2, 2, 10000000, o, 2, 4
```

Résultat attendu :
- Configuration : 2 processus × 4 threads = 8 threads
- Speedup : 6-7x
- Efficacité : 75-87%

### 3. Statistiques Simple (C)
```bash
./run.sh
# 2, 3, 1000000, n, 4
```

Résultat attendu :
- Speedup : 3-3.5x
- Temps MONO : ~0.5s
- Temps MULTI : ~0.15s

### 4. Statistiques Hybride (C)
```bash
./run.sh
# 2, 3, 1000000, o, 2, 4
```

Résultat attendu :
- Configuration : 2 processus × 4 threads = 8 threads
- Speedup : 6-7x

### 5. Matrices (C)
```bash
./run.sh
# 2, 1, 1000, n, 4
```

Résultat attendu :
- Speedup : 3.5-4x
- Visualisation CPU en temps réel

### 6. Comparaison Python vs C

Python :
```bash
./run.sh
# 1, 2, 5000000, n, 4
```

C :
```bash
./run.sh
# 2, 2, 5000000, n, 4
```

Comparez les speedups et temps d'exécution !

## Validation

✅ Le terminal demande le langage au démarrage
✅ Monte Carlo fonctionne en mode simple et hybride
✅ Statistiques fonctionne en mode simple et hybride
✅ Pas d'erreur `AttributeError`
✅ Les résultats sont cohérents (π ≈ 3.14159...)
✅ Le speedup est > 1.0
✅ La visualisation s'affiche correctement

## Commandes utiles

```bash
# Recompiler les binaires C
cd c && make clean && make && cd ..

# Tester un binaire directement
./c/monte_carlo_mono 5000000
./c/monte_carlo_multi 5000000 4

# Voir l'historique des exécutions
./run.sh
# Puis choix: 4

# Nettoyer le projet
./cleanup.sh
```
