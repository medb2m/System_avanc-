#!/usr/bin/env python3
"""
Script de test rapide pour vérifier que tout fonctionne
"""
import sys
import os

# Ajouter le répertoire python au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'python'))

# Vérifier que les dépendances sont installées
try:
    import numpy
    import matplotlib
    import rich
    import psutil
except ImportError as e:
    print(f"❌ Dépendance manquante: {e}")
    print("\nVeuillez installer les dépendances:")
    print("  1. Créez un environnement virtuel: python3 -m venv venv")
    print("  2. Activez-le: source venv/bin/activate")
    print("  3. Installez: pip install -r requirements.txt")
    print("\nOu utilisez: ./setup.sh")
    sys.exit(1)

from calculator import run_comparison
from graphs import generate_all_graphs
from utils import save_execution_data

def test_small_calculation():
    """Test avec une petite matrice pour vérification rapide"""
    print("🧪 Test rapide du système...")
    print("=" * 50)
    
    def progress_callback(current, total, description):
        progress = int((current / total) * 100)
        bar_length = 40
        filled = int(bar_length * current / total)
        bar = '█' * filled + '░' * (bar_length - filled)
        print(f"\r[{bar}] {progress}% - {description}", end='', flush=True)
    
    print("\n📊 Calcul avec matrice 100x100 (test rapide)...")
    results = run_comparison(
        matrix_size=100,  # Petite taille pour test rapide
        num_threads=2,
        progress_callback=progress_callback
    )
    
    print("\n\n✅ Calcul terminé!")
    print(f"   Temps MONO-thread: {results['mono_time']:.4f}s")
    print(f"   Temps MULTI-thread: {results['multi_time']:.4f}s")
    print(f"   Speedup: {results['speedup']:.2f}x")
    
    # Sauvegarder
    execution_id, _ = save_execution_data(results)
    print(f"\n💾 Résultats sauvegardés: {execution_id}")
    
    # Générer les graphes
    print("\n📈 Génération des graphes...")
    graphs = generate_all_graphs(results, execution_id)
    print(f"✅ {len(graphs)} graphes générés:")
    for name, path in graphs.items():
        print(f"   - {name}: {path.name}")
    
    print("\n" + "=" * 50)
    print("✅ Test réussi! Le système fonctionne correctement.")
    print(f"\nPour visualiser les graphes:")
    print("   1. Lancez le serveur: ./run_server.sh")
    print("   2. Ouvrez http://localhost:8080")
    print(f"   3. Sélectionnez l'exécution: {execution_id}")

if __name__ == "__main__":
    try:
        test_small_calculation()
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrompu par l'utilisateur")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
