# 📦 Installation Scripts Summary

This document explains all the installation and verification tools available in this project.

## 🎯 Quick Reference

| Script | Purpose | When to Use |
|--------|---------|-------------|
| **install.sh** ⭐ | Complete automated installation | **First time setup** or fresh install |
| **setup.sh** | Quick Python environment setup | When system deps already installed |
| **verify_install.sh** | Verify installation is complete | After any installation method |

---

## 📋 Detailed Overview

### 1. `install.sh` - Comprehensive Installation Script

**The One-Stop Installation Solution**

```bash
./install.sh
```

**What it does:**
- ✅ Checks ALL system dependencies (gcc, make, python3, etc.)
- ✅ Offers to install missing dependencies automatically
- ✅ Creates Python virtual environment
- ✅ Installs all Python packages
- ✅ Compiles web server (`web/server`)
- ✅ Compiles C calculators (`c/calculator_mono`, `c/calculator_multi`)
- ✅ Creates necessary directories (`results/`, `bin/`)
- ✅ Sets proper permissions on all scripts
- ✅ Performs verification checks

**Features:**
- 🎨 Beautiful colored output
- 📊 Progress tracking with clear steps
- ⚠️ Interactive prompts for sudo operations
- ✅ Comprehensive error checking
- 📝 Detailed success messages with usage instructions

**Output Example:**
```
═══════════════════════════════════════════════════════
  🚀 Système Avancé - Installation Complète
═══════════════════════════════════════════════════════

═══════════════════════════════════════════════════════
  📋 Étape 1: Vérification des dépendances système
═══════════════════════════════════════════════════════

ℹ  Vérification des outils de compilation...
✓ gcc trouvé: gcc (Ubuntu 11.4.0-1ubuntu1~22.04) 11.4.0
✓ make trouvé: GNU Make 4.3
✓ Python3 trouvé: 3.10.12
...
```

**Time:** ~2-5 minutes (depending on what needs to be installed)

---

### 2. `setup.sh` - Quick Setup Script

**Fast setup when system dependencies are ready**

```bash
./setup.sh
```

**What it does:**
- ✅ Verifies Python3 is installed
- ✅ Creates/verifies Python virtual environment
- ✅ Installs Python packages from `requirements.txt`
- ✅ Compiles web server

**Prerequisites:**
```bash
sudo apt install python3-venv python3-full build-essential
```

**When to use:**
- You already have system dependencies
- Reinstalling after removing `venv/`
- Quick rebuild

**Time:** ~1-2 minutes

---

### 3. `verify_install.sh` - Installation Verification

**Check that everything is properly installed**

```bash
./verify_install.sh
```

**What it checks:**
- ✅ System tools (gcc, make, python3)
- ✅ Python virtual environment
- ✅ Python packages (numpy, matplotlib, rich, psutil)
- ✅ Compiled C programs (server, calculators)
- ✅ Directory structure
- ✅ Script permissions

**Output Example:**
```
═══════════════════════════════════════════════════════
  Vérification de l'installation
═══════════════════════════════════════════════════════

ℹ  Vérification des dépendances système...

✓ gcc: gcc (Ubuntu 11.4.0-1ubuntu1~22.04) 11.4.0
✓ make: GNU Make 4.3
✓ python3: Python 3.10.12

ℹ  Vérification de l'environnement Python...

✓ Environnement virtuel: Présent
✓ numpy: Installé (1.24.3)
✓ matplotlib: Installé (3.7.1)
✓ rich: Installé (13.4.2)
✓ psutil: Installé (5.9.5)

ℹ  Vérification des programmes C...

✓ Serveur web: Compilé
✓ Calculatrice mono-thread: Compilée
✓ Calculatrice multi-thread: Compilée

═══════════════════════════════════════════════════════
✅ Tout est parfaitement installé!

Vous pouvez maintenant utiliser le projet:
  - ./run_terminal.sh   : Lancer le terminal interactif
  - ./run_server.sh     : Lancer le serveur web
  - python3 test_quick.py : Tester l'installation
```

**Time:** ~5-10 seconds

---

## 🚀 Recommended Workflow

### For New Users:

1. **Install everything:**
   ```bash
   ./install.sh
   ```

2. **Verify installation:**
   ```bash
   ./verify_install.sh
   ```

3. **Start using:**
   ```bash
   ./run_terminal.sh
   ```

### For Experienced Users:

**If you have system deps:**
```bash
./setup.sh && ./verify_install.sh
```

**If you want manual control:**
See [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md) for manual installation steps.

---

## 📊 Dependencies Overview

### System Dependencies
- `gcc` - C compiler
- `make` - Build automation
- `python3` (≥3.8) - Python interpreter
- `python3-venv` - Virtual environment support
- `python3-pip` - Package manager
- `build-essential` - Build tools (includes gcc, make, etc.)

### Python Dependencies (from requirements.txt)
- `numpy` (≥1.21.0) - Numerical computations
- `matplotlib` (≥3.5.0) - Plotting and graphs
- `rich` (≥10.0.0) - Terminal formatting
- `psutil` (≥5.8.0) - System monitoring

### Compiled Programs
- `web/server` - Multi-threaded HTTP server in C
- `c/calculator_mono` - Single-threaded matrix calculator
- `c/calculator_multi` - Multi-threaded matrix calculator (pthread)

---

## 🔧 Troubleshooting

### Issue: "Permission denied" when running scripts

**Solution:**
```bash
chmod +x install.sh setup.sh verify_install.sh
```

### Issue: "sudo: command not found"

**Solution:** Run as root or install sudo:
```bash
apt install sudo
```

### Issue: Script fails at compilation

**Solution:** Check you have build tools:
```bash
sudo apt install build-essential
```

Then run `./install.sh` again.

### Issue: "externally-managed-environment" error

**Solution:** This is normal on modern Python. The scripts automatically use virtual environments to avoid this.

---

## 📚 Related Documentation

- **[INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md)** - Comprehensive installation guide with all methods
- **[INSTALL.md](INSTALL.md)** - Original installation instructions
- **[README.md](README.md)** - Project overview
- **[QUICKSTART.md](QUICKSTART.md)** - Quick start after installation
- **[USAGE.md](USAGE.md)** - How to use the project

---

## ✨ What's New

The new `install.sh` script is a **major improvement** over the old setup:

### Before (setup.sh only):
- ❌ No system dependency checking
- ❌ Manual installation of gcc, make, etc.
- ❌ Only compiles web server
- ❌ No verification
- ❌ Limited error messages

### Now (install.sh):
- ✅ Automatic system dependency checking
- ✅ Offers to install missing dependencies
- ✅ Compiles ALL C programs
- ✅ Built-in verification
- ✅ Beautiful, detailed output
- ✅ Step-by-step progress tracking
- ✅ Complete success summary with usage instructions

---

## 🎯 Conclusion

For the best experience, always use:

```bash
./install.sh
```

It handles everything automatically and ensures a perfect setup! 🚀
