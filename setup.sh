#!/bin/bash
# Script d'installation et configuration du projet

# Ne pas quitter immédiatement en cas d'erreur pour permettre la gestion d'erreurs
set +e

echo "🚀 Configuration du projet Système Avancé"
echo "=========================================="
echo ""

# Vérifier Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 n'est pas installé"
    exit 1
fi

echo "✓ Python3 trouvé: $(python3 --version)"
echo ""

# Vérifier si l'environnement virtuel existe et est valide
VENV_VALID=false
if [ -d "venv" ] && [ -f "venv/bin/activate" ]; then
    VENV_VALID=true
    echo "✓ Environnement virtuel existe et semble valide"
elif [ -d "venv" ]; then
    echo "⚠️  Le répertoire venv existe mais semble incomplet"
    echo "   Suppression de l'ancien environnement..."
    rm -rf venv
fi

# Créer l'environnement virtuel si nécessaire
if [ "$VENV_VALID" = false ]; then
    echo "📦 Création de l'environnement virtuel..."
    if python3 -m venv venv 2>/dev/null; then
        echo "✓ Environnement virtuel créé"
    else
        echo "⚠️  Échec de création de l'environnement virtuel"
        echo ""
        echo "Le package python3-venv n'est pas installé."
        echo "Options:"
        echo "  1. Installer python3-venv: sudo apt install python3-venv"
        echo "  2. Utiliser --break-system-packages (non recommandé)"
        echo ""
        read -p "Voulez-vous installer python3-venv maintenant? (y/n) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            echo "Installation de python3-venv..."
            apt update && apt install -y python3-venv
            python3 -m venv venv
            echo "✓ Environnement virtuel créé"
        else
            echo "❌ Impossible de continuer sans environnement virtuel"
            echo "Vous pouvez utiliser --break-system-packages mais ce n'est pas recommandé"
            exit 1
        fi
    fi
fi

echo ""

# Activer l'environnement virtuel et installer les dépendances
echo "📥 Installation des dépendances Python..."
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "✓ Dépendances installées"
echo ""

# Compiler le serveur C
echo "🔨 Compilation du serveur web..."
make clean
make

echo ""
echo "✅ Configuration terminée!"
echo ""
echo "Pour utiliser le projet:"
echo "  1. Activez l'environnement virtuel: source venv/bin/activate"
echo "  2. Lancez le terminal: python3 python/terminal.py"
echo "  3. Ou utilisez les scripts: ./run_terminal.sh ou ./run_server.sh"
echo ""
