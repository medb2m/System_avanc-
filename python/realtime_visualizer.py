"""
Visualisation en temps réel de l'utilisation CPU et de la répartition du travail
"""
import psutil
import time
import threading
import os
from typing import Dict, List, Optional, Callable
from rich.console import Console, Group
from rich.layout import Layout
from rich.panel import Panel
from rich.progress import Progress, BarColumn, TextColumn, SpinnerColumn
from rich.live import Live
from rich.table import Table
from rich import box
from rich.text import Text

console = Console()


class CPUVisualizer:
    """Visualiseur d'utilisation CPU par cœur"""
    
    def __init__(self):
        self.cpu_count = psutil.cpu_count(logical=True)
        self.cpu_per_core = []
        self.update_interval = 0.5
    
    def get_cpu_per_core(self) -> List[float]:
        """Obtient l'utilisation CPU par cœur"""
        try:
            return psutil.cpu_percent(percpu=True, interval=0.1)
        except:
            return [0.0] * self.cpu_count
    
    def create_cpu_panel(self, cpu_per_core: List[float], mode: str = "MONO") -> Panel:
        """Crée un panneau d'affichage CPU par cœur"""
        table = Table(show_header=True, box=box.SIMPLE)
        table.add_column("Cœur", style="cyan", width=8)
        table.add_column("Utilisation", style="white", width=30)
        table.add_column("%", style="bold", width=8, justify="right")
        
        active_cores = 0
        for i, cpu_percent in enumerate(cpu_per_core):
            # Barre de progression visuelle
            bar_length = 20
            filled = int(cpu_percent / 100 * bar_length)
            bar = "█" * filled + "░" * (bar_length - filled)
            
            # Couleur selon utilisation
            if cpu_percent > 80:
                color = "red"
            elif cpu_percent > 50:
                color = "yellow"
            elif cpu_percent > 10:
                color = "green"
            else:
                color = "dim"
            
            if cpu_percent > 5:  # Considéré comme actif
                active_cores += 1
            
            table.add_row(
                f"Core {i}",
                f"[{color}]{bar}[/{color}]",
                f"[{color}]{cpu_percent:.1f}%[/{color}]"
            )
        
        # Résumé
        avg_cpu = sum(cpu_per_core) / len(cpu_per_core) if cpu_per_core else 0
        summary = f"[bold]Cœurs actifs: {active_cores}/{self.cpu_count}[/bold] | [bold]Moyenne: {avg_cpu:.1f}%[/bold]"
        
        return Panel(
            table,
            title=f"[bold cyan]{mode}-thread - Utilisation CPU par Cœur[/bold cyan]",
            subtitle=summary,
            border_style="cyan"
        )


