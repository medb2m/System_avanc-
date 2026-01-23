"""
Moniteur de processus amélioré pour capturer CPU/mémoire même pour processus rapides
"""
import threading
import time
import psutil

class ProcessMonitor:
    """Moniteur de processus avec thread séparé pour capture rapide"""
    
    def __init__(self, pid, sampling_interval=0.01):
        """
        Args:
            pid: PID du processus à monitorer
            sampling_interval: Intervalle entre échantillons (secondes)
        """
        self.pid = pid
        self.sampling_interval = sampling_interval
        self.timestamps = []
        self.cpu_samples = []
        self.memory_samples = []
        self.is_running = False
        self.monitor_thread = None
        self.start_time = None
        self.process = None
        
        try:
            self.process = psutil.Process(pid)
            self.process.cpu_percent()  # Initialiser
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    
    def _monitor_loop(self):
        """Boucle de monitoring dans thread séparé"""
        while self.is_running:
            try:
                elapsed = time.time() - self.start_time
                cpu_percent = 0.0
                memory_mb = 0.0
                
                if self.process:
                    try:
                        cpu_percent = self.process.cpu_percent(interval=0.0)
                        mem_info = self.process.memory_info()
                        memory_mb = mem_info.rss / 1024 / 1024
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        # Processus terminé
                        break
                
                self.timestamps.append(elapsed)
                self.cpu_samples.append(cpu_percent)
                self.memory_samples.append(memory_mb)
                
                time.sleep(self.sampling_interval)
            except Exception:
                break
    
    def start(self):
        """Démarre le monitoring"""
        if not self.process:
            return
        
        self.is_running = True
        self.start_time = time.time()
        self.timestamps = []
        self.cpu_samples = []
        self.memory_samples = []
        
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
    
    def stop(self):
        """Arrête le monitoring"""
        self.is_running = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1.0)
        
        # Capturer un dernier échantillon
        try:
            if self.process and self.start_time:
                elapsed = time.time() - self.start_time
                cpu_percent = self.process.cpu_percent(interval=0.0)
                mem_info = self.process.memory_info()
                memory_mb = mem_info.rss / 1024 / 1024
                
                self.timestamps.append(elapsed)
                self.cpu_samples.append(cpu_percent)
                self.memory_samples.append(memory_mb)
        except:
            pass
    
    def get_stats(self):
        """Retourne les statistiques collectées"""
        if not self.timestamps:
            return {
                'timestamps': [],
                'cpu': [],
                'memory': [],
                'avg_cpu': 0,
                'max_cpu': 0,
                'avg_memory': 0,
                'max_memory': 0
            }
        
        return {
            'timestamps': self.timestamps,
            'cpu': self.cpu_samples,
            'memory': self.memory_samples,
            'avg_cpu': sum(self.cpu_samples) / len(self.cpu_samples) if self.cpu_samples else 0,
            'max_cpu': max(self.cpu_samples) if self.cpu_samples else 0,
            'avg_memory': sum(self.memory_samples) / len(self.memory_samples) if self.memory_samples else 0,
            'max_memory': max(self.memory_samples) if self.memory_samples else 0
        }
