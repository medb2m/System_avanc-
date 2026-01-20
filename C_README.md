# Calculs en C avec pthread

## Description

Ce module contient les implémentations en C des calculs de multiplication de matrices, utilisant pthread pour le parallélisme multi-thread.

## Avantages du C avec pthread

Contrairement à Python :
- **Pas de GIL** : Le vrai parallélisme est possible avec pthread
- **Performance** : Code compilé, plus rapide que Python
- **Contrôle** : Accès direct aux threads système

## Compilation

```bash
cd c
make
```

Cela compile :
- `calculator_mono` : Version mono-thread
- `calculator_multi` : Version multi-thread avec pthread

## Utilisation directe

### Mono-thread
```bash
./c/calculator_mono <matrix_size>
```

Exemple :
```bash
./c/calculator_mono 1000
```

### Multi-thread
```bash
./c/calculator_multi <matrix_size> <num_threads>
```

Exemple :
```bash
./c/calculator_multi 1000 4
```

## Format de sortie

Les programmes affichent du JSON :
```json
{"time": 2.345678, "matrix_size": 1000, "num_threads": 4}
```

## Utilisation avec le terminal interactif

Le terminal interactif Python (`terminal_c.py`) appelle automatiquement ces programmes :

```bash
./run_terminal_c.sh
```

Le terminal :
- Compile automatiquement les calculatrices si nécessaire
- Lance les calculs mono et multi-thread
- Affiche les résultats avec progress bars
- Génère les graphes
- Sauvegarde les résultats au même format que Python

## Comparaison Python vs C

Les deux terminaux génèrent les mêmes types de résultats et graphes, permettant de comparer :
- Performance Python (multiprocessing) vs C (pthread)
- Overhead de chaque approche
- Efficacité du parallélisme

## Nettoyage

```bash
cd c
make clean
```
