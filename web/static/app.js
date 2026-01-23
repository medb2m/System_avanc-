// Application JavaScript pour l'interface web

let currentExecutionId = null;
let executions = [];

// Charger la liste des exécutions
async function loadExecutions() {
    const listElement = document.getElementById('executions-list');
    listElement.innerHTML = '<div class="loading">Chargement...</div>';
    
    try {
        const response = await fetch('/api/executions');
        if (!response.ok) throw new Error('Erreur de chargement');
        
        executions = await response.json();
        
        if (executions.length === 0) {
            listElement.innerHTML = '<div class="error">Aucune exécution trouvée</div>';
            return;
        }
        
        listElement.innerHTML = '';
        executions.forEach(exec => {
            const item = document.createElement('div');
            item.className = 'execution-item';
            item.dataset.id = exec.id;
            
            const speedup = exec.mono_time && exec.multi_time 
                ? (exec.mono_time / exec.multi_time).toFixed(2) + 'x'
                : 'N/A';
            
            // Déterminer le type et l'affichage
            const taskType = exec.task_type || exec.type || 'unknown';
            let taskDisplay = '';
            let taskIcon = '❓';
            
            switch(taskType) {
                case 'matrix':
                case 'matrix_multiply':
                    taskIcon = '📊';
                    taskDisplay = `Matrice ${exec.matrix_size || '?'}x${exec.matrix_size || '?'}`;
                    break;
                case 'monte_carlo':
                    taskIcon = '🎲';
                    const iterM = exec.iterations ? (exec.iterations / 1000000).toFixed(1) : '?';
                    taskDisplay = `Monte Carlo ${iterM}M itérations`;
                    break;
                case 'statistics':
                    taskIcon = '📈';
                    const arrK = exec.array_size ? (exec.array_size / 1000).toFixed(0) : '?';
                    taskDisplay = `Statistiques ${arrK}K éléments`;
                    break;
                case 'file_processing':
                    taskIcon = '📁';
                    taskDisplay = `Fichiers ${exec.num_files || '?'} fichiers`;
                    break;
                default:
                    taskDisplay = `${taskType}`;
            }
            
            const langBadge = exec.language === 'C' ? ' [C]' : '';
            
            item.innerHTML = `
                <div class="exec-id">${exec.id}${langBadge}</div>
                <div class="exec-info">
                    ${taskIcon} ${taskDisplay}<br>
                    <small>${exec.num_threads || '?'} threads | Speedup: ${speedup}</small>
                </div>
            `;
            
            item.addEventListener('click', () => selectExecution(exec.id));
            listElement.appendChild(item);
        });
    } catch (error) {
        listElement.innerHTML = `<div class="error">Erreur: ${error.message}</div>`;
    }
}

// Sélectionner une exécution
async function selectExecution(execId) {
    currentExecutionId = execId;
    
    // Mettre à jour l'interface
    document.querySelectorAll('.execution-item').forEach(item => {
        item.classList.remove('active');
        if (item.dataset.id === execId) {
            item.classList.add('active');
        }
    });
    
    // Charger les détails
    try {
        const response = await fetch(`/api/execution/${execId}`);
        if (!response.ok) throw new Error('Erreur de chargement');
        
        const data = await response.json();
        displayExecutionDetails(data);
        
        // Afficher la section détails
        document.getElementById('no-selection').style.display = 'none';
        document.getElementById('execution-details').style.display = 'block';
        
    } catch (error) {
        alert('Erreur lors du chargement des détails: ' + error.message);
    }
}

