"""
Module d'analyse de complexité algorithmique et estimation théorique du temps
"""
import ast
import inspect
import time
import numpy as np
from typing import Dict, Callable, Any, Tuple

class ComplexityAnalyzer:
    """Analyseur de complexité algorithmique"""
    
    # Complexités de base par opération (en nanosecondes approximatives)
    OPERATION_COSTS = {
        'assignment': 1,
        'arithmetic': 2,
        'comparison': 1,
        'array_access': 3,
        'function_call': 10,
        'loop_overhead': 5,
    }
    
    def __init__(self):
        self.analysis_cache = {}
    
    def analyze_function(self, func: Callable) -> Dict[str, Any]:
        """
        Analyse la complexité d'une fonction
        
        Returns:
            Dict avec 'complexity', 'operations', 'estimated_time'
        """
        func_name = func.__name__
        if func_name in self.analysis_cache:
            return self.analysis_cache[func_name]
        
        source = inspect.getsource(func)
        tree = ast.parse(source)
        
        analysis = {
            'complexity': 'O(1)',
            'operations': 0,
            'nested_loops': 0,
            'estimated_time_ns': 0
        }
        
        # Analyser l'AST pour trouver les boucles
        for node in ast.walk(tree):
            if isinstance(node, ast.For):
                analysis['nested_loops'] += 1
            elif isinstance(node, ast.While):
                analysis['nested_loops'] += 1
        
        # Déterminer la complexité basée sur les boucles
        if analysis['nested_loops'] == 0:
            analysis['complexity'] = 'O(1)'
        elif analysis['nested_loops'] == 1:
            analysis['complexity'] = 'O(n)'
        elif analysis['nested_loops'] == 2:
            analysis['complexity'] = 'O(n²)'
        elif analysis['nested_loops'] == 3:
            analysis['complexity'] = 'O(n³)'
        else:
            analysis['complexity'] = f'O(n^{analysis["nested_loops"]})'
        
        self.analysis_cache[func_name] = analysis
        return analysis
    
    def estimate_time(self, complexity: str, n: int, base_time_ns: float = 1.0) -> float:
        """
        Estime le temps d'exécution théorique
        
        Args:
            complexity: Complexité (ex: 'O(n²)')
            n: Taille de l'entrée
            base_time_ns: Temps de base par opération en nanosecondes
        
        Returns:
            Temps estimé en secondes
        """
        if complexity == 'O(1)':
            operations = 1
        elif complexity == 'O(n)':
            operations = n
        elif complexity == 'O(n²)':
            operations = n * n
        elif complexity == 'O(n³)':
            operations = n * n * n
        elif complexity.startswith('O(n^'):
            # Extraire l'exposant
            exp = int(complexity[4:-1])
            operations = n ** exp
        elif complexity == 'O(log n)':
            operations = np.log2(n) if n > 0 else 1
        elif complexity == 'O(n log n)':
            operations = n * np.log2(n) if n > 0 else n
        else:
            operations = n  # Par défaut
        
        # Temps estimé = nombre d'opérations * temps par opération
        estimated_ns = operations * base_time_ns
        return estimated_ns / 1e9  # Convertir en secondes
    
    def benchmark_function(self, func: Callable, *args, **kwargs) -> Dict[str, Any]:
        """
        Benchmark une fonction et compare avec l'estimation théorique
        
        Returns:
            Dict avec temps réel, temps estimé, erreur relative
        """
        # Analyser la complexité
        analysis = self.analyze_function(func)
        
        # Mesurer le temps réel
        start = time.perf_counter()
        result = func(*args, **kwargs)
        real_time = time.perf_counter() - start
        
        # Estimer le temps théorique (nécessite de connaître n)
        # Pour l'instant, on retourne juste le temps réel
        return {
            'real_time': real_time,
            'complexity': analysis['complexity'],
            'nested_loops': analysis['nested_loops'],
            'result': result
        }


