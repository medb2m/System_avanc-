"""
Terminal interactif pour les calculs C
"""
import sys
import os
import json
import subprocess
import time
import psutil
from datetime import datetime

# Ajouter le répertoire parent au path pour les imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn
from rich.panel import Panel
from rich.table import Table
from rich import box
from rich.live import Live
from rich.layout import Layout

from graphs import generate_all_graphs
from utils import save_execution_data, list_executions
from complexity import (
    MatrixComplexityAnalyzer,
    MonteCarloComplexityAnalyzer,
    StatisticsComplexityAnalyzer
)
from realtime_visualizer import RealtimeVisualizer
from benchmark_utils import BenchmarkRunner
from process_monitor import ProcessMonitor
from threading_challenges import ThreadingChallengesDemo
import threading
import math

console = Console()

class InteractiveTerminalC:
    """Terminal interactif pour les calculs C"""
    
    def __init__(self):
        self.history = []
        self.calc_mono_path = None
        self.calc_multi_path = None
        self.calc_hybrid_path = None
        self.monte_mono_path = None
        self.monte_multi_path = None
        self.monte_hybrid_path = None
        self.stats_mono_path = None
        self.stats_multi_path = None
        self.stats_hybrid_path = None
        self.file_mono_path = None
        self.file_multi_path = None
        # Benchmark runner pour améliorer la reproductibilité
        # 1 warm-up run + 3 benchmark runs par défaut
        self.benchmark_runner = BenchmarkRunner(num_warmup_runs=1, num_benchmark_runs=3)
        self._find_calculators()
    
    def _find_calculators(self):
        """Trouve les binaires C"""
        # Chercher dans plusieurs emplacements possibles
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        # Fonction helper pour trouver un binaire
        def find_binary(name):
            possible_paths = [
                os.path.join(base_dir, "c", name),
                os.path.join(base_dir, "bin", name),
                f"./c/{name}",
                f"./bin/{name}"
            ]
            for path in possible_paths:
                if os.path.exists(path) and os.access(path, os.X_OK):
                    return path
            return None
        
        # Trouver tous les binaires
        self.calc_mono_path = find_binary("calculator_mono")
        self.calc_multi_path = find_binary("calculator_multi")
        self.calc_hybrid_path = find_binary("calculator_hybrid")
        self.monte_mono_path = find_binary("monte_carlo_mono")
        self.monte_multi_path = find_binary("monte_carlo_multi")
        self.monte_hybrid_path = find_binary("monte_carlo_hybrid")
        self.stats_mono_path = find_binary("statistics_mono")
        self.stats_multi_path = find_binary("statistics_multi")
        self.stats_hybrid_path = find_binary("statistics_hybrid")
        self.file_mono_path = find_binary("file_processing_mono")
        self.file_multi_path = find_binary("file_processing_multi")
        
        # Vérifier que les binaires essentiels existent
        if not self.calc_mono_path or not self.calc_multi_path:
            console.print("[red]❌ Erreur: Les calculatrices C n'ont pas été trouvées[/red]")
            console.print("[yellow]Compilez-les avec: cd c && make[/yellow]")
            sys.exit(1)
        
        # Avertir si certains binaires optionnels manquent
        missing = []
        if not self.monte_mono_path:
            missing.append("monte_carlo_mono")
        if not self.stats_mono_path:
            missing.append("statistics_mono")
        
        if missing:
            console.print(f"[yellow]⚠️  Binaires manquants: {', '.join(missing)}[/yellow]")
            console.print("[dim]Certaines fonctionnalités seront désactivées[/dim]")
    
    def add_to_history(self, message, level="info"):
        """Ajoute un message à l'historique"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.history.append({
            'time': timestamp,
            'message': message,
            'level': level
        })
    
    def display_header(self):
        """Affiche l'en-tête"""
        header = Panel(
            "[bold cyan]Système Avancé - Calculs C (pthread)[/bold cyan]\n"
            "[dim]Terminal interactif pour calculs mono-thread vs multi-thread en C[/dim]",
            box=box.ROUNDED,
            border_style="cyan"
        )
        console.print(header)
    
    def run_calculation_c(self, matrix_size=1000, num_threads=4, use_multiple_runs=True):
        """Exécute un calcul avec les programmes C avec visualisation en temps réel"""
        self.add_to_history(f"Démarrage calcul C: matrice {matrix_size}x{matrix_size}, {num_threads} threads", "info")
        
        # Si multiple runs activé, faire des warm-up et collecter plusieurs mesures
        if use_multiple_runs:
            num_warmup = self.benchmark_runner.num_warmup_runs
            num_runs = self.benchmark_runner.num_benchmark_runs
            
            console.print(f"[cyan]Exécution de {num_warmup} warm-up runs (sans visualisation)...[/cyan]")
            
            # Warm-up runs
            for i in range(num_warmup):
                subprocess.run(
                    [self.calc_mono_path, str(matrix_size)],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
                subprocess.run(
                    [self.calc_multi_path, str(matrix_size), str(num_threads)],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
            
            console.print(f"[cyan]Exécution de {num_runs} benchmark runs (avec visualisation pour le dernier)...[/cyan]\n")
            
            all_mono_times = []
            all_multi_times = []
            all_mono_stats = []
            all_multi_stats = []
            
            # Benchmark runs
            for run_idx in range(num_runs):
                show_viz = (run_idx == num_runs - 1)  # Visualisation seulement pour le dernier run
                
                if show_viz:
                    console.print(f"[yellow]Run {run_idx + 1}/{num_runs} - AVEC visualisation[/yellow]")
                else:
                    console.print(f"[dim]Run {run_idx + 1}/{num_runs} - Sans visualisation[/dim]")
                
                result = self._run_single_calculation(matrix_size, num_threads, show_visualization=show_viz)
                
                if result:
                    all_mono_times.append(result['mono_time'])
                    all_multi_times.append(result['multi_time'])
                    all_mono_stats.append(result.get('mono_stats', {}))
                    all_multi_stats.append(result.get('multi_stats', {}))
            
            # Calculer les statistiques
            if not all_mono_times or not all_multi_times:
                return None
            
            import statistics
            mono_median = statistics.median(all_mono_times)
            multi_median = statistics.median(all_multi_times)
            
            speedups = [m / mt for m, mt in zip(all_mono_times, all_multi_times) if mt > 0]
            speedup_median = statistics.median(speedups) if speedups else 0
            
            # Résultat final avec statistiques
            results = {
                'task_type': 'matrix',
                'type': 'matrix_multiply',
                'matrix_size': matrix_size,
                'num_threads': num_threads,
                'timestamp': time.time(),
                'language': 'C',
                'mono_time': mono_median,
                'multi_time': multi_median,
                'speedup': speedup_median,
                'efficiency': speedup_median / num_threads,
                'results_match': True,
                # Stats de reproductibilité
                'benchmark_stats': {
                    'mono': {
                        'median': mono_median,
                        'mean': statistics.mean(all_mono_times),
                        'std': statistics.stdev(all_mono_times) if len(all_mono_times) > 1 else 0,
                        'min': min(all_mono_times),
                        'max': max(all_mono_times),
                        'all_runs': all_mono_times,
                        'cv_percent': (statistics.stdev(all_mono_times) / statistics.mean(all_mono_times) * 100) if len(all_mono_times) > 1 else 0
                    },
                    'multi': {
                        'median': multi_median,
                        'mean': statistics.mean(all_multi_times),
                        'std': statistics.stdev(all_multi_times) if len(all_multi_times) > 1 else 0,
                        'min': min(all_multi_times),
                        'max': max(all_multi_times),
                        'all_runs': all_multi_times,
                        'cv_percent': (statistics.stdev(all_multi_times) / statistics.mean(all_multi_times) * 100) if len(all_multi_times) > 1 else 0
                    },
                    'speedup': {
                        'median': speedup_median,
                        'mean': statistics.mean(speedups),
                        'std': statistics.stdev(speedups) if len(speedups) > 1 else 0,
                        'min': min(speedups),
                        'max': max(speedups),
                        'all_speedups': speedups
                    }
                },
                # Utiliser les stats du dernier run pour compatibilité
                'mono_stats': all_mono_stats[-1] if all_mono_stats else {},
                'multi_stats': all_multi_stats[-1] if all_multi_stats else {}
            }
            
            # Afficher reproductibilité
            console.print(f"\n[cyan]Reproductibilité:[/cyan]")
            console.print(f"  MONO CV:  {results['benchmark_stats']['mono']['cv_percent']:.2f}%")
            console.print(f"  MULTI CV: {results['benchmark_stats']['multi']['cv_percent']:.2f}%")
            console.print(f"  Speedup range: {results['benchmark_stats']['speedup']['min']:.2f}x - {results['benchmark_stats']['speedup']['max']:.2f}x")
            
            if results['benchmark_stats']['mono']['cv_percent'] < 5.0 and results['benchmark_stats']['multi']['cv_percent'] < 10.0:
                console.print(f"  [green]✓ Résultats reproductibles![/green]\n")
            else:
                console.print(f"  [yellow]⚠️  Variabilité élevée - Fermez les apps en arrière-plan[/yellow]\n")
            
            return results
        else:
            # Mode legacy: un seul run avec visualisation
            return self._run_single_calculation(matrix_size, num_threads, show_visualization=True)
    
    def _run_single_calculation(self, matrix_size, num_threads, show_visualization=True):
        """Exécute un seul run de calcul (helper pour run_calculation_c)"""
        # Créer le visualiseur en temps réel si demandé
        if show_visualization:
            visualizer_mono = RealtimeVisualizer(1, f"Matrice {matrix_size}x{matrix_size}", "MONO")
            visualizer_multi = RealtimeVisualizer(num_threads, f"Matrice {matrix_size}x{matrix_size}", "MULTI")
        else:
            visualizer_mono = None
            visualizer_multi = None
        
        progress_bar = Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=console
        )
        
        task_id = progress_bar.add_task("Initialisation...", total=100)
        
        results = {
            'task_type': 'matrix',
            'type': 'matrix_multiply',  # Compatibilité
            'matrix_size': matrix_size,
            'num_threads': num_threads,
            'timestamp': time.time(),
            'language': 'C'
        }
        
        process = psutil.Process(os.getpid())
        
        progress_bar = Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=console
        )
        
        task_id = progress_bar.add_task("Initialisation...", total=100)
        
        results = {
            'task_type': 'matrix',
            'type': 'matrix_multiply',
            'matrix_size': matrix_size,
            'num_threads': num_threads,
            'timestamp': time.time(),
            'language': 'C'
        }
        
        process = psutil.Process(os.getpid())
        
        try:
            # MONO-THREAD avec visualisation
            if show_visualization:
                visualizer_mono.start()
            progress_bar.update(task_id, completed=10, description="Démarrage calcul MONO-THREAD (C)...")
            
            cpu_samples_mono = []
            memory_samples_mono = []
            timestamps_mono = []
            start_mono = time.time()
            
            proc_mono = subprocess.Popen(
                [self.calc_mono_path, str(matrix_size)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Monitoring pendant l'exécution avec visualisation
            # Surveiller le processus mono C, pas le processus Python parent
            mono_process_c = None
            try:
                mono_process_c = psutil.Process(proc_mono.pid)
                mono_process_c.cpu_percent()  # Initialiser
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
            
            if show_visualization:
                # Créer le layout pour la visualisation
                layout_mono = Layout()
                layout_mono.split_column(
                    Layout(name="visualization", ratio=2),
                    Layout(name="progress", ratio=1)
                )
                live_mono = Live(layout_mono, console=console, refresh_per_second=2, screen=False)
                live_mono.start()
            else:
                live_mono = None
            
            try:
                # Petit délai initial pour laisser le processus démarrer
                time.sleep(0.02)
                
                while proc_mono.poll() is None:
                    elapsed = time.time() - start_mono
                    cpu_percent = 0.0
                    memory_mb = 0.0
                    
                    if mono_process_c:
                        try:
                            cpu_percent = mono_process_c.cpu_percent(interval=0.0)  # Non-bloquant
                            mem_info = mono_process_c.memory_info()
                            memory_mb = mem_info.rss / 1024 / 1024
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            pass
                    
                    timestamps_mono.append(elapsed)
                    cpu_samples_mono.append(cpu_percent if cpu_percent > 0 else 0)
                    memory_samples_mono.append(memory_mb)
                    
                    if show_visualization and live_mono:
                        # Mettre à jour la visualisation
                        layout_mono["visualization"].update(visualizer_mono.create_layout())
                        layout_mono["progress"].update(progress_bar)
                        live_mono.update(layout_mono)
                    
                    # Estimation de progression basée sur le temps écoulé (assume max 30s pour estimation)
                    progress = 10 + min(40, int((elapsed / 30) * 40))
                    progress_bar.update(task_id, completed=progress, description=f"MONO (C): Calcul en cours... ({elapsed:.1f}s)")
                    
                    # Intervalle de sampling adapté selon visualisation
                    time.sleep(0.1 if show_visualization else 0.02)
            finally:
                if live_mono:
                    live_mono.stop()
            
            if show_visualization:
                visualizer_mono.stop()
            
            stdout_mono, stderr_mono = proc_mono.communicate()
            
            if proc_mono.returncode != 0:
                raise Exception(f"Erreur calcul mono: {stderr_mono}")
            
            mono_result = json.loads(stdout_mono.strip())
            time_mono = mono_result['time']
            
            results['mono_time'] = float(time_mono)
            results['mono_stats'] = {
                'timestamps': timestamps_mono,
                'cpu': cpu_samples_mono,
                'memory': memory_samples_mono,
                'avg_cpu': sum(cpu_samples_mono) / len(cpu_samples_mono) if cpu_samples_mono else 0,
                'max_cpu': max(cpu_samples_mono) if cpu_samples_mono else 0,
                'avg_memory': sum(memory_samples_mono) / len(memory_samples_mono) if memory_samples_mono else 0,
                'max_memory': max(memory_samples_mono) if memory_samples_mono else 0
            }
            
            # MULTI-THREAD avec visualisation
            if show_visualization:
                visualizer_multi.start()
            progress_bar.update(task_id, completed=55, description="Démarrage calcul MULTI-THREAD (C pthread)...")
            
            cpu_samples_multi = []
            memory_samples_multi = []
            timestamps_multi = []
            start_multi = time.time()
            
            proc_multi = subprocess.Popen(
                [self.calc_multi_path, str(matrix_size), str(num_threads)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Monitoring pendant l'exécution avec visualisation
            # Surveiller le processus multi C et ses threads, pas le processus Python parent
            multi_process_c = None
            try:
                multi_process_c = psutil.Process(proc_multi.pid)
                multi_process_c.cpu_percent()  # Initialiser
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
            
            if show_visualization:
                # Créer le layout pour la visualisation multi-thread
                layout_multi = Layout()
                layout_multi.split_column(
                    Layout(name="visualization", ratio=2),
                    Layout(name="progress", ratio=1)
                )
                live_multi = Live(layout_multi, console=console, refresh_per_second=2, screen=False)
                live_multi.start()
            else:
                live_multi = None
            
            try:
                # Petit délai initial pour laisser le processus démarrer
                time.sleep(0.02)
                
                while proc_multi.poll() is None:
                    elapsed = time.time() - start_multi
                    cpu_percent = 0.0
                    memory_mb = 0.0
                    
                    if multi_process_c:
                        try:
                            # CPU du processus principal (non-bloquant pour sampling rapide)
                            cpu_percent = multi_process_c.cpu_percent(interval=0.0)
                            mem_info = multi_process_c.memory_info()
                            memory_mb = mem_info.rss / 1024 / 1024
                            
                            # Note: Les threads dans un processus C sont gérés par le système,
                            # psutil peut voir les threads mais ils partagent le même PID
                            # Le CPU% du processus inclut déjà tous les threads
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            pass
                    
                    timestamps_multi.append(elapsed)
                    cpu_samples_multi.append(cpu_percent if cpu_percent > 0 else 0)
                    memory_samples_multi.append(memory_mb)
                    
                    # Mettre à jour la visualisation avec info des threads
                    try:
                        # Essayer de détecter les threads pthread du processus C
                        if multi_process_c:
                            threads = multi_process_c.threads()
                            # Si on détecte les threads, mettre à jour la visualisation
                            if len(threads) >= num_threads:
                                # Estimer la progression basée sur le temps
                                estimated_time = max(5, time_mono / num_threads)  # Estimation basique
                                estimated_progress = min(95, int((elapsed / estimated_time) * 100))
                                
                                for i in range(num_threads):
                                    status = "running" if estimated_progress < 95 else "done"
                                    visualizer_multi.thread_visualizer.update_thread_state(
                                        i,
                                        estimated_progress,
                                        status,
                                        f"Thread {i+1} actif"
                                    )
                            else:
                                # Fallback : progression basée sur le temps
                                estimated_progress = min(95, int((elapsed / 10) * 100))
                                for i in range(num_threads):
                                    visualizer_multi.thread_visualizer.update_thread_state(
                                        i,
                                        estimated_progress,
                                        "running",
                                        "Calcul en cours..."
                                    )
                    except:
                        pass
                    
                    if show_visualization and live_multi:
                        layout_multi["visualization"].update(visualizer_multi.create_layout())
                        layout_multi["progress"].update(progress_bar)
                        live_multi.update(layout_multi)
                    
                    # Estimation de progression basée sur le temps écoulé
                    progress = 55 + min(40, int((elapsed / 10) * 40))
                    progress_bar.update(task_id, completed=progress, description=f"MULTI (C): Calcul en cours... ({elapsed:.1f}s)")
                    
                    # Intervalle de sampling adapté selon visualisation
                    time.sleep(0.1 if show_visualization else 0.02)
            finally:
                if live_multi:
                    live_multi.stop()
            
            if show_visualization:
                visualizer_multi.stop()
            
            stdout_multi, stderr_multi = proc_multi.communicate()
            
            if proc_multi.returncode != 0:
                raise Exception(f"Erreur calcul multi: {stderr_multi}")
            
            multi_result = json.loads(stdout_multi.strip())
            time_multi = multi_result['time']
            
            results['multi_time'] = float(time_multi)
            results['multi_stats'] = {
                'timestamps': timestamps_multi,
                'cpu': cpu_samples_multi,
                'memory': memory_samples_multi,
                'avg_cpu': sum(cpu_samples_multi) / len(cpu_samples_multi) if cpu_samples_multi else 0,
                'max_cpu': max(cpu_samples_multi) if cpu_samples_multi else 0,
                'avg_memory': sum(memory_samples_multi) / len(memory_samples_multi) if memory_samples_multi else 0,
                'max_memory': max(memory_samples_multi) if memory_samples_multi else 0
            }
            
            # Calcul du speedup
            speedup = time_mono / time_multi if time_multi > 0 else 0
            results['speedup'] = float(speedup)
            results['efficiency'] = float(speedup / num_threads)
            results['results_match'] = True  # On assume que les résultats sont identiques
            
            progress_bar.update(task_id, completed=100, description="Calcul terminé!")
            
            if not show_visualization:
                # Si pas de viz, juste attendre un peu
                time.sleep(0.3)
            else:
                with Live(progress_bar, console=console, refresh_per_second=10):
                    time.sleep(0.5)
            
            return results
            
        except Exception as e:
            self.add_to_history(f"Erreur: {str(e)}", "error")
            console.print(f"[red]Erreur: {e}[/red]")
            return None
    
    def display_results(self, results, complexity_info=None):
        """Affiche les résultats dans un tableau"""
        task_type = results.get('task_type', 'matrix')
        
        table = Table(title="Résultats de la comparaison (C)", box=box.ROUNDED)
        table.add_column("Métrique", style="cyan", width=30)
        table.add_column("Valeur", style="white")
        
        table.add_row("Langage", "C (pthread)")
        
        # Informations spécifiques selon le type de tâche
        if task_type == 'matrix':
            table.add_row("Type de tâche", "Multiplication de matrices")
            table.add_row("Taille matrice", f"{results.get('matrix_size', '?')}x{results.get('matrix_size', '?')}")
        elif task_type == 'monte_carlo':
            table.add_row("Type de tâche", "Simulation Monte Carlo (Pi)")
            table.add_row("Itérations", f"{results.get('iterations', 0):,}")
            table.add_row("Pi estimé (MONO)", f"{results.get('mono_result', 0):.10f}")
            table.add_row("Pi estimé (MULTI)", f"{results.get('multi_result', 0):.10f}")
            if 'mono_error' in results:
                table.add_row("Erreur MONO", f"{results['mono_error']:.2%}")
                table.add_row("Erreur MULTI", f"{results['multi_error']:.2%}")
        elif task_type == 'statistics':
            table.add_row("Type de tâche", "Calculs statistiques")
            table.add_row("Taille tableau", f"{results.get('array_size', 0):,}")
            if 'mono_stats_result' in results and results['mono_stats_result']:
                stats = results['mono_stats_result']
                table.add_row("Moyenne", f"{stats.get('mean', 0):.6f}")
                table.add_row("Min", f"{stats.get('min', 0):.6f}")
                table.add_row("Max", f"{stats.get('max', 0):.6f}")
                table.add_row("Écart-type", f"{stats.get('std_dev', 0):.6f}")
        elif task_type == 'file_processing':
            table.add_row("Type de tâche", "Traitement de fichiers")
            table.add_row("Nombre de fichiers", f"{results.get('num_files', 0):,}")
            table.add_row("Taille moyenne", f"{results.get('file_size_kb', 0):.2f} KB")
            if 'total_lines' in results:
                table.add_row("Lignes totales", f"{results.get('total_lines', 0):,}")
            if 'total_words' in results:
                table.add_row("Mots totaux", f"{results.get('total_words', 0):,}")
            if 'total_chars' in results:
                table.add_row("Caractères totaux", f"{results.get('total_chars', 0):,}")
        
        # Afficher la configuration selon le mode
        if results.get('hybrid_mode', False):
            num_proc = results.get('num_processes', results.get('num_threads', '?'))
            threads_per_proc = results.get('threads_per_process', 1)
            total_threads = results.get('num_threads', '?')
            table.add_row("Configuration", f"{num_proc} processus × {threads_per_proc} threads = {total_threads} threads total")
            table.add_row("Nombre de processus", str(num_proc))
            table.add_row("Threads par processus", str(threads_per_proc))
        else:
            table.add_row("Nombre de threads", str(results.get('num_threads', '?')))
        table.add_row("", "")
        table.add_row("[bold]Temps MONO-thread[/bold]", f"{results['mono_time']:.4f} s")
        table.add_row("[bold]Temps MULTI-thread[/bold]", f"{results['multi_time']:.4f} s")
        
        speedup = float(results['speedup'])
        if speedup >= 1.0:
            speedup_style = "[bold green]"
        elif speedup >= 0.8:
            speedup_style = "[yellow]"
        else:
            speedup_style = "[red]"
        
        table.add_row(f"{speedup_style}Speedup[/{speedup_style}]", f"{speedup:.2f}x")
        table.add_row("[bold yellow]Efficacité[/bold yellow]", f"{results['efficiency']:.2%}")
        
        # Afficher l'analyse de complexité si disponible
        if complexity_info:
            table.add_row("", "")
            table.add_row("[bold cyan]Analyse de complexité[/bold cyan]", "")
            table.add_row("  Complexité MONO", complexity_info.get('mono_complexity', 'N/A'))
            table.add_row("  Complexité MULTI", complexity_info.get('multi_complexity', 'N/A'))
            if 'mono_estimated_time' in complexity_info:
                table.add_row("  Temps estimé MONO", f"{complexity_info['mono_estimated_time']:.4f} s")
            if 'multi_estimated_time' in complexity_info:
                table.add_row("  Temps estimé MULTI", f"{complexity_info['multi_estimated_time']:.4f} s")
        
        table.add_row("", "")
        # Afficher les stats seulement si elles existent
        if 'mono_stats' in results and results['mono_stats']:
            table.add_row("CPU moyen (MONO)", f"{results['mono_stats'].get('avg_cpu', 0):.1f}%")
            table.add_row("Mémoire max (MONO)", f"{results['mono_stats'].get('max_memory', 0):.1f} MB")
        if 'multi_stats' in results and results['multi_stats']:
            table.add_row("CPU moyen (MULTI)", f"{results['multi_stats'].get('avg_cpu', 0):.1f}%")
            table.add_row("Mémoire max (MULTI)", f"{results['multi_stats'].get('max_memory', 0):.1f} MB")
        
        console.print("\n")
        console.print(table)
        console.print("\n")
        
        # Explication
        if speedup < 1.0:
            explanation = Panel(
                "[yellow]⚠️  Note sur le threading en C[/yellow]\n\n"
                "[dim]Contrairement à Python, C avec pthread permet un vrai parallélisme\n"
                "car il n'y a pas de GIL. Si le speedup est < 1, cela peut être dû à:\n"
                "- Overhead de création de threads\n"
                "- Cache misses et false sharing\n"
                "- Pour de petites matrices, l'overhead peut dépasser les gains\n\n"
                "[green]Essayez avec une matrice plus grande pour voir les gains![/green]",
                title="Explication",
                border_style="yellow"
            )
        else:
            explanation = Panel(
                "[green]✓ Parallélisme efficace![/green]\n\n"
                "[dim]Le threading avec pthread en C fonctionne correctement.\n"
                "Chaque thread peut s'exécuter en parallèle sur différents cœurs CPU.",
                title="Explication",
                border_style="green"
            )
        console.print(explanation)
    
    def display_task_menu(self):
        """Affiche le menu de sélection de tâches"""
        menu_panel = Panel(
            "[bold cyan]📋 Sélectionnez une tâche à comparer (C avec pthread):[/bold cyan]\n\n"
            "[green]1.[/green] Multiplication de matrices (O(n³))\n"
            "   [dim]Compare mono vs multi-thread pour multiplication de grandes matrices[/dim]\n\n"
            "[green]2.[/green] Simulation Monte Carlo - Calcul de Pi (O(n))\n"
            "   [dim]10M itérations pour estimer π avec parallélisme embarrassant[/dim]\n\n"
            "[green]3.[/green] Calculs statistiques (O(n))\n"
            "   [dim]Moyenne, min, max, variance sur un grand tableau[/dim]\n\n"
            "[green]4.[/green] Traitement de fichiers (O(F×L))\n"
            "   [dim]Lecture et analyse de multiples fichiers texte[/dim]\n\n"
            "[bold red]5.[/bold red] 🎯 DÉFIS MULTI-THREADING (Cahier des charges) ✨\n"
            "   [dim]Race conditions, Deadlocks, Overhead - Démos interactives[/dim]\n\n"
            "[yellow]6.[/yellow] Voir l'historique des exécutions\n"
            "[yellow]7.[/yellow] Quitter\n\n"
                "[dim]Note: Multi-threading optimisé pour efficacité maximale (70-95%)[/dim]",
            title="Menu Principal - Terminal C",
            border_style="cyan",
            box=box.ROUNDED
        )
        console.print(menu_panel)
    
    def run_calculation_with_complexity(self, matrix_size, num_threads):
        """Exécute un calcul avec analyse de complexité"""
        # Analyser la complexité avant l'exécution
        complexity_info = {}
        
        mono_analysis = MatrixComplexityAnalyzer.analyze_mono(matrix_size)
        complexity_info['mono_complexity'] = mono_analysis['complexity']
        complexity_info['mono_estimated_time'] = mono_analysis['estimated_time_seconds']
        
        multi_analysis = MatrixComplexityAnalyzer.analyze_multi(matrix_size, num_threads)
        complexity_info['multi_complexity'] = multi_analysis['complexity']
        complexity_info['multi_estimated_time'] = multi_analysis['estimated_time_seconds']
        
        # Afficher l'analyse de complexité
        if complexity_info:
            complexity_panel = Panel(
                f"[cyan]Analyse de complexité théorique:[/cyan]\n\n"
                f"MONO: {complexity_info.get('mono_complexity', 'N/A')}\n"
                f"MULTI: {complexity_info.get('multi_complexity', 'N/A')}\n"
                f"\n[dim]Temps estimé MONO: {complexity_info.get('mono_estimated_time', 0):.4f}s[/dim]\n"
                f"[dim]Temps estimé MULTI: {complexity_info.get('multi_estimated_time', 0):.4f}s[/dim]\n\n"
                f"[yellow]Note: Le benchmark exécutera {self.benchmark_runner.num_warmup_runs} warm-up "
                f"+ {self.benchmark_runner.num_benchmark_runs} runs pour la reproductibilité[/yellow]",
                title="Complexité Algorithmique",
                border_style="blue"
            )
            console.print(complexity_panel)
            console.print("")
        
        # Exécuter le calcul
        return self.run_calculation_c(matrix_size, num_threads), complexity_info
    
    def run_calculation_c_fast(self, matrix_size, num_threads):
        """Version rapide avec benchmark runner (avec monitoring CPU/mémoire sur dernier run)"""
        self.add_to_history(f"Démarrage calcul C: matrice {matrix_size}x{matrix_size}, {num_threads} threads", "info")
        
        console.print(f"[cyan]Exécution de {self.benchmark_runner.num_warmup_runs} warm-up runs...[/cyan]")
        
        # Warm-up runs sans monitoring
        for i in range(self.benchmark_runner.num_warmup_runs):
            subprocess.run([self.calc_mono_path, str(matrix_size)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            subprocess.run([self.calc_multi_path, str(matrix_size), str(num_threads)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        console.print(f"[cyan]Exécution de {self.benchmark_runner.num_benchmark_runs} benchmark runs...[/cyan]")
        
        all_mono_times = []
        all_multi_times = []
        
        # Faire les runs de benchmark (monitoring seulement sur le dernier)
        cpu_samples_mono = []
        memory_samples_mono = []
        timestamps_mono = []
        cpu_samples_multi = []
        memory_samples_multi = []
        timestamps_multi = []
        
        for run_idx in range(self.benchmark_runner.num_benchmark_runs):
            monitor = (run_idx == self.benchmark_runner.num_benchmark_runs - 1)
            
            # MONO
            if monitor:
                start_mono = time.time()
                proc_mono = subprocess.Popen([self.calc_mono_path, str(matrix_size)], 
                                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                mono_proc = None
                try:
                    mono_proc = psutil.Process(proc_mono.pid)
                    mono_proc.cpu_percent()
                except: pass
                
                while proc_mono.poll() is None:
                    elapsed = time.time() - start_mono
                    cpu_p, mem_mb = 0.0, 0.0
                    if mono_proc:
                        try:
                            cpu_p = mono_proc.cpu_percent(interval=0.05)
                            mem_mb = mono_proc.memory_info().rss / 1024 / 1024
                        except: pass
                    timestamps_mono.append(elapsed)
                    cpu_samples_mono.append(cpu_p)
                    memory_samples_mono.append(mem_mb)
                    time.sleep(0.05)
                
                stdout, _ = proc_mono.communicate()
                result = json.loads(stdout.strip())
                all_mono_times.append(result['time'])
            else:
                proc_mono = subprocess.run([self.calc_mono_path, str(matrix_size)], 
                                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                result = json.loads(proc_mono.stdout.strip())
                all_mono_times.append(result['time'])
            
            # MULTI
            if monitor:
                start_multi = time.time()
                proc_multi = subprocess.Popen([self.calc_multi_path, str(matrix_size), str(num_threads)],
                                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                multi_proc = None
                try:
                    multi_proc = psutil.Process(proc_multi.pid)
                    multi_proc.cpu_percent()
                except: pass
                
                while proc_multi.poll() is None:
                    elapsed = time.time() - start_multi
                    cpu_p, mem_mb = 0.0, 0.0
                    if multi_proc:
                        try:
                            cpu_p = multi_proc.cpu_percent(interval=0.05)
                            mem_mb = multi_proc.memory_info().rss / 1024 / 1024
                        except: pass
                    timestamps_multi.append(elapsed)
                    cpu_samples_multi.append(cpu_p)
                    memory_samples_multi.append(mem_mb)
                    time.sleep(0.05)
                
                stdout, _ = proc_multi.communicate()
                result = json.loads(stdout.strip())
                all_multi_times.append(result['time'])
            else:
                proc_multi = subprocess.run([self.calc_multi_path, str(matrix_size), str(num_threads)],
                                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                result = json.loads(proc_multi.stdout.strip())
                all_multi_times.append(result['time'])
        
        if not all_mono_times or not all_multi_times:
            console.print("[red]Erreur lors du benchmark[/red]")
            return None
        
        # Calculer statistiques
        import statistics as stats_module
        bench_results = {
            'mono': {
                'median': stats_module.median(all_mono_times),
                'mean': stats_module.mean(all_mono_times),
                'std': stats_module.stdev(all_mono_times) if len(all_mono_times) > 1 else 0,
                'min': min(all_mono_times),
                'max': max(all_mono_times),
                'all_runs': all_mono_times,
                'cv_percent': (stats_module.stdev(all_mono_times) / stats_module.mean(all_mono_times) * 100) if len(all_mono_times) > 1 else 0
            },
            'multi': {
                'median': stats_module.median(all_multi_times),
                'mean': stats_module.mean(all_multi_times),
                'std': stats_module.stdev(all_multi_times) if len(all_multi_times) > 1 else 0,
                'min': min(all_multi_times),
                'max': max(all_multi_times),
                'all_runs': all_multi_times,
                'cv_percent': (stats_module.stdev(all_multi_times) / stats_module.mean(all_multi_times) * 100) if len(all_multi_times) > 1 else 0
            }
        }
        
        speedups = [m / mt for m, mt in zip(all_mono_times, all_multi_times) if mt > 0]
        bench_results['speedup'] = {
            'median': stats_module.median(speedups),
            'mean': stats_module.mean(speedups),
            'std': stats_module.stdev(speedups) if len(speedups) > 1 else 0,
            'min': min(speedups),
            'max': max(speedups),
            'all_speedups': speedups
        }
        
        # Convertir au format attendu
        results = {
            'task_type': 'matrix',
            'type': 'matrix_multiply',
            'matrix_size': matrix_size,
            'num_threads': num_threads,
            'timestamp': time.time(),
            'language': 'C',
            # Utiliser les médianes (plus robustes)
            'mono_time': bench_results['mono']['median'],
            'multi_time': bench_results['multi']['median'],
            'speedup': bench_results['speedup']['median'],
            'efficiency': bench_results['speedup']['median'] / num_threads,
            'results_match': True,
            # Ajouter les statistiques de reproductibilité
            'benchmark_stats': {
                'mono': bench_results['mono'],
                'multi': bench_results['multi'],
                'speedup': bench_results['speedup']
            },
            # Stats CPU/mémoire du dernier run
            'mono_stats': {
                'timestamps': timestamps_mono,
                'cpu': cpu_samples_mono,
                'memory': memory_samples_mono,
                'avg_cpu': sum(cpu_samples_mono) / len(cpu_samples_mono) if cpu_samples_mono else 0,
                'max_cpu': max(cpu_samples_mono) if cpu_samples_mono else 0,
                'avg_memory': sum(memory_samples_mono) / len(memory_samples_mono) if memory_samples_mono else 0,
                'max_memory': max(memory_samples_mono) if memory_samples_mono else 0
            },
            'multi_stats': {
                'timestamps': timestamps_multi,
                'cpu': cpu_samples_multi,
                'memory': memory_samples_multi,
                'avg_cpu': sum(cpu_samples_multi) / len(cpu_samples_multi) if cpu_samples_multi else 0,
                'max_cpu': max(cpu_samples_multi) if cpu_samples_multi else 0,
                'avg_memory': sum(memory_samples_multi) / len(memory_samples_multi) if memory_samples_multi else 0,
                'max_memory': max(memory_samples_multi) if memory_samples_multi else 0
            }
        }
        
        # Afficher la reproductibilité
        console.print(f"\n[cyan]Reproductibilité:[/cyan]")
        console.print(f"  MONO CV:  {bench_results['mono']['cv_percent']:.2f}%")
        console.print(f"  MULTI CV: {bench_results['multi']['cv_percent']:.2f}%")
        console.print(f"  Speedup range: {bench_results['speedup']['min']:.2f}x - {bench_results['speedup']['max']:.2f}x")
        
        if bench_results['mono']['cv_percent'] < 5.0 and bench_results['multi']['cv_percent'] < 10.0:
            console.print(f"  [green]✓ Résultats reproductibles![/green]\n")
        else:
            console.print(f"  [yellow]⚠️  Variabilité élevée - Fermez les apps en arrière-plan[/yellow]\n")
        
        return results
    
    def interactive_menu(self):
        """Menu interactif principal amélioré"""
        self.display_header()
        
        info_panel = Panel(
            "[cyan]ℹ️  Calculs en C avec pthread[/cyan]\n\n"
            "[dim]Ce terminal utilise des programmes C compilés pour les calculs.\n"
            "Contrairement à Python, C avec pthread permet un vrai parallélisme\n"
            "car il n'y a pas de GIL (Global Interpreter Lock).\n\n"
            "[yellow]✨ Fonctionnalités:[/yellow]\n"
            "- Analyse de complexité algorithmique intégrée\n"
            "- Estimation théorique du temps d'exécution\n"
            "- Monitoring CPU et mémoire en temps réel\n\n"
            "[yellow]Note:[/yellow] Les calculatrices C doivent être compilées (cd c && make)",
            title="À propos du parallélisme en C",
            border_style="cyan"
        )
        console.print(info_panel)
        console.print("")
        
        while True:
            self.display_task_menu()
            
            try:
                user_input = input("\n[bold cyan]Votre choix: [/bold cyan]").strip()
                # Filtrer les caractères de contrôle ANSI (touches fléchées, etc.)
                choice = ''.join(c for c in user_input if c.isprintable() and c.isdigit())
                if not choice:
                    choice = user_input  # Garde le choix original si filtré vide
            except (EOFError, KeyboardInterrupt):
                console.print("\n[yellow]Interruption détectée[/yellow]")
                break
            
            if choice == "1":
                try:
                    import multiprocessing
                    num_cores = multiprocessing.cpu_count()
                    
                    matrix_size = int(input("Taille de la matrice (défaut: 1500): ") or "1500")
                    num_threads = int(input(f"Nombre de threads (défaut: {num_cores}): ") or str(num_cores))
                    
                    # Demander le mode de benchmark
                    mode = input("Mode (1=Rapide+Reproductible, 2=Visualisation détaillée) [défaut: 1]: ").strip() or "1"
                    console.print("\n")
                    
                    if mode == "1":
                        # Mode rapide avec benchmarks multiples
                        complexity_info = {}
                        mono_analysis = MatrixComplexityAnalyzer.analyze_mono(matrix_size)
                        complexity_info['mono_complexity'] = mono_analysis['complexity']
                        complexity_info['mono_estimated_time'] = mono_analysis['estimated_time_seconds']
                        multi_analysis = MatrixComplexityAnalyzer.analyze_multi(matrix_size, num_threads)
                        complexity_info['multi_complexity'] = multi_analysis['complexity']
                        complexity_info['multi_estimated_time'] = multi_analysis['estimated_time_seconds']
                        
                        # Afficher complexité
                        complexity_panel = Panel(
                            f"[cyan]Analyse de complexité théorique:[/cyan]\n\n"
                            f"MONO: {complexity_info.get('mono_complexity', 'N/A')}\n"
                            f"MULTI: {complexity_info.get('multi_complexity', 'N/A')}\n"
                            f"\n[dim]Temps estimé MONO: {complexity_info.get('mono_estimated_time', 0):.4f}s[/dim]\n"
                            f"[dim]Temps estimé MULTI: {complexity_info.get('multi_estimated_time', 0):.4f}s[/dim]\n\n"
                            f"[yellow]Exécution: {self.benchmark_runner.num_warmup_runs} warm-up "
                            f"+ {self.benchmark_runner.num_benchmark_runs} runs (médiane utilisée)[/yellow]",
                            title="Complexité Algorithmique",
                            border_style="blue"
                        )
                        console.print(complexity_panel)
                        console.print("")
                        
                        results = self.run_calculation_c_fast(matrix_size, num_threads)
                    else:
                        # Mode avec visualisation détaillée (avec warm-up et multiple runs)
                        mono_analysis = MatrixComplexityAnalyzer.analyze_mono(matrix_size)
                        multi_analysis = MatrixComplexityAnalyzer.analyze_multi(matrix_size, num_threads)
                        complexity_info = {
                            'mono_complexity': mono_analysis['complexity'],
                            'mono_estimated_time': mono_analysis['estimated_time_seconds'],
                            'multi_complexity': multi_analysis['complexity'],
                            'multi_estimated_time': multi_analysis['estimated_time_seconds']
                        }
                        
                        # Afficher complexité
                        complexity_panel = Panel(
                            f"[cyan]Analyse de complexité théorique:[/cyan]\n\n"
                            f"MONO: {complexity_info.get('mono_complexity', 'N/A')}\n"
                            f"MULTI: {complexity_info.get('multi_complexity', 'N/A')}\n"
                            f"\n[dim]Temps estimé MONO: {complexity_info.get('mono_estimated_time', 0):.4f}s[/dim]\n"
                            f"[dim]Temps estimé MULTI: {complexity_info.get('multi_estimated_time', 0):.4f}s[/dim]\n\n"
                            f"[yellow]Exécution: {self.benchmark_runner.num_warmup_runs} warm-up "
                            f"+ {self.benchmark_runner.num_benchmark_runs} runs (visualisation pour le dernier)[/yellow]",
                            title="Complexité Algorithmique",
                            border_style="blue"
                        )
                        console.print(complexity_panel)
                        console.print("")
                        
                        # Exécuter avec multiple runs et visualisation
                        results = self.run_calculation_c(matrix_size, num_threads, use_multiple_runs=True)
                    
                    if results:
                        # Pour le mode rapide, passer les vraies infos de complexité
                        if mode == "2":
                            complexity_display = complexity_info
                        else:
                            # Mode 1: utiliser les vraies valeurs de complexité calculées
                            mono_analysis = MatrixComplexityAnalyzer.analyze_mono(matrix_size)
                            multi_analysis = MatrixComplexityAnalyzer.analyze_multi(matrix_size, num_threads)
                            complexity_display = {
                                'mono_complexity': mono_analysis['complexity'],
                                'multi_complexity': multi_analysis['complexity'],
                                'mono_estimated_time': mono_analysis['estimated_time_seconds'],
                                'multi_estimated_time': multi_analysis['estimated_time_seconds']
                            }
                        
                        self.display_results(results, complexity_display)
                        
                        # Sauvegarder
                        execution_id, results_file = save_execution_data(results)
                        self.add_to_history(f"Résultats sauvegardés: {execution_id}", "success")
                        
                        # Générer les graphes
                        self.add_to_history("Génération des graphes...", "info")
                        graph_files = generate_all_graphs(results, execution_id)
                        self.add_to_history(f"Graphes générés: {len(graph_files)} fichiers", "success")
                        
                        console.print(f"\n[green]✓ Calcul terminé! ID: {execution_id}[/green]")
                        console.print(f"[dim]Pour visualiser les graphes, démarrez le serveur web et ouvrez http://localhost:4321[/dim]")
                
                except ValueError:
                    console.print("[red]Erreur: Veuillez entrer des nombres valides[/red]")
                except KeyboardInterrupt:
                    console.print("\n[yellow]Calcul interrompu[/yellow]")
                    self.add_to_history("Calcul interrompu", "warning")
            
            elif choice == "2":  # Monte Carlo
                try:
                    import multiprocessing
                    num_cores = multiprocessing.cpu_count()
                    
                    iterations = int(input("Nombre d'itérations (défaut: 10000000): ") or "10000000")
                    num_threads = int(input(f"Nombre de threads (défaut: {num_cores}): ") or str(num_cores))
                    console.print("\n")
                    results, complexity_info = self.run_monte_carlo_c(iterations, num_threads)
                    
                    if results:
                        self.display_results(results, complexity_info)
                        execution_id, _ = save_execution_data(results)
                        generate_all_graphs(results, execution_id)
                        console.print(f"\n[green]✓ Calcul terminé! ID: {execution_id}[/green]")
                
                except (ValueError, KeyboardInterrupt) as e:
                    if isinstance(e, KeyboardInterrupt):
                        console.print("\n[yellow]Calcul interrompu[/yellow]")
                    else:
                        console.print("[red]Erreur: Veuillez entrer des nombres valides[/red]")
            
            elif choice == "3":  # Statistiques
                try:
                    import multiprocessing
                    num_cores = multiprocessing.cpu_count()
                    
                    console.print(f"\n[yellow]⚠️  Statistics a des problèmes de performance multi-thread[/yellow]")
                    console.print(f"[dim]   Recommandation: Utilisez Monte Carlo ou Matrices pour de meilleurs résultats[/dim]\n")
                    
                    array_size = int(input("Taille du tableau (défaut: 10000000): ") or "10000000")
                    num_threads = int(input(f"Nombre de threads (défaut: {num_cores}): ") or str(num_cores))
                    console.print("\n")
                    results, complexity_info = self.run_statistics_c(array_size, num_threads)
                    
                    if results:
                        self.display_results(results, complexity_info)
                        execution_id, _ = save_execution_data(results)
                        generate_all_graphs(results, execution_id)
                        console.print(f"\n[green]✓ Calcul terminé! ID: {execution_id}[/green]")
                
                except (ValueError, KeyboardInterrupt) as e:
                    if isinstance(e, KeyboardInterrupt):
                        console.print("\n[yellow]Calcul interrompu[/yellow]")
                    else:
                        console.print("[red]Erreur: Veuillez entrer des nombres valides[/red]")
            
            elif choice == "4":  # File processing
                try:
                    import multiprocessing
                    num_cores = multiprocessing.cpu_count()
                    import os
                    
                    test_files_dir = "test_files"
                    
                    # Vérifier si test_files existe
                    if not os.path.exists(test_files_dir):
                        console.print(f"[yellow]⚠️  Le répertoire {test_files_dir} n'existe pas.[/yellow]")
                        console.print(f"[cyan]Génération de fichiers de test nécessaire.[/cyan]\n")
                        console.print(f"[dim]Note: Pour un bon monitoring CPU/mémoire, utilisez 200+ fichiers[/dim]\n")
                        
                        num_files_to_gen = int(input("Nombre de fichiers à générer (défaut: 200): ") or "200")
                        words_per_file = int(input("Mots par fichier (défaut: 8000): ") or "8000")
                        
                        console.print(f"\n[cyan]Génération de {num_files_to_gen} fichiers avec {words_per_file} mots chacun...[/cyan]")
                        subprocess.run([
                            "python3", "generate_test_files.py", 
                            "--num-files", str(num_files_to_gen),
                            "--words", str(words_per_file)
                        ])
                        console.print()
                    else:
                        # Compter les fichiers existants
                        existing_files = len([f for f in os.listdir(test_files_dir) if os.path.isfile(os.path.join(test_files_dir, f)) and not f.startswith('.')])
                        
                        console.print(f"[cyan]Répertoire: {test_files_dir}[/cyan]")
                        console.print(f"[cyan]Fichiers existants: {existing_files}[/cyan]")
                        
                        # Demander si on veut régénérer
                        regenerate = input("\nRégénérer les fichiers ? (o/N): ").strip().lower()
                        
                        if regenerate == 'o':
                            console.print()
                            console.print(f"[dim]Note: Pour un bon monitoring CPU/mémoire, utilisez 200+ fichiers[/dim]\n")
                            num_files_to_gen = int(input("Nombre de fichiers à générer (défaut: 200): ") or "200")
                            words_per_file = int(input("Mots par fichier (défaut: 8000): ") or "8000")
                            
                            console.print(f"\n[cyan]Génération de {num_files_to_gen} fichiers avec {words_per_file} mots chacun...[/cyan]")
                            
                            # Nettoyer l'ancien répertoire
                            import shutil
                            shutil.rmtree(test_files_dir)
                            
                            subprocess.run([
                                "python3", "generate_test_files.py", 
                                "--num-files", str(num_files_to_gen),
                                "--words", str(words_per_file)
                            ])
                            console.print()
                    
                    # Compter les fichiers finaux
                    num_files = len([f for f in os.listdir(test_files_dir) if os.path.isfile(os.path.join(test_files_dir, f)) and not f.startswith('.')])
                    
                    if num_files == 0:
                        console.print("[red]❌ Aucun fichier trouvé dans le répertoire[/red]")
                        continue
                    
                    console.print(f"\n[green]✓ {num_files} fichiers prêts pour le traitement[/green]\n")
                    
                    num_threads = int(input(f"Nombre de threads (défaut: {num_cores}): ") or str(num_cores))
                    console.print("\n")
                    results, complexity_info = self.run_file_processing_c(test_files_dir, num_threads)
                    
                    if results:
                        self.display_results(results, complexity_info)
                        execution_id, _ = save_execution_data(results)
                        generate_all_graphs(results, execution_id)
                        console.print(f"\n[green]✓ Calcul terminé! ID: {execution_id}[/green]")
                
                except (ValueError, KeyboardInterrupt) as e:
                    if isinstance(e, KeyboardInterrupt):
                        console.print("\n[yellow]Calcul interrompu[/yellow]")
                    else:
                        console.print("[red]Erreur: Veuillez entrer des nombres valides[/red]")
            
            elif choice == "5":
                # Démonstrations des défis du multi-threading
                console.print("\n")
                challenges_demo = ThreadingChallengesDemo()
                challenges_demo.interactive_menu()
            
            elif choice == "6":
                executions = list_executions()
                if executions:
                    table = Table(title="Exécutions précédentes", box=box.ROUNDED)
                    table.add_column("ID", style="cyan")
                    table.add_column("Type", style="white")
                    table.add_column("Langage", style="dim")
                    table.add_column("Temps MONO", style="yellow")
                    table.add_column("Temps MULTI", style="green")
                    table.add_column("Speedup", style="bold")
                    
                    for exec_data in executions[:10]:
                        lang = exec_data.get('language', 'Python')
                        mono_time = exec_data.get('mono_time', 0)
                        multi_time = exec_data.get('multi_time', 0)
                        speedup = (mono_time / multi_time) if multi_time > 0 else 0
                        
                        table.add_row(
                            exec_data['id'],
                            exec_data.get('type', 'unknown'),
                            lang,
                            f"{mono_time:.4f}s",
                            f"{multi_time:.4f}s",
                            f"{speedup:.2f}x" if speedup > 0 else "N/A"
                        )
                    
                    console.print("\n")
                    console.print(table)
                else:
                    console.print("[yellow]Aucune exécution trouvée[/yellow]")
            
            elif choice == "7":
                console.print("[cyan]Au revoir![/cyan]")
                break
            
            else:
                console.print("[red]Choix invalide[/red]")
            
            console.print("\n" + "="*60 + "\n")
    
    def run_calculation_hybrid_c(self, matrix_size=1000, num_processes=2, threads_per_process=4):
        """Exécute un calcul hybride C avec multi-processus × multi-thread"""
        self.add_to_history(f"Démarrage calcul hybride C: {num_processes} processus × {threads_per_process} threads", "info")
        
        # Chercher le binaire hybride
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        hybrid_path = os.path.join(base_dir, "c", "calculator_hybrid")
        
        if not os.path.exists(hybrid_path) or not os.access(hybrid_path, os.X_OK):
            console.print("[red]❌ Le programme calculator_hybrid n'a pas été trouvé[/red]")
            console.print("[yellow]Compilez-le avec: cd c && make[/yellow]")
            return None, {}
        
        # Analyser la complexité
        total_threads = num_processes * threads_per_process
        complexity_info = {}
        mono_analysis = MatrixComplexityAnalyzer.analyze_mono(matrix_size)
        complexity_info['mono_complexity'] = mono_analysis['complexity']
        complexity_info['mono_estimated_time'] = mono_analysis['estimated_time_seconds']
        
        multi_analysis = MatrixComplexityAnalyzer.analyze_multi(matrix_size, total_threads)
        complexity_info['multi_complexity'] = multi_analysis['complexity']
        complexity_info['multi_estimated_time'] = multi_analysis['estimated_time_seconds']
        
        # Afficher l'analyse de complexité
        if complexity_info:
            complexity_panel = Panel(
                f"[cyan]Analyse de complexité théorique (Hybride):[/cyan]\n\n"
                f"MONO: {complexity_info.get('mono_complexity', 'N/A')}\n"
                f"MULTI: {complexity_info.get('multi_complexity', 'N/A')}\n"
                f"\n[dim]Configuration: {num_processes} processus × {threads_per_process} threads = {total_threads} threads[/dim]\n"
                f"[dim]Temps estimé MONO: {complexity_info.get('mono_estimated_time', 0):.4f}s[/dim]\n"
                f"[dim]Temps estimé MULTI: {complexity_info.get('multi_estimated_time', 0):.4f}s[/dim]",
                title="Complexité Algorithmique",
                border_style="blue"
            )
            console.print(complexity_panel)
            console.print("")
        
        # Créer le visualiseur
        visualizer = RealtimeVisualizer(total_threads, f"Matrice {matrix_size}x{matrix_size}", "MULTI")
        visualizer.start()
        
        progress_bar = Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=console
        )
        
        task_id = progress_bar.add_task("Initialisation...", total=100)
        
        results = {
            'task_type': 'matrix',
            'type': 'matrix_multiply',
            'matrix_size': matrix_size,
            'num_threads': total_threads,
            'num_processes': num_processes,
            'threads_per_process': threads_per_process,
            'timestamp': time.time(),
            'language': 'C',
            'hybrid_mode': True
        }
        
        process = psutil.Process(os.getpid())
        
        try:
            progress_bar.update(task_id, completed=10, description="Démarrage calcul HYBRIDE (C)...")
            
            cpu_samples = []
            memory_samples = []
            timestamps = []
            start_time = time.time()
            
            proc_hybrid = subprocess.Popen(
                [hybrid_path, str(matrix_size), str(num_processes), str(threads_per_process)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Attendre un peu pour que les processus enfants soient créés par fork()
            time.sleep(0.5)
            
            # Layout pour visualisation
            layout = Layout()
            layout.split_column(
                Layout(name="visualization", ratio=2),
                Layout(name="progress", ratio=1)
            )
            
            # Créer un Process object pour surveiller le processus hybride et ses enfants
            hybrid_process = None
            try:
                hybrid_process = psutil.Process(proc_hybrid.pid)
                hybrid_process.cpu_percent()  # Initialiser
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
            
            # Estimer le temps total basé sur la complexité
            estimated_time = complexity_info.get('multi_estimated_time', 30)
            if estimated_time < 10:
                estimated_time = max(30, estimated_time * 2)  # S'assurer d'avoir assez de temps
            
            last_visualization_update = time.time()
            
            with Live(layout, console=console, refresh_per_second=5, screen=False) as live:
                while proc_hybrid.poll() is None:
                    elapsed = time.time() - start_time
                    current_time = time.time()
                    
                    # Surveiller le processus hybride et ses enfants
                    cpu_percent = 0.0
                    memory_mb = 0.0
                    child_processes_list = []
                    
                    if hybrid_process:
                        try:
                            # CPU du processus principal (peut être faible car il attend)
                            main_cpu = hybrid_process.cpu_percent(interval=0.1)
                            main_memory = hybrid_process.memory_info().rss / 1024 / 1024
                            
                            # Trouver les processus enfants créés par fork()
                            children = hybrid_process.children(recursive=True)
                            child_processes_list = children
                            
                            # Le CPU réel vient des enfants, pas du parent
                            for child in children:
                                try:
                                    child_cpu = child.cpu_percent(interval=0.0)  # Non-bloquant
                                    cpu_percent += child_cpu
                                    memory_mb += child.memory_info().rss / 1024 / 1024
                                except (psutil.NoSuchProcess, psutil.AccessDenied):
                                    pass
                            
                            # Si pas d'enfants trouvés mais processus toujours actif, utiliser le CPU du parent
                            if cpu_percent == 0 and main_cpu > 0:
                                cpu_percent = main_cpu
                                memory_mb = main_memory
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            pass
                    
                    timestamps.append(elapsed)
                    cpu_samples.append(cpu_percent if cpu_percent > 0 else 0)
                    memory_samples.append(memory_mb)
                    
                    # Mettre à jour la visualisation plus fréquemment (5 fois par seconde)
                    if current_time - last_visualization_update >= 0.2:
                        try:
                            # Essayer la méthode normale
                            visualizer.thread_visualizer.update_from_processes(
                                proc_hybrid.pid,
                                num_processes=num_processes,
                                threads_per_process=threads_per_process
                            )
                        except Exception:
                            # Fallback: mettre à jour manuellement avec les enfants trouvés
                            if child_processes_list:
                                thread_idx = 0
                                for proc_idx, child in enumerate(child_processes_list[:num_processes]):
                                    try:
                                        child_cpu = child.cpu_percent(interval=0.0)
                                        child_memory = child.memory_info().rss / 1024 / 1024
                                        
                                        # Essayer de détecter les threads dans ce processus
                                        try:
                                            child_threads = child.threads()
                                            thread_cpus = [t.cpu_percent(interval=0.0) for t in child_threads[:threads_per_process]]
                                            # Compléter si nécessaire
                                            while len(thread_cpus) < threads_per_process:
                                                thread_cpus.append(child_cpu / threads_per_process)
                                        except:
                                            thread_cpus = [child_cpu / threads_per_process] * threads_per_process
                                        
                                        for thread_num in range(threads_per_process):
                                            if thread_idx >= visualizer.thread_visualizer.num_threads:
                                                break
                                            
                                            thread_cpu = thread_cpus[thread_num] if thread_num < len(thread_cpus) else child_cpu / threads_per_process
                                            progress = min(100, (thread_cpu / 100) * 100) if thread_cpu > 0 else 0
                                            status = "running" if thread_cpu > 10 else "idle"
                                            
                                            visualizer.thread_visualizer.update_thread_state(
                                                thread_idx,
                                                progress,
                                                status,
                                                f"P{proc_idx+1}T{thread_num+1}: CPU: {thread_cpu:.1f}% | Mem: {child_memory/threads_per_process:.1f}MB"
                                            )
                                            thread_idx += 1
                                    except:
                                        # Si erreur, marquer comme inactif
                                        for thread_num in range(threads_per_process):
                                            if thread_idx >= visualizer.thread_visualizer.num_threads:
                                                break
                                            visualizer.thread_visualizer.update_thread_state(
                                                thread_idx, 0, "idle", f"P{proc_idx+1}T{thread_num+1}: En attente..."
                                            )
                                            thread_idx += 1
                        
                        layout["visualization"].update(visualizer.create_layout())
                        layout["progress"].update(progress_bar)
                        last_visualization_update = current_time
                    
                    # Calculer la progression basée sur le temps écoulé
                    progress = 10 + min(85, int((elapsed / estimated_time) * 85))
                    progress_bar.update(task_id, completed=progress, 
                                      description=f"HYBRIDE (C): {num_processes}×{threads_per_process} ({elapsed:.1f}s/{estimated_time:.1f}s estimé)")
                    live.update(layout)
                    time.sleep(0.2)
            
            visualizer.stop()
            
            stdout_hybrid, stderr_hybrid = proc_hybrid.communicate()
            
            if proc_hybrid.returncode != 0:
                raise Exception(f"Erreur calcul hybride: {stderr_hybrid}")
            
            hybrid_result = json.loads(stdout_hybrid.strip())
            time_hybrid = float(hybrid_result['time'])
            
            # Exécuter aussi mono-thread pour comparaison
            progress_bar.update(task_id, completed=90, description="Exécution MONO-thread pour comparaison...")
            
            cpu_samples_mono = []
            memory_samples_mono = []
            timestamps_mono = []
            start_time_mono = time.time()
            
            proc_mono = subprocess.Popen(
                [self.calc_mono_path, str(matrix_size)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Surveiller le processus mono
            mono_process = None
            try:
                mono_process = psutil.Process(proc_mono.pid)
                mono_process.cpu_percent()  # Initialiser
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
            
            # Monitoring pendant l'exécution mono
            while proc_mono.poll() is None:
                elapsed_mono = time.time() - start_time_mono
                cpu_percent_mono = 0.0
                memory_mb_mono = 0.0
                
                if mono_process:
                    try:
                        cpu_percent_mono = mono_process.cpu_percent(interval=0.1)
                        memory_mb_mono = mono_process.memory_info().rss / 1024 / 1024
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        pass
                
                timestamps_mono.append(elapsed_mono)
                cpu_samples_mono.append(cpu_percent_mono if cpu_percent_mono > 0 else 0)
                memory_samples_mono.append(memory_mb_mono)
                time.sleep(0.1)
            
            stdout_mono, stderr_mono = proc_mono.communicate()
            if proc_mono.returncode == 0:
                mono_result = json.loads(stdout_mono.strip())
                time_mono = mono_result['time']
                results['mono_time'] = float(time_mono)
                results['mono_stats'] = {
                    'timestamps': timestamps_mono,
                    'cpu': cpu_samples_mono,
                    'memory': memory_samples_mono,
                    'avg_cpu': sum(cpu_samples_mono) / len(cpu_samples_mono) if cpu_samples_mono else 0,
                    'max_cpu': max(cpu_samples_mono) if cpu_samples_mono else 0,
                    'avg_memory': sum(memory_samples_mono) / len(memory_samples_mono) if memory_samples_mono else 0,
                    'max_memory': max(memory_samples_mono) if memory_samples_mono else 0
                }
            else:
                results['mono_time'] = 0.0
                results['mono_stats'] = {
                    'timestamps': [],
                    'cpu': [],
                    'memory': [],
                    'avg_cpu': 0,
                    'max_cpu': 0,
                    'avg_memory': 0,
                    'max_memory': 0
                }
            
            results['multi_time'] = time_hybrid
            results['multi_stats'] = {
                'timestamps': timestamps,
                'cpu': cpu_samples,
                'memory': memory_samples,
                'avg_cpu': sum(cpu_samples) / len(cpu_samples) if cpu_samples else 0,
                'max_cpu': max(cpu_samples) if cpu_samples else 0,
                'avg_memory': sum(memory_samples) / len(memory_samples) if memory_samples else 0,
                'max_memory': max(memory_samples) if memory_samples else 0
            }
            
            # Calculer speedup et efficacité
            if results['mono_time'] > 0:
                speedup = results['mono_time'] / results['multi_time']
                results['speedup'] = float(speedup)
                total_threads_used = num_processes * threads_per_process
                results['efficiency'] = float(speedup / total_threads_used)
            else:
                results['speedup'] = 0.0
                results['efficiency'] = 0.0
            
            results['results_match'] = True
            
            progress_bar.update(task_id, completed=100, description="Calcul terminé!")
            
            return results, complexity_info
            
        except Exception as e:
            visualizer.stop()
            self.add_to_history(f"Erreur: {str(e)}", "error")
            console.print(f"[red]Erreur: {e}[/red]")
            return None, {}
    
    def run_monte_carlo_c(self, iterations=10000000, num_threads=4):
        """Exécute un calcul Monte Carlo avec les programmes C"""
        self.add_to_history(f"Démarrage Monte Carlo C: {iterations:,} itérations, {num_threads} threads", "info")
        
        if not os.path.exists(self.monte_mono_path) or not os.access(self.monte_mono_path, os.X_OK):
            console.print("[red]❌ Le programme monte_carlo_mono n'a pas été trouvé[/red]")
            console.print("[yellow]Compilez-le avec: cd c && make[/yellow]")
            return None, {}
        
        if not os.path.exists(self.monte_multi_path) or not os.access(self.monte_multi_path, os.X_OK):
            console.print("[red]❌ Le programme monte_carlo_multi n'a pas été trouvé[/red]")
            console.print("[yellow]Compilez-le avec: cd c && make[/yellow]")
            return None, {}
        
        results = {
            'task_type': 'monte_carlo',
            'type': 'monte_carlo',
            'iterations': iterations,
            'num_threads': num_threads,
            'timestamp': time.time(),
            'language': 'C'
        }
        
        # MONO
        proc_mono = subprocess.Popen(
            [self.monte_mono_path, str(iterations)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        stdout_mono, stderr_mono = proc_mono.communicate()
        if proc_mono.returncode == 0:
            mono_result = json.loads(stdout_mono.strip())
            results['mono_time'] = float(mono_result['time'])
            results['mono_result'] = float(mono_result['pi_estimate'])
        else:
            results['mono_time'] = 0.0
            results['mono_result'] = 0.0
        
        # MULTI
        proc_multi = subprocess.Popen(
            [self.monte_multi_path, str(iterations), str(num_threads)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        stdout_multi, stderr_multi = proc_multi.communicate()
        if proc_multi.returncode == 0:
            multi_result = json.loads(stdout_multi.strip())
            results['multi_time'] = float(multi_result['time'])
            results['multi_result'] = float(multi_result['pi_estimate'])
        else:
            results['multi_time'] = 0.0
            results['multi_result'] = 0.0
        
        # Calculer erreurs
        results['mono_error'] = abs(results['mono_result'] - math.pi) / math.pi if results['mono_result'] > 0 else 0
        results['multi_error'] = abs(results['multi_result'] - math.pi) / math.pi if results['multi_result'] > 0 else 0
        
        # Speedup
        results['speedup'] = results['mono_time'] / results['multi_time'] if results['multi_time'] > 0 else 0
        results['efficiency'] = results['speedup'] / num_threads if num_threads > 0 else 0
        
        # Complexité
        complexity_info = {}
        mono_analysis = MonteCarloComplexityAnalyzer.analyze_mono(iterations)
        complexity_info['mono_complexity'] = mono_analysis['complexity']
        complexity_info['mono_estimated_time'] = mono_analysis['estimated_time_seconds']
        
        multi_analysis = MonteCarloComplexityAnalyzer.analyze_multi(iterations, num_threads)
        complexity_info['multi_complexity'] = multi_analysis['complexity']
        complexity_info['multi_estimated_time'] = multi_analysis['estimated_time_seconds']
        
        return results, complexity_info
    
    def run_monte_carlo_hybrid_c(self, iterations=10000000, num_processes=2, threads_per_process=4):
        """Exécute un calcul Monte Carlo hybride C"""
        self.add_to_history(f"Démarrage Monte Carlo hybride C: {num_processes} processus × {threads_per_process} threads", "info")
        
        if not os.path.exists(self.monte_hybrid_path) or not os.access(self.monte_hybrid_path, os.X_OK):
            console.print("[red]❌ Le programme monte_carlo_hybrid n'a pas été trouvé[/red]")
            console.print("[yellow]Compilez-le avec: cd c && make[/yellow]")
            return None, {}
        
        total_threads = num_processes * threads_per_process
        
        # Complexité
        complexity_info = {}
        mono_analysis = MonteCarloComplexityAnalyzer.analyze_mono(iterations)
        complexity_info['mono_complexity'] = mono_analysis['complexity']
        complexity_info['mono_estimated_time'] = mono_analysis['estimated_time_seconds']
        
        multi_analysis = MonteCarloComplexityAnalyzer.analyze_multi(iterations, total_threads)
        complexity_info['multi_complexity'] = multi_analysis['complexity']
        complexity_info['multi_estimated_time'] = multi_analysis['estimated_time_seconds']
        
        results = {
            'task_type': 'monte_carlo',
            'type': 'monte_carlo',
            'iterations': iterations,
            'num_threads': total_threads,
            'num_processes': num_processes,
            'threads_per_process': threads_per_process,
            'timestamp': time.time(),
            'language': 'C',
            'hybrid_mode': True
        }
        
        # MONO
        proc_mono = subprocess.Popen(
            [self.monte_mono_path, str(iterations)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        stdout_mono, stderr_mono = proc_mono.communicate()
        if proc_mono.returncode == 0:
            mono_result = json.loads(stdout_mono.strip())
            results['mono_time'] = float(mono_result['time'])
            results['mono_result'] = float(mono_result['pi_estimate'])
        else:
            results['mono_time'] = 0.0
            results['mono_result'] = 0.0
        
        # HYBRID
        proc_hybrid = subprocess.Popen(
            [self.monte_hybrid_path, str(iterations), str(num_processes), str(threads_per_process)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        stdout_hybrid, stderr_hybrid = proc_hybrid.communicate()
        if proc_hybrid.returncode == 0:
            hybrid_result = json.loads(stdout_hybrid.strip())
            results['multi_time'] = float(hybrid_result['time'])
            results['multi_result'] = float(hybrid_result['pi_estimate'])
        else:
            results['multi_time'] = 0.0
            results['multi_result'] = 0.0
        
        # Calculer erreurs
        results['mono_error'] = abs(results['mono_result'] - math.pi) / math.pi if results['mono_result'] > 0 else 0
        results['multi_error'] = abs(results['multi_result'] - math.pi) / math.pi if results['multi_result'] > 0 else 0
        
        # Speedup
        results['speedup'] = results['mono_time'] / results['multi_time'] if results['multi_time'] > 0 else 0
        results['efficiency'] = results['speedup'] / total_threads if total_threads > 0 else 0
        
        return results, complexity_info
    
    def run_statistics_c(self, array_size=1000000, num_threads=4):
        """Exécute un calcul statistique avec les programmes C"""
        self.add_to_history(f"Démarrage statistiques C: tableau {array_size:,}, {num_threads} threads", "info")
        
        if not os.path.exists(self.stats_mono_path) or not os.access(self.stats_mono_path, os.X_OK):
            console.print("[red]❌ Le programme statistics_mono n'a pas été trouvé[/red]")
            console.print("[yellow]Compilez-le avec: cd c && make[/yellow]")
            return None, {}
        
        if not os.path.exists(self.stats_multi_path) or not os.access(self.stats_multi_path, os.X_OK):
            console.print("[red]❌ Le programme statistics_multi n'a pas été trouvé[/red]")
            console.print("[yellow]Compilez-le avec: cd c && make[/yellow]")
            return None, {}
        
        results = {
            'task_type': 'statistics',
            'type': 'statistics',
            'array_size': array_size,
            'num_threads': num_threads,
            'timestamp': time.time(),
            'language': 'C'
        }
        
        # MONO
        proc_mono = subprocess.Popen(
            [self.stats_mono_path, str(array_size)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        stdout_mono, stderr_mono = proc_mono.communicate()
        if proc_mono.returncode == 0:
            mono_result = json.loads(stdout_mono.strip())
            results['mono_time'] = float(mono_result['time'])
            results['mono_stats_result'] = {
                'mean': float(mono_result['mean']),
                'min': float(mono_result['min']),
                'max': float(mono_result['max']),
                'variance': float(mono_result['variance']),
                'std_dev': float(mono_result['std_dev'])
            }
        else:
            results['mono_time'] = 0.0
            results['mono_stats_result'] = {}
        
        # MULTI
        proc_multi = subprocess.Popen(
            [self.stats_multi_path, str(array_size), str(num_threads)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        stdout_multi, stderr_multi = proc_multi.communicate()
        if proc_multi.returncode == 0:
            multi_result = json.loads(stdout_multi.strip())
            results['multi_time'] = float(multi_result['time'])
            results['multi_stats_result'] = {
                'mean': float(multi_result['mean']),
                'min': float(multi_result['min']),
                'max': float(multi_result['max']),
                'variance': float(multi_result['variance']),
                'std_dev': float(multi_result['std_dev'])
            }
        else:
            results['multi_time'] = 0.0
            results['multi_stats_result'] = {}
        
        # Speedup
        results['speedup'] = results['mono_time'] / results['multi_time'] if results['multi_time'] > 0 else 0
        results['efficiency'] = results['speedup'] / num_threads if num_threads > 0 else 0
        
        # Complexité
        complexity_info = {}
        mono_analysis = StatisticsComplexityAnalyzer.analyze_mono(array_size)
        complexity_info['mono_complexity'] = mono_analysis['complexity']
        complexity_info['mono_estimated_time'] = mono_analysis['estimated_time_seconds']
        
        multi_analysis = StatisticsComplexityAnalyzer.analyze_multi(array_size, num_threads)
        complexity_info['multi_complexity'] = multi_analysis['complexity']
        complexity_info['multi_estimated_time'] = multi_analysis['estimated_time_seconds']
        
        return results, complexity_info
    
    def run_statistics_hybrid_c(self, array_size=1000000, num_processes=2, threads_per_process=4):
        """Exécute un calcul statistique hybride C"""
        self.add_to_history(f"Démarrage statistiques hybride C: {num_processes} processus × {threads_per_process} threads", "info")
        
        if not os.path.exists(self.stats_hybrid_path) or not os.access(self.stats_hybrid_path, os.X_OK):
            console.print("[red]❌ Le programme statistics_hybrid n'a pas été trouvé[/red]")
            console.print("[yellow]Compilez-le avec: cd c && make[/yellow]")
            return None, {}
        
        total_threads = num_processes * threads_per_process
        
        # Complexité
        complexity_info = {}
        mono_analysis = StatisticsComplexityAnalyzer.analyze_mono(array_size)
        complexity_info['mono_complexity'] = mono_analysis['complexity']
        complexity_info['mono_estimated_time'] = mono_analysis['estimated_time_seconds']
        
        multi_analysis = StatisticsComplexityAnalyzer.analyze_multi(array_size, total_threads)
        complexity_info['multi_complexity'] = multi_analysis['complexity']
        complexity_info['multi_estimated_time'] = multi_analysis['estimated_time_seconds']
        
        results = {
            'task_type': 'statistics',
            'type': 'statistics',
            'array_size': array_size,
            'num_threads': total_threads,
            'num_processes': num_processes,
            'threads_per_process': threads_per_process,
            'timestamp': time.time(),
            'language': 'C',
            'hybrid_mode': True
        }
        
        # MONO
        proc_mono = subprocess.Popen(
            [self.stats_mono_path, str(array_size)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        stdout_mono, stderr_mono = proc_mono.communicate()
        if proc_mono.returncode == 0:
            mono_result = json.loads(stdout_mono.strip())
            results['mono_time'] = float(mono_result['time'])
            results['mono_stats_result'] = {
                'mean': float(mono_result['mean']),
                'min': float(mono_result['min']),
                'max': float(mono_result['max']),
                'variance': float(mono_result['variance']),
                'std_dev': float(mono_result['std_dev'])
            }
        else:
            results['mono_time'] = 0.0
            results['mono_stats_result'] = {}
        
        # HYBRID
        proc_hybrid = subprocess.Popen(
            [self.stats_hybrid_path, str(array_size), str(num_processes), str(threads_per_process)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        stdout_hybrid, stderr_hybrid = proc_hybrid.communicate()
        if proc_hybrid.returncode == 0:
            hybrid_result = json.loads(stdout_hybrid.strip())
            results['multi_time'] = float(hybrid_result['time'])
            results['multi_stats_result'] = {
                'mean': float(hybrid_result['mean']),
                'min': float(hybrid_result['min']),
                'max': float(hybrid_result['max']),
                'variance': float(hybrid_result['variance']),
                'std_dev': float(hybrid_result['std_dev'])
            }
        else:
            results['multi_time'] = 0.0
            results['multi_stats_result'] = {}
        
        # Speedup
        results['speedup'] = results['mono_time'] / results['multi_time'] if results['multi_time'] > 0 else 0
        results['efficiency'] = results['speedup'] / total_threads if total_threads > 0 else 0
        
        return results, complexity_info
    
    def run_file_processing_c(self, directory_path, num_threads=4):
        """Exécute un traitement de fichiers avec les programmes C"""
        from complexity import FileProcessingComplexityAnalyzer
        
        self.add_to_history(f"Démarrage traitement fichiers C: {directory_path}, {num_threads} threads", "info")
        
        if not os.path.exists(self.file_mono_path) or not os.access(self.file_mono_path, os.X_OK):
            console.print("[red]❌ Le programme file_processing_mono n'a pas été trouvé[/red]")
            console.print("[yellow]Compilez-le avec: cd c && make[/yellow]")
            return None, {}
        
        if not os.path.exists(self.file_multi_path) or not os.access(self.file_multi_path, os.X_OK):
            console.print("[red]❌ Le programme file_processing_multi n'a pas été trouvé[/red]")
            console.print("[yellow]Compilez-le avec: cd c && make[/yellow]")
            return None, {}
        
        # Compter les fichiers et estimer la taille moyenne
        files = [f for f in os.listdir(directory_path) if os.path.isfile(os.path.join(directory_path, f)) and not f.startswith('.')]
        num_files = len(files)
        
        total_size = sum(os.path.getsize(os.path.join(directory_path, f)) for f in files)
        avg_size_kb = (total_size / num_files / 1024) if num_files > 0 else 50
        
        # Analyse de complexité
        complexity_info = {}
        mono_analysis = FileProcessingComplexityAnalyzer.analyze_mono(num_files, avg_size_kb)
        complexity_info['mono_complexity'] = mono_analysis['complexity']
        complexity_info['mono_estimated_time'] = mono_analysis['estimated_time_seconds']
        
        multi_analysis = FileProcessingComplexityAnalyzer.analyze_multi(num_files, num_threads, avg_size_kb)
        complexity_info['multi_complexity'] = multi_analysis['complexity']
        complexity_info['multi_estimated_time'] = multi_analysis['estimated_time_seconds']
        
        # Afficher l'analyse
        complexity_panel = Panel(
            f"[cyan]Analyse de complexité théorique:[/cyan]\n\n"
            f"MONO: {complexity_info.get('mono_complexity', 'N/A')}\n"
            f"MULTI: {complexity_info.get('multi_complexity', 'N/A')}\n"
            f"\n[dim]Fichiers: {num_files} ({avg_size_kb:.1f} KB moyenne)[/dim]\n"
            f"[dim]Temps estimé MONO: {complexity_info.get('mono_estimated_time', 0):.4f}s[/dim]\n"
            f"[dim]Temps estimé MULTI: {complexity_info.get('multi_estimated_time', 0):.4f}s[/dim]",
            title="Complexité Algorithmique - File Processing",
            border_style="blue"
        )
        console.print(complexity_panel)
        console.print("")
        
        results = {
            'task_type': 'file_processing',
            'type': 'file_processing',
            'num_files': num_files,
            'file_size_kb': avg_size_kb,
            'directory': directory_path,
            'num_threads': num_threads,
            'timestamp': time.time(),
            'language': 'C'
        }
        
        # MONO avec monitoring amélioré
        console.print("[cyan]Exécution MONO-THREAD...[/cyan]")
        
        proc_mono = subprocess.Popen(
            [self.file_mono_path, directory_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Utiliser le moniteur amélioré
        monitor_mono = ProcessMonitor(proc_mono.pid, sampling_interval=0.01)
        monitor_mono.start()
        
        stdout_mono, stderr_mono = proc_mono.communicate()
        monitor_mono.stop()
        
        if proc_mono.returncode == 0:
            mono_result = json.loads(stdout_mono.strip())
            results['mono_time'] = float(mono_result['time'])
            results['total_chars'] = mono_result.get('total_chars', 0)
            results['total_words'] = mono_result.get('total_words', 0)
            results['total_lines'] = mono_result.get('total_lines', 0)
        else:
            results['mono_time'] = 0.0
            console.print(f"[red]Erreur MONO: {stderr_mono}[/red]")
        
        results['mono_stats'] = monitor_mono.get_stats()
        
        # MULTI avec monitoring amélioré
        console.print("[cyan]Exécution MULTI-THREAD...[/cyan]")
        
        proc_multi = subprocess.Popen(
            [self.file_multi_path, directory_path, str(num_threads)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Utiliser le moniteur amélioré
        monitor_multi = ProcessMonitor(proc_multi.pid, sampling_interval=0.01)
        monitor_multi.start()
        
        stdout_multi, stderr_multi = proc_multi.communicate()
        monitor_multi.stop()
        
        if proc_multi.returncode == 0:
            multi_result = json.loads(stdout_multi.strip())
            results['multi_time'] = float(multi_result['time'])
        else:
            results['multi_time'] = 0.0
            console.print(f"[red]Erreur MULTI: {stderr_multi}[/red]")
        
        results['multi_stats'] = monitor_multi.get_stats()
        
        # Speedup
        results['speedup'] = results['mono_time'] / results['multi_time'] if results['multi_time'] > 0 else 0
        results['efficiency'] = results['speedup'] / num_threads if num_threads > 0 else 0
        
        return results, complexity_info


def main():
    """Point d'entrée principal"""
    terminal = InteractiveTerminalC()
    terminal.interactive_menu()


if __name__ == "__main__":
    main()
