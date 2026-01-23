"""
Génération de graphes avec matplotlib
"""
import matplotlib
matplotlib.use('Agg')  # Backend non-interactif
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
from utils import RESULTS_DIR
from complexity import (
    MatrixComplexityAnalyzer,
    MonteCarloComplexityAnalyzer,
    StatisticsComplexityAnalyzer
)

RESULTS_DIR.mkdir(exist_ok=True)

def generate_time_comparison_graph(results, execution_id):
    """Graphe de comparaison des temps d'exécution avec complexité"""
    fig, ax = plt.subplots(figsize=(12, 7))
    
    methods = ['MONO-thread', 'MULTI-thread']
    times = [results['mono_time'], results['multi_time']]
    colors = ['#FF6B6B', '#4ECDC4']
    
    bars = ax.bar(methods, times, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
    
    # Ajouter les valeurs sur les barres
    for bar, time in zip(bars, times):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{time:.4f}s',
                ha='center', va='bottom', fontsize=12, fontweight='bold')
    
    # Ajouter l'analyse de complexité si disponible
    task_type = results.get('task_type', 'matrix')
    complexity_text = ""
    estimated_times = []
    
    try:
        if task_type == 'matrix':
            n = results.get('matrix_size', 1000)
            num_threads = results.get('num_threads', 4)
            mono_analysis = MatrixComplexityAnalyzer.analyze_mono(n)
            multi_analysis = MatrixComplexityAnalyzer.analyze_multi(n, num_threads)
            complexity_text = f"Complexité:\nMONO: {mono_analysis['complexity']}\nMULTI: {multi_analysis['complexity']}"
            estimated_times = [mono_analysis['estimated_time_seconds'], multi_analysis['estimated_time_seconds']]
        elif task_type == 'monte_carlo':
            iterations = results.get('iterations', 10000000)
            num_threads = results.get('num_threads', 4)
            mono_analysis = MonteCarloComplexityAnalyzer.analyze_mono(iterations)
            multi_analysis = MonteCarloComplexityAnalyzer.analyze_multi(iterations, num_threads)
            complexity_text = f"Complexité:\nMONO: {mono_analysis['complexity']}\nMULTI: {multi_analysis['complexity']}"
            estimated_times = [mono_analysis['estimated_time_seconds'], multi_analysis['estimated_time_seconds']]
        elif task_type == 'statistics':
            array_size = results.get('array_size', 1000000)
            num_threads = results.get('num_threads', 4)
            mono_analysis = StatisticsComplexityAnalyzer.analyze_mono(array_size)
            multi_analysis = StatisticsComplexityAnalyzer.analyze_multi(array_size, num_threads)
            complexity_text = f"Complexité:\nMONO: {mono_analysis['complexity']}\nMULTI: {multi_analysis['complexity']}"
            estimated_times = [mono_analysis['estimated_time_seconds'], multi_analysis['estimated_time_seconds']]
        
        # Afficher les temps estimés si disponibles
        if estimated_times and all(t > 0 for t in estimated_times):
            # Ajouter une barre pour les temps estimés (en transparence)
            estimated_bars = ax.bar(methods, estimated_times, color=colors, alpha=0.3, 
                                   edgecolor='gray', linewidth=1, linestyle='--', label='Temps estimé')
            for bar, est_time in zip(estimated_bars, estimated_times):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                        f'est: {est_time:.4f}s',
                        ha='center', va='bottom', fontsize=9, style='italic', color='gray')
            
            # Ajouter la légende
            ax.legend(loc='upper right')
            
            # Ajouter le texte de complexité
            ax.text(0.02, 0.98, complexity_text,
                   transform=ax.transAxes, fontsize=10,
                   verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    except Exception as e:
        # Si l'analyse de complexité échoue, continuer sans
        pass
    
    ax.set_ylabel('Temps d\'exécution (secondes)', fontsize=12)
    
    # Titre selon le type de tâche
    if task_type == 'matrix':
        title = f'Comparaison des temps d\'exécution\nMatrice {results["matrix_size"]}x{results["matrix_size"]}, {results["num_threads"]} threads'
    elif task_type == 'monte_carlo':
        title = f'Comparaison Monte Carlo\n{results["iterations"]:,} itérations, {results["num_threads"]} threads'
    elif task_type == 'statistics':
        title = f'Comparaison Statistiques\nTableau {results["array_size"]:,} éléments, {results["num_threads"]} threads'
    else:
        title = 'Comparaison des temps d\'exécution'
    
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    
    plt.tight_layout()
    
    filename = RESULTS_DIR / f"time_comparison_{execution_id}.png"
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    plt.close()
    
    return filename


def generate_speedup_graph(results, execution_id):
    """Graphe du speedup"""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    speedup = float(results.get('speedup', 0))
    num_threads = int(results.get('num_threads', 1))
    
    # Speedup théorique (linéaire)
    theoretical_speedup = num_threads
    
    categories = ['Speedup réel', 'Speedup théorique']
    values = [speedup, theoretical_speedup]
    colors = ['#4ECDC4', '#95A5A6']
    
    bars = ax.bar(categories, values, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
    
    # Ajouter les valeurs
    for bar, val in zip(bars, values):
        height = bar.get_height()
        if height > 0:
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{val:.2f}x',
                    ha='center', va='bottom', fontsize=12, fontweight='bold')
    
    # Ligne d'efficacité parfaite
    ax.axhline(y=1, color='red', linestyle='--', alpha=0.5, label='Pas d\'amélioration')
    
    ax.set_ylabel('Speedup (facteur d\'accélération)', fontsize=12)
    ax.set_title('Comparaison Speedup réel vs théorique', fontsize=14, fontweight='bold')
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    ax.legend()
    
    plt.tight_layout()
    
    filename = RESULTS_DIR / f"speedup_{execution_id}.png"
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    plt.close()
    
    return filename


def generate_cpu_usage_graph(results, execution_id):
    """Graphe de l'utilisation CPU au cours du temps"""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    
    # MONO-thread
    mono_stats = results.get('mono_stats', {})
    mono_timestamps = mono_stats.get('timestamps', [])
    mono_cpu = mono_stats.get('cpu', [])
    
    if mono_timestamps and mono_cpu and len(mono_timestamps) == len(mono_cpu) and len(mono_timestamps) > 0:
        # Convertir en listes Python natives si nécessaire
        if isinstance(mono_timestamps, np.ndarray):
            mono_timestamps = mono_timestamps.tolist()
        if isinstance(mono_cpu, np.ndarray):
            mono_cpu = mono_cpu.tolist()
        
        # Filtrer les valeurs invalides et normaliser les timestamps
        valid_data = [(t, c) for t, c in zip(mono_timestamps, mono_cpu) 
                     if isinstance(t, (int, float)) and isinstance(c, (int, float)) and c >= 0]
        
        if valid_data:
            timestamps, cpu_values = zip(*valid_data)
            timestamps = list(timestamps)
            cpu_values = list(cpu_values)
            # Normaliser les timestamps pour commencer à 0
            if timestamps:
                min_time = min(timestamps)
                timestamps = [t - min_time for t in timestamps]
            
            ax1.plot(timestamps, cpu_values, 
                    color='#FF6B6B', linewidth=2, label='CPU Usage', marker='o', markersize=3)
            ax1.fill_between(timestamps, cpu_values, 
                             alpha=0.3, color='#FF6B6B')
            
            # Ajuster les limites Y avec une marge
            max_cpu = max(cpu_values) if cpu_values else 100
            min_cpu = min(cpu_values) if cpu_values else 0
            y_margin = (max_cpu - min_cpu) * 0.1 if max_cpu > min_cpu else max_cpu * 0.1
            ax1.set_ylim(max(0, min_cpu - y_margin), max_cpu + y_margin)
            
            # Ajouter statistiques
            avg_cpu = np.mean(cpu_values)
            ax1.axhline(y=avg_cpu, color='red', linestyle='--', alpha=0.5, 
                       label=f'Moyenne: {avg_cpu:.1f}%')
        else:
            ax1.text(0.5, 0.5, 'Données CPU invalides', 
                    ha='center', va='center', transform=ax1.transAxes, fontsize=12)
            ax1.set_ylim(0, 100)
    else:
        ax1.text(0.5, 0.5, 'Données CPU non disponibles', 
                ha='center', va='center', transform=ax1.transAxes, fontsize=12)
        ax1.set_ylim(0, 100)
    
    ax1.set_ylabel('CPU (%)', fontsize=11)
    ax1.set_title('MONO-thread - Utilisation CPU', fontsize=12, fontweight='bold')
    ax1.grid(alpha=0.3, linestyle='--')
    ax1.legend()
    
    # MULTI-thread
    multi_stats = results.get('multi_stats', {})
    multi_timestamps = multi_stats.get('timestamps', [])
    multi_cpu = multi_stats.get('cpu', [])
    
    if multi_timestamps and multi_cpu and len(multi_timestamps) == len(multi_cpu) and len(multi_timestamps) > 0:
        # Convertir en listes Python natives si nécessaire
        if isinstance(multi_timestamps, np.ndarray):
            multi_timestamps = multi_timestamps.tolist()
        if isinstance(multi_cpu, np.ndarray):
            multi_cpu = multi_cpu.tolist()
        
        # Filtrer les valeurs invalides et normaliser les timestamps
        valid_data = [(t, c) for t, c in zip(multi_timestamps, multi_cpu) 
                     if isinstance(t, (int, float)) and isinstance(c, (int, float)) and c >= 0]
        
        if valid_data:
            timestamps, cpu_values = zip(*valid_data)
            timestamps = list(timestamps)
            cpu_values = list(cpu_values)
            # Normaliser les timestamps pour commencer à 0
            if timestamps:
                min_time = min(timestamps)
                timestamps = [t - min_time for t in timestamps]
            
            ax2.plot(timestamps, cpu_values, 
                    color='#4ECDC4', linewidth=2, label='CPU Usage', marker='o', markersize=3)
            ax2.fill_between(timestamps, cpu_values, 
                             alpha=0.3, color='#4ECDC4')
            
            # Ajuster les limites Y avec une marge
            max_cpu = max(cpu_values) if cpu_values else 100
            min_cpu = min(cpu_values) if cpu_values else 0
            y_margin = (max_cpu - min_cpu) * 0.1 if max_cpu > min_cpu else max_cpu * 0.1
            ax2.set_ylim(max(0, min_cpu - y_margin), max_cpu + y_margin)
            
            # Ajouter statistiques
            avg_cpu = np.mean(cpu_values)
            ax2.axhline(y=avg_cpu, color='red', linestyle='--', alpha=0.5, 
                       label=f'Moyenne: {avg_cpu:.1f}%')
        else:
            ax2.text(0.5, 0.5, 'Données CPU invalides', 
                    ha='center', va='center', transform=ax2.transAxes, fontsize=12)
            ax2.set_ylim(0, 100)
    else:
        ax2.text(0.5, 0.5, 'Données CPU non disponibles', 
                ha='center', va='center', transform=ax2.transAxes, fontsize=12)
        ax2.set_ylim(0, 100)
    
    ax2.set_ylabel('CPU (%)', fontsize=11)
    ax2.set_xlabel('Temps (secondes)', fontsize=11)
    ax2.set_title('MULTI-thread - Utilisation CPU', fontsize=12, fontweight='bold')
    ax2.grid(alpha=0.3, linestyle='--')
    ax2.legend()
    
    plt.tight_layout()
    
    filename = RESULTS_DIR / f"cpu_usage_{execution_id}.png"
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    plt.close()
    
    return filename


def generate_memory_usage_graph(results, execution_id):
    """Graphe de l'utilisation mémoire"""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    
    # MONO-thread
    mono_stats = results.get('mono_stats', {})
    mono_timestamps = mono_stats.get('timestamps', [])
    mono_memory = mono_stats.get('memory', [])
    
    if mono_timestamps and mono_memory and len(mono_timestamps) == len(mono_memory) and len(mono_timestamps) > 0:
        # Convertir en listes Python natives si nécessaire
        if isinstance(mono_timestamps, np.ndarray):
            mono_timestamps = mono_timestamps.tolist()
        if isinstance(mono_memory, np.ndarray):
            mono_memory = mono_memory.tolist()
        
        # Filtrer les valeurs invalides et normaliser les timestamps
        valid_data = [(t, m) for t, m in zip(mono_timestamps, mono_memory) 
                     if isinstance(t, (int, float)) and isinstance(m, (int, float)) and m >= 0]
        
        if valid_data:
            timestamps, memory_values = zip(*valid_data)
            timestamps = list(timestamps)
            memory_values = list(memory_values)
            # Normaliser les timestamps pour commencer à 0
            if timestamps:
                min_time = min(timestamps)
                timestamps = [t - min_time for t in timestamps]
            
            ax1.plot(timestamps, memory_values, 
                    color='#FF6B6B', linewidth=2, label='Mémoire', marker='o', markersize=3)
            ax1.fill_between(timestamps, memory_values, 
                             alpha=0.3, color='#FF6B6B')
            
            # Ajuster les limites Y avec une marge
            max_mem = max(memory_values) if memory_values else 1000
            min_mem = min(memory_values) if memory_values else 0
            y_margin = (max_mem - min_mem) * 0.1 if max_mem > min_mem else max_mem * 0.1
            ax1.set_ylim(max(0, min_mem - y_margin), max_mem + y_margin)
            
            # Ajouter statistiques
            avg_mem = np.mean(memory_values)
            ax1.axhline(y=avg_mem, color='red', linestyle='--', alpha=0.5, 
                       label=f'Moyenne: {avg_mem:.1f} MB')
        else:
            ax1.text(0.5, 0.5, 'Données mémoire invalides', 
                    ha='center', va='center', transform=ax1.transAxes, fontsize=12)
            ax1.set_ylim(0, 1000)
    else:
        ax1.text(0.5, 0.5, 'Données mémoire non disponibles', 
                ha='center', va='center', transform=ax1.transAxes, fontsize=12)
        ax1.set_ylim(0, 1000)
    
    ax1.set_ylabel('Mémoire (MB)', fontsize=11)
    ax1.set_title('MONO-thread - Utilisation mémoire', fontsize=12, fontweight='bold')
    ax1.grid(alpha=0.3, linestyle='--')
    ax1.legend()
    
    # MULTI-thread
    multi_stats = results.get('multi_stats', {})
    multi_timestamps = multi_stats.get('timestamps', [])
    multi_memory = multi_stats.get('memory', [])
    
    if multi_timestamps and multi_memory and len(multi_timestamps) == len(multi_memory) and len(multi_timestamps) > 0:
        # Convertir en listes Python natives si nécessaire
        if isinstance(multi_timestamps, np.ndarray):
            multi_timestamps = multi_timestamps.tolist()
        if isinstance(multi_memory, np.ndarray):
            multi_memory = multi_memory.tolist()
        
        # Filtrer les valeurs invalides et normaliser les timestamps
        valid_data = [(t, m) for t, m in zip(multi_timestamps, multi_memory) 
                     if isinstance(t, (int, float)) and isinstance(m, (int, float)) and m >= 0]
        
        if valid_data:
            timestamps, memory_values = zip(*valid_data)
            timestamps = list(timestamps)
            memory_values = list(memory_values)
            # Normaliser les timestamps pour commencer à 0
            if timestamps:
                min_time = min(timestamps)
                timestamps = [t - min_time for t in timestamps]
            
            ax2.plot(timestamps, memory_values, 
                    color='#4ECDC4', linewidth=2, label='Mémoire', marker='o', markersize=3)
            ax2.fill_between(timestamps, memory_values, 
                             alpha=0.3, color='#4ECDC4')
            
            # Ajuster les limites Y avec une marge
            max_mem = max(memory_values) if memory_values else 1000
            min_mem = min(memory_values) if memory_values else 0
            y_margin = (max_mem - min_mem) * 0.1 if max_mem > min_mem else max_mem * 0.1
            ax2.set_ylim(max(0, min_mem - y_margin), max_mem + y_margin)
            
            # Ajouter statistiques
            avg_mem = np.mean(memory_values)
            ax2.axhline(y=avg_mem, color='red', linestyle='--', alpha=0.5, 
                       label=f'Moyenne: {avg_mem:.1f} MB')
        else:
            ax2.text(0.5, 0.5, 'Données mémoire invalides', 
                    ha='center', va='center', transform=ax2.transAxes, fontsize=12)
            ax2.set_ylim(0, 1000)
    else:
        ax2.text(0.5, 0.5, 'Données mémoire non disponibles', 
                ha='center', va='center', transform=ax2.transAxes, fontsize=12)
        ax2.set_ylim(0, 1000)
    
    ax2.set_ylabel('Mémoire (MB)', fontsize=11)
    ax2.set_xlabel('Temps (secondes)', fontsize=11)
    ax2.set_title('MULTI-thread - Utilisation mémoire', fontsize=12, fontweight='bold')
    ax2.grid(alpha=0.3, linestyle='--')
    ax2.legend()
    
    plt.tight_layout()
    
    filename = RESULTS_DIR / f"memory_usage_{execution_id}.png"
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    plt.close()
    
    return filename


def generate_efficiency_graph(results, execution_id):
    """Graphe de l'efficacité"""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    efficiency = float(results.get('efficiency', 0))
    num_threads = int(results.get('num_threads', 1))
    
    # Efficacité théorique (100%)
    theoretical_efficiency = 1.0
    
    categories = ['Efficacité réelle', 'Efficacité théorique']
    values = [efficiency, theoretical_efficiency]
    colors = ['#4ECDC4', '#95A5A6']
    
    bars = ax.bar(categories, values, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
    
    # Ajouter les valeurs en pourcentage
    for bar, val in zip(bars, values):
        height = bar.get_height()
        if height >= 0:
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{val:.1%}',
                    ha='center', va='bottom', fontsize=12, fontweight='bold')
    
    ax.set_ylabel('Efficacité', fontsize=12)
    ax.set_title(f'Efficacité du parallélisme ({num_threads} threads)', fontsize=14, fontweight='bold')
    ax.set_ylim(0, 1.1)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    
    plt.tight_layout()
    
    filename = RESULTS_DIR / f"efficiency_{execution_id}.png"
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    plt.close()
    
    return filename


def generate_all_graphs(results, execution_id):
    """Génère tous les graphes pour une exécution"""
    graphs = {}
    
    try:
        graphs['time_comparison'] = generate_time_comparison_graph(results, execution_id)
        graphs['speedup'] = generate_speedup_graph(results, execution_id)
        graphs['cpu_usage'] = generate_cpu_usage_graph(results, execution_id)
        graphs['memory_usage'] = generate_memory_usage_graph(results, execution_id)
        graphs['efficiency'] = generate_efficiency_graph(results, execution_id)
        
        # Sauvegarder la liste des graphes dans les résultats
        results['graph_files'] = {k: str(v.name) for k, v in graphs.items()}
    except Exception as e:
        # En cas d'erreur, retourner les graphes générés jusqu'à présent
        import traceback
        print(f"⚠️  Erreur lors de la génération des graphes: {e}")
        traceback.print_exc()
    
    return graphs
