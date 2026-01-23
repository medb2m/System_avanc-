# Mise à Jour du Terminal C - Toutes les Tâches + Mode Hybride

## ✅ Nouvelles Fonctionnalités

### 1. Nouvelles Tâches Implémentées en C

#### Monte Carlo (Calcul de Pi)
- **mono** : `monte_carlo_mono.c` - Version séquentielle
- **multi** : `monte_carlo_multi.c` - Version multi-thread avec pthread
- **hybrid** : `monte_carlo_hybrid.c` - Version hybride (processus × threads)

#### Statistiques
- **mono** : `statistics_mono.c` - Version séquentielle
- **multi** : `statistics_multi.c` - Version multi-thread avec pthread
- **hybrid** : `statistics_hybrid.c` - Version hybride (processus × threads)

### 2. Mode Hybride pour Toutes les Tâches

Le mode hybride en C fonctionne correctement car :
- **Pas de GIL** : pthread permet un vrai parallélisme
- **Vrai parallélisme** : Les threads peuvent s'exécuter simultanément sur différents cœurs
- **Efficacité** : Contrairement à Python, le mode hybride C est efficace

## 📁 Fichiers Créés

### Programmes C
- `c/monte_carlo_mono.c` - Monte Carlo séquentiel
- `c/monte_carlo_multi.c` - Monte Carlo multi-thread
- `c/monte_carlo_hybrid.c` - Monte Carlo hybride
- `c/statistics_mono.c` - Statistiques séquentielles
- `c/statistics_multi.c` - Statistiques multi-thread
- `c/statistics_hybrid.c` - Statistiques hybrides

### Makefile Mis à Jour
- Compilation de tous les nouveaux programmes
- Lien avec `-lm` pour les fonctions mathématiques (sqrt)

## 🎮 Utilisation

### Terminal C

```bash
./run_terminal_c.sh
```

**Menu disponible** :
1. Multiplication de matrices (avec mode hybride)
2. Simulation Monte Carlo - Calcul de Pi (avec mode hybride)
3. Calculs statistiques (avec mode hybride)
4. Voir l'historique des exécutions
5. Quitter

### Exemple : Monte Carlo avec Mode Hybride

```
Votre choix: 2
Nombre d'itérations: 10000000
Utiliser mode hybride? o
Nombre de processus: 2
Nombre de threads par processus: 4
Configuration: 2 processus × 4 threads = 8 threads total
```

### Exemple : Statistiques avec Mode Hybride

```
Votre choix: 3
Taille du tableau: 1000000
Utiliser mode hybride? o
Nombre de processus: 2
Nombre de threads par processus: 4
Configuration: 2 processus × 4 threads = 8 threads total
```

## 🔧 Compilation

```bash
cd c
make clean
make
```

Tous les programmes seront compilés :
- `calculator_mono`, `calculator_multi`, `calculator_hybrid`
- `monte_carlo_mono`, `monte_carlo_multi`, `monte_carlo_hybrid`
- `statistics_mono`, `statistics_multi`, `statistics_hybrid`

## 📊 Format de Sortie JSON

Tous les programmes C produisent une sortie JSON pour faciliter le parsing Python :

### Monte Carlo
```json
{"time": 0.123456, "iterations": 10000000, "num_threads": 4, "pi_estimate": 3.1415926535, "inside_circle": 7853981}
```

### Statistiques
```json
{"time": 0.123456, "array_size": 1000000, "num_threads": 4, "mean": 0.5, "min": 0.0, "max": 1.0, "variance": 0.083, "std_dev": 0.288}
```

### Mode Hybride
```json
{"time": 0.123456, "iterations": 10000000, "num_processes": 2, "threads_per_process": 4, "total_threads": 8, "pi_estimate": 3.1415926535}
```

## ⚡ Avantages du Mode Hybride en C

Contrairement à Python :
- ✅ **Vrai parallélisme** : pthread permet l'exécution simultanée sur plusieurs cœurs
- ✅ **Efficacité** : Le mode hybride peut être plus efficace que le mode simple
- ✅ **Scalabilité** : Fonctionne bien sur machines multi-cœurs

## 🎯 Comparaison Python vs C

| Caractéristique | Python | C |
|----------------|--------|---|
| Mode hybride efficace | ❌ Non (GIL) | ✅ Oui (pthread) |
| threads_per_process > 1 | ❌ Inefficace | ✅ Efficace |
| Vrai parallélisme | ❌ Non (multiprocessing uniquement) | ✅ Oui (pthread) |

## 📝 Notes Techniques

### Communication Inter-Processus (Mode Hybride)

Les programmes hybrides utilisent des fichiers temporaires (`/tmp/*.tmp`) pour communiquer les résultats entre processus enfants et le processus parent. C'est une approche simple mais efficace pour cette démo.

**Pour production** : Utiliser `shm_open()` ou `mmap()` pour vraie mémoire partagée.

### Gestion des Seeds (Monte Carlo)

Chaque thread utilise un seed différent basé sur :
- `time(NULL)` - Temps actuel
- `thread_id` - ID du thread
- `getpid()` - PID du processus (pour mode hybride)

Cela garantit que chaque thread génère des nombres aléatoires différents.

## 🚀 Prochaines Étapes Possibles

1. ✅ Toutes les tâches implémentées en C
2. ✅ Mode hybride fonctionnel
3. 🔄 Traitement de fichiers (si nécessaire)
4. 🔄 Amélioration de la mémoire partagée avec `shm_open()`