# Analyseurs spécialisés pour chaque type de tâche
class MatrixComplexityAnalyzer:
    """Analyseur spécialisé pour la multiplication de matrices"""
    
    @staticmethod
    def analyze_mono(n: int) -> Dict[str, Any]:
        """
        Analyse la complexité de la multiplication mono-thread
        
        Complexité: O(n³) - 3 boucles imbriquées
        Opérations: n³ multiplications + n³ additions
        """
        operations = 2 * n * n * n  # Multiplications + additions
        complexity = 'O(n³)'
        
        # Estimation basée sur des benchmarks réels
        # ~1ns par opération flottante sur CPU moderne
        base_time_per_op_ns = 1.0
        estimated_time = (operations * base_time_per_op_ns) / 1e9
        
        return {
            'complexity': complexity,
            'operations': operations,
            'estimated_time_seconds': estimated_time,
            'description': f'Multiplication de matrices {n}x{n}: {operations:,} opérations'
        }
    
    @staticmethod
    def analyze_multi(n: int, num_threads: int) -> Dict[str, Any]:
        """
        Analyse la complexité de la multiplication multi-thread
        
        Complexité: O(n³/p) où p = nombre de threads
        Opérations: (n³ / p) + overhead de synchronisation
        """
        operations_per_thread = (2 * n * n * n) // num_threads
        overhead = operations_per_thread * 0.1  # 10% d'overhead
        total_operations = operations_per_thread + overhead
        
        complexity = f'O(n³/p) où p={num_threads}'
        
        base_time_per_op_ns = 1.0
        estimated_time = (total_operations * base_time_per_op_ns) / 1e9
        
        return {
            'complexity': complexity,
            'operations': int(total_operations),
            'operations_per_thread': int(operations_per_thread),
            'overhead': int(overhead),
            'estimated_time_seconds': estimated_time,
            'speedup_theoretical': num_threads * 0.9,  # 90% d'efficacité théorique
            'description': f'Multiplication multi-thread {n}x{n} avec {num_threads} threads'
        }


class MonteCarloComplexityAnalyzer:
    """Analyseur spécialisé pour Monte Carlo"""
    
    @staticmethod
    def analyze_mono(iterations: int) -> Dict[str, Any]:
        """
        Analyse la complexité de Monte Carlo mono-thread
        
        Complexité: O(n) où n = nombre d'itérations
        Opérations: n générations aléatoires + n comparaisons
        """
        operations = 2 * iterations  # Génération + comparaison
        complexity = 'O(n)'
        
        # ~5ns par itération (génération aléatoire + calcul)
        base_time_per_op_ns = 5.0
        estimated_time = (operations * base_time_per_op_ns) / 1e9
        
        return {
            'complexity': complexity,
            'operations': operations,
            'estimated_time_seconds': estimated_time,
            'description': f'Monte Carlo mono-thread: {iterations:,} itérations'
        }
    
    @staticmethod
    def analyze_multi(iterations: int, num_threads: int) -> Dict[str, Any]:
        """
        Analyse la complexité de Monte Carlo multi-thread
        
        Complexité: O(n/p) où p = nombre de threads
        """
        operations_per_thread = (2 * iterations) // num_threads
        overhead = operations_per_thread * 0.05  # 5% d'overhead
        
        complexity = f'O(n/p) où p={num_threads}'
        
        base_time_per_op_ns = 5.0
        estimated_time = ((operations_per_thread + overhead) * base_time_per_op_ns) / 1e9
        
        return {
            'complexity': complexity,
            'operations': int(operations_per_thread + overhead),
            'operations_per_thread': int(operations_per_thread),
            'estimated_time_seconds': estimated_time,
            'speedup_theoretical': num_threads * 0.95,  # 95% d'efficacité (embarrassingly parallel)
            'description': f'Monte Carlo multi-thread: {iterations:,} itérations, {num_threads} threads'
        }


