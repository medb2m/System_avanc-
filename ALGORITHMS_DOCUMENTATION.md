# Documentation des Algorithmes - Complexité et Analyse

Ce document détaille chaque algorithme implémenté, sa complexité algorithmique, et les optimisations appliquées.

---

## 1. Multiplication de Matrices

### Description
Multiplication de deux matrices carrées de taille n×n : C = A × B

### Algorithme Mono-thread

**Code**: `matrix_multiply_mono()` dans `python/calculator.py`

```python
for i in range(n):
    for j in range(n):
        C[i, j] = sum(A[i, k] * B[k, j] for k in range(n))
```

**Complexité temporelle**: **O(n³)**
- **Boucles imbriquées**: 3 niveaux (i, j, k)
- **Opérations par itération**: 
  - 1 multiplication flottante
  - 1 addition flottante
  - 2 accès mémoire (lecture)
  - 1 écriture mémoire
- **Total d'opérations**: 2n³ opérations flottantes

**Complexité spatiale**: **O(n²)**
- Stockage de 3 matrices de taille n×n

**Estimation théorique du temps**:
- Pour n=1000: ~2×10⁹ opérations
- À ~1ns par opération: ~2 secondes

### Algorithme Multi-thread

**Code**: `matrix_multiply_multi()` dans `python/calculator.py`

**Stratégie de parallélisation**:
- Division des lignes de la matrice C entre les processus
- Chaque processus calcule un bloc de lignes indépendamment

**Complexité temporelle**: **O(n³/p)** où p = nombre de processus
- **Opérations par processus**: ~2n³/p
- **Overhead**: ~10% (création de processus, communication)
- **Total**: O(n³/p) + O(overhead)

**Efficacité théorique**: ~90%
- Perte due à l'overhead de multiprocessing
- Communication inter-processus (sérialisation des matrices)

**Estimation théorique du temps**:
- Pour n=1000, p=4: ~0.55 secondes (2s / 4 × 1.1)

### Avantages du Multi-thread
- ✅ Scalabilité linéaire avec le nombre de cœurs
- ✅ Pas de dépendances entre les calculs de lignes
- ✅ Utilisation efficace de la mémoire cache

### Limitations
- ⚠️ Overhead significatif pour petites matrices (<500×500)
- ⚠️ Communication inter-processus coûteuse en Python
- ⚠️ Nécessite beaucoup de mémoire (copies des matrices)

---

## 2. Simulation Monte Carlo - Calcul de Pi

### Description
Estimation de π en utilisant la méthode Monte Carlo : générer des points aléatoires dans un carré unitaire et compter ceux qui tombent dans le quart de cercle.

### Algorithme Mono-thread

**Code**: `monte_carlo_pi_mono()` dans `python/calculator.py`

```python
for i in range(iterations):
    x, y = random(), random()
    if x² + y² <= 1:
        inside_circle += 1
pi_estimate = 4.0 * inside_circle / iterations
```

**Complexité temporelle**: **O(n)** où n = nombre d'itérations
- **Opérations par itération**:
  - 2 générations de nombres aléatoires
  - 1 comparaison (x² + y² <= 1)
  - 2 multiplications, 1 addition
- **Total**: ~5n opérations

**Complexité spatiale**: **O(1)**
- Seulement quelques variables

**Estimation théorique du temps**:
- Pour n=10M: ~50M opérations
- À ~5ns par itération: ~0.25 secondes

### Algorithme Multi-thread

**Code**: `monte_carlo_pi_multi()` dans `python/calculator.py`

**Stratégie de parallélisation**:
- Division des itérations entre processus
- Chaque processus compte indépendamment
- Somme finale des résultats

**Complexité temporelle**: **O(n/p)** où p = nombre de processus
- **Parallélisme embarrassant**: aucune dépendance entre itérations
- **Overhead minimal**: ~5% (somme finale uniquement)
- **Total**: O(n/p) + O(p) pour la réduction

**Efficacité théorique**: ~95%
- Très peu d'overhead (parallélisme embarrassant)
- Pas de communication pendant le calcul

**Estimation théorique du temps**:
- Pour n=10M, p=4: ~0.06 secondes (0.25s / 4 × 1.05)

### Avantages du Multi-thread
- ✅ **Parallélisme embarrassant**: efficacité maximale
- ✅ Pas de synchronisation nécessaire pendant le calcul
- ✅ Scalabilité presque linéaire

### Limitations
- ⚠️ Précision limitée par le nombre d'itérations
- ⚠️ Génération aléatoire peut être un goulot d'étranglement

---

## 3. Calculs Statistiques

### Description
Calcul de statistiques sur un tableau : moyenne, minimum, maximum, variance, écart-type.

### Algorithme Mono-thread

**Code**: `statistics_mono()` dans `python/calculator.py`

**Étapes**:
1. **Min/Max**: O(n) - une passe avec comparaisons
2. **Moyenne**: O(n) - une passe avec additions
3. **Variance**: O(n) - une passe avec (x - mean)²

