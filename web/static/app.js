// Modern Performance Analytics Dashboard - Système Avancé

let currentExecutionId = null;
let executions = [];
let currentFilter = 'all';

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    loadExecutions();
});

function setupEventListeners() {
    // Refresh button
    document.getElementById('refresh-btn').addEventListener('click', loadExecutions);
    
    // Filter buttons
    document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            if (btn.disabled) return;
            
            // Update active state
            document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            // Apply filter
            currentFilter = btn.dataset.filter;
            applyFilter();
        });
    });
    
    // Graph selector
    document.getElementById('graph-select').addEventListener('change', (e) => {
        loadGraph(e.target.value);
    });
}

// Load executions from API
async function loadExecutions() {
    const listElement = document.getElementById('executions-list');
    listElement.innerHTML = `
        <div class="loading">
            <div class="loading-spinner"></div>
            <p>Chargement...</p>
        </div>
    `;
    
    try {
        const response = await fetch('/api/executions');
        if (!response.ok) throw new Error('Erreur de chargement');
        
        executions = await response.json();
        
        if (executions.length === 0) {
            listElement.innerHTML = '<div class="error">Aucune exécution trouvée</div>';
            updateStats(0, 0);
            return;
        }
        
        // Sort executions by ID (which contains timestamp) in descending order
        // Most recent executions first
        executions.sort((a, b) => {
            // IDs are in format YYYYMMDD_HHMMSS, so string comparison works
            return b.id.localeCompare(a.id);
        });
        
        renderExecutions();
        updateStats(executions.length, executions.length);
        
    } catch (error) {
        listElement.innerHTML = `<div class="error">Erreur: ${error.message}</div>`;
        updateStats(0, 0);
    }
}

// Render executions list
function renderExecutions() {
    const listElement = document.getElementById('executions-list');
    listElement.innerHTML = '';
    
    executions.forEach(exec => {
        const item = createExecutionItem(exec);
        listElement.appendChild(item);
    });
    
    applyFilter();
}

// Create execution item element
function createExecutionItem(exec) {
    const item = document.createElement('div');
    item.className = 'execution-item';
    item.dataset.id = exec.id;
    item.dataset.type = getTaskType(exec);
    
    const speedup = exec.mono_time && exec.multi_time 
        ? (exec.mono_time / exec.multi_time).toFixed(2) + 'x'
        : 'N/A';
    
    const taskType = getTaskType(exec);
    const { icon, display } = getTaskDisplay(exec, taskType);
    const langBadge = exec.language === 'C' ? '<span style="background: #667eea; color: white; padding: 2px 6px; border-radius: 4px; font-size: 10px; font-weight: 700;">C</span>' : '';
    
    item.innerHTML = `
        <div class="exec-id">
            <span>${exec.id}</span>
            ${langBadge}
        </div>
        <div class="exec-info">
            ${icon} ${display}<br>
            <small style="opacity: 0.8;">${exec.num_threads || '?'} threads • ${speedup}</small>
        </div>
    `;
    
    item.addEventListener('click', () => selectExecution(exec.id));
    return item;
}

// Get task type
function getTaskType(exec) {
    const type = exec.task_type || exec.type || 'unknown';
    if (type === 'matrix_multiply') return 'matrix';
    return type;
}

// Get task display information
function getTaskDisplay(exec, taskType) {
    switch(taskType) {
        case 'matrix':
            return {
                icon: '📊',
                display: `Matrice ${exec.matrix_size || '?'}x${exec.matrix_size || '?'}`
            };
        case 'monte_carlo':
            const iterM = exec.iterations ? (exec.iterations / 1000000).toFixed(1) : '?';
            return {
                icon: '🎲',
                display: `Monte Carlo ${iterM}M iter.`
            };
        case 'statistics':
            const arrK = exec.array_size ? (exec.array_size / 1000).toFixed(0) : '?';
            return {
                icon: '📈',
                display: `Stats ${arrK}K éléments`
            };
        case 'file_processing':
            return {
                icon: '📁',
                display: `${exec.num_files || '?'} fichiers`
            };
        default:
            return {
                icon: '❓',
                display: taskType
            };
    }
}

// Apply current filter
function applyFilter() {
    const items = document.querySelectorAll('.execution-item');
    let visibleCount = 0;
    
    items.forEach(item => {
        const itemType = item.dataset.type;
        const shouldShow = currentFilter === 'all' || currentFilter === itemType;
        
        if (shouldShow) {
            item.classList.remove('hidden');
            visibleCount++;
        } else {
            item.classList.add('hidden');
        }
    });
    
    updateStats(executions.length, visibleCount);
}

// Update filter stats
function updateStats(total, filtered) {
    document.getElementById('total-count').textContent = total;
    document.getElementById('filtered-count').textContent = filtered;
}

// Select an execution
async function selectExecution(execId) {
    currentExecutionId = execId;
    
    // Update active state
    document.querySelectorAll('.execution-item').forEach(item => {
        item.classList.remove('active');
        if (item.dataset.id === execId) {
            item.classList.add('active');
        }
    });
    
    // Load details
    try {
        const response = await fetch(`/api/execution/${execId}`);
        if (!response.ok) throw new Error('Erreur de chargement');
        
        const data = await response.json();
        displayExecutionDetails(data);
        
        // Show details section
        document.getElementById('no-selection').style.display = 'none';
        document.getElementById('execution-details').style.display = 'block';
        
    } catch (error) {
        alert('Erreur lors du chargement des détails: ' + error.message);
    }
}

