#!/bin/bash

# ============================================================================
# Comprehensive Installation Script for Système Avancé Project
# ============================================================================
# This script will:
# - Check for all required system dependencies
# - Install missing dependencies (with user permission)
# - Create Python virtual environment
# - Install Python packages
# - Compile all C programs
# - Setup project structure
# ============================================================================

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored messages
print_info() {
    echo -e "${BLUE}ℹ${NC}  $1"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC}  $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_header() {
    echo ""
    echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
    echo -e "${BLUE}  $1${NC}"
    echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
    echo ""
}

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   print_error "This script should NOT be run as root"
   echo "Run it as a normal user. It will ask for sudo when needed."
   exit 1
fi

print_header "🚀 Système Avancé - Installation Complète"

# ============================================================================
# Step 1: Check System Dependencies
# ============================================================================

print_header "📋 Étape 1: Vérification des dépendances système"

MISSING_DEPS=()
REQUIRED_PACKAGES=()

# Check for essential build tools
print_info "Vérification des outils de compilation..."

if ! command -v gcc &> /dev/null; then
    print_warning "gcc n'est pas installé"
    MISSING_DEPS+=("gcc")
    REQUIRED_PACKAGES+=("build-essential")
else
    print_success "gcc trouvé: $(gcc --version | head -n1)"
fi

if ! command -v make &> /dev/null; then
    print_warning "make n'est pas installé"
    MISSING_DEPS+=("make")
    REQUIRED_PACKAGES+=("build-essential")
else
    print_success "make trouvé: $(make --version | head -n1)"
fi

# Check for Python3
print_info "Vérification de Python..."

if ! command -v python3 &> /dev/null; then
    print_error "Python3 n'est pas installé"
    MISSING_DEPS+=("python3")
    REQUIRED_PACKAGES+=("python3" "python3-venv" "python3-pip" "python3-full")
else
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    print_success "Python3 trouvé: $PYTHON_VERSION"
    
    # Check Python version (need 3.8+)
    PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
    PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)
    
    if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 8 ]); then
        print_error "Python 3.8 ou supérieur requis (trouvé: $PYTHON_VERSION)"
        exit 1
    fi
fi

# Check for python3-venv
if ! python3 -m venv --help &> /dev/null; then
    print_warning "python3-venv n'est pas installé"
    MISSING_DEPS+=("python3-venv")
    REQUIRED_PACKAGES+=("python3-venv")
else
    print_success "python3-venv trouvé"
fi

# Check for pip
if ! command -v pip3 &> /dev/null && ! python3 -m pip --version &> /dev/null; then
    print_warning "pip3 n'est pas installé"
    MISSING_DEPS+=("pip3")
    if [[ ! " ${REQUIRED_PACKAGES[@]} " =~ " python3-pip " ]]; then
        REQUIRED_PACKAGES+=("python3-pip")
    fi
else
    print_success "pip3 trouvé"
fi

# Check for git (optional but recommended)
if ! command -v git &> /dev/null; then
    print_warning "git n'est pas installé (optionnel)"
    REQUIRED_PACKAGES+=("git")
else
    print_success "git trouvé: $(git --version)"
fi

# ============================================================================
# Step 2: Install Missing Dependencies
# ============================================================================

