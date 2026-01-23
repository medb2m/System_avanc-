#!/bin/bash
# Script de nettoyage complet du projet

echo "🧹 Nettoyage du projet System_avanc-..."
echo ""

# Nettoyer les binaires C
if [ -d "c" ]; then
    echo "📦 Nettoyage des binaires C..."
    cd c && make clean 2>/dev/null && cd ..
    echo "✅ Binaires C nettoyés"
fi

# Nettoyer les caches Python
echo "🐍 Nettoyage des caches Python..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
find . -type f -name "*.pyc" -delete 2>/dev/null
find . -type f -name "*.pyo" -delete 2>/dev/null
echo "✅ Caches Python nettoyés"

# Nettoyer les fichiers temporaires
echo "🗑️  Nettoyage des fichiers temporaires..."
find . -name "*.swp" -delete 2>/dev/null
find . -name "*~" -delete 2>/dev/null
find . -name ".DS_Store" -delete 2>/dev/null
echo "✅ Fichiers temporaires nettoyés"

# Optionnel : nettoyer les résultats
read -p "❓ Supprimer les résultats de benchmark? (o/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[OoYy]$ ]]; then
    rm -rf benchmark_results/*.json 2>/dev/null
    echo "✅ Résultats de benchmark supprimés"
fi

read -p "❓ Supprimer les exécutions passées? (o/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[OoYy]$ ]]; then
    rm -rf executions/* 2>/dev/null
    echo "✅ Exécutions passées supprimées"
fi

echo ""
echo "✨ Nettoyage terminé!"
