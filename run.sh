#!/bin/bash
# Script principal pour lancer le terminal unifié

cd "$(dirname "$0")"

# Activer l'environnement virtuel si disponible
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Lancer le terminal unifié
python3 -m python.terminal_unified
