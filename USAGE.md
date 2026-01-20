# Guide d'utilisation

## Installation

### Installation automatique (recommandé)

```bash
chmod +x setup.sh
./setup.sh
```

### Installation manuelle

1. **Créer un environnement virtuel Python:**

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Installer les dépendances:**

   ```bash
   pip install -r requirements.txt
   ```

   Ou directement:
   ```bash
   pip install numpy matplotlib rich psutil
   ```

### 2. Compiler le serveur web

```bash
make
```

Ou manuellement:
```bash
gcc -Wall -Wextra -O2 -pthread -o web/server web/server.c
```

## Utilisation

### Terminal interactif

Lancer le terminal interactif pour effectuer des calculs:

```bash
python3 python/terminal.py
```

Ou utiliser le script:
```bash
./run_terminal.sh
```

Dans le terminal, vous pouvez:
1. Lancer un calcul (multiplication de matrices)
2. Voir l'historique des exécutions
3. Quitter

### Serveur web

Pour visualiser les graphes dans le navigateur:

```bash
./run_server.sh
```

Ou manuellement:
```bash
make run
```

Puis ouvrir dans votre navigateur: http://localhost:4321

## Exemple de calcul

1. Lancez le terminal interactif
2. Choisissez l'option 1 (Lancer un calcul)
3. Entrez la taille de la matrice (ex: 1000)
4. Entrez le nombre de threads (ex: 4)
5. Observez les progress bars et l'historique en temps réel
6. Les résultats sont sauvegardés automatiquement dans `results/`
7. Les graphes sont générés automatiquement

## Structure des résultats

Chaque exécution génère:
- Un fichier JSON avec les données complètes: `results/execution_TIMESTAMP.json`
- 5 graphes PNG:
  - `time_comparison_TIMESTAMP.png` - Comparaison des temps
  - `speedup_TIMESTAMP.png` - Speedup
  - `cpu_usage_TIMESTAMP.png` - Utilisation CPU
  - `memory_usage_TIMESTAMP.png` - Utilisation mémoire
  - `efficiency_TIMESTAMP.png` - Efficacité

## Visualisation web

1. Démarrez le serveur web
2. Ouvrez http://localhost:4321
3. Sélectionnez une exécution dans la liste de gauche
4. Choisissez un graphe à afficher dans le menu déroulant
5. Le graphe s'affiche automatiquement

## Dépannage

### Le serveur ne compile pas
- Vérifiez que vous avez `gcc` installé
- Vérifiez que vous avez les headers de développement: `sudo apt-get install build-essential`

### Les graphes ne s'affichent pas
- Vérifiez que le répertoire `results/` existe
- Vérifiez que les fichiers PNG ont été générés
- Vérifiez les logs du serveur dans le terminal

### Erreur Python
- Vérifiez que toutes les dépendances sont installées: `pip list`
- Vérifiez la version de Python: `python3 --version` (recommandé: 3.8+)
