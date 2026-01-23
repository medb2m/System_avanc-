/*
 * Calculs statistiques hybride multi-processus × multi-thread en C
 * Utilise fork() pour créer plusieurs processus, chaque processus utilise pthread
 */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <math.h>
#include <unistd.h>
#include <pthread.h>
#include <sys/time.h>
#include <sys/wait.h>
#include <float.h>

typedef struct {
    double *data;
    int start_idx;
    int end_idx;
    double local_min;
    double local_max;
    double local_sum;
    double variance_sum;
    int thread_id;
    double global_mean;
} thread_data_t;

double get_time() {
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return tv.tv_sec + tv.tv_usec / 1000000.0;
}

void* worker_thread(void* arg) {
    thread_data_t *data = (thread_data_t*)arg;
    
    data->local_min = data->data[data->start_idx];
    data->local_max = data->data[data->start_idx];
    data->local_sum = 0.0;
    data->variance_sum = 0.0;
    
    for (int i = data->start_idx; i < data->end_idx; i++) {
        double val = data->data[i];
        if (val < data->local_min) data->local_min = val;
        if (val > data->local_max) data->local_max = val;
        data->local_sum += val;
    }
    
    // Calculer la variance avec la moyenne globale
    for (int i = data->start_idx; i < data->end_idx; i++) {
        double diff = data->data[i] - data->global_mean;
        data->variance_sum += diff * diff;
    }
    
    return NULL;
}

// Fonction exécutée par chaque processus enfant
void process_worker(int process_id, int num_processes, int threads_per_process,
                   int array_size, double global_mean) {
    // Calculer les indices assignés à ce processus
    int chunk_size = array_size / num_processes;
    int start_idx = process_id * chunk_size;
    int end_idx = (process_id == num_processes - 1) ? array_size : (process_id + 1) * chunk_size;
    
    int indices_in_chunk = end_idx - start_idx;
    
    // Allouer le tableau pour ce processus (copie de sa portion)
    double *data = (double*)malloc(indices_in_chunk * sizeof(double));
    if (!data) {
        fprintf(stderr, "Erreur: allocation mémoire échouée\n");
        exit(1);
    }
    
    // Générer des données aléatoires (même seed pour cohérence)
    srand(time(NULL) + process_id);
    for (int i = 0; i < indices_in_chunk; i++) {
        data[i] = (double)rand() / RAND_MAX;
    }
    
    // Diviser les indices de ce processus entre les threads
    int indices_per_thread = indices_in_chunk / threads_per_process;
    if (indices_per_thread == 0) indices_per_thread = 1;
    
    pthread_t *threads = (pthread_t*)malloc(threads_per_process * sizeof(pthread_t));
    thread_data_t *thread_data = (thread_data_t*)malloc(threads_per_process * sizeof(thread_data_t));
    
    if (!threads || !thread_data) {
        fprintf(stderr, "Erreur: allocation mémoire pour threads échouée\n");
        exit(1);
    }
    
    // Première passe : calculer min, max, sum
    for (int t = 0; t < threads_per_process; t++) {
        thread_data[t].data = data;
        thread_data[t].start_idx = t * indices_per_thread;
        thread_data[t].end_idx = (t == threads_per_process - 1) ? indices_in_chunk : (t + 1) * indices_per_thread;
        thread_data[t].thread_id = t;
        thread_data[t].global_mean = global_mean;
    }
    
    for (int t = 0; t < threads_per_process; t++) {
        pthread_create(&threads[t], NULL, worker_thread, &thread_data[t]);
    }
    
    for (int t = 0; t < threads_per_process; t++) {
        pthread_join(threads[t], NULL);
    }
    
    // Combiner les résultats de ce processus
    double process_min = thread_data[0].local_min;
    double process_max = thread_data[0].local_max;
    double process_sum = 0.0;
    double process_variance_sum = 0.0;
    
    for (int t = 0; t < threads_per_process; t++) {
        if (thread_data[t].local_min < process_min) process_min = thread_data[t].local_min;
        if (thread_data[t].local_max > process_max) process_max = thread_data[t].local_max;
        process_sum += thread_data[t].local_sum;
        process_variance_sum += thread_data[t].variance_sum;
    }
    
    // Écrire le résultat dans un fichier temporaire
    char filename[256];
    snprintf(filename, sizeof(filename), "/tmp/stats_%d.tmp", process_id);
    FILE *f = fopen(filename, "w");
    if (f) {
        fprintf(f, "%.10f %.10f %.10f %.10f\n", process_min, process_max, process_sum, process_variance_sum);
        fclose(f);
    }
    
    free(data);
    free(threads);
    free(thread_data);
}

