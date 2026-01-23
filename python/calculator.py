"""
Calculs scientifiques mono-thread et multi-thread

IMPORTANT: En Python, threading ne permet pas de vrai parallélisme pour les calculs CPU-bound
à cause du GIL (Global Interpreter Lock). On utilise multiprocessing pour les calculs CPU-bound.
"""
import numpy as np
import multiprocessing as mp
import time
import threading
from typing import Callable, Dict, Any, Optional
import psutil
import os
import random
import hashlib
from pathlib import Path

class PerformanceMonitor:
    """Monitor de performance pour mesurer CPU, mémoire, etc."""
    
    def __init__(self, monitor_children=False, sampling_interval=0.2):
        """
        Args:
            monitor_children: Si True, monitor aussi les processus enfants (pour multi-processus)
            sampling_interval: Intervalle entre les échantillons en secondes (pour monitoring en arrière-plan)
        """
        self.process = psutil.Process(os.getpid())
        self.monitor_children = monitor_children
        self.sampling_interval = sampling_interval
        self.start_time = None
        self.cpu_samples = []
        self.memory_samples = []
        self.timestamps = []
        self._cpu_initialized = False
        self._monitoring_thread = None
        self._stop_monitoring = False
    
    def start(self):
        """Démarre le monitoring"""
        self.start_time = time.time()
        self.cpu_samples = []
        self.memory_samples = []
        self.timestamps = []
        self._cpu_initialized = False
        self._stop_monitoring = False
        
        # Initialiser cpu_percent en appelant une première fois
        # Cela permet d'obtenir des valeurs correctes lors des appels suivants
        try:
            self.process.cpu_percent()
        except:
            pass
        
        # Démarrer le monitoring en arrière-plan
        self._monitoring_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self._monitoring_thread.start()
    
    def _monitoring_loop(self):
        """Boucle de monitoring en arrière-plan"""
        while not self._stop_monitoring:
            self.sample()
            time.sleep(self.sampling_interval)
    
    def _get_cpu_percent(self):
        """Obtient le pourcentage CPU de manière fiable"""
        try:
            if not self._cpu_initialized:
                # Premier appel pour initialiser
                self.process.cpu_percent(interval=0.1)
                self._cpu_initialized = True
            
            # Obtenir la valeur CPU (interval=None utilise le dernier intervalle)
            cpu = self.process.cpu_percent(interval=None)
            
            # Si on monitor les enfants (multi-processus), ajouter leur CPU
            if self.monitor_children:
                try:
                    children = self.process.children(recursive=True)
                    for child in children:
                        try:
                            child_cpu = child.cpu_percent(interval=None)
                            if child_cpu > 0:
                                cpu += child_cpu
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            pass
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            return max(0.0, cpu)
        except Exception:
            return 0.0
    
    def _get_memory_mb(self):
        """Obtient l'utilisation mémoire en MB"""
        try:
            memory = self.process.memory_info().rss / 1024 / 1024
            
            # Si on monitor les enfants (multi-processus), ajouter leur mémoire
            if self.monitor_children:
                try:
                    children = self.process.children(recursive=True)
                    for child in children:
                        try:
                            child_memory = child.memory_info().rss / 1024 / 1024
                            memory += child_memory
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            pass
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            return memory
        except Exception:
            return 0.0
    
    def sample(self):
        """Prend un échantillon de performance"""
        if self.start_time is None:
            return
        
        elapsed = time.time() - self.start_time
        cpu_percent = self._get_cpu_percent()
        memory_mb = self._get_memory_mb()
        
        self.timestamps.append(elapsed)
        self.cpu_samples.append(cpu_percent)
        self.memory_samples.append(memory_mb)
    
    def stop(self):
        """Arrête le monitoring"""
        self._stop_monitoring = True
        if self._monitoring_thread and self._monitoring_thread.is_alive():
            self._monitoring_thread.join(timeout=1.0)
        self.sample()
    
    def get_stats(self):
        """Retourne les statistiques"""
        # Filtrer les valeurs invalides
        valid_cpu = [c for c in self.cpu_samples if c >= 0]
        valid_memory = [m for m in self.memory_samples if m >= 0]
        
        return {
            'timestamps': self.timestamps,
            'cpu': self.cpu_samples,
            'memory': self.memory_samples,
            'avg_cpu': np.mean(valid_cpu) if valid_cpu else 0,
            'max_cpu': np.max(valid_cpu) if valid_cpu else 0,
            'avg_memory': np.mean(valid_memory) if valid_memory else 0,
            'max_memory': np.max(valid_memory) if valid_memory else 0
        }


