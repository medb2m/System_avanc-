"""
Utilitaires pour benchmarks reproductibles
"""
import subprocess
import json
import time
import os
import statistics
import psutil
from typing import List, Dict, Tuple

class BenchmarkRunner:
    """Exécute des benchmarks reproductibles avec multiple runs"""
    
    def __init__(self, num_warmup_runs=1, num_benchmark_runs=3):
        """
        Args:
            num_warmup_runs: Nombre de runs de warm-up (non comptés)
            num_benchmark_runs: Nombre de runs pour le benchmark réel
        """
        self.num_warmup_runs = num_warmup_runs
        self.num_benchmark_runs = num_benchmark_runs
    
    def run_binary(self, binary_path: str, args: List[str]) -> Dict:
        """
        Exécute un binaire et retourne le résultat JSON
        
        Args:
            binary_path: Chemin vers le binaire
            args: Arguments en ligne de commande
            
        Returns:
            Dictionnaire avec les résultats (time, etc.)
        """
        cmd = [binary_path] + [str(arg) for arg in args]
        
        # Exécuter le processus
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        stdout, stderr = proc.communicate()
        
        if proc.returncode != 0:
            raise Exception(f"Erreur d'exécution: {stderr}")
        
        # Parser le JSON de sortie
        result = json.loads(stdout.strip())
        return result
    
    def benchmark_with_multiple_runs(
        self,
        binary_path: str,
        args: List[str],
        description: str = "Benchmark"
    ) -> Dict:
        """
        Exécute un benchmark avec warmup et multiple runs
        
        Args:
            binary_path: Chemin vers le binaire
            args: Arguments
            description: Description du benchmark
            
        Returns:
            Dictionnaire avec statistiques (median, mean, std, min, max, all_runs)
        """
        all_times = []
        all_results = []
        
        # Phase de warm-up
        for i in range(self.num_warmup_runs):
            try:
                result = self.run_binary(binary_path, args)
                # print(f"  Warm-up run {i+1}/{self.num_warmup_runs}: {result['time']:.4f}s")
            except Exception as e:
                print(f"  Erreur warm-up: {e}")
                return None
        
        # Petit délai entre warm-up et benchmark
        time.sleep(0.5)
        
        # Runs de benchmark réels
        for i in range(self.num_benchmark_runs):
            try:
                result = self.run_binary(binary_path, args)
                all_times.append(result['time'])
                all_results.append(result)
                # print(f"  Run {i+1}/{self.num_benchmark_runs}: {result['time']:.4f}s")
            except Exception as e:
                print(f"  Erreur run {i+1}: {e}")
                return None
        
        # Calculer les statistiques
        if not all_times:
            return None
        
        stats = {
            'median': statistics.median(all_times),
            'mean': statistics.mean(all_times),
            'std': statistics.stdev(all_times) if len(all_times) > 1 else 0.0,
            'min': min(all_times),
            'max': max(all_times),
            'all_runs': all_times,
            'all_results': all_results,
            'num_runs': len(all_times),
            # Coefficient de variation (std/mean) en pourcentage
            'cv_percent': (statistics.stdev(all_times) / statistics.mean(all_times) * 100) if len(all_times) > 1 and statistics.mean(all_times) > 0 else 0.0
        }
        
        return stats
    
    def run_comparison_benchmark(
        self,
        mono_binary: str,
        mono_args: List[str],
        multi_binary: str,
        multi_args: List[str]
    ) -> Dict:
        """
        Compare mono vs multi avec statistiques
        
        Returns:
            Dictionnaire avec mono_stats, multi_stats, speedup_stats, etc.
        """
        print(f"  Benchmarking MONO ({self.num_warmup_runs} warmup + {self.num_benchmark_runs} runs)...")
        mono_stats = self.benchmark_with_multiple_runs(mono_binary, mono_args, "MONO")
        
        if not mono_stats:
            return None
        
        print(f"  Benchmarking MULTI ({self.num_warmup_runs} warmup + {self.num_benchmark_runs} runs)...")
        multi_stats = self.benchmark_with_multiple_runs(multi_binary, multi_args, "MULTI")
        
        if not multi_stats:
            return None
        
        # Calculer speedup pour chaque paire de runs
        speedups = []
        for mono_time, multi_time in zip(mono_stats['all_runs'], multi_stats['all_runs']):
            if multi_time > 0:
                speedups.append(mono_time / multi_time)
        
        # Stats de speedup
        speedup_stats = {
            'median': statistics.median(speedups) if speedups else 0.0,
            'mean': statistics.mean(speedups) if speedups else 0.0,
            'std': statistics.stdev(speedups) if len(speedups) > 1 else 0.0,
            'min': min(speedups) if speedups else 0.0,
            'max': max(speedups) if speedups else 0.0,
            'all_speedups': speedups
        }
        
        return {
            'mono': mono_stats,
            'multi': multi_stats,
            'speedup': speedup_stats,
            # Utiliser la médiane comme valeur de référence (plus robuste que la moyenne)
            'mono_time': mono_stats['median'],
            'multi_time': multi_stats['median'],
            'speedup_value': speedup_stats['median']
        }


