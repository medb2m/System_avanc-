#!/bin/bash
# Script pour lancer le terminal interactif C

cd "$(dirname "$0")"

# Vérifier que les calculatrices C sont compilées
if [ ! -f "c/calculator_mono" ] || [ ! -f "c/calculator_multi" ]; then
    echo "⚠️  Les calculatrices C ne sont pas compilées"
    echo "Compilation en cours..."
    cd c && make && cd ..
    
    if [ ! -f "c/calculator_mono" ] || [ ! -f "c/calculator_multi" ]; then
        echo "❌ Erreur: La compilation a échoué"
        exit 1
    fi
    echo "✓ Calculatrices C compilées"
fi

# Activer l'environnement virtuel si il existe
if [ -d "venv" ]; then
    source venv/bin/activate
fi

python3 python/terminal_c.py
