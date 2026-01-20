"""
Utilitaires pour le projet
"""
import os
import json
import time
import numpy as np
from datetime import datetime
from pathlib import Path

# Répertoire des résultats
RESULTS_DIR = Path(__file__).parent.parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)

def get_timestamp():
    """Retourne un timestamp formaté"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def _convert_to_json_serializable(obj):
    """Convertit les types non-sérialisables en JSON (numpy, etc.)"""
    if isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, (np.bool_, bool)):
        return bool(obj)
    elif isinstance(obj, dict):
        return {key: _convert_to_json_serializable(value) for key, value in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [_convert_to_json_serializable(item) for item in obj]
    return obj

def save_execution_data(data, execution_id=None):
    """Sauvegarde les données d'une exécution"""
    if execution_id is None:
        execution_id = get_timestamp()
    
    results_file = RESULTS_DIR / f"execution_{execution_id}.json"
    
    # Convertir les types numpy en types Python natifs pour JSON
    serializable_data = _convert_to_json_serializable(data)
    
    with open(results_file, 'w') as f:
        json.dump(serializable_data, f, indent=2)
    
    return execution_id, results_file

def load_execution_data(execution_id):
    """Charge les données d'une exécution"""
    results_file = RESULTS_DIR / f"execution_{execution_id}.json"
    
    if not results_file.exists():
        return None
    
    with open(results_file, 'r') as f:
        return json.load(f)

def list_executions():
    """Liste toutes les exécutions disponibles"""
    executions = []
    for file in RESULTS_DIR.glob("execution_*.json"):
        execution_id = file.stem.replace("execution_", "")
        try:
            data = load_execution_data(execution_id)
            if data:
                executions.append({
                    'id': execution_id,
                    'timestamp': data.get('timestamp', execution_id),
                    'type': data.get('type', 'unknown'),
                    'language': data.get('language', 'Python'),
                    'mono_time': data.get('mono_time', 0),
                    'multi_time': data.get('multi_time', 0),
                    'matrix_size': data.get('matrix_size', 0),
                    'num_threads': data.get('num_threads', 0)
                })
        except Exception as e:
            # Ignorer les fichiers corrompus
            continue
    
    return sorted(executions, key=lambda x: x['timestamp'], reverse=True)