class ThreadVisualizer:
    """Visualiseur de répartition du travail entre threads/processus"""
    
    def __init__(self, num_threads: int, task_name: str = "Tâche"):
        self.num_threads = num_threads
        self.task_name = task_name
        self.thread_states = {}  # {thread_id: {'progress': 0-100, 'status': 'running'/'idle'/'done', 'work': 'description'}}
        self.processes_info = {}  # Info sur les processus enfants
    
    def update_thread_state(self, thread_id: int, progress: float, status: str = "running", work: str = ""):
        """Met à jour l'état d'un thread"""
        # Limiter le progress entre 0 et 100
        progress = max(0, min(100, progress))
        self.thread_states[thread_id] = {
            'progress': progress,
            'status': status,
            'work': work
        }
    
    def update_from_processes(self, parent_pid: int, num_processes: int = None, threads_per_process: int = None):
        """Met à jour les états depuis les processus enfants
        
        Args:
            parent_pid: PID du processus parent
            num_processes: Nombre de processus enfants (pour mode hybride)
            threads_per_process: Nombre de threads par processus (pour mode hybride)
        """
        try:
            parent = psutil.Process(parent_pid)
            children = parent.children(recursive=True)
            
            # Mode hybride : détecter les threads dans chaque processus enfant
            if num_processes and threads_per_process and len(children) > 0:
                thread_idx = 0
                
                # D'abord, collecter les informations de tous les processus
                process_info = []
                for process_idx, child in enumerate(children[:num_processes]):
                    try:
                        # Utiliser interval=None pour avoir la dernière mesure (non-bloquant)
                        # Puis interval=0.1 pour la prochaine mesure (bloquant mais nécessaire)
                        process_cpu = child.cpu_percent(interval=None)  # Dernière mesure
                        if process_cpu == 0.0:
                            # Si 0, faire une vraie mesure
                            process_cpu = child.cpu_percent(interval=0.1)
                        process_memory = child.memory_info().rss / 1024 / 1024
                        
                        # Essayer de compter les threads réels du processus
                        child_threads_list = []
                        try:
                            child_threads = child.threads()
                            num_threads_detected = len(child_threads)
                            child_threads_list = child_threads
                            
                            # Calculer le CPU total de tous les threads
                            total_thread_cpu = 0.0
                            for t in child_threads:
                                try:
                                    thread_cpu = t.cpu_percent(interval=0.0)
                                    total_thread_cpu += thread_cpu
                                except:
                                    pass
                            
                            if total_thread_cpu > 0:
                                process_cpu = total_thread_cpu  # Utiliser le CPU total des threads
                        except:
                            num_threads_detected = threads_per_process
                        
                        process_info.append({
                            'cpu': process_cpu,
                            'memory': process_memory,
                            'threads': num_threads_detected,
                            'process_idx': process_idx,
                            'child': child,  # Garder référence pour monitoring détaillé
                            'threads_list': child_threads_list  # Liste des threads pour monitoring détaillé
                        })
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        process_info.append({
                            'cpu': 0.0,
                            'memory': 0.0,
                            'threads': threads_per_process,
                            'process_idx': process_idx,
                            'child': None,
                            'threads_list': []
                        })
                
                # Maintenant, répartir les threads visuellement
                for proc_info in process_info:
                    process_idx = proc_info['process_idx']
                    process_cpu = proc_info['cpu']
                    process_memory = proc_info['memory']
                    num_threads_detected = proc_info['threads']
                    child_process = proc_info.get('child')
                    
                    # Estimer le CPU par thread
                    cpu_per_thread_estimate = process_cpu / threads_per_process if threads_per_process > 0 else process_cpu
                    
                    # Essayer de détecter les threads individuels si possible
                    thread_cpus = []
                    thread_states_detected = []
                    threads_list = proc_info.get('threads_list', [])
                    
                    # Si le processus a un CPU élevé, répartir entre les threads
                    # Même si on ne peut pas mesurer les threads individuellement
                    if process_cpu > 50:  # Processus actif
                        if threads_list and len(threads_list) > 0:
                            try:
                                # Essayer de mesurer le CPU de chaque thread
                                thread_cpu_list = []
                                for t in threads_list:
                                    try:
                                        # Initialiser si nécessaire
                                        cpu = t.cpu_percent(interval=None)  # Dernière mesure
                                        if cpu == 0.0:
                                            # Faire une vraie mesure (bloquant mais nécessaire)
                                            cpu = t.cpu_percent(interval=0.1)
                                        thread_cpu_list.append(cpu)
                                    except:
                                        thread_cpu_list.append(0.0)
                                
                                # Si on a des mesures valides, les utiliser
                                if any(cpu > 0 for cpu in thread_cpu_list):
                                    # Prendre les threads_per_process threads les plus actifs
                                    if len(thread_cpu_list) >= threads_per_process:
                                        sorted_indices = sorted(range(len(thread_cpu_list)), 
                                                               key=lambda i: thread_cpu_list[i], 
                                                               reverse=True)
                                        for idx in sorted_indices[:threads_per_process]:
                                            cpu_val = thread_cpu_list[idx]
                                            thread_cpus.append(cpu_val)
                                            thread_states_detected.append("running" if cpu_val > 10 else "idle")
                                    else:
                                        # Utiliser tous les threads disponibles
                                        for cpu_val in thread_cpu_list:
                                            thread_cpus.append(cpu_val)
                                            thread_states_detected.append("running" if cpu_val > 10 else "idle")
                                        # Compléter avec répartition du CPU restant
                                        remaining_cpu = process_cpu - sum(thread_cpus)
                                        while len(thread_cpus) < threads_per_process:
                                            thread_cpus.append(remaining_cpu / (threads_per_process - len(thread_cpus)))
                                            thread_states_detected.append("running" if remaining_cpu > 10 else "idle")
                                else:
                                    # Pas de mesures valides, répartir le CPU du processus
                                    thread_cpus = [process_cpu / threads_per_process] * threads_per_process
                                    thread_states_detected = ["running"] * threads_per_process
                            except Exception as e:
                                # En cas d'erreur, répartir le CPU du processus
                                thread_cpus = [process_cpu / threads_per_process] * threads_per_process
                                thread_states_detected = ["running"] * threads_per_process
                        else:
                            # Pas de threads détectés, répartir le CPU du processus
                            thread_cpus = [process_cpu / threads_per_process] * threads_per_process
                            thread_states_detected = ["running"] * threads_per_process
                    else:
                        # Processus peu actif, threads probablement inactifs
                        thread_cpus = [cpu_per_thread_estimate] * threads_per_process
                        thread_states_detected = ["idle"] * threads_per_process
                    
                    # Si on n'a toujours pas de CPU par thread, répartir uniformément
                    if not thread_cpus:
                        thread_cpus = [cpu_per_thread_estimate] * threads_per_process
                        thread_states_detected = ["running" if cpu_per_thread_estimate > 10 else "idle"] * threads_per_process
                    
                    # Estimer la progression globale basée sur le temps écoulé
                    # (approximation car on ne connaît pas le temps total)
                    expected_max_cpu = threads_per_process * 100
                    cpu_ratio = min(1.0, process_cpu / expected_max_cpu) if expected_max_cpu > 0 else 0
                    base_progress = cpu_ratio * 100
                    
                    for thread_num in range(threads_per_process):
                        if thread_idx >= self.num_threads:
                            break
                        
                        # CPU de ce thread spécifique
                        thread_cpu = thread_cpus[thread_num] if thread_num < len(thread_cpus) else cpu_per_thread_estimate
                        
                        # Utiliser l'état détecté si disponible, sinon estimer
                        if thread_num < len(thread_states_detected):
                            detected_status = thread_states_detected[thread_num]
                        else:
                            detected_status = "running" if thread_cpu > 10 else "idle"
                        
                        # Estimer la progression basée sur le CPU réel du thread
                        # Un thread actif devrait utiliser ~100% CPU sur un cœur
                        # Si le processus a un CPU élevé mais le thread individuel n'est pas mesurable,
                        # utiliser le CPU du processus divisé par le nombre de threads
                        if thread_cpu > 80:  # Thread très actif (utilise presque tout un cœur)
                            progress = min(100, 90 + (thread_num % 3))  # 90-92% avec variation
                            status = "running"
                        elif process_cpu > 50 and thread_cpu < 10:
                            # Processus actif mais thread individuel non mesurable
                            # Utiliser le CPU du processus comme indicateur
                            estimated_thread_cpu = process_cpu / threads_per_process
                            progress = min(100, (estimated_thread_cpu / 100) * 100)
                            status = "running" if estimated_thread_cpu > 50 else "idle"
                            thread_cpu = estimated_thread_cpu  # Mettre à jour pour l'affichage
                        elif thread_cpu > 50:  # Thread actif
                            progress = min(85, 70 + (thread_num % 5))  # 70-74%
                            status = "running"
                        elif thread_cpu > 20:  # Thread modérément actif
                            progress = min(60, 40 + (thread_num % 4))  # 40-43%
                            status = "running"
                        elif thread_cpu > 5:  # Thread peu actif
                            progress = min(30, 20 + (thread_num % 3))  # 20-22%
                            status = detected_status if detected_status == "running" else "idle"
                        else:
                            progress = max(0, base_progress - 5)
                            status = "idle"
                        
                        # Description avec info détaillée et état réel
                        # Utiliser le CPU réel si disponible, sinon utiliser l'estimation basée sur le processus
                        display_cpu = thread_cpu if thread_cpu > 10 else (process_cpu / threads_per_process)
                        # Limiter à 100% max pour éviter les valeurs aberrantes
                        display_cpu = min(100.0, display_cpu)
                        work_desc = f"P{process_idx+1}T{thread_num+1}: CPU: {display_cpu:.1f}% | Mem: {process_memory/threads_per_process:.1f}MB"
                        if status == "running" and display_cpu > 50:
                            work_desc += " [ACTIF]"
                        
                        self.update_thread_state(
                            thread_idx,
                            progress,
                            status,
                            work_desc
                        )
                        thread_idx += 1
                
                # Marquer les threads restants comme inactifs
                while thread_idx < self.num_threads:
                    self.update_thread_state(
                        thread_idx,
                        0,
                        "idle",
                        "En attente..."
                    )
                    thread_idx += 1
            else:
                # Mode simple : un thread par processus enfant
                for i, child in enumerate(children):
                    if i < self.num_threads:
                        try:
                            cpu_percent = child.cpu_percent(interval=0.1)
                            memory_mb = child.memory_info().rss / 1024 / 1024
                            
                            # Estimer la progression basée sur CPU (si CPU élevé = actif)
                            progress = min(100, cpu_percent) if cpu_percent > 0 else 0
                            status = "running" if cpu_percent > 10 else "idle"
                            
                            # Limiter le CPU affiché à 100% max
                            display_cpu = min(100.0, cpu_percent)
                            self.update_thread_state(
                                i,
                                progress,
                                status,
                                f"CPU: {display_cpu:.1f}% | Mem: {memory_mb:.1f}MB"
                            )
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            self.update_thread_state(
                                i,
                                0,
                                "idle",
                                "Processus terminé"
                            )
        except Exception:
            pass
    
    def create_thread_panel(self, mode: str = "MULTI") -> Panel:
        """Crée un panneau d'affichage des threads"""
        table = Table(show_header=True, box=box.SIMPLE)
        table.add_column("Thread", style="cyan", width=10)
        table.add_column("État", style="white", width=12)
        table.add_column("Progression", style="white", width=30)
        table.add_column("Travail", style="dim", width=30)
        
        active_threads = 0
        total_progress = 0
        
        for thread_id in range(self.num_threads):
            state = self.thread_states.get(thread_id, {
                'progress': 0,
                'status': 'idle',
                'work': 'En attente...'
            })
            
            progress = state['progress']
            status = state['status']
            work = state['work']
            
            # Barre de progression
            bar_length = 20
            filled = int(progress / 100 * bar_length)
            bar = "█" * filled + "░" * (bar_length - filled)
            
            # Couleur selon état
            if status == "running":
                color = "green"
                status_text = "[green]● Actif[/green]"
                active_threads += 1
            elif status == "done":
                color = "blue"
                status_text = "[blue]✓ Terminé[/blue]"
            else:
                color = "dim"
                status_text = "[dim]○ Inactif[/dim]"
            
            total_progress += progress
            
            table.add_row(
                f"Thread {thread_id}",
                status_text,
                f"[{color}]{bar}[/{color}] {progress:.0f}%",
                work
            )
        
        avg_progress = total_progress / self.num_threads if self.num_threads > 0 else 0
        
        # Calculer la répartition du travail
        work_distribution = self._calculate_work_distribution()
        
        summary = (
            f"[bold]Threads actifs: {active_threads}/{self.num_threads}[/bold] | "
            f"[bold]Progression moyenne: {avg_progress:.1f}%[/bold]"
        )
        
        if work_distribution:
            summary += f"\n[dim]Répartition: {work_distribution}[/dim]"
        
        return Panel(
            table,
            title=f"[bold cyan]{mode}-thread - Répartition du Travail[/bold cyan]",
            subtitle=summary,
            border_style="cyan"
        )
    
    def _calculate_work_distribution(self) -> str:
        """Calcule et retourne une description de la répartition"""
        if not self.thread_states:
            return ""
        
        # Pour multiplication de matrices, on peut estimer la répartition
        # Chaque thread traite environ 1/num_threads du travail
        work_per_thread = 100 / self.num_threads if self.num_threads > 0 else 0
        
        return f"~{work_per_thread:.1f}% par thread ({self.task_name})"


