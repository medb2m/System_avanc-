# Guide d'Optimisation pour Améliorer le Speedup

## 🎯 Objectif
Passer d'un speedup de **3.37x** (42% d'efficacité) à un speedup proche de **8x** (100% d'efficacité) avec 8 threads.

## ✅ Optimisations Appliquées

### 1. Flags de Compilation Agressifs

**Avant** : `-O2`
**Après** : `-O3 -march=native -funroll-loops -ffast-math`

**Explications** :
- **`-O3`** : Active toutes les optimisations de niveau 2 + optimisations supplémentaires (vectorisation, inlining agressif)
- **`-march=native`** : Génère du code optimisé pour votre processeur spécifique (utilise les instructions SIMD disponibles)
- **`-funroll-loops`** : Déroule les boucles pour réduire les overheads de branchement
- **`-ffast-math`** : Permet des optimisations mathématiques agressives (peut légèrement affecter la précision)

**Impact attendu** : +20-40% de performance

### 2. Blocking (Tile-Based) pour Cache Locality

**Problème** : L'accès à la matrice B se fait colonne par colonne (`B[k * n + j]`), ce qui cause beaucoup de **cache misses** car les matrices sont stockées en ligne-major.

**Solution** : Utilisation de **blocking** avec des blocs de 64x64 éléments.

**Avant** :
```c
for (int i = ...) {
    for (int j = 0; j < n; j++) {
        for (int k = 0; k < n; k++) {
            C[i*n + j] += A[i*n + k] * B[k*n + j];  // Accès colonne à B
        }
    }
}
```

**Après** :
```c
// Parcourir par blocs pour améliorer la localité mémoire
for (int kk = 0; kk < n; kk += BLOCK_SIZE) {
    for (int jj = 0; jj < n; jj += BLOCK_SIZE) {
        // Traiter un bloc à la fois
        for (int k = kk; k < kk + BLOCK_SIZE; k++) {
            for (int j = jj; j < jj + BLOCK_SIZE; j++) {
                C[i*n + j] += A[i*n + k] * B[k*n + j];
            }
        }
    }
}
```

**Impact attendu** : +30-50% de performance grâce à la réduction des cache misses

### 3. Loop Unrolling

**Avant** : Traitement élément par élément
**Après** : Traitement de 4 éléments à la fois

**Impact attendu** : +10-15% de performance

### 4. Variables Locales et Pointeurs

Utilisation de pointeurs locaux (`A_row`, `B_k_row`, `C_row`) pour éviter les calculs d'index répétés.

**Impact attendu** : +5-10% de performance

## 📊 Résultats Attendus

Avec ces optimisations combinées, vous devriez voir :

- **Speedup amélioré** : De 3.37x → **6-7x** (75-87% d'efficacité)
- **Temps réduit** : Le temps MULTI devrait passer de ~2.45s à **~1.2-1.4s**

## 🔍 Pourquoi Pas 8x Exactement ?

Même avec toutes les optimisations, il est rare d'atteindre 100% d'efficacité à cause de :

1. **Overhead de synchronisation** : `pthread_create` et `pthread_join`
2. **Cache sharing** : Les threads partagent le cache L3
3. **Memory bandwidth** : La bande passante mémoire peut être un goulot d'étranglement
4. **Load balancing** : Si `n % num_threads != 0`, certains threads font plus de travail
5. **Système d'exploitation** : Le scheduler peut déplacer les threads entre cœurs

## 🚀 Optimisations Supplémentaires Possibles

Si vous voulez aller encore plus loin :

### 1. Transposition de B
Transposer B avant le calcul pour avoir un accès ligne-major à la place de colonne-major.

### 2. SIMD (AVX/SSE)
Utiliser les intrinsiques SIMD pour traiter 4 ou 8 doubles en parallèle.

### 3. OpenMP
Utiliser OpenMP au lieu de pthread pour une meilleure gestion automatique du parallélisme.

### 4. Affinité CPU
Fixer chaque thread à un cœur CPU spécifique avec `pthread_setaffinity_np()`.

## 📝 Comment Tester

```bash
cd c
make clean
make calculator_mono calculator_multi
cd ..
python3 -m python.terminal_c
# Choisir option 1 (Multiplication de matrices)
# Tester avec 8 threads
```

## ⚠️ Notes Importantes

1. **Comparaison équitable** : Les optimisations ont été appliquées à la fois à `calculator_mono.c` et `calculator_multi.c` pour une comparaison équitable.

2. **Taille de matrice** : Les optimisations sont plus efficaces sur de grandes matrices (>1000x1000).

3. **Cache size** : La taille de bloc (64) est optimisée pour un cache L1 de 32KB. Si votre processeur a un cache différent, ajustez `BLOCK_SIZE`.

4. **Précision** : `-ffast-math` peut légèrement affecter la précision des résultats (généralement négligeable).

## 📈 Monitoring

Pour vérifier que les optimisations fonctionnent :

1. **CPU Usage** : Devrait être proche de 100% sur tous les cœurs utilisés
2. **Cache Miss Rate** : Devrait être réduite (utilisez `perf` pour mesurer)
3. **Speedup** : Devrait être proche de 6-7x avec 8 threads
