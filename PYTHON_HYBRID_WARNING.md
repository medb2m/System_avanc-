# ⚠️ Avertissement : Mode Hybride Python

## Problème Principal

Le mode hybride Python (processus × threads) avec `threads_per_process > 1` est **très inefficace** pour les calculs CPU-bound à cause du **GIL (Global Interpreter Lock)**.

### Pourquoi c'est inefficace ?

1. **GIL empêche le parallélisme** : En Python, même avec plusieurs threads, un seul thread peut exécuter du code Python à la fois à cause du GIL
2. **Overhead supplémentaire** : Créer des threads ajoute de l'overhead sans bénéfice de parallélisme
3. **Performance dégradée** : Vous pouvez voir des speedups < 1 (plus lent que mono-thread!)

### Exemple de résultats catastrophiques

```
Configuration: 2 processus × 4 threads = 8 threads total
Temps MONO-thread: 3.0854 s
Temps MULTI-processus: 23.1590 s  ← PLUS LENT!
Speedup: 0.13x  ← CATASTROPHIQUE!
Efficacité: 1.67%
```

## ✅ Solution Recommandée

### Pour Python : Utilisez UNIQUEMENT multiprocessing

**Configuration optimale** :
- `num_processes` = nombre de cœurs CPU disponibles
- `threads_per_process` = **1** (toujours!)

**Exemple** :
- Machine avec 6 cœurs : `num_processes=6, threads_per_process=1`
- Total : 6 processus = 6 threads parallèles réels

### Pourquoi threads_per_process=1 ?

- Chaque processus Python a son propre interpréteur (pas de GIL partagé)
- Multiprocessing permet un vrai parallélisme
- Pas d'overhead de threads inutiles

## 🔧 Utilisation Correcte

### Terminal Python

```bash
./run_terminal.sh
# Sélectionner multiplication de matrices
# Utiliser mode hybride? n  ← RECOMMANDÉ: Non!
# Nombre de processus: 6 (ou nombre de cœurs)
```

**OU** si vous insistez sur le mode hybride :

```bash
# Utiliser mode hybride? o
# Nombre de processus: 6
# Threads par processus: 1  ← IMPORTANT: Toujours 1!
```

## 📊 Comparaison des Performances

| Configuration | Speedup | Efficacité | Note |
|--------------|---------|------------|------|
| 6 processus × 1 thread | ~5-6x | ~85-95% | ✅ Optimal |
| 2 processus × 4 threads | ~0.1-0.2x | ~1-2% | ❌ Catastrophique |
| 4 processus × 2 threads | ~0.3-0.5x | ~3-5% | ❌ Très mauvais |

## 💡 Quand utiliser threads_per_process > 1 ?

**Jamais pour les calculs CPU-bound en Python!**

Le mode hybride avec threads peut être utile pour :
- **I/O-bound tasks** (lecture/écriture fichiers, requêtes réseau)
- **C avec pthread** (pas de GIL, vrai parallélisme)

## 🚀 Recommandation Finale

**Pour Python** :
- ✅ Utilisez `multiprocessing` avec `threads_per_process=1`
- ✅ `num_processes` = nombre de cœurs CPU
- ❌ N'utilisez JAMAIS `threads_per_process > 1` pour CPU-bound

**Pour C** :
- ✅ Le mode hybride fonctionne bien (pthread permet vrai parallélisme)
- ✅ Vous pouvez utiliser `threads_per_process > 1`
