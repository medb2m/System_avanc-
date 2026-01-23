"""
Système de benchmarks automatisés pour comparer les performances
"""
import json
import time
import statistics
from pathlib import Path
from typing import Dict, List, Any, Callable
from datetime import datetime
import numpy as np

from calculator import (
    run_comparison,
    run_monte_carlo_comparison,
    run_statistics_comparison,
    run_file_processing_comparison
)
from utils import RESULTS_DIR
from complexity import (
    MatrixComplexityAnalyzer,
    MonteCarloComplexityAnalyzer,
    StatisticsComplexityAnalyzer
)

RESULTS_DIR.mkdir(exist_ok=True)


class BenchmarkSuite:
    """Suite de benchmarks automatisés"""
    
    def __init__(self, num_runs=10):
        """
        Args:
            num_runs: Nombre d'exécutions pour chaque benchmark
        """
        self.num_runs = num_runs
        self.results = []
    
    def run_benchmark(self, task_func: Callable, task_name: str, 
                     complexity_analyzer=None, **kwargs) -> Dict[str, Any]:
        """
        Exécute un benchmark plusieurs fois et calcule les statistiques
        
        Returns:
            Dict avec moyenne, écart-type, min, max, et tous les résultats
        """
        print(f"\n{'='*60}")
        print(f"Benchmark: {task_name}")
        print(f"Nombre d'exécutions: {self.num_runs}")
        print(f"{'='*60}\n")
        
        run_results = []
        times_mono = []
        times_multi = []
        speedups = []
        
        for i in range(self.num_runs):
            print(f"Exécution {i+1}/{self.num_runs}...", end=" ", flush=True)
            
            start_time = time.time()
            result = task_func(**kwargs, progress_callback=None)
            elapsed = time.time() - start_time
            
            if result:
                times_mono.append(result['mono_time'])
                times_multi.append(result['multi_time'])
                speedups.append(result['speedup'])
                run_results.append(result)
                print(f"✓ (MONO: {result['mono_time']:.4f}s, MULTI: {result['multi_time']:.4f}s, Speedup: {result['speedup']:.2f}x)")
            else:
                print("✗ Échec")
        
        if not run_results:
            return None
        
        # Calculer les statistiques
        stats = {
            'task_name': task_name,
            'num_runs': self.num_runs,
            'timestamp': datetime.now().isoformat(),
            'parameters': kwargs,
            'mono_time': {
                'mean': statistics.mean(times_mono),
                'std': statistics.stdev(times_mono) if len(times_mono) > 1 else 0,
                'min': min(times_mono),
                'max': max(times_mono),
                'all_values': times_mono
            },
            'multi_time': {
                'mean': statistics.mean(times_multi),
                'std': statistics.stdev(times_multi) if len(times_multi) > 1 else 0,
                'min': min(times_multi),
                'max': max(times_multi),
                'all_values': times_multi
            },
            'speedup': {
                'mean': statistics.mean(speedups),
                'std': statistics.stdev(speedups) if len(speedups) > 1 else 0,
                'min': min(speedups),
                'max': max(speedups),
                'all_values': speedups
            }
        }
        
        # Ajouter l'analyse de complexité si disponible
        if complexity_analyzer:
            try:
                if 'matrix_size' in kwargs:
                    mono_analysis = complexity_analyzer.analyze_mono(kwargs['matrix_size'])
                    multi_analysis = complexity_analyzer.analyze_multi(kwargs['matrix_size'], kwargs.get('num_threads', 4))
                elif 'iterations' in kwargs:
                    mono_analysis = complexity_analyzer.analyze_mono(kwargs['iterations'])
                    multi_analysis = complexity_analyzer.analyze_multi(kwargs['iterations'], kwargs.get('num_threads', 4))
                elif 'array_size' in kwargs:
                    mono_analysis = complexity_analyzer.analyze_mono(kwargs['array_size'])
                    multi_analysis = complexity_analyzer.analyze_multi(kwargs['array_size'], kwargs.get('num_threads', 4))
                else:
                    mono_analysis = None
                    multi_analysis = None
                
                if mono_analysis and multi_analysis:
                    stats['complexity'] = {
                        'mono': mono_analysis['complexity'],
                        'multi': multi_analysis['complexity'],
                        'mono_estimated_time': mono_analysis['estimated_time_seconds'],
                        'multi_estimated_time': multi_analysis['estimated_time_seconds']
                    }
            except Exception as e:
                print(f"⚠️  Erreur lors de l'analyse de complexité: {e}")
        
        # Afficher le résumé
        print(f"\n{'─'*60}")
        print(f"Résumé du benchmark: {task_name}")
        print(f"{'─'*60}")
        print(f"Temps MONO-thread:")
        print(f"  Moyenne: {stats['mono_time']['mean']:.4f}s")
        print(f"  Écart-type: {stats['mono_time']['std']:.4f}s")
        print(f"  Min: {stats['mono_time']['min']:.4f}s")
        print(f"  Max: {stats['mono_time']['max']:.4f}s")
        print(f"\nTemps MULTI-thread:")
        print(f"  Moyenne: {stats['multi_time']['mean']:.4f}s")
        print(f"  Écart-type: {stats['multi_time']['std']:.4f}s")
        print(f"  Min: {stats['multi_time']['min']:.4f}s")
        print(f"  Max: {stats['multi_time']['max']:.4f}s")
        print(f"\nSpeedup:")
        print(f"  Moyenne: {stats['speedup']['mean']:.2f}x")
        print(f"  Écart-type: {stats['speedup']['std']:.2f}x")
        print(f"  Min: {stats['speedup']['min']:.2f}x")
        print(f"  Max: {stats['speedup']['max']:.2f}x")
        
        if 'complexity' in stats:
            print(f"\nComplexité:")
            print(f"  MONO: {stats['complexity']['mono']}")
            print(f"  MULTI: {stats['complexity']['multi']}")
            print(f"  Temps estimé MONO: {stats['complexity']['mono_estimated_time']:.4f}s")
            print(f"  Temps estimé MULTI: {stats['complexity']['multi_estimated_time']:.4f}s")
            print(f"  Erreur relative MONO: {abs(stats['mono_time']['mean'] - stats['complexity']['mono_estimated_time']) / stats['mono_time']['mean'] * 100:.1f}%")
            print(f"  Erreur relative MULTI: {abs(stats['multi_time']['mean'] - stats['complexity']['multi_estimated_time']) / stats['multi_time']['mean'] * 100:.1f}%")
        
        self.results.append(stats)
        return stats
    
    def save_results(self, filename=None):
        """Sauvegarde les résultats dans un fichier JSON"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = RESULTS_DIR / f"benchmark_results_{timestamp}.json"
        else:
            filename = Path(filename)
        
        with open(filename, 'w') as f:
            json.dump(self.results, f, indent=2)
        
        print(f"\n✓ Résultats sauvegardés dans: {filename}")
        return filename
    
    def run_full_suite(self, num_threads=4):
        """Exécute une suite complète de benchmarks"""
        print("\n" + "="*60)
        print("SUITE DE BENCHMARKS COMPLÈTE")
        print("="*60)
        
        # Benchmark 1: Multiplication de matrices (petite)
        self.run_benchmark(
            run_comparison,
            "Multiplication de matrices (500x500)",
            MatrixComplexityAnalyzer,
            matrix_size=500,
            num_threads=num_threads
        )
        
        # Benchmark 2: Multiplication de matrices (moyenne)
        self.run_benchmark(
            run_comparison,
            "Multiplication de matrices (1000x1000)",
            MatrixComplexityAnalyzer,
            matrix_size=1000,
            num_threads=num_threads
        )
        
        # Benchmark 3: Multiplication de matrices (grande)
        self.run_benchmark(
            run_comparison,
            "Multiplication de matrices (1500x1500)",
            MatrixComplexityAnalyzer,
            matrix_size=1500,
            num_threads=num_threads
        )
        
        # Benchmark 4: Monte Carlo (petit)
        self.run_benchmark(
            run_monte_carlo_comparison,
            "Monte Carlo - Calcul de Pi (1M itérations)",
            MonteCarloComplexityAnalyzer,
            iterations=1000000,
            num_threads=num_threads
        )
        
        # Benchmark 5: Monte Carlo (moyen)
        self.run_benchmark(
            run_monte_carlo_comparison,
            "Monte Carlo - Calcul de Pi (10M itérations)",
            MonteCarloComplexityAnalyzer,
            iterations=10000000,
            num_threads=num_threads
        )
        
        # Benchmark 6: Statistiques (petit)
        self.run_benchmark(
            run_statistics_comparison,
            "Calculs statistiques (500K éléments)",
            StatisticsComplexityAnalyzer,
            array_size=500000,
            num_threads=num_threads
        )
        
        # Benchmark 7: Statistiques (grand)
        self.run_benchmark(
            run_statistics_comparison,
            "Calculs statistiques (1M éléments)",
            StatisticsComplexityAnalyzer,
            array_size=1000000,
            num_threads=num_threads
        )
        
        # Sauvegarder tous les résultats
        self.save_results()
        
        return self.results


def main():
    """Point d'entrée pour les benchmarks"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Exécute des benchmarks automatisés')
    parser.add_argument('--runs', type=int, default=10, help='Nombre d\'exécutions par benchmark')
    parser.add_argument('--threads', type=int, default=4, help='Nombre de threads/processus')
    parser.add_argument('--task', type=str, choices=['matrix', 'monte_carlo', 'statistics', 'all'],
                       default='all', help='Type de tâche à benchmarker')
    
    args = parser.parse_args()
    
    suite = BenchmarkSuite(num_runs=args.runs)
    
    if args.task == 'all':
        suite.run_full_suite(num_threads=args.threads)
    elif args.task == 'matrix':
        suite.run_benchmark(
            run_comparison,
            "Multiplication de matrices",
            MatrixComplexityAnalyzer,
            matrix_size=1000,
            num_threads=args.threads
        )
        suite.save_results()
    elif args.task == 'monte_carlo':
        suite.run_benchmark(
            run_monte_carlo_comparison,
            "Monte Carlo - Calcul de Pi",
            MonteCarloComplexityAnalyzer,
            iterations=10000000,
            num_threads=args.threads
        )
        suite.save_results()
    elif args.task == 'statistics':
        suite.run_benchmark(
            run_statistics_comparison,
            "Calculs statistiques",
            StatisticsComplexityAnalyzer,
            array_size=1000000,
            num_threads=args.threads
        )
        suite.save_results()


if __name__ == "__main__":
    main()
