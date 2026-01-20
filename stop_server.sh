#!/bin/bash
# Script pour arrêter le serveur web

pkill -f "web/server"

if [ $? -eq 0 ]; then
    echo "✓ Serveur arrêté"
else
    echo "⚠️  Aucun serveur en cours d'exécution"
fi
