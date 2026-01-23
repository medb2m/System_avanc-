# Visualisation en Temps Réel - Documentation

## 🎯 Fonctionnalités

Le système de visualisation en temps réel affiche pendant l'exécution :

### Pour Mono-thread :
- ✅ **Utilisation CPU par cœur** : Affiche combien de cœurs CPU sont utilisés
- ✅ **Barres de progression** pour chaque cœur
- ✅ **Pourcentage d'utilisation** de chaque cœur
- ✅ **Résumé** : Nombre de cœurs actifs et moyenne

### Pour Multi-thread :
- ✅ **Utilisation CPU par cœur** : Tous les cœurs utilisés simultanément
- ✅ **Répartition du travail** : Comment le travail est divisé entre threads/processus
- ✅ **État de chaque thread** : Actif, inactif, ou terminé
- ✅ **Progression par thread** : Barre de progression pour chaque thread
- ✅ **Travail effectué** : Description de ce que fait chaque thread
- ✅ **Résumé** : Nombre de threads actifs et progression moyenne

## 📊 Exemple d'Affichage

### Mono-thread
```
┌─────────────────────────────────────────────────────────┐
│ MONO-thread - Utilisation CPU par Cœur                  │
│ Cœurs actifs: 1/8 | Moyenne: 12.5%                     │
├─────────────────────────────────────────────────────────┤
│ Cœur    │ Utilisation              │ %                  │
│ Core 0   │ ████░░░░░░░░░░░░░░░░    │ 20.0%              │
│ Core 1   │ ░░░░░░░░░░░░░░░░░░░░    │ 0.0%               │
│ Core 2   │ ░░░░░░░░░░░░░░░░░░░░    │ 0.0%               │
│ ...      │ ...                     │ ...                │
└─────────────────────────────────────────────────────────┘
```

### Multi-thread (4 threads)
```
┌─────────────────────────────────────────────────────────┐
│ MULTI-thread - Utilisation CPU par Cœur                 │
│ Cœurs actifs: 4/8 | Moyenne: 50.0%                      │
├─────────────────────────────────────────────────────────┤
│ Cœur    │ Utilisation              │ %                  │
│ Core 0   │ ████████████████████    │ 100.0%             │
│ Core 1   │ ████████████████████    │ 100.0%             │
│ Core 2   │ ████████████████████    │ 100.0%             │
│ Core 3   │ ████████████████████    │ 100.0%             │
│ Core 4   │ ░░░░░░░░░░░░░░░░░░░░    │ 0.0%               │
│ ...      │ ...                     │ ...                │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│ MULTI-thread - Répartition du Travail                   │
│ Threads actifs: 4/4 | Progression moyenne: 75.0%        │
├─────────────────────────────────────────────────────────┤
│ Thread  │ État        │ Progression          │ Travail  │
│ Thread 0│ ● Actif     │ ████████████░░░░░░░░ │ 60%      │
│         │             │                      │ Lignes   │
│         │             │                      │ 1-250    │
│ Thread 1│ ● Actif     │ ████████████████░░░░ │ 80%      │
│         │             │                      │ Lignes   │
│         │             │                      │ 251-500  │
│ Thread 2│ ● Actif     │ ████████████████████ │ 100%     │
│         │             │                      │ ✓ Terminé│
│ Thread 3│ ● Actif     │ ████████████░░░░░░░░ │ 60%      │
│         │             │                      │ Lignes   │
│         │             │                      │ 751-1000 │
└─────────────────────────────────────────────────────────┘
```

## 🔧 Utilisation

### Terminal Python
```bash
./run_terminal.sh
# Sélectionner une tâche
# La visualisation s'affiche automatiquement pendant l'exécution
```

### Terminal C
```bash
./run_terminal_c.sh
# Sélectionner multiplication de matrices
# La visualisation s'affiche automatiquement pendant l'exécution
```

## 📝 Détails Techniques

### Module `realtime_visualizer.py`

**Classes principales**:

1. **`CPUVisualizer`** :
   - Affiche l'utilisation CPU par cœur
   - Utilise `psutil.cpu_percent(percpu=True)`
   - Met à jour toutes les 0.5 secondes

2. **`ThreadVisualizer`** :
   - Affiche la répartition du travail entre threads
   - Suit l'état de chaque thread (actif/inactif/terminé)
   - Affiche la progression de chaque thread

3. **`RealtimeVisualizer`** :
   - Combine CPU et Thread visualizers
   - Gère l'affichage en temps réel avec Rich Live
   - Met à jour automatiquement pendant l'exécution

### Intégration

Le visualiseur est intégré dans :
- ✅ `terminal.py` : Terminal Python avec toutes les tâches
- ✅ `terminal_c.py` : Terminal C pour calculs pthread

### Mise à jour en temps réel

- **Fréquence** : 2 fois par seconde (refresh_per_second=2)
- **Source de données** : 
  - CPU : `psutil.cpu_percent(percpu=True)`
  - Threads : Monitoring des processus enfants (multi-thread)
- **Thread de mise à jour** : Thread séparé pour ne pas bloquer l'exécution

## 🎨 Couleurs et Indicateurs

- **Vert** : CPU/Thread actif (>10% utilisation)
- **Jaune** : CPU/Thread modérément utilisé (10-50%)
- **Rouge** : CPU très utilisé (>80%)
- **Bleu** : Thread terminé
- **Gris** : CPU/Thread inactif (<10%)

## ⚡ Performance

- **Impact minimal** : Le monitoring utilise <1% CPU
- **Mise à jour asynchrone** : Ne bloque pas l'exécution principale
- **Efficace** : Utilise des threads daemon pour le monitoring

## 🔍 Limitations

1. **Processus C** : Pour les programmes C compilés, on ne peut pas voir directement les threads pthread, mais on peut voir l'utilisation CPU globale
2. **Précision** : La progression des threads est estimée basée sur le callback de progression
3. **Multi-processus Python** : Les processus enfants sont monitorés via `psutil.Process.children()`

## 🚀 Améliorations Futures Possibles

1. **Visualisation graphique** : Graphiques en temps réel avec matplotlib
2. **Historique** : Sauvegarder les données de visualisation pour analyse
3. **Alertes** : Notifications si un thread bloque ou CPU sous-utilisé
4. **Export** : Exporter les visualisations en images/vidéos
