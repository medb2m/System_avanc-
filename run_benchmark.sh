#!/bin/bash
# Script pour exécuter le benchmark optimizer

cd "$(dirname "$0")"

# Activer l'environnement virtuel si disponible
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Exécuter le benchmark
python3 -m python.benchmark_optimizer "$@"
