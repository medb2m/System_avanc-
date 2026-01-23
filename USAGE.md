# Guide d'Utilisation Détaillé

## Démarrage du Terminal Unifié

### Lancement
```bash
./run.sh
```

### Menu de sélection du langage

Le terminal vous demande d'abord de choisir le langage :

```
╭────────────────────────────── Choix du langage ──────────────────────────────╮
│ Sélectionnez le langage d'exécution:                                         │
│                                                                              │
│ 1. Python - Utilise multiprocessing pour contourner le GIL                   │
│ 2. C (pthread) - Vrai parallélisme sans GIL                                  │
│ 3. Quitter                                                                   │
╰──────────────────────────────────────────────────────────────────────────────╯
```

## Tâches disponibles

### 1. Multiplication de Matrices (O(n³))

**But** : Comparer les performances de calcul matriciel

**Paramètres** :
- Taille de la matrice (défaut: 1000)
- Mode hybride (processus × threads)
- Nombre de threads/processus

**Exemple** :
```
Taille de la matrice: 1500
Mode hybride? (o/n): n
Nombre de processus: 6
```

**Résultats affichés** :
- Temps MONO vs MULTI
- Speedup (exemple: 5.2x)
- Efficacité (exemple: 87%)
- Visualisation CPU en temps réel

### 2. Simulation Monte Carlo - Calcul de Pi (O(n))

**But** : Estimer π avec des méthodes probabilistes

**Paramètres** :
- Nombre d'itérations (défaut: 10,000,000)
- Nombre de threads

**Exemple** :
```
Nombre d'itérations: 10000000
Nombre de threads: 4
```

**Résultats affichés** :
- Valeur de π estimée
- Erreur par rapport à π réel
- Speedup

### 3. Calculs Statistiques (O(n))

**But** : Calculer moyenne, min, max, variance sur grand tableau

**Paramètres** :
- Taille du tableau (défaut: 1,000,000)
- Nombre de threads

**Résultats affichés** :
- Statistiques calculées
- Temps de calcul
- Speedup

### 4. Traitement de Fichiers (O(n×m))

**But** : Calculer hash MD5 en parallèle

**Paramètres** :
- Nombre de fichiers
- Taille par fichier (KB)
- Nombre de threads

## Modes de parallélisme

### Mode MONO (Séquentiel)
- Un seul thread/processus
- Baseline pour comparaison
- Toujours exécuté en premier

### Mode MULTI (Simple)
**Python** : Multi-processing (plusieurs processus, 1 thread chacun)
**C** : Multi-threading (plusieurs threads)

**Recommandations** :
- Python : Utiliser autant de processus que de cœurs physiques
- C : Utiliser autant de threads que de cœurs logiques

### Mode HYBRID (Processus × Threads)
**Python** : ⚠️ Inefficace à cause du GIL
**C** : ⚠️ Problèmes de mémoire partagée

**Recommandation** : Éviter le mode hybride, utiliser MULTI simple

## Interprétation des résultats

### Speedup
```
Speedup = Temps MONO / Temps MULTI
```

- Speedup de 4x avec 4 threads = idéal (efficacité 100%)
- Speedup de 3.5x avec 4 threads = très bon (efficacité 87.5%)
- Speedup de 2x avec 4 threads = acceptable (efficacité 50%)
- Speedup < 1x = mauvaise configuration

### Efficacité
```
Efficacité = (Speedup / Nombre de threads) × 100%
```

- 90-100% : Excellent
- 70-90% : Très bon
- 50-70% : Bon
- 30-50% : Acceptable
- < 30% : À améliorer

### Visualisation en temps réel

#### Utilisation CPU par cœur
```
╭───────── MULTI-thread - Utilisation CPU par Cœur ─────────╮
│   Core 0     ████████████████████               100.0%    │
│   Core 1     ████████████████████               100.0%    │
│   Core 2     ████████████████████               100.0%    │
│   Core 3     ███████████████░░░░░                75.0%    │
╰───────────────────────────────────────────────────────────╯
```

#### Répartition du travail
```
╭──────────── MULTI-thread - Répartition du Travail ────────╮
│   Thread 0     ● Actif       ██████████████░░ 70%  [ACTIF]│
│   Thread 1     ● Actif       ███████████████ 75%  [ACTIF]│
│   Thread 2     ● Actif       ████████████░░░ 60%  [ACTIF]│
│   Thread 3     ○ Inactif     ░░░░░░░░░░░░░░░  0%         │
╰───────────────────────────────────────────────────────────╯
```

## Conseils pour de bonnes performances

### Choix de langage

**Utilisez Python si** :
- Prototypage rapide
- Intégration avec bibliothèques Python
- Performances acceptables suffisent

**Utilisez C si** :
- Performances maximales requises
- Calculs très intensifs
- Production avec grandes matrices

### Configuration optimale

**Pour 6 cœurs physiques** :
- Python : 6 processus, 1 thread/processus
- C : 6 threads (ou 12 avec hyperthreading)

**Pour grandes matrices (>1500)** :
- C recommandé
- 6-8 threads optimal
- Speedup attendu : 5-6x

**Pour petites matrices (<500)** :
- Overhead de parallélisation peut dominer
- Considérer mono-thread

## Benchmark automatique

Pour trouver automatiquement la meilleure configuration :

```bash
./run_benchmark.sh --matrix-size 1500 --language c
```

Le script teste :
- MONO (baseline)
- MULTI avec 2, 3, 4, 6 threads
- HYBRID avec différentes combinaisons

Et affiche :
- Tableau comparatif complet
- Meilleure configuration
- Recommandations

## Visualisation graphique

Les graphiques sont générés automatiquement dans `executions/<ID>/` :
- `time_comparison.png` : Comparaison des temps
- `speedup_efficiency.png` : Speedup et efficacité
- `cpu_memory_usage.png` : Utilisation ressources

Pour visualiser via web :
```bash
./start_server.sh
# Ouvrir http://localhost:4321
```

## Historique des exécutions

Option 5 du menu affiche :
- ID d'exécution
- Type de tâche
- Langage utilisé
- Temps MONO et MULTI
- Speedup obtenu

Les données complètes sont dans `executions/<ID>/results.json`

## Dépannage

### "calculator_mono not found"
```bash
cd c && make && cd ..
```

### "ModuleNotFoundError: No module named 'psutil'"
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Performances faibles en Python
- Normal à cause du GIL
- Utiliser C pour meilleures performances
- Éviter threads_per_process > 1

### Speedup < 1.0
- Overhead de parallélisation trop élevé
- Matrice trop petite
- Trop de threads pour trop peu de travail
- Essayer avec matrice plus grande

## Exemples complets

### Exemple 1 : Comparaison Python vs C
```bash
# Test Python
./run.sh
# Choix: 1 (Python), Tâche: 1, Taille: 1500, Threads: 6
# Résultat attendu: Speedup 4-5x

# Test C
./run.sh
# Choix: 2 (C), Tâche: 1, Taille: 1500, Threads: 6
# Résultat attendu: Speedup 5-6x
```

### Exemple 2 : Monte Carlo
```bash
./run.sh
# Choix: 2 (C)
# Tâche: 2 (Monte Carlo)
# Itérations: 10000000
# Threads: 4
# Résultat: π ≈ 3.14159..., Speedup ~3.8x
```

### Exemple 3 : Benchmark complet
```bash
./run_benchmark.sh --matrix-size 2000 --language c
# Teste toutes les configurations
# Identifie la meilleure automatiquement
```
