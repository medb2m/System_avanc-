# Problème avec calculator_hybrid.c

## ⚠️ Problème Identifié

Le programme `calculator_hybrid.c` utilise `fork()` pour créer plusieurs processus, mais **ne combine pas correctement les résultats** car chaque processus enfant a sa propre copie de la mémoire (Copy-on-Write).

### Pourquoi ça ne fonctionne pas bien

1. **Fork() crée des copies** : Chaque processus enfant a sa propre copie des matrices A, B, et C
2. **Pas de mémoire partagée** : Les modifications de C dans les processus enfants ne sont pas visibles par le processus parent
3. **Résultats perdus** : Le processus parent attend que les enfants terminent, mais ne récupère jamais les résultats calculés

### Impact sur les performances

- Le speedup est faible (ex: 2.98x avec 32 threads sur 12 cœurs)
- Les processus enfants calculent mais leurs résultats ne sont pas utilisés
- Seul le dernier processus à terminer pourrait avoir ses résultats visibles, mais ce n'est pas garanti

## 🔧 Solutions Possibles

### Solution 1 : Utiliser shm_open() pour mémoire partagée

Modifier `calculator_hybrid.c` pour utiliser de la vraie mémoire partagée :

```c
#include <sys/mman.h>
#include <sys/shm.h>
#include <fcntl.h>

// Créer un segment de mémoire partagée
int shm_fd = shm_open("/matrix_shm", O_CREAT | O_RDWR, 0666);
ftruncate(shm_fd, n * n * sizeof(double) * 3); // A, B, C
double *shared_mem = mmap(NULL, n * n * sizeof(double) * 3, 
                          PROT_READ | PROT_WRITE, MAP_SHARED, shm_fd, 0);

double *A = shared_mem;
double *B = shared_mem + n * n;
double *C = shared_mem + 2 * n * n;
```

### Solution 2 : Utiliser seulement pthread (recommandé pour l'instant)

Pour l'instant, utiliser `calculator_multi` avec le nombre total de threads souhaité au lieu du mode hybride.

**Exemple** :
- Au lieu de : 2 processus × 8 threads = 16 threads
- Utiliser : `calculator_multi` avec 16 threads directement

### Solution 3 : Communiquer via pipes ou fichiers

Les processus enfants pourraient écrire leurs résultats dans des fichiers temporaires, et le parent les lit et combine.

## 📊 Recommandation Temporaire

**Pour l'instant, utiliser `calculator_multi` au lieu de `calculator_hybrid`** jusqu'à ce que la mémoire partagée soit implémentée.

Le mode multi-thread simple avec pthread fonctionne correctement et donne de meilleurs résultats.

## 🚀 Prochaine Étape

Implémenter la mémoire partagée avec `shm_open()` ou `mmap()` pour que le mode hybride fonctionne correctement.
