#!/bin/bash
# Script pour démarrer le serveur web en arrière-plan

cd "$(dirname "$0")"

# Arrêter le serveur s'il tourne déjà
pkill -f "web/server" 2>/dev/null
sleep 1

# Compiler si nécessaire
if [ ! -f "web/server" ]; then
    echo "Compilation du serveur..."
    make
fi

# Vérifier que la compilation a réussi
if [ ! -f "web/server" ]; then
    echo "❌ Erreur: Le serveur n'a pas pu être compilé"
    exit 1
fi

# Créer le répertoire results s'il n'existe pas
mkdir -p results

# Démarrer le serveur en arrière-plan
echo "Démarrage du serveur sur http://0.0.0.0:4321"
nohup ./web/server > /tmp/systemeavance_server.log 2>&1 &

# Attendre un peu pour que le serveur démarre
sleep 2

# Vérifier que le serveur tourne
if pgrep -f "web/server" > /dev/null; then
    echo "✓ Serveur démarré avec succès"
    echo ""
    echo "Le serveur est accessible sur:"
    echo "  - Local:  http://localhost:4321"
    echo "  - Réseau: http://$(hostname -I | awk '{print $1}'):4321"
    echo ""
    echo "Pour voir les logs: tail -f /tmp/systemeavance_server.log"
    echo "Pour arrêter: pkill -f 'web/server'"
else
    echo "❌ Erreur: Le serveur n'a pas démarré"
    echo "Vérifiez les logs: cat /tmp/systemeavance_server.log"
    exit 1
fi