// Display execution details
function displayExecutionDetails(data) {
    document.getElementById('execution-title').textContent = `Exécution ${currentExecutionId}`;
    
    const taskType = getTaskType(data);
    const taskBadge = document.getElementById('task-type-badge');
    const taskInfo = document.getElementById('task-specific-info');
    
    // Task badge
    const { badgeText, badgeClass } = getTaskBadge(taskType);
    taskBadge.textContent = badgeText;
    taskBadge.className = `task-badge ${badgeClass}`;
    
    // Task specific info
    taskInfo.innerHTML = getTaskSpecificInfo(data, taskType);
    
    // Common metrics
    const monoTime = data.mono_time || 0;
    const multiTime = data.multi_time || 0;
    const speedup = data.speedup || (monoTime && multiTime ? (monoTime / multiTime) : 0);
    
    document.getElementById('mono-time').textContent = `${monoTime.toFixed(4)}s`;
    document.getElementById('multi-time').textContent = `${multiTime.toFixed(4)}s`;
    document.getElementById('speedup').textContent = `${speedup.toFixed(2)}x`;
    
    // System info
    document.getElementById('language').textContent = data.language || 'Python';
    const numThreads = data.num_threads || '?';
    document.getElementById('num-threads').textContent = `${numThreads} thread${numThreads !== 1 ? 's' : ''}`;
    
    const cpuCores = navigator.hardwareConcurrency || '?';
    document.getElementById('cpu-cores').textContent = numThreads !== '?' ? `${numThreads}/${cpuCores}` : cpuCores;
    
    // Reset graph
    document.getElementById('graph-select').value = '';
    document.getElementById('graph-container').innerHTML = `
        <div class="graph-placeholder">
            <svg width="64" height="64" viewBox="0 0 64 64" fill="none">
                <path d="M8 48L20 32L32 40L56 16" stroke="#667eea" stroke-width="3" stroke-linecap="round"/>
                <circle cx="20" cy="32" r="4" fill="#667eea"/>
                <circle cx="32" cy="40" r="4" fill="#667eea"/>
                <circle cx="56" cy="16" r="4" fill="#667eea"/>
            </svg>
            <p>Sélectionnez un graphique ci-dessus</p>
        </div>
    `;
}

// Get task badge info
function getTaskBadge(taskType) {
    const badges = {
        'matrix': { badgeText: '📊 Multiplication de Matrices', badgeClass: 'badge-matrix' },
        'monte_carlo': { badgeText: '🎲 Simulation Monte Carlo', badgeClass: 'badge-monte-carlo' },
        'statistics': { badgeText: '📈 Calculs Statistiques', badgeClass: 'badge-statistics' },
        'file_processing': { badgeText: '📁 Traitement de Fichiers', badgeClass: 'badge-files' }
    };
    return badges[taskType] || { badgeText: '❓ Tâche inconnue', badgeClass: 'badge-unknown' };
}

// Get task specific information
function getTaskSpecificInfo(data, taskType) {
    switch(taskType) {
        case 'matrix':
            return `
                <div class="info-item">
                    <span class="label">Taille matrice</span>
                    <span>${data.matrix_size || 'N/A'}×${data.matrix_size || 'N/A'}</span>
                </div>
                <div class="info-item">
                    <span class="label">Complexité</span>
                    <span>O(n³)</span>
                </div>
            `;
        
        case 'monte_carlo':
            const iterations = data.iterations ? data.iterations.toLocaleString() : 'N/A';
            return `
                <div class="info-item">
                    <span class="label">Itérations</span>
                    <span>${iterations}</span>
                </div>
                ${data.mono_result ? `
                <div class="info-item">
                    <span class="label">Pi MONO</span>
                    <span>${data.mono_result.toFixed(8)}</span>
                </div>
                ` : ''}
                ${data.multi_result ? `
                <div class="info-item">
                    <span class="label">Pi MULTI</span>
                    <span>${data.multi_result.toFixed(8)}</span>
                </div>
                ` : ''}
                <div class="info-item">
                    <span class="label">Complexité</span>
                    <span>O(n)</span>
                </div>
            `;
        
        case 'statistics':
            const arraySize = data.array_size ? data.array_size.toLocaleString() : 'N/A';
            return `
                <div class="info-item">
                    <span class="label">Taille tableau</span>
                    <span>${arraySize} éléments</span>
                </div>
                ${data.mono_stats_result ? `
                <div class="info-item">
                    <span class="label">Moyenne</span>
                    <span>${data.mono_stats_result.mean.toFixed(6)}</span>
                </div>
                <div class="info-item">
                    <span class="label">Écart-type</span>
                    <span>${data.mono_stats_result.std_dev.toFixed(6)}</span>
                </div>
                ` : ''}
                <div class="info-item">
                    <span class="label">Complexité</span>
                    <span>O(n)</span>
                </div>
            `;
        
        case 'file_processing':
            return `
                <div class="info-item">
                    <span class="label">Fichiers</span>
                    <span>${data.num_files || 'N/A'}</span>
                </div>
                <div class="info-item">
                    <span class="label">Taille/fichier</span>
                    <span>${data.file_size_kb || 'N/A'} KB</span>
                </div>
            `;
        
        default:
            return '';
    }
}

// Load graph
function loadGraph(graphType) {
    if (!currentExecutionId || !graphType) return;
    
    const container = document.getElementById('graph-container');
    container.innerHTML = `
        <div class="loading">
            <div class="loading-spinner"></div>
            <p>Chargement du graphique...</p>
        </div>
    `;
    
    const img = document.createElement('img');
    img.className = 'graph-image';
    img.src = `/api/graph/${currentExecutionId}/${graphType}`;
    img.alt = graphType;
    
    img.onload = () => {
        container.innerHTML = '';
        container.appendChild(img);
    };
    
    img.onerror = () => {
        container.innerHTML = '<div class="error">Erreur lors du chargement du graphique</div>';
    };
}
