#!/bin/bash
# Script wrapper pour tester la reproductibilité des benchmarks

set -e

# Couleurs
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=================================${NC}"
echo -e "${GREEN}Test de Reproductibilité${NC}"
echo -e "${GREEN}=================================${NC}"
echo

# Vérifier que nous sommes dans le bon répertoire
if [ ! -f "test_benchmark_reproducibility.py" ]; then
    echo -e "${RED}Erreur: Exécutez ce script depuis le répertoire System_avanc-${NC}"
    exit 1
fi

# Vérifier que le venv existe
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Virtual environment non trouvé. Création...${NC}"
    python3 -m venv venv
    source venv/bin/activate
    pip install -q -r requirements.txt
else
    source venv/bin/activate
fi

# Vérifier que les binaires C sont compilés
if [ ! -f "c/calculator_mono" ] || [ ! -f "c/calculator_multi" ]; then
    echo -e "${YELLOW}Binaires C non trouvés. Compilation...${NC}"
    cd c
    make -j4 > /dev/null 2>&1
    cd ..
    echo -e "${GREEN}✓ Compilation terminée${NC}"
    echo
fi

# Exécuter le test
echo -e "${GREEN}Lancement du test de reproductibilité...${NC}"
echo -e "${YELLOW}(Cela prendra environ 30 secondes)${NC}"
echo

python3 test_benchmark_reproducibility.py "$@"

exit_code=$?

if [ $exit_code -eq 0 ]; then
    echo
    echo -e "${GREEN}Test terminé avec succès!${NC}"
    echo
    echo -e "${YELLOW}Pour améliorer encore la reproductibilité:${NC}"
    echo "  sudo cpupower frequency-set -g performance"
    echo
    echo -e "${YELLOW}Documentation complète:${NC}"
    echo "  cat BENCHMARK_REPRODUCTIBILITY.md"
else
    echo
    echo -e "${RED}Test échoué. Vérifiez les erreurs ci-dessus.${NC}"
fi

exit $exit_code
