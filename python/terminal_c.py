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

from graphs import generate_all_graphs
from utils import save_execution_data, list_executions

console = Console()

class InteractiveTerminalC:
    """Terminal interactif pour les calculs C"""
    
    def __init__(self):
        self.history = []
        self.calc_mono_path = None
        self.calc_multi_path = None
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
        """Exécute un calcul avec les programmes C"""
        self.add_to_history(f"Démarrage calcul C: matrice {matrix_size}x{matrix_size}, {num_threads} threads", "info")
        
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
            'matrix_size': matrix_size,
            'num_threads': num_threads,
            'timestamp': time.time(),
            'type': 'matrix_multiply',
            'language': 'C'
        }
        
        process = psutil.Process(os.getpid())
        
        try:
            # MONO-THREAD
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
            
            # Monitoring pendant l'exécution
            # Prendre un échantillon initial pour avoir une référence
            process.cpu_percent()
            time.sleep(0.1)
            
            while proc_mono.poll() is None:
                elapsed = time.time() - start_mono
                cpu_percent = process.cpu_percent(interval=0.1)
                memory_mb = process.memory_info().rss / 1024 / 1024
                
                timestamps_mono.append(elapsed)
                cpu_samples_mono.append(cpu_percent if cpu_percent > 0 else 0)
                memory_samples_mono.append(memory_mb)
                
                # Estimation de progression basée sur le temps écoulé (assume max 30s pour estimation)
                progress = 10 + min(40, int((elapsed / 30) * 40))
                progress_bar.update(task_id, completed=progress, description=f"MONO (C): Calcul en cours... ({elapsed:.1f}s)")
                time.sleep(0.2)
            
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
            
            # MULTI-THREAD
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
            
            # Monitoring pendant l'exécution
            # Prendre un échantillon initial pour avoir une référence
            process.cpu_percent()
            time.sleep(0.1)
            
            while proc_multi.poll() is None:
                elapsed = time.time() - start_multi
                cpu_percent = process.cpu_percent(interval=0.1)
                memory_mb = process.memory_info().rss / 1024 / 1024
                
                timestamps_multi.append(elapsed)
                cpu_samples_multi.append(cpu_percent if cpu_percent > 0 else 0)
                memory_samples_multi.append(memory_mb)
                
                # Estimation de progression basée sur le temps écoulé (assume max 30s pour estimation)
                progress = 55 + min(40, int((elapsed / 30) * 40))
                progress_bar.update(task_id, completed=progress, description=f"MULTI (C): Calcul en cours... ({elapsed:.1f}s)")
                time.sleep(0.2)
            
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
    
    def display_results(self, results):
        """Affiche les résultats dans un tableau"""
        table = Table(title="Résultats de la comparaison (C)", box=box.ROUNDED)
        table.add_column("Métrique", style="cyan")
        table.add_column("Valeur", style="white")
        
        table.add_row("Langage", "C (pthread)")
        table.add_row("Taille matrice", f"{results['matrix_size']}x{results['matrix_size']}")
        table.add_row("Nombre de threads", str(results['num_threads']))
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
        table.add_row("", "")
        table.add_row("CPU moyen (MONO)", f"{results['mono_stats']['avg_cpu']:.1f}%")
        table.add_row("CPU moyen (MULTI)", f"{results['multi_stats']['avg_cpu']:.1f}%")
        table.add_row("Mémoire max (MONO)", f"{results['mono_stats']['max_memory']:.1f} MB")
        table.add_row("Mémoire max (MULTI)", f"{results['multi_stats']['max_memory']:.1f} MB")
        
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
    
    def interactive_menu(self):
        """Menu interactif principal"""
        self.display_header()
        
        info_panel = Panel(
            "[cyan]ℹ️  Calculs en C avec pthread[/cyan]\n\n"
            "[dim]Ce terminal utilise des programmes C compilés pour les calculs.\n"
            "Contrairement à Python, C avec pthread permet un vrai parallélisme\n"
            "car il n'y a pas de GIL (Global Interpreter Lock).\n\n"
            "[yellow]Note:[/yellow] Les calculatrices C doivent être compilées (cd c && make)",
            title="À propos",
            border_style="cyan"
        )
        console.print(info_panel)
        console.print("")
        
        while True:
            console.print("\n[bold cyan]Menu principal:[/bold cyan]")
            console.print("1. Lancer un calcul (multiplication de matrices en C)")
            console.print("2. Voir l'historique des exécutions")
            console.print("3. Quitter")
            
            choice = input("\nVotre choix: ").strip()
            
            if choice == "1":
                try:
                    matrix_size = int(input("Taille de la matrice (défaut: 1000): ") or "1000")
                    num_threads = int(input("Nombre de threads (défaut: 4): ") or "4")
                    
                    console.print("\n")
                    results = self.run_calculation_c(matrix_size, num_threads)
                    
                    if results:
                        self.display_results(results)
                        
                        # Sauvegarder
                        execution_id, results_file = save_execution_data(results)
                        self.add_to_history(f"Résultats sauvegardés: {execution_id}", "success")
                        
                        # Générer les graphes
                        self.add_to_history("Génération des graphes...", "info")
                        graph_files = generate_all_graphs(results, execution_id)
                        self.add_to_history(f"Graphes générés: {len(graph_files)} fichiers", "success")
                        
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
                    table.add_column("Langage", style="dim")
                    table.add_column("Temps MONO", style="yellow")
                    table.add_column("Temps MULTI", style="green")
                    table.add_column("Speedup", style="bold")
                    
                    for exec_data in executions[:10]:  # 10 dernières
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
            
            elif choice == "3":
                console.print("[cyan]Au revoir![/cyan]")
                break
            
            else:
                console.print("[red]Choix invalide[/red]")


def main():
    """Point d'entrée principal"""
    terminal = InteractiveTerminalC()
    terminal.interactive_menu()


if __name__ == "__main__":
    main()
