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
    
    total_ops = n * n
    current_op = 0
    
    start_time = time.time()
    
    for i in range(n):
        for j in range(n):
            C[i, j] = np.dot(A[i, :], B[:, j])
            current_op += 1
            
            if progress_callback and current_op % (total_ops // 100) == 0:
                progress = current_op / total_ops
                progress_callback(current_op, total_ops, f"Calcul ligne {i+1}/{n}, colonne {j+1}/{n}")
    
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


def matrix_multiply_multi(A, B, num_threads=4, progress_callback: Callable = None):
    """
    Multiplication de matrices multi-processus (multiprocessing)
    
    IMPORTANT: Utilise multiprocessing au lieu de threading pour contourner le GIL.
    Le GIL (Global Interpreter Lock) empêche le vrai parallélisme avec threading
    pour les calculs CPU-bound en Python.
    
    Args:
        A, B: Matrices numpy
        num_threads: Nombre de processus (appelé threads pour compatibilité)
        progress_callback: Fonction appelée avec (current, total, description)
    """
    n = A.shape[0]
    C = np.zeros((n, n))
    
    # Calculer le nombre de lignes par processus
    rows_per_process = n // num_threads
    
    # Préparer les arguments pour chaque processus
    process_args = []
    for t in range(num_threads):
        start_row = t * rows_per_process
        end_row = (t + 1) * rows_per_process if t < num_threads - 1 else n
        process_args.append((start_row, end_row, A, B, n, t))
    
    start_time = time.time()
    
    # Utiliser multiprocessing.Pool pour paralléliser
    # Chaque processus a son propre interpréteur Python, donc pas de GIL
    with mp.Pool(processes=num_threads) as pool:
        # Lancer les calculs en parallèle
        results = pool.map(_worker_process, process_args)
        
        # Combiner les résultats
        completed = 0
        for start_row, end_row, C_part, process_id in results:
            C[start_row:end_row, :] = C_part
            completed += 1
            if progress_callback:
                progress_callback(
                    completed,
                    num_threads,
                    f"Processus {process_id+1}/{num_threads}: Lignes {start_row+1}-{end_row} complétées"
                )
    
    elapsed = time.time() - start_time
    
    return C, elapsed


def run_comparison(matrix_size=1000, num_threads=4, progress_callback: Callable = None):
    """
    Exécute une comparaison complète mono vs multi-thread
    
    Returns:
        Dict avec les résultats et statistiques
    """
    results = {
        'matrix_size': matrix_size,
        'num_threads': num_threads,
        'timestamp': time.time()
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
    
    # MULTI-PROCESSUS (multiprocessing)
    if progress_callback:
        progress_callback(55, 100, "Démarrage calcul MULTI-PROCESSUS (parallèle)...")
    
    # Monitor avec enfants pour capturer tous les processus
    monitor_multi = PerformanceMonitor(monitor_children=True)
    monitor_multi.start()
    
    def multi_progress(current, total, desc):
        if progress_callback:
            progress = 55 + (current / total) * 40
            progress_callback(int(progress), 100, f"MULTI: {desc}")
        monitor_multi.sample()
    
    C_multi, time_multi = matrix_multiply_multi(A, B, num_threads, multi_progress)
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