def set_cpu_governor(governor='performance'):
    """
    Essaie de définir le gouverneur CPU (nécessite sudo)
    
    Args:
        governor: 'performance' ou 'powersave'
    """
    try:
        # Vérifier si on a les permissions
        cpu_path = '/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor'
        if os.path.exists(cpu_path):
            # Lire le gouverneur actuel
            with open(cpu_path, 'r') as f:
                current = f.read().strip()
            
            if current != governor:
                print(f"  Note: CPU governor actuel: {current}")
                print(f"  Recommandation: Exécuter 'sudo cpupower frequency-set -g performance'")
                print(f"                  pour des benchmarks plus reproductibles")
                return False
            else:
                print(f"  ✓ CPU governor: {governor}")
                return True
        else:
            print("  Note: Impossible de vérifier le CPU governor")
            return False
    except Exception as e:
        print(f"  Note: Impossible de vérifier le CPU governor: {e}")
        return False


def check_system_load():
    """
    Vérifie si le système est sous forte charge
    
    Returns:
        True si le système est calme, False sinon
    """
    cpu_percent = psutil.cpu_percent(interval=1)
    load_avg = os.getloadavg()[0]  # 1-minute load average
    num_cores = psutil.cpu_count()
    
    # Avertir si CPU > 20% ou load > 50% des cores
    if cpu_percent > 20:
        print(f"  ⚠️  CPU utilization élevée: {cpu_percent:.1f}%")
        print(f"     Fermez les applications en arrière-plan pour de meilleurs résultats")
        return False
    
    if load_avg > num_cores * 0.5:
        print(f"  ⚠️  Load average élevée: {load_avg:.2f} (cores: {num_cores})")
        return False
    
    print(f"  ✓ Système calme (CPU: {cpu_percent:.1f}%, Load: {load_avg:.2f})")
    return True


def print_benchmark_results(results: Dict, num_threads: int):
    """
    Affiche les résultats de benchmark de façon lisible
    """
    mono = results['mono']
    multi = results['multi']
    speedup = results['speedup']
    
    print("\n" + "="*70)
    print("RÉSULTATS DU BENCHMARK")
    print("="*70)
    
    print(f"\nMONO-THREAD:")
    print(f"  Médiane:  {mono['median']:.4f}s")
    print(f"  Moyenne:  {mono['mean']:.4f}s ± {mono['std']:.4f}s")
    print(f"  Min/Max:  {mono['min']:.4f}s / {mono['max']:.4f}s")
    print(f"  CV:       {mono['cv_percent']:.2f}%")
    
    print(f"\nMULTI-THREAD ({num_threads} threads):")
    print(f"  Médiane:  {multi['median']:.4f}s")
    print(f"  Moyenne:  {multi['mean']:.4f}s ± {multi['std']:.4f}s")
    print(f"  Min/Max:  {multi['min']:.4f}s / {multi['max']:.4f}s")
    print(f"  CV:       {multi['cv_percent']:.2f}%")
    
    print(f"\nSPEEDUP:")
    print(f"  Médiane:  {speedup['median']:.2f}x")
    print(f"  Moyenne:  {speedup['mean']:.2f}x ± {speedup['std']:.2f}x")
    print(f"  Min/Max:  {speedup['min']:.2f}x / {speedup['max']:.2f}x")
    
    efficiency = (speedup['median'] / num_threads) * 100
    print(f"\nEFFICACITÉ: {efficiency:.1f}%")
    
    # Indicateur de reproductibilité
    if mono['cv_percent'] < 2.0 and multi['cv_percent'] < 5.0:
        print("\n✓ Résultats TRÈS reproductibles (CV < 2%/5%)")
    elif mono['cv_percent'] < 5.0 and multi['cv_percent'] < 10.0:
        print("\n✓ Résultats reproductibles (CV < 5%/10%)")
    else:
        print(f"\n⚠️  Variabilité élevée - Considérez:")
        print(f"   - Fermer les applications en arrière-plan")
        print(f"   - Définir CPU governor à 'performance'")
        print(f"   - Augmenter le nombre de runs")
    
    print("="*70 + "\n")