**Complexité temporelle**: **O(n)**
- **Opérations**: ~5n (comparaisons + additions + multiplications)
- **Passe unique** sur le tableau

**Complexité spatiale**: **O(1)**
- Pas de stockage supplémentaire

**Estimation théorique du temps**:
- Pour n=1M: ~5M opérations
- À ~1ns par opération: ~0.005 secondes

### Algorithme Multi-thread

**Code**: `statistics_multi()` dans `python/calculator.py`

**Stratégie de parallélisation**:
1. **Phase 1**: Calcul de la moyenne globale en parallèle
   - Division du tableau en chunks
   - Somme partielle par processus
   - Réduction pour obtenir la moyenne
2. **Phase 2**: Calcul de min, max, variance avec la moyenne connue
   - Calcul local par chunk
   - Réduction finale

**Complexité temporelle**: **O(n/p + p)** où p = nombre de processus
- **Calcul par chunk**: O(n/p)
- **Réduction**: O(p) pour combiner les résultats
- **Overhead**: ~15% (deux phases de réduction)

**Efficacité théorique**: ~85%
- Nécessite deux phases de réduction
- Dépendance de la variance sur la moyenne

**Estimation théorique du temps**:
- Pour n=1M, p=4: ~0.0015 secondes

### Avantages du Multi-thread
- ✅ Calculs locaux indépendants par chunk
- ✅ Bonne utilisation de la mémoire cache

### Limitations
- ⚠️ Nécessite deux passes (moyenne puis variance)
- ⚠️ Overhead de réduction plus important
- ⚠️ Moins efficace que Monte Carlo (dépendances)

---

## 4. Traitement de Fichiers

### Description
Traitement parallèle de fichiers : calcul de hash MD5 sur plusieurs fichiers.

### Algorithme Mono-thread

**Code**: `process_files_mono()` dans `python/calculator.py`

**Complexité temporelle**: **O(n×m)** où:
- n = nombre de fichiers
- m = taille moyenne des fichiers

**Opérations par fichier**:
- Lecture: O(m)
- Calcul MD5: O(m)
- **Total**: O(m) par fichier

**Estimation théorique du temps**:
- Pour n=20 fichiers de 100KB chacun: ~2MB à traiter
- À ~100MB/s: ~0.02 secondes

### Algorithme Multi-thread

**Code**: `process_files_multi()` dans `python/calculator.py`

**Stratégie de parallélisation**:
- Un processus par fichier
- Traitement indépendant

**Complexité temporelle**: **O(m)** où m = taille du plus gros fichier
- **Parallélisme**: Traitement simultané de plusieurs fichiers
- **Overhead**: Minimal (I/O peut être un goulot d'étranglement)

**Efficacité théorique**: Variable selon le système de fichiers
- Disque SSD: ~80-90%
- Disque mécanique: ~50-60% (limité par I/O séquentiel)

### Avantages du Multi-thread
- ✅ Traitement simultané de plusieurs fichiers
- ✅ Utilisation efficace des cœurs CPU pour le calcul MD5

### Limitations
- ⚠️ Limité par la bande passante I/O
- ⚠️ Peu d'amélioration sur disque mécanique
- ⚠️ Overhead de création de processus

---

## Comparaison des Complexités

| Algorithme | Complexité MONO | Complexité MULTI | Efficacité | Scalabilité |
|------------|----------------|------------------|------------|-------------|
| Multiplication matrices | O(n³) | O(n³/p) | ~90% | Excellente |
| Monte Carlo | O(n) | O(n/p) | ~95% | Excellente |
| Statistiques | O(n) | O(n/p + p) | ~85% | Bonne |
| Traitement fichiers | O(n×m) | O(m) | 50-90% | Variable |

---

## Notes sur l'Implémentation

### Python vs C

**Python (multiprocessing)**:
- ✅ Contourne le GIL
- ✅ Vrai parallélisme sur plusieurs cœurs
- ⚠️ Overhead de sérialisation (pickle)
- ⚠️ Communication inter-processus coûteuse

**C (pthread)**:
- ✅ Pas de GIL
- ✅ Overhead minimal
- ✅ Meilleures performances brutes
- ⚠️ Plus complexe à programmer

### Optimisations Possibles

1. **Multiplication de matrices**:
   - Utiliser BLAS (Basic Linear Algebra Subprograms)
   - Cache blocking pour améliorer la localité mémoire
   - SIMD (Single Instruction Multiple Data)

2. **Monte Carlo**:
   - Utiliser des générateurs aléatoires plus rapides
   - Vectorisation avec NumPy

3. **Statistiques**:
   - Algorithme en une passe (Welford's algorithm)
   - Vectorisation avec NumPy

---

## Références

- [Introduction to Algorithms (CLRS)](https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/)
- [Parallel Programming Patterns](https://www.cs.utexas.edu/users/plapack/papers/ppp.pdf)
- [Monte Carlo Methods](https://en.wikipedia.org/wiki/Monte_Carlo_method)
