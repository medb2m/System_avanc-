"""
Terminal interactif avec progress bars et historique
"""
import sys
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn
from rich.panel import Panel
from rich.table import Table
from rich.layout import Layout
from rich.live import Live
from rich.text import Text
from rich import box
import time
from datetime import datetime

import sys
import os
# Ajouter le répertoire parent au path pour les imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from calculator import (
    run_comparison, 
    run_monte_carlo_comparison,
    run_statistics_comparison,
    run_file_processing_comparison
)
from graphs import generate_all_graphs
from utils import save_execution_data, list_executions
from complexity import (
    MatrixComplexityAnalyzer,
    MonteCarloComplexityAnalyzer,
    StatisticsComplexityAnalyzer
)
from realtime_visualizer import RealtimeVisualizer
import multiprocessing as mp
import threading

console = Console()

class InteractiveTerminal:
    """Terminal interactif pour les calculs"""
    
    def __init__(self):
        self.history = []
        self.current_progress = 0
        self.current_description = ""
    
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
            "[bold cyan]Système Avancé - Comparaison Mono-thread vs Multi-thread[/bold cyan]\n"
            "[dim]Calcul scientifique interactif avec visualisation en temps réel[/dim]",
            box=box.ROUNDED,
            border_style="cyan"
        )
        console.print(header)
    
    def display_history(self):
        """Affiche l'historique des opérations"""
        if not self.history:
            return
        
        table = Table(title="Historique des opérations", box=box.ROUNDED, show_header=True)
        table.add_column("Heure", style="dim", width=10)
        table.add_column("Message", style="white")
        
        # Afficher les 10 derniers messages
        for entry in self.history[-10:]:
            style = {
                'info': 'white',
                'success': 'green',
                'warning': 'yellow',
                'error': 'red'
            }.get(entry['level'], 'white')
            
            table.add_row(entry['time'], f"[{style}]{entry['message']}[/{style}]")
        
        console.print(table)
    
    
    def display_results(self, results, complexity_info=None):
        """Affiche les résultats dans un tableau"""
        task_type = results.get('task_type', 'matrix')
        
        table = Table(title="Résultats de la comparaison", box=box.ROUNDED)
        table.add_column("Métrique", style="cyan", width=30)
        table.add_column("Valeur", style="white")
        
        # Informations spécifiques selon le type de tâche
        if task_type == 'matrix':
            table.add_row("Type de tâche", "Multiplication de matrices")
            table.add_row("Taille matrice", f"{results['matrix_size']}x{results['matrix_size']}")
        elif task_type == 'monte_carlo':
            table.add_row("Type de tâche", "Simulation Monte Carlo (Pi)")
            table.add_row("Itérations", f"{results['iterations']:,}")
            table.add_row("Pi estimé (MONO)", f"{results['mono_result']:.10f}")
            table.add_row("Pi estimé (MULTI)", f"{results['multi_result']:.10f}")
            table.add_row("Erreur MONO", f"{results['mono_error']:.2%}")
            table.add_row("Erreur MULTI", f"{results['multi_error']:.2%}")
        elif task_type == 'statistics':
            table.add_row("Type de tâche", "Calculs statistiques")
            table.add_row("Taille tableau", f"{results['array_size']:,}")
            table.add_row("Moyenne", f"{results['mono_stats_result']['mean']:.6f}")
            table.add_row("Min", f"{results['mono_stats_result']['min']:.6f}")
            table.add_row("Max", f"{results['mono_stats_result']['max']:.6f}")
            table.add_row("Écart-type", f"{results['mono_stats_result']['std_dev']:.6f}")
        elif task_type == 'file_processing':
            table.add_row("Type de tâche", "Traitement de fichiers")
            table.add_row("Nombre de fichiers", str(results['num_files']))
            table.add_row("Taille par fichier", f"{results['file_size_kb']} KB")
        
        # Afficher la configuration selon le mode
        if results.get('hybrid_mode', False):
            num_proc = results.get('num_processes', results.get('num_threads', '?'))
            threads_per_proc = results.get('threads_per_process', 1)
            total_threads = results.get('num_threads', '?')
            table.add_row("Configuration", f"{num_proc} processus × {threads_per_proc} threads = {total_threads} threads total")
            table.add_row("Nombre de processus", str(num_proc))
            table.add_row("Threads par processus", str(threads_per_proc))
        else:
            table.add_row("Nombre de processus", str(results.get('num_threads', '?')))
        table.add_row("", "")
        table.add_row("[bold]Temps MONO-thread[/bold]", f"{results['mono_time']:.4f} s")
        table.add_row("[bold]Temps MULTI-processus[/bold]", f"{results['multi_time']:.4f} s")
        
        # Afficher le speedup avec couleur selon la performance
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
        table.add_row("CPU moyen (MONO)", f"{results['mono_stats']['avg_cpu']:.1f}%")
        table.add_row("CPU moyen (MULTI)", f"{results['multi_stats']['avg_cpu']:.1f}%")
        table.add_row("Mémoire max (MONO)", f"{results['mono_stats']['max_memory']:.1f} MB")
        table.add_row("Mémoire max (MULTI)", f"{results['multi_stats']['max_memory']:.1f} MB")
        table.add_row("", "")
        if 'results_match' in results:
            table.add_row("Résultats identiques", "✓" if results['results_match'] else "✗")
        
        console.print("\n")
        console.print(table)
        console.print("\n")
        
        # Explication sur le résultat
        if speedup < 1.0:
            explanation = Panel(
                "[yellow]⚠️  Pourquoi le multi-processus est-il plus lent ?[/yellow]\n\n"
                "[dim]En Python, le module 'threading' utilise le GIL (Global Interpreter Lock)\n"
                "qui empêche le vrai parallélisme pour les calculs CPU-bound.\n"
                "Nous utilisons maintenant 'multiprocessing' qui contourne le GIL.\n"
                "Si le speedup est encore < 1, cela peut être dû à:\n"
                "- Overhead de création de processus\n"
                "- Communication inter-processus (sérialisation des données)\n"
                "- Pour de petites matrices, l'overhead peut dépasser les gains\n\n"
                "[green]Essayez avec une matrice plus grande (2000x2000) pour voir les gains![/green]",
                title="Explication",
                border_style="yellow"
            )
            console.print(explanation)
        elif speedup >= 1.0:
            explanation = Panel(
                "[green]✓ Parallélisme efficace![/green]\n\n"
                "[dim]Le multi-processus fonctionne correctement.\n"
                "Chaque processus a son propre interpréteur Python,\n"
                "permettant un vrai parallélisme sur plusieurs cœurs CPU.",
                title="Explication",
                border_style="green"
            )
            console.print(explanation)
    
    def display_task_menu(self):
        """Affiche le menu de sélection de tâches"""
        menu_panel = Panel(
            "[bold cyan]📋 Sélectionnez une tâche à comparer:[/bold cyan]\n\n"
            "[green]1.[/green] Multiplication de matrices (O(n³))\n"
            "   [dim]Compare mono vs multi-thread pour multiplication de grandes matrices[/dim]\n\n"
            "[green]2.[/green] Simulation Monte Carlo - Calcul de Pi (O(n))\n"
            "   [dim]10M itérations pour estimer π avec parallélisme embarrassant[/dim]\n\n"
            "[green]3.[/green] Calculs statistiques (O(n))\n"
            "   [dim]Moyenne, min, max, variance sur un grand tableau[/dim]\n\n"
            "[green]4.[/green] Traitement de fichiers (O(n×m))\n"
            "   [dim]Calcul de hash MD5 sur plusieurs fichiers en parallèle[/dim]\n\n"
            "[green]5.[/green] Voir l'historique des exécutions\n"
            "[green]6.[/green] Quitter",
            title="Menu Principal",
            border_style="cyan",
            box=box.ROUNDED
        )
        console.print(menu_panel)
    
    def run_task_with_complexity(self, task_func, complexity_analyzer, *args, **kwargs):
        """Exécute une tâche avec analyse de complexité"""
        # Analyser la complexité avant l'exécution
        complexity_info = {}
        
        if hasattr(complexity_analyzer, 'analyze_mono'):
            if 'matrix_size' in kwargs:
                mono_analysis = complexity_analyzer.analyze_mono(kwargs['matrix_size'])
                complexity_info['mono_complexity'] = mono_analysis['complexity']
                complexity_info['mono_estimated_time'] = mono_analysis['estimated_time_seconds']
            elif 'iterations' in kwargs:
                mono_analysis = complexity_analyzer.analyze_mono(kwargs['iterations'])
                complexity_info['mono_complexity'] = mono_analysis['complexity']
                complexity_info['mono_estimated_time'] = mono_analysis['estimated_time_seconds']
            elif 'array_size' in kwargs:
                mono_analysis = complexity_analyzer.analyze_mono(kwargs['array_size'])
                complexity_info['mono_complexity'] = mono_analysis['complexity']
                complexity_info['mono_estimated_time'] = mono_analysis['estimated_time_seconds']
        
        if hasattr(complexity_analyzer, 'analyze_multi'):
            if 'matrix_size' in kwargs:
                multi_analysis = complexity_analyzer.analyze_multi(kwargs['matrix_size'], kwargs.get('num_threads', 4))
                complexity_info['multi_complexity'] = multi_analysis['complexity']
                complexity_info['multi_estimated_time'] = multi_analysis['estimated_time_seconds']
            elif 'iterations' in kwargs:
                multi_analysis = complexity_analyzer.analyze_multi(kwargs['iterations'], kwargs.get('num_threads', 4))
                complexity_info['multi_complexity'] = multi_analysis['complexity']
                complexity_info['multi_estimated_time'] = multi_analysis['estimated_time_seconds']
            elif 'array_size' in kwargs:
                multi_analysis = complexity_analyzer.analyze_multi(kwargs['array_size'], kwargs.get('num_threads', 4))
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
        
        # Exécuter la tâche
        return self.run_task(task_func, *args, **kwargs), complexity_info
    
    def run_task(self, task_func, *args, **kwargs):
        """Exécute une tâche avec progress bars et visualisation en temps réel"""
        # Déterminer le mode et nombre de threads
        num_threads = kwargs.get('num_threads', 4)
        # Déterminer le nom de la tâche depuis les kwargs
        if 'matrix_size' in kwargs:
            task_name = f"Matrice {kwargs['matrix_size']}x{kwargs['matrix_size']}"
        elif 'iterations' in kwargs:
            task_name = f"Monte Carlo ({kwargs['iterations']:,} itérations)"
        elif 'array_size' in kwargs:
            task_name = f"Statistiques ({kwargs['array_size']:,} éléments)"
        elif 'num_files' in kwargs:
            task_name = f"Traitement fichiers ({kwargs['num_files']} fichiers)"
        else:
            task_name = 'Calcul'
        
        mode = "MULTI" if num_threads > 1 else "MONO"
        
        # Créer le visualiseur en temps réel
        visualizer = RealtimeVisualizer(num_threads, task_name, mode)
        visualizer.start()
        
        # Créer aussi une progress bar pour le temps écoulé
        progress_bar = Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=console
        )
        
        task_id = progress_bar.add_task("Initialisation...", total=100)
        
        # Retirer task_name des kwargs car les fonctions ne l'acceptent pas
        kwargs_clean = {k: v for k, v in kwargs.items() if k != 'task_name'}
        
        def progress_callback(current, total, description):
            """Callback pour mettre à jour la progress bar et le visualiseur"""
            progress_bar.update(task_id, completed=current, description=description)
            self.current_progress = current
            self.current_description = description
            
            # Mettre à jour le visualiseur de threads
            if mode == "MULTI" and num_threads > 1:
                progress_per_thread = (current / total) * 100 if total > 0 else 0
                threads_done = int((current / total) * num_threads) if total > 0 else 0
                
                for i in range(num_threads):
                    if i < threads_done:
                        visualizer.mark_thread_done(i)
                    elif i == threads_done:
                        thread_progress = max(0, min(100, (progress_per_thread - (threads_done * 100 / num_threads)) * num_threads))
                        visualizer.update_thread_progress(i, thread_progress, description)
                    else:
                        visualizer.update_thread_progress(i, 0, "En attente...")
        
        # Créer un layout combiné avec Group au lieu de Layout pour éviter les problèmes d'affichage
        from rich.console import Group
        
        def create_display():
            """Crée l'affichage combiné"""
            vis_layout = visualizer.create_layout()
            return Group(vis_layout, progress_bar)
        
        # Exécuter le calcul
        try:
            # Obtenir le PID du processus parent pour le monitoring
            parent_pid = os.getpid()
            
            # Variable pour suivre si la tâche est terminée
            task_completed = threading.Event()
            
            with Live(create_display(), console=console, refresh_per_second=5, screen=False) as live:
                # Thread pour mettre à jour le visualiseur en temps réel
                def update_loop():
                    while not task_completed.is_set():
                        try:
                            # Mettre à jour les threads depuis les processus enfants
                            if visualizer.mode == "MULTI" and visualizer.num_threads > 1:
                                # Extraire num_processes et threads_per_process des kwargs si disponibles
                                num_proc = kwargs_clean.get('num_processes', None)
                                threads_per_proc = kwargs_clean.get('threads_per_process', None)
                                visualizer.thread_visualizer.update_from_processes(
                                    parent_pid,
                                    num_processes=num_proc,
                                    threads_per_process=threads_per_proc
                                )
                            live.update(create_display())
                        except Exception as e:
                            # Continuer même en cas d'erreur
                            pass
                        time.sleep(0.2)  # Mise à jour très fréquente (5 fois par seconde) pour voir le parallélisme
                
                update_thread = threading.Thread(target=update_loop, daemon=True)
                update_thread.start()
                
                # Exécuter la tâche
                try:
                    results = task_func(*args, progress_callback=progress_callback, **kwargs_clean)
                finally:
                    # Marquer la tâche comme terminée
                    task_completed.set()
                    # Attendre un peu pour la dernière mise à jour
                    time.sleep(0.5)
                    live.update(create_display())
                
                # Mettre à jour une dernière fois
                time.sleep(0.5)
                live.update(create_display())
                time.sleep(1)
            
            visualizer.stop()
            return results
            
        except Exception as e:
            visualizer.stop()
            console.print(f"[red]Erreur: {e}[/red]")
            import traceback
            traceback.print_exc()
            self.add_to_history(f"Erreur: {str(e)}", "error")
            return None
    
    def interactive_menu(self):
        """Menu interactif principal amélioré"""
        self.display_header()
        
        # Afficher une explication sur threading vs multiprocessing
        info_panel = Panel(
            "[cyan]ℹ️  Information importante:[/cyan]\n\n"
            "[dim]Ce projet utilise [bold]multiprocessing[/bold] au lieu de [bold]threading[/bold].\n"
            "En Python, le GIL (Global Interpreter Lock) empêche threading\n"
            "d'être efficace pour les calculs CPU-bound.\n"
            "Multiprocessing contourne le GIL en créant des processus séparés.\n\n"
            "[yellow]✨ Nouveautés:[/yellow]\n"
            "- Analyse de complexité algorithmique intégrée\n"
            "- Estimation théorique du temps d'exécution\n"
            "- Plusieurs types de tâches parallélisables",
            title="À propos du parallélisme",
            border_style="cyan"
        )
        console.print(info_panel)
        console.print("")
        
        while True:
            self.display_task_menu()
            
            choice = input("\n[bold cyan]Votre choix: [/bold cyan]").strip()
            
            if choice == "1":  # Multiplication de matrices
                try:
                    matrix_size = int(input("Taille de la matrice (défaut: 1000): ") or "1000")
                    
                    # Mode hybride ou simple
                    use_hybrid = input("Utiliser mode hybride (processus × threads)? (o/n, défaut: n): ").strip().lower()
                    
                    if use_hybrid == 'o' or use_hybrid == 'y':
                        console.print("[yellow]⚠️  Mode hybride Python avec threads_per_process > 1 est inefficace![/yellow]")
                        console.print("[dim]En Python, threading ne permet pas de vrai parallélisme CPU-bound à cause du GIL.[/dim]")
                        console.print("[dim]Recommandation: Utilisez threads_per_process=1 et augmentez le nombre de processus.[/dim]")
                        
                        num_processes = int(input("Nombre de processus (défaut: 4): ") or "4")
                        threads_per_process_input = input("Nombre de threads par processus (défaut: 1, recommandé: 1): ") or "1"
                        threads_per_process = int(threads_per_process_input)
                        
                        if threads_per_process > 1:
                            console.print("[red]⚠️  ATTENTION: threads_per_process > 1 en Python sera très inefficace à cause du GIL![/red]")
                        
                        total_threads = num_processes * threads_per_process
                        
                        max_cores = mp.cpu_count()
                        if total_threads > max_cores:
                            console.print(f"[yellow]⚠️  Total threads ({total_threads}) > cœurs disponibles ({max_cores})[/yellow]")
                        
                        console.print(f"[cyan]Configuration: {num_processes} processus × {threads_per_process} threads = {total_threads} threads total[/cyan]")
                    else:
                        num_processes = int(input("Nombre de processus (défaut: 4): ") or "4")
                        threads_per_process = 1
                        total_threads = num_processes
                        
                        max_processes = mp.cpu_count()
                        if num_processes > max_processes:
                            console.print(f"[yellow]⚠️  Limité à {max_processes} processus[/yellow]")
                            num_processes = max_processes
                    
                    console.print("\n")
                    results, complexity_info = self.run_task_with_complexity(
                        run_comparison,
                        MatrixComplexityAnalyzer,
                        matrix_size=matrix_size,
                        num_threads=total_threads,
                        num_processes=num_processes,
                        threads_per_process=threads_per_process
                    )
                    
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
            
            elif choice == "2":  # Monte Carlo
                try:
                    num_cores = mp.cpu_count()
                    
                    iterations = int(input("Nombre d'itérations (défaut: 10000000): ") or "10000000")
                    num_processes = int(input(f"Nombre de processus (défaut: {num_cores}): ") or str(num_cores))
                    
                    if num_processes > num_cores:
                        console.print(f"[yellow]⚠️  {num_processes} processus > {num_cores} cœurs disponibles[/yellow]")
                    
                    console.print("\n")
                    results, complexity_info = self.run_task_with_complexity(
                        run_monte_carlo_comparison,
                        MonteCarloComplexityAnalyzer,
                        iterations=iterations,
                        num_threads=num_processes
                    )
                    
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
                    num_cores = mp.cpu_count()
                    
                    array_size = int(input("Taille du tableau (défaut: 10000000): ") or "10000000")
                    num_processes = int(input(f"Nombre de processus (défaut: {num_cores}): ") or str(num_cores))
                    
                    if num_processes > num_cores:
                        console.print(f"[yellow]⚠️  {num_processes} processus > {num_cores} cœurs disponibles[/yellow]")
                    
                    console.print("\n")
                    results, complexity_info = self.run_task_with_complexity(
                        run_statistics_comparison,
                        StatisticsComplexityAnalyzer,
                        array_size=array_size,
                        num_threads=num_processes
                    )
                    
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
            
            elif choice == "4":  # Traitement de fichiers
                try:
                    num_files = int(input("Nombre de fichiers (défaut: 20): ") or "20")
                    file_size_kb = int(input("Taille par fichier en KB (défaut: 100): ") or "100")
                    num_processes = int(input("Nombre de processus (défaut: 4): ") or "4")
                    
                    max_processes = mp.cpu_count()
                    if num_processes > max_processes:
                        num_processes = max_processes
                    
                    console.print("\n")
                    results = self.run_task(
                        run_file_processing_comparison,
                        num_files=num_files,
                        file_size_kb=file_size_kb,
                        num_threads=num_processes
                    )
                    
                    if results:
                        self.display_results(results)
                        execution_id, _ = save_execution_data(results)
                        generate_all_graphs(results, execution_id)
                        console.print(f"\n[green]✓ Traitement terminé! ID: {execution_id}[/green]")
                
                except (ValueError, KeyboardInterrupt) as e:
                    if isinstance(e, KeyboardInterrupt):
                        console.print("\n[yellow]Traitement interrompu[/yellow]")
                    else:
                        console.print("[red]Erreur: Veuillez entrer des nombres valides[/red]")
            
            elif choice == "5":  # Historique
                executions = list_executions()
                if executions:
                    table = Table(title="Exécutions précédentes", box=box.ROUNDED)
                    table.add_column("ID", style="cyan")
                    table.add_column("Type", style="white")
                    table.add_column("Temps MONO", style="yellow")
                    table.add_column("Temps MULTI", style="green")
                    table.add_column("Speedup", style="bold")
                    
                    for exec_data in executions[:10]:
                        table.add_row(
                            exec_data['id'],
                            exec_data.get('type', 'matrix'),
                            f"{exec_data['mono_time']:.4f}s",
                            f"{exec_data['multi_time']:.4f}s",
                            f"{(exec_data['mono_time']/exec_data['multi_time']):.2f}x" if exec_data['multi_time'] > 0 else "N/A"
                        )
                    
                    console.print("\n")
                    console.print(table)
                else:
                    console.print("[yellow]Aucune exécution trouvée[/yellow]")
            
            elif choice == "6":  # Quitter
                console.print("[cyan]Au revoir![/cyan]")
                break
            
            else:
                console.print("[red]Choix invalide[/red]")
            
            console.print("\n" + "="*60 + "\n")


def main():
    """Point d'entrée principal"""
    terminal = InteractiveTerminal()
    terminal.interactive_menu()


if __name__ == "__main__":
    # Protection pour multiprocessing sur certains systèmes
    mp.set_start_method('spawn', force=False)
    main()
