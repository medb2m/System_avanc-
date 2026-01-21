#!/bin/bash
# Script pour compiler et lancer le serveur web

cd "$(dirname "$0")"

# Activer l'environnement virtuel si il existe
if [ -d "venv" ]; then
    source venv/bin/activate
fi

echo "Compilation du serveur..."
make

if [ $? -eq 0 ]; then
    echo ""
    echo "✓ Serveur compilé avec succès"
    echo "Démarrage du serveur sur http://localhost:4321"
    echo ""
    ./web/server
else
    echo "✗ Erreur lors de la compilation"
    exit 1
fi