class StatisticsComplexityAnalyzer:
    """Analyseur spécialisé pour les calculs statistiques"""
    
    @staticmethod
    def analyze_mono(array_size: int) -> Dict[str, Any]:
        """
        Analyse la complexité des statistiques mono-thread
        
        Complexité: O(n) - une passe sur le tableau
        Opérations: n comparaisons (min/max) + n additions (moyenne) + n² (variance)
        """
        # Min/Max: n comparaisons chacun
        # Moyenne: n additions
        # Variance: n additions + n multiplications
        operations = 2 * array_size + array_size + 2 * array_size  # ~5n
        complexity = 'O(n)'
        
        base_time_per_op_ns = 1.0
        estimated_time = (operations * base_time_per_op_ns) / 1e9
        
        return {
            'complexity': complexity,
            'operations': operations,
            'estimated_time_seconds': estimated_time,
            'description': f'Statistiques mono-thread: tableau de {array_size:,} éléments'
        }
    
    @staticmethod
    def analyze_multi(array_size: int, num_threads: int) -> Dict[str, Any]:
        """
        Analyse la complexité des statistiques multi-thread
        
        Complexité: O(n/p) + O(p) où p = nombre de threads
        (calcul par chunk + réduction finale)
        """
        chunk_size = array_size // num_threads
        operations_per_thread = 5 * chunk_size
        reduction_ops = num_threads * 4  # Combiner les résultats
        
        total_operations = operations_per_thread + reduction_ops
        
        complexity = f'O(n/p + p) où p={num_threads}'
        
        base_time_per_op_ns = 1.0
        estimated_time = (total_operations * base_time_per_op_ns) / 1e9
        
        return {
            'complexity': complexity,
            'operations': int(total_operations),
            'operations_per_thread': int(operations_per_thread),
            'reduction_ops': reduction_ops,
            'estimated_time_seconds': estimated_time,
            'speedup_theoretical': num_threads * 0.85,  # 85% d'efficacité (réduction nécessaire)
            'description': f'Statistiques multi-thread: {array_size:,} éléments, {num_threads} threads'
        }


class FileProcessingComplexityAnalyzer:
    """Analyseur spécialisé pour le traitement de fichiers"""
    
    @staticmethod
    def analyze_mono(num_files: int, avg_file_size_kb: float = 50) -> Dict[str, Any]:
        """
        Analyse la complexité du traitement de fichiers mono-thread
        
        Complexité: O(F × L) où F = fichiers, L = lignes moyennes par fichier
        """
        # Estimation basée sur lecture + parsing + calculs
        # ~0.001s par fichier de 50KB (lecture séquentielle)
        time_per_file_s = (avg_file_size_kb / 50) * 0.001
        estimated_time = num_files * time_per_file_s
        
        # Estimation du nombre de lignes
        lines_per_file = int(avg_file_size_kb * 1024 / 80)  # ~80 chars par ligne
        total_operations = num_files * lines_per_file * 10  # ~10 ops par ligne
        
        return {
            'complexity': 'O(F × L)',
            'num_files': num_files,
            'avg_file_size_kb': avg_file_size_kb,
            'operations': total_operations,
            'estimated_time_seconds': estimated_time,
            'description': f'Traitement séquentiel de {num_files} fichiers (~{avg_file_size_kb:.1f} KB chacun)'
        }
    
    @staticmethod
    def analyze_multi(num_files: int, num_threads: int, avg_file_size_kb: float = 50) -> Dict[str, Any]:
        """
        Analyse la complexité du traitement de fichiers multi-thread
        
        Complexité: O((F × L)/p) où p = threads
        Parallélisme embarrassant - excellente scalabilité
        """
        # Temps mono
        time_per_file_s = (avg_file_size_kb / 50) * 0.001
        total_mono_time = num_files * time_per_file_s
        
        # Limiter threads au nombre de fichiers
        effective_threads = min(num_threads, num_files)
        
        # File processing est embarrassingly parallel - très bonne efficacité (90-95%)
        efficiency = 0.92
        
        estimated_time = (total_mono_time / effective_threads) / efficiency
        
        lines_per_file = int(avg_file_size_kb * 1024 / 80)
        operations_per_thread = (num_files * lines_per_file * 10) // effective_threads
        
        return {
            'complexity': f'O((F × L)/p) où p={effective_threads}',
            'num_files': num_files,
            'avg_file_size_kb': avg_file_size_kb,
            'operations_per_thread': operations_per_thread,
            'estimated_time_seconds': estimated_time,
            'speedup_theoretical': effective_threads * efficiency,
            'description': f'{num_files} fichiers répartis sur {effective_threads} threads',
            'note': 'Parallélisme embarrassant - excellente scalabilité'
        }


# Instance globale
analyzer = ComplexityAnalyzer()
