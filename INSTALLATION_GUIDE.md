# Guide d'Installation Complet

Ce projet offre plusieurs méthodes d'installation selon vos besoins et votre niveau d'expertise.

## 🚀 Méthode Recommandée : Installation Complète Automatique

### `./install.sh` - Installation tout-en-un ⭐

**Utilisez cette méthode si :**
- ✅ Vous voulez installer tout en une seule commande
- ✅ Vous n'êtes pas sûr d'avoir toutes les dépendances système
- ✅ C'est votre première installation
- ✅ Vous voulez une installation guidée avec vérifications

**Ce qui est fait automatiquement :**
1. ✅ Vérification de toutes les dépendances système (gcc, make, python3, python3-venv, etc.)
2. ✅ Installation automatique des dépendances manquantes (demande permission)
3. ✅ Création de l'environnement virtuel Python
4. ✅ Installation de toutes les dépendances Python (numpy, matplotlib, rich, psutil)
5. ✅ Compilation du serveur web C
6. ✅ Compilation des calculatrices C (mono-thread et multi-thread)
7. ✅ Création des répertoires nécessaires (results, bin)
8. ✅ Configuration des permissions des scripts
9. ✅ Vérification complète de l'installation

**Commande :**
```bash
./install.sh
```

**Sortie typique :**
```
═══════════════════════════════════════════════════════
  🚀 Système Avancé - Installation Complète
═══════════════════════════════════════════════════════

═══════════════════════════════════════════════════════
  📋 Étape 1: Vérification des dépendances système
═══════════════════════════════════════════════════════

ℹ  Vérification des outils de compilation...
✓ gcc trouvé: gcc (Ubuntu ...) ...
✓ make trouvé: GNU Make ...
✓ Python3 trouvé: 3.x.x
✓ python3-venv trouvé
...
```

---

## 📦 Méthode Alternative : Installation Rapide

### `./setup.sh` - Installation rapide (dépendances déjà présentes)

**Utilisez cette méthode si :**
- ✅ Vous avez déjà installé les dépendances système
- ✅ Vous voulez juste configurer l'environnement Python
- ✅ Vous faites une réinstallation

**Ce qui est fait :**
1. ✅ Vérification de Python3
2. ✅ Création/vérification de l'environnement virtuel Python
3. ✅ Installation des dépendances Python
4. ✅ Compilation du serveur web C

**Prérequis (à installer manuellement) :**
```bash
sudo apt update
sudo apt install python3-venv python3-full build-essential
```

**Commande :**
```bash
./setup.sh
```

---

## 🛠️ Méthode Manuelle : Installation étape par étape

**Utilisez cette méthode si :**
- ✅ Vous voulez comprendre chaque étape
- ✅ Vous avez des besoins spécifiques
- ✅ Vous devez déboguer un problème

### Étape 1 : Installer les dépendances système

**Sur Debian/Ubuntu :**
```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip python3-full build-essential git
```

**Sur Fedora/RHEL :**
```bash
sudo dnf install python3 python3-venv python3-pip gcc make git
```

**Sur Arch Linux :**
```bash
sudo pacman -S python python-pip gcc make git
```

### Étape 2 : Créer l'environnement virtuel

```bash
python3 -m venv venv
```

### Étape 3 : Activer l'environnement virtuel

```bash
source venv/bin/activate
```

Vous devriez voir `(venv)` dans votre prompt.

### Étape 4 : Installer les dépendances Python

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Étape 5 : Compiler les programmes C

**Serveur web :**
```bash
make
```

**Calculatrices C :**
```bash
cd c
make
cd ..
```

### Étape 6 : Créer les répertoires

```bash
mkdir -p results bin
```

### Étape 7 : Rendre les scripts exécutables

```bash
chmod +x run_terminal.sh run_terminal_c.sh run_server.sh setup.sh install.sh
```

---

## 🔍 Vérification de l'installation

Après l'installation, vérifiez que tout fonctionne :

```bash
./verify_install.sh
```

Ce script vérifie :
- ✅ Dépendances système (gcc, make, python3)
- ✅ Environnement virtuel Python
- ✅ Packages Python (numpy, matplotlib, rich, psutil)
- ✅ Programmes C compilés (serveur, calculatrices)
- ✅ Structure des répertoires
- ✅ Permissions des scripts

**Ou testez rapidement :**
```bash
source venv/bin/activate
python3 test_quick.py
```

---

## 📊 Comparaison des Méthodes

| Caractéristique | `install.sh` | `setup.sh` | Manuel |
|----------------|--------------|-----------|--------|
| **Difficulté** | ⭐ Facile | ⭐⭐ Moyen | ⭐⭐⭐ Avancé |
| **Temps** | ~2-5 min | ~1-2 min | ~5-10 min |
| **Vérifie les dépendances** | ✅ Oui | ⚠️ Partiel | ❌ Non |
| **Installe les dépendances** | ✅ Oui | ❌ Non | ❌ Non |
| **Compile tout** | ✅ Oui | ⚠️ Serveur seulement | ✅ Oui |
| **Vérification finale** | ✅ Oui | ❌ Non | ❌ Non |
| **Messages détaillés** | ✅ Très | ⚠️ Moyen | ❌ Dépend de vous |
| **Idéal pour** | Première install | Réinstallation | Débogage |

---

## ⚠️ Problèmes Courants

### Erreur : "externally-managed-environment"

**Solution :** Utilisez un environnement virtuel (c'est automatique avec `install.sh` ou `setup.sh`)

### Erreur : "python3-venv not found"

**Solution :**
```bash
sudo apt install python3-venv
```

Ou utilisez `install.sh` qui le fera automatiquement.

### Erreur : "gcc: command not found"

**Solution :**
```bash
sudo apt install build-essential
```

Ou utilisez `install.sh` qui le fera automatiquement.

### Erreur : "No module named 'numpy'"

**Solution :** Activez l'environnement virtuel :
```bash
source venv/bin/activate
```

### Le serveur ne compile pas

**Solution :** Vérifiez que GCC et les outils de build sont installés :
```bash
gcc --version
make --version
```

Si non installés :
```bash
sudo apt install build-essential
```

---

## 🎯 Recommandation Finale

**Pour 99% des utilisateurs, la meilleure méthode est :**

```bash
./install.sh
```

C'est simple, rapide, et ça gère tout automatiquement ! 🚀

---

## 📚 Documentation Complémentaire

- [README.md](README.md) - Vue d'ensemble du projet
- [QUICKSTART.md](QUICKSTART.md) - Démarrage rapide après installation
- [USAGE.md](USAGE.md) - Guide d'utilisation détaillé
- [INSTALL.md](INSTALL.md) - Instructions d'installation détaillées
