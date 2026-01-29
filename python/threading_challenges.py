"""
Module pour démonstrations interactives des défis du multi-threading
"""
import subprocess
import json
import time
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.layout import Layout
from rich.text import Text
import os

console = Console()

class ThreadingChallengesDemo:
    """Classe pour gérer les démonstrations des défis du multi-threading"""
    
    def __init__(self):
        self.demos_dir = os.path.join(os.path.dirname(__file__), '../c/demos')
        self.race_buggy = os.path.join(self.demos_dir, 'race_condition_buggy')
        self.race_fixed = os.path.join(self.demos_dir, 'race_condition_fixed')
        self.deadlock = os.path.join(self.demos_dir, 'deadlock_demo')
        self.overhead = os.path.join(self.demos_dir, 'overhead_demo')
        
        # Vérifier que les démos sont compilées
        self._check_demos()
    
    def _check_demos(self):
        """Vérifie que les démonstrations sont compilées"""
        missing = []
        for name, path in [
            ('race_condition_buggy', self.race_buggy),
            ('race_condition_fixed', self.race_fixed),
            ('deadlock_demo', self.deadlock),
            ('overhead_demo', self.overhead)
        ]:
            if not os.path.exists(path):
                missing.append(name)
        
        if missing:
            console.print(f"[yellow]⚠️  Démos manquantes: {', '.join(missing)}[/yellow]")
            console.print("[cyan]Compilation automatique...[/cyan]")
            self._compile_demos()
    
    def _compile_demos(self):
        """Compile les démonstrations"""
        result = subprocess.run(
            ['make', 'demos'],
            cwd=os.path.join(os.path.dirname(__file__), '../c'),
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
            console.print(f"[red]Erreur compilation: {result.stderr}[/red]")
        else:
            console.print("[green]✓ Démonstrations compilées[/green]")
    
    def demo_race_condition(self):
        """Démonstration race condition : comparaison buggy vs fixed"""
        console.print("\n")
        console.print(Panel.fit(
            "[bold cyan]DÉFI #1 : RACE CONDITION[/bold cyan]\n\n"
            "[yellow]Problème:[/yellow] Plusieurs threads modifient une variable partagée sans synchronisation\n"
            "[green]Solution:[/green] Utiliser un mutex (pthread_mutex_t) pour protéger la section critique\n\n"
            "[dim]Cette démo va exécuter la même tâche en version BUGGY puis FIXED[/dim]",
            title="🏁 Race Condition",
            border_style="cyan"
        ))
        
        num_threads = int(input("\nNombre de threads (4-8 recommandé): ") or "4")
        
        # Version BUGGY
        console.print("\n[bold red]═══ VERSION BUGGY (sans mutex) ═══[/bold red]")
        result_buggy = self._run_demo(self.race_buggy, [str(num_threads)])
        
        if result_buggy:
            # Trouver la ligne JSON (commence par '{')
            lines = [line.strip() for line in result_buggy.split('\n') if line.strip().startswith('{')]
            if lines:
                data = json.loads(lines[-1])
                self._display_race_result(data, "BUGGY")
            else:
                console.print("[yellow]⚠️  Impossible de parser les résultats[/yellow]")
        
        time.sleep(2)
        
        # Version FIXED
        console.print("\n[bold green]═══ VERSION FIXED (avec mutex) ═══[/bold green]")
        result_fixed = self._run_demo(self.race_fixed, [str(num_threads)])
        
        if result_fixed:
            # Trouver la ligne JSON (commence par '{')
            lines = [line.strip() for line in result_fixed.split('\n') if line.strip().startswith('{')]
            if lines:
                data = json.loads(lines[-1])
                self._display_race_result(data, "FIXED")
            else:
                console.print("[yellow]⚠️  Impossible de parser les résultats[/yellow]")
        
        # Comparaison
        console.print("\n")
        self._show_race_comparison()
    
    def _display_race_result(self, data, version):
        """Affiche les résultats d'une démo race condition"""
        table = Table(title=f"Résultats - Version {version}")
        table.add_column("Métrique", style="cyan")
        table.add_column("Valeur", style="yellow")
        
        table.add_row("Threads", str(data['threads']))
        table.add_row("Valeur attendue", f"{data['expected']:,}")
        table.add_row("Valeur obtenue", f"{data['actual']:,}")
        table.add_row("Incréments perdus", f"{data['lost']:,}")
        
        # Calculer loss_percent si non fourni
        loss_percent = data.get('loss_percent')
        if loss_percent is None and data['expected'] > 0:
            loss_percent = (data['lost'] * 100.0) / data['expected']
        
        if loss_percent is not None:
            if data['lost'] > 0:
                table.add_row("Pertes", f"[red]{loss_percent:.2f}%[/red]")
            else:
                table.add_row("Pertes", f"[green]{loss_percent:.2f}%[/green]")
        
        if 'time' in data:
            table.add_row("Temps", f"{data['time']:.3f} s")
        
        console.print(table)
    
    def _show_race_comparison(self):
        """Affiche une comparaison visuelle des approches"""
        console.print(Panel.fit(
            "[bold]Code Comparison:[/bold]\n\n"
            "[red]❌ BUGGY:[/red]\n"
            "[dim]```c\n"
            "for (int i = 0; i < n; i++) {\n"
            "    shared_counter++;  // PAS thread-safe!\n"
            "}\n"
            "```[/dim]\n\n"
            "[green]✓ FIXED:[/green]\n"
            "[dim]```c\n"
            "for (int i = 0; i < n; i++) {\n"
            "    pthread_mutex_lock(&mutex);\n"
            "    shared_counter++;  // Thread-safe!\n"
            "    pthread_mutex_unlock(&mutex);\n"
            "}\n"
            "```[/dim]",
            border_style="blue"
        ))
    
    def demo_deadlock(self):
        """Démonstration deadlock"""
        console.print("\n")
        console.print(Panel.fit(
            "[bold cyan]DÉFI #2 : DEADLOCK[/bold cyan]\n\n"
            "[yellow]Problème:[/yellow] Deux threads attendent mutuellement des ressources\n"
            "  • Thread 1: Lock(A) puis attend Lock(B)\n"
            "  • Thread 2: Lock(B) puis attend Lock(A)\n"
            "  → Blocage permanent!\n\n"
            "[green]Solution:[/green] Ordre d'acquisition cohérent\n"
            "  • Thread 1: Lock(A) puis Lock(B)\n"
            "  • Thread 2: Lock(A) puis Lock(B) [même ordre!]",
            title="🔒 Deadlock",
            border_style="cyan"
        ))
        
        console.print("\n[bold]Choisissez le mode:[/bold]")
        console.print("  1. BUGGY - Démontre le deadlock (timeout 5s)")
        console.print("  2. FIXED - Ordre d'acquisition cohérent")
        
        choice = input("\nVotre choix (1-2): ") or "1"
        mode = "0" if choice == "1" else "1"
        
        console.print(f"\n[bold]Exécution mode {'BUGGY' if mode == '0' else 'FIXED'}...[/bold]")
        console.print("[dim](Peut prendre jusqu'à 10 secondes en mode BUGGY)[/dim]\n")
        
        result = self._run_demo(self.deadlock, [mode], timeout=15)
        
        if result:
            try:
                # Trouver la ligne JSON (commence par '{')
                lines = [line.strip() for line in result.split('\n') if line.strip().startswith('{')]
                if lines:
                    data = json.loads(lines[-1])
                    self._display_deadlock_result(data)
                else:
                    console.print("[yellow]Résultat affiché ci-dessus[/yellow]")
            except Exception as e:
                console.print(f"[yellow]Résultat affiché ci-dessus (parse error: {e})[/yellow]")
    
    def _display_deadlock_result(self, data):
        """Affiche les résultats de la démo deadlock"""
        table = Table(title="Résultats Deadlock")
        table.add_column("Métrique", style="cyan")
        table.add_column("Valeur", style="yellow")
        
        table.add_row("Mode", data['mode'])
        table.add_row("Deadlock détecté", 
                     "[red]OUI[/red]" if data['deadlock_occurred'] else "[green]NON[/green]")
        table.add_row("Balance A finale", f"{data['balance_A']}€")
        table.add_row("Balance B finale", f"{data['balance_B']}€")
        
        console.print(table)
    
    def demo_overhead(self):
        """Démonstration overhead création threads"""
        console.print("\n")
        console.print(Panel.fit(
            "[bold cyan]DÉFI #3 : OVERHEAD[/bold cyan]\n\n"
            "[yellow]Problème:[/yellow] Créer des threads coûte du temps (allocation, context switch)\n"
            "Pour de PETITES tâches, l'overhead peut dépasser les gains!\n\n"
            "[green]Leçon:[/green] Multi-threading n'est pas toujours la solution\n"
            "  • Petite tâche: Mono-thread plus rapide\n"
            "  • Grande tâche: Multi-thread plus rapide\n\n"
            "[dim]Nous allons comparer 3 tailles de tâches[/dim]",
            title="⚡ Overhead",
            border_style="cyan"
        ))
        
        workloads = [
            (1000, "Très petite", "Multi devrait être PLUS LENT"),
            (100000, "Moyenne", "Overhead visible mais gains commencent"),
            (1000000, "Grande", "Multi devrait gagner (4x)")
        ]
        
        results = []
        
        for size, label, expected in workloads:
            console.print(f"\n[bold cyan]Test: {label} ({size:,} itérations)[/bold cyan]")
            console.print(f"[dim]Attendu: {expected}[/dim]")
            
            result = self._run_demo(self.overhead, [str(size)])
            
            if result:
                try:
                    # Trouver la ligne JSON (commence par '{')
                    lines = [line.strip() for line in result.split('\n') if line.strip().startswith('{')]
                    if lines:
                        data = json.loads(lines[-1])
                        results.append((label, data))
                        self._display_overhead_result(data)
                    else:
                        console.print(f"[yellow]⚠️  Pas de JSON trouvé dans le résultat[/yellow]")
                except Exception as e:
                    console.print(f"[red]Erreur parse: {e}[/red]")
            
            time.sleep(1)
        
        # Tableau comparatif
        if results:
            self._display_overhead_comparison(results)
    
    def _display_overhead_result(self, data):
        """Affiche les résultats d'un test overhead"""
        table = Table()
        table.add_column("Métrique", style="cyan")
        table.add_column("Valeur", style="yellow")
        
        table.add_row("Taille workload", f"{data['workload_size']:,}")
        table.add_row("Threads", str(data['num_threads']))
        table.add_row("Temps MONO", f"{data['time_mono']:.6f} s")
        table.add_row("Temps MULTI", f"{data['time_multi']:.6f} s")
        
        speedup_color = "green" if data['speedup'] >= 2.0 else "yellow" if data['speedup'] >= 1.0 else "red"
        table.add_row("Speedup", f"[{speedup_color}]{data['speedup']:.2f}x[/{speedup_color}]")
        table.add_row("Overhead", f"{abs(data['overhead_ms']):.2f} ms")
        
        console.print(table)
    
    def _display_overhead_comparison(self, results):
        """Affiche un tableau comparatif des résultats overhead"""
        console.print("\n")
        console.print(Panel.fit(
            "[bold]ANALYSE COMPARATIVE[/bold]\n\n"
            "Observation: Le speedup augmente avec la taille de la tâche\n"
            "Conclusion: Utilisez multi-threading uniquement pour tâches lourdes!",
            border_style="green"
        ))
        
        table = Table(title="Comparaison Overhead")
        table.add_column("Taille", style="cyan")
        table.add_column("Speedup", style="yellow")
        table.add_column("Overhead (ms)", style="red")
        table.add_column("Verdict", style="green")
        
        for label, data in results:
            speedup = data['speedup']
            verdict = "❌ Mono gagne" if speedup < 1.0 else "⚠️ Mitigé" if speedup < 2.0 else "✓ Multi gagne"
            table.add_row(
                label,
                f"{speedup:.2f}x",
                f"{abs(data['overhead_ms']):.2f}",
                verdict
            )
        
        console.print(table)
    
    def _run_demo(self, binary, args=[], timeout=10):
        """Exécute une démonstration"""
        try:
            result = subprocess.run(
                [binary] + args,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            console.print(result.stdout)
            return result.stdout
        except subprocess.TimeoutExpired:
            console.print("[red]⏱️  Timeout - Probable deadlock![/red]")
            return None
        except Exception as e:
            console.print(f"[red]Erreur: {e}[/red]")
            return None
    
    def interactive_menu(self):
        """Menu interactif pour choisir une démonstration"""
        while True:
            console.print("\n")
            console.print(Panel.fit(
                "[bold cyan]DÉMONSTRATIONS - DÉFIS DU MULTI-THREADING[/bold cyan]\n\n"
                "[dim]Ces démonstrations illustrent les problèmes courants du multi-threading\n"
                "et leurs solutions, conformément au cahier des charges.[/dim]",
                title="🎯 Cahier des charges - Section 4",
                border_style="cyan"
            ))
            
            table = Table(show_header=False, box=None)
            table.add_column("Option", style="cyan", width=3)
            table.add_column("Description", style="white")
            
            table.add_row("1.", "[bold]Race Condition[/bold] - Variable partagée sans mutex (buggy vs fixed)")
            table.add_row("2.", "[bold]Deadlock[/bold] - Attente mutuelle de ressources (ordre acquisition)")
            table.add_row("3.", "[bold]Overhead[/bold] - Coût création threads (petite vs grande tâche)")
            table.add_row("4.", "[bold]Voir toutes les démos[/bold] - Exécution séquentielle")
            table.add_row("5.", "[bold]Retour[/bold]")
            
            console.print(table)
            
            choice = input("\n[bold cyan]Votre choix (1-5): [/bold cyan]")
            
            if choice == "1":
                self.demo_race_condition()
            elif choice == "2":
                self.demo_deadlock()
            elif choice == "3":
                self.demo_overhead()
            elif choice == "4":
                self.demo_race_condition()
                time.sleep(2)
                self.demo_deadlock()
                time.sleep(2)
                self.demo_overhead()
            elif choice == "5":
                break
            else:
                console.print("[yellow]Choix invalide[/yellow]")
            
            input("\n[dim]Appuyez sur Entrée pour continuer...[/dim]")