int main(int argc, char *argv[]) {
    if (argc != 4) {
        fprintf(stderr, "Usage: %s <array_size> <num_processes> <threads_per_process>\n", argv[0]);
        fprintf(stderr, "Exemple: %s 1000000 2 4  (2 processus × 4 threads = 8 threads total)\n", argv[0]);
        exit(1);
    }
    
    int array_size = atoi(argv[1]);
    int num_processes = atoi(argv[2]);
    int threads_per_process = atoi(argv[3]);
    
    if (array_size <= 0 || num_processes <= 0 || threads_per_process <= 0) {
        fprintf(stderr, "Erreur: paramètres invalides\n");
        exit(1);
    }
    
    // Générer les données une fois dans le parent (pour cohérence)
    double *global_data = (double*)malloc(array_size * sizeof(double));
    if (!global_data) {
        fprintf(stderr, "Erreur: allocation mémoire échouée\n");
        exit(1);
    }
    
    srand(time(NULL));
    for (int i = 0; i < array_size; i++) {
        global_data[i] = (double)rand() / RAND_MAX;
    }
    
    // Calculer la moyenne globale d'abord (approximation rapide)
    double quick_sum = 0.0;
    for (int i = 0; i < array_size; i++) {
        quick_sum += global_data[i];
    }
    double global_mean = quick_sum / array_size;
    
    double start_time = get_time();
    
    // Créer les processus enfants
    pid_t *pids = (pid_t*)malloc(num_processes * sizeof(pid_t));
    
    for (int p = 0; p < num_processes; p++) {
        pid_t pid = fork();
        
        if (pid == 0) {
            // Processus enfant
            process_worker(p, num_processes, threads_per_process, array_size, global_mean);
            exit(0);
        } else if (pid > 0) {
            pids[p] = pid;
        } else {
            fprintf(stderr, "Erreur: fork() échoué\n");
            exit(1);
        }
    }
    
    // Attendre que tous les processus terminent
    for (int p = 0; p < num_processes; p++) {
        waitpid(pids[p], NULL, 0);
    }
    
    // Lire et combiner les résultats
    double global_min = DBL_MAX;
    double global_max = -DBL_MAX;
    double total_sum = 0.0;
    double total_variance_sum = 0.0;
    
    for (int p = 0; p < num_processes; p++) {
        char filename[256];
        snprintf(filename, sizeof(filename), "/tmp/stats_%d.tmp", p);
        FILE *f = fopen(filename, "r");
        if (f) {
            double p_min, p_max, p_sum, p_var;
            if (fscanf(f, "%lf %lf %lf %lf", &p_min, &p_max, &p_sum, &p_var) == 4) {
                if (p_min < global_min) global_min = p_min;
                if (p_max > global_max) global_max = p_max;
                total_sum += p_sum;
                total_variance_sum += p_var;
            }
            fclose(f);
            unlink(filename);
        }
    }
    
    double variance = total_variance_sum / array_size;
    double std_dev = sqrt(variance);
    int total_threads = num_processes * threads_per_process;
    
    double end_time = get_time();
    double elapsed = end_time - start_time;
    
    // Afficher le résultat (format JSON)
    printf("{\"time\": %.6f, \"array_size\": %d, \"num_processes\": %d, \"threads_per_process\": %d, \"total_threads\": %d, \"mean\": %.10f, \"min\": %.10f, \"max\": %.10f, \"variance\": %.10f, \"std_dev\": %.10f}\n", 
           elapsed, array_size, num_processes, threads_per_process, total_threads, global_mean, global_min, global_max, variance, std_dev);
    
    free(global_data);
    free(pids);
    
    return 0;
}
