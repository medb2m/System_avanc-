#!/bin/bash
# Script helper pour vérifier si l'environnement virtuel est activé

# Fonction pour vérifier si l'environnement virtuel est activé
is_venv_activated() {
    [ -n "$VIRTUAL_ENV" ]
}

# Vérifier si venv existe
if [ ! -d "venv" ]; then
    echo "❌ Le répertoire venv/ n'existe pas!"
    echo "   Exécutez d'abord: ./setup.sh ou ./install.sh"
    exit 1
fi

# Vérifier si venv est activé
if ! is_venv_activated; then
    echo "⚠️  L'environnement virtuel n'est pas activé!"
    echo ""
    echo "   Pour l'activer:"
    echo -e "     \033[0;32msource venv/bin/activate\033[0m"
    echo ""
    echo "   Ou utilisez les scripts qui l'activent automatiquement:"
    echo "     ./run_terminal.sh"
    echo "     ./run_server.sh"
    echo "     ./run_terminal_c.sh"
    echo ""
    exit 1
fi

echo "✓ Environnement virtuel activé: $VIRTUAL_ENV"
exit 0
