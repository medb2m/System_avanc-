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
        self._find_calculators()
    
    def _find_calculators(self):
        """Trouve les binaires C"""
        # Chercher dans plusieurs emplacements possibles
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        possible_paths = [
            os.path.join(base_dir, "c", "calculator_mono"),
            os.path.join(base_dir, "bin", "calculator_mono"),
            "./c/calculator_mono",
            "./bin/calculator_mono"
        ]
        
        for path in possible_paths:
            if os.path.exists(path) and os.access(path, os.X_OK):
                self.calc_mono_path = path
                break
        
        for path in possible_paths:
            multi_path = path.replace("calculator_mono", "calculator_multi")
            if os.path.exists(multi_path) and os.access(multi_path, os.X_OK):
                self.calc_multi_path = multi_path
                break
        
        if not self.calc_mono_path or not self.calc_multi_path:
            console.print("[red]❌ Erreur: Les calculatrices C n'ont pas été trouvées[/red]")
            console.print("[yellow]Compilez-les avec: cd c && make[/yellow]")
            sys.exit(1)
    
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
    
    def run_calculation_c(self, matrix_size=1000, num_threads=4):
        """Exécute un calcul avec les programmes C avec visualisation en temps réel"""
        self.add_to_history(f"Démarrage calcul C: matrice {matrix_size}x{matrix_size}, {num_threads} threads", "info")
        
        # Créer le visualiseur en temps réel
        visualizer_mono = RealtimeVisualizer(1, f"Matrice {matrix_size}x{matrix_size}", "MONO")
        visualizer_multi = RealtimeVisualizer(num_threads, f"Matrice {matrix_size}x{matrix_size}", "MULTI")
        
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
        
        try:
            # MONO-THREAD avec visualisation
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
            
            # Créer le layout pour la visualisation
            layout_mono = Layout()
            layout_mono.split_column(
                Layout(name="visualization", ratio=2),
                Layout(name="progress", ratio=1)
            )
            
            # Monitoring pendant l'exécution avec visualisation
            # Surveiller le processus mono C, pas le processus Python parent
            mono_process_c = None
            try:
                mono_process_c = psutil.Process(proc_mono.pid)
                mono_process_c.cpu_percent()  # Initialiser
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
            
            with Live(layout_mono, console=console, refresh_per_second=2, screen=False) as live_mono:
                while proc_mono.poll() is None:
                    elapsed = time.time() - start_mono
                    cpu_percent = 0.0
                    memory_mb = 0.0
                    
                    if mono_process_c:
                        try:
                            cpu_percent = mono_process_c.cpu_percent(interval=0.1)
                            memory_mb = mono_process_c.memory_info().rss / 1024 / 1024
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            pass
                    
                    timestamps_mono.append(elapsed)
                    cpu_samples_mono.append(cpu_percent if cpu_percent > 0 else 0)
                    memory_samples_mono.append(memory_mb)
                    
                    # Mettre à jour la visualisation
                    layout_mono["visualization"].update(visualizer_mono.create_layout())
                    layout_mono["progress"].update(progress_bar)
                    
                    # Estimation de progression basée sur le temps écoulé (assume max 30s pour estimation)
                    progress = 10 + min(40, int((elapsed / 30) * 40))
                    progress_bar.update(task_id, completed=progress, description=f"MONO (C): Calcul en cours... ({elapsed:.1f}s)")
                    live_mono.update(layout_mono)
                    time.sleep(0.2)
            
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
            
            # Créer le layout pour la visualisation multi-thread
            layout_multi = Layout()
            layout_multi.split_column(
                Layout(name="visualization", ratio=2),
                Layout(name="progress", ratio=1)
            )
            
            # Monitoring pendant l'exécution avec visualisation
            # Surveiller le processus multi C et ses threads, pas le processus Python parent
            multi_process_c = None
            try:
                multi_process_c = psutil.Process(proc_multi.pid)
                multi_process_c.cpu_percent()  # Initialiser
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
            
            with Live(layout_multi, console=console, refresh_per_second=2, screen=False) as live_multi:
                while proc_multi.poll() is None:
                    elapsed = time.time() - start_multi
                    cpu_percent = 0.0
                    memory_mb = 0.0
                    
                    if multi_process_c:
                        try:
                            # CPU du processus principal
                            cpu_percent = multi_process_c.cpu_percent(interval=0.1)
                            memory_mb = multi_process_c.memory_info().rss / 1024 / 1024
                            
                            # Note: Les threads dans un processus C sont gérés par le système,
                            # psutil peut voir les threads mais ils partagent le même PID
                            # Le CPU% du processus inclut déjà tous les threads
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            pass
                    
                    timestamps_multi.append(elapsed)
                    cpu_samples_multi.append(cpu_percent if cpu_percent > 0 else 0)
                    memory_samples_multi.append(memory_mb)
                    
                    # Mettre à jour la visualisation avec info des processus enfants
                    try:
                        # Monitorer les threads du processus C (approximation)
                        # Le processus C crée des threads pthread, on peut voir leur activité via CPU
                        visualizer_multi.thread_visualizer.update_from_processes(proc_multi.pid)
                    except:
                        pass
                    
                    layout_multi["visualization"].update(visualizer_multi.create_layout())
                    layout_multi["progress"].update(progress_bar)
                    
                    # Estimation de progression basée sur le temps écoulé (assume max 30s pour estimation)
                    progress = 55 + min(40, int((elapsed / 30) * 40))
                    progress_bar.update(task_id, completed=progress, description=f"MULTI (C): Calcul en cours... ({elapsed:.1f}s)")
                    live_multi.update(layout_multi)
                    time.sleep(0.2)
            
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
            "[yellow]4.[/yellow] Voir l'historique des exécutions\n"
            "[yellow]5.[/yellow] Quitter\n\n"
            "[dim]Note: Toutes les tâches supportent le mode hybride (processus × threads)[/dim]",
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
                f"[dim]Temps estimé MULTI: {complexity_info.get('multi_estimated_time', 0):.4f}s[/dim]",
                title="Complexité Algorithmique",
                border_style="blue"
            )
            console.print(complexity_panel)
            console.print("")
        
        # Exécuter le calcul
        return self.run_calculation_c(matrix_size, num_threads), complexity_info
    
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
            
            choice = input("\n[bold cyan]Votre choix: [/bold cyan]").strip()
            
            if choice == "1":
                try:
                    matrix_size = int(input("Taille de la matrice (défaut: 1000): ") or "1000")
                    
                    # Mode hybride ou simple
                    use_hybrid = input("Utiliser mode hybride (processus × threads)? (o/n, défaut: n): ").strip().lower()
                    
                    if use_hybrid == 'o' or use_hybrid == 'y':
                        num_processes = int(input("Nombre de processus (défaut: 2): ") or "2")
                        threads_per_process = int(input("Nombre de threads par processus (défaut: 4): ") or "4")
                        total_threads = num_processes * threads_per_process
                        
                        console.print(f"[cyan]Configuration: {num_processes} processus × {threads_per_process} threads = {total_threads} threads total[/cyan]")
                        console.print("\n")
                        results, complexity_info = self.run_calculation_hybrid_c(matrix_size, num_processes, threads_per_process)
                    else:
                        num_threads = int(input("Nombre de threads (défaut: 4): ") or "4")
                        console.print("\n")
                        results, complexity_info = self.run_calculation_with_complexity(matrix_size, num_threads)
                    
                    if results:
                        self.display_results(results, complexity_info)
                        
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
                    iterations = int(input("Nombre d'itérations (défaut: 10000000): ") or "10000000")
                    
                    use_hybrid = input("Utiliser mode hybride (processus × threads)? (o/n, défaut: n): ").strip().lower()
                    
                    if use_hybrid == 'o' or use_hybrid == 'y':
                        num_processes = int(input("Nombre de processus (défaut: 2): ") or "2")
                        threads_per_process = int(input("Nombre de threads par processus (défaut: 4): ") or "4")
                        total_threads = num_processes * threads_per_process
                        
                        console.print(f"[cyan]Configuration: {num_processes} processus × {threads_per_process} threads = {total_threads} threads total[/cyan]")
                        console.print("\n")
                        results, complexity_info = self.run_monte_carlo_hybrid_c(iterations, num_processes, threads_per_process)
                    else:
                        num_threads = int(input("Nombre de threads (défaut: 4): ") or "4")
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
                    array_size = int(input("Taille du tableau (défaut: 1000000): ") or "1000000")
                    
                    use_hybrid = input("Utiliser mode hybride (processus × threads)? (o/n, défaut: n): ").strip().lower()
                    
                    if use_hybrid == 'o' or use_hybrid == 'y':
                        num_processes = int(input("Nombre de processus (défaut: 2): ") or "2")
                        threads_per_process = int(input("Nombre de threads par processus (défaut: 4): ") or "4")
                        total_threads = num_processes * threads_per_process
                        
                        console.print(f"[cyan]Configuration: {num_processes} processus × {threads_per_process} threads = {total_threads} threads total[/cyan]")
                        console.print("\n")
                        results, complexity_info = self.run_statistics_hybrid_c(array_size, num_processes, threads_per_process)
                    else:
                        num_threads = int(input("Nombre de threads (défaut: 4): ") or "4")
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
            
            elif choice == "4":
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
            
            elif choice == "5":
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
            time_hybrid = hybrid_result['time']
            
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
            
            results['multi_time'] = float(time_hybrid)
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


def main():
    """Point d'entrée principal"""
    terminal = InteractiveTerminalC()
    terminal.interactive_menu()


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


if __name__ == "__main__":
    main()