def matrix_multiply_mono(A, B, progress_callback: Callable = None):
    """
    Multiplication de matrices mono-thread
    
    Args:
        A, B: Matrices numpy
        progress_callback: Fonction appelée avec (current, total, description)
    """
    n = A.shape[0]
    C = np.zeros((n, n))
    
    start_time = time.time()
    
    # Utiliser np.dot pour chaque ligne (plus efficace que boucle imbriquée)
    for i in range(n):
        # Calculer toute la ligne i en une seule opération
        C[i, :] = np.dot(A[i, :], B)
        
        if progress_callback and i % max(1, n // 100) == 0:
            progress_callback(i + 1, n, f"Calcul ligne {i+1}/{n}")
    
    elapsed = time.time() - start_time
    
    return C, elapsed


def _worker_process(args):
    """
    Worker process pour multiplication de matrices
    Utilise multiprocessing pour contourner le GIL
    """
    start_row, end_row, A, B, n, process_id = args
    
    # Créer une copie locale de la partie de C à calculer
    C_part = np.zeros((end_row - start_row, n))
    
    # Calculer les lignes assignées à ce processus
    for i in range(start_row, end_row):
        for j in range(n):
            C_part[i - start_row, j] = np.dot(A[i, :], B[:, j])
    
    return start_row, end_row, C_part, process_id


def _worker_process_with_threads(args):
    """
    Worker process avec multi-threading interne
    
    ATTENTION: En Python, threading ne permet PAS de vrai parallélisme pour CPU-bound
    à cause du GIL. Cette fonction est donc inefficace pour les calculs CPU-bound.
    Pour de meilleures performances, utilisez threads_per_process=1 et augmentez
    le nombre de processus à la place.
    """
    start_row, end_row, A, B, n, process_id, threads_per_process = args
    
    rows_in_chunk = end_row - start_row
    C_part = np.zeros((rows_in_chunk, n))
    
    # Diviser les lignes de ce processus entre les threads
    rows_per_thread = rows_in_chunk // threads_per_process
    
    def thread_worker(thread_id):
        """Worker thread pour calculer une portion de lignes"""
        thread_start = start_row + thread_id * rows_per_thread
        thread_end = start_row + (thread_id + 1) * rows_per_thread if thread_id < threads_per_process - 1 else end_row
        
        # Calculer les lignes assignées à ce thread
        # Utiliser np.dot pour chaque ligne (plus efficace)
        for i in range(thread_start, thread_end):
            C_part[i - start_row, :] = np.dot(A[i, :], B)
    
    # Créer et démarrer les threads
    # NOTE: Avec le GIL, ces threads ne s'exécutent pas vraiment en parallèle
    # pour les calculs CPU-bound. C'est pourquoi cette approche est inefficace.
    threads = []
    for t in range(threads_per_process):
        thread = threading.Thread(target=thread_worker, args=(t,))
        thread.start()
        threads.append(thread)
    
    # Attendre que tous les threads terminent
    for thread in threads:
        thread.join()
    
    return start_row, end_row, C_part, process_id


def matrix_multiply_multi(A, B, num_threads=4, progress_callback: Callable = None, 
                         num_processes=None, threads_per_process=None):
    """
    Multiplication de matrices multi-processus (multiprocessing)
    
    IMPORTANT: Utilise multiprocessing au lieu de threading pour contourner le GIL.
    Le GIL (Global Interpreter Lock) empêche le vrai parallélisme avec threading
    pour les calculs CPU-bound en Python.
    
    Args:
        A, B: Matrices numpy
        num_threads: Nombre de processus (appelé threads pour compatibilité)
        progress_callback: Fonction appelée avec (current, total, description)
        num_processes: Nombre de processus (si None, utilise num_threads)
        threads_per_process: Nombre de threads par processus (si None, utilise 1 thread par processus)
    
    Si threads_per_process > 1, utilise une approche hybride:
    - Plusieurs processus (multiprocessing)
    - Chaque processus utilise plusieurs threads (threading)
    """
    n = A.shape[0]
    C = np.zeros((n, n))
    
    # Déterminer la configuration
    if num_processes is None:
        num_processes = num_threads
    if threads_per_process is None:
        threads_per_process = 1
    
    use_hybrid = threads_per_process > 1
    
    # Calculer le nombre de lignes par processus
    rows_per_process = n // num_processes
    
    # Préparer les arguments pour chaque processus
    process_args = []
    for t in range(num_processes):
        start_row = t * rows_per_process
        end_row = (t + 1) * rows_per_process if t < num_processes - 1 else n
        if use_hybrid:
            process_args.append((start_row, end_row, A, B, n, t, threads_per_process))
        else:
            process_args.append((start_row, end_row, A, B, n, t))
    
    start_time = time.time()
    
    # Utiliser multiprocessing.Pool pour paralléliser
    # Chaque processus a son propre interpréteur Python, donc pas de GIL
    with mp.Pool(processes=num_processes) as pool:
        # Choisir la fonction worker appropriée
        worker_func = _worker_process_with_threads if use_hybrid else _worker_process
        
        # Utiliser map_async avec callback pour avoir des mises à jour en temps réel
        # Cela permet de suivre l'activité pendant l'exécution
        results_map = {}
        completed_count = [0]  # Utiliser une liste pour pouvoir modifier dans le callback
        
        def result_callback(result):
            """Callback appelé quand un processus termine"""
            start_row, end_row, C_part, process_id = result
            results_map[process_id] = (start_row, end_row, C_part)
            completed_count[0] += 1
            if progress_callback:
                mode = f"{num_processes} processus × {threads_per_process} threads" if use_hybrid else f"{num_processes} processus"
                progress_callback(
                    completed_count[0],
                    num_processes,
                    f"Processus {process_id+1}/{num_processes}: Lignes {start_row+1}-{end_row} terminées ({mode})"
                )
        
        # Lancer tous les calculs en parallèle avec callback
        async_results = []
        for args_tuple in process_args:
            # apply_async attend les arguments comme un tuple dans args
            # args_tuple est déjà un tuple (start_row, end_row, A, B, n, process_id, ...)
            async_result = pool.apply_async(worker_func, args=args_tuple, callback=result_callback)
            async_results.append(async_result)
        
        # Attendre que tous les processus terminent et récupérer les résultats
        for async_result in async_results:
            try:
                async_result.get()  # Attendre et récupérer le résultat (même si callback l'a déjà traité)
            except Exception as e:
                # Si erreur, continuer avec les autres
                pass
        
        # Combiner les résultats dans l'ordre
        for process_id in range(num_processes):
            if process_id in results_map:
                start_row, end_row, C_part = results_map[process_id]
                C[start_row:end_row, :] = C_part
    
    elapsed = time.time() - start_time
    
    return C, elapsed


def run_comparison(matrix_size=1000, num_threads=4, progress_callback: Callable = None,
                  num_processes=None, threads_per_process=None):
    """
    Exécute une comparaison complète mono vs multi-thread
    
    Args:
        matrix_size: Taille de la matrice
        num_threads: Nombre total de threads/processus (pour compatibilité)
        progress_callback: Callback de progression
        num_processes: Nombre de processus (si None, utilise num_threads)
        threads_per_process: Nombre de threads par processus (si None, utilise 1)
    
    Si threads_per_process > 1, utilise une approche hybride multi-processus × multi-thread.
    
    Returns:
        Dict avec les résultats et statistiques
    """
    # Configuration par défaut
    if num_processes is None:
        num_processes = num_threads
    if threads_per_process is None:
        threads_per_process = 1
    
    total_threads = num_processes * threads_per_process
    
    results = {
        'task_type': 'matrix',
        'type': 'matrix_multiply',  # Compatibilité
        'matrix_size': matrix_size,
        'num_threads': total_threads,  # Total pour compatibilité
        'num_processes': num_processes,
        'threads_per_process': threads_per_process,
        'timestamp': time.time(),
        'language': 'Python',
        'hybrid_mode': threads_per_process > 1
    }
    
    # Générer matrices aléatoires
    if progress_callback:
        progress_callback(0, 100, "Génération des matrices...")
    
    A = np.random.rand(matrix_size, matrix_size).astype(np.float64)
    B = np.random.rand(matrix_size, matrix_size).astype(np.float64)
    
    # MONO-THREAD
    if progress_callback:
        progress_callback(10, 100, "Démarrage calcul MONO-THREAD (séquentiel)...")
    
    monitor_mono = PerformanceMonitor()
    monitor_mono.start()
    
    def mono_progress(current, total, desc):
        if progress_callback:
            progress = 10 + (current / total) * 40
            progress_callback(int(progress), 100, f"MONO: {desc}")
        monitor_mono.sample()
    
    C_mono, time_mono = matrix_multiply_mono(A, B, mono_progress)
    monitor_mono.stop()
    
    results['mono_time'] = float(time_mono)
    results['mono_stats'] = monitor_mono.get_stats()
    
    # Vérification (petit échantillon)
    if progress_callback:
        progress_callback(50, 100, "Vérification des résultats...")
    
    # MULTI-PROCESSUS (multiprocessing) avec ou sans threads par processus
    if progress_callback:
        if threads_per_process > 1:
            progress_callback(55, 100, f"Démarrage calcul HYBRIDE ({num_processes} processus × {threads_per_process} threads)...")
        else:
            progress_callback(55, 100, "Démarrage calcul MULTI-PROCESSUS (parallèle)...")
    
    # Monitor avec enfants pour capturer tous les processus
    monitor_multi = PerformanceMonitor(monitor_children=True)
    monitor_multi.start()
    
    def multi_progress(current, total, desc):
        if progress_callback:
            progress = 55 + (current / total) * 40
            progress_callback(int(progress), 100, f"MULTI: {desc}")
        monitor_multi.sample()
    
    C_multi, time_multi = matrix_multiply_multi(A, B, num_threads, multi_progress,
                                                num_processes=num_processes,
                                                threads_per_process=threads_per_process)
    monitor_multi.stop()
    
    results['multi_time'] = float(time_multi)
    results['multi_stats'] = monitor_multi.get_stats()
    
    # Calcul du speedup
    speedup = time_mono / time_multi if time_multi > 0 else 0
    results['speedup'] = float(speedup)
    results['efficiency'] = float(speedup / num_threads)
    
    # Vérification que les résultats sont identiques (avec tolérance)
    if progress_callback:
        progress_callback(95, 100, "Vérification de la cohérence des résultats...")
    
    max_diff = np.max(np.abs(C_mono - C_multi))
    results['max_difference'] = float(max_diff)
    # Convertir le booléen numpy en bool Python pour JSON
    results['results_match'] = bool(max_diff < 1e-5)
    
    if progress_callback:
        progress_callback(100, 100, "Calcul terminé!")
    
    return results


# ============================================================================
# SIMULATION MONTE CARLO (Calcul de Pi)
# ============================================================================

def monte_carlo_pi_mono(iterations=10000000, progress_callback: Callable = None):
    """
    Calcul de Pi par méthode Monte Carlo mono-thread
    
    Complexité: O(n) où n = nombre d'itérations
    """
    inside_circle = 0
    
    for i in range(iterations):
        x = random.random()
        y = random.random()
        
        if x*x + y*y <= 1.0:
            inside_circle += 1
        
        if progress_callback and i % (iterations // 100) == 0:
            progress = (i / iterations) * 100
            progress_callback(int(progress), 100, f"Itération {i:,}/{iterations:,}")
    
    pi_estimate = 4.0 * inside_circle / iterations
    return pi_estimate


def _monte_carlo_worker(args):
    """Worker pour Monte Carlo multi-processus"""
    start_iter, end_iter = args
    inside_circle = 0
    
    for i in range(start_iter, end_iter):
        x = random.random()
        y = random.random()
        if x*x + y*y <= 1.0:
            inside_circle += 1
    
    return inside_circle


def monte_carlo_pi_multi(iterations=10000000, num_threads=4, progress_callback: Callable = None):
    """
    Calcul de Pi par méthode Monte Carlo multi-processus
    
    Complexité: O(n/p) où p = nombre de threads
    """
    iterations_per_thread = iterations // num_threads
    
    process_args = []
    for t in range(num_threads):
        start_iter = t * iterations_per_thread
        end_iter = (t + 1) * iterations_per_thread if t < num_threads - 1 else iterations
        process_args.append((start_iter, end_iter))
    
    inside_circle_total = 0
    
    with mp.Pool(processes=num_threads) as pool:
        results = pool.map(_monte_carlo_worker, process_args)
        inside_circle_total = sum(results)
        
        if progress_callback:
            for i in range(num_threads):
                progress_callback(int((i+1) * 100 / num_threads), 100, 
                                f"Thread {i+1}/{num_threads} terminé")
    
    pi_estimate = 4.0 * inside_circle_total / iterations
    return pi_estimate


def run_monte_carlo_comparison(iterations=10000000, num_threads=4, progress_callback: Callable = None):
    """
    Exécute une comparaison Monte Carlo mono vs multi-thread
    """
    results = {
        'task_type': 'monte_carlo',
        'type': 'monte_carlo',  # Compatibilité
        'iterations': iterations,
        'num_threads': num_threads,
        'timestamp': time.time(),
        'language': 'Python'
    }
    
    # MONO-THREAD
    if progress_callback:
        progress_callback(10, 100, "Démarrage Monte Carlo MONO-THREAD...")
    
    monitor_mono = PerformanceMonitor()
    monitor_mono.start()
    
    def mono_progress(current, total, desc):
        if progress_callback:
            progress = 10 + (current / total) * 40
            progress_callback(int(progress), 100, f"MONO: {desc}")
        monitor_mono.sample()
    
    start_time = time.time()
    pi_mono = monte_carlo_pi_mono(iterations, mono_progress)
    time_mono = time.time() - start_time
    monitor_mono.stop()
    
    results['mono_time'] = float(time_mono)
    results['mono_result'] = float(pi_mono)
    results['mono_stats'] = monitor_mono.get_stats()
    
    # MULTI-THREAD
    if progress_callback:
        progress_callback(55, 100, "Démarrage Monte Carlo MULTI-THREAD...")
    
    monitor_multi = PerformanceMonitor(monitor_children=True)
    monitor_multi.start()
    
    def multi_progress(current, total, desc):
        if progress_callback:
            progress = 55 + (current / total) * 40
            progress_callback(int(progress), 100, f"MULTI: {desc}")
        monitor_multi.sample()
    
    start_time = time.time()
    pi_multi = monte_carlo_pi_multi(iterations, num_threads, multi_progress)
    time_multi = time.time() - start_time
    monitor_multi.stop()
    
    results['multi_time'] = float(time_multi)
    results['multi_result'] = float(pi_multi)
    results['multi_stats'] = monitor_multi.get_stats()
    
    # Calcul du speedup
    speedup = time_mono / time_multi if time_multi > 0 else 0
    results['speedup'] = float(speedup)
    results['efficiency'] = float(speedup / num_threads)
    
    # Erreur relative par rapport à Pi réel
    import math
    results['mono_error'] = abs(pi_mono - math.pi) / math.pi
    results['multi_error'] = abs(pi_multi - math.pi) / math.pi
    
    if progress_callback:
        progress_callback(100, 100, "Calcul terminé!")
    
    return results


# ============================================================================
# CALCULS STATISTIQUES (Moyenne, Min, Max, Variance)
# ============================================================================

def statistics_mono(data, progress_callback: Callable = None):
    """
    Calculs statistiques mono-thread
    
    Complexité: O(n) - une passe sur le tableau
    """
    n = len(data)
    
    # Min et Max
    min_val = data[0]
    max_val = data[0]
    total = 0.0
    
    for i, val in enumerate(data):
        if val < min_val:
            min_val = val
        if val > max_val:
            max_val = val
        total += val
        
        if progress_callback and i % (n // 100) == 0:
            progress = (i / n) * 100
            progress_callback(int(progress), 100, f"Traitement élément {i:,}/{n:,}")
    
    mean = total / n
    
    # Variance
    variance_sum = 0.0
    for val in data:
        variance_sum += (val - mean) ** 2
    
    variance = variance_sum / n
    
    return {
        'mean': mean,
        'min': min_val,
        'max': max_val,
        'variance': variance,
        'std_dev': np.sqrt(variance)
    }


def _statistics_sum_worker(chunk):
    """Worker pour calculer la somme d'un chunk (utilisé pour la moyenne)"""
    return sum(chunk)


def _statistics_worker(args):
    """Worker pour statistiques multi-processus"""
    chunk_data, global_mean = args
    
    local_min = chunk_data[0]
    local_max = chunk_data[0]
    local_sum = 0.0
    variance_sum = 0.0
    
    for val in chunk_data:
        if val < local_min:
            local_min = val
        if val > local_max:
            local_max = val
        local_sum += val
        variance_sum += (val - global_mean) ** 2
    
    return {
        'min': local_min,
        'max': local_max,
        'sum': local_sum,
        'variance_sum': variance_sum,
        'count': len(chunk_data)
    }


def statistics_multi(data, num_threads=4, progress_callback: Callable = None):
    """
    Calculs statistiques multi-processus
    
    Complexité: O(n/p + p) où p = nombre de threads
    """
    n = len(data)
    chunk_size = n // num_threads
    
    # D'abord calculer la moyenne globale (nécessaire pour la variance)
    if progress_callback:
        progress_callback(10, 100, "Calcul de la moyenne globale...")
    
    # Calcul rapide de la moyenne en parallèle
    process_args_sum = []
    for t in range(num_threads):
        start_idx = t * chunk_size
        end_idx = (t + 1) * chunk_size if t < num_threads - 1 else n
        process_args_sum.append((data[start_idx:end_idx], 0.0))  # mean pas encore connu
    
    with mp.Pool(processes=num_threads) as pool:
        # Calculer les sommes partielles
        sums = pool.map(_statistics_sum_worker, [chunk for chunk, _ in process_args_sum])
        global_mean = sum(sums) / n
    
    if progress_callback:
        progress_callback(30, 100, f"Moyenne calculée: {global_mean:.4f}")
    
    # Maintenant calculer min, max, variance avec la moyenne connue
    process_args = []
    for t in range(num_threads):
        start_idx = t * chunk_size
        end_idx = (t + 1) * chunk_size if t < num_threads - 1 else n
        process_args.append((data[start_idx:end_idx], global_mean))
    
    with mp.Pool(processes=num_threads) as pool:
        results = pool.map(_statistics_worker, process_args)
        
        if progress_callback:
            progress_callback(70, 100, "Combinaison des résultats...")
        
        # Réduire les résultats
        global_min = min(r['min'] for r in results)
        global_max = max(r['max'] for r in results)
        global_variance_sum = sum(r['variance_sum'] for r in results)
        
        variance = global_variance_sum / n
    
    if progress_callback:
        progress_callback(100, 100, "Statistiques calculées!")
    
    return {
        'mean': global_mean,
        'min': global_min,
        'max': global_max,
        'variance': variance,
        'std_dev': np.sqrt(variance)
    }


def run_statistics_comparison(array_size=1000000, num_threads=4, progress_callback: Callable = None):
    """
    Exécute une comparaison de calculs statistiques mono vs multi-thread
    """
    results = {
        'task_type': 'statistics',
        'type': 'statistics',  # Compatibilité
        'array_size': array_size,
        'num_threads': num_threads,
        'timestamp': time.time(),
        'language': 'Python'
    }
    
    # Générer des données aléatoires
    if progress_callback:
        progress_callback(5, 100, f"Génération de {array_size:,} nombres aléatoires...")
    
    data = np.random.rand(array_size).astype(np.float64)
    
    # MONO-THREAD
    if progress_callback:
        progress_callback(10, 100, "Démarrage statistiques MONO-THREAD...")
    
    monitor_mono = PerformanceMonitor()
    monitor_mono.start()
    
    def mono_progress(current, total, desc):
        if progress_callback:
            progress = 10 + (current / total) * 40
            progress_callback(int(progress), 100, f"MONO: {desc}")
        monitor_mono.sample()
    
    start_time = time.time()
    stats_mono = statistics_mono(data, mono_progress)
    time_mono = time.time() - start_time
    monitor_mono.stop()
    
    results['mono_time'] = float(time_mono)
    results['mono_stats_result'] = stats_mono
    results['mono_stats'] = monitor_mono.get_stats()
    
    # MULTI-THREAD
    if progress_callback:
        progress_callback(55, 100, "Démarrage statistiques MULTI-THREAD...")
    
    monitor_multi = PerformanceMonitor(monitor_children=True)
    monitor_multi.start()
    
    def multi_progress(current, total, desc):
        if progress_callback:
            progress = 55 + (current / total) * 40
            progress_callback(int(progress), 100, f"MULTI: {desc}")
        monitor_multi.sample()
    
    start_time = time.time()
    stats_multi = statistics_multi(data, num_threads, multi_progress)
    time_multi = time.time() - start_time
    monitor_multi.stop()
    
    results['multi_time'] = float(time_multi)
    results['multi_stats_result'] = stats_multi
    results['multi_stats'] = monitor_multi.get_stats()
    
    # Calcul du speedup
    speedup = time_mono / time_multi if time_multi > 0 else 0
    results['speedup'] = float(speedup)
    results['efficiency'] = float(speedup / num_threads)
    
    # Vérification que les résultats sont identiques
    results['results_match'] = (
        abs(stats_mono['mean'] - stats_multi['mean']) < 1e-10 and
        abs(stats_mono['min'] - stats_multi['min']) < 1e-10 and
        abs(stats_mono['max'] - stats_multi['max']) < 1e-10
    )
    
    if progress_callback:
        progress_callback(100, 100, "Calcul terminé!")
    
    return results


# ============================================================================
# TRAITEMENT DE FICHIERS (Hash/Compression simulée)
# ============================================================================

def process_files_mono(file_paths, progress_callback: Callable = None):
    """
    Traitement de fichiers mono-thread (calcul de hash)
    
    Complexité: O(n*m) où n = nombre de fichiers, m = taille moyenne
    """
    results = []
    total_files = len(file_paths)
    
    for i, file_path in enumerate(file_paths):
        path = Path(file_path)
        if path.exists():
            # Simuler traitement: calculer hash MD5
            with open(path, 'rb') as f:
                file_content = f.read()
                file_hash = hashlib.md5(file_content).hexdigest()
                file_size = len(file_content)
            
            results.append({
                'file': str(file_path),
                'hash': file_hash,
                'size': file_size
            })
        else:
            # Créer un fichier factice pour la démo
            content = b'0' * 1024 * 100  # 100KB
            file_hash = hashlib.md5(content).hexdigest()
            results.append({
                'file': str(file_path),
                'hash': file_hash,
                'size': len(content)
            })
        
        if progress_callback:
            progress = ((i + 1) / total_files) * 100
            progress_callback(int(progress), 100, f"Traitement fichier {i+1}/{total_files}")
    
    return results


def _file_worker(args):
    """Worker pour traitement de fichiers multi-processus"""
    file_path = args
    path = Path(file_path)
    
    if path.exists():
        with open(path, 'rb') as f:
            file_content = f.read()
            file_hash = hashlib.md5(file_content).hexdigest()
            file_size = len(file_content)
    else:
        # Créer un fichier factice
        content = b'0' * 1024 * 100
        file_hash = hashlib.md5(content).hexdigest()
        file_size = len(content)
    
    return {
        'file': str(file_path),
        'hash': file_hash,
        'size': file_size
    }


def process_files_multi(file_paths, num_threads=4, progress_callback: Callable = None):
    """
    Traitement de fichiers multi-processus
    
    Complexité: O(n*m/p) où p = nombre de threads
    """
    with mp.Pool(processes=num_threads) as pool:
        results = pool.map(_file_worker, file_paths)
        
        if progress_callback:
            for i in range(len(file_paths)):
                progress = ((i + 1) / len(file_paths)) * 100
                progress_callback(int(progress), 100, f"Fichier {i+1}/{len(file_paths)} traité")
    
    return results


def run_file_processing_comparison(num_files=20, file_size_kb=100, num_threads=4, progress_callback: Callable = None):
    """
    Exécute une comparaison de traitement de fichiers mono vs multi-thread
    """
    results = {
        'task_type': 'file_processing',
        'type': 'file_processing',  # Compatibilité
        'num_files': num_files,
        'file_size_kb': file_size_kb,
        'num_threads': num_threads,
        'timestamp': time.time(),
        'language': 'Python'
    }
    
    # Créer des fichiers de test
    if progress_callback:
        progress_callback(5, 100, f"Création de {num_files} fichiers de test...")
    
    test_dir = Path('test_files')
    test_dir.mkdir(exist_ok=True)
    
    file_paths = []
    for i in range(num_files):
        file_path = test_dir / f'test_file_{i}.dat'
        # Créer fichier avec contenu aléatoire
        content = os.urandom(file_size_kb * 1024)
        with open(file_path, 'wb') as f:
            f.write(content)
        file_paths.append(str(file_path))
    
    # MONO-THREAD
    if progress_callback:
        progress_callback(20, 100, "Démarrage traitement MONO-THREAD...")
    
    monitor_mono = PerformanceMonitor()
    monitor_mono.start()
    
    def mono_progress(current, total, desc):
        if progress_callback:
            progress = 20 + (current / total) * 30
            progress_callback(int(progress), 100, f"MONO: {desc}")
        monitor_mono.sample()
    
    start_time = time.time()
    results_mono = process_files_mono(file_paths, mono_progress)
    time_mono = time.time() - start_time
    monitor_mono.stop()
    
    results['mono_time'] = float(time_mono)
    results['mono_results'] = results_mono
    results['mono_stats'] = monitor_mono.get_stats()
    
    # MULTI-THREAD
    if progress_callback:
        progress_callback(55, 100, "Démarrage traitement MULTI-THREAD...")
    
    monitor_multi = PerformanceMonitor(monitor_children=True)
    monitor_multi.start()
    
    def multi_progress(current, total, desc):
        if progress_callback:
            progress = 55 + (current / total) * 40
            progress_callback(int(progress), 100, f"MULTI: {desc}")
        monitor_multi.sample()
    
    start_time = time.time()
    results_multi = process_files_multi(file_paths, num_threads, multi_progress)
    time_multi = time.time() - start_time
    monitor_multi.stop()
    
    results['multi_time'] = float(time_multi)
    results['multi_results'] = results_multi
    results['multi_stats'] = monitor_multi.get_stats()
    
    # Calcul du speedup
    speedup = time_mono / time_multi if time_multi > 0 else 0
    results['speedup'] = float(speedup)
    results['efficiency'] = float(speedup / num_threads)
    
    # Vérification que les résultats sont identiques
    hashes_match = all(
        r1['hash'] == r2['hash'] 
        for r1, r2 in zip(results_mono, results_multi)
    )
    results['results_match'] = hashes_match
    
    if progress_callback:
        progress_callback(100, 100, "Traitement terminé!")
    
    return results
