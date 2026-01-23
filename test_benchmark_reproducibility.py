#!/usr/bin/env python3
"""
Script de test pour vérifier la reproductibilité des benchmarks

Ce script exécute la même taille de matrice plusieurs fois pour vérifier
que les speedups sont cohérents entre les exécutions.
"""
import os
import sys

# Ajouter le répertoire python au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'python'))

from benchmark_utils import (
    BenchmarkRunner,
    check_system_load,
    set_cpu_governor,
    print_benchmark_results
)

def find_binary(name):
    """Trouve un binaire C"""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    possible_paths = [
        os.path.join(base_dir, "c", name),
        os.path.join(base_dir, "bin", name),
    ]
    for path in possible_paths:
        if os.path.exists(path) and os.access(path, os.X_OK):
            return path
    return None

def main():
    """Point d'entrée principal"""
    print("="*70)
    print("TEST DE REPRODUCTIBILITÉ DES BENCHMARKS")
    print("="*70)
    
    # Configuration
    matrix_size = 1500  # Taille de test
    num_threads = 6
    num_warmup = 2      # 2 runs de warm-up
    num_runs = 5        # 5 runs de benchmark
    
    print(f"\nConfiguration:")
    print(f"  Taille matrice: {matrix_size}x{matrix_size}")
    print(f"  Nombre threads: {num_threads}")
    print(f"  Warm-up runs:   {num_warmup}")
    print(f"  Benchmark runs: {num_runs}")
    print()
    
    # Trouver les binaires
    mono_path = find_binary("calculator_mono")
    multi_path = find_binary("calculator_multi")
    
    if not mono_path or not multi_path:
        print("❌ Erreur: Binaires non trouvés. Compilez-les avec: cd c && make")
        return 1
    
    print(f"Binaires trouvés:")
    print(f"  MONO:  {mono_path}")
    print(f"  MULTI: {multi_path}")
    print()
    
    # Vérifier l'état du système
    print("Vérification de l'environnement:")
    set_cpu_governor('performance')
    check_system_load()
    print()
    
    # Créer le benchmark runner
    runner = BenchmarkRunner(
        num_warmup_runs=num_warmup,
        num_benchmark_runs=num_runs
    )
    
    # Exécuter le benchmark
    print("Exécution du benchmark...")
    print("-" * 70)
    
    results = runner.run_comparison_benchmark(
        mono_binary=mono_path,
        mono_args=[matrix_size],
        multi_binary=multi_path,
        multi_args=[matrix_size, num_threads]
    )
    
    if not results:
        print("❌ Erreur lors de l'exécution du benchmark")
        return 1
    
    # Afficher les résultats
    print_benchmark_results(results, num_threads)
    
    # Afficher les runs individuels pour analyse
    print("DÉTAILS DES RUNS INDIVIDUELS:")
    print("-" * 70)
    print("\nMONO-THREAD (temps en secondes):")
    for i, t in enumerate(results['mono']['all_runs'], 1):
        print(f"  Run {i}: {t:.4f}s")
    
    print("\nMULTI-THREAD (temps en secondes):")
    for i, t in enumerate(results['multi']['all_runs'], 1):
        print(f"  Run {i}: {t:.4f}s")
    
    print("\nSPEEDUPS:")
    for i, s in enumerate(results['speedup']['all_speedups'], 1):
        print(f"  Run {i}: {s:.2f}x")
    
    print("\n" + "="*70)
    print("CONCLUSION:")
    print("="*70)
    
    # Analyse de la variabilité
    cv_mono = results['mono']['cv_percent']
    cv_multi = results['multi']['cv_percent']
    speedup_range = results['speedup']['max'] - results['speedup']['min']
    
    print(f"\nVariabilité MONO:  {cv_mono:.2f}% (Coefficient de Variation)")
    print(f"Variabilité MULTI: {cv_multi:.2f}% (Coefficient de Variation)")
    print(f"Range de speedup:  {speedup_range:.2f}x (Max - Min)")
    
    if cv_mono < 2.0 and cv_multi < 5.0 and speedup_range < 0.5:
        print("\n✅ EXCELLENT: Les résultats sont très reproductibles!")
        print("   Vous pouvez avoir confiance dans vos benchmarks.")
    elif cv_mono < 5.0 and cv_multi < 10.0 and speedup_range < 1.0:
        print("\n✓ BON: Les résultats sont reproductibles.")
        print("  Une variabilité légère est normale.")
    else:
        print("\n⚠️  ATTENTION: Variabilité élevée détectée!")
        print("\nRecommandations pour améliorer la reproductibilité:")
        print("  1. Fermez toutes les applications non essentielles")
        print("  2. Définissez le CPU governor à 'performance':")
        print("     sudo cpupower frequency-set -g performance")
        print("  3. Désactivez le Turbo Boost si disponible")
        print("  4. Exécutez en priorité élevée:")
        print("     sudo nice -n -20 python3 test_benchmark_reproducibility.py")
        print("  5. Désactivez l'hyperthreading pour des résultats plus stables")
    
    print("\n" + "="*70)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