if [ ${#REQUIRED_PACKAGES[@]} -ne 0 ]; then
    print_header "📦 Étape 2: Installation des dépendances manquantes"
    
    # Remove duplicates
    UNIQUE_PACKAGES=($(echo "${REQUIRED_PACKAGES[@]}" | tr ' ' '\n' | sort -u | tr '\n' ' '))
    
    echo "Les packages suivants sont requis:"
    for pkg in "${UNIQUE_PACKAGES[@]}"; do
        echo "  - $pkg"
    done
    echo ""
    
    read -p "Voulez-vous installer ces packages maintenant? (y/n) " -n 1 -r
    echo
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_info "Installation des packages système..."
        
        # Detect package manager
        if command -v apt-get &> /dev/null; then
            sudo apt-get update
            sudo apt-get install -y "${UNIQUE_PACKAGES[@]}"
        elif command -v yum &> /dev/null; then
            sudo yum install -y "${UNIQUE_PACKAGES[@]}"
        elif command -v dnf &> /dev/null; then
            sudo dnf install -y "${UNIQUE_PACKAGES[@]}"
        elif command -v pacman &> /dev/null; then
            sudo pacman -S --noconfirm "${UNIQUE_PACKAGES[@]}"
        else
            print_error "Gestionnaire de packages non reconnu"
            echo "Veuillez installer manuellement: ${UNIQUE_PACKAGES[*]}"
            exit 1
        fi
        
        print_success "Packages système installés avec succès"
    else
        print_error "Installation annulée. Les dépendances sont requises pour continuer."
        exit 1
    fi
else
    print_header "📦 Étape 2: Dépendances système"
    print_success "Toutes les dépendances système sont déjà installées"
fi

# ============================================================================
# Step 3: Create Python Virtual Environment
# ============================================================================

print_header "🐍 Étape 3: Configuration de l'environnement Python"

VENV_DIR="venv"

if [ -d "$VENV_DIR" ]; then
    if [ -f "$VENV_DIR/bin/activate" ]; then
        print_info "L'environnement virtuel existe déjà"
        read -p "Voulez-vous le recréer? (y/n) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            print_info "Suppression de l'ancien environnement..."
            rm -rf "$VENV_DIR"
        else
            print_info "Utilisation de l'environnement existant"
        fi
    else
        print_warning "Le répertoire venv existe mais est corrompu"
        print_info "Suppression et recréation..."
        rm -rf "$VENV_DIR"
    fi
fi

if [ ! -d "$VENV_DIR" ]; then
    print_info "Création de l'environnement virtuel..."
    python3 -m venv "$VENV_DIR"
    print_success "Environnement virtuel créé"
fi

# Activate virtual environment
print_info "Activation de l'environnement virtuel..."
source "$VENV_DIR/bin/activate"
print_success "Environnement virtuel activé"

# ============================================================================
# Step 4: Install Python Dependencies
# ============================================================================

print_header "📥 Étape 4: Installation des dépendances Python"

print_info "Mise à jour de pip..."
pip install --upgrade pip --quiet

print_info "Installation des packages Python depuis requirements.txt..."
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
    print_success "Dépendances Python installées"
else
    print_error "Fichier requirements.txt introuvable"
    exit 1
fi

# Verify key packages
print_info "Vérification des packages installés..."
python3 -c "import numpy, matplotlib, rich, psutil" 2>/dev/null
if [ $? -eq 0 ]; then
    print_success "Tous les packages Python sont fonctionnels"
else
    print_error "Certains packages Python ne se chargent pas correctement"
    exit 1
fi

# ============================================================================
# Step 5: Compile C Programs
# ============================================================================

print_header "🔨 Étape 5: Compilation des programmes C"

# Compile web server
print_info "Compilation du serveur web..."
if make clean &>/dev/null && make &>/dev/null; then
    print_success "Serveur web compilé (web/server)"
else
    print_error "Échec de compilation du serveur web"
    exit 1
fi

# Compile C calculators
print_info "Compilation des calculatrices C..."
if [ -d "c" ]; then
    cd c
    if make clean &>/dev/null && make &>/dev/null; then
        print_success "Calculatrices C compilées (calculator_mono, calculator_multi)"
    else
        print_error "Échec de compilation des calculatrices C"
        cd ..
        exit 1
    fi
    cd ..
else
    print_warning "Répertoire c/ introuvable"
fi

# ============================================================================
# Step 6: Setup Project Structure
# ============================================================================

print_header "📁 Étape 6: Configuration de la structure du projet"

# Create necessary directories
print_info "Création des répertoires nécessaires..."
mkdir -p results
mkdir -p bin
print_success "Répertoires créés"

# Make shell scripts executable
print_info "Configuration des permissions des scripts..."
chmod +x setup.sh run_terminal.sh run_terminal_c.sh run_server.sh start_server.sh stop_server.sh 2>/dev/null || true
print_success "Scripts rendus exécutables"

# Copy C executables to bin if they exist
if [ -f "c/calculator_mono" ] && [ -f "c/calculator_multi" ]; then
    print_info "Copie des binaires C vers bin/..."
    cp c/calculator_mono bin/ 2>/dev/null || true
    cp c/calculator_multi bin/ 2>/dev/null || true
    print_success "Binaires copiés"
fi

# ============================================================================
# Step 7: Verification
# ============================================================================

print_header "🔍 Étape 7: Vérification de l'installation"

print_info "Vérification des fichiers compilés..."

ERRORS=0

if [ -f "web/server" ]; then
    print_success "web/server existe"
else
    print_error "web/server manquant"
    ERRORS=$((ERRORS + 1))
fi

if [ -f "c/calculator_mono" ]; then
    print_success "c/calculator_mono existe"
else
    print_error "c/calculator_mono manquant"
    ERRORS=$((ERRORS + 1))
fi

if [ -f "c/calculator_multi" ]; then
    print_success "c/calculator_multi existe"
else
    print_error "c/calculator_multi manquant"
    ERRORS=$((ERRORS + 1))
fi

if [ $ERRORS -ne 0 ]; then
    print_error "Installation incomplète ($ERRORS erreurs)"
    exit 1
fi

# ============================================================================
# Step 8: Success Summary
# ============================================================================

print_header "✅ Installation terminée avec succès!"

echo ""
echo "📚 Documentation disponible:"
echo "  - README.md        : Vue d'ensemble du projet"
echo "  - QUICKSTART.md    : Guide de démarrage rapide"
echo "  - USAGE.md         : Guide d'utilisation détaillé"
echo "  - INSTALL.md       : Guide d'installation"
echo ""
echo "🚀 Pour utiliser le projet:"
echo ""
echo "  1. Activer l'environnement virtuel:"
echo "     ${GREEN}source venv/bin/activate${NC}"
echo ""
echo "  2. Lancer le terminal interactif:"
echo "     ${GREEN}./run_terminal.sh${NC}"
echo "     ou: ${GREEN}python3 python/terminal.py${NC}"
echo ""
echo "  3. Lancer le serveur web:"
echo "     ${GREEN}./run_server.sh${NC}"
echo "     puis ouvrir: ${BLUE}http://localhost:4321${NC}"
echo ""
echo "  4. Lancer le terminal avec calculatrice C:"
echo "     ${GREEN}./run_terminal_c.sh${NC}"
echo ""
echo "  5. Tester l'installation:"
echo "     ${GREEN}python3 test_quick.py${NC}"
echo ""
echo "💡 Astuce: Les scripts run_*.sh activent automatiquement l'environnement virtuel"
echo ""
echo -e "${GREEN}Bonne utilisation! 🎉${NC}"
echo ""
