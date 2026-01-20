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

from calculator import run_comparison
from graphs import generate_all_graphs
from utils import save_execution_data, list_executions
import multiprocessing as mp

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
    
    def run_calculation(self, matrix_size=1000, num_threads=4):
        """Exécute un calcul avec progress bars"""
        self.add_to_history(f"Démarrage calcul: matrice {matrix_size}x{matrix_size}, {num_threads} processus", "info")
        
        # Créer le layout
        layout = Layout()
        layout.split_column(
            Layout(name="main", ratio=3),
            Layout(name="history", ratio=1)
        )
        
        progress_bar = Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=console
        )
        
        task_id = progress_bar.add_task("Initialisation...", total=100)
        
        def progress_callback(current, total, description):
            """Callback pour mettre à jour la progress bar"""
            progress_bar.update(task_id, completed=current, description=description)
            self.current_progress = current
            self.current_description = description
        
        # Exécuter le calcul
        try:
            with Live(progress_bar, console=console, refresh_per_second=10):
                results = run_comparison(
                    matrix_size=matrix_size,
                    num_threads=num_threads,
                    progress_callback=progress_callback
                )
            
            # Afficher les résultats
            self.display_results(results)
            
            # Sauvegarder
            execution_id, results_file = save_execution_data(results)
            self.add_to_history(f"Résultats sauvegardés: {execution_id}", "success")
            
            # Générer les graphes
            self.add_to_history("Génération des graphes...", "info")
            graph_files = generate_all_graphs(results, execution_id)
            self.add_to_history(f"Graphes générés: {len(graph_files)} fichiers", "success")
            
            return results, execution_id
            
        except Exception as e:
            self.add_to_history(f"Erreur: {str(e)}", "error")
            console.print(f"[red]Erreur: {e}[/red]")
            return None, None
    
    def display_results(self, results):
        """Affiche les résultats dans un tableau"""
        table = Table(title="Résultats de la comparaison", box=box.ROUNDED)
        table.add_column("Métrique", style="cyan")
        table.add_column("Valeur", style="white")
        
        table.add_row("Taille matrice", f"{results['matrix_size']}x{results['matrix_size']}")
        table.add_row("Nombre de processus", str(results['num_threads']))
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
        table.add_row("", "")
        table.add_row("CPU moyen (MONO)", f"{results['mono_stats']['avg_cpu']:.1f}%")
        table.add_row("CPU moyen (MULTI)", f"{results['multi_stats']['avg_cpu']:.1f}%")
        table.add_row("Mémoire max (MONO)", f"{results['mono_stats']['max_memory']:.1f} MB")
        table.add_row("Mémoire max (MULTI)", f"{results['multi_stats']['max_memory']:.1f} MB")
        table.add_row("", "")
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
    
    def interactive_menu(self):
        """Menu interactif principal"""
        self.display_header()
        
        # Afficher une explication sur threading vs multiprocessing
        info_panel = Panel(
            "[cyan]ℹ️  Information importante:[/cyan]\n\n"
            "[dim]Ce projet utilise [bold]multiprocessing[/bold] au lieu de [bold]threading[/bold].\n"
            "En Python, le GIL (Global Interpreter Lock) empêche threading\n"
            "d'être efficace pour les calculs CPU-bound.\n"
            "Multiprocessing contourne le GIL en créant des processus séparés.\n\n"
            "[yellow]Note:[/yellow] Pour de petites matrices, l'overhead peut être visible.\n"
            "Essayez avec des matrices plus grandes (2000x2000+) pour voir les gains!",
            title="À propos du parallélisme",
            border_style="cyan"
        )
        console.print(info_panel)
        console.print("")
        
        while True:
            console.print("\n[bold cyan]Menu principal:[/bold cyan]")
            console.print("1. Lancer un calcul (multiplication de matrices)")
            console.print("2. Voir l'historique des exécutions")
            console.print("3. Quitter")
            
            choice = input("\nVotre choix: ").strip()
            
            if choice == "1":
                try:
                    matrix_size = int(input("Taille de la matrice (défaut: 1000): ") or "1000")
                    num_processes = int(input("Nombre de processus (défaut: 4): ") or "4")
                    
                    # Limiter le nombre de processus au nombre de cœurs disponibles
                    max_processes = mp.cpu_count()
                    if num_processes > max_processes:
                        console.print(f"[yellow]⚠️  Limité à {max_processes} processus (cœurs disponibles)[/yellow]")
                        num_processes = max_processes
                    
                    console.print("\n")
                    results, execution_id = self.run_calculation(matrix_size, num_processes)
                    
                    if results:
                        console.print(f"\n[green]✓ Calcul terminé! ID d'exécution: {execution_id}[/green]")
                        console.print(f"[dim]Pour visualiser les graphes, démarrez le serveur web et ouvrez http://localhost:4321[/dim]")
                
                except ValueError:
                    console.print("[red]Erreur: Veuillez entrer des nombres valides[/red]")
                except KeyboardInterrupt:
                    console.print("\n[yellow]Calcul interrompu par l'utilisateur[/yellow]")
                    self.add_to_history("Calcul interrompu", "warning")
            
            elif choice == "2":
                executions = list_executions()
                if executions:
                    table = Table(title="Exécutions précédentes", box=box.ROUNDED)
                    table.add_column("ID", style="cyan")
                    table.add_column("Type", style="white")
                    table.add_column("Temps MONO", style="yellow")
                    table.add_column("Temps MULTI", style="green")
                    table.add_column("Speedup", style="bold")
                    
                    for exec_data in executions[:10]:  # 10 dernières
                        table.add_row(
                            exec_data['id'],
                            exec_data['type'],
                            f"{exec_data['mono_time']:.4f}s",
                            f"{exec_data['multi_time']:.4f}s",
                            f"{(exec_data['mono_time']/exec_data['multi_time']):.2f}x" if exec_data['multi_time'] > 0 else "N/A"
                        )
                    
                    console.print("\n")
                    console.print(table)
                else:
                    console.print("[yellow]Aucune exécution trouvée[/yellow]")
            
            elif choice == "3":
                console.print("[cyan]Au revoir![/cyan]")
                break
            
            else:
                console.print("[red]Choix invalide[/red]")


def main():
    """Point d'entrée principal"""
    terminal = InteractiveTerminal()
    terminal.interactive_menu()


if __name__ == "__main__":
    # Protection pour multiprocessing sur certains systèmes
    mp.set_start_method('spawn', force=False)
    main()
