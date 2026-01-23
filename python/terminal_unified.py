#!/usr/bin/env python3
"""
Terminal interactif unifié pour les calculs Python et C
Combine les fonctionnalités des deux terminaux en un seul
"""
import sys
import os

# Ajouter le répertoire parent au path pour les imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rich.console import Console
from rich.panel import Panel
from rich import box

from terminal import InteractiveTerminal
from terminal_c import InteractiveTerminalC

console = Console()


class UnifiedTerminal:
    """Terminal unifié pour Python et C"""
    
    def __init__(self):
        self.language = None
        self.terminal = None
    
    def display_welcome(self):
        """Affiche le message de bienvenue"""
        welcome_panel = Panel(
            "[bold cyan]Système Avancé - Terminal Unifié[/bold cyan]\n\n"
            "Comparaison de performances : Mono-thread vs Multi-thread/Multi-processus\n"
            "Choisissez votre langage d'exécution et explorez le parallélisme!",
            title="Bienvenue",
            border_style="cyan",
            box=box.DOUBLE
        )
        console.print(welcome_panel)
    
    def select_language(self):
        """Menu de sélection du langage"""
        console.print("\n")
        
        language_menu = Panel(
            "[bold white]Sélectionnez le langage d'exécution:[/bold white]\n\n"
            "[bold cyan]1.[/bold cyan] [green]Python[/green] - Utilise multiprocessing pour contourner le GIL\n"
            "   • Avantages: Facile à utiliser, bon pour prototypage\n"
            "   • Inconvénients: Plus lent que C pour calculs intensifs\n\n"
            "[bold cyan]2.[/bold cyan] [green]C (pthread)[/green] - Vrai parallélisme sans GIL\n"
            "   • Avantages: Performances maximales, contrôle fin\n"
            "   • Inconvénients: Nécessite compilation préalable\n\n"
            "[bold cyan]3.[/bold cyan] [yellow]Quitter[/yellow]",
            title="Choix du langage",
            border_style="blue",
            box=box.ROUNDED
        )
        console.print(language_menu)
        
        while True:
            try:
                choice = input("\n[bold cyan]Votre choix (1-3): [/bold cyan]").strip()
                
                if choice == "1":
                    self.language = "python"
                    console.print("\n[green]✓ Langage sélectionné: Python[/green]")
                    return True
                elif choice == "2":
                    self.language = "c"
                    console.print("\n[green]✓ Langage sélectionné: C (pthread)[/green]")
                    return True
                elif choice == "3":
                    console.print("\n[cyan]Au revoir![/cyan]")
                    return False
                else:
                    console.print("[red]Choix invalide. Veuillez entrer 1, 2 ou 3.[/red]")
            except KeyboardInterrupt:
                console.print("\n[yellow]Interruption détectée[/yellow]")
                return False
            except EOFError:
                return False
    
    def display_language_info(self):
        """Affiche les informations sur le langage sélectionné"""
        if self.language == "python":
            info_panel = Panel(
                "[bold cyan]Mode Python - Multiprocessing[/bold cyan]\n\n"
                "ℹ️  En Python, le GIL (Global Interpreter Lock) empêche le vrai\n"
                "parallélisme avec threading pour les calculs CPU-bound.\n\n"
                "✨ Ce terminal utilise [bold]multiprocessing[/bold] pour contourner le GIL,\n"
                "permettant un vrai parallélisme sur plusieurs cœurs CPU.\n\n"
                "[dim]Note: Chaque processus a son propre interpréteur Python[/dim]",
                title="À propos du parallélisme en Python",
                border_style="green",
                box=box.ROUNDED
            )
        else:  # C
            info_panel = Panel(
                "[bold cyan]Mode C - pthread[/bold cyan]\n\n"
                "ℹ️  Les programmes C utilisent pthread pour le parallélisme.\n"
                "Contrairement à Python, il n'y a pas de GIL en C.\n\n"
                "✨ Chaque thread peut s'exécuter en [bold]vrai parallèle[/bold]\n"
                "sur différents cœurs CPU.\n\n"
                "[dim]Note: Les binaires doivent être compilés (cd c && make)[/dim]",
                title="À propos du parallélisme en C",
                border_style="green",
                box=box.ROUNDED
            )
        
        console.print("\n")
        console.print(info_panel)
        console.print("\n")
    
    def run(self):
        """Lance le terminal unifié"""
        self.display_welcome()
        
        if not self.select_language():
            return
        
        self.display_language_info()
        
        # Créer le terminal approprié
        try:
            if self.language == "python":
                self.terminal = InteractiveTerminal()
            else:  # C
                self.terminal = InteractiveTerminalC()
            
            # Lancer le menu interactif
            self.terminal.interactive_menu()
            
        except KeyboardInterrupt:
            console.print("\n[yellow]Programme interrompu par l'utilisateur[/yellow]")
        except Exception as e:
            console.print(f"\n[red]Erreur: {e}[/red]")
            import traceback
            traceback.print_exc()


def main():
    """Point d'entrée principal"""
    terminal = UnifiedTerminal()
    terminal.run()


if __name__ == "__main__":
    main()