class RealtimeVisualizer:
    """Visualiseur en temps réel combinant CPU et threads"""
    
    def __init__(self, num_threads: int = 1, task_name: str = "Calcul", mode: str = "MONO"):
        self.cpu_visualizer = CPUVisualizer()
        self.thread_visualizer = ThreadVisualizer(num_threads, task_name)
        self.mode = mode
        self.num_threads = num_threads
        self.running = False
        self.update_thread = None
        self.parent_pid = os.getpid()
    
    def start(self):
        """Démarre la visualisation"""
        self.running = True
        
        def update_loop():
            while self.running:
                # Mettre à jour depuis les processus si multi-thread
                # En mode MONO, on ne met pas à jour depuis les processus car c'est séquentiel
                if self.mode == "MULTI" and self.num_threads > 1:
                    # Ne pas passer num_processes/threads_per_process ici car on ne les connaît pas
                    # Ils seront passés depuis terminal.py
                    self.thread_visualizer.update_from_processes(self.parent_pid)
                elif self.mode == "MONO":
                    # En mode MONO, maintenir le thread 0 comme actif et s'assurer qu'il n'y a qu'un thread
                    if self.thread_visualizer.num_threads > 1:
                        # Réinitialiser pour n'afficher qu'un thread
                        self.thread_visualizer.num_threads = 1
                    self.thread_visualizer.update_thread_state(0, 100, "running", "Exécution séquentielle")
                time.sleep(0.5)
        
        self.update_thread = threading.Thread(target=update_loop, daemon=True)
        self.update_thread.start()
    
    def stop(self):
        """Arrête la visualisation"""
        self.running = False
        if self.update_thread:
            self.update_thread.join(timeout=1.0)
    
    def create_layout(self) -> Group:
        """Crée le layout de visualisation"""
        # CPU par cœur
        cpu_per_core = self.cpu_visualizer.get_cpu_per_core()
        
        # En mode MONO, on peut filtrer pour ne montrer que les cœurs avec activité
        # mais psutil.cpu_percent(percpu=True) montre l'utilisation globale du système
        # donc on accepte que tous les cœurs soient affichés mais on explique que seul un est utilisé
        cpu_panel = self.cpu_visualizer.create_cpu_panel(cpu_per_core, self.mode)
        
        # Threads/Processus
        if self.mode == "MULTI" and self.num_threads > 1:
            thread_panel = self.thread_visualizer.create_thread_panel(self.mode)
        else:
            # Pour mono-thread, afficher qu'un seul thread est actif
            # S'assurer qu'on n'affiche qu'un seul thread
            if self.thread_visualizer.num_threads > 1:
                # Réinitialiser pour n'afficher qu'un thread
                self.thread_visualizer.num_threads = 1
            
            # Mettre à jour le thread 0 comme actif
            self.thread_visualizer.update_thread_state(0, 100, "running", "Exécution séquentielle")
            
            thread_panel = self.thread_visualizer.create_thread_panel(self.mode)
        
        # Utiliser Group pour combiner les panneaux verticalement
        return Group(cpu_panel, thread_panel)
    
    def update_thread_progress(self, thread_id: int, progress: float, work: str = ""):
        """Met à jour la progression d'un thread spécifique"""
        self.thread_visualizer.update_thread_state(thread_id, progress, "running", work)
    
    def mark_thread_done(self, thread_id: int):
        """Marque un thread comme terminé"""
        self.thread_visualizer.update_thread_state(thread_id, 100, "done", "Terminé")


