#!/bin/bash
# Script pour lancer le terminal interactif

cd "$(dirname "$0")"

# Activer l'environnement virtuel si il existe
if [ -d "venv" ]; then
    source venv/bin/activate
fi

python3 python/terminal.py
