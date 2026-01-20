#!/bin/bash

# ============================================================================
# Installation Verification Script
# ============================================================================
# Quick script to verify that everything is installed correctly
# ============================================================================

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC}  $1"
}

print_info() {
    echo -e "${BLUE}ℹ${NC}  $1"
}

echo ""
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  Vérification de l'installation${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo ""

ERRORS=0
WARNINGS=0

# Check system dependencies
print_info "Vérification des dépendances système..."
echo ""

if command -v gcc &> /dev/null; then
    print_success "gcc: $(gcc --version | head -n1)"
else
    print_error "gcc: Non installé"
    ERRORS=$((ERRORS + 1))
fi

if command -v make &> /dev/null; then
    print_success "make: $(make --version | head -n1)"
else
    print_error "make: Non installé"
    ERRORS=$((ERRORS + 1))
fi

if command -v python3 &> /dev/null; then
    print_success "python3: $(python3 --version)"
else
    print_error "python3: Non installé"
    ERRORS=$((ERRORS + 1))
fi

echo ""
print_info "Vérification de l'environnement Python..."
echo ""

# Check virtual environment
if [ -d "venv" ] && [ -f "venv/bin/activate" ]; then
    print_success "Environnement virtuel: Présent"
    
    # Activate and check packages
    source venv/bin/activate
    
    # Check Python packages
    if python3 -c "import numpy" 2>/dev/null; then
        print_success "numpy: Installé ($(python3 -c 'import numpy; print(numpy.__version__)'))"
    else
        print_error "numpy: Non installé"
        ERRORS=$((ERRORS + 1))
    fi
    
    if python3 -c "import matplotlib" 2>/dev/null; then
        print_success "matplotlib: Installé ($(python3 -c 'import matplotlib; print(matplotlib.__version__)'))"
    else
        print_error "matplotlib: Non installé"
        ERRORS=$((ERRORS + 1))
    fi
    
    if python3 -c "import rich" 2>/dev/null; then
        print_success "rich: Installé ($(python3 -c 'import rich; print(rich.__version__)'))"
    else
        print_error "rich: Non installé"
        ERRORS=$((ERRORS + 1))
    fi
    
    if python3 -c "import psutil" 2>/dev/null; then
        print_success "psutil: Installé ($(python3 -c 'import psutil; print(psutil.__version__)'))"
    else
        print_error "psutil: Non installé"
        ERRORS=$((ERRORS + 1))
    fi
    
else
    print_error "Environnement virtuel: Non trouvé"
    ERRORS=$((ERRORS + 1))
fi

echo ""
print_info "Vérification des programmes C..."
echo ""

# Check compiled programs
if [ -f "web/server" ]; then
    print_success "Serveur web: Compilé"
else
    print_error "Serveur web: Non compilé (web/server)"
    ERRORS=$((ERRORS + 1))
fi

if [ -f "c/calculator_mono" ]; then
    print_success "Calculatrice mono-thread: Compilée"
else
    print_error "Calculatrice mono-thread: Non compilée (c/calculator_mono)"
    ERRORS=$((ERRORS + 1))
fi

if [ -f "c/calculator_multi" ]; then
    print_success "Calculatrice multi-thread: Compilée"
else
    print_error "Calculatrice multi-thread: Non compilée (c/calculator_multi)"
    ERRORS=$((ERRORS + 1))
fi

echo ""
print_info "Vérification des répertoires..."
echo ""

# Check directories
if [ -d "results" ]; then
    print_success "Répertoire results/: Présent"
else
    print_warning "Répertoire results/: Absent (sera créé automatiquement)"
    WARNINGS=$((WARNINGS + 1))
fi

if [ -d "python" ]; then
    print_success "Répertoire python/: Présent"
else
    print_error "Répertoire python/: Absent"
    ERRORS=$((ERRORS + 1))
fi

if [ -d "web" ]; then
    print_success "Répertoire web/: Présent"
else
    print_error "Répertoire web/: Absent"
    ERRORS=$((ERRORS + 1))
fi

echo ""
print_info "Vérification des scripts..."
echo ""

# Check scripts
for script in run_terminal.sh run_terminal_c.sh run_server.sh setup.sh install.sh; do
    if [ -f "$script" ]; then
        if [ -x "$script" ]; then
            print_success "$script: Exécutable"
        else
            print_warning "$script: Présent mais pas exécutable"
            WARNINGS=$((WARNINGS + 1))
        fi
    else
        print_warning "$script: Non trouvé"
        WARNINGS=$((WARNINGS + 1))
    fi
done

echo ""
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

if [ $ERRORS -eq 0 ] && [ $WARNINGS -eq 0 ]; then
    echo -e "${GREEN}✅ Tout est parfaitement installé!${NC}"
    echo ""
    echo "Vous pouvez maintenant utiliser le projet:"
    echo "  - ${GREEN}./run_terminal.sh${NC}   : Lancer le terminal interactif"
    echo "  - ${GREEN}./run_server.sh${NC}     : Lancer le serveur web"
    echo "  - ${GREEN}python3 test_quick.py${NC} : Tester l'installation"
elif [ $ERRORS -eq 0 ]; then
    echo -e "${YELLOW}⚠  Installation complète avec $WARNINGS avertissements${NC}"
    echo ""
    echo "L'installation devrait fonctionner mais certains éléments sont manquants."
else
    echo -e "${RED}❌ Installation incomplète: $ERRORS erreurs, $WARNINGS avertissements${NC}"
    echo ""
    echo "Pour installer complètement le projet, lancez:"
    echo "  ${GREEN}./install.sh${NC}"
    exit 1
fi

echo ""
