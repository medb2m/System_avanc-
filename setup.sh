#!/bin/bash
# Script d'installation et configuration du projet

# Ne pas quitter immédiatement en cas d'erreur pour permettre la gestion d'erreurs
set +e

# Fonction pour vérifier si l'environnement virtuel est activé
is_venv_activated() {
    [ -n "$VIRTUAL_ENV" ]
}

# Fonction pour afficher un message d'avertissement si venv n'est pas activé
check_venv_activated() {
    if ! is_venv_activated; then
        echo ""
        echo "⚠️  ATTENTION: L'environnement virtuel n'est pas activé dans ce shell!"
        echo "   Les modules Python ne seront pas disponibles."
        echo ""
        echo "   Pour activer l'environnement virtuel:"
        echo -e "     \033[0;32msource venv/bin/activate\033[0m"
        echo ""
        echo "   Ou utilisez les scripts qui l'activent automatiquement:"
        echo "     ./run_terminal.sh"
        echo "     ./run_server.sh"
        echo ""
        return 1
    fi
    return 0
}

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
echo "═══════════════════════════════════════════════════════"
echo "📋 Instructions d'utilisation:"
echo "═══════════════════════════════════════════════════════"
echo ""
echo "⚠️  IMPORTANT: Vous devez activer l'environnement virtuel avant d'utiliser le projet!"
echo ""
echo "Méthode recommandée (automatique):"
echo "  Utilisez les scripts qui activent automatiquement l'environnement virtuel:"
echo ""
echo -e "  \033[0;32m./run_terminal.sh\033[0m          # Terminal interactif Python"
echo -e "  \033[0;32m./run_terminal_c.sh\033[0m        # Terminal avec calculatrice C"
echo -e "  \033[0;32m./run_server.sh\033[0m            # Serveur web"
echo ""
echo "Méthode manuelle:"
echo "  1. Activer l'environnement virtuel:"
echo -e "     \033[0;32msource venv/bin/activate\033[0m"
echo ""
echo "  2. Vous devriez voir \033[0;32m(venv)\033[0m dans votre prompt"
echo ""
echo "  3. Ensuite vous pouvez exécuter:"
echo "     python3 python/terminal.py"
echo "     python3 python/terminal_c.py"
echo "     python3 test_quick.py"
echo ""
echo "💡 Astuce: Les scripts run_*.sh activent automatiquement l'environnement virtuel"
echo "   pour vous, donc vous n'avez pas besoin de l'activer manuellement!"
echo ""
