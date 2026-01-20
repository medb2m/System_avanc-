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
            
            item.innerHTML = `
                <div class="exec-id">${exec.id}</div>
                <div class="exec-info">
                    ${exec.matrix_size || '?'}x${exec.matrix_size || '?'} | 
                    Speedup: ${speedup}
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
    document.getElementById('matrix-size').textContent = `${data.matrix_size}x${data.matrix_size}`;
    document.getElementById('num-threads').textContent = data.num_threads || '?';
    document.getElementById('mono-time').textContent = `${data.mono_time.toFixed(4)}s`;
    document.getElementById('multi-time').textContent = `${data.multi_time.toFixed(4)}s`;
    document.getElementById('speedup').textContent = `${data.speedup.toFixed(2)}x`;
    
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
