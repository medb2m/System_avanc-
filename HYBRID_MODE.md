# Mode Hybride : Multi-Processing × Multi-Threading

## 🎯 Concept

Le mode hybride combine **multi-processing** et **multi-threading** pour maximiser l'utilisation des cœurs CPU :

- **Plusieurs processus** (multiprocessing) : Chaque processus a son propre interpréteur Python (contourne le GIL)
- **Plusieurs threads par processus** (threading/pthread) : Chaque processus utilise plusieurs threads en parallèle

### Exemple de Configuration

Sur une machine avec **8 cœurs CPU** :

**Mode simple** (multiprocessing uniquement) :
- 8 processus × 1 thread = 8 threads total
- Utilisation : 8 cœurs

**Mode hybride** :
- 2 processus × 4 threads = 8 threads total
- Utilisation : 8 cœurs
- Avantage : Moins d'overhead de création de processus, meilleure utilisation de la mémoire cache

## 🔧 Implémentation

### Python

**Fonction** : `matrix_multiply_multi()` avec paramètres `num_processes` et `threads_per_process`

**Worker hybride** : `_worker_process_with_threads()`
- Reçoit un chunk de lignes à calculer
- Divise ce chunk entre plusieurs threads
- Chaque thread calcule sa portion de lignes

**Exemple d'utilisation** :
```python
from calculator import run_comparison

results = run_comparison(
    matrix_size=1000,
    num_threads=8,  # Total pour compatibilité
    num_processes=2,  # 2 processus
    threads_per_process=4  # 4 threads par processus
)
```

### C

**Programme** : `calculator_hybrid.c`

**Architecture** :
- Utilise `fork()` pour créer plusieurs processus
- Chaque processus utilise `pthread` pour créer plusieurs threads
- Chaque thread calcule sa portion de lignes

**Compilation** :
```bash
cd c
make calculator_hybrid
```

**Utilisation** :
```bash
./calculator_hybrid <matrix_size> <num_processes> <threads_per_process>
# Exemple: ./calculator_hybrid 1000 2 4
```

## 📊 Avantages du Mode Hybride

### 1. Meilleure Utilisation des Ressources

- **Moins d'overhead** : Moins de processus à créer = moins de mémoire dupliquée
- **Meilleure localité mémoire** : Les threads d'un même processus partagent la mémoire
- **Cache efficiency** : Les threads d'un processus peuvent mieux utiliser le cache L1/L2

### 2. Scalabilité

- **Flexibilité** : Peut adapter le ratio processus/threads selon la machine
- **Optimisation** : Peut tester différentes configurations pour trouver l'optimal

### 3. Performance

Sur machines avec beaucoup de cœurs (16+), le mode hybride peut être plus efficace :
- 4 processus × 4 threads = 16 threads (moins d'overhead que 16 processus)
- Meilleure utilisation de la hiérarchie mémoire

## ⚠️ Limitations

### Python

- **GIL toujours présent** : Même si chaque processus a son propre GIL, les threads dans un processus partagent le même GIL
- **Pour calculs CPU-bound** : Les threads Python ne peuvent pas vraiment paralléliser les calculs CPU-bound à cause du GIL
- **Recommandation** : Utiliser `threads_per_process=1` en Python pour les calculs CPU-bound

### C

- **Mémoire partagée** : Avec `fork()`, chaque processus a sa propre copie de la mémoire
- **Pour vraie mémoire partagée** : Il faudrait utiliser `shm_open()` ou `mmap()`
- **Recommandation** : Le mode hybride fonctionne bien en C car pthread permet un vrai parallélisme

## 🎮 Utilisation dans les Terminaux

### Terminal Python

```bash
./run_terminal.sh
# Sélectionner option 1 (Multiplication de matrices)
# Taille: 1000
# Utiliser mode hybride? o
# Nombre de processus: 2
# Threads par processus: 4
```

### Terminal C

```bash
./run_terminal_c.sh
# Sélectionner option 1 (Multiplication de matrices)
# Taille: 1000
# Utiliser mode hybride? o
# Nombre de processus: 2
# Threads par processus: 4
```

## 📈 Visualisation

Le visualiseur en temps réel affiche :
- **CPU par cœur** : Tous les cœurs utilisés simultanément
- **Répartition des threads** : Comment les threads sont répartis entre les processus
- **État de chaque thread** : Actif/inactif/terminé

## 🔍 Comparaison des Modes

| Mode | Processus | Threads/Processus | Total Threads | Overhead | Efficacité |
|------|-----------|-------------------|---------------|----------|------------|
| Simple | 8 | 1 | 8 | Élevé | ~90% |
| Hybride | 2 | 4 | 8 | Faible | ~95% |
| Hybride | 4 | 2 | 8 | Moyen | ~92% |

## 💡 Recommandations

### Pour Python
- **Calculs CPU-bound** : Utiliser `threads_per_process=1` (multiprocessing pur)
- **Calculs I/O-bound** : Utiliser `threads_per_process>1` peut être bénéfique

### Pour C
- **Machines avec beaucoup de cœurs** : Utiliser le mode hybride (ex: 4×4 sur 16 cœurs)
- **Machines avec peu de cœurs** : Mode simple suffit (ex: 4 processus × 1 thread)

### Configuration Optimale

Pour trouver la configuration optimale :
1. Tester différentes configurations
2. Comparer les temps d'exécution
3. Observer l'utilisation CPU
4. Choisir la configuration avec le meilleur speedup

## 📝 Exemple de Résultats

```
Configuration: 2 processus × 4 threads = 8 threads total

Temps MONO-thread: 2.1234s
Temps MULTI-thread (hybride): 0.3123s
Speedup: 6.80x
Efficacité: 85.0% (6.80 / 8)

CPU utilisé: 8/8 cœurs à ~100%
```

## 🚀 Prochaines Améliorations Possibles

1. **Détection automatique** de la configuration optimale
2. **Benchmark automatique** de différentes configurations
3. **Mémoire partagée** en C avec `shm_open()` pour vraie mémoire partagée
4. **Support hybride** pour Monte Carlo et statistiques
