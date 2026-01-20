# Guide d'installation

## Prérequis système

### Sur Debian/Ubuntu

```bash
# Installer python3-venv si nécessaire
sudo apt update
sudo apt install python3-venv python3-full build-essential
```

### Vérifier Python

```bash
python3 --version  # Doit être 3.8 ou supérieur
```

## Installation

### Méthode 1 : Script automatique (recommandé)

```bash
chmod +x setup.sh
./setup.sh
```

Le script va :
- Vérifier les prérequis
- Créer un environnement virtuel Python
- Installer toutes les dépendances
- Compiler le serveur web

### Méthode 2 : Installation manuelle

1. **Créer l'environnement virtuel:**

   ```bash
   python3 -m venv venv
   ```

   Si cela échoue, installez d'abord python3-venv:
   ```bash
   sudo apt install python3-venv
   ```

2. **Activer l'environnement virtuel:**

   ```bash
   source venv/bin/activate
   ```

   Vous devriez voir `(venv)` dans votre prompt.

3. **Installer les dépendances:**

   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. **Compiler le serveur web:**

   ```bash
   make
   ```

### Méthode 3 : Utiliser --break-system-packages (non recommandé)

⚠️ **Attention**: Cette méthode peut casser votre installation Python système.

```bash
pip install --break-system-packages -r requirements.txt
make
```

## Vérification de l'installation

Testez que tout fonctionne:

```bash
# Activer l'environnement virtuel si nécessaire
source venv/bin/activate

# Lancer le test rapide
python3 test_quick.py
```

## Utilisation après installation

### Activer l'environnement virtuel

À chaque nouvelle session, activez l'environnement virtuel:

```bash
source venv/bin/activate
```

### Les scripts le font automatiquement

Les scripts `run_terminal.sh` et `run_server.sh` activent automatiquement l'environnement virtuel s'il existe.

## Désinstallation

Pour supprimer complètement le projet:

```bash
# Supprimer l'environnement virtuel
rm -rf venv

# Supprimer les résultats
rm -rf results/*

# Nettoyer la compilation
make clean
```

## Dépannage

### Erreur: "externally-managed-environment"

➡️ Utilisez un environnement virtuel (voir Méthode 1 ou 2)

### Erreur: "python3-venv not found"

➡️ Installez-le: `sudo apt install python3-venv`

### Erreur: "No module named 'numpy'"

➡️ Vérifiez que l'environnement virtuel est activé: `source venv/bin/activate`

### Le serveur ne compile pas

➡️ Installez build-essential: `sudo apt install build-essential`
