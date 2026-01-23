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
    StatisticsComplexityAnalyzer,
    FileProcessingComplexityAnalyzer
)

RESULTS_DIR.mkdir(exist_ok=True)

def generate_time_comparison_graph(results, execution_id):
    """Graphe de comparaison des temps d'exécution avec complexité"""
    plt.style.use('seaborn-v0_8-whitegrid')
    fig, ax = plt.subplots(figsize=(14, 8))
    fig.patch.set_facecolor('white')
    
    methods = ['MONO-thread', 'MULTI-thread']
    times = [results['mono_time'], results['multi_time']]
    colors = ['#E74C3C', '#27AE60']
    
    bars = ax.bar(methods, times, color=colors, alpha=0.85, edgecolor='#2C3E50', linewidth=2, width=0.6)
    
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
        elif task_type == 'file_processing':
            num_files = results.get('num_files', 50)
            avg_size_kb = results.get('file_size_kb', 50)
            num_threads = results.get('num_threads', 4)
            mono_analysis = FileProcessingComplexityAnalyzer.analyze_mono(num_files, avg_size_kb)
            multi_analysis = FileProcessingComplexityAnalyzer.analyze_multi(num_files, num_threads, avg_size_kb)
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
    
    ax.set_ylabel('Temps d\'exécution (secondes)', fontsize=14, fontweight='bold')
    ax.set_xlabel('Mode d\'exécution', fontsize=14, fontweight='bold')
    
    # Titre selon le type de tâche
    if task_type == 'matrix':
        title = f'Comparaison des temps d\'exécution\nMatrice {results["matrix_size"]}x{results["matrix_size"]}, {results["num_threads"]} threads'
    elif task_type == 'monte_carlo':
        title = f'Comparaison Monte Carlo\n{results["iterations"]:,} itérations, {results["num_threads"]} threads'
    elif task_type == 'statistics':
        title = f'Comparaison Statistiques\nTableau {results["array_size"]:,} éléments, {results["num_threads"]} threads'
    elif task_type == 'file_processing':
        title = f'Comparaison Traitement de Fichiers\n{results["num_files"]} fichiers ({results.get("file_size_kb", 0):.1f} KB moy.), {results["num_threads"]} threads'
    else:
        title = 'Comparaison des temps d\'exécution'
    
    ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
    ax.grid(axis='y', alpha=0.4, linestyle='--', linewidth=0.8)
    ax.set_facecolor('#F8F9FA')
    
    # Ajouter speedup en annotation
    speedup = results.get('speedup', times[0] / times[1] if times[1] > 0 else 0)
    ax.text(0.98, 0.95, f'Speedup: {speedup:.2f}x', 
            transform=ax.transAxes, fontsize=13, fontweight='bold',
            verticalalignment='top', horizontalalignment='right',
            bbox=dict(boxstyle='round,pad=0.8', facecolor='#667eea', edgecolor='none', alpha=0.9),
            color='white')
    
    plt.tight_layout()
    
    filename = RESULTS_DIR / f"time_comparison_{execution_id}.png"
    plt.savefig(filename, dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()
    plt.style.use('default')  # Reset style
    
    return filename


def generate_speedup_graph(results, execution_id):
    """Graphe du speedup"""
    plt.style.use('seaborn-v0_8-whitegrid')
    fig, ax = plt.subplots(figsize=(12, 7))
    fig.patch.set_facecolor('white')
    
    speedup = float(results.get('speedup', 0))
    num_threads = int(results.get('num_threads', 1))
    
    # Speedup théorique (linéaire)
    theoretical_speedup = num_threads
    
    categories = ['Speedup réel', 'Speedup\nthéorique\n(linéaire)']
    values = [speedup, theoretical_speedup]
    colors = ['#667eea', '#95A5A6']
    
    bars = ax.bar(categories, values, color=colors, alpha=0.85, edgecolor='#2C3E50', linewidth=2, width=0.5)
    
    # Ajouter les valeurs
    for i, (bar, val) in enumerate(zip(bars, values)):
        height = bar.get_height()
        if height > 0:
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{val:.2f}x',
                    ha='center', va='bottom', fontsize=14, fontweight='bold',
                    bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor='gray', alpha=0.8))
    
    # Ligne d'efficacité parfaite
    ax.axhline(y=1, color='#E74C3C', linestyle='--', alpha=0.7, linewidth=2, label='Pas d\'amélioration (1x)')
    
    # Ajouter l'efficacité en pourcentage
    efficiency = (speedup / num_threads) * 100
    ax.text(0.02, 0.98, f'Efficacité: {efficiency:.1f}%\n({num_threads} threads)', 
            transform=ax.transAxes, fontsize=12, fontweight='bold',
            verticalalignment='top',
            bbox=dict(boxstyle='round,pad=0.8', facecolor='#27AE60' if efficiency > 70 else '#F39C12', 
                     edgecolor='none', alpha=0.9),
            color='white')
    
    ax.set_ylabel('Speedup (facteur d\'accélération)', fontsize=14, fontweight='bold')
    ax.set_xlabel('Type de speedup', fontsize=14, fontweight='bold')
    ax.set_title('Comparaison Speedup réel vs théorique', fontsize=16, fontweight='bold', pad=20)
    ax.grid(axis='y', alpha=0.4, linestyle='--', linewidth=0.8)
    ax.legend(loc='upper right', framealpha=0.9, fontsize=11, shadow=True)
    ax.set_facecolor('#F8F9FA')
    
    plt.tight_layout()
    
    filename = RESULTS_DIR / f"speedup_{execution_id}.png"
    plt.savefig(filename, dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()
    plt.style.use('default')  # Reset style
    
    return filename


def generate_cpu_usage_graph(results, execution_id):
    """Graphe de l'utilisation CPU au cours du temps"""
    # Utiliser un style moderne
    plt.style.use('seaborn-v0_8-darkgrid')
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)
    fig.patch.set_facecolor('white')
    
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
                    color='#FF6B6B', linewidth=2.5, label='CPU Usage', marker='o', markersize=4, 
                    markerfacecolor='white', markeredgewidth=1.5, markeredgecolor='#FF6B6B')
            ax1.fill_between(timestamps, cpu_values, 
                             alpha=0.2, color='#FF6B6B')
            
            # Ajuster les limites Y avec une marge
            max_cpu = max(cpu_values) if cpu_values else 100
            min_cpu = min(cpu_values) if cpu_values else 0
            y_margin = (max_cpu - min_cpu) * 0.15 if max_cpu > min_cpu else max_cpu * 0.15
            ax1.set_ylim(max(0, min_cpu - y_margin), max_cpu + y_margin + 5)
            
            # Ajouter statistiques
            avg_cpu = np.mean(cpu_values)
            max_cpu_val = max(cpu_values)
            ax1.axhline(y=avg_cpu, color='#E74C3C', linestyle='--', alpha=0.7, linewidth=2,
                       label=f'Moyenne: {avg_cpu:.1f}%')
            ax1.axhline(y=max_cpu_val, color='#3498DB', linestyle=':', alpha=0.6, linewidth=1.5,
                       label=f'Max: {max_cpu_val:.1f}%')
        else:
            ax1.text(0.5, 0.5, 'Données CPU invalides', 
                    ha='center', va='center', transform=ax1.transAxes, fontsize=12)
            ax1.set_ylim(0, 100)
    else:
        ax1.text(0.5, 0.5, 'Données CPU non disponibles\n(Exécution trop rapide ou erreur de monitoring)', 
                ha='center', va='center', transform=ax1.transAxes, fontsize=12, color='gray')
        ax1.set_ylim(0, 100)
    
    ax1.set_ylabel('Utilisation CPU (%)', fontsize=13, fontweight='bold')
    ax1.set_title('MONO-thread - Utilisation CPU au cours du temps', fontsize=14, fontweight='bold', pad=15)
    ax1.grid(True, alpha=0.4, linestyle='--', linewidth=0.8)
    # Vérifier s'il y a des éléments avec label avant d'appeler legend
    handles, labels = ax1.get_legend_handles_labels()
    if handles:
        ax1.legend(loc='upper right', framealpha=0.9, fontsize=10, shadow=True)
    ax1.set_facecolor('#F8F9FA')
    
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
                    color='#4ECDC4', linewidth=2.5, label='CPU Usage', marker='o', markersize=4,
                    markerfacecolor='white', markeredgewidth=1.5, markeredgecolor='#4ECDC4')
            ax2.fill_between(timestamps, cpu_values, 
                             alpha=0.2, color='#4ECDC4')
            
            # Ajuster les limites Y avec une marge
            max_cpu = max(cpu_values) if cpu_values else 100
            min_cpu = min(cpu_values) if cpu_values else 0
            y_margin = (max_cpu - min_cpu) * 0.15 if max_cpu > min_cpu else max_cpu * 0.15
            ax2.set_ylim(max(0, min_cpu - y_margin), max_cpu + y_margin + 5)
            
            # Ajouter statistiques
            avg_cpu = np.mean(cpu_values)
            max_cpu_val = max(cpu_values)
            ax2.axhline(y=avg_cpu, color='#E74C3C', linestyle='--', alpha=0.7, linewidth=2,
                       label=f'Moyenne: {avg_cpu:.1f}%')
            ax2.axhline(y=max_cpu_val, color='#3498DB', linestyle=':', alpha=0.6, linewidth=1.5,
                       label=f'Max: {max_cpu_val:.1f}%')
        else:
            ax2.text(0.5, 0.5, 'Données CPU invalides', 
                    ha='center', va='center', transform=ax2.transAxes, fontsize=12)
            ax2.set_ylim(0, 100)
    else:
        ax2.text(0.5, 0.5, 'Données CPU non disponibles\n(Exécution trop rapide ou erreur de monitoring)', 
                ha='center', va='center', transform=ax2.transAxes, fontsize=12, color='gray')
        ax2.set_ylim(0, 100)
    
    ax2.set_xlabel('Temps écoulé (secondes)', fontsize=13, fontweight='bold')
    ax2.set_ylabel('Utilisation CPU (%)', fontsize=13, fontweight='bold')
    ax2.set_title('MULTI-thread - Utilisation CPU au cours du temps', fontsize=14, fontweight='bold', pad=15)
    ax2.grid(True, alpha=0.4, linestyle='--', linewidth=0.8)
    # Vérifier s'il y a des éléments avec label avant d'appeler legend
    handles, labels = ax2.get_legend_handles_labels()
    if handles:
        ax2.legend(loc='upper right', framealpha=0.9, fontsize=10, shadow=True)
    ax2.set_facecolor('#F8F9FA')
    
    # Ajouter un titre global
    fig.suptitle('Monitoring de l\'utilisation CPU', fontsize=16, fontweight='bold', y=0.995)
    
    plt.tight_layout(rect=[0, 0, 1, 0.99])
    
    filename = RESULTS_DIR / f"cpu_usage_{execution_id}.png"
    plt.savefig(filename, dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()
    plt.style.use('default')  # Reset style
    
    return filename


def generate_memory_usage_graph(results, execution_id):
    """Graphe de l'utilisation mémoire"""
    plt.style.use('seaborn-v0_8-darkgrid')
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)
    fig.patch.set_facecolor('white')
    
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
                    color='#9B59B6', linewidth=2.5, label='Utilisation mémoire', marker='s', markersize=4,
                    markerfacecolor='white', markeredgewidth=1.5, markeredgecolor='#9B59B6')
            ax1.fill_between(timestamps, memory_values, 
                             alpha=0.2, color='#9B59B6')
            
            # Ajuster les limites Y avec une marge
            max_mem = max(memory_values) if memory_values else 1000
            min_mem = min(memory_values) if memory_values else 0
            y_margin = (max_mem - min_mem) * 0.15 if max_mem > min_mem else max_mem * 0.15
            ax1.set_ylim(max(0, min_mem - y_margin), max_mem + y_margin + 5)
            
            # Ajouter statistiques
            avg_mem = np.mean(memory_values)
            max_mem_val = max(memory_values)
            ax1.axhline(y=avg_mem, color='#E74C3C', linestyle='--', alpha=0.7, linewidth=2,
                       label=f'Moyenne: {avg_mem:.1f} MB')
            ax1.axhline(y=max_mem_val, color='#3498DB', linestyle=':', alpha=0.6, linewidth=1.5,
                       label=f'Max: {max_mem_val:.1f} MB')
        else:
            ax1.text(0.5, 0.5, 'Données mémoire invalides', 
                    ha='center', va='center', transform=ax1.transAxes, fontsize=12)
            ax1.set_ylim(0, 1000)
    else:
        ax1.text(0.5, 0.5, 'Données mémoire non disponibles\n(Exécution trop rapide ou erreur de monitoring)', 
                ha='center', va='center', transform=ax1.transAxes, fontsize=12, color='gray')
        ax1.set_ylim(0, 1000)
    
    ax1.set_ylabel('Mémoire (MB)', fontsize=13, fontweight='bold')
    ax1.set_title('MONO-thread - Utilisation mémoire au cours du temps', fontsize=14, fontweight='bold', pad=15)
    ax1.grid(True, alpha=0.4, linestyle='--', linewidth=0.8)
    # Vérifier s'il y a des éléments avec label avant d'appeler legend
    handles, labels = ax1.get_legend_handles_labels()
    if handles:
        ax1.legend(loc='upper right', framealpha=0.9, fontsize=10, shadow=True)
    ax1.set_facecolor('#F8F9FA')
    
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
                    color='#9B59B6', linewidth=2.5, label='Utilisation mémoire', marker='s', markersize=4,
                    markerfacecolor='white', markeredgewidth=1.5, markeredgecolor='#9B59B6')
            ax2.fill_between(timestamps, memory_values, 
                             alpha=0.2, color='#9B59B6')
            
            # Ajuster les limites Y avec une marge
            max_mem = max(memory_values) if memory_values else 1000
            min_mem = min(memory_values) if memory_values else 0
            y_margin = (max_mem - min_mem) * 0.15 if max_mem > min_mem else max_mem * 0.15
            ax2.set_ylim(max(0, min_mem - y_margin), max_mem + y_margin + 5)
            
            # Ajouter statistiques
            avg_mem = np.mean(memory_values)
            max_mem_val = max(memory_values)
            ax2.axhline(y=avg_mem, color='#E74C3C', linestyle='--', alpha=0.7, linewidth=2,
                       label=f'Moyenne: {avg_mem:.1f} MB')
            ax2.axhline(y=max_mem_val, color='#3498DB', linestyle=':', alpha=0.6, linewidth=1.5,
                       label=f'Max: {max_mem_val:.1f} MB')
        else:
            ax2.text(0.5, 0.5, 'Données mémoire invalides', 
                    ha='center', va='center', transform=ax2.transAxes, fontsize=12)
            ax2.set_ylim(0, 1000)
    else:
        ax2.text(0.5, 0.5, 'Données mémoire non disponibles\n(Exécution trop rapide ou erreur de monitoring)', 
                ha='center', va='center', transform=ax2.transAxes, fontsize=12, color='gray')
        ax2.set_ylim(0, 1000)
    
    ax2.set_xlabel('Temps écoulé (secondes)', fontsize=13, fontweight='bold')
    ax2.set_ylabel('Mémoire (MB)', fontsize=13, fontweight='bold')
    ax2.set_title('MULTI-thread - Utilisation mémoire au cours du temps', fontsize=14, fontweight='bold', pad=15)
    ax2.grid(True, alpha=0.4, linestyle='--', linewidth=0.8)
    # Vérifier s'il y a des éléments avec label avant d'appeler legend
    handles, labels = ax2.get_legend_handles_labels()
    if handles:
        ax2.legend(loc='upper right', framealpha=0.9, fontsize=10, shadow=True)
    ax2.set_facecolor('#F8F9FA')
    
    # Titre global
    fig.suptitle('Monitoring de l\'utilisation mémoire', fontsize=16, fontweight='bold', y=0.995)
    
    plt.tight_layout(rect=[0, 0, 1, 0.99])
    
    filename = RESULTS_DIR / f"memory_usage_{execution_id}.png"
    plt.savefig(filename, dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()
    plt.style.use('default')  # Reset style
    
    return filename


def generate_efficiency_graph(results, execution_id):
    """Graphe de l'efficacité"""
    plt.style.use('seaborn-v0_8-whitegrid')
    fig, ax = plt.subplots(figsize=(12, 7))
    fig.patch.set_facecolor('white')
    
    efficiency = float(results.get('efficiency', 0))
    num_threads = int(results.get('num_threads', 1))
    speedup = float(results.get('speedup', 0))
    
    # Efficacité théorique (100%)
    theoretical_efficiency = 1.0
    
    categories = ['Efficacité\nréelle', 'Efficacité\nthéorique\n(100%)']
    values = [efficiency, theoretical_efficiency]
    
    # Couleur basée sur l'efficacité
    if efficiency >= 0.85:
        color_real = '#27AE60'  # Vert - Excellent
    elif efficiency >= 0.70:
        color_real = '#F39C12'  # Orange - Bon
    else:
        color_real = '#E74C3C'  # Rouge - Faible
    
    colors = [color_real, '#95A5A6']
    
    bars = ax.bar(categories, values, color=colors, alpha=0.85, edgecolor='#2C3E50', linewidth=2, width=0.5)
    
    # Ajouter les valeurs en pourcentage
    for bar, val in zip(bars, values):
        height = bar.get_height()
        if height >= 0:
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{val:.1%}',
                    ha='center', va='bottom', fontsize=14, fontweight='bold',
                    bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor='gray', alpha=0.8))
    
    # Lignes de référence
    ax.axhline(y=1.0, color='#2ECC71', linestyle='-', alpha=0.3, linewidth=2, label='Efficacité parfaite (100%)')
    ax.axhline(y=0.85, color='#F39C12', linestyle='--', alpha=0.5, linewidth=1.5, label='Seuil excellent (85%)')
    ax.axhline(y=0.70, color='#E74C3C', linestyle='--', alpha=0.5, linewidth=1.5, label='Seuil acceptable (70%)')
    
    # Annotation avec détails
    details_text = f'Speedup: {speedup:.2f}x\nThreads: {num_threads}\nEfficacité: {efficiency:.1%}'
    ax.text(0.98, 0.95, details_text, 
            transform=ax.transAxes, fontsize=11, fontweight='bold',
            verticalalignment='top', horizontalalignment='right',
            bbox=dict(boxstyle='round,pad=0.8', facecolor='#667eea', edgecolor='none', alpha=0.9),
            color='white')
    
    ax.set_ylabel('Efficacité (Speedup / Threads)', fontsize=14, fontweight='bold')
    ax.set_xlabel('Type d\'efficacité', fontsize=14, fontweight='bold')
    ax.set_title(f'Efficacité du parallélisme avec {num_threads} threads', fontsize=16, fontweight='bold', pad=20)
    ax.set_ylim(0, max(1.2, efficiency + 0.1))
    ax.grid(axis='y', alpha=0.4, linestyle='--', linewidth=0.8)
    ax.legend(loc='upper left', framealpha=0.9, fontsize=10, shadow=True)
    ax.set_facecolor('#F8F9FA')
    
    plt.tight_layout()
    
    filename = RESULTS_DIR / f"efficiency_{execution_id}.png"
    plt.savefig(filename, dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()
    plt.style.use('default')  # Reset style
    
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