// Afficher les détails d'une exécution
function displayExecutionDetails(data) {
    document.getElementById('execution-title').textContent = `Exécution ${currentExecutionId}`;
    
    // Déterminer le type de tâche
    const taskType = data.task_type || data.type || 'unknown';
    const taskSpecificInfo = document.getElementById('task-specific-info');
    const taskBadge = document.getElementById('task-type-badge');
    
    // Afficher le badge du type de tâche
    let badgeText = '';
    let badgeClass = '';
    switch(taskType) {
        case 'matrix':
        case 'matrix_multiply':
            badgeText = '📊 Multiplication de Matrices';
            badgeClass = 'badge-matrix';
            taskSpecificInfo.innerHTML = `
                <div class="info-item">
                    <span class="label">Taille matrice:</span>
                    <span id="matrix-size">${data.matrix_size || 'N/A'}x${data.matrix_size || 'N/A'}</span>
                </div>
            `;
            break;
        case 'monte_carlo':
            badgeText = '🎲 Simulation Monte Carlo';
            badgeClass = 'badge-monte-carlo';
            taskSpecificInfo.innerHTML = `
                <div class="info-item">
                    <span class="label">Itérations:</span>
                    <span>${data.iterations ? data.iterations.toLocaleString() : 'N/A'}</span>
                </div>
                ${data.mono_result ? `
                <div class="info-item">
                    <span class="label">Pi estimé (MONO):</span>
                    <span>${data.mono_result.toFixed(10)}</span>
                </div>
                ` : ''}
                ${data.multi_result ? `
                <div class="info-item">
                    <span class="label">Pi estimé (MULTI):</span>
                    <span>${data.multi_result.toFixed(10)}</span>
                </div>
                ` : ''}
            `;
            break;
        case 'statistics':
            badgeText = '📈 Calculs Statistiques';
            badgeClass = 'badge-statistics';
            taskSpecificInfo.innerHTML = `
                <div class="info-item">
                    <span class="label">Taille tableau:</span>
                    <span>${data.array_size ? data.array_size.toLocaleString() : 'N/A'} éléments</span>
                </div>
                ${data.mono_stats_result ? `
                <div class="info-item">
                    <span class="label">Moyenne:</span>
                    <span>${data.mono_stats_result.mean.toFixed(6)}</span>
                </div>
                <div class="info-item">
                    <span class="label">Min/Max:</span>
                    <span>${data.mono_stats_result.min.toFixed(6)} / ${data.mono_stats_result.max.toFixed(6)}</span>
                </div>
                ` : ''}
            `;
            break;
        case 'file_processing':
            badgeText = '📁 Traitement de Fichiers';
            badgeClass = 'badge-files';
            taskSpecificInfo.innerHTML = `
                <div class="info-item">
                    <span class="label">Nombre de fichiers:</span>
                    <span>${data.num_files || 'N/A'}</span>
                </div>
                <div class="info-item">
                    <span class="label">Taille par fichier:</span>
                    <span>${data.file_size_kb || 'N/A'} KB</span>
                </div>
            `;
            break;
        default:
            badgeText = '❓ Tâche inconnue';
            badgeClass = 'badge-unknown';
            taskSpecificInfo.innerHTML = '';
    }
    
    taskBadge.textContent = badgeText;
    taskBadge.className = `task-type-badge ${badgeClass}`;
    
    // Informations communes
    document.getElementById('language').textContent = data.language || 'Python';
    const numThreads = data.num_threads || '?';
    document.getElementById('num-threads').textContent = `${numThreads} ${numThreads === 1 ? 'thread' : 'threads'}`;
    
    // Obtenir le nombre de cœurs CPU (navigateur)
    const cpuCores = navigator.hardwareConcurrency || 'N/A';
    const coresUsed = taskType === 'matrix' || taskType === 'matrix_multiply' || taskType === 'monte_carlo' || taskType === 'statistics' || taskType === 'file_processing'
        ? (numThreads !== '?' ? `${numThreads}/${cpuCores}` : `${cpuCores} disponibles`)
        : `${cpuCores} disponibles`;
    document.getElementById('cpu-cores').textContent = coresUsed;
    
    document.getElementById('mono-time').textContent = `${data.mono_time.toFixed(4)}s`;
    document.getElementById('multi-time').textContent = `${data.multi_time.toFixed(4)}s`;
    const speedup = data.speedup || (data.mono_time && data.multi_time ? (data.mono_time / data.multi_time) : 0);
    document.getElementById('speedup').textContent = `${speedup.toFixed(2)}x`;
    
    // Réinitialiser le sélecteur de graphe
    document.getElementById('graph-select').value = '';
    document.getElementById('graph-container').innerHTML = `
        <div class="graph-placeholder">
            <p>📈 Sélectionnez un graphe ci-dessus</p>
        </div>
    `;
}

// Charger un graphe
function loadGraph(graphType) {
    if (!currentExecutionId || !graphType) {
        return;
    }
    
    const container = document.getElementById('graph-container');
    container.innerHTML = '<div class="loading">Chargement du graphe...</div>';
    
    const img = document.createElement('img');
    img.className = 'graph-image';
    img.src = `/api/graph/${currentExecutionId}/${graphType}`;
    img.alt = graphType;
    
    img.onload = () => {
        container.innerHTML = '';
        container.appendChild(img);
    };
    
    img.onerror = () => {
        container.innerHTML = '<div class="error">Erreur lors du chargement du graphe</div>';
    };
}

// Événements
document.getElementById('refresh-btn').addEventListener('click', loadExecutions);
document.getElementById('graph-select').addEventListener('change', (e) => {
    loadGraph(e.target.value);
});

// Initialisation
loadExecutions();
