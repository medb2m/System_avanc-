#!/usr/bin/env python3
"""
Script de benchmark pour trouver la configuration optimale
Teste différentes configurations de threads/processus pour s'approcher du speedup théorique
"""
import sys
import os
import time
import json
import subprocess
import psutil
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import numpy as np

# Ajouter le répertoire parent au path pour les imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn
from rich.panel import Panel
from rich import box

from calculator import (
    matrix_multiply_mono,
    matrix_multiply_multi,
    run_comparison
)
from complexity import MatrixComplexityAnalyzer

console = Console()


class BenchmarkOptimizer:
    """Optimiseur de benchmark pour trouver la meilleure configuration"""
    
    def __init__(self):
        self.cpu_count = psutil.cpu_count(logical=False)  # Cœurs physiques
        self.cpu_count_logical = psutil.cpu_count(logical=True)  # Cœurs logiques (avec hyperthreading)
        self.results = []
        
    def get_optimal_configurations(self, matrix_size: int, task_type: str = "matrix") -> List[Dict]:
        """Génère une liste de configurations optimales à tester"""
        configs = []
        
        if task_type == "matrix":
            # Configurations à tester pour multiplication de matrices
            # 1. Mono-thread (baseline)
            configs.append({
                'name': 'MONO',
                'num_processes': 1,
                'num_threads': 1,
                'threads_per_process': 1,
                'total_threads': 1,
                'hybrid': False
            })
            
            # 2. Multi-thread pur (1 processus, N threads)
            for num_threads in [2, 4, 6, 8, self.cpu_count, self.cpu_count_logical]:
                if num_threads <= self.cpu_count_logical:
                    configs.append({
                        'name': f'MULTI-{num_threads}T',
                        'num_processes': 1,
                        'num_threads': num_threads,
                        'threads_per_process': num_threads,
                        'total_threads': num_threads,
                        'hybrid': False
                    })
            
            # 3. Multi-processus pur (N processus, 1 thread chacun)
            for num_processes in [2, 4, 6, 8, self.cpu_count]:
                if num_processes <= self.cpu_count:
                    configs.append({
                        'name': f'MULTI-{num_processes}P',
                        'num_processes': num_processes,
                        'num_threads': num_processes,
                        'threads_per_process': 1,
                        'total_threads': num_processes,
                        'hybrid': False
                    })
            
            # 4. Mode hybride (processus × threads)
            # Tester différentes combinaisons qui utilisent tous les cœurs
            hybrid_configs = [
                (2, 2), (2, 4), (4, 2), (2, 3), (3, 2),
                (self.cpu_count // 2, 2), (2, self.cpu_count // 2),
            ]
            
            for num_proc, threads_per_proc in hybrid_configs:
                total = num_proc * threads_per_proc
                if total <= self.cpu_count_logical and num_proc <= self.cpu_count:
                    configs.append({
                        'name': f'HYBRID-{num_proc}P×{threads_per_proc}T',
                        'num_processes': num_proc,
                        'num_threads': total,
                        'threads_per_process': threads_per_proc,
                        'total_threads': total,
                        'hybrid': True
                    })
        
        return configs
    
    def benchmark_python_matrix(self, matrix_size: int, config: Dict) -> Dict:
        """Benchmark une configuration Python pour multiplication de matrices"""
        console.print(f"[cyan]Testing: {config['name']}[/cyan]")
        
        try:
            # Créer les matrices
            A = np.random.rand(matrix_size, matrix_size)
            B = np.random.rand(matrix_size, matrix_size)
            
            # Mesurer le temps mono-thread d'abord (si pas déjà fait)
            if config['name'] == 'MONO':
                start = time.time()
                C = matrix_multiply_mono(A, B)
                mono_time = time.time() - start
            else:
                # Utiliser le temps mono déjà mesuré
                mono_time = None
            
            # Mesurer le temps multi-thread/processus
            start = time.time()
            
            if config['hybrid']:
                C_multi = matrix_multiply_multi(
                    A, B,
                    num_threads=config['total_threads'],
                    num_processes=config['num_processes'],
                    threads_per_process=config['threads_per_process']
                )
            else:
                if config['num_processes'] > 1:
                    # Multi-processus
                    C_multi = matrix_multiply_multi(
                        A, B,
                        num_threads=config['num_processes'],
                        num_processes=config['num_processes'],
                        threads_per_process=1
                    )
                else:
                    # Multi-thread (inefficace en Python à cause du GIL)
                    C_multi = matrix_multiply_multi(
                        A, B,
                        num_threads=config['num_threads']
                    )
            
            multi_time = time.time() - start
            
            # Calculer le speedup si on a le temps mono
            speedup = None
            efficiency = None
            if mono_time:
                speedup = mono_time / multi_time if multi_time > 0 else 0
                efficiency = (speedup / config['total_threads']) * 100 if speedup else 0
            
            return {
                'config': config,
                'mono_time': mono_time,
                'multi_time': multi_time,
                'speedup': speedup,
                'efficiency': efficiency,
                'success': True,
                'error': None
            }
            
        except Exception as e:
            return {
                'config': config,
                'mono_time': None,
                'multi_time': None,
                'speedup': None,
                'efficiency': None,
                'success': False,
                'error': str(e)
            }
    
    def benchmark_c_matrix(self, matrix_size: int, config: Dict) -> Dict:
        """Benchmark une configuration C pour multiplication de matrices"""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        # Chercher les binaires dans plusieurs emplacements
        possible_paths = [
            os.path.join(base_dir, "c"),
            os.path.join(base_dir, "bin"),
            "./c",
            "./bin"
        ]
        
        calc_mono_path = None
        calc_multi_path = None
        calc_hybrid_path = None
        
        for base in possible_paths:
            mono = os.path.join(base, "calculator_mono")
            multi = os.path.join(base, "calculator_multi")
            hybrid = os.path.join(base, "calculator_hybrid")
            
            if not calc_mono_path and os.path.exists(mono) and os.access(mono, os.X_OK):
                calc_mono_path = mono
            if not calc_multi_path and os.path.exists(multi) and os.access(multi, os.X_OK):
                calc_multi_path = multi
            if not calc_hybrid_path and os.path.exists(hybrid) and os.access(hybrid, os.X_OK):
                calc_hybrid_path = hybrid
        
        try:
            mono_time = None
            multi_time = None
            
            # Mesurer mono-thread d'abord
            if config['name'] == 'MONO':
                if not calc_mono_path:
                    return {
                        'config': config,
                        'mono_time': None,
                        'multi_time': None,
                        'speedup': None,
                        'efficiency': None,
                        'success': False,
                        'error': 'calculator_mono not found'
                    }
                
                start = time.time()
                result = subprocess.run(
                    [calc_mono_path, str(matrix_size)],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    timeout=300
                )
                mono_time = time.time() - start
                if result.returncode != 0:
                    return {
                        'config': config,
                        'mono_time': None,
                        'multi_time': None,
                        'speedup': None,
                        'efficiency': None,
                        'success': False,
                        'error': result.stderr or 'Execution failed'
                    }
            
            # Mesurer multi-thread/processus
            if config['hybrid']:
                if not calc_hybrid_path:
                    return {
                        'config': config,
                        'mono_time': mono_time,
                        'multi_time': None,
                        'speedup': None,
                        'efficiency': None,
                        'success': False,
                        'error': 'calculator_hybrid not found'
                    }
                
                calc_path = calc_hybrid_path
                
                start = time.time()
                result = subprocess.run(
                    [calc_path, str(matrix_size), 
                     str(config['num_processes']), 
                     str(config['threads_per_process'])],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    timeout=300
                )
                multi_time = time.time() - start
                
                if result.returncode == 0:
                    try:
                        data = json.loads(result.stdout.strip())
                        multi_time = data.get('time', multi_time)
                    except:
                        pass
                else:
                    return {
                        'config': config,
                        'mono_time': mono_time,
                        'multi_time': None,
                        'speedup': None,
                        'efficiency': None,
                        'success': False,
                        'error': result.stderr
                    }
            else:
                if config['num_processes'] > 1:
                    # Multi-processus (utiliser multi avec threads=processes)
                    if not calc_multi_path:
                        return {
                            'config': config,
                            'mono_time': mono_time,
                            'multi_time': None,
                            'speedup': None,
                            'efficiency': None,
                            'success': False,
                            'error': 'calculator_multi not found'
                        }
                    
                    calc_path = calc_multi_path
                    
                    start = time.time()
                    result = subprocess.run(
                        [calc_path, str(matrix_size), str(config['num_processes'])],
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        text=True,
                        timeout=300
                    )
                    multi_time = time.time() - start
                    
                    if result.returncode == 0:
                        try:
                            data = json.loads(result.stdout.strip())
                            multi_time = data.get('time', multi_time)
                        except:
                            pass
                    else:
                        return {
                            'config': config,
                            'mono_time': mono_time,
                            'multi_time': None,
                            'speedup': None,
                            'efficiency': None,
                            'success': False,
                            'error': result.stderr
                        }
                else:
                    # Multi-thread
                    if not calc_multi_path:
                        return {
                            'config': config,
                            'mono_time': mono_time,
                            'multi_time': None,
                            'speedup': None,
                            'efficiency': None,
                            'success': False,
                            'error': 'calculator_multi not found'
                        }
                    
                    calc_path = calc_multi_path
                    
                    start = time.time()
                    result = subprocess.run(
                        [calc_path, str(matrix_size), str(config['num_threads'])],
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        text=True,
                        timeout=300
                    )
                    multi_time = time.time() - start
                    
                    if result.returncode == 0:
                        try:
                            data = json.loads(result.stdout.strip())
                            multi_time = data.get('time', multi_time)
                        except:
                            pass
                    else:
                        return {
                            'config': config,
                            'mono_time': mono_time,
                            'multi_time': None,
                            'speedup': None,
                            'efficiency': None,
                            'success': False,
                            'error': result.stderr
                        }
            
            # Calculer le speedup
            speedup = None
            efficiency = None
            if mono_time and multi_time:
                speedup = mono_time / multi_time if multi_time > 0 else 0
                efficiency = (speedup / config['total_threads']) * 100 if speedup else 0
            
            return {
                'config': config,
                'mono_time': mono_time,
                'multi_time': multi_time,
                'speedup': speedup,
                'efficiency': efficiency,
                'success': True,
                'error': None
            }
            
        except subprocess.TimeoutExpired:
            return {
                'config': config,
                'mono_time': mono_time,
                'multi_time': None,
                'speedup': None,
                'efficiency': None,
                'success': False,
                'error': 'Timeout'
            }
        except Exception as e:
            return {
                'config': config,
                'mono_time': mono_time,
                'multi_time': None,
                'speedup': None,
                'efficiency': None,
                'success': False,
                'error': str(e)
            }
    
    def run_benchmark(self, matrix_size: int, language: str = "python", task_type: str = "matrix"):
        """Exécute le benchmark complet"""
        console.print(f"\n[bold cyan]🚀 Benchmark Optimizer[/bold cyan]")
        console.print(f"Matrix size: {matrix_size}x{matrix_size}")
        console.print(f"Language: {language.upper()}")
        console.print(f"CPU cores (physical): {self.cpu_count}")
        console.print(f"CPU cores (logical): {self.cpu_count_logical}\n")
        
        # Générer les configurations
        configs = self.get_optimal_configurations(matrix_size, task_type)
        console.print(f"[green]Testing {len(configs)} configurations...[/green]\n")
        
        # Mesurer d'abord le temps mono-thread (baseline)
        mono_config = next((c for c in configs if c['name'] == 'MONO'), None)
        mono_time = None
        
        if mono_config:
            console.print("[cyan]Measuring MONO baseline...[/cyan]")
            if language.lower() == "python":
                result = self.benchmark_python_matrix(matrix_size, mono_config)
            else:
                result = self.benchmark_c_matrix(matrix_size, mono_config)
            
            if result['success'] and result['mono_time']:
                mono_time = result['mono_time']
                console.print(f"[green]✓ MONO baseline: {mono_time:.4f}s[/green]\n")
            else:
                console.print(f"[red]✗ MONO failed: {result.get('error', 'Unknown error')}[/red]\n")
                return
        
        if not mono_time:
            console.print("[red]Error: Could not measure MONO baseline[/red]")
            return
        
        # Tester toutes les configurations (sauf MONO qui est déjà fait)
        results = [result] if mono_config else []
        other_configs = [c for c in configs if c['name'] != 'MONO']
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=console
        ) as progress:
            task = progress.add_task("Benchmarking...", total=len(other_configs))
            
            for config in other_configs:
                if language.lower() == "python":
                    result = self.benchmark_python_matrix(matrix_size, config)
                else:
                    result = self.benchmark_c_matrix(matrix_size, config)
                
                # Utiliser le temps mono mesuré pour toutes les configurations
                if result['success'] and not result['mono_time']:
                    result['mono_time'] = mono_time
                    # Recalculer speedup et efficiency
                    if result['multi_time']:
                        result['speedup'] = mono_time / result['multi_time'] if result['multi_time'] > 0 else 0
                        result['efficiency'] = (result['speedup'] / config['total_threads']) * 100 if result['speedup'] else 0
                
                results.append(result)
                
                if result['success']:
                    if result['speedup']:
                        console.print(f"[green]✓ {config['name']}: {result['multi_time']:.4f}s (speedup: {result['speedup']:.2f}x)[/green]")
                    else:
                        console.print(f"[yellow]⚠ {config['name']}: {result['multi_time']:.4f}s (no speedup calculated)[/yellow]")
                else:
                    console.print(f"[red]✗ {config['name']} failed: {result.get('error', 'Unknown error')}[/red]")
                
                progress.update(task, advance=1)
        
        # Analyser les résultats
        self.analyze_results(results, matrix_size, language)
    
    def analyze_results(self, results: List[Dict], matrix_size: int, language: str):
        """Analyse les résultats et trouve la meilleure configuration"""
        console.print("\n" + "="*80 + "\n")
        console.print("[bold cyan]📊 Results Analysis[/bold cyan]\n")
        
        # Filtrer les résultats réussis
        successful_results = [r for r in results if r['success'] and r['speedup'] is not None]
        
        if not successful_results:
            console.print("[red]No successful results to analyze[/red]")
            return
        
        # Trouver le temps mono-thread
        mono_result = next((r for r in successful_results if r['config']['name'] == 'MONO'), None)
        if not mono_result:
            console.print("[yellow]Warning: No MONO baseline found[/yellow]")
            return
        
        mono_time = mono_result['mono_time']
        
        # Créer un tableau des résultats
        table = Table(title=f"Benchmark Results - {language.upper()}", box=box.ROUNDED)
        table.add_column("Configuration", style="cyan", no_wrap=True)
        table.add_column("Processes", justify="right", style="white")
        table.add_column("Threads/Proc", justify="right", style="white")
        table.add_column("Total Threads", justify="right", style="white")
        table.add_column("Time (s)", justify="right", style="yellow")
        table.add_column("Speedup", justify="right", style="green")
        table.add_column("Efficiency %", justify="right", style="magenta")
        table.add_column("Theoretical", justify="right", style="dim")
        
        # Exclure MONO des résultats pour le tableau (mais le garder pour référence)
        non_mono_results = [r for r in successful_results if r['config']['name'] != 'MONO']
        mono_result = [r for r in successful_results if r['config']['name'] == 'MONO']
        
        if not non_mono_results:
            console.print("[red]No multi-thread/process results to display[/red]")
            return
        
        # Trier par speedup décroissant (exclure MONO)
        non_mono_results.sort(key=lambda x: x['speedup'] if x['speedup'] else 0, reverse=True)
        
        # Ajouter MONO en premier pour référence
        if mono_result:
            mono = mono_result[0]
            table.add_row(
                "[dim]" + mono['config']['name'] + "[/dim]",
                "[dim]1[/dim]",
                "[dim]1[/dim]",
                "[dim]1[/dim]",
                f"[dim]{mono['mono_time']:.4f}[/dim]",
                "[dim]1.00x[/dim]",
                "[dim]100.0%[/dim]",
                "[dim]1.0x (100.0%)[/dim]"
            )
        
        for result in non_mono_results:
            config = result['config']
            speedup = result['speedup'] or 0
            efficiency = result['efficiency'] or 0
            multi_time = result['multi_time'] or 0
            
            # Calculer le speedup théorique
            theoretical_speedup = config['total_threads']
            theoretical_efficiency = (speedup / theoretical_speedup) * 100 if theoretical_speedup > 0 else 0
            
            # Style selon l'efficacité et le speedup
            if speedup > 1.0:
                if efficiency >= 80:
                    style = "bold green"
                elif efficiency >= 60:
                    style = "green"
                elif efficiency >= 40:
                    style = "yellow"
                else:
                    style = "red"
            else:
                style = "red"  # Speedup < 1.0 est mauvais
            
            table.add_row(
                config['name'],
                str(config['num_processes']),
                str(config['threads_per_process']),
                str(config['total_threads']),
                f"{multi_time:.4f}",
                f"[{style}]{speedup:.2f}x[/{style}]",
                f"[{style}]{efficiency:.1f}%[/{style}]",
                f"{theoretical_speedup:.1f}x ({theoretical_efficiency:.1f}%)"
            )
        
        console.print(table)
        
        # Trouver la meilleure configuration (exclure MONO)
        non_mono_results = [r for r in successful_results if r['config']['name'] != 'MONO' and r['speedup'] and r['speedup'] > 1.0]
        
        if not non_mono_results:
            console.print("[yellow]Warning: No configuration with speedup > 1.0 found[/yellow]")
            console.print("[yellow]This means multi-thread/process is not faster than mono-thread[/yellow]")
            return
        
        # Trier par speedup décroissant
        non_mono_results.sort(key=lambda x: x['speedup'], reverse=True)
        best = non_mono_results[0]
        best_config = best['config']
        
        console.print("\n" + "="*80 + "\n")
        console.print(Panel(
            f"[bold green]🏆 Best Configuration: {best_config['name']}[/bold green]\n\n"
            f"Processes: {best_config['num_processes']}\n"
            f"Threads per Process: {best_config['threads_per_process']}\n"
            f"Total Threads: {best_config['total_threads']}\n"
            f"Speedup: {best['speedup']:.2f}x\n"
            f"Efficiency: {best['efficiency']:.1f}%\n"
            f"Theoretical Speedup: {best_config['total_threads']:.1f}x\n"
            f"Theoretical Efficiency: {(best['speedup'] / best_config['total_threads'] * 100) if best_config['total_threads'] > 0 else 0:.1f}%",
            title="Winner",
            border_style="green"
        ))
        
        # Recommandations
        console.print("\n" + "="*80 + "\n")
        recommendations = []
        
        if best['efficiency'] < 50:
            recommendations.append("⚠️ Low efficiency detected. Consider:")
            recommendations.append("  - Checking for memory bandwidth bottlenecks")
            recommendations.append("  - Verifying CPU affinity settings")
            recommendations.append("  - Using smaller matrix sizes for better cache usage")
        
        if best_config['total_threads'] > self.cpu_count:
            recommendations.append(f"ℹ️ Using {best_config['total_threads']} threads on {self.cpu_count} cores")
            recommendations.append("  - Hyperthreading may help but efficiency will be lower")
        
        if best_config['hybrid']:
            recommendations.append("ℹ️ Hybrid mode (processes × threads) is optimal")
        elif best_config['num_processes'] > 1:
            recommendations.append("ℹ️ Multi-process mode is optimal")
        else:
            recommendations.append("ℹ️ Multi-thread mode is optimal")
        
        if recommendations:
            console.print(Panel(
                "\n".join(recommendations),
                title="Recommendations",
                border_style="blue"
            ))
        
        # Sauvegarder les résultats
        self.save_results(results, matrix_size, language, best)
    
    def save_results(self, results: List[Dict], matrix_size: int, language: str, best: Dict):
        """Sauvegarde les résultats dans un fichier JSON"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "benchmark_results")
        os.makedirs(results_dir, exist_ok=True)
        
        filename = os.path.join(results_dir, f"benchmark_{language}_{matrix_size}_{timestamp}.json")
        
        data = {
            'timestamp': timestamp,
            'matrix_size': matrix_size,
            'language': language,
            'cpu_count_physical': self.cpu_count,
            'cpu_count_logical': self.cpu_count_logical,
            'best_config': best['config'],
            'best_speedup': best['speedup'],
            'best_efficiency': best['efficiency'],
            'results': []
        }
        
        for result in results:
            if result['success']:
                data['results'].append({
                    'config': result['config'],
                    'mono_time': result['mono_time'],
                    'multi_time': result['multi_time'],
                    'speedup': result['speedup'],
                    'efficiency': result['efficiency']
                })
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        
        console.print(f"\n[green]✓ Results saved to: {filename}[/green]")


def main():
    """Point d'entrée principal"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Benchmark optimizer to find optimal thread/process configuration"
    )
    parser.add_argument(
        "--matrix-size",
        type=int,
        default=1000,
        help="Matrix size (default: 1000)"
    )
    parser.add_argument(
        "--language",
        choices=["python", "c"],
        default="python",
        help="Language to benchmark (default: python)"
    )
    parser.add_argument(
        "--task",
        choices=["matrix"],
        default="matrix",
        help="Task type (default: matrix)"
    )
    
    args = parser.parse_args()
    
    optimizer = BenchmarkOptimizer()
    optimizer.run_benchmark(args.matrix_size, args.language, args.task)


if __name__ == "__main__":
    main()