def create_realtime_display(task_func: Callable, num_threads: int, task_name: str, 
                           mode: str = "MONO", **kwargs) -> Dict:
    """
    Crée un affichage en temps réel pendant l'exécution d'une tâche
    
    Args:
        task_func: Fonction de tâche à exécuter
        num_threads: Nombre de threads/processus
        task_name: Nom de la tâche
        mode: "MONO" ou "MULTI"
        **kwargs: Arguments pour task_func
    
    Returns:
        Résultats de la tâche
    """
    visualizer = RealtimeVisualizer(num_threads, task_name, mode)
    visualizer.start()
    
    # Callback pour mettre à jour la progression
    def progress_callback(current, total, description):
        if mode == "MULTI" and num_threads > 1:
            # Estimer la progression par thread
            progress_per_thread = (current / total) * 100 if total > 0 else 0
            # Pour multi-thread, répartir la progression
            threads_done = int((current / total) * num_threads) if total > 0 else 0
            
            for i in range(num_threads):
                if i < threads_done:
                    visualizer.mark_thread_done(i)
                elif i == threads_done:
                    thread_progress = (progress_per_thread - (threads_done * 100 / num_threads)) * num_threads
                    visualizer.update_thread_progress(i, thread_progress, description)
                else:
                    visualizer.update_thread_progress(i, 0, "En attente...")
    
    try:
        # Créer le layout
        layout = visualizer.create_layout()
        
        # Afficher en temps réel
        with Live(layout, console=console, refresh_per_second=2, screen=False) as live:
            # Exécuter la tâche avec callback
            result = task_func(**kwargs, progress_callback=progress_callback)
            
            # Mettre à jour une dernière fois
            time.sleep(0.5)
            layout = visualizer.create_layout()
            live.update(layout)
            time.sleep(1)
        
        visualizer.stop()
        return result
        
    except Exception as e:
        visualizer.stop()
        raise e


# Import nécessaire
import os
import threading
